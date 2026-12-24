SELECT top  1 Recipe,Bunch_Qty
FROM ABD2_BW{lineID}
where datetime > :shiftStart
ORDER BY DATETIME DESC