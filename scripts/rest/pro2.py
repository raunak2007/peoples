import re
src=open('oo.py').read(); exec(src[:src.index("print('ALL US-born")])
exec([l for l in open('pro.py').read().split('\n') if l.startswith('ab=')][0])
u['nm']=u.k.map(lambda k:nm.get(k,''))
def tops(x,n=5):
    W=x[w].sum(); g=x.groupby('POBP')[w].sum().sort_values(ascending=False).head(n); ne=W**2/(x[w]**2).sum()/1.5
    return ' '.join(f'{ab[int(p)]}{100*v/W:.0f}' for p,v in g.items()),164.5*np.sqrt(.25*.75/ne)
print('BASE: birth state of all US-born 25+')
for g in list(C)[:8]: x=u[u.g==g]; print(g,tops(x,6)[0],'| oos only',tops(x[x.oos],6)[0])
print('\nMETRO x GROUP oos origins (n>=60)')
for g in list(C)[:8]:
    print('##',g); L=[]
    for m in MET:
        x=u[(u.g==g)&(u.m==m)&u.oos]
        if len(x)<60: continue
        e=x[x.emp]; p=pr(e,e.prof); b=pr(x,x.ba); t=tops(x); L.append((p[0],f'{m} prof {p[0]:.0f}±{p[1]:.0f} BA {b[0]:.0f} n{len(x)} | {t[0]} (±{t[1]:.0f})'))
    [print('  ',l[1]) for l in sorted(L,reverse=True)]
Z={'Manhattan excl Chinatown':lambda q:q.nm.str.startswith('NYC-Manhattan')&~q.nm.str.contains('Chinatown'),
'NW Brooklyn':lambda q:q.nm.str.contains('Williamsburg|Downtown Brooklyn|Park Slope'),
'SF central/SoMa/Marina':lambda q:q.nm.str.contains('Bernal Heights|South of Market|Marina|Presidio')&q.nm.str.startswith('San Francisco'),
'Peninsula/N Santa Clara':lambda q:q.nm.str.contains('Palo Alto|Mountain View|Redwood City|Cupertino|Sunnyvale|Santa Clara City'),
'Irvine':lambda q:q.nm.str.contains('Irvine'),
'LA Westside/beach':lambda q:q.nm.str.contains('Santa Monica|Culver|Marina del Rey|Manhattan Beach|Westwood|Beverly|Brentwood|West Los Angeles|Mar Vista|Palms'),
'Seattle city':lambda q:q.nm.str.startswith('Seattle City'),'Seattle Eastside':lambda q:q.nm.str.contains('Bellevue|Redmond|Kirkland|Issaquah|Sammamish'),
'Boston/Cambridge/Somerville/Brookline':lambda q:(q.STATE==25)&q.nm.str.contains('Boston|Cambridge|Somerville|Brookline'),
'DC/Arlington/Bethesda':lambda q:q.nm.str.contains('District of Columbia|Arlington County|Alexandria|Bethesda'),
'Chicago north/central':lambda q:q.nm.str.contains('Near North|Near West|Lincoln Park|Lake View|Logan Square')&(q.STATE==17),
'Atlanta city':lambda q:q.nm.str.contains('Atlanta City')&(q.STATE==13),'Philadelphia central':lambda q:q.nm.str.contains('Philadelphia City \\(Central'),
'Houston inner':lambda q:(q.STATE==48)&q.nm.str.contains('Houston')&q.nm.str.contains('Inside Loop I-610|Inside I-610')}
print('\nZONES')
for z,h in Z.items():
    q=u[h(u)]; print('##',z,q.nm.nunique(),'pumas')
    for g in ['ALL']+list(C)[:8]:
        a=q[q.g!=''] if g=='ALL' else q[q.g==g]; x=a[a.oos]
        if len(x)<50: continue
        e=x[x.emp]; p=pr(e,e.prof); s=pr(a,a.oos); t=tops(x,6); print(f'   {g} oos {s[0]:.0f}±{s[1]:.0f} BA {100*x[w][x.ba].sum()/x[w].sum():.0f} prof {p[0]:.0f}±{p[1]:.0f} n{len(x)} | {t[0]} (±{t[1]:.0f})')
