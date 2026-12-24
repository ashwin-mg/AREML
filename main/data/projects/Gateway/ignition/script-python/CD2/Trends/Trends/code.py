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
	divisionfactor = int(divisionfactor)
	standard_cycle_time = float(standard_cycle_time)
	data1 = []
	data2 = []
	data3 = []
	normal_limit = standard_cycle_time+(standard_cycle_time*0.05)
	high_limit = standard_cycle_time+(standard_cycle_time*0.1)
	try:
		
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
		    if row['cycletime']> high_limit:
		    	data1.append({
		        'timestamp': row['timestamp'],
		        'cycletime': round(float(row['cycletime']) / divisionfactor, 2),
		        'standard_cycle_time': round(standard_cycle_time, 2)
		        })
		    elif row['cycletime']>normal_limit:
		    	data2.append({
		        'timestamp': row['timestamp'],
		        'cycletime': round(float(row['cycletime']) / divisionfactor, 2),
		        'standard_cycle_time': round(standard_cycle_time, 2)
		        })
		    else:
		    	data3.append({
		        'timestamp': row['timestamp'],
		        'cycletime': round(float(row['cycletime']) / divisionfactor, 2),
		        'standard_cycle_time': round(standard_cycle_time, 2)
		        })
		    	
		columns = ['timestamp', 'cycletime', 'standard_cycle_time']
		columns_grt10 = ['timestamp', 'cycletime>10%', 'standard_cycle_time']
		columns_grt5 = ['timestamp', 'cycletime>5%', 'standard_cycle_time']
		columns_nom = ['timestamp', 'cycletime In Limit', 'standard_cycle_time']
		data_rows = [[row['timestamp'], row['cycletime'], row['standard_cycle_time']] for row in chart_data]
		data_rows1 = [[row['timestamp'], row['cycletime'], row['standard_cycle_time']] for row in data1]
		data_rows2 = [[row['timestamp'], row['cycletime'], row['standard_cycle_time']] for row in data2]
		data_rows3 = [[row['timestamp'], row['cycletime'], row['standard_cycle_time']] for row in data3]
		chart_dataset = system.dataset.toDataSet(columns, data_rows)
		d1 = system.dataset.toDataSet(columns_grt10, data_rows1)
		d2 = system.dataset.toDataSet(columns_grt5, data_rows2)
		d3 = system.dataset.toDataSet(columns_nom, data_rows3)
		return chart_dataset, d1, d2, d3
	except Exception as e:
		system.perspective.print("Error in get_cycle_chart_data: " + str(e))
		return system.dataset.toDataSet(['timestamp','cycletime','standard_cycle_time'], [])
#####################################################################################################################
# Author: AVIN KUMAR
# Timestamp: 14/10/2025
# Modified By: 
# Description: Script to get trends data of actual cycle time vs standard cycle time for CD2 
#####################################################################################################################

#####################################################################################################################
# Author: AVIN KUMAR
# Timestamp: 14/10/2025
# Modified By:
# Description: Script to get trends data of actual cycle time vs standard cycle time for CD2
#####################################################################################################################

def getCosGraphTs_new(table_name, starttime, endtime, divisionfactor, standard_cycle_time):
    """
    Returns a dataset for charting actual cycle time vs standard cycle time
    using a Named Query.

    Parameters:
        table_name (str): Table name or entity to query
        starttime (str/datetime): Start timestamp
        endtime (str/datetime): End timestamp
        divisionfactor (float): Factor to divide average cycle time
        standard_cycle_time (float): Standard cycle time

    Returns:
        chart_dataset, d1, d2, d3
    """

    divisionfactor = int(divisionfactor)
    standard_cycle_time = float(standard_cycle_time)

    data1 = []  # Red: Actual cycle time > 5% above standard
    data2 = []  # Unused category
    data3 = []  # Green: Actual cycle time <= 5% above standard

    normal_limit = standard_cycle_time + (standard_cycle_time * 0.05)

    try:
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
            actual_cycle_time = float(row['cycletime']) / divisionfactor

            chart_row = {
                'timestamp': row['timestamp'],
                'cycletime': round(actual_cycle_time, 2),
                'standard_cycle_time': round(standard_cycle_time, 2)
            }

            chart_data.append(chart_row)

            # Classification logic: Red if > 5% above standard, otherwise green
            if actual_cycle_time > normal_limit:
                data1.append(chart_row)
            else:
                data3.append(chart_row)

        # Keep existing dataset columns and output structure
        columns = ['timestamp', 'cycletime', 'standard_cycle_time']
        columns_grt10 = ['timestamp', 'cycletime>10%', 'standard_cycle_time']
        columns_grt5 = ['timestamp', 'cycletime>5%', 'standard_cycle_time']
        columns_nom = ['timestamp', 'cycletime In Limit', 'standard_cycle_time']

        data_rows = [
            [row['timestamp'], row['cycletime'], row['standard_cycle_time']]
            for row in chart_data
        ]

        data_rows1 = [
            [row['timestamp'], row['cycletime'], row['standard_cycle_time']]
            for row in data1
        ]

        data_rows2 = [
            [row['timestamp'], row['cycletime'], row['standard_cycle_time']]
            for row in data2
        ]

        data_rows3 = [
            [row['timestamp'], row['cycletime'], row['standard_cycle_time']]
            for row in data3
        ]

        chart_dataset = system.dataset.toDataSet(columns, data_rows)
        d1 = system.dataset.toDataSet(columns_grt10, data_rows1)
        d2 = system.dataset.toDataSet(columns_grt5, data_rows2)
        d3 = system.dataset.toDataSet(columns_nom, data_rows3)

        return chart_dataset, d1, d2, d3

    except Exception as e:
        system.perspective.print("Error in get_cycle_chart_data: " + str(e))
        return system.dataset.toDataSet(
            ['timestamp', 'cycletime', 'standard_cycle_time'], []
        ), None, None, None