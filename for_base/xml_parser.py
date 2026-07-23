import xml.etree.ElementTree as ET

from useful_functions.for_base.profile_parser import profile_parser

tree = ET.parse('../temp/Profile_3_ГРЭНСО_9704219765_29012025.xml')
root = tree.getroot()

profile_parser(root)

