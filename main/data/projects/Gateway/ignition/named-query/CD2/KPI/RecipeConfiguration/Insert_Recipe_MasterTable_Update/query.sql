BEGIN TRANSACTION;

INSERT INTO CD2_Recipe_Details_Master (
    MachineName, class, sub_class, MoldName,
    category, cycletime, cavity, 
    CreatedBy, CreatedDateTime, UpdatedBy, UpdatedDateTime, 
    plant, revision
)
SELECT 
    :machine, :class, :sub_class, :MoldName,
    :category, :cycletime, :cavity, 

    -- To handle the new records and revised records.
    COALESCE(CurrentLatest.CreatedBy, :username),
    COALESCE(CurrentLatest.CreatedDateTime, GETDATE()),
    
    -- Passing Null if it's new record (By Defualt 'UpdatedDateTime' take current time).
    CASE WHEN CurrentLatest.revision IS NOT NULL THEN :username ELSE NULL END,
    CASE WHEN CurrentLatest.revision IS NOT NULL THEN GETDATE() ELSE NULL END,
    
    :plant_id,
    COALESCE(CurrentLatest.revision, -1) + 1
FROM (
    SELECT 
        :machine  AS machine, 
        :MoldName AS MoldName
) AS source
LEFT JOIN (
    -- Find the highest revision number for this machine/mold combination
    SELECT MachineName, MoldName, MAX(revision) AS MaxRev
    FROM CD2_Recipe_Details_Master
    WHERE MachineName = :machine AND MoldName = :MoldName
    GROUP BY MachineName, MoldName
) AS LatestRev 
    ON source.machine = LatestRev.MachineName 
    AND source.MoldName = LatestRev.MoldName
LEFT JOIN CD2_Recipe_Details_Master AS CurrentLatest
    -- Fetch the actual data belonging to that highest revision
    ON CurrentLatest.MachineName = LatestRev.MachineName
    AND CurrentLatest.MoldName = LatestRev.MoldName
    AND CurrentLatest.revision = LatestRev.MaxRev
WHERE 
    -- For new records
    CurrentLatest.revision IS NULL 
    
    -- For revised records
    OR (
        (CurrentLatest.cycletime IS NULL AND :cycletime IS NOT NULL)
        OR (CurrentLatest.cycletime IS NOT NULL AND :cycletime IS NULL)
        OR (CurrentLatest.cycletime IS NOT NULL AND :cycletime IS NOT NULL AND CurrentLatest.cycletime <> :cycletime)

        OR (CurrentLatest.cavity IS NULL AND :cavity IS NOT NULL)
        OR (CurrentLatest.cavity IS NOT NULL AND :cavity IS NULL)
        OR (CurrentLatest.cavity IS NOT NULL AND :cavity IS NOT NULL AND CurrentLatest.cavity <> :cavity)
    );

-- If a row was inserted, update Recipe Details
IF @@ROWCOUNT > 0
BEGIN
    UPDATE RD
    SET
        RD.CycleTime = :cycletime,
        RD.Cavity = :cavity
    FROM CD2_Recipe_Details RD
    INNER JOIN CD2_Machines M
        ON RD.Machine = M.MachineKey
    WHERE
        REPLACE(M.MachineName,'-','') = :machine
        AND RD.MoldName = :MoldName;
END

COMMIT TRANSACTION;
 