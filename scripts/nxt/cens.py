import subprocess,json
p=subprocess.Popen(['curl','-s','-m','300','https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/5YRData/acsdt5y2023-b05006.dat'],stdout=subprocess.PIPE)
lab={}
for l in open('../us3/shells.txt',encoding='latin1'):
    f=l.split('|')
    if f[0]=='B05006': lab[f[3]]=f[4]
want=['Vietnam','Nigeria','Ethiopia','Ghana','Guatemala','El Salvador','Haiti','Brazil','Eritrea','Korea','Laos','Cambodia','Nepal','Kenya','Cameroon','Iraq','Lebanon','Honduras','Peru','Ecuador','Colombia','Dominican Republic']
h=p.stdout.readline().decode().strip().split('|'); ix={}
for k,v in lab.items():
    for w in want:
        if v.strip(' :')==w: ix[w]=h.index(k.replace('_','_E'))
print(ix); o={}
for l in p.stdout:
    if l[:7] in(b'0500000',b'1600000') :
        f=l.decode().rstrip('\n').split('|'); o[f[0][:3]+f[0].split('US')[1]]={w:[float(f[i] or 0),float(f[i+1] or 0)] for w,i in ix.items()}
json.dump(o,open('fb.json','w')); print(len(o))
for w in ix: print(w,[(k[3:],round(v[w][0])) for k,v in sorted(((k,v) for k,v in o.items() if k[:3]=='050'),key=lambda x:-x[1][w][0])[:6]])
