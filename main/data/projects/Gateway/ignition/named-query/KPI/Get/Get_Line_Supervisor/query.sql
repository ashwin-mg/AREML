  select emp_name, emp_code, grade, line from shiftMonthSchedule
  where [{day_column}] LIKE '%' + :shift + '%' AND line LIKE '%' + :line + '%'
  AND grade LIKE '%SE%'