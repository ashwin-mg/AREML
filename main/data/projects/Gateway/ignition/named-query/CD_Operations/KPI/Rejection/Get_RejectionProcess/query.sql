SELECT DISTINCT
    Process AS value,
    Process AS label
FROM dbo.Defects
WHERE PlantKey = :PlantKey
  AND Enabled = 1
  AND RejectionType = :RejectionType
ORDER BY Process;
