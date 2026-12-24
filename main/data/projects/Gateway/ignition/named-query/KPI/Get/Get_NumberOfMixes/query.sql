SELECT COUNT(*) AS Mixes
  FROM  {table} 
  WHERE Datetime between :shiftStart and :shiftEnd