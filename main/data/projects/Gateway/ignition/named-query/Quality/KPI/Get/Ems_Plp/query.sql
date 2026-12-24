SELECT sum(cast([machinetotal]+[utilitytotal]+[p_utilitytotal] as FLOAT ))
FROM dbo.formuladata
WHERE GroupName in ('OXIDE_PLANT', 'GRID_CASTING','PASTING', 'OVEN')
  AND Time_Stamp  =CAST(DATEADD(day, -1, GETDATE()) AS DATE)