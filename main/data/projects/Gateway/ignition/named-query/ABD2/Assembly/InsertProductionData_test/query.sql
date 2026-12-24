INSERT INTO [areml].[dbo].[Production_Data_Shift]
    ([Date], [Shift], [Line], [Sum_Act_CT], [Runtime], [St_CT], [Production], [Avg_Act_CT], [Cycle_Count],[Planned_Downtime],[Total_Availabletime])
VALUES
    (:Date, :Shift, :Line, :Sum_Act_CT, :Runtime, :St_CT, :Production, :Avg_Act_CT, :Cycle_Count , :Planned_Downtime, :Total_Availabletime)