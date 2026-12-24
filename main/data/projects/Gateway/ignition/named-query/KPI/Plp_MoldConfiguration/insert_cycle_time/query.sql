INSERT INTO [dbo].[Plp_PlateProfileToCycleTime]
           ([paste_recipe]
           ,[plate_profile]
           ,[actual_running_speed(ppm)]
           ,[plant_id]
           ,[line_id]
           ,[section_type]
           ,[createdBy])
SELECT :paste_recipe,
       :plate_profile,
       :actual_running_speed,
       :plant_id,
       v.line_id,
       :section_type,
       :createdBy
FROM (
    SELECT 1 AS line_id, 'ASG Pasting' AS section_type
    UNION ALL SELECT 3, 'ASG Pasting'
    UNION ALL SELECT 4, 'ASG Pasting'
    UNION ALL
    SELECT 2, 'Expander Pasting'
) v
WHERE v.section_type = :section_type;
