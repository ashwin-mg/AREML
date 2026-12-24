SELECT DISTINCT
    LTRIM(RTRIM(s.value)) AS value,
    LTRIM(RTRIM(s.value)) AS label
FROM dbo.FaultCodes f
CROSS APPLY STRING_SPLIT(f.RootCause, ',') s
WHERE f.PlantKey = :plant_id
  AND f.DowntimeType = :DowntimeType
  AND f.LossType = :LossType
  AND f.FaultCode = :FaultCode
  AND f.Active = 1
  AND LTRIM(RTRIM(s.value)) <> ''
ORDER BY value;
