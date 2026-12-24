UPDATE dbo.DowntimeTracker
SET
    DowntimeType = :DowntimeType,
    CategoryKey = :Category,
    FaultKey = :FaultCode,
    Comments = :Comments,
    UpdatedBy = :UpdatedBy,
    UpdatedTimestamp = GETDATE(),
    RootCause = :RootCause,
    ScheduledEndTime = :ScheduledEndTime,
    LossType = :LossType
WHERE DowntimeID = :DowntimeID
  AND PlantKey = :PlantKey;
