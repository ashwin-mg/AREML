SELECT TOP 1 
    emp_name, emp_code, grade, line, [{day}]
FROM shiftMonthSchedule
WHERE [{day}] LIKE '%' + :shift_code + '%'
  AND month = :month 
  AND enabled = 1
  AND grade LIKE '%M%'
ORDER BY entry_timestamp DESC;