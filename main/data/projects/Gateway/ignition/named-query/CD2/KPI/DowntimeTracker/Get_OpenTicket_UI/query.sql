SELECT 
	dt.DowntimeID as DowntimeID,
	l.LineName  as Line,
	l.linekey, 
	dt.StartTime AS Start_Time,
	dt.EndTime AS End_Time,
	S.MoldName AS Mold_Name,
	C.CategoryKey as CategoryKey,
	C.CategoryID as Category,
	M.MachineName as MachineName,
	M.MachineID as MachineID,
	dt.MachineKey as Machinekey, 
	dt.Recipe as Recipe, 
	dt.DowntimeType as DowntimeType,
	F.FaultCode as Faultcode,
	ROUND(CAST(dt.DowntimeSeconds AS float)/60.0,2) as downtime
FROM CD2_DowntimeTracker dt
LEFT JOIN CD2_Line l ON dt.LineKey = l.LineKey
LEFT JOIN CD2_FaultCodes F ON dt.FaultKey = F.FaultKey
LEFT JOIN CD2_Machines M ON dt.MachineKey = M.MachineKey
LEFT JOIN [CD2_Category] C ON dt.CategoryKey = C.CategoryKey
LEFT JOIN CD2_Recipe_Details S ON S.Recipe = dt.Recipe
WHERE dt.DowntimeSeconds IS NOT NULL
AND(
   dt.Parent IS NOT NULL
   OR NOT EXISTS(
        SELECT 1
        FROM CD2_DowntimeTracker c
        WHERE c.Parent = dt.DowntimeID
   )
  )
and dt.FaultKey IS NULL and (CAST(dt.DowntimeSeconds AS float)/60.0) > 5.0