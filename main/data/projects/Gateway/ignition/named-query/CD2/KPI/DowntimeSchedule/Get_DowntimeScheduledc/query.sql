SELECT TOP 1
    Line,
    MachineName,
    Type,
    entrytimestamp,

    CASE 
        WHEN :shift = 'A' THEN A
        WHEN :shift = 'B' THEN B
        WHEN :shift = 'C' THEN C
    END AS minutes

FROM 
    [areml].[dbo].[CD2_DowntimeSchedule]

WHERE 
    LOWER(Type) IN ('noplan', 'pm')
    AND enable = 1
    AND Line = :line
    AND MachineName = :machineName
    AND ActionDate = cast(:actionDate as Date)

ORDER BY 
    entrytimestamp DESC;