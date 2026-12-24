SELECT bottle_neck as Bottle_neck from ItemCodeToLine 
where line_id = :lineId and item_code = :itemCode
