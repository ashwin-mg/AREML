SELECT part_number as partnumber,
	   plate_type as platetype,
	   max_value as maxvalue,
	   mean_value as meanvalue
FROM PLP_Mst_PlateTypes
WHERE plate_type = :recipetype AND line_number = :linekey
AND enabled = 1