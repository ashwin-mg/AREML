SELECT 
	COUNT(DISTINCT(battery_serial_no)) as 'total_count'
FROM 
	dbo.assembly_new
WHERE
	assembly_line_number != '--' and assembly_line_number like '%'+:line and 
	created_date >= :startDate
  	AND created_date < :endDate
GROUP BY 
	assembly_line_number