SELECT FaultKey AS value,  FaultCode AS label
FROM CD2_FaultCodes
WHERE DowntimeType = :DtType
  AND LossType = :LossType
  and active = 1