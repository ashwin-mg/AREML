SELECT DISTINCT
    DefectCode AS value,
    DefectCode AS label
FROM dbo.Defects
WHERE PlantKey = :PlantKey
  AND Enabled = 1
  AND RejectionType = :RejectionType
  AND Process = :Process
ORDER BY DefectCode;
