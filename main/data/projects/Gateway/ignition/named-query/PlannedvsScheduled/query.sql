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
    ISNULL(s.A,0) + ISNULL(s.B,0) + ISNULL(s.C,0) AS ScheduledDowntimeMinutes,
    ISNULL(SUM(t.DowntimeSeconds),0) / 60.0 AS ActualDowntimeMinutes,
    ISNULL(SUM(t.DowntimeSeconds),0) / 60.0
      - (ISNULL(s.A,0) + ISNULL(s.B,0) + ISNULL(s.C,0)) AS VarianceMinutes

FROM areml.dbo.DowntimeSchedule s

LEFT JOIN FilteredTracker t
    ON t.LineKey = TRY_CAST(s.Line AS INT) + 4
   AND t.StartTime >= DATEADD(MINUTE,370,CAST(s.ActionDate AS DATETIME))
   AND t.StartTime <  DATEADD(DAY,1,DATEADD(MINUTE,370,CAST(s.ActionDate AS DATETIME)))

   AND UPPER(LTRIM(RTRIM(t.LossType))) =
       UPPER(
           CASE s.Type
			    WHEN 'Communication Meeting' THEN 'Communication Meeting'
			    WHEN 'Corking'              THEN 'Corking'
			    WHEN 'HandingOver'          THEN 'Shift Handover'
			    WHEN 'Holliday'             THEN 'Holliday'
			    WHEN 'JH'                   THEN 'JH'
			    WHEN 'No Schedule'          THEN 'No schedule'
			    WHEN 'PM'                   THEN 'PM'
			    WHEN 'TRAILS'               THEN 'TRAILS'
			    WHEN 'TypeChange'           THEN 'TypeChange'
			    WHEN 'VariantChange'        THEN 'Varient Change'
			    WHEN 'WeeklyMaintenance'    THEN 'WeeklyMaintenance'
			    ELSE s.Type
			END
       )

WHERE
    s.Enable = 1
    AND s.ActionDate = '2026-07-05'

GROUP BY
    s.Line,
    s.ActionDate,
    s.Type,
    s.A,
    s.B,
    s.C

ORDER BY
    s.Line,
    s.Type;