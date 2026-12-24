SELECT
	MaterialCode,
	SectionCode
FROM Material_Master_Data
WHERE MaterialCode IS NOT NULL
	  AND SectionCode IS NOT NULL
	  AND PlantKey = :plantkey