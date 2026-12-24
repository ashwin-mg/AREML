SELECT DISTINCT
    Process AS value,
    Process AS label
FROM dbo.Defects
WHERE Enabled = 1
  AND PlantKey = :plant_id
  AND Process IS NOT NULL
  AND Process <> ''
ORDER BY Process;
