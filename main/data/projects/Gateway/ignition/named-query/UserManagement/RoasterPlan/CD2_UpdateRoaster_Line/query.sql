UPDATE CD2_ShiftSchedule
SET line = :line,
    Resp = REGEXP_REPLACE(Resp, '^[A-Z]+', :line)
WHERE emp_code = :Emp_code;
