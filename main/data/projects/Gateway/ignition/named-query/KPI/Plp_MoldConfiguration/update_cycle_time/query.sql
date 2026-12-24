UPDATE [dbo].[Plp_PlateProfileToCycleTime]
	SET 
      [actual_running_speed(ppm)] = :actual_running_speed
      ,[updatedBy] = :updatedBy
  where plant_id = :plant_id,paste_recipe = :paste_recipe,plate_profile = :plate_profile,section_type = :section_type;
