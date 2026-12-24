#def test():
#	import os 
#	folder_path=r"‪Z:\SAP_MIGO"
#	files = os.listdir(folder_path)
#	os.path.exists(folder_path)
#	os.path.isdir(folder_path)
#	return files[0]


#def test():
#    import os
#
#    folder_path = r"Z:\SAP_MIGO"
#    filename = "WMMBXY_20260616_041627.XML"
#
#    full_path = os.path.join(folder_path, filename)
#
#    print full_path
#    print "Exists:", os.path.exists(full_path)
#
#    return full_path


def test():
    file_path = r"Z:\SAP_MIGO\WMMBXY_20260616_041627.XML"

    with open(file_path, 'r') as f:
        xml_data = f.read()

    return xml_data
	

#def path():
#	import os
#	folder_path = r"Z:\SAP_MIGO"
#	return "Exists: " + str(os.path.exists(folder_path)) + " IsDir : ", str(os.path.isdir(folder_path))
#	
#	
#	
def get_lead_consumption(folder_path=r"Z:\SAP_MIGO"):

    import os
    return os.path.exists(folder_path)