UPDATE dbo.Defects
SET
    DefectCode       = :DefectCode,
    Process          = :Process,
    RejectionType    = :RejectionType,
    UpdatedBy        = :username,
    UpdatedTimestamp = GETDATE()
WHERE DefectId = :DefectId
  AND PlantKey = :plant_id;
