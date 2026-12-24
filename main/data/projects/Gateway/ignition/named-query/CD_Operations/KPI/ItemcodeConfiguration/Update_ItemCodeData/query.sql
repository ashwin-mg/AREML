UPDATE dbo.ItemCodeData
SET
    Subclass = :Subclass,
    Category = :Category,
    MoldName = :MoldName,
    item_code = :item_code,
    description = :description,
    updatedBy = :username,
    UpdateTimeStamp = GETDATE()
WHERE ID = :ID;
