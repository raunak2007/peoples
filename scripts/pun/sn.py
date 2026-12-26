import csv,re,json,sys,numpy as np
from collections import Counter,defaultdict
SN="BRAR SIDHU DHALIWAL GILL SEKHON SRAN DEOL GREWAL DHILLON JOHAL PUREWAL SAHOTA SANGHA SANGHERA BAINS HEER DOSANJH ATWAL THANDI SAMRA HOTHI HUNDAL BASRA DHESI HAYER KANG KOONER MINHAS SANDHU RANDHAWA BAJWA KAHLON PANNU CHEEMA CHAHAL AUJLA CHHINA VIRK SOHAL BOPARAI DHINDSA BHULLAR TOOR".split()
AL={'DHILON':'DHILLON','DHALLIWAL':'DHALIWAL','DHALIWALA':'DHALIWAL','DHARIWAL':None,'CHINA':'CHHINA','CHINNA':'CHHINA','CHHEENA':'CHHINA','BRAAR':'BRAR','BARAR':'BRAR','GAREWAL':'GREWAL','SIDHOO':'SIDHU','SIDDHU':'SIDHU','SANDHOO':'SANDHU','PANNUN':'PANNU','PANNOO':'PANNU','CHAHIL':'CHAHAL','BHULAR':'BHULLAR','BOPARAY':'BOPARAI','SEKHO':'SEKHON','SEKHOAN':'SEKHON','RANDHWA':'RANDHAWA','KAHLO':'KAHLON','SANGHEDA':'SANGHERA','DOSANJ':'DOSANJH','AULAKH':None}
ND=lambda n:'Majha' if n<=25 else 'Doaba' if n<=48 else 'Malwa'
def clean(n):
    n=re.split(r'\bS/O\b|\bALIAS\b|\bD/O\b|\bW/O\b|\bURF\b|[@(]',n.upper())[0]; return [w for w in re.sub('[^A-Z ]',' ',n).split() if w not in('DR','S','SMT','SH','ADV','CAPT','COL')]
P=set(); 
for r in csv.DictReader(open('dl/da.csv')):
    w=clean(r['NAME']); 
    if w: P.add((w[0],AL.get(w[-1],w[-1]),int(r['AC_NO'])))
OLD={'GURDASPUR':'Majha','PATHANKOT':'Majha','AMRITSAR':'Majha','TARN TARAN':'Majha','TARANTARAN':'Majha','JULLUNDUR':'Doaba','JALANDHAR':'Doaba','KAPURTHALA':'Doaba','HOSHIARPUR':'Doaba','NAWANSHAHR':'Doaba','NAWAN SHAHR':'Doaba','NAWAN SHEHAR':'Doaba'}
Z=[(f,l,ND(a),a) for f,l,a in P]; d7=Counter()
for r in csv.reader(open('dl/m2007.csv')):
    if len(r)<8 or r[1]!='2007': continue
    w=clean(r[7]); D=r[4].upper().strip(); d7[D]+=1
    if w: Z.append((w[0],AL.get(w[-1],w[-1]),OLD.get(D,'Malwa'),1000+hash(r[2])%997))
R=['Malwa','Doaba','Majha']; seen=set(); C={r:Counter() for r in R}; rows=[]
for f,l,g,a in Z:
    if l in SN and (f,l,g) not in seen: seen.add((f,l,g)); C[g][l]+=1; rows.append((SN.index(l),R.index(g),a))
if __name__=='__main__':
    print(dict(d7)); print('all candidates',len(Z),'with clan surname',{r:sum(C[r].values()) for r in R})
    tot={r:sum(1 for z in Z if z[2]==r) for r in R}; print('tot',tot)
    for s in sorted(SN,key=lambda s:-sum(C[r][s] for r in R)): print(s,[C[r][s] for r in R],end='; ')
    print(); oth=Counter(l for f,l,g,a in Z if l not in SN); print(oth.most_common(70))
json.dump(rows,open('rows.json','w'))
