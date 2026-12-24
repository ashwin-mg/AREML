-- Author: SAK
-- Date: 14/08/2025
-- Updated: 
-- Update Date:
-- The Query is used to check if the item to mold data added or uploaded is already present in the system. 

SELECT  count(*) from itemcodetoline where 
plant_id = :plant_Id and line_id = :line_Id and item_code = :item_code 