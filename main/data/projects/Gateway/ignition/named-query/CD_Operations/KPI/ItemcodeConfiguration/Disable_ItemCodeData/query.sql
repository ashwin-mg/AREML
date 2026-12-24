UPDATE dbo.ItemCodeData
SET
    Enabled = 0,
    updatedBy = :username,
    UpdateTimeStamp = GETDATE()
WHERE PlantKey = :plant_id
  AND Enabled = 1;
