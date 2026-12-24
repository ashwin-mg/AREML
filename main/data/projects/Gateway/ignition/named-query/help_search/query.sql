SELECT Module, ScreenName, Section, Content
FROM PMS_HelpContent
WHERE upper(module) like '%'+ upper(:search) +'%' or upper(section) like '%'+ upper(:search) +'%' 
or upper(keywords) like '%'+ upper(:search) +'%' or upper(content) like '%'+ upper(:search) +'%'
