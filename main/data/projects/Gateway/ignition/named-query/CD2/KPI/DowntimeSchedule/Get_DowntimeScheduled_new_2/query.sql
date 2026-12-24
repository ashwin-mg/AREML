SELECT TOP 1
    LineKey AS Line,
    Machine AS MachineName,
    DowntimeType AS Type,
    SUM(ISNULL(DowntimeSeconds, 0)) / 60.0 AS minutes
FROM [areml].[dbo].[CD2_DowntimeTracker]
WHERE
    LossType in ('PM','Not Scheduled')
    AND Machine = :machineName
    AND LineKey = TRY_CAST(REPLACE(:line, 'Line ', '') AS INT)
    AND CAST(StartTime AS DATE) = CAST(:actionDate AS DATE)
    AND (
        :shift IS NULL
        OR Shift = :shift
    )
GROUP BY
    LineKey,
    Machine,
    DowntimeType
