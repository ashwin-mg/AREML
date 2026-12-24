SELECT DISTINCT LossType AS value, LossType AS label
FROM dbo.FaultCodes
WHERE PlantKey = :PlantKey
  AND DowntimeType = :DtType
  AND Active = 1;
