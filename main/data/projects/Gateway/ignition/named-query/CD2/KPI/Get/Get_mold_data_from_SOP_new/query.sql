DECLARE @ShiftStart DATETIME = :starttime;
DECLARE @ShiftEnd   DATETIME = :endtime;

WITH changeovers AS
(
    SELECT
        s.ID,
        s.next_mold AS MoldName,
        s.EntryTimestamp,
        s.endTime
    FROM CD2_ChangeOver_SOP_Logs s
    JOIN CD2_Line l
        ON l.LineKey = s.Line
    JOIN CD2_Machines m
        ON REPLACE(m.MachineName, '-', '') = s.Machine
    WHERE m.MachineID = :machineID
      AND l.LineName = :lineName
      AND s.EntryTimestamp < @ShiftEnd
),

previous_mold AS
(
    SELECT TOP 1
        MoldName
    FROM changeovers
    WHERE endTime <= @ShiftStart
    ORDER BY endTime DESC
),

shift_changeovers AS
(
    SELECT
        ID,
        MoldName,
        EntryTimestamp,
        endTime
    FROM changeovers
    WHERE EntryTimestamp >= @ShiftStart
      AND EntryTimestamp < @ShiftEnd
),

mold_periods AS
(
    SELECT
        p.MoldName,
        @ShiftStart AS mold_start,

        (
            SELECT MIN(c.EntryTimestamp)
            FROM shift_changeovers c
        ) AS mold_end

    FROM previous_mold p

    UNION ALL

    SELECT
        c.MoldName,
        c.endTime AS mold_start,

        (
            SELECT MIN(c2.EntryTimestamp)
            FROM shift_changeovers c2
            WHERE c2.EntryTimestamp > c.EntryTimestamp
        ) AS mold_end

    FROM shift_changeovers c
),

valid_periods AS
(
    SELECT
        MoldName,

        CASE
            WHEN mold_start < @ShiftStart
                THEN @ShiftStart
            ELSE mold_start
        END AS starttime,

        CASE
            WHEN mold_end IS NULL
                 OR mold_end > @ShiftEnd
                THEN @ShiftEnd
            ELSE mold_end
        END AS endtime

    FROM mold_periods

    WHERE mold_start < @ShiftEnd
),

ordered_periods AS
(
    SELECT
        MoldName,
        starttime,
        endtime,

        LAG(MoldName) OVER
        (
            ORDER BY starttime
        ) AS previous_mold

    FROM valid_periods
),

mold_groups AS
(
    SELECT
        MoldName,
        starttime,
        endtime,

        SUM
        (
            CASE
                WHEN previous_mold = MoldName
                    THEN 0
                ELSE 1
            END
        ) OVER
        (
            ORDER BY starttime
            ROWS UNBOUNDED PRECEDING
        ) AS mold_group

    FROM ordered_periods
)

SELECT
    MAX(MoldName) AS mold_name,
    MIN(starttime) AS starttime,
    MAX(endtime) AS endtime,

    SUM
    (
        DATEDIFF(
            MINUTE,
            starttime,
            endtime
        )
    ) AS runtime

FROM mold_groups

WHERE endtime > starttime

GROUP BY mold_group

ORDER BY starttime;