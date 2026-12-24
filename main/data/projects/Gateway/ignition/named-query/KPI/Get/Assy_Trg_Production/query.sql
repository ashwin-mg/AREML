SELECT
    ISNULL(SUM(Traget_Prod), 0) AS total_target
FROM
    dbo.OEE
WHERE
    CAST([Date] AS DATE) = CAST(:startDate AS DATE)
    AND [Shift] = :shift
    AND [Line] = :line
    AND [ProcessName] = 'Catcher'