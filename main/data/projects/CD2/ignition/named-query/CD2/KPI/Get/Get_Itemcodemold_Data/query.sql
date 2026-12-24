Select 
	ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) AS Serial_No,
	P.PlantName  as PlantName,
	I.Subclass as Subclass ,
	I.Category as Category,
	I.MoldName as Moldname ,
	I.item_code as ItemCode ,
	I.description as Description,
	I.ID as ID
From CD2_ItemCodeData I
left join Plant p on p.PlantKey  = I.plant_id
where Enabled = 1
order by Subclass 