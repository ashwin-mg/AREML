SELECT MachineKey as machinekey
FROM CD2_Machines
where lineKey = :linekey
	AND MachineID= :machineId