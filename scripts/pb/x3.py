import sys
src=open('x1.py').read().split("if w=='bduk'")[0]; w=sys.argv[1]; exec(src.replace("w=sys.argv[1]\n","",1))
def kp(n): return lab(n.replace(' ',''),{**PKR,'KP/Hazara':'Abbottabad Bajaur Bannu Battagram Buner Charsadda Chitral DeraIsmailKhan Hangu Haripur Karak Khyber Kohat Kohistan Kurram LakkiMarwat LowerDir Malakand Mansehra Mardan Mohmand NorthWaziristan Nowshera Orakzai Peshawar Shangla SouthWaziristan Swabi Swat Tank UpperDir'},'Other')
if w in('pkuk','pkca'):
    S=load('pk_gb.csv')
    if w=='pkca':
        for k,v in load('../ca2/pkca_gb.csv').items(): S[k]=v
    g={x['properties']['shapeID']:x['properties']['shapeName'] for x in json.load(open('gb_PAKold.json'))['features']}; org={k:kp(n) for k,n in g.items()}; org={k:v for k,v in org.items() if v!='Other'}
    for l in (float(sys.argv[2]),):
        M.lam=l; m=M(S,'PK',org,{k:'o' for k in g if k not in org}); print('lam',l)
        if w=='pkuk': show(m,'PK UK',uk(UKP),12)
        else:
            Q=gbn('CAN'); print([n for n in Q if 'Division No. 6' in n or 'Division No. 11' in n or 'Montr' in n or 'Vanc' in n]); show(m,'PK CA',[(n,('CA',Q[n])) for n in 'Toronto;Hamilton--Niagara Peninsula;Kitchener--Waterloo--Barrie;Ottawa;London;Windsor--Sarnia;Montréal;Laval;Calgary;Edmonton;Winnipeg;Saskatoon--Biggar;Regina--Moose Mountain;Lower Mainland--Southwest / L*;Halifax'.split(';')],20)
if w=='bdca':
    S=load('bd_gadm.csv'); pl=[(f'{b}/{c}',('CA',a)) for a,b,c,_ in gz('g41_CAN.zip') if (b,c) in {('DivisionNo.6','Alberta'),('DivisionNo.11','Alberta'),('DivisionNo.11','Manitoba'),('DivisionNo.11','Saskatchewan'),('DivisionNo.6','Saskatchewan')} or b.startswith('Montr') or b=='Laval']
    show(mk(S,'BD',{k:lab(v[0],BR,'Rest (north/west)') for k,v in BGD.items()},{('IN',k):v[1] for k,v in IN.items()}),'BD CA',pl,30)
