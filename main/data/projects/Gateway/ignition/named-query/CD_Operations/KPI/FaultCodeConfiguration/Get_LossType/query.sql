SELECT DISTINCT
    LossType AS value,
    LossType AS label
FROM dbo.FaultCodes
WHERE PlantKey = :plant_id
  AND DowntimeType = :DowntimeType
  AND Active = 1
  AND LossType IS NOT NULL;
