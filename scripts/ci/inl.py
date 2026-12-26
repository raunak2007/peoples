s=open('sp2.py').read().split("g=np.random")[0]
exec(s)
for key,t in((lambda r:-r[2]*r[3][4],'count'),(lambda r:-r[3][4],'share')):
    print(t);[print(f'{r[0]:<30}{r[1]:<4} cn {r[2]:.0f} inland {r[2]*r[3][4]:.0f} {100*r[3][4]:.0f}%') for r in sorted(rows,key=key)[:22]]
for m in np.unique(M): print(m,round(sum(r[2]*r[3][4] for r in rows if r[1]==m)),round(sum(r[2] for r in rows if r[1]==m)))
