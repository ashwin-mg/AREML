select avg(bunch_wt_op/bunch_qty) as plpValue from {tableName} 
where cast(:endDate as date) = cast(datetime as date) and (time between cast(:startDate as time) and cast(:endDate as time)) 
