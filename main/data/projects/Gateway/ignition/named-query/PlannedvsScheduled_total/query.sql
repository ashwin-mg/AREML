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
(
    SELECT SUM(ISNULL(A,0) + ISNULL(B,0) + ISNULL(C,0))
    FROM areml.dbo.DowntimeSchedule
    WHERE Enable = 1
      AND Line = :Line
      AND CAST(ActionDate AS DATE) = CAST(:ActionDate AS DATE)
) AS ScheduledDowntimeMinutes,

(
    SELECT ISNULL(SUM(DowntimeSeconds),0) / 60.0
    FROM FilteredTracker
    WHERE LineKey = TRY_CAST(:Line AS INT) + 4
      AND StartTime >= DATEADD(MINUTE,370,CAST(:ActionDate AS DATETIME))
      AND StartTime <  DATEADD(DAY,1,DATEADD(MINUTE,370,CAST(:ActionDate AS DATETIME)))
      AND losstype IN
      (
          'Communication Meeting',
          'Corking',
          'HandingOver',
          'Holliday',
          'JH',
          'No Schedule',
          'PM',
          'TRAILS',
          'TypeChange',
          'VariantChange',
          'WeeklyMaintenance'
      )
) AS ActualDowntimeMinutes;