DECLARE @LineList NVARCHAR(MAX) = :line;

WITH LineKeys AS (
    SELECT TRY_CAST(value AS INT) AS linekey
    FROM STRING_SPLIT(@LineList, ',')
    WHERE TRY_CAST(value AS INT) IS NOT NULL
)

SELECT
    COALESCE(f.LossType, 'No Loss Type Updated') AS LossType,
    SUM(d.downtimeseconds / 60.0) AS TotalDowntimeMinutes
FROM downtimetracker d
LEFT JOIN FaultCodes f 
    ON d.faultcode = f.faultKey
LEFT JOIN line l 
    ON d.linekey = l.linekey
WHERE
    d.entrytimestamp BETWEEN :startDate AND :endDate
    AND (
        @LineList IS NULL 
        OR @LineList = '' 
        OR l.linekey IN (SELECT linekey FROM LineKeys)
    )
    AND d.downtimeseconds >= 60
GROUP BY
    COALESCE(f.LossType, 'No Loss Type Updated')
ORDER BY
    LossType;
