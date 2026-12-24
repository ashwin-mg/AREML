select  top 1 
CASE
	WHEN bunch_wt_nonop = 0 THEN 0 
	ELSE 1
END AS 'MACHINE STATUS'
from {tableName} order by datetime