SELECT DISTINCT TRIM(value) AS value, TRIM(value) AS label
FROM dbo.FaultCodes
CROSS APPLY STRING_SPLIT(RootCause, ',')
WHERE PlantKey = :PlantKey
  AND FaultKey = :FaultKey;
