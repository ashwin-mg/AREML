INSERT INTO dbo.ChangeoverStandardPhase
(
    ChangeOver_Type,
    Phase,
    Standard_Time_Mins,
    Std_Cycle_Per_Phase,
    Step_Order
)
VALUES
(
    :ChangeOver_Type,
    :Phase,
    :Standard_Time_Mins,
    :Std_Cycle_Per_Phase,
    :Step_Order
)