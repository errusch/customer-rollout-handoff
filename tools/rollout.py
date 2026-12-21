"""Reconcile the Branchline cutover in memory. Only the requested output folder is written."""
import argparse
import csv
import json
import re
import sqlite3
import sys
from contextlib import closing
from pathlib import Path
from xml.etree import ElementTree as ET

from handoff import ROOT, read_json, require, verify

CONFIG = ROOT / "config"
DATA = ROOT / "data"
SNAPSHOT = {f"WO-{n}" for n in range(1046, 1064)}
TOTAL = 1_100_000
PHASES = [
    ("First import", "v1", "full_plan", False),
    ("Appleton only", "v1", "appleton_plan", False),
    ("Corrected import", "v2", "full_plan", False),
    ("Billing retest", "v2", "full_plan", True),
]


def load(folder, name, header):
    with (folder / (name + ".csv")).open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, strict=True)
        require(reader.fieldnames == header.split(), f"Check {name} headers.")
        rows = list(reader)
    for row in rows:
        require(None not in row and all(v and v == v.strip() for v in row.values()),
                f"Check {name} for missing or extra fields.")
    return rows


def migrate(folder):
    dispatch = load(folder, "dispatch", "order_id branch local_id cents service")
    master = load(folder, "crosswalk", "source_row branch local_id account name")
    tickets = load(folder, "tickets", "order_id signed_account")
    for rows in [dispatch, tickets]:
        require(len(rows) == len(SNAPSHOT) and {r["order_id"] for r in rows} == SNAPSHOT,
                "Dispatch and signed tickets must each cover the 18 orders exactly once.")
    for r in dispatch + master:
        require(r["branch"] in {"APP", "GB", "MAD"} and re.fullmatch("[0-9]{4}", r["local_id"]),
                "Invalid branch or customer ID.")
    for r in master:
        require(re.fullmatch("[1-9][0-9]*", r["source_row"]) and re.fullmatch("BA-[0-9]{3}", r["account"]),
                "Invalid crosswalk row or account.")
    require(all(re.fullmatch("BA-[0-9]{3}", r["signed_account"]) for r in tickets),
            "Invalid signed account.")
    require(all(re.fullmatch("[1-9][0-9]*", r["cents"]) for r in dispatch)
            and sum(int(r["cents"]) for r in dispatch) == TOTAL,
            "Check positive integer cents against the $11,000 scope.")
    query = (CONFIG / "reconcile.sql").read_text(encoding="utf8")
    with closing(sqlite3.connect(":memory:")) as db:
        db.row_factory = sqlite3.Row
        db.executescript("""
            CREATE TABLE dispatch(order_id TEXT PRIMARY KEY, branch TEXT, local_id TEXT, cents INTEGER);
            CREATE TABLE tickets(order_id TEXT PRIMARY KEY, signed_account TEXT);
            CREATE TABLE crosswalk(source_row INTEGER PRIMARY KEY, branch TEXT, local_id TEXT, account TEXT);
        """)
        db.executemany("INSERT INTO dispatch VALUES (:order_id,:branch,:local_id,:cents)", dispatch)
        db.executemany("INSERT INTO tickets VALUES (:order_id,:signed_account)", tickets)
        db.executemany("INSERT INTO crosswalk VALUES (:source_row,:branch,:local_id,:account)", master)
        return {rev: [dict(row) for row in db.execute(query, {"corrected": rev == "v2"})]
                for rev in ("v1", "v2")}


def decide(accounts, routes, retest):
    """Read the project's three Boolean DMN inputs and UNIQUE rules, nothing more."""
    table = ET.parse(CONFIG / "release.dmn").find(".//{*}decisionTable")
    names = [n.text for n in table.findall("{*}input/{*}inputExpression/{*}text")]
    require(table.get("hitPolicy") == "UNIQUE" and names == ["accountsMatch", "routesMatch", "retestCurrent"],
            "Unexpected decision contract.")
    facts = [accounts, routes, retest]
    require(all(type(v) is bool for v in facts), "Missing decision input.")
    found = []
    for rule in table.findall("{*}rule"):
        tests = [n.text for n in rule.findall("{*}inputEntry/{*}text")]
        require(len(tests) == 3 and set(tests) <= {"true", "false", "-"}, "Unsupported decision rule.")
        if all(t == "-" or t == str(v).lower() for t, v in zip(tests, facts)):
            result = json.loads(rule.findtext("{*}outputEntry/{*}text"))
            require(result in {"HOLD", "READY FOR REVIEW"}, "Unexpected recommendation.")
            found.append((result, rule.attrib["id"]))
    require(len(found) == 1, "Ambiguous or missing decision rule.")
    return found[0]


def assess(rows, routes, reviews, phase):
    name, rev, plan, witnessed = phase
    selected = [r for r in rows if plan == "full_plan" or r["branch"] == "APP"]
    orders = {r["order_id"] for r in selected}
    expected = sorted((r["order_id"], str(r["cents"]), "central" if r["order_id"] in orders else "legacy")
                      for r in rows)
    actual = sorted((r["order_id"], r["cents"], r[plan]) for r in routes)
    expected_test = sorted((rev, r["order_id"], r["branch"], r["local_id"], str(r["cents"]),
                            r["signed_account"], "PASS") for r in rows)
    observed_test = sorted(tuple(row[k] for k in ("revision", "order_id", "branch", "local_id",
                                                "cents", "bill_to", "billing_check")) for row in reviews)
    errors = [r for r in selected if r["result"] != "MATCH"]
    current = witnessed and expected_test == observed_test
    result, reason = decide(bool(selected) and not errors, actual == expected, current)
    return dict(stage=name, revision=rev, selected=len(selected), cents=sum(r["cents"] for r in selected),
                errors=len(errors), exposure=sum(r["cents"] for r in errors),
                queues=actual == expected, current=current, decision=result, rule=reason)


def replay(folder=DATA):
    batches = migrate(folder)
    routes = load(folder, "queues", "order_id cents appleton_plan full_plan")
    tests = load(folder, "retest", "revision order_id branch local_id cents bill_to billing_check")
    return batches, [assess(batches[p[1]], routes, tests, p) for p in PHASES]


def money(cents):
    return f"${cents // 100:,}.{cents % 100:02d}"


def draft(batches):
    """Prepare fields for a person to enter on a *new*, authorized demo only."""
    errors = [r for r in batches["v1"] if r["result"] != "MATCH"]
    if not errors:
        return None
    details = " ".join(
        f"{r['order_id']} ({r['branch']}, {money(r['cents'])}) expects {r['signed_account']}, "
        f"got {r['imported_account'] or r['result']}." for r in errors
    )
    return {"Subject": "DEMO: Branchline billing retest",
            "Description": f"Synthetic UAT. {details} Match branch and local ID. "
                           "Check all 18 drafts against signed tickets before release."}


def correlate(batches, case_path=None, jira_path=None):
    require(bool(case_path) == bool(jira_path), "Provide both readbacks or neither.")
    case = read_json(case_path or ROOT / "examples/case.json")
    items = read_json(jira_path or ROOT / "examples/jira.json")
    number, key = verify(case, items, example=not case_path)
    if case_path:
        request = draft(batches)
        require(request and case["subject"] == request["Subject"]
                and case["description"] == request["Description"],
                "The readback does not match this batch's proposed case. Check the intake.")
    return number, key


def report(batches, stages, reference, private=False):
    number, key = reference
    note = ("The supplied item text matches the proposed case. Confirm the link in Salesforce."
            if private else "The case and key come from the sanitized demo. These notes have not been sent.")
    text = ["# Billing review", "", "Synthetic rehearsal. No invoices or system updates.", "",
            "| Checkpoint | Selected | Draft value | Wrong or unresolved | Decision | Rule |",
            "| --- | ---: | ---: | ---: | --- | --- |"]
    for s in stages:
        text.append(f"| {s['stage']} | {s['selected']} | {money(s['cents'])} | {s['errors']} "
                    f"| {s['decision']} | `{s['rule']}` |")
    text += ["", f"## Retest notes for case {number} and {key}", "",
             note,
             "", "| Order | Branch | Local ID | Signed | First import | Corrected | Charge |",
             "| --- | --- | --- | --- | --- | --- | ---: |"]
    for old, new in zip(batches["v1"], batches["v2"]):
        if old["result"] != "MATCH" or new["result"] != "MATCH":
            text.append(f"| {old['order_id']} | {old['branch']} | {old['local_id']} | {old['signed_account']} "
                        f"| {old['imported_account'] or old['result']} | {new['imported_account'] or new['result']} "
                        f"| {money(old['cents'])} |")
    text += ["", f"First import exposure was {money(stages[0]['exposure'])}. "
             f"After correction, {len(batches['v2']) - stages[-1]['errors']} of 18 drafts match their tickets.",
             "", "Billing must confirm the current file and both queues. The customer sponsor owns approval.",
             "Support must verify the actual Jira disposition and update Salesforce manually."]
    return "\n".join(text) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA, help="Folder with the five synthetic CSVs")
    parser.add_argument("--out", type=Path, help="Save results into a new folder")
    parser.add_argument("--case", type=Path, help="New synthetic case readback for this draft")
    parser.add_argument("--jira", type=Path, help="Array of corresponding Jira candidates")
    args = parser.parse_args()
    try:
        batches, stages = replay(args.data)
        pair = correlate(batches, args.case, args.jira)
        memo = report(batches, stages, pair, private=bool(args.case))
        if args.out:
            args.out.mkdir(parents=True, exist_ok=False)
            if not args.case and draft(batches):
                (args.out / "intake.json").write_text(
                    json.dumps(draft(batches), indent=2) + "\n", encoding="utf8")
            (args.out / "review.md").write_text(memo, encoding="utf8")
            for name, rows in {**batches, "decisions": stages}.items():
                with (args.out / (name + ".csv")).open("x", newline="", encoding="utf8") as f:
                    writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
                    writer.writeheader()
                    writer.writerows(rows)
        print(memo, end="")
        return 0 if stages[-1]["decision"] == "READY FOR REVIEW" else 1
    except (ValueError, OSError, csv.Error, sqlite3.Error, ET.ParseError, KeyError) as err:
        print("STOP. Check the inputs, decision table and output directory.", err, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
