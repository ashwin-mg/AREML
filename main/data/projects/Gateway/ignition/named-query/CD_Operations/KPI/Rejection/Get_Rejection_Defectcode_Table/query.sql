SELECT
    ROW_NUMBER() OVER (ORDER BY DefectId) AS Serial_No,
    DefectId,
    PlantKey,
    DefectCode,
    Process,
    RejectionType,
    CreatedBy,
    UpdatedBy,
    EntryTimestamp,
    UpdatedTimestamp,
    Enabled
FROM dbo.Defects
WHERE Enabled = 1
  AND PlantKey = :plant_id
  AND RejectionType IS NOT NULL
ORDER BY DefectId;
