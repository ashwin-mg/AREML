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
    SELECT SUM(ISNULL(A, 0) + ISNULL(B, 0) + ISNULL(C, 0))
    FROM areml.dbo.DowntimeSchedule
    WHERE Enable = 1
      AND CAST(ActionDate AS DATE) = CAST(:ActionDate AS DATE)
      AND SectionKey = :SectionKey
      AND (
            SubSectionKey = :SubSectionKey
            OR (
                :SubSectionKey IS NULL
                AND SubSectionKey IS NULL
            )
          )
) AS ScheduledDowntimeMinutes,

(
    SELECT ISNULL(SUM(t.DowntimeSeconds), 0) / 60.0
    FROM FilteredTracker t
    WHERE t.StartTime >= DATEADD(
              MINUTE,
              370,
              CAST(:ActionDate AS DATETIME)
          )
      AND t.StartTime < DATEADD(
              DAY,
              1,
              DATEADD(
                  MINUTE,
                  370,
                  CAST(:ActionDate AS DATETIME)
              )
          )
      AND t.losstype is not NULL
      AND t.SectionKey = :SectionKey
      AND (
            t.SubSectionKey = :SubSectionKey
            OR (
                :SubSectionKey IS NULL
                AND t.SubSectionKey IS NULL
            )
          )
) AS ActualDowntimeMinutes;