DECLARE @LineList NVARCHAR(MAX) = :line;
DECLARE @MachineList NVARCHAR(MAX) = :machine;

WITH LineKeys AS (
    SELECT TRY_CAST(value AS INT) AS LineKey
    FROM STRING_SPLIT(@LineList, ',')
    WHERE TRY_CAST(value AS INT) IS NOT NULL
),
MachineKeys AS (
    SELECT TRY_CAST(value AS INT) AS MachineKey
    FROM STRING_SPLIT(@MachineList, ',')
    WHERE TRY_CAST(value AS INT) IS NOT NULL
)
SELECT 
    COALESCE(CAST(f.FaultCode AS VARCHAR(50)), 'No Reasons Updated') AS FaultCode,
    SUM(d.DowntimeSeconds / 60.0) AS TotalDowntimeMinutes,
    d.FaultKey AS [Key]
FROM 
    [dbo].[CD2_DowntimeTracker] d
LEFT JOIN 
    [dbo].[CD2_FaultCodes] f ON d.FaultKey = f.FaultKey
LEFT JOIN 
    [dbo].[CD2_Line] l ON d.LineKey = l.LineKey
LEFT JOIN 
    [dbo].[CD2_Machines] M ON M.MachineKey = d.MachineKey
WHERE 
    d.EntryTimestamp BETWEEN :startDate AND :endDate

    AND (
        @LineList IS NULL OR @LineList = ''
        OR l.LineKey IN (SELECT LineKey FROM LineKeys)
    )
    AND (
        @MachineList IS NULL OR @MachineList = ''
        OR M.MachineKey IN (SELECT MachineKey FROM MachineKeys)
    )
    AND d.DowntimeSeconds > 300

GROUP BY 
    COALESCE(CAST(f.FaultCode AS VARCHAR(50)), 'No Reasons Updated'),
    d.FaultKey
ORDER BY 
    TotalDowntimeMinutes Desc;