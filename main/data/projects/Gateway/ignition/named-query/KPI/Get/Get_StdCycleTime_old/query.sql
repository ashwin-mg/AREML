select p.itemcode,line_id, cycle_time from partnumbertomoldmapping p 
inner join moldtoline m on p.mold = m.battery_type
where line_id = :line_id and itemcode = :item_code