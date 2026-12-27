import subprocess,urllib.parse as up,csv,io,sys
from concurrent.futures import ThreadPoolExecutor
B='https://visualizedata.ucop.edu/t/Public/views/Disaggregateddata/Enrollment.csv?'
def g(kw):
    o=subprocess.run(['curl','-sSL','-m','60',B+up.urlencode(kw,quote_via=up.quote)],capture_output=True,text=True).stdout
    return {(r['Broad category'],r['Category'],r['Collection Status']):r['Value'] for r in csv.DictReader(io.StringIO(o)) if r['ACADEMIC_YEAR'] in('2023',)} if o.startswith('ACAD') else o[:100]
if __name__=='__main__':
    T=[{}, {'Campus':'Berkeley'},{'Campus':'UC Berkeley'},{'Campus':'Berkeley','Student level':'Undergraduate'},{'Campus':'Berkeley','Student Level':'Undergraduate'},{'Campus':'Berkeley','Residency':'California resident'},{'Campus':'Berkeley','Residency':'International'},{'CAMPUS':'Berkeley'}]
    with ThreadPoolExecutor(4) as ex: 
        for t,r in zip(T,ex.map(g,T)): print(t, {k[1]:v for k,v in r.items() if k[0]=='Asian'} if isinstance(r,dict) else r)
    print(sorted({(k[0],k[1],k[2]) for k in g({})}))
