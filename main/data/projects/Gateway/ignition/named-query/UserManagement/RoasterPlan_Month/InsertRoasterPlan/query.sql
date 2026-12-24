UPDATE RoasterPlan
SET active = 0,
    UpdatedBy = :userName,
    updatetimestamp = SYSDATETIME()
WHERE shift = :shift
  AND linekey = :lineKey
  AND empNo = :empNo
  AND effectiveFrom = :effectiveFrom
  AND active = 1;

-- Insert new record (active defaults to 1)
INSERT INTO RoasterPlan 
(shift, linekey, empNo, empName, empRole, InsertedBy, effectiveFrom)
VALUES 
(:shift, :lineKey, :empNo, :empName, :empRole, :userName, :effectiveFrom);