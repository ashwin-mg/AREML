INSERT INTO [CD2_PNTracking]
           ([MoldName]
           ,[STARTTIME]
           ,[Operator]
           ,[LineKey]
           ,[MachineKey])
     select
           :mold_name 
           ,:starttime
           ,:operator_name   
           ,linekey 
 			,machinekey 
			from CD2_Machines where MachineName =  :machine_name 
           
        