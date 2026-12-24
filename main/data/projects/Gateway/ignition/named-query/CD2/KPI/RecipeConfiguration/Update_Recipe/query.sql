BEGIN TRANSACTION;

-- Insert a new revision into the master table
INSERT INTO CD2_Recipe_Details_Master
(
    MachineName,
    class,
    sub_class,
    MoldName,
    category,
    cycletime,
    cavity,
    CreatedBy,
    CreatedDateTime,
    UpdatedBy,
    UpdatedDateTime,
    plant,
    revision
)
SELECT
    REPLACE(M.MachineName, '-', '') AS MachineName,
    RD.class,
    :sub_class,
    :MoldName,
    :category,
    :cycletime,
    :cavity,
    COALESCE(Latest.CreatedBy, RD.CreatedBy),
    COALESCE(Latest.CreatedDateTime, RD.CreatedDateTime),
    :username,
    GETDATE(),
    RD.plant,
    ISNULL(Latest.revision, -1) + 1
FROM CD2_Recipe_Details RD
INNER JOIN CD2_Machines M
    ON RD.Machine = M.MachineKey

OUTER APPLY
(
    SELECT TOP 1
        revision,
        CreatedBy,
        CreatedDateTime
    FROM CD2_Recipe_Details_Master
    WHERE MachineName = REPLACE(M.MachineName, '-', '')
      AND MoldName = RD.MoldName
    ORDER BY revision DESC
) Latest

WHERE RD.ID = :id;

-- Update the current recipe in the config table
UPDATE CD2_Recipe_Details
SET
    CycleTime = :cycletime,
    Cavity = :cavity,
    MoldName = :MoldName,
    Sub_Class = :sub_class,
    Category = :category,
    Recipe = :recipe,
    UpdatedBy = :username,
    UpdatedDateTime = GETDATE()
WHERE ID = :id;

COMMIT TRANSACTION;