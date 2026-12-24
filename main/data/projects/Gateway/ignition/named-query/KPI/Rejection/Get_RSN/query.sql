DECLARE @LineList NVARCHAR(MAX) = :line;

WITH LineKeys AS (
    SELECT TRY_CAST(value AS INT) AS linekey
    FROM STRING_SPLIT(@LineList, ',')
    WHERE TRY_CAST(value AS INT) IS NOT NULL
)
SELECT TOP 3
    SUM(d.downtimeseconds) / 60.0 AS Downtime,
    COALESCE(CAST(f.faultcode AS VARCHAR(50)), 'No Reasons Updated') AS Reason
FROM downtimetracker d
LEFT JOIN FaultCodes f
    ON d.faultcode = f.faultKey
WHERE d.startTime >= :startDate
  AND d.endTime <= :endDate
  AND (
        @LineList IS NULL
        OR @LineList = ''
        OR d.linekey IN (SELECT linekey FROM LineKeys)
      )
  AND d.downtimeseconds > 120
  AND (
        d.Parent IS NOT NULL
        OR NOT EXISTS (
            SELECT 1
            FROM DowntimeTracker c
            WHERE c.Parent = d.DowntimeID
        )
      )
GROUP BY
    COALESCE(CAST(f.faultcode AS VARCHAR(50)), 'No Reasons Updated')
ORDER BY Downtime DESC;