SELECT MachineName AS value, MachineName AS label
FROM dbo.Machines
WHERE PlantKey = :PlantKey
  AND LineKey = :LineKey;
