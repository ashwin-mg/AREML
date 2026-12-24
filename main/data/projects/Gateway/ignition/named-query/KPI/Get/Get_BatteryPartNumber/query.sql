select distinct(Battery_part_no), assembly_line_number, created_date,row_id from dbo.assembly_new
where cast(created_date as date)=cast(:datetime as date)
and shift = :shift 
and assembly_line_number like'%'+ :line 
order by row_id asc