UPDATE dbo.PlannedScheduleType
SET enabled = 0,
    updatedby = :userName,
    updatetimestamp = GETDATE()
WHERE Id = :id;
