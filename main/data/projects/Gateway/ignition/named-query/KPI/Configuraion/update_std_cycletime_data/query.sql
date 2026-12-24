UPDATE [dbo].[ItemCodeToLine]
   SET [cycle_time] = :cycle_time,
   [cos_cycle_time] = :Cos_CycleTime,
   [bottle_neck] = :bottle_neck, 
   [updatedBy] = :username,
   [Negative_plate_per_battery] = :Negative_plate_per_battery,
   [Positive_plate_per_battery]=  :Positive_plate_per_battery , 
   [Positive_Plate]= :PositivePlate ,
   [Negative_Plate]= :NegativePlate 
   
where plant_id = :plant_id and line_id =:line_id and item_code = :item_code 