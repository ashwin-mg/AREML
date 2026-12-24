SELECT SUM([DowntimeInMin]) AS TotalDowntimeInMin,ProcessName
FROM [ASSY_TEST1].[dbo].[DownTime]
WHERE [LineNo] =   :line 
  AND Shift =  :shift 
  AND Date =  CAST(:shiftStart AS Date)
  AND [DowntimeInMin] < 1
  GROUP BY ProcessName
