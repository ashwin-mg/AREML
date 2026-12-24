SELECT MoldName AS value, MoldName AS label
FROM dbo.Recipe_Details
WHERE PlantKey = :PlantKey
  AND LineKey = :linekey
  AND MachineKey = :MachineId
  AND Recipe = :Recipe;
