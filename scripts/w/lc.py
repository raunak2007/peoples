from q import *
import time
from concurrent.futures import ThreadPoolExecutor
B='https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/AGOL/MassachusettsPropertyTaxParcels/MapServer/4/query'
# towns whose owner names are not all upper case, found by any owner containing a lower-case 'e' 
T='243 40 244 336 220 266 50 285 307 46 189 73 199 317 335 165 176 2 330 67 37 288 315 198 333 155 48 342 23 347 178 246 344 274 93 49 314 10 26 207 308 100 160 56 35'.split()
def f(t):
    r=get(B,{'f':'json','where':f"TOWN_ID={t} AND OWNER1 LIKE '%e%'",'returnCountOnly':'true'},45); return t,r.get('count',str(r)[:60])
t0=time.time()
with ThreadPoolExecutor(5) as e: R=dict(e.map(f,T))
print(round(time.time()-t0),R)
