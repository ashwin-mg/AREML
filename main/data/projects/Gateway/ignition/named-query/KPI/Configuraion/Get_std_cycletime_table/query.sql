SELECT [ID] as ID
      ,[item_code] as Item_Code
      ,[mold_id] as Mold_ID
      ,[cycle_time] as CycleTime
      ,[cos_cycle_time] as COS_CycleTime
      ,[line_id] as Line_ID
      ,[bottle_neck] as BottleNeck
      ,[description] as Description
      ,[Negative_Plate] as NegPlate
      ,[Positive_Plate] as PosPlate
      ,[Positive_plate_per_battery] as [PosCount_Batt]
      ,[Negative_plate_per_battery] as [NegCount_Batt] 
      ,[Sector] as Sector
  FROM [AREML].[dbo].[ItemCodeToLine]