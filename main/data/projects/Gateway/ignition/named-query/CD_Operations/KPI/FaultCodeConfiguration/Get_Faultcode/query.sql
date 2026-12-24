SELECT DISTINCT
    FaultCode AS value,
    FaultCode AS label
FROM dbo.FaultCodes
WHERE PlantKey = :plant_id
  AND DowntimeType = :DowntimeType
  AND LossType = :LossType
  AND Active = 1
  AND FaultCode IS NOT NULL;
