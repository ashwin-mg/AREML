SELECT 
    SUM(
        ISNULL(
            [DowntimeInMin], 
            DATEDIFF(SECOND, [DowntimeStart], GETDATE()) / 60.0
        )
    ) AS TotalDowntimeInMin,
    ProcessName
FROM [DownTime]
WHERE [LineNo] = :line
  AND Shift = :shift
  AND Date = CAST(:shiftStart AS Date)
  AND Active = 1
  AND ProcessName = 'Catcher'
--GROUP BY ProcessName