SELECT Recipe as value , Recipe as label
FROM CD2_Recipe_Details 
WHERE Line =:linekey AND Machine=:MachineId
