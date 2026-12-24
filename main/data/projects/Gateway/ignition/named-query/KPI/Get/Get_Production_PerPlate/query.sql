SELECT 
	Running_Type, 
	SUM(Production_Count) AS Production_Count
FROM PLP_Catcher_Production_1Min 
WHERE 
	Line =   :line 
	AND CAST(Shift_Date AS Date) = CAST( :shiftStart  AS Date)
	AND Shift =  :shift  
GROUP BY Running_Type