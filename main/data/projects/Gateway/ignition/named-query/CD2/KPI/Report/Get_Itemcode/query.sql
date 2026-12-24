
;WITH MappedEvents AS
(
    -- Map log machine names to CD2_Machines
    SELECT
        m.LineKey,
        m.MachineKey,
        l.next_item_code AS Itemcode,
        l.EntryTimestamp,
        l.ID
    FROM CD2_ChangeOver_SOP_Logs l

    INNER JOIN CD2_Line cl
        ON cl.LineKey = l.line
        AND cl.PlantKey = TRY_CONVERT(INT, l.plant)

    INNER JOIN CD2_Machines m
        ON m.LineKey = cl.LineKey
        AND REPLACE(
                UPPER(LTRIM(RTRIM(m.MachineName))),
                '-', ''
            )
            =
            REPLACE(
                UPPER(LTRIM(RTRIM(l.machine))),
                '-', ''
            )

    WHERE l.EntryTimestamp < :enddatetime
),

AllEvents AS
(
    SELECT
        LineKey,
        MachineKey,
        Itemcode,
        EntryTimestamp,
        ID,

        LAG(Itemcode) OVER
        (
            PARTITION BY LineKey, MachineKey
            ORDER BY EntryTimestamp, ID
        ) AS PrevItemcode

    FROM MappedEvents
),

ChangePoints AS
(
    SELECT
        LineKey,
        MachineKey,
        Itemcode,
        EntryTimestamp,
        ID
    FROM AllEvents
    WHERE PrevItemcode IS NULL
       OR PrevItemcode <> Itemcode
       OR (PrevItemcode IS NULL AND Itemcode IS NOT NULL)
       OR (PrevItemcode IS NOT NULL AND Itemcode IS NULL)
),

LastBeforeShift AS
(
    SELECT
        *,
        ROW_NUMBER() OVER
        (
            PARTITION BY LineKey, MachineKey
            ORDER BY EntryTimestamp DESC, ID DESC
        ) AS rn

    FROM ChangePoints
    WHERE EntryTimestamp < :startdatetime
),

DuringShift AS
(
    SELECT
        LineKey,
        MachineKey,
        Itemcode,
        EntryTimestamp,
        ID

    FROM ChangePoints
    WHERE EntryTimestamp >= :startdatetime
      AND EntryTimestamp < :enddatetime
),

FirstDuringShift AS
(
    SELECT
        LineKey,
        MachineKey,
        MIN(EntryTimestamp) AS FirstShiftTs

    FROM DuringShift

    GROUP BY
        LineKey,
        MachineKey
)

-- Previous Itemcode before reporting period
SELECT
    cl.LineName,
    cm.MachineName,
    lb.Itemcode,
    lb.EntryTimestamp

FROM LastBeforeShift lb

LEFT JOIN CD2_Line cl
    ON cl.LineKey = lb.LineKey

LEFT JOIN CD2_Machines cm
    ON cm.MachineKey = lb.MachineKey

WHERE lb.rn = 1

AND NOT EXISTS
(
    SELECT 1
    FROM FirstDuringShift f

    WHERE f.LineKey = lb.LineKey
      AND f.MachineKey = lb.MachineKey
      AND f.FirstShiftTs = :startdatetime
)

UNION ALL

-- Itemcode changes during reporting period
SELECT
    cl.LineName,
    cm.MachineName,
    ds.Itemcode,
    ds.EntryTimestamp

FROM DuringShift ds

LEFT JOIN CD2_Line cl
    ON cl.LineKey = ds.LineKey

LEFT JOIN CD2_Machines cm
    ON cm.MachineKey = ds.MachineKey

ORDER BY
    LineName,
    MachineName,
    EntryTimestamp;
 