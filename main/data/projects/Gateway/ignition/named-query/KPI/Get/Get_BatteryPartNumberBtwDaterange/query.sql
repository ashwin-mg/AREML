SELECT DISTINCT 
    Battery_part_no
FROM dbo.assembly_new
WHERE created_date >= :startDate
  AND created_date < :endDate
  AND assembly_line_number LIKE '%' + :line