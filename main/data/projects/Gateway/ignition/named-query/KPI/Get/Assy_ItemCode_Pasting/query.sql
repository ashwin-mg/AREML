SELECT
    [Item_Code] AS ItemCode
FROM
    dbo.OEE
WHERE
    CAST([Date] AS DATE) = CAST(:startDate AS DATE)
    AND [Shift] = :shift
    AND [Line] = :line
    AND [ProcessName] = 'Catcher'