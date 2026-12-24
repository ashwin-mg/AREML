UPDATE  RejectionFaultCodes 
SET Enabled = 0
WHERE  FaultKey = :FaultKey and Enabled = 1