SELECT 
	COUNT(DISTINCT(battery_serial_no)) as 'total_count'
FROM 
	dbo.assembly_new
WHERE
	assembly_line_number != '--' and assembly_line_number like '%'+:line and 
	cast(created_date as date)  = cast(:startDate as date) and shift = :shift 
GROUP BY 
	assembly_line_number