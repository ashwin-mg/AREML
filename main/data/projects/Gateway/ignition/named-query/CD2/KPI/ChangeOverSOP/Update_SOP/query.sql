UPDATE dbo.CD2_ChangeOverSOP
SET StopTimestamp = GETDATE()
WHERE Id = :SOPId;