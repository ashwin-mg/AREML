select top 1 emp_name, emp_code, grade, line,[{day}] from shiftMonthSchedule
where  [{day}]   LIKE '%' + :shift_code  + '%' AND line LIKE '%' +  :line  + '%' AND month = :month and enabled = 1
ORDER BY entry_timestamp DESC
--AND grade not LIKE '%M%'