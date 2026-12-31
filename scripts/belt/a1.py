from prep import *
def wmed(x,w):
    o=np.argsort(x);x=x[o];c=np.cumsum(w[o]);return x[np.searchsorted(c,c[-1]/2)]
def se(v):return np.sqrt(4/80*((v[1:]-v[0])**2).sum())
rows=[]
for l in ['Hindi','Telugu','Gujarati','Tamil','Punjabi','Malayalam','Marathi','Kannada','Bengali','Urdu','English only']:
    q=A[A.lang==l];r={'lang':l,'n':len(q),'k':round(q.PWGTP.sum()/1e3)};w=q[W].to_numpy(float)
    f=q[q.ft];fw=f[W].to_numpy(float);e=f.earn.to_numpy();v=np.array([wmed(e,fw[:,i]) for i in range(81)]);r['med_FT_earn']=f'{v[0]/1e3:.0f}k±{1.96*se(v)/1e3:.0f}'
    for m in('ba','grad','tech','engvw','emp','cit','pov','AGEP','yrs'):
        x=q[m].to_numpy(float);k=~np.isnan(x);v=(w[k]*x[k][:,None]).sum(0)/w[k].sum(0);r[m]=f'{v[0]:.1f}±{1.96*se(v):.1f}'
    rows.append(r)
pd.set_option('display.width',260);pd.set_option('display.max_columns',30);print('India-born, 25-64');print(pd.DataFrame(rows).to_string(index=False))
# adjusted: Hindi vs all other Indian languages
q=A[A.lang.isin(list(LN.values()))].copy()
def fit(q,y,base):
    s=q.STATE.astype(int);X=[np.ones(len(q))]+[(q.lang==l).to_numpy(float) for l in LN.values() if l!=base]
    a=q.AGEP.to_numpy(float);t=q.yrs.fillna(0).to_numpy(float);X+=[a,a*a/100,t,t*t/100,q.male/100.]+[(q.yr==k).to_numpy(float) for k in sorted(q.yr.unique())[1:]]+[(s==k).to_numpy(float) for k in sorted(s.unique())[1:]]
    X=np.column_stack(X);yv=q[y].to_numpy(float);b=[]
    for c in W:
        w=q[c].to_numpy(float)[:,None];b.append(np.linalg.lstsq(X.T@(w*X),X.T@(w[:,0]*yv),rcond=None)[0])
    b=np.array(b);n=[l for l in LN.values() if l!=base];return {l:(b[0,i+1],np.sqrt(4/80*((b[1:,i+1]-b[0,i+1])**2).sum())) for i,l in enumerate(n)}
f=q[q.ft].copy();f['le']=np.log(f.earn.clip(lower=1000))
print('\nadjusted gap vs Hindi (age, sex, years in US, survey year, state)')
F={'log FT earnings':fit(f,'le','Hindi'),**{m:fit(q,m,'Hindi') for m in('ba','grad','tech','engvw')}}
print(pd.DataFrame({k:{l:f'{a:.3f}±{1.96*s:.3f}' for l,(a,s) in v.items()} for k,v in F.items()}).to_string())
