  SELECT cast(FormulaTotal as FLOAT )
  FROM dbo.formuladata
WHERE GroupName like :section_name
  AND Time_Stamp  =CAST(:date AS DATE)