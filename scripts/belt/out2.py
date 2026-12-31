import os,re,csv,datetime
from a6 import *
O=os.path.expanduser('~/oss/peoples-research/');now=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M');new=[]
sp=lambda s:re.sub(r'(?<=[a-z.])(?=[A-Z])',' ',s).replace('Districtof Columbia','District of Columbia')
def w(n,t,D):
    f=f"{n}-{re.sub('[^a-z0-9]+','-',t.lower()).strip('-')}.csv";D.to_csv(O+'results/'+f,index=False);new.append([f,now,t,' / '.join(D.columns),len(D)])
rows=[];top=[]
for n,d in RG.items():
    j=np.where((st=='Haryana')&np.isin(dn,d))[0];y=np.log(sh(j));c=lambda a,b:np.corrcoef(a,b)[0,1];ci=boot(lambda q:c(y.values[q],P.values[q]));s=n.split(' ')[0]
    tt=T.iloc[:,j].sum(axis=1)*R.population;us=100*tt/tt.sum();lean=sh(j)/np.average(sh(j),weights=R.indian_residents[B]);res=np.exp(reg(y)[2])
    rows.append((s,'; '.join(d2 for d2 in d if d2 in set(dn[H])),round(100*tt.sum()/allH,1),round(c(y,P),2),ci[0],ci[1],round(c(y,U),2)))
    for r,g in enumerate(us[B].sort_values(ascending=False).head(15).index,1):top.append((s,r,sp(R.county[g]),sp(R.state[g]),round(us[g],1),round(lean[g],1),round(res[g],1)))
w(342,'Haryana regions compared with Punjab ties',pd.DataFrame(rows,columns=['Region','Districts','Share of Haryana US ties (%)','r with Punjab','r low','r high','r with UP MP Bihar Rajasthan']))
w(343,'Haryana districts compared with Punjab ties',pd.DataFrame({'District':D.district,'Ties to Punjab within India (index)':D.iloc[:,1].round(0).astype(int),'r with Punjab across US counties':D.iloc[:,2].round(2),'Share of Haryana US ties (%)':D.iloc[:,3].round(1)}))
w(344,'Counties by ties to each Haryana region',pd.DataFrame(top,columns=['Region','Rank','County','State','Share of US ties (%)','Lean vs average','Times what Punjab and Hindi belt ties predict']))
with open(O+'results/index.csv','a',newline='') as f:csv.writer(f,lineterminator='\n').writerows(new)
