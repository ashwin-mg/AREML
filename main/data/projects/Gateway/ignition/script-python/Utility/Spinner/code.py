#####################################################################################################################
# Author: Akash
# Timestamp: 26/11/2025
# Modified By: 
# Description: Functions for spinners.
#####################################################################################################################

def openSpinner():

    system.perspective.openPopup(id = 'spinner', view = "Popup/Spinner",  
    		showCloseIcon = False, draggable = False, resizable = False, 
    		modal = True, overlayDismiss = False, viewportBound = True)
    return
    
def closeSpinner():
	
    system.perspective.closePopup(id = 'spinner')
    return