import json,urllib.request,ssl,concurrent.futures as F
c=ssl.create_default_context(cafile='/etc/ssl/cert.pem')
P={'4S Ranch':(-117.11,33.02),'Del Sur':(-117.13,33.055),'Santaluz':(-117.155,33.02),'RB west':(-117.085,33.01),'N 92127':(-117.10,33.04)}
def g(i):
    n,(x,y)=i; u=f'https://geocoding.geo.census.gov/geocoder/geographies/coordinates?x={x}&y={y}&benchmark=Public_AR_Current&vintage=Current_Current&layers=all&format=json'
    r=json.load(urllib.request.urlopen(u,timeout=50,context=c))['result']['geographies']; q=[(k,v[0]['GEOID'],v[0]['NAME']) for k,v in r.items() if v and ('Public Use' in k or 'Subdivisions' in k and 'County' in k)]
    return n,q
with F.ThreadPoolExecutor(6) as e:
    for r in e.map(g,P.items()): print(r)
