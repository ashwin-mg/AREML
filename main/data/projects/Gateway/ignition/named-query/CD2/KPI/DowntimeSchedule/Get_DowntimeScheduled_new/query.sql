SELECT TOP 1
    Line,
    MachineName,
    Type,
    entrytimestamp,
    (
        CASE WHEN CHARINDEX('A', :shift) > 0 THEN ISNULL(A, 0) ELSE 0 END +
        CASE WHEN CHARINDEX('B', :shift) > 0 THEN ISNULL(B, 0) ELSE 0 END +
        CASE WHEN CHARINDEX('C', :shift) > 0 THEN ISNULL(C, 0) ELSE 0 END
    ) AS minutes
FROM [areml].[dbo].[CD2_DowntimeSchedule]
WHERE
    LOWER(Type) IN ('noplan', 'pm')
    AND enable = 1
    AND Line = :line
    AND MachineName = :machineName
    AND ActionDate = CAST(:actionDate AS DATE)
ORDER BY entrytimestamp DESC;