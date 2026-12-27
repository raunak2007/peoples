import csv,glob,sys
o=[]
for f in glob.glob(sys.argv[1]+'/*.csv'):
    try:
        d={r['field_id']:r for r in csv.DictReader(open(f,encoding='utf-8-sig'))}; n=lambda k: float(d[k]['value'].replace(',',''))
        if 'Asian' not in d['B.206']['field_label']: print('lab',f); continue
        o.append((100*n('B.206')/n('B.210'),f.split('/')[-1][:-4],int(n('B.206')),int(n('B.210')),d.get('B.201',{}).get('value')))
    except Exception as e: print(f.split('/')[-1],repr(e)[:40],end='; ')
print()
for r in sorted(o,reverse=True): print(f'{r[0]:.1f}%',*r[1:])
