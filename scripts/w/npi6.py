s=open('npi4.py').read(); s=s[:s.index('Z={')]+"Z={'Sac':['958','956','957'],'LV':['890','891'],'HNL':['967','968']}\n"+s[s.index('def one'):]; exec(s.replace('npi4.json','npi6.json'))
