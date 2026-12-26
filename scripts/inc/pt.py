import json,urllib.request,ssl,concurrent.futures as F
c=ssl.create_default_context(cafile='/etc/ssl/cert.pem')
P={'Edison N (Oak Tree/Inman)':(-74.355,40.586),'Edison central':(-74.40,40.53),'Edison S (Raritan Ctr)':(-74.36,40.505),'Edison W (Stelton)':(-74.415,40.515),'Iselin':(-74.322,40.575),'S Brunswick Monmouth Jct':(-74.545,40.38),'S Brunswick Kendall Pk':(-74.56,40.42),'S Brunswick Dayton':(-74.51,40.375),'Plainsboro':(-74.585,40.335),'Monroe':(-74.43,40.335),'Cranbury':(-74.515,40.315),'Hightstown':(-74.523,40.269),'East Windsor N':(-74.545,40.285),'East Windsor S':(-74.53,40.25),'West Windsor':(-74.62,40.30),'Robbinsville':(-74.60,40.22),'N Brunswick':(-74.48,40.45),'Princeton':(-74.66,40.35)}
def g(i):
    n,(x,y)=i; u=f'https://geocoding.geo.census.gov/geocoder/geographies/coordinates?x={x}&y={y}&benchmark=Public_AR_Current&vintage=Current_Current&layers=all&format=json'
    r=json.load(urllib.request.urlopen(u,timeout=50,context=c))['result']['geographies']; q=[(k,v[0]['GEOID'],v[0]['NAME']) for k,v in r.items() if v and ('Public Use' in k or 'Subdivisions' in k and 'County' in k)]
    return n,q
with F.ThreadPoolExecutor(6) as e:
    for r in e.map(g,P.items()): print(r)
