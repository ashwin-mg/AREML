SELECT 
    -1 AS value,
    'All Lines' AS label
UNION ALL
select Linekey as value , ltrim(rtrim(linename)) as label from cd2_line