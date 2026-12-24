UPDATE dbo.FaultCodes
SET Active = 0,
    UpdatedBy = :updated_by,
    UpdatedTimestamp = GETDATE()
WHERE FaultKey = :FaultKey
  AND PlantKey = :plant_id
  AND Active = 1;