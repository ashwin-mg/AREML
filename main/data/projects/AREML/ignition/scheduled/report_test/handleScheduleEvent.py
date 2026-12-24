def handleScheduleEvent():
	from datetime import datetime
	logger = system.util.getLogger('Production Email')
	plant = 'ABD2'
	from_email = 'sid1@amararaja.com'
#	to_email = ['surjith.j@axcend.com','sidharth.v@axcend.com', 'anil.kumar@axcend.com','yvssr@amararaja.com','rr16@amararaja.com','anitha@amararaja.com',
#	'g.santosh@bcg.com', 'bb3@amararaja.com', 'yshn@amararaja.com','sib1@amararaja.com','ehgn@amararaja.com','mrc@amararaja.com','nnk@amararaja.com','vra2@amararaja.com']
	to_email = ['anil.kumar@axcend.com','surjith.j@axcend.com','sidharth.v@axcend.com']
	shiftDetails  = system.tag.read('[default]Shift/ShiftDetails').value.toDict()
	shift = shiftDetails.get('ShiftName')
	shift_start = shiftDetails.get('StartDateTime')
	dt = datetime.strptime(shift_start, "%b %d, %Y, %I:%M:%S %p")

# Extract only the date
	only_date = dt.date()
	subject = 'Production Report from FOF for %s Shift - %s  at shift change'%(shift_start, shift)
	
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
	
	body =Utility.Email.getEmailBody(ovl= str(ovl_count), l1=str(l1), l2=str(l2), l3=str(l3),l4=str(l4),l5= str(l5), l6=str(l6), l7=str(l7),l8= str(l8),date = only_date)
	system.net.sendEmail(
	smtpProfile = "AREM_SMTP",    # SMTP host
	fromAddr = from_email,    # From
	to = to_email, # To list
	subject =subject, # Subject
	body = str(body)                       # Body
	)
	logger.info(str(system.date.now()))