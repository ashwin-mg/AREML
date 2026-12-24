With Lines AS
(
    SELECT 'Line 01' AS Assembly_Line_Number
    UNION ALL SELECT 'Line 02'
    UNION ALL SELECT 'Line 03'
    UNION ALL SELECT 'Line 04'
    UNION ALL SELECT 'Line 05'
    UNION ALL SELECT 'Line 06'
    UNION ALL SELECT 'Line 07'
    UNION ALL SELECT 'Line 08'
),
CTE AS
(
    SELECT
        Assembly_Line_Number,
        Battery_Part_No,
        Created_Date
    FROM Assembly_New
    WHERE Created_Date >= :startDate
      AND Created_Date <= :endDate
      AND Assembly_Line_Number IN
      (
          'Line 01',
          'Line 02',
          'Line 03',
          'Line 04',
          'Line 05',
          'Line 06',
          'Line 07',
          'Line 08'
      )
),

BatteryData AS
(
    SELECT
        C.Assembly_Line_Number,
        C.Created_Date,
        ISNULL(I.Mold_ID, 'No Record') AS Mold_ID,
        NULLIF(LTRIM(RTRIM(I.Sector)), '') AS Sector
    FROM CTE C
    LEFT JOIN ItemCodeToLine I
        ON I.item_code = C.Battery_Part_No
),

-- Distinct molds that ran
RunningMolds AS
(
    SELECT DISTINCT
        Assembly_Line_Number,
        Mold_ID
    FROM BatteryData
),

-- Distinct sectors that ran
RunningSectors AS
(
    SELECT DISTINCT
        Assembly_Line_Number,
        Sector
    FROM BatteryData
    WHERE Sector IS NOT NULL
),

-- Detect mold changes
MoldChanges AS
(
    SELECT
        *,
        LAG(Mold_ID) OVER
        (
            PARTITION BY Assembly_Line_Number
            ORDER BY Created_Date
        ) AS PrevMold
    FROM BatteryData
),

-- Count changeovers per mold
ChangeCounts AS
(
    SELECT
        Assembly_Line_Number,
        Mold_ID,
        COUNT(*) AS ChangeCount
    FROM MoldChanges
    WHERE PrevMold IS NOT NULL
      AND PrevMold <> Mold_ID
    GROUP BY
        Assembly_Line_Number,
        Mold_ID
)

SELECT
    L.Assembly_Line_Number AS [Line],

    ISNULL
    (
        STRING_AGG
        (
            CASE
                WHEN ISNULL(CC.ChangeCount, 0) = 0
                    THEN RM.Mold_ID
                ELSE
                    CONCAT(RM.Mold_ID, '(', CC.ChangeCount, ')')
            END,
            ', '
        ),
        '-'
    ) AS [Mold],

    ISNULL
    (
        (
            SELECT STRING_AGG(Sector, ', ')
            FROM
            (
                SELECT DISTINCT Sector
                FROM RunningSectors RS
                WHERE RS.Assembly_Line_Number = L.Assembly_Line_Number
            ) X
        ),
        '-'
    ) AS [Sectors],

    ISNULL(COUNT(RM.Mold_ID), 0) AS [Mold Count],

    ISNULL(SUM(CC.ChangeCount), 0) AS [Change Over Count]

FROM Lines L

LEFT JOIN RunningMolds RM
    ON L.Assembly_Line_Number = RM.Assembly_Line_Number

LEFT JOIN ChangeCounts CC
    ON RM.Assembly_Line_Number = CC.Assembly_Line_Number
   AND RM.Mold_ID = CC.Mold_ID

GROUP BY
    L.Assembly_Line_Number

ORDER BY
    L.Assembly_Line_Number;