UPDATE dbo.FaultCodes
SET
    Active           = 0,
    UpdatedBy        = :username,
    UpdatedTimestamp = GETDATE()
WHERE PlantKey = :plant_id
  AND Active = 1;
