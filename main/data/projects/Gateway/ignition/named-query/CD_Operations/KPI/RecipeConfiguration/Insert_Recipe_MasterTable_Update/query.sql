SET XACT_ABORT ON;

BEGIN TRANSACTION;

INSERT INTO dbo.Recipe_Details_Master (
    MachineName, Class, Sub_Class, MoldName,
    Category, CycleTime, Cavity,
    CreatedBy, CreatedDateTime, UpdatedBy, UpdatedDateTime,
    PlantKey, Revision
)
SELECT
    :machine, :class, :sub_class, :MoldName,
    :category, :cycletime, :cavity,
    COALESCE(CurrentLatest.CreatedBy, :username),
    COALESCE(CurrentLatest.CreatedDateTime, GETDATE()),
    CASE WHEN CurrentLatest.Revision IS NOT NULL THEN :username ELSE NULL END,
    CASE WHEN CurrentLatest.Revision IS NOT NULL THEN GETDATE() ELSE NULL END,
    :plant_id,
    COALESCE(CurrentLatest.Revision, -1) + 1
FROM (
    SELECT :machine AS machine, :MoldName AS MoldName, :plant_id AS PlantKey
) AS source
LEFT JOIN (
    SELECT PlantKey, MachineName, MoldName, MAX(Revision) AS MaxRev
    FROM dbo.Recipe_Details_Master
    WHERE PlantKey = :plant_id AND MachineName = :machine AND MoldName = :MoldName
    GROUP BY PlantKey, MachineName, MoldName
) AS LatestRev
    ON source.PlantKey = LatestRev.PlantKey
    AND source.machine = LatestRev.MachineName
    AND source.MoldName = LatestRev.MoldName
LEFT JOIN dbo.Recipe_Details_Master AS CurrentLatest
    ON CurrentLatest.PlantKey = LatestRev.PlantKey
    AND CurrentLatest.MachineName = LatestRev.MachineName
    AND CurrentLatest.MoldName = LatestRev.MoldName
    AND CurrentLatest.Revision = LatestRev.MaxRev
WHERE
    CurrentLatest.Revision IS NULL
    OR (
        (CurrentLatest.CycleTime IS NULL AND :cycletime IS NOT NULL)
        OR (CurrentLatest.CycleTime IS NOT NULL AND :cycletime IS NULL)
        OR (CurrentLatest.CycleTime IS NOT NULL AND :cycletime IS NOT NULL AND CurrentLatest.CycleTime <> :cycletime)
        OR (CurrentLatest.Cavity IS NULL AND :cavity IS NOT NULL)
        OR (CurrentLatest.Cavity IS NOT NULL AND :cavity IS NULL)
        OR (CurrentLatest.Cavity IS NOT NULL AND :cavity IS NOT NULL AND CurrentLatest.Cavity <> :cavity)
    );

IF @@ROWCOUNT > 0
BEGIN
    UPDATE RD
    SET
        RD.CycleTime = :cycletime,
        RD.Cavity = :cavity
    FROM dbo.Recipe_Details RD
    INNER JOIN dbo.Machines M
        ON RD.MachineKey = M.MachineKey
       AND M.PlantKey = RD.PlantKey
    WHERE RD.PlantKey = :plant_id
      AND REPLACE(M.MachineName, '-', '') = :machine
      AND RD.MoldName = :MoldName;
END

COMMIT TRANSACTION;