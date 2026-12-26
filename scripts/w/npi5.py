import re
s=open('npi4.py').read(); s=s[:s.index('Z={')]+"Z={'SF':['941']}\n"+s[s.index('def one'):]; exec(s.replace('npi4.json','npi5.json'))
