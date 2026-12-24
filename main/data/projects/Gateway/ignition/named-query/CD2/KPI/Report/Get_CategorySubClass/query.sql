SELECT Distinct Sub_Class,Category FROM CD2_Recipe_Details rd
left join CD2_Line l on l.LineKey = rd.Line
left join CD2_Machines m on m.MachineKey = rd.Machine
where rd.Recipe in (:recipe)
	  and l.LineName = :line
	  and m.MachineName = :machinename