SELECT MachineKey, LineKey
FROM [dbo].[CD2_Machines]
WHERE REPLACE(MachineName, '-', '') = REPLACE(:MachineName, '-', '') 