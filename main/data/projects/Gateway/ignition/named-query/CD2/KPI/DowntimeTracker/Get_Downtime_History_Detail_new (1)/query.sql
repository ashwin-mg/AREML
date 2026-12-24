DECLARE @LineList NVARCHAR(MAX) = :line;
DECLARE @MachineList NVARCHAR(MAX) = :machine;
DECLARE @LossTypeParam NVARCHAR(100) = :losstype;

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
    CAST(d.EntryTimestamp AS DATE) AS [Date],
    'Line ' + l.LineName AS [Line],
    M.MachineName AS Machine,
    d.Shift,
    d.StartTime,
    d.EndTime,
    (d.DowntimeSeconds / 60.0) AS [Duration],
    d.DowntimeType AS DowntimeType,
    COALESCE(CAST(f.FaultCode AS VARCHAR(50)), 'No Reasons Updated') AS [FaultCode],
    d.LossType AS LossType,
    d.Comments AS [Reasons],
    S.MoldName AS [Mold],
    COALESCE(NULLIF(d.RootCause, ''), '') AS RootCause,
    COALESCE(NULLIF(d.ImmediateAction, ''), '') AS ImmediateAction,
    f.FaultKey,
    S.Recipe
FROM 
    [dbo].[CD2_DowntimeTracker] d
LEFT JOIN 
    [dbo].[CD2_FaultCodes] f ON d.FaultKey = f.FaultKey
LEFT JOIN 
    [dbo].[CD2_Line] l ON d.LineKey = l.LineKey
LEFT JOIN 
    [dbo].[CD2_Machines] M ON M.MachineKey = d.MachineKey
LEFT JOIN 
    [dbo].[CD2_Recipe_Details] S ON S.Recipe = d.Recipe AND S.Line = d.LineKey
WHERE 
    (
       (@LossTypeParam ='' or (d.LossType is null and @LossTypeParam is null) or (d.LossType = @LossTypeParam and @LossTypeParam is not null))
    )
    AND d.EntryTimestamp BETWEEN :startDate AND :endDate
    AND (
        @LineList IS NULL OR @LineList = ''
        OR l.LineKey IN (SELECT LineKey FROM LineKeys)
    )
    AND (
        @MachineList IS NULL OR @MachineList = ''
        OR M.MachineKey IN (SELECT MachineKey FROM MachineKeys)
    )
    AND d.DowntimeSeconds IS NOT NULL
    AND d.DowntimeSeconds > 300
    -- Logger conditions added:
    --AND d.FaultKey IS NULL
    AND (
        d.Parent IS NOT NULL
        OR NOT EXISTS (
            SELECT 1
            FROM [dbo].[CD2_DowntimeTracker] c
            WHERE c.Parent = d.DowntimeID
        )
    )
ORDER BY 
    [Date], d.Shift, M.MachineName;