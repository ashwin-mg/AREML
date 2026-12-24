SELECT [machinetotal]+[utilitytotal]+[p_utilitytotal] as total_energy
FROM dbo.formuladata
WHERE GroupName LIKE '%Assembly%' 
  AND Time_Stamp  =CAST(DATEADD(day, -1, GETDATE()) AS DATE)