s=open('sp2.py').read().split("g=np.random")[0]
exec(s)
q=sorted(rows,key=lambda r:-r[2]*r[3][3])
print('by count');[print(f'{r[0]:<32}{r[1]:<4} cn {r[2]:.0f} north {r[2]*r[3][3]:.0f} {100*r[3][3]:.0f}%') for r in q[:28]]
print('by share');[print(f'{r[0]:<32} {r[2]:.0f} {100*r[3][3]:.0f}%  n={r[2]*r[3][3]:.0f}') for r in sorted(rows,key=lambda r:-r[3][3])[:14]]
for m in np.unique(M): print(m,round(sum(r[2]*r[3][3] for r in rows if r[1]==m)),round(sum(r[2] for r in rows if r[1]==m)))
