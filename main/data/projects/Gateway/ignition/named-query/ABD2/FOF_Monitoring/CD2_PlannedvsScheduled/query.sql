SELECT
    s.Line,
    s.MachineName,
    s.ActionDate,
    s.Type AS ScheduleLossType,
 
    ISNULL(s.A, 0) + ISNULL(s.B, 0) + ISNULL(s.C, 0)
        AS ScheduledDowntimeMinutes,
 
    ISNULL(SUM(t.DowntimeSeconds), 0) / 60.0
        AS ActualDowntimeMinutes,
 
    (ISNULL(SUM(t.DowntimeSeconds), 0) / 60.0)
        - (ISNULL(s.A, 0) + ISNULL(s.B, 0) + ISNULL(s.C, 0))
        AS VarianceMinutes
 
FROM areml.dbo.CD2_DowntimeSchedule s
 
LEFT JOIN areml.dbo.CD2_DowntimeTracker t
    ON t.LineKey = TRY_CAST(s.Line AS INT)
 
    -- Match Machine
    AND UPPER(LTRIM(RTRIM(t.Machine))) =
        UPPER(LTRIM(RTRIM(s.MachineName)))
 
    -- Production Day (06:10 AM to next day 06:10 AM)
    AND t.StartTime >= DATEADD(MINUTE, 370, CAST(s.ActionDate AS DATETIME))
    AND t.StartTime < DATEADD(DAY, 1,
                              DATEADD(MINUTE, 370, CAST(s.ActionDate AS DATETIME)))
 
    -- Match Loss Type
    AND UPPER(LTRIM(RTRIM(t.LossType))) =
        UPPER(
            CASE s.Type
                WHEN 'Communication Meeting' THEN 'Communication Meeting'
                WHEN 'Corking'               THEN 'Corking'
                WHEN 'HandingOver'           THEN 'Shift Handover'
                WHEN 'Holliday'              THEN 'Holliday'
                WHEN 'JH'                    THEN 'JH'
                WHEN 'No Schedule'           THEN 'No schedule'
                WHEN 'PM'                    THEN 'PM'
                WHEN 'TRAILS'                THEN 'TRAILS'
                WHEN 'TypeChange'            THEN 'TypeChange'
                WHEN 'VariantChange'         THEN 'Varient Change'
                WHEN 'WeeklyMaintenance'     THEN 'WeeklyMaintenance'
                ELSE s.Type
            END
        )
    AND (
        t.parent IS NOT NULL
        OR NOT EXISTS (
             SELECT 1
             FROM areml.dbo.CD2_DowntimeTracker C
             WHERE c.parent = t.DowntimeID
        )
    )
 
WHERE
    s.Enable = 1
    AND s.ActionDate = :ActionDate
 
GROUP BY
    s.Line,
    s.MachineName,
    s.ActionDate,
    s.Type,
    s.A,
    s.B,
    s.C
 
ORDER BY
    s.Line,
    s.MachineName,
    s.Type;