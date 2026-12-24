SELECT DISTINCT
    RejectionType AS value,
    RejectionType AS label
FROM dbo.Defects
WHERE PlantKey = :PlantKey
  AND Enabled = 1
  AND RejectionType IS NOT NULL
ORDER BY RejectionType;
