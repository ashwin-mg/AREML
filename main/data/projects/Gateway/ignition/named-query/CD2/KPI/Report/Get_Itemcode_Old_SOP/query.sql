;WITH AllEvents AS (
    SELECT
        LineKey,
        MachineKey,
        Itemcode,
        EntryTimestamp,
        LAG(Itemcode) OVER (PARTITION BY LineKey, MachineKey ORDER BY EntryTimestamp) AS PrevItemcode
    FROM CD2_ChangeOverSOP
    WHERE EntryTimestamp < :startdatetime
),
ChangePoints AS (
    SELECT
        LineKey,
        MachineKey,
        Itemcode,
        EntryTimestamp
    FROM AllEvents
    WHERE PrevItemcode IS NULL
       OR PrevItemcode <> Itemcode
),
LastBeforeShift AS (
    SELECT *,
        ROW_NUMBER() OVER (
            PARTITION BY LineKey, MachineKey
            ORDER BY EntryTimestamp DESC
        ) AS rn
    FROM ChangePoints
    WHERE EntryTimestamp < :startdatetime
),
DuringShift AS (
    SELECT
        LineKey,
        MachineKey,
        Itemcode,
        EntryTimestamp
    FROM ChangePoints
    WHERE EntryTimestamp >= :startdatetime
      AND EntryTimestamp < :enddatetime
),
FirstDuringShift AS (
    SELECT
        LineKey,
        MachineKey,
        MIN(EntryTimestamp) AS FirstShiftTs
    FROM DuringShift
    GROUP BY
        LineKey,
        MachineKey
)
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
  AND NOT EXISTS (
        SELECT 1
        FROM FirstDuringShift f
        WHERE f.LineKey = lb.LineKey
          AND f.MachineKey = lb.MachineKey
          AND f.FirstShiftTs = :startdatetime
  )

UNION ALL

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