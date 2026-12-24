UPDATE dbo.FaultCodes
SET
    DowntimeType     = :DowntimeType,
    FaultCode        = :FaultCode,
    LossType         = :LossType,
    RootCause        = :RootCause,
    UpdatedBy        = :username,
    UpdatedTimestamp = GETDATE()
WHERE FaultKey = :FaultKey
  AND PlantKey = :plant_id;
