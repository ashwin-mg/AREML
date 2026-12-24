SELECT FaultKey AS value, FaultCode AS label
FROM dbo.FaultCodes
WHERE PlantKey = :PlantKey
  AND DowntimeType = :DtType
  AND LossType = :LossType
  AND Active = 1;
