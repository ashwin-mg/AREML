DECLARE @LineList NVARCHAR(MAX) = :line;
DECLARE @MachineList NVARCHAR(MAX) = :machine;
DECLARE @FaultKeyStr NVARCHAR(50) = :faultkey;
DECLARE @FaultKey INT = TRY_CAST(NULLIF(@FaultKeyStr, '') AS INT);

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
    d.Shift,
    d.StartTime,
    d.EndTime,
    (d.DowntimeSeconds / 60.0) AS [Duration],
    'Line ' + l.LineName AS [Line],
    M.MachineName AS Machine,
    COALESCE(CAST(f.FaultCode AS VARCHAR(50)), 'No Reasons Updated') AS [FaultCode],
    d.Comments AS [Reasons],
    d.LossType AS LossType,
    -- Added Fields
    COALESCE(NULLIF(d.RootCause, ''), '') AS RootCause,
    COALESCE(NULLIF(d.ImmediateAction, ''), '') AS ImmediateAction

FROM 
    [dbo].[CD2_DowntimeTracker] d
LEFT JOIN 
    [dbo].[CD2_FaultCodes] f ON d.FaultKey = f.FaultKey
LEFT JOIN 
    [dbo].[CD2_Line] l ON d.LineKey = l.LineKey
LEFT JOIN 
    [dbo].[CD2_Machines] M ON M.MachineKey = d.MachineKey

WHERE 
	(
	   (@FaultKey ='' or (d.FaultKey is null and @FaultKey is null) or (d.FaultKey = @FaultKey and @FaultKey is not null))
	  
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
    AND d.DowntimeSeconds > 300

ORDER BY 
    [Date], d.Shift, M.MachineName;