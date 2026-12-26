import json,urllib.request,ssl,concurrent.futures as F
c=ssl.create_default_context(cafile='/etc/ssl/cert.pem')
P={'Lake Mary':(-81.325,28.759),'Heathrow':(-81.372,28.775),'Sanford':(-81.28,28.80),'Longwood':(-81.345,28.70),'Oviedo':(-81.2,28.67),'Winter Springs':(-81.28,28.69)}
def g(i):
    n,(x,y)=i; u=f'https://geocoding.geo.census.gov/geocoder/geographies/coordinates?x={x}&y={y}&benchmark=Public_AR_Current&vintage=Current_Current&layers=all&format=json'
    r=json.load(urllib.request.urlopen(u,timeout=50,context=c))['result']['geographies']; q=[(k,v[0]['GEOID'],v[0]['NAME']) for k,v in r.items() if v and ('Public Use' in k or 'Subdivisions' in k and 'County' in k)]
    return n,q
with F.ThreadPoolExecutor(6) as e:
    for r in e.map(g,P.items()): print(r)
