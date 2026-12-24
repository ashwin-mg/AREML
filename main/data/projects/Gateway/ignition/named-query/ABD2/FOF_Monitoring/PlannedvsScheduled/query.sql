WITH FilteredTracker AS
(
    SELECT t.*
    FROM areml.dbo.DowntimeTracker t
    WHERE NOT EXISTS
    (
        SELECT 1
        FROM areml.dbo.DowntimeTracker p
        WHERE p.Parent = t.DowntimeID
    )
)

SELECT
    s.Line,
    s.ActionDate,
    s.Type AS ScheduleLossType,

    ISNULL(s.A, 0)
        + ISNULL(s.B, 0)
        + ISNULL(s.C, 0) AS ScheduledDowntimeMinutes,

    ISNULL(SUM(t.DowntimeSeconds), 0) / 60.0
        AS ActualDowntimeMinutes,

    ISNULL(SUM(t.DowntimeSeconds), 0) / 60.0
        - (
            ISNULL(s.A, 0)
            + ISNULL(s.B, 0)
            + ISNULL(s.C, 0)
          ) AS VarianceMinutes

FROM areml.dbo.DowntimeSchedule s

LEFT JOIN FilteredTracker t
    ON t.LineKey =
        CASE
            WHEN s.SectionKey = 2
                THEN TRY_CAST(s.Line AS INT) + 4
            ELSE TRY_CAST(s.Line AS INT)
        END

    AND t.SectionKey = s.SectionKey
    AND (
        t.SubSectionKey = s.SubSectionKey
        OR (
            t.SubSectionKey IS NULL
            AND s.SubSectionKey IS NULL
        )
    )

    AND t.StartTime >= DATEADD(
        MINUTE,
        370,
        CAST(s.ActionDate AS DATETIME)
    )

    AND t.StartTime < DATEADD(
        DAY,
        1,
        DATEADD(
            MINUTE,
            370,
            CAST(s.ActionDate AS DATETIME)
        )
    )

	AND UPPER(LTRIM(RTRIM(t.LossType))) =
	    UPPER(
	        LTRIM(RTRIM(
	            CASE s.Type
	                WHEN 'HandingOver'   THEN 'Shift Handover'
	                WHEN 'VariantChange' THEN 'Varient Change'
	                ELSE s.Type
	            END
	        ))
	    )

WHERE
    s.Enable = 1
    AND s.ActionDate = :ActionDate
    AND s.SectionKey = :SectionKey
    AND (
        s.SubSectionKey = :SubSectionKey
        OR (
            :SubSectionKey IS NULL
            AND s.SubSectionKey IS NULL
        )
    )


GROUP BY
    s.Line,
    s.SectionKey,
    s.SubSectionKey,
    s.ActionDate,
    s.Type,
    s.A,
    s.B,
    s.C

ORDER BY
    s.Line,
    s.Type;