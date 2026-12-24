SELECT 
	  [cos_cycle_time] as 'cycle_time'
	  ,[cycle_time] as 'bottle_neck_cycle_time'
      ,[mold_id]
	 
	  ,[item_code] as Itemcode    
  FROM [AREML].[dbo].[ItemCodeToLine]
  where line_id = {entity};