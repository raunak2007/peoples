import sys,struct,zlib,subprocess,json
sys.argv.append(''); s=sys.argv[1]; W={b'247',b'440',b'416',b'417',b'421',b'313',b'312',b'362',b'332'}
src=open('../us3/st.py').read()
src=src.replace("if b'231' in l or b'202' in l:\n                r=l.split(b',')\n                if r[pb].strip(b'\"').lstrip(b'0') in(b'231',b'202')","r=l.split(b',',pb+1)\n            if len(r)>pb and r[pb].strip(b'\"').lstrip(b'0') in W:\n                r=l.split(b',')\n                if 1")
assert 'if 1' in src; exec(src)
