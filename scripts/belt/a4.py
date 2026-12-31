from prep import *
s=pd.read_csv('sci_in_us.csv');s['i']=s.user_region.str[4:-2].astype(int);u=pd.read_csv('usa1.csv');s['us']=s.friend_region.map(dict(zip(u.gid1,u.name1)))
s['m']=s.scaled_sci*s.i.map(POP);M=s.pivot_table(index='us',columns='i',values='m').fillna(0);S=100*M.div(M.sum(axis=1),axis=0)
C=s.pivot_table(index='us',columns='i',values='scaled_sci')
for i,n in((34,'UP'),(19,'MP'),(12,'Haryana')):
    print('\n',n);print(pd.DataFrame({'sci':C[i],'pct_of_Indian_ties':S[i].round(1)}).sort_values('sci',ascending=False).head(12).to_string())
    print(' by share:',S[i].sort_values(ascending=False).head(10).round(1).to_dict())
