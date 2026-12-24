BEGIN TRANSACTION;
 
IF EXISTS

(

    SELECT 1

    FROM CD2_ChangeoverStandardSteps

    WHERE ChangeOver_Type = :ChangeOver_Type

      AND Step = :Step
      AND Enabled = 1

)

BEGIN

    ROLLBACK TRANSACTION;
 
    SELECT

        'Already Present' AS Status,

        'This step already exists for the selected Changeover Type.' AS Message;
 
    RETURN;

END;
 
-- Insert Changeover Type if not already present

IF NOT EXISTS

(

    SELECT 1

    FROM CD2_ChangeoverStandardTypes

    WHERE Changeover_Type = :ChangeOver_Type

      AND enabled = 1

)

BEGIN

    INSERT INTO CD2_ChangeoverStandardTypes

    (

        Changeover_Type,

        Step_Order,

        Standard_Time_Mins,

        enabled

    )

    VALUES

    (

        :ChangeOver_Type,

        (

            SELECT ISNULL(MAX(Step_Order), 0) + 1

            FROM CD2_ChangeoverStandardTypes

        ),

        0,

        1

    );

END;
 
-- Insert Step

INSERT INTO CD2_ChangeoverStandardSteps

(

    ChangeOver_Type,

    enabled,

    Operator,

    Standard_Time_Mins,

    Step

)

VALUES

(

    :ChangeOver_Type,

    1,

    :Operator,

    :Standard_Time_Mins,

    :Step

);
 
COMMIT TRANSACTION;
 
SELECT

    'Inserted' AS Status,

    'Step inserted successfully.' AS Message;
 