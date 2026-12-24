UPDATE dbo.Recipe_Details
SET enabled = 0
WHERE ID = :id
  AND PlantKey = :plant_id;
