UPDATE dbo.ChangeOverSOP
SET StopTimestamp = GETDATE()
WHERE Id = :SOPId;