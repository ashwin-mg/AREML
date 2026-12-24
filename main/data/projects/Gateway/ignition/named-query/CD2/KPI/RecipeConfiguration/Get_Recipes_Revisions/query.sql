WITH RecipeHistory AS
(
    SELECT
        plant,
        MachineName,
        MoldName,
        cycletime,
        cavity,
        revision,
        createdby,
        createddatetime,
        updatedBy,
        updatedDatetime,

        LAG(cycletime) OVER
        (
            PARTITION BY MachineName, MoldName
            ORDER BY revision
        ) AS prev_cycletime,

        LAG(cavity) OVER
        (
            PARTITION BY MachineName, MoldName
            ORDER BY revision
        ) AS prev_cavity

    FROM CD2_Recipe_Details_Master
),

FinalData AS
(
    SELECT
        RH.plant AS Plant,
        L.LineName AS Line,
        RH.MachineName AS Machine,
        RH.MoldName AS "Mold Name",
        RH.cycletime AS "Cycle Time",
        RH.cavity AS Cavity,
        RH.revision AS Revision,

        RH.createdby AS "Created By",
        RH.createddatetime AS "Created Date",
        RH.updatedBy AS "Updated By",
        RH.updatedDatetime AS "Updated Date",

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
            CAST(RH.cycletime AS VARCHAR(50)),
            CASE
                WHEN ISNULL(RH.prev_cycletime,-1) <>
                     ISNULL(RH.cycletime,-1)
                THEN 1
                ELSE 0
            END
        ),

        (
            'Cavity',
            CAST(RH.prev_cavity AS VARCHAR(50)),
            CAST(RH.cavity AS VARCHAR(50)),
            CASE
                WHEN ISNULL(RH.prev_cavity,-1) <>
                     ISNULL(RH.cavity,-1)
                THEN 1
                ELSE 0
            END
        )

    ) C(FieldName, OldValue, NewValue, IsChanged)

    LEFT JOIN CD2_Machines M
        ON REPLACE(M.MachineName,'-','') =
           REPLACE(RH.MachineName,'-','')

    LEFT JOIN CD2_Line L
        ON L.LineKey = M.LineKey

    WHERE C.IsChanged = 1
)

SELECT
    ROW_NUMBER() OVER
    (
        ORDER BY Machine, "Mold Name", Revision, "Field Name"
    ) AS "Sl. No",

    Plant,
    Line,
    Machine,
    "Mold Name",
    "Cycle Time",
    Cavity,
    Revision,

    "Created By",
    "Created Date",
    "Updated By",
    "Updated Date",

    "Field Name",
    "Old Value",
    "New Value"

FROM FinalData

ORDER BY
    Machine,
    "Mold Name",
    Revision,
    CASE
        WHEN "Field Name" = 'Cycle Time, Cavity' THEN 1
        WHEN "Field Name" = 'Cycle Time' THEN 2
        WHEN "Field Name" = 'Cavity' THEN 3
    END;