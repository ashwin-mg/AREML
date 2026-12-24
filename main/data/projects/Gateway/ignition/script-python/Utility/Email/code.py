from datetime import datetime
def send_Production_Count():
	logger = system.util.getLogger('Production Email')
	plant = 'ABD2'
	from_email = 'sid1@amararaja.com'
	to_email = ['yvssr@amararaja.com','rr16@amararaja.com','anitha@amararaja.com',
	'g.santosh@bcg.com', 'bb3@amararaja.com', 'yshn@amararaja.com','sib1@amararaja.com','ehgn@amararaja.com','mrc@amararaja.com','nnk@amararaja.com','vra2@amararaja.com']

#	shiftDetails  = system.tag.read('[default]Shift/ShiftDetailsDetails').value.toDict()
	shiftDetails  = system.tag.read('[default]Shift/ShiftDetails').value.toDict()
	shift = shiftDetails.get('ShiftName')
	shift_start = shiftDetails.get('StartDateTime')
	dt = datetime.strptime(shift_start, "%b %d, %Y, %I:%M:%S %p")

# Extract only the date
	only_date = dt.date()
	subject = 'Production Report from FOF for %s Shift - %s '%(shift_start, shift)
	
	# get tag Values 
	ovl_count = system.tag.read('[default]Edge Nodes/AREML/ABD2/P02/kpi_plant_production').value
	l1  = system.tag.read('[default]Edge Nodes/AREML/ABD2/P02/SEC02/L00/kpi_line_production').value
	l2  = system.tag.read('[default]Edge Nodes/AREML/ABD2/P02/SEC02/L01/kpi_line_production').value
	l3  = system.tag.read('[default]Edge Nodes/AREML/ABD2/P02/SEC02/L02/kpi_line_production').value
	l4  = system.tag.read('[default]Edge Nodes/AREML/ABD2/P02/SEC02/L03/kpi_line_production').value
	l5  = system.tag.read('[default]Edge Nodes/AREML/ABD2/P02/SEC02/L04/kpi_line_production').value
	l6  = system.tag.read('[default]Edge Nodes/AREML/ABD2/P02/SEC02/L05/kpi_line_production').value
	l7  = system.tag.read('[default]Edge Nodes/AREML/ABD2/P02/SEC02/L06/kpi_line_production').value
	l8  = system.tag.read('[default]Edge Nodes/AREML/ABD2/P02/SEC02/L07/kpi_line_production').value
	
	body =getEmailBody(ovl= str(ovl_count), l1=str(l1), l2=str(l2), l3=str(l3),l4=str(l4),l5= str(l5), l6=str(l6), l7=str(l7),l8= str(l8),date = only_date)
	system.net.sendEmail(
	smtpProfile = "AREM_SMTP",    # SMTP host
	fromAddr = from_email,    # From
	to = to_email, # To list
	subject =subject, # Subject
	body = str(body)                       # Body
	)
	logger.info(str(system.date.now()))


def send_Production_Count_1():
	logger = system.util.getLogger('Production Email 1')
	plant = 'ABD2'
	from_email = 'sid1@amararaja.com'
	to_email = ['yvssr@amararaja.com','rr16@amararaja.com','anitha@amararaja.com',
	'g.santosh@bcg.com', 'bb3@amararaja.com', 'yshn@amararaja.com','sib1@amararaja.com','ehgn@amararaja.com','mrc@amararaja.com','nnk@amararaja.com','vra2@amararaja.com',
	'alfred@jumpstartninja.ai','lakshmi@jumpstartninja.ai']

#	shiftDetails  = system.tag.read('[default]Shift/ShiftDetailsDetails').value.toDict()
	shiftDetails  = system.tag.read('[default]Shift/ShiftDetails').value.toDict()
	shift = shiftDetails.get('ShiftName')
	shift_start = shiftDetails.get('StartDateTime')
	dt = datetime.strptime(shift_start, "%b %d, %Y, %I:%M:%S %p")

# Extract only the date
	only_date = dt.date()
	subject = 'Production Report from FOF'
	date = system.date.now()
	date = system.date.parse(date)
	date = system.date.addMinutes(date, -11)
	shift_details = Utility.Date.shift(date)
	shift = shift_details.get('ShiftName')
	start_date = Utility.Date.dateStringFormat(shift_details.get('StartDateTime'))
	query  = '''SELECT
	    'count' as metric,
	    COUNT(CASE WHEN assembly_line_number like '%1' THEN 1 END) AS L00,
	    COUNT(CASE WHEN assembly_line_number like '%2' THEN 1 END) AS L01,
	    COUNT(CASE WHEN assembly_line_number like '%3' THEN 1 END) AS L02,
	    COUNT(CASE WHEN assembly_line_number like '%4' THEN 1 END) AS L03,
	    COUNT(CASE WHEN assembly_line_number like '%5' THEN 1 END) AS L04,
	    COUNT(CASE WHEN assembly_line_number like '%6' THEN 1 END) AS L05,
	    COUNT(CASE WHEN assembly_line_number like '%7'THEN 1 END) AS L06,
	    COUNT(CASE WHEN assembly_line_number like '%8' THEN 1 END) AS L07,
	    COUNT(*) AS Overall
	FROM assembly_new
	WHERE CAST(created_date AS DATE) = ? AND shift = ?;'''
	ds = system.db.runPrepQuery(query,[start_date,shift], 'Traceability')
	ovl_count = ds.getValueAt(0,'Overall')
	l1 = ds.getValueAt(0,'L00')
	l2 = ds.getValueAt(0,'L01')
	l3 = ds.getValueAt(0,'L02')
	l4 = ds.getValueAt(0,'L03')
	l5 = ds.getValueAt(0,'L04')
	l6 = ds.getValueAt(0,'L05')
	l7 = ds.getValueAt(0,'L06')
	l8 = ds.getValueAt(0,'L07')

	body =getEmailBody(ovl= str(ovl_count), l1=str(l1), l2=str(l2), l3=str(l3),l4=str(l4),l5= str(l5), l6=str(l6), l7=str(l7),l8= str(l8),date = start_date, shift = shift)
	system.net.sendEmail(
	smtpProfile = "AREM_SMTP",    # SMTP host
	fromAddr = from_email,    # From
	to = to_email, # To list
	subject =subject, # Subject
	body = str(body)                       # Body
	)
	logger.info(str(system.date.now()))
	
def getEmailBody(ovl,l1,l2,l3,l4,l5,l6,l7,l8,date,shift):
#	try:
	body = ""
	body += "<html>\n"
	body += "<head>\n"
	body += '<meta http-equiv="Content-Type" content="text/html; charset=UTF-8">\n'
	body += "</head>\n"
	
	
	body += '<div style="margin-bottom: 15px; font-size: 14px; color: #444;">\n'
	body += '<strong>Date:</strong> {shift_date} <br>\n<strong>Shift:</strong> {shift_code}\n'.format(shift_date=date, shift_code=shift)
	body += '</div>\n'
	
	body += '<body style="font-family: Calibri, Arial, sans-serif; font-size: 14px; line-height: 1.6; color: #333;">\n'
	body += '<div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 8px; background-color: #f9f9f9;">\n'

	
	body += '<div style="background-color: white; padding: 15px; border-radius: 5px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">\n'
	body += '<h3 style="color: #2c5aa0; margin-top: 0; border-bottom: 2px solid #2c5aa0; padding-bottom: 5px;">\n'
	body += " Production Report\n"
	body += "</h3>\n"
	
	body += '<table style="width: 100%; border-collapse: collapse; font-size: 13px;">\n'
	body += '<tr style="background-color: #f0f8ff;">\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; width: 200px;"> Plant:</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold;">ABD2</td>\n'
	body += "</tr>\n"


	body += "<tr>\n"
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold;"> Over All:</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold;">{ovl}</td>\n'.format(ovl =ovl)
	body += "</tr>\n"
	
	body += '<tr style="background-color: #f0f8ff;">\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold;"> Line 1:</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold;">{l1}</td>\n'.format(l1 = l1)
	body += "</tr>\n"
	
	body += "<tr>\n"
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold;"> Line 2</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold;">{l2}</td>\n'.format(l2 = l2)
	body += "</tr>\n"
	
	body += '<tr style="background-color: #f0f8ff;">\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold;"> Line 3 :</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold;">{l3}</td>\n'.format(l3 = l3)
	body += "</tr>\n"
	
	body += "<tr>\n"
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold;"> Line 4:</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold;">{l4}</td>\n'.format(l4 = l4 )
	body += "</tr>\n"
	
	body += '<tr style="background-color: #f0f8ff;">\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold;"> Line 5:</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold;">{l5}</td>\n'.format(l5 = l5)
	body += "</tr>\n"

	body += '<tr">\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold;"> Line 6:</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold;">{l6}</td>\n'.format(l6 = l6)
	body += "</tr>\n"

	body += '<tr style="background-color: #f0f8ff;">\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold;"> Line 7:</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold;">{l7}</td>\n'.format(l7 = l7)
	body += "</tr>\n"

	body += '<tr">\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold;"> Line 8:</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold;">{l8}</td>\n'.format(l8 = l8)
	body += "</tr>\n"
	
	body += "</table>\n"
	body += "</div>\n"
	
	body += "</div>\n"
	body += "</body>\n"
	body += "</html>"
	
	body +="\n\n\n\n"
#	except:
#		logger.info('Error in getEmailBody Function')
#		exc_type, exc_value, exc_traceback = sys.exc_info()
#		tb_str = traceback.format_exc()
#		logger.info(str(tb_str))
#		logger.info(str(exc_value))
#		body = sys.exc_info()
	return body
    
def machineStatusEmail(tableName):
	line = tableName.split('_')
	if line:
		line = line[1]
		if len(line)>3:
			lineNumber = line[-1:-3]
		else:
			lineNumber = line[-1]
		lineName = lineNumber
	
	
	subject = "Line Down Alert – {lineName}".format(lineName = lineName)
	body = """
	This is an automated notification from the PMS.
	
	Line: {lineName}
	Status: DOWN
	Time of Event: {eventTime}

	
	Regards,
	Ignition SCADA Notification Service
	""".format(lineName = lineName, eventTime = system.date.now())
	return body 


def processValueEmail(tableName,parameter,  message):
	line = tableName.split('_')
	if line:
		line = line[1]
		if len(line)>3:
			lineNumber = line[-1:-3]
		else:
			lineNumber = line[-1]
		lineName = lineNumber
	
	
	subject = "Quality Alert – {lineName}".format(lineName = lineName)
	body = """
	This is an automated notification from the PMS.
	
	Line: {lineName}
	Parameter:{parameter}
	Status:{message}
	Time of Event: {eventTime}

	
	Regards,
	Ignition SCADA Notification Service
	""".format(lineName = lineName,parameter = parameter,  message = message, eventTime = system.date.now())
	return body 


def plannedSchedule(sectionKey, subSectionKey):
	dateTime = system.date.midnight(system.date.now())
	path = 'KPI/DowntimeSchedule/Get_DowntimeSchedule'
	downtimeSchedule = system.db.execQuery(path, {'date':dateTime, 'SectionKey':sectionKey, 'SubSectionKey':subSectionKey})
	subject = "Planned Schedule - FOF "
	if not downtimeSchedule:
		body = """
		This is an automated notification from Ignition PMS.
		
		Hi,
		
		The Planned schedule for today hasn't been updated yet. Kindly update the planned schedule for today at your earliest convenience.
		
		Also, please make sure the schedule is updated by 12:30 PM every day going forward.
		
		
		Regards,
		Ignition FOF
		"""
		
		from_email = 'sid1@amararaja.com'
		to_email = ['mkt1@amararaja.com' ,'avin@axcend.com']
		cc_email = ['g.santosh@bcg.com','chaitanya.nikhil@bcg.com','yvssr@amararaja.com']
		system.net.sendEmail(
		smtpProfile = "AREM_SMTP",    # SMTP host
		fromAddr = from_email,    # From
		to = to_email,
		cc = cc_email,# To list
		subject =subject, # Subject
		body = str(body) ,
		priority = 1 # Body
		)
		

def cd2_production_email():
	obj = CD2.Get.Production(system.date.addMinutes(system.date.now(), -20), True)
	temp_list = [{'tableName':'M650T11_26_54', 'line':'D', 'machine':'M1','machine_name':'650T-11','recipe':'Q8 container M1 WITH AIR Eject'}, {'tableName':'M350T10_26_47', 'line':'C', 'machine':'M3','machine_name':'350T-10','recipe':'4AH CONTAINER -B1-B4'}]
	overAll = []
	
	body = ""
	body += "<html>\n"
	body += "<head>\n"
	body += '<meta http-equiv="Content-Type" content="text/html; charset=UTF-8">\n'
	body += "</head>\n"
	
	
	body += '<div style="margin-bottom: 15px; font-size: 14px; color: #444;">\n'
	body += '<strong>Date:</strong> {shift_date} <br>\n<strong>Shift:</strong> {shift_code}\n'.format(shift_date=obj.start_date, shift_code='A')
	body += '</div>\n'
	
	body += '<body style="font-family: Calibri, Arial, sans-serif; font-size: 14px; line-height: 1.6; color: #333;">\n'
	body += '<div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 8px; background-color: #f9f9f9;'
	body += '<div style="background-color: white; padding: 15px; border-radius: 5px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); margin-top: 20px;">\n'
	body += '<h3 style="color: #2c5aa0; margin-top: 0; border-bottom: 2px solid #2c5aa0; padding-bottom: 5px;">\n'
	body += " Production Details\n"
	body += "</h3>\n"
	
	body += '<table style="width: 100%; border-collapse: collapse; font-size: 13px;">\n'
	body += '<tr style="background-color: #f0f8ff;">\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; width: 100px;">Line</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; width:100px;">Machine</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; width:200px;">Machine Name</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; width:200px;">Production Count</td>\n'
	body += "</tr>\n"
	for t in temp_list:
		tableName = t.get('tableName')
		line = t.get('line')
		machine = t.get('machine')
		machineName = t.get('machine_name')
		recipe = t.get('recipe')
		meta = obj.get_meta_data(line,machine,recipe)
		cavity = meta[2]
		k = obj.common_KPIs_CD2(table_name= tableName,cavity=cavity)
		production  = k.get('production')
		overAll.append([line, machine, production])
		body += "<tr>\n"
		body += '<td style="padding: 10px; border: 1px solid #ddd;">{line}</td>\n'.format(line = line)
		body += '<td style="padding: 10px; border: 1px solid #ddd;">{machine}</td>\n'.format(machine= machine)
		body += '<td style="padding: 10px; border: 1px solid #ddd;">{machineName}</td>\n'.format(machineName= machineName)
		body += '<td style="padding: 10px; border: 1px solid #ddd;">{count}</td>\n'.format(count = production)
		body += "</tr>\n"
	
	body += "</table>\n"
	body += "</div>\n"
	body += "</div>\n"
	body += "</body>\n"
	body += "</html>"
	
	body +="\n\n\n\n"
	system.net.sendEmail(
	smtpProfile = "AREM_SMTP",    # SMTP host
	fromAddr ='sid1@amararaja.com',    # From

	to = ['ykk@amararaja.com','agarwal.suhani@bcg.com'], # To list
	subject ='Production Report from FOF - CD2', # Subject
	body = str(body)                       # Body
	)
	
def cd2_production_email_v1():
	obj = CD2.Get.Production(system.date.addMinutes(system.date.now(), -20), True)
	temp_list = [{'tableName':'M650T11_26_54', 'line':'D', 'machine':'M1','machine_name':'650T-11','recipe':'Q8 container M1 WITH AIR Eject'}, {'tableName':'M350T10_26_47', 'line':'C', 'machine':'M3','machine_name':'350T-10','recipe':'4AH CONTAINER -B1-B4'}]
	overAll = []
	
	body = ""
	body += "<html>\n"
	body += "<head>\n"
	body += '<meta http-equiv="Content-Type" content="text/html; charset=UTF-8">\n'
	body += "</head>\n"
	
	
	body += '<div style="margin-bottom: 15px; font-size: 14px; color: #444;">\n'
	body += '<strong>Date:</strong> {shift_date} <br>\n<strong>Shift:</strong> {shift_code}\n'.format(shift_date=obj.start_date, shift_code='A')
	body += '</div>\n'
	
	body += '<body style="font-family: Calibri, Arial, sans-serif; font-size: 14px; line-height: 1.6; color: #333;">\n'
	body += '<div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 8px; background-color: #f9f9f9;'
	body += '<div style="background-color: white; padding: 15px; border-radius: 5px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); margin-top: 20px;">\n'
	body += '<h3 style="color: #2c5aa0; margin-top: 0; border-bottom: 2px solid #2c5aa0; padding-bottom: 5px;">\n'
	body += " Production Details\n"
	body += "</h3>\n"
	
	body += '<table style="width: 100%; border-collapse: collapse; font-size: 13px;">\n'
	body += '<tr style="background-color: #f0f8ff;">\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; width: 100px;">Line</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; width:100px;">Machine</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; width:200px;">Machine Name</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; width:200px;">Cycle Count</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; width:200px;">Mold Name</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; width:200px;">Cavity</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; width:200px;">Production Count</td>\n'
	body += "</tr>\n"
	parent = system.tag.browse('[default]Edge Nodes/AREML/CD2/P05', {'tagType': 'udtinstance'})
	for t in parent:
		lineName = t['name']
		linePath = str(t['fullPath'])
		line = system.tag.read(linePath +'/kpi_line_name').value
		machineTags = system.tag.browse(linePath)
		for m in machineTags:
			machinePath = str(m['fullPath'])
			machine = m['name']
			in_use = system.tag.read(machinePath+'/in_use').value
			if in_use:
				recipe  = system.tag.read(machinePath+'/meta_recipes').value
				tableName = system.tag.read(machinePath+'/parameters.tableName').value
				machineName = system.tag.read(machinePath+'/kpi_machine_Name').value
				recipe = obj.fetch_available_recipes(tableName)
				try:
					meta = obj.get_meta_data(line,machine,recipe)
					cavity = meta[2]
				except:
					cavity = 1
				k = obj.common_KPIs_CD2(table_name= tableName,cavity=cavity)
				production  = k.get('production')
				cycle_count = k.get('cycle_count')
				if not production:
					continue
				overAll.append([line, machine, production])
				body += "<tr>\n"
				body += '<td style="padding: 10px; border: 1px solid #ddd;">{line}</td>\n'.format(line = line)
				body += '<td style="padding: 10px; border: 1px solid #ddd;">{machine}</td>\n'.format(machine= machine)
				body += '<td style="padding: 10px; border: 1px solid #ddd;">{machineName}</td>\n'.format(machineName= machineName)
				body += '<td style="padding: 10px; border: 1px solid #ddd;">{cycleCount}</td>\n'.format(cycleCount= cycle_count)
				body += '<td style="padding: 10px; border: 1px solid #ddd;">{recipe}</td>\n'.format(recipe= recipe)
				body += '<td style="padding: 10px; border: 1px solid #ddd;">{cavity}</td>\n'.format(cavity= cavity)
				body += '<td style="padding: 10px; border: 1px solid #ddd;">{count}</td>\n'.format(count = production)
				body += "</tr>\n"
	
	body += "</table>\n"
	body += "</div>\n"
	body += "</div>\n"
	body += "</body>\n"
	body += "</html>"
	
	body +="\n\n\n\n"
	system.net.sendEmail(
	smtpProfile = "AREM_SMTP",    # SMTP host
	fromAddr ='sid1@amararaja.com',    # From


	to = ['avin@axcend.com','ykk@amararaja.com','agarwal.suhani@bcg.com'],
	subject ='Production Report from FOF - CD2', # Subject
	body = str(body)                       # Body
	)
	
def cd2_production_email_v2():
	obj = CD2.Get.Production(system.date.addMinutes(system.date.now(), -20), True)
	temp_list = [{'tableName':'M650T11_26_54', 'line':'D', 'machine':'M1','machine_name':'650T-11','recipe':'Q8 container M1 WITH AIR Eject'}, {'tableName':'M350T10_26_47', 'line':'C', 'machine':'M3','machine_name':'350T-10','recipe':'4AH CONTAINER -B1-B4'}]
	overAll = []
	sl_no = 1
	
	body = ""
	body += "<html>\n"
	body += "<head>\n"
	body += '<meta http-equiv="Content-Type" content="text/html; charset=UTF-8">\n'
	body += "</head>\n"
	
	
	body += '<div style="margin-bottom: 15px; font-size: 14px; color: #444;">\n'
	body += '<strong>Date:</strong> {shift_date} <br>\n<strong>Shift:</strong> {shift_code}\n'.format(shift_date=obj.start_date, shift_code='A')
	body += '</div>\n'
	
	body += '<body style="font-family: Calibri, Arial, sans-serif; font-size: 14px; line-height: 1.6; color: #333;">\n'
	body += '<div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 8px; background-color: #f9f9f9;'
	body += '<div style="background-color: white; padding: 15px; border-radius: 5px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); margin-top: 20px;">\n'
	body += '<h3 style="color: #2c5aa0; margin-top: 0; border-bottom: 2px solid #2c5aa0; padding-bottom: 5px;">\n'
	body += " Production Details\n"
	body += "</h3>\n"
	
	body += '<table style="width: 100%; border-collapse: collapse; font-size: 13px;">\n'
	body += '<tr style="background-color: #f0f8ff;">\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; width: 100px;">Sl No.</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; width: 100px;">Line</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; width:100px;">Machine</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; width:200px;">Machine Name</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; width:200px;">Cycle Count</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; width:200px;">Mold Name</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; width:200px;">Cavity</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; width:200px;">Production Count</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; width:200px;">OEE</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; width:200px;">Performance</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; width:200px;">Availability</td>\n'
	body += "</tr>\n"
	parent = system.tag.browse('[default]Edge Nodes/AREML/CD2/P05', {'tagType': 'udtinstance'})
	for t in parent:
		lineName = t['name']
		linePath = str(t['fullPath'])
		line = system.tag.read(linePath +'/kpi_line_name').value
		machineTags = system.tag.browse(linePath)
		for m in machineTags:
			machinePath = str(m['fullPath'])
			machine = m['name']
			in_use = system.tag.read(machinePath+'/in_use').value
			if in_use:
				recipe  = system.tag.read(machinePath+'/meta_recipes').value
				tableName = system.tag.read(machinePath+'/parameters.tableName').value
				machineName = system.tag.read(machinePath+'/kpi_machine_Name').value
				recipe = obj.fetch_available_recipes(tableName)
				try:
					meta = obj.get_meta_data(line,machine,recipe)
					cavity = meta[2]
				except:
					cavity = 1
				k = obj.common_KPIs_CD2_rev1(table_name= tableName,line_name = line, machine_id = machine)
				
				production  = k.get('production')
				print 'production_mail: ', production
				cycle_count = k.get('cycle_count')
				oee = round(k.get('oee'),2)
				performance = round(k.get('performance'),2)
				availability = round(k.get('availability'),2)
				trg_production = k.get('trg_production')
				if not production:
					continue
				
				overAll.append([line, machine, production])
				body += "<tr>\n"
				body += '<td style="padding: 10px; border: 1px solid #ddd;">{sl_no}</td>\n'.format(sl_no = sl_no)
				body += '<td style="padding: 10px; border: 1px solid #ddd;">{line}</td>\n'.format(line = line)
				body += '<td style="padding: 10px; border: 1px solid #ddd;">{machine}</td>\n'.format(machine= machine)
				body += '<td style="padding: 10px; border: 1px solid #ddd;">{machineName}</td>\n'.format(machineName= machineName)
				body += '<td style="padding: 10px; border: 1px solid #ddd;">{cycleCount}</td>\n'.format(cycleCount= cycle_count)
				body += '<td style="padding: 10px; border: 1px solid #ddd;">{recipe}</td>\n'.format(recipe= recipe)
				body += '<td style="padding: 10px; border: 1px solid #ddd;">{cavity}</td>\n'.format(cavity= cavity)
				body += '<td style="padding: 10px; border: 1px solid #ddd;">{count}</td>\n'.format(count = production)
				body += '<td style="padding: 10px; border: 1px solid #ddd;">{OEE}</td>\n'.format(OEE = oee)
				body += '<td style="padding: 10px; border: 1px solid #ddd;">{Performance}</td>\n'.format(Performance = performance)
				body += '<td style="padding: 10px; border: 1px solid #ddd;">{Availability}</td>\n'.format(Availability = availability)
				body += "</tr>\n"
				sl_no += 1
	
	body += "</table>\n"
	body += "</div>\n"
	body += "</div>\n"
	body += "</body>\n"
	body += "</html>"
	
	body +="\n\n\n\n"
	system.net.sendEmail(
	smtpProfile = "AREM_SMTP",    # SMTP host
	fromAddr ='sid1@amararaja.com',    # From


	to = ['ykk@amararaja.com','agarwal.suhani@bcg.com',
	'rkt@amararaja.com','bgb1@amararaja.com','kjgb@amararaja.com','thp@amararaja.com','argcplsprd@amararaja.com',
	'dcb1@amararaja.com','dk1@amararaja.com','kur@amararaja.com','lpc1@amararaja.com','epp@amararaja.com'],
	subject ='Production Report from FOF - CD2, '+ obj.start_date + ' to '+ obj.end_date, # Subject
	body = str(body)                       # Body
	)
	
	
########### for Daily Report . Author Sid Date 05/12/2025 #############################3

def cd2_production_email_daily():
	date = system.date.now()
	print date
	a_startDate = system.date.addDays(date, -1)
	daily = True
	obj = CD2.Get.Production(system.date.addMinutes(a_startDate, -20), True, daily)
	temp_list = [{'tableName':'M650T11_26_54', 'line':'D', 'machine':'M1','machine_name':'650T-11','recipe':'Q8 container M1 WITH AIR Eject'}, {'tableName':'M350T10_26_47', 'line':'C', 'machine':'M3','machine_name':'350T-10','recipe':'4AH CONTAINER -B1-B4'}]
	overAll = []
	sl_no = 1
	
	body = ""
	body += "<html>\n"
	body += "<head>\n"
	body += '<meta http-equiv="Content-Type" content="text/html; charset=UTF-8">\n'
	body += "</head>\n"
	
	
	body += '<div style="margin-bottom: 15px; font-size: 14px; color: #444;">\n'
	body += '<strong>Date:</strong> {shift_date} <br>\n<strong>Shift:</strong> {shift_code}\n'.format(shift_date=obj.start_date, shift_code='A')
	body += '</div>\n'
	
	body += '<body style="font-family: Calibri, Arial, sans-serif; font-size: 14px; line-height: 1.6; color: #333;">\n'
	body += '<div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 8px; background-color: #f9f9f9;'
	body += '<div style="background-color: white; padding: 15px; border-radius: 5px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); margin-top: 20px;">\n'
	body += '<h3 style="color: #2c5aa0; margin-top: 0; border-bottom: 2px solid #2c5aa0; padding-bottom: 5px;">\n'
	body += " Production Details\n"
	body += "</h3>\n"
	
	body += '<table style="width: 100%; border-collapse: collapse; font-size: 13px;">\n'
	body += '<tr style="background-color: #f0f8ff;">\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; width: 100px;">Sl No.</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; width: 100px;">Line</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; width:100px;">Machine</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; width:200px;">Machine Name</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; width:200px;">Cycle Count</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; width:200px;">Mold Name</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; width:200px;">Cavity</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; width:200px;">Production Count</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; width:200px;">OEE</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; width:200px;">Performance</td>\n'
	body += '<td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; width:200px;">Availability</td>\n'
	body += "</tr>\n"
	parent = system.tag.browse('[default]Edge Nodes/AREML/CD2/P05', {'tagType': 'udtinstance'})
	for t in parent:
		print 'Started Loop'
		lineName = t['name']
		linePath = str(t['fullPath'])
		line = system.tag.read(linePath +'/kpi_line_name').value
		machineTags = system.tag.browse(linePath)
		for m in machineTags:
			print 'started_machine_loop'
			machinePath = str(m['fullPath'])
			machine = m['name']
			in_use = system.tag.read(machinePath+'/in_use').value
			if in_use:
				recipe  = system.tag.read(machinePath+'/meta_recipes').value
				tableName = system.tag.read(machinePath+'/parameters.tableName').value
				machineName = system.tag.read(machinePath+'/kpi_machine_Name').value
				recipe = obj.fetch_available_recipes(tableName)
				try:
					meta = obj.get_meta_data(line,machine,recipe)
					cavity = meta[2]
				except:
					cavity = 1
				k = obj.common_KPIs_CD2_rev1(table_name= tableName,line_name = line, machine_id = machine)
				
				production  = k.get('production')
				print 'production_mail: ', production
				cycle_count = k.get('cycle_count')
				oee = round(k.get('oee'),2)
				performance = round(k.get('performance'),2)
				availability = round(k.get('availability'),2)
				trg_production = k.get('trg_production')
				if not production:
					continue
				
				overAll.append([line, machine, production])
				body += "<tr>\n"
				body += '<td style="padding: 10px; border: 1px solid #ddd;">{sl_no}</td>\n'.format(sl_no = sl_no)
				body += '<td style="padding: 10px; border: 1px solid #ddd;">{line}</td>\n'.format(line = line)
				body += '<td style="padding: 10px; border: 1px solid #ddd;">{machine}</td>\n'.format(machine= machine)
				body += '<td style="padding: 10px; border: 1px solid #ddd;">{machineName}</td>\n'.format(machineName= machineName)
				body += '<td style="padding: 10px; border: 1px solid #ddd;">{cycleCount}</td>\n'.format(cycleCount= cycle_count)
				body += '<td style="padding: 10px; border: 1px solid #ddd;">{recipe}</td>\n'.format(recipe= recipe)
				body += '<td style="padding: 10px; border: 1px solid #ddd;">{cavity}</td>\n'.format(cavity= cavity)
				body += '<td style="padding: 10px; border: 1px solid #ddd;">{count}</td>\n'.format(count = production)
				body += '<td style="padding: 10px; border: 1px solid #ddd;">{OEE}</td>\n'.format(OEE = oee)
				body += '<td style="padding: 10px; border: 1px solid #ddd;">{Performance}</td>\n'.format(Performance = performance)
				body += '<td style="padding: 10px; border: 1px solid #ddd;">{Availability}</td>\n'.format(Availability = availability)
				body += "</tr>\n"
				sl_no += 1
	
	body += "</table>\n"
	body += "</div>\n"
	body += "</div>\n"
	body += "</body>\n"
	body += "</html>"
	
	body +="\n\n\n\n"
	system.net.sendEmail(
	smtpProfile = "AREM_SMTP",    # SMTP host
	fromAddr ='sid1@amararaja.com',    # From

	to = ['ykk@amararaja.com','agarwal.suhani@bcg.com',
	'rkt@amararaja.com','bgb1@amararaja.com','kjgb@amararaja.com','thp@amararaja.com','argcplsprd@amararaja.com',
	'dcb1@amararaja.com','dk1@amararaja.com','kur@amararaja.com','lpc1@amararaja.com','epp@amararaja.com','mtb1@amararaja.com','bb3@amararaja.com'],
	subject ='Daily Report from FOF - CD2, '+ obj.start_date + ' to '+ obj.end_date, # Subject
	body = str(body)                       # Body
	)
#def sendDBDownAlert(dbname, table_name, time, alert_type):
#    smtp_profile = "AREM_SMTP"
#    from_email = "sid1@amararaja.com"
#
#    # Email groups
#    ABD2 = [
#        "yvssr@amararaja.com",
#        "sib1@amararaja.com",
#        "ehgn@amararaja.com",
#        "gik@amararaja.com",
#        "pvs3@amararaja.com",
#        "abd2asm@amararaja.com",
#        "abd2qaass@amararaja.com",
#        "nnk@amararaja.com",
#        "mrc@amararaja.com"
#    ]
#
#    TRACEABILITY_CD2 = [
#        "rkt@amararaja.com",
#        "ykk@amararaja.com",
#        "epp@amararaja.com"
#    ]
#
#    DAQ = [
#        "apmas@amararaja.com",
#        "svm@amararaja.com",
#        "sck1@amararaja.com"
#    ]
#
#    TRACEABILITY = [
#        "ysc@amararaja.com"
#    ]
## "skbt@amararaja.com",
#    ALL = [
#        "bb3@amararaja.com",
#        "yshn@amararaja.com",
#        "rr16@amararaja.com",
#        "avin@axcend.com"
#    ]
#
#    # Select recipients based on alert type
#    if alert_type == "ABD2":
#        to_email = ABD2 + ALL
#    elif alert_type == "DAQ":
#        to_email = DAQ + ABD2 + ALL
#    elif alert_type == "TRACEABILITY":
#        to_email = TRACEABILITY + ALL
#    elif alert_type == "CD2":
#        to_email = TRACEABILITY_CD2 + ALL
#    else:
#        to_email = ALL  # fallback
#
#    subject = "ALERT: Database/Table Down - {}".format(dbname)
#
#    body = """    
#Hi Team,
#
#There is no data in {dbname} from {time} in {table_name}.
#
#Database Name : {dbname}
#Table Name    : {table_name}
#Down Since    : {time}
#
#Kindly investigate and resolve the issue at the earliest.
#
#Regards,
#Axcend Team
#""".format(
#        dbname=dbname,
#        table_name=table_name,
#        time=time
#    )
#
#    system.net.sendEmail(
#        smtpProfile=smtp_profile,
#        fromAddr=from_email,
#        to=to_email,
#        subject=subject,
#        body=str(body),
#        priority=1
#    )
#####################################################################################################################
# Author: Mohan Deepak
# Timestamp: 07/07/2026
# Modified By: added success rate of email sent 
# Description: Function to send a email  when DAQ and Traceability are down.
#####################################################################################################################
def sendDBDownAlert(dbname, table_name, time, alert_type):
    smtp_profile = "AREM_SMTP"
    from_email = "sid1@amararaja.com"

    # Email groups
    ABD2 = [
        "yvssr@amararaja.com",
        "sib1@amararaja.com",
        "ehgn@amararaja.com",
        "gik@amararaja.com",
        "pvs3@amararaja.com",
        "abd2asm@amararaja.com",
        "abd2qaass@amararaja.com",
        "nnk@amararaja.com",
        "mrc@amararaja.com"
    ]

    TRACEABILITY_CD2 = [
        "rkt@amararaja.com",
        "ykk@amararaja.com",
        "epp@amararaja.com"
    ]

    DAQ = [
        "apmas@amararaja.com",
        "svm@amararaja.com",
        "sck1@amararaja.com"
    ]

    TRACEABILITY = [
        "ysc@amararaja.com"
    ]

    ALL = [
        "bb3@amararaja.com",
        "yshn@amararaja.com",
        "rr16@amararaja.com",
        "avin@axcend.com"
    ]

    # Select recipients based on alert type
    if alert_type == "ABD2":
        to_email = ABD2 + ALL
    elif alert_type == "DAQ":
        to_email = DAQ + ABD2 + ALL
    elif alert_type == "TRACEABILITY":
        to_email = TRACEABILITY + ALL
    elif alert_type == "CD2":
        to_email = TRACEABILITY_CD2 + ALL
    else:
        to_email = ALL

    subject = "ALERT: Database/Table Down - {}".format(dbname)

    body = """
Hi Team,

There is no data in {dbname} from {time} in {table_name}.

Database Name : {dbname}
Table Name    : {table_name}
Down Since    : {time}

Kindly investigate and resolve the issue at the earliest.

Regards,
Axcend Team
""".format(
        dbname=dbname,
        table_name=table_name,
        time=time
    )

    try:
        system.net.sendEmail(
            smtpProfile=smtp_profile,
            fromAddr=from_email,
            to=to_email,
            subject=subject,
            body=str(body),
            priority=1
        )

        # Email sent successfully
        system.tag.writeBlocking(
            ["[default]Testing/Email_Notification"],
            [100.0]
        )

    except Exception as e:
        # Email failed
        system.tag.writeBlocking(
            ["[default]Testing/Email_Notification"],
            [0.0]
        )

        system.util.getLogger("EmailAlert").error(
            "Failed to send DB Down Alert: {}".format(str(e))
        )

        # Optional: re-raise the exception if you want the caller to know it failed
        # raise
        
#####################################################################################################################
# Author: Avin kumar
# Timestamp: 23/07/2026
# Modified By:
# Description: Function to send a email  when Azure are down.
#####################################################################################################################
def sendAzureConnectionAlert(connectionName, isOnline):
    smtp_profile = "AREM_SMTP"
    from_email = "sid1@amararaja.com"

    to_email = [
        "avin@axcend.com",
        "akash.sree@axcend.com",
        "nikhil.farande@axcend.com",
        "mohan.deepak@axcend.com"
    ]

    currentTime = system.date.format(system.date.now(), "dd-MM-yyyy HH:mm:ss")

    if isOnline:
        subject = "INFO: Azure Connection Restored - {}".format(connectionName)

        body = """
			Hi Team,
			
			The Azure connection has been restored.
			
			Connection Name : {}
			Status          : ONLINE
			Restored At     : {}
			
			Communication with Azure has resumed successfully.
			
			Regards,
			Axcend Team
			""".format(connectionName, currentTime)

    else:
        subject = "ALERT: Azure Connection Lost - {}".format(connectionName)

        body = """
			Hi Team,
			
			The Azure connection has been lost.
			
			Connection Name : {}
			Status          : OFFLINE
			Down Since      : {}
			
			Kindly investigate and restore the connection.
			
			Regards,
			Axcend Team
			""".format(connectionName, currentTime)

    try:
        system.net.sendEmail(
            smtpProfile=smtp_profile,
            fromAddr=from_email,
            to=to_email,
            subject=subject,
            body=body,
            priority=1
        )

        system.util.getLogger("AzureAlert").info(
            "Alert sent for {}".format(connectionName)
        )

    except Exception as e:
        system.util.getLogger("AzureAlert").error(str(e))

############################################
###### Send Database connection Alerts #####
def sendDatabaseConnectionAlert(connectionName, isOnline):

    smtp_profile = "AREM_SMTP"
    from_email = "sid1@amararaja.com"

    to_email = [
        "avin@axcend.com",
        "akash.sree@axcend.com",
        "nikhil.farande@axcend.com",
        "noor.mohammed@axcend.com",
        "ashwin.m@axcend.com"
    ]

    currentTime = system.date.format(
        system.date.now(),
        "dd-MM-yyyy HH:mm:ss"
    )

    if isOnline:

        subject = "INFO: Database Connection Restored - {}".format(connectionName)

        body = """
			Hi Team,
			
			The database connection has been restored.
			
			Connection Name : {}
			Status          : ONLINE
			Restored At     : {}
			
			Communication with the database has resumed successfully.
			
			Regards,
			Axcend Team
			""".format(connectionName, currentTime)

    else:

        subject = "ALERT: Database Connection Lost - {}".format(connectionName)

        body = """
				Hi Team,
				
				The database connection has been lost.
				
				Connection Name : {}
				Status          : OFFLINE
				Down Since      : {}
				
				Kindly investigate and restore the database connection.
				
				Regards,
				Axcend Team
				""".format(connectionName, currentTime)

    try:

        system.net.sendEmail(
            smtpProfile=smtp_profile,
            fromAddr=from_email,
            to=to_email,
            subject=subject,
            body=body,
            priority=1
        )

        system.util.getLogger("DatabaseAlert").info(
            "Database alert sent for {}".format(connectionName)
        )

    except Exception as e:

        system.util.getLogger("DatabaseAlert").error(
            "Failed to send database alert for {}: {}".format(
                connectionName, str(e)
            )
        )
                