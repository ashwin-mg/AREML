MERGE CD2_Recipe_Details_Master AS target
USING (
    SELECT
        :machine   AS machine,
        :MoldName  AS MoldName
) AS source
ON (
    target.MachineName  = source.machine
    AND target.MoldName = source.MoldName
)
WHEN MATCHED THEN
    UPDATE SET 
        target.class     = :class,
        target.sub_class = :sub_class,
        target.category  = :category,
        target.cycletime = :cycletime,
        target.cavity    = :cavity,
        target.createdby = :createdBy,
        target.plant     = :plant_id
WHEN NOT MATCHED THEN
    INSERT (
        MachineName , class, sub_class, MoldName,
        category, cycletime, cavity, createdby, plant
    )
    VALUES (
        :machine, :class, :sub_class, :MoldName,
        :category, :cycletime, :cavity, :createdBy, :plant_id
    );
