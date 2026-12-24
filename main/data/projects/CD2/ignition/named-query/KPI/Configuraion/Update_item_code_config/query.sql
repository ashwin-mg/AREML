UPDATE  dbo.CD2_ItemCodeData
SET
    Subclass = :Subclass,
    Category = :Category,
    MoldName = :MoldName,
    item_code = :item_code,
    description = :description 
WHERE ID =:ID 