UPDATE dbo.Defects
SET
    Enabled          = 0,
    UpdatedBy        = :username,
    UpdatedTimestamp = GETDATE()
WHERE PlantKey = :plant_id
  AND Enabled = 1;
