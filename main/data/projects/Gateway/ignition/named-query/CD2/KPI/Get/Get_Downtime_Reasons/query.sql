DECLARE @LineList NVARCHAR(MAX) = :line;       
DECLARE @MachineList NVARCHAR(MAX) = :machine;

WITH LineNames AS (
    SELECT TRIM(value) AS LineName
    FROM STRING_SPLIT(@LineList, ',')
    WHERE TRIM(value) <> ''
),
MachineNames AS (
    SELECT TRIM(value) AS MachineName
    FROM STRING_SPLIT(@MachineList, ',')
    WHERE TRIM(value) <> ''
)
SELECT TOP 3
    SUM(d.DowntimeSeconds / 60.0) AS Downtime,
    COALESCE(CAST(f.FaultCode AS VARCHAR(50)), 'No Reasons Updated') AS Reason
FROM 
    CD2_DowntimeTracker d
LEFT JOIN 
    CD2_FaultCodes f ON d.FaultKey = f.FaultKey
LEFT JOIN 
    CD2_Line l ON d.LineKey = l.LineKey
LEFT JOIN 
    CD2_Machines m ON d.MachineKey = m.MachineKey
WHERE 
    d.EntryTimeStamp BETWEEN :startDateTime AND :endDateTime
    AND (
        @LineList IS NULL OR @LineList = ''
        OR l.LineName IN (SELECT LineName FROM LineNames)
    )
    AND (
        @MachineList IS NULL OR @MachineList = ''
        OR m.MachineName IN (SELECT MachineName FROM MachineNames)
    )
    AND d.DowntimeSeconds > 300
GROUP BY 
    COALESCE(CAST(f.FaultCode AS VARCHAR(50)), 'No Reasons Updated'),
    d.FaultKey
ORDER BY 
    Downtime DESC;
