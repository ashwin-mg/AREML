SELECT [type] AS [Type], Id AS id
FROM dbo.PlannedScheduleType
WHERE enabled = 1
  AND PlantKey = :plant_id;
