import csv,sys,json
S=set('ZHENG ZHANG LIN CHEN WANG LIU HUANG LI XU ZHU SHEN GU QIAN YAO ZHAO SUN GUO GAO YANG ZHOU WU HE HU LUO TANG DENG XIE FENG XIAO PENG ZENG LIANG CAI JIANG DONG MA HAN YU CHAN WONG LEUNG CHEUNG HSU TSAI CHANG HUNG WEI YUAN SONG TIAN'.split())
seen=set();n=0
for r in csv.reader(sys.stdin):
    n+=1
    if len(r)<22: continue
    ln=r[16].strip().upper(); fn=r[17].strip().upper()
    if not ln and r[15]:
        p=r[15].upper().split(','); ln=p[0].strip(); fn=p[1].strip() if len(p)>1 else ''
        if len(p)==1 and ln: w=ln.split(); ln,fn=w[-1],' '.join(w[:-1])
    if ln in S and fn: seen.add((ln,fn.replace(' ','').replace('-','')[:12],r[19].strip().upper().replace('.',''),r[20][:2].upper(),r[21][:3].upper()))
json.dump(sorted(seen),open(sys.argv[1],'w')); print(sys.argv[1],n,len(seen))
