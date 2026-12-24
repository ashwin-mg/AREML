DECLARE @LineList NVARCHAR(MAX) = :line;
DECLARE @FaultKey INT = :faultkey;

WITH LineKeys AS (
    SELECT TRY_CAST(value AS INT) AS linekey
    FROM STRING_SPLIT(@LineList, ',')
    WHERE TRY_CAST(value AS INT) IS NOT NULL
)

SELECT 
    CAST(entrytimestamp AS date) AS "Date",
    shift, 
    starttime, 
    endtime,
    (downtimeseconds / 60) AS 'Duration',l.lineName as 'line',
    COALESCE(CAST(f.faultcode AS VARCHAR(50)), 'No Reasons Updated') AS FaultCode,
    comments as reasons,
    COALESCE(NULLIF(RootCause, ''), '') AS RootCause,
    COALESCE(NULLIF(ImmediateAction, ''), '') AS ImmediateAction
FROM downtimetracker d 
LEFT JOIN faultcodes f ON d.faultcode = f.faultkey
LEFT JOIN line l ON d.linekey = l.linekey 
WHERE 
    (
        @FaultKey IS NOT NULL AND d.faultcode = @FaultKey
        OR @FaultKey IS NULL AND d.faultcode IS NULL
    )
    AND d.entrytimestamp BETWEEN :startDate AND :endDate
    AND (
        @LineList IS NULL OR @LineList = ''
        OR l.linekey IN (SELECT linekey FROM LineKeys)
    ) and d.downtimeseconds >= 60
GROUP BY 
    CAST(entrytimestamp AS date), 
    shift, 
    l.lineName,
    f.faultcode, 
    starttime, 
    endtime, 
    downtimeseconds, comments,
    RootCause,
    ImmediateAction;
