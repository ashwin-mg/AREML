INSERT INTO dbo.Recipe_Details (
    LineKey, MachineKey, Class, Sub_Class, Recipe, MoldName,
    Category, CycleTime, Cavity, CreatedBy, PlantKey
)
VALUES (
    TRY_CAST(LTRIM(RTRIM(:line)) AS INT),
    :machine, :class, :sub_class, :recipe, :MoldName,
    :category, :cycletime, :cavity, :createdBy, :plant_id
);