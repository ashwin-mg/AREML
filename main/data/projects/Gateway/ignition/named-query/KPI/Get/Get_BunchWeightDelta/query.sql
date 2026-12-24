SELECT TOP (1) 
      [Bunch_wt_op]
      ,[Bunch_wt_nonop]
      ,[Bunch_wt_op] - [Bunch_wt_nonop] AS WeightDifference
      ,CASE 
          WHEN [Bunch_wt_op] - [Bunch_wt_nonop] > 3 THEN 'OP Heavier'
          WHEN [Bunch_wt_op] - [Bunch_wt_nonop] < -3 THEN 'NONOP Heavier'
          ELSE 'Within Threshold'
       END AS HeavierSide
      
      ,[Datetime]
      ,[ID]
  FROM  {table} 
  ORDER BY Datetime DESC