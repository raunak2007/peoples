import re,unicodedata
def counties(f='geos.txt'):
    o={}
    for l in open(f,encoding='utf-8'):
        q=l.rstrip('\n').split('|')
        if len(q)<42 or q[2]!='050':continue
        fp=q[-4 if len(q)<46 else 40][-5:] if False else next(x for x in q if x.startswith('0500000US'))[-5:]
        nm=q[q.index('0500000US'+fp)+1].split(',')[0];n=unicodedata.normalize('NFKD',nm).encode('ascii','ignore').decode()
        z=lambda s:re.sub('[^a-z]','',s.lower());b=re.sub(r' (County|Parish|Borough|Census Area|Municipality|City and Borough|city)$','',n)
        o[(fp[:2],z(n))]=fp
        if n.endswith(' city'):o.setdefault((fp[:2],z(b)),fp)
        else:o[(fp[:2],z(b))]=fp
    return o
