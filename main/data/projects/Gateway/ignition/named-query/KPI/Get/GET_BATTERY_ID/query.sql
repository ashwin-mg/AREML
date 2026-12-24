SELECT TOP (1) 
  cast([Battery_Part_No] as varchar)        
  FROM Assembly_New
  WHERE Assembly_Line_Number LIKE '%'+:line_number+'%' and cast(created_date as date) =cast(:shiftStart as date)
  ORDER BY row_id DESC