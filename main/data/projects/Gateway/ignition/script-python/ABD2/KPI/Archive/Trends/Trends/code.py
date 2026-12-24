#####################################################################################################################
# Author: AVIN KUMAR
# Timestamp: 14/10/2025
# Modified By: 
# Description: Script to get trends data of actual cycle time vs standard cycle time for CD2 
#####################################################################################################################
def getCosGraphTs(table_name, starttime, endtime, divisionfactor, standard_cycle_time):
    """
    Returns a dataset for charting I wrote act cycle time vs standard cycle time
    using a Named Query.
    
    Parameters:
        table_name (str): Table name or entity to query
        starttime (str/datetime): Start timestamp
        endtime (str/datetime): End timestamp
        divisionfactor (float): Factor to divide avg cycle time
        standard_cycle_tag (str): Tag path for standard cycle time
    Returns:
        system.dataset.Dataset: Dataset with timestamp, avg_cycletime, standard_cycle_time
    """
    try:
		divisionfactor = int(divisionfactor)
		standard_cycle_time = int(standard_cycle_time)
		
		# Run Named Query
		results = system.db.execQuery(
		    "CD2/KPI/Get/Get_Cycletime",
		    parameters={
		        "table_name": table_name,
		        "starttime": starttime,
		        "endtime": endtime
		    }
		)
		# Prepare chart data
		chart_data = []
		for row in results:
		    chart_data.append({
		        'timestamp': row['timestamp'],
		        'cycletime': round(float(row['cycletime']) / divisionfactor, 2),
		        'standard_cycle_time': round(standard_cycle_time, 2)
		    })
		
		# Convert to Ignition dataset
		columns = ['timestamp', 'cycletime', 'standard_cycle_time']
		data_rows = [[row['timestamp'], row['cycletime'], row['standard_cycle_time']] for row in chart_data]
		chart_dataset = system.dataset.toDataSet(columns, data_rows)
		
		return chart_dataset

    except Exception as e:
        system.perspective.print("Error in get_cycle_chart_data: " + str(e))
        return system.dataset.toDataSet(['timestamp','cycletime','standard_cycle_time'], [])
