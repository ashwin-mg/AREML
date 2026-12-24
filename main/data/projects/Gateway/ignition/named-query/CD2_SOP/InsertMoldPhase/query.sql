INSERT INTO dbo.CD2_ChangeoverStandardTypes
(
    ChangeOver_Type,
    Standard_Time_Mins,
    Step_Order,
    enabled
)
VALUES
(
    :ChangeOver_Type,
    :Standard_Time_Mins,
    :Step_Order,
    1
)