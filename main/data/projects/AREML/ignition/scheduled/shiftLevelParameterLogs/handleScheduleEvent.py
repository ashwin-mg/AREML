def handleScheduleEvent():
	
	data = {}
	datetime = system.date.addMinutes(system.date.now(), -40)
	shift_data1 = Utility.Date.shift(datetime)
	data['StartDate'] = shift_data1['StartDateTime']
	data['EndDate'] = shift_data1['EndDateTime']
	start = data['StartDate']
	end = data['EndDate']
	end = system.date.addMinutes(end, 20)
		
	parent_path ='[default]Edge Nodes_Shift/AREML_Shift/ABD2/P02/SEC02'
	data['shift'] = "A, B, C"
	tags = [
			('Total Actual Cycle Time',              {'tag_path':'kpi_line_total_cycle_time','unit':'Sec','source':'history'}),
			('Runtime',              {'tag_path':'kpi_line_runtime','unit':'Sec','source':'history'}),
			('DAQ Count',             {'tag_path':None,'unit':'NoS','source':'history2'}),
			('Actual',      {'tag_path':'kpi_line_production','unit':'NoS','source':'history'}),
			('STD CT',          {'tag_path':'kpi_line_std_cycletime','unit':'Sec','source':'history'}),
			('ACH CT',          {'tag_path':'kpi_line_cos_cycle_time','unit':'Sec','source':'history'}),
			('% Green CT',          {'tag_path':'kpi_line_cos_cycle_time','unit':'Sec','source':'history2'}),
			('% Yellow CT',          {'tag_path':'kpi_line_cos_cycle_time','unit':'Sec','source':'history2'}),
			('% Red CT',          {'tag_path':'kpi_line_cos_cycle_time','unit':'Sec','source':'history2'}),
			('Planned Downtime',   {'tag_path':'total_planned_downtime','unit':'Sec','source':'function3'})
			]
	ABD2.report_test.report_data(start, end, tags, parent_path)
