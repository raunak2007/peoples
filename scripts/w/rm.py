exec(open('mp.py').read().split("\nprint('reference'")[0])
D=json.load(open('mnn.json')); own=lambda k:[sum(D.get(str(c),{}).get(s,0) for c in k) for s in S]
A={'Chinatown/LES (CD3)':((4103,),(103,)),'FiDi, Tribeca, SoHo, Village (1-2)':((4121,4101,4102),(101,102)),'Chelsea, Hells Kitchen (4)':((4104,),(104,)),'Midtown, Gramercy, Murray Hill (5-6)':((4165,4105,4106),(105,106)),'Upper West Side (7)':((4107,),(107,)),'Upper East Side (8)':((4108,),(108,)),'Morningside, Hamilton Hts (9)':((4109,),(109,)),'Harlem, E Harlem, Wash Hts (10-12)':((4110,4111,4112),(110,111,112))}
al=sorted(int(x['attributes']['PUMA']) for x in json.load(open('nyp.json'))['features'] if x['attributes']['PUMA'][:3]=='041' or x['attributes']['PUMA'][1:3]=='41'); print(al)
def born(x): b=x[x.POBP.isin([207,209,240])]; T=max(b.PWGTP.sum(),1); return T,[round(100*b[b.POBP==q].PWGTP.sum()/T) for q in(207,209,240)]
def run(n,x,y,homes=True,corr=True):
    T,e,m,k=ad(x); q=fs.fit(y[:8])[1]; c=e[1] if corr else e[0]
    s=sp(x); stu=0
    print('%-38s %6d n=%4d named %.2f raw %.2f±%.2f corr %.2f±%.2f'%(n,T,k,e[2],e[0],m[0],e[1],m[1]),'PRC/HK/TW',born(x),'nonCant Fuj %.2f(%.2f-%.2f)'%(q[1],q[0],q[2]))
    global cant; o=cant; cant=lambda z:(c,m[1] if corr else m[0],len(z)); go('    ',x,y,q[1]*(1-c),homes); cant=o
if __name__=='__main__':
    seen=[]
    for n,(ps,cd) in A.items():
        ps=[p for p in ps if p in al]; seen+=ps; run(n,pu(*ps),own(cd))
    print('unused',set(al)-set(seen)); allm=co('36061'); run('Rest of Manhattan',allm[allm.P!=3604103],own([int(c) for c in D if c!='103']))
