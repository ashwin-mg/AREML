DECLARE @LineList NVARCHAR(MAX) = :line;

WITH LineKeys AS (
    SELECT TRY_CAST(value AS INT) AS linekey
    FROM STRING_SPLIT(@LineList, ',')
    WHERE TRY_CAST(value AS INT) IS NOT NULL
)

SELECT 
    SUM(d.downtimeseconds / 60) AS TotalDowntimeMinutes,
    CASE 
        WHEN ISNULL(f.faultcode, '')= ''   THEN 'No Reasons Updated'
        ELSE CAST(f.faultcode AS VARCHAR(50))
    END AS FaultCode,
    d.shift
FROM 
    downtimetracker d
LEFT JOIN FaultCodes f on d.faultcode = f.faultKey
LEFT JOIN line l ON d.linekey = l.linekey
WHERE 
    d.entrytimestamp BETWEEN :startDate AND :endDate
    AND (
        @LineList IS NULL OR @LineList = ''
        OR l.linekey IN (SELECT linekey FROM LineKeys)
    )
    AND (d.faultcode = :faultcode or :faultcode is Null) 
    AND d.downtimeseconds >= 60-- faultcode filter, optional
GROUP BY 
    CASE 
        WHEN ISNULL(f.faultcode, '') = ''  THEN 'No Reasons Updated'
        ELSE CAST(f.faultcode AS VARCHAR(50))
    END,
    d.shift
ORDER BY 
    d.shift;
