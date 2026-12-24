SELECT 
    [Mobile No's] AS phonenumber, 
    [Emp.Name] AS emp_name
FROM CD2_ShiftSchedule
WHERE [{day}] != 'WW'
  AND [Resp.] LIKE '%' + :role + '%'
  AND CAST(entry_timestamp AS DATE) = (
      SELECT MAX(CAST(entry_timestamp AS DATE))
      FROM CD2_ShiftSchedule
  );
