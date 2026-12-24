SELECT Line, MachineName, [Type], A, B, C, ActionDate
FROM dbo.DowntimeSchedule
WHERE enable = 1
  AND PlantKey = :plant_id
  AND (:date = ''
       OR :date IS NULL
       OR CAST(ActionDate AS DATE) = :date)
ORDER BY ActionDate DESC, Line ASC;
