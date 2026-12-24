SELECT FaultKey
FROM dbo.FaultCodes
WHERE PlantKey = :PlantKey
  AND FaultCode = :Faultcode;
