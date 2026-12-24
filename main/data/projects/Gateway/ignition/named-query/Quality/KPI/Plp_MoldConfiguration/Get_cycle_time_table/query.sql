SELECT [ID] as ID
      ,[paste_recipe] as Paste_Recipe
      ,[plate_profile] as Plate_Profile
      ,[actual_running_speed(ppm)] as Actual_Running_Speed
      ,[line_id] as Line_Id
      ,[section_type] as Section_Type
  FROM [AREML].[dbo].[Plp_PlateProfileToCycleTime]