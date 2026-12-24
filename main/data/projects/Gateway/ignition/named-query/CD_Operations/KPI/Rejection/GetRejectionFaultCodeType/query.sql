SELECT DISTINCT
    RejectionType AS value,
    RejectionType AS label
FROM dbo.Defects
WHERE Enabled = 1
  AND PlantKey = :plant_id
  AND RejectionType IS NOT NULL
  AND RejectionType <> ''
ORDER BY RejectionType;
