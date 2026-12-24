SELECT
    ROW_NUMBER() OVER (ORDER BY F.FaultKey) AS Serial_No,
    F.FaultKey,
    F.DowntimeType,
    F.LossType,
    F.FaultCode,
    F.RootCause
FROM dbo.FaultCodes F
WHERE F.Active = 1
  AND F.PlantKey = :plant_id
ORDER BY F.FaultKey;
