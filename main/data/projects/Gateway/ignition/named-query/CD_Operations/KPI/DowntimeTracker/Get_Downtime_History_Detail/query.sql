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
    (COALESCE(d.DowntimeSeconds, DATEDIFF(SECOND, d.StartTime, d.EndTime)) / 60.0) AS [Duration],
    d.DowntimeType AS DowntimeType,
    COALESCE(CAST(f.FaultCode AS VARCHAR(50)), 'No Reasons Updated') AS [FaultCode],
    d.LossType AS LossType,
    d.Comments AS [Reasons],
    S.MoldName AS [Mold],
    COALESCE(NULLIF(d.RootCause, ''), '') AS RootCause,
    COALESCE(NULLIF(d.ImmediateAction, ''), '') AS ImmediateAction,
    f.FaultKey,
    S.Recipe
FROM dbo.DowntimeTracker d
LEFT JOIN dbo.FaultCodes f
    ON d.FaultKey = f.FaultKey AND f.PlantKey = d.PlantKey
LEFT JOIN dbo.Line l
    ON d.LineKey = l.LineKey AND l.PlantKey = d.PlantKey
LEFT JOIN dbo.Machines M
    ON M.MachineKey = d.MachineKey AND M.PlantKey = d.PlantKey
LEFT JOIN dbo.Recipe_Details S
    ON S.Recipe = d.Recipe AND S.LineKey = d.LineKey AND S.PlantKey = d.PlantKey
WHERE d.PlantKey = :PlantKey
  AND (
      @LossTypeParam = ''
      OR (d.LossType IS NULL AND @LossTypeParam IS NULL)
      OR (d.LossType = @LossTypeParam AND @LossTypeParam IS NOT NULL)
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
  AND COALESCE(d.DowntimeSeconds, DATEDIFF(SECOND, d.StartTime, d.EndTime)) > 300
  AND d.isSplit = 0
ORDER BY
    [Date], d.Shift, M.MachineName;
