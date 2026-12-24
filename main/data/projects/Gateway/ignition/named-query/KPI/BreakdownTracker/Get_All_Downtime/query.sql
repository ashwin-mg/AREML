SELECT
    SUM(
        CASE
            WHEN d.DowntimeSeconds IS NULL
                THEN DATEDIFF(SECOND, d.StartTime, GETDATE())
            ELSE d.DowntimeSeconds
        END / 60.0
    ) AS TotalDowntimeMinutes
FROM downtimetracker d
LEFT JOIN line l
    ON d.linekey = l.linekey
WHERE
    d.SectionKey = :SectionKey
    AND (
        d.SubSectionKey = :SubSectionKey
        OR (
            :SubSectionKey IS NULL
            AND d.SubSectionKey IS NULL
        )
    )
    AND d.linekey = :Line
    AND StartTime >= :ShiftStart
    AND StartTime <= :ShiftEnd
    AND Shift = :Shift
    AND (
        CASE
            WHEN d.DowntimeSeconds IS NULL
                THEN DATEDIFF(SECOND, d.StartTime, GETDATE())
            ELSE d.DowntimeSeconds
        END
    ) > 120
    AND (
        d.Parent IS NOT NULL
        OR NOT EXISTS (
            SELECT 1
            FROM DowntimeTracker c
            WHERE c.Parent = d.DowntimeID
        )
    )
