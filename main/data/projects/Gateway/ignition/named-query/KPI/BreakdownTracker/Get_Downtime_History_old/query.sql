DECLARE @LineList NVARCHAR(MAX) = :line;

WITH LineKeys AS (
    SELECT TRY_CAST(value AS INT) AS linekey
    FROM STRING_SPLIT(@LineList, ',')
    WHERE TRY_CAST(value AS INT) IS NOT NULL
)

SELECT 
    SUM(d.downtimeseconds / 60) AS TotalDowntimeMinutes,
    COALESCE(CAST(f.faultcode AS VARCHAR(50)), 'No Reasons Updated') AS FaultCode, d.faultCode as 'key'
FROM 
    downtimetracker d
left join FaultCodes f on d.faultcode = f.faultKey
LEFT JOIN 
    line l ON d.linekey = l.linekey
WHERE 
    d.entrytimestamp BETWEEN :startDate AND :endDate
    AND (
        @LineList IS NULL OR @LineList = ''
        OR l.linekey IN (SELECT linekey FROM LineKeys)
    ) and d.downtimeseconds>300
GROUP BY 
    COALESCE(CAST(f.faultcode AS VARCHAR(50)), 'No Reasons Updated'), 
    d.faultCode
ORDER BY 
    FaultCode;
