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
    SUM(a.DowntimeSeconds / 60.0) AS TotalDowntimeMinutes,
    a.LossType,
    a.LossKey AS [Key]
FROM (
    SELECT
        CASE
            WHEN d.LossType IS NULL OR d.LossType = ''
                THEN 'No Reasons Updated'
            ELSE d.LossType
        END AS LossType,
        d.LossType AS LossKey,
        COALESCE(d.DowntimeSeconds, DATEDIFF(SECOND, d.StartTime, d.EndTime)) AS DowntimeSeconds
    FROM dbo.DowntimeTracker d
    LEFT JOIN dbo.Line l
        ON d.LineKey = l.LineKey AND l.PlantKey = d.PlantKey
    LEFT JOIN dbo.Machines M
        ON M.MachineKey = d.MachineKey AND M.PlantKey = d.PlantKey
    WHERE d.PlantKey = :PlantKey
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
) a
GROUP BY
    a.LossType,
    a.LossKey
ORDER BY
    TotalDowntimeMinutes DESC;
