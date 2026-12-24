select item_code,line_id, cycle_time,mold_id from ItemCodeToLine 

where line_id = :line_id and item_code = :item_code