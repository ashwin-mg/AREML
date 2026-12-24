
select Battery_Part_No, Created_Date as 'time_stamp' from Assembly_New
where shift = :shift and cast(Created_Date as date)= cast(:shiftStart as date) and Assembly_Line_Number like '%{entity}' order by Created_Date asc
