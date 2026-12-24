SELECT Line,Type,  B, C,A, ActionDate
FROM downtimeschedule
WHERE enable = 1
  AND (
    :date IS NULL
    OR :date = ''
    OR CAST(ActionDate AS DATE) = :date
  ) order by actionDate Desc, line asc
