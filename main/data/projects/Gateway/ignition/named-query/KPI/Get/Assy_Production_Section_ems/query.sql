select (SELECT COUNT(DISTINCT battery_serial_no) AS ProductionCount
FROM assembly_new
WHERE cast(created_date as date) = cast(dateadd(day, -1, getdate()) as date) and shift = 'C')
 + 
 (SELECT COUNT(DISTINCT battery_serial_no) AS ProductionCount
FROM assembly_new
WHERE cast(created_date as date) =  cast(getdate() as date) and (shift like '%A%' or shift like '%B%'))
as productionCount