UPDATE dbo.Defects
SET
    Enabled          = 0,
    UpdatedBy        = :username,
    UpdatedTimestamp = GETDATE()
WHERE DefectId = :DefectId
  AND PlantKey = :plant_id
  AND Enabled = 1;
