exec(open('base.py').read())
N={int(x['attributes']['PUMA']):x['attributes']['NAME'].replace('Los Angeles County','').replace(' PUMA','') for x in json.load(open('lap.json'))['features']}
used={3737,3736,3738,3710,3715,3716,3717,3718,3709,3714,3713,3739,3776,3770,3748,3728,3731,3768,3761,3760,3764,3744,3735,3734}
for sp,p in sorted(((pu(p)[lambda x:x.LANP.isin([1970,2000,2050])].PWGTP.sum(),p) for p in N if p not in used),reverse=True):
    try: c='%.2f±%.2f n=%d'%cant(pu(p))
    except Exception: c='-'
    print(p,sp,c,N[p][:95])
