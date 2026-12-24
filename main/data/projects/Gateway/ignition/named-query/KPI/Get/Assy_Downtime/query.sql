SELECT
    ISNULL(SUM(DowntimeInMin), 0) AS total_downtime_mins,
    ISNULL(SUM(
        CASE
            WHEN DowntimeInMin < 1 THEN DowntimeInMin
            ELSE 0
        END
    ), 0) AS micro_stoppage_mins
FROM
    dbo.DownTime
WHERE
    Active = 1
    AND ProcessName = 'Catcher'
    AND CAST([Date] AS DATE) = CAST(:startDate AS DATE)
    AND [Shift] = :shift
    AND [LineNo] = :line