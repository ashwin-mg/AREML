SELECT TOP (1)
    Class,
    Sub_Class,
    Category,
    Cavity,
    CycleTime
FROM dbo.Recipe_Details_Master
WHERE MoldName = :MoldName
  AND MachineName = :MachineName
  AND PlantKey = :plant_id
ORDER BY Revision DESC, CreatedDateTime DESC;
