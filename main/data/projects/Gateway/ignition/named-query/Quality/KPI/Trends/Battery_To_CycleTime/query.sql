select  m.[ID],
    m.[battery_type],
    cast(m.[cycle_time]as int) as cycle_time,
    
    m.[line_id],
    p.[Itemcode],
    p.[Mold]  
FROM partNumbertoMoldMapping p
LEFT JOIN 
    [AREML].[dbo].[moldToLine] m
ON 
    m.battery_type = p.Mold
where line_id = {entity};
