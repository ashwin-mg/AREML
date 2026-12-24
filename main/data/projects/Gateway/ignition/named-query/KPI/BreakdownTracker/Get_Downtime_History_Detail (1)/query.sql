DECLARE @LineList NVARCHAR(MAX) = :line;
DECLARE @LossType NVARCHAR(100) = :losstype;

WITH LineKeys AS (
    SELECT TRY_CAST(value AS INT) AS linekey
    FROM STRING_SPLIT(@LineList, ',')
    WHERE TRY_CAST(value AS INT) IS NOT NULL
)

SELECT 
    CAST(d.entrytimestamp AS DATE) AS [Date],
    d.shift,
    d.starttime,
    d.endtime,
    (d.downtimeseconds / 60.0) AS Duration,
    l.lineName AS [Line],
    COALESCE(f.LossType, 'No Loss Type Updated') AS LossType,
    COALESCE(CAST(f.faultcode AS VARCHAR(50)), 'No Reasons Updated') AS FaultCode,
    d.comments AS Reasons,
    COALESCE(NULLIF(d.RootCause, ''), '') AS RootCause,
    COALESCE(NULLIF(d.ImmediateAction, ''), '') AS ImmediateAction
FROM downtimetracker d
LEFT JOIN faultcodes f 
    ON d.faultcode = f.faultkey
LEFT JOIN line l 
    ON d.linekey = l.linekey
WHERE
    d.entrytimestamp BETWEEN :startDate AND :endDate

    AND (
        @LossType IS NULL
        OR (
            @LossType = 'No Loss Type Updated'
            AND (f.LossType IS NULL OR f.LossType = '')
        )
        OR (
            @LossType <> 'No Loss Type Updated'
            AND f.LossType = @LossType
        )
    )

    AND (
        @LineList IS NULL 
        OR @LineList = ''
        OR l.linekey IN (SELECT linekey FROM LineKeys)
    )

    AND d.downtimeseconds >= 60
ORDER BY
    d.entrytimestamp,
    d.starttime;
