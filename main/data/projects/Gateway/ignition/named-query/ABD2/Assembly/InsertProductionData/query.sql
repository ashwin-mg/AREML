INSERT INTO [areml].[dbo].[Production_Data_Shift]
    ([Date], [Shift], [Line], [Sum_Act_CT], [Runtime], [St_CT], [Production], [Avg_Act_CT], [Normal_Count], [High_Count], [Cycle_Count],[Planned_Downtime])
VALUES
    (:Date, :Shift, :Line, :Sum_Act_CT, :Runtime, :St_CT, :Production, :Avg_Act_CT, :Normal_Count, :High_Count, :Cycle_Count , :Planned_Downtime)