Select  top (100) RIGHT(CAST(Battery_Serial_No AS VARCHAR(100)),12) AS 'Battery Serial No' from Assembly_New
order by Created_Date desc
