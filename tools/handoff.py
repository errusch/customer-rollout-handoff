"""Compare a synthetic Salesforce record with independently read Jira items. No HTTP."""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RULE = json.loads((ROOT / "config/handoff.json").read_text(encoding="utf8"))
CASE_URL = re.compile(
    r"https://(?P<host>example\.invalid|[a-z0-9-]+(?:\.[a-z0-9-]+)*\.lightning\.force\.com)"
    r"/lightning/r/Case/500[A-Za-z0-9]{12}(?:[A-Za-z0-9]{3})?/view"
)


def require(valid, message):
    if not valid:
        raise ValueError(message)


def distinct_fields(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "Duplicate JSON field.")
    return result


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=distinct_fields)


def fields(record, expected):
    return (isinstance(record, dict) and set(record) == set(expected)
            and all(isinstance(v, str) and v.strip() for v in record.values()))


def verify(case, candidates, *, example=False):
    flow, jira = RULE["flow"], RULE["jira"]
    require(fields(case, flow["body"]), "Supply just the four nonempty case strings.")
    require(re.fullmatch(r"[0-9]{8}", case["caseNumber"]) and case["caseNumber"] != "00000000",
            "Use the eight-digit demo case number with leading zeros.")
    require(case["subject"].startswith(flow["subjectPrefix"]) and "TEST PAYLOAD" not in case["subject"].upper(),
            "Require a new DEMO: subject. Builder samples are out of scope.")
    url = CASE_URL.fullmatch(case["caseUrl"])
    require(url and (url["host"] == "example.invalid") == example,
            "Check the Lightning case URL. No query string, sample URL or session link in private mode.")
    require(isinstance(candidates, list) and len(candidates) == 1,
            "Expected one creation candidate. Check the rule audit and reconcile before retrying.")
    item = candidates[0]
    require(fields(item, ("key", "summary", "description")), "Check the Jira field list.")
    require(re.fullmatch(re.escape(jira["project"]) + r"-[1-9][0-9]*", item["key"]),
            "Unexpected project or work item key.")
    for field in ("summary", "description"):
        expected = re.sub(r"\{\{webhookData\.(\w+)\}\}", lambda m: case[m[1]], jira[field])
        require(item[field].replace("\r\n", "\n") == expected.replace("\r\n", "\n"),
                "Jira " + field + " differs. Check the case number, source link and copied text.")
    return case["caseNumber"], item["key"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", type=Path, help="Private synthetic case readback JSON")
    parser.add_argument("--jira", type=Path, help="Private array of candidate work items")
    args = parser.parse_args()
    if bool(args.case) != bool(args.jira):
        parser.error("Supply both readbacks or neither.")
    try:
        number, key = verify(read_json(args.case or ROOT / "examples/case.json"),
                             read_json(args.jira or ROOT / "examples/jira.json"),
                             example=not args.case)
    except (OSError, UnicodeError, json.JSONDecodeError, KeyError):
        sys.exit("STOP. Check input files, JSON and template field names.")
    except ValueError as error:
        sys.exit("STOP. " + str(error))
    mode = "Local readbacks" if args.case else "Sanitized example"
    print(f"{mode} | Case {number} | {key} | Summary, description and case URL match.")
    print("Text comparison only. Confirm the destination in Salesforce. No network requests.")


if __name__ == "__main__":
    main()
