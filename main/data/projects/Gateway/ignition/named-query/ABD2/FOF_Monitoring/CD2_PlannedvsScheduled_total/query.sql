SELECT
(
    SELECT SUM(ISNULL(A,0) + ISNULL(B,0) + ISNULL(C,0))
    FROM areml.dbo.CD2_DowntimeSchedule
    WHERE Enable = 1
      AND CAST(ActionDate AS DATE) = CAST(:ActionDate AS DATE)
) AS ScheduledDowntimeMinutes,
 
(
    SELECT ISNULL(SUM(DowntimeSeconds),0) / 60.0
    FROM areml.dbo.CD2_DowntimeTracker dt
    WHERE StartTime >= DATEADD(MINUTE,370,CAST(:ActionDate AS DATETIME))
      AND StartTime < DATEADD(DAY,1,
                              DATEADD(MINUTE,370,CAST(:ActionDate AS DATETIME)))
      AND LossType IN
      (
          'Communication Meeting',
          'Corking',
          'Shift Handover',
          'Holliday',
          'JH',
          'No schedule',
          'PM',
          'TRAILS',
          'TypeChange',
          'Varient Change',
          'WeeklyMaintenance'
      )
      AND( 
         dt.Parent IS NOT NULL
         OR NOT EXISTS(
              SELECT 1 
              FROM areml.dbo.CD2_DowntimeTracker C
              WHERE c.parent = dt.DowntimeID
              )
       )
) AS ActualDowntimeMinutes;