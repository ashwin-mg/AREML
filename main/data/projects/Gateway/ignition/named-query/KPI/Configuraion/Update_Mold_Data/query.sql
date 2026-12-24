UPDATE [dbo].[moldToLine]
   SET [cycle_time] = :cycle_time
where plant_id = :plantID and line_id =:lineID and battery_type = :mold;