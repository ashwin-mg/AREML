WITH RecipeHistory AS
(
    SELECT
        PlantKey, MachineName, MoldName, CycleTime, Cavity, Revision,
        CreatedBy, CreatedDateTime, UpdatedBy, UpdatedDateTime,
        LAG(CycleTime) OVER (PARTITION BY PlantKey, MachineName, MoldName ORDER BY Revision) AS prev_cycletime,
        LAG(Cavity) OVER (PARTITION BY PlantKey, MachineName, MoldName ORDER BY Revision) AS prev_cavity
    FROM dbo.Recipe_Details_Master
    WHERE PlantKey = :plant_id
),
FinalData AS
(
    SELECT
        RH.PlantKey AS Plant,
        L.LineName AS Line,
        RH.MachineName AS Machine,
        RH.MoldName AS "Mold Name",
        RH.CycleTime AS "Cycle Time",
        RH.Cavity AS Cavity,
        RH.Revision AS Revision,
        RH.CreatedBy AS "Created By",
        RH.CreatedDateTime AS "Created Date",
        RH.UpdatedBy AS "Updated By",
        RH.UpdatedDateTime AS "Updated Date",
        C.FieldName AS "Field Name",
        C.OldValue AS "Old Value",
        C.NewValue AS "New Value"
    FROM RecipeHistory RH
    CROSS APPLY
    (
        VALUES
        (
            'Cycle Time',
            CAST(RH.prev_cycletime AS VARCHAR(50)),
            CAST(RH.CycleTime AS VARCHAR(50)),
            CASE WHEN ISNULL(RH.prev_cycletime, -1) <> ISNULL(RH.CycleTime, -1) THEN 1 ELSE 0 END
        ),
        (
            'Cavity',
            CAST(RH.prev_cavity AS VARCHAR(50)),
            CAST(RH.Cavity AS VARCHAR(50)),
            CASE WHEN ISNULL(RH.prev_cavity, -1) <> ISNULL(RH.Cavity, -1) THEN 1 ELSE 0 END
        )
    ) C(FieldName, OldValue, NewValue, IsChanged)
    LEFT JOIN dbo.Machines M
        ON REPLACE(M.MachineName, '-', '') = REPLACE(RH.MachineName, '-', '')
       AND M.PlantKey = RH.PlantKey
    LEFT JOIN dbo.Line L
        ON L.LineKey = M.LineKey
       AND L.PlantKey = M.PlantKey
    WHERE C.IsChanged = 1
)
SELECT
    ROW_NUMBER() OVER (ORDER BY Machine, "Mold Name", Revision, "Field Name") AS "Sl. No",
    Plant, Line, Machine, "Mold Name", "Cycle Time", Cavity, Revision,
    "Created By", "Created Date", "Updated By", "Updated Date",
    "Field Name", "Old Value", "New Value"
FROM FinalData
ORDER BY
    Machine,
    "Mold Name",
    Revision,
    CASE
        WHEN "Field Name" = 'Cycle Time' THEN 1
        WHEN "Field Name" = 'Cavity' THEN 2
    END;