IF EXISTS (
    SELECT 1
    FROM dbo.DowntimeSchedule
    WHERE PlantKey = :plant_id
      AND Line = :line
      AND MachineName = :machine
      AND [Type] = :type
      AND ActionDate = CAST(:actionDate AS DATE)
      AND enable = 1
)
BEGIN
    UPDATE dbo.DowntimeSchedule
    SET enable = 0,
        updatedby = :userName,
        updatetimestamp = GETDATE()
    WHERE PlantKey = :plant_id
      AND Line = :line
      AND MachineName = :machine
      AND [Type] = :type
      AND ActionDate = CAST(:actionDate AS DATE)
      AND enable = 1;

    INSERT INTO dbo.DowntimeSchedule (PlantKey, Line, MachineName, [Type], A, B, C, ActionDate, insertedby)
    VALUES (:plant_id, :line, :machine, :type, :A, :B, :C, CAST(:actionDate AS DATE), :userName);
END
ELSE
BEGIN
    INSERT INTO dbo.DowntimeSchedule (PlantKey, Line, MachineName, [Type], A, B, C, ActionDate, insertedby)
    VALUES (:plant_id, :line, :machine, :type, :A, :B, :C, CAST(:actionDate AS DATE), :userName);
END
