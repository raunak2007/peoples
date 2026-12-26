from q import *
import json,time
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
S='ZHENG ZHANG LIN CHEN WANG LIU HUANG LI XU ZHU SHEN GU QIAN YAO ZHAO SUN GUO GAO'.split()
U='https://maps.clarkcountynv.gov/arcgis/rest/services/GISMO/Address/MapServer/2'
i=get(U,{'f':'json'},20); F=[f['name'] for f in i['fields']]; print(F,i.get('maxRecordCount'))
t=time.time(); print(get(U+'/query',{'f':'json','where':"owner LIKE 'CHEN %'",'outFields':'*','returnGeometry':'false','resultRecordCount':3},40).get('features'),get(U+'/query',{'f':'json','where':"owner LIKE 'CHEN%'",'returnCountOnly':'true'},40),get(U+'/query',{'f':'json','where':"1=1",'returnCountOnly':'true'},40),time.time()-t)
