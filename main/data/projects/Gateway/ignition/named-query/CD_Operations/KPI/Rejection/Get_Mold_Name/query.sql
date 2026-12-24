SELECT DISTINCT
    MoldName AS value,
    MoldName AS label
FROM dbo.Recipe_Details
WHERE PlantKey = :PlantKey
  AND LineKey = :LineKey
  AND MachineKey = :MachineKey
  AND enabled = 1
  AND MoldName IS NOT NULL
ORDER BY MoldName;
