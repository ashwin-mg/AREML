SET XACT_ABORT ON;

BEGIN TRANSACTION;

INSERT INTO dbo.Recipe_Details_Master
(
    MachineName, Class, Sub_Class, MoldName, Category, CycleTime, Cavity,
    CreatedBy, CreatedDateTime, UpdatedBy, UpdatedDateTime, PlantKey, Revision
)
SELECT
    REPLACE(M.MachineName, '-', ''),
    RD.Class,
    :sub_class,
    :MoldName,
    :category,
    :cycletime,
    :cavity,
    COALESCE(Latest.CreatedBy, RD.CreatedBy),
    COALESCE(Latest.CreatedDateTime, RD.CreatedDateTime),
    :username,
    GETDATE(),
    RD.PlantKey,
    ISNULL(Latest.Revision, -1) + 1
FROM dbo.Recipe_Details RD
INNER JOIN dbo.Machines M
    ON RD.MachineKey = M.MachineKey
   AND M.PlantKey = RD.PlantKey
OUTER APPLY
(
    SELECT TOP 1 Revision, CreatedBy, CreatedDateTime
    FROM dbo.Recipe_Details_Master
    WHERE MachineName = REPLACE(M.MachineName, '-', '')
      AND MoldName = RD.MoldName
      AND PlantKey = RD.PlantKey
    ORDER BY Revision DESC
) Latest
WHERE RD.ID = :id
  AND RD.PlantKey = :plant_id;

UPDATE dbo.Recipe_Details
SET
    CycleTime = :cycletime,
    Cavity = :cavity,
    MoldName = :MoldName,
    Sub_Class = :sub_class,
    Category = :category,
    Recipe = :recipe,
    UpdatedBy = :username,
    UpdatedDateTime = GETDATE()
WHERE ID = :id
  AND PlantKey = :plant_id;

COMMIT TRANSACTION;