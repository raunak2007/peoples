s=open('beng.py').read()
q=lambda b,l:' '.join(f'36{b}{x}' for x in l.split())
N='\n'.join(f'{n}|{q(b,l)}|{m}|NY' for n,b,l,m in [
('Q Flushing','044','07','20 55 5 18 2'),('Q Ridgewood','044','05','28 54 0 17 1'),('Q Elmhurst/Corona','044','04','39 45 0 14 1'),('Q Jackson Hts','044','03','43 41 0 9 7'),
('Q Fresh Meadows/Briarwood','044','08','36 36 6 20 2'),('Q Bayside','044','11','36 36 6 15 7'),('Q Woodside/LIC/Astoria','044','01 02','36 20 13 16 15'),('Q Forest Hills','044','06','34 19 17 10 20'),('Q Richmond Hill/Ozone Pk/Jamaica','044','09 10 12 13 14','66 22 0 8 4'),
('B Sunset Pk/Borough Pk','043','07 12','25 67 0 7 1'),('B Bay Ridge','043','10','59 37 0 4 0'),('B Sheepshead/Flatbush','043','13 14 15 17 18','76 16 0 8 0'),('B Bensonhurst','043','11','87 10 0 3 0'),('B north','043','01 02 03 04 05 06 08 09 16','52 6 13 19 10')])
s=s.replace("rows=[]\n","rows=[]\nAR=[l for l in AR if l[:7] not in('Queens|','Brookly')]+NN.split('\\n')\n",1).replace('[:9]','[:16]')
s="NN='''"+N+"'''\n"+s.split('# direct census')[0]+'''
x=np.array([r[4] for r in rows])
for t in(1,2,3): print('live where >=%d%% Bengali'%t,(100*(W[:,None]*S*(x>=t)[:,None]).sum(0)/(W[:,None]*S).sum(0)).round(1))
hi=x>=3; print('mix in >=3%',(W[hi,None]*S[hi]).sum(0)/W[hi].sum(),W[hi].sum())
print('without Sunset/BP', e(np.array([r[0][:8]!='B Sunset' for r in rows])))
I=x; print('no Sunset all',((W[:,None]*S*I[:,None])[[r[0][:8]!='B Sunset' for r in rows]].sum(0)/(W[:,None]*S)[[r[0][:8]!='B Sunset' for r in rows]].sum(0)).round(2))
ch=d.RAC2P19.isin([43,44])|d.RAC2P24.isin([4000,4005])
sm=d.p.where(1>0); print('Bengali pct US',100*d.p[B].sum()/d.p.sum(),'Chinese householder speaking Bengali',(ch&B).sum())
'''
open('sp2.py','w').write(s)
