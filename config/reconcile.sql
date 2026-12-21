-- Preserve source order explicitly. The faulty load used the first local ID
-- it found across all branches. The corrected lookup must find exactly one row.
WITH candidates AS (
    SELECT d.order_id, d.branch, d.local_id, d.cents, t.signed_account,
           count(c.source_row) AS matches, min(c.source_row) AS first_row
    FROM dispatch d
    JOIN tickets t ON d.order_id = t.order_id
    LEFT JOIN crosswalk c ON d.local_id = c.local_id
        AND (:corrected = 0 OR d.branch = c.branch)
    GROUP BY d.order_id, d.branch, d.local_id, d.cents, t.signed_account
)
SELECT x.order_id, x.branch, x.local_id, x.cents, x.signed_account,
       x.matches, c.source_row, c.account AS imported_account,
       CASE WHEN x.matches = 0 THEN 'MISSING'
            WHEN :corrected = 1 AND x.matches > 1 THEN 'AMBIGUOUS'
            WHEN c.account <> x.signed_account THEN 'WRONG ACCOUNT'
            ELSE 'MATCH' END AS result
FROM candidates x
LEFT JOIN crosswalk c ON c.source_row = x.first_row
    AND (:corrected = 0 OR x.matches = 1)
ORDER BY x.order_id;
