select Battery_part_no, count(distinct row_id) from assembly_new
where created_date > cast(:datetime as date)AND created_date < DATEADD(day, 1, cast(:datetime as date))
and shift = :shift 
and assembly_line_number like'Line 0'+ :line 
group by battery_part_no
