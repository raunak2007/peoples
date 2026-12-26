import json,math
exec(open('./w/ed2.py').read().split("sub('scripts/cant")[0])
W='./w/'
Z=json.load(open(W+'nyc_z.json')); NM=list(Z)
pum=lambda c:tuple({3:4300,4:4400}[q//100]+q%100 for q in c)
short={0:'Flushing',1:'Elmhurst',2:'Bayside',3:'Forest Hills',4:'Ridgewood',5:'Richmond Hill',6:'Sunset Park',7:'Bay Ridge',8:'Bensonhurst',9:'Sheepshead',10:'North'}
arD=''
for f,r in(('36081',range(6)),('36047',range(6,11))):
    arD+=f'    "{f}": {{'+(',\n'+' '*14).join(f'"{NM[i]}": {pum(Z[NM[i]]["cd"])}'.replace(',)',',)') for i in r)+'},\n'
sub('scripts/cantonese_pums.py',[('              "Rest of Orange County": None},\n','              "Rest of Orange County": None},\n'+arD),
('PUMS = "https','''# Fujianese speakers often answer only "Chinese". In Sunset Park 85% of speakers do, so the few who name a
# variety overstate Cantonese. In Bensonhurst and Sheepshead Bay, where few owners have Fujianese names,
# 40% name one. In UNNAMED_FIX counties the Cantonese share of all speakers is taken as Cantonese answers /
# (that rate x speakers), never above the share of those who name a variety.
UNNAMED_FIX = ("36081", "36047")
NAMING_REFERENCE = (36, (4311, 4315))
PUMS = "https'''),
('def main():\n','''def adjusted(d: pd.DataFrame, ref: pd.DataFrame) -> dict:
    """estimate() with the share corrected for speakers who answer only "Chinese" (UNNAMED_FIX)."""
    cols = ["PWGTP"] + REPS
    rate = ref.loc[ref.LANP != CHINESE, cols].sum() / ref[cols].sum()
    cant, named = d.loc[d.LANP == CANTONESE, cols].sum(), d.loc[d.LANP != CHINESE, cols].sum()
    v = np.minimum(cant / named, cant / (rate * d[cols].sum())).to_numpy()
    moe = 1.645 * np.sqrt(4 / 80 * ((v[1:] - v[0]) ** 2).sum())
    return dict(estimate(d), share=f"{v[0]:.3f}", moe=f"{moe:.3f}")


def main():
'''),
('            areas.append(dict(fips=k, area=a, **estimate(d[pick])))\n','''            e = estimate(d[pick])
            if k in UNNAMED_FIX:
                ref = d[(d.STATE.astype(int) == NAMING_REFERENCE[0]) & puma.isin(NAMING_REFERENCE[1])]
                areas.append(dict(fips=k, area=a, **adjusted(d[pick], ref), survey=e["share"]))
            else:
                areas.append(dict(fips=k, area=a, **e, survey=e["share"]))
'''),
('fieldnames=["fips", "area", "share", "moe", "speakers", "people"]','fieldnames=["fips", "area", "share", "moe", "speakers", "people", "survey"]'),
('differ, into scripts/cantonese_pums_areas_2020_2024.csv.','differ, into scripts/cantonese_pums_areas_2020_2024.csv (its "survey" column is the share before UNNAMED_FIX).')])
nA='AREAS = {   # parts of Queens and Brooklyn (community districts), same DOF roll, blocks placed with PLUTO (64uk-42ks)\n'+''.join(f'    "{k}": {tuple(Z[k]["names"])},\n' for k in NM)+'}\n'
sub('scripts/foochow_surnames.py',[('WORKPLACE = {"Nassau County, NY"}\n',nA+'WORKPLACE = {"Nassau County, NY"}\n'),
('for k, v in {**COUNTIES, "Rest','for k, v in {**COUNTIES, **AREAS, "Rest'),('print(f"{k:26s} share','print(f"{k:50s} share')])
R=json.load(open(W+'nyfit2.json')); n=21; b=max((r for r in R if len(r[0])==n and r[2]),key=lambda r:r[1])
KY=110.57; KX=111.32*math.cos(math.radians(40.67))
names={0:['Flushing','Whitestone and College Point'],1:['Elmhurst and Jackson Heights'],2:['Bayside and Oakland Gardens','Fresh Meadows'],3:['Woodside and Long Island City','Forest Hills'],4:['Ridgewood and Maspeth'],5:['Rockaways','Richmond Hill and Ozone Park'],6:['Borough Park','Sunset Park'],7:['Bay Ridge','Dyker Heights'],8:['Bensonhurst'],9:['Coney Island and Sheepshead Bay','Flatbush and Midwood'],10:['Downtown Brooklyn and Williamsburg','East New York']}
C={}
for z,(x,y,r) in zip(b[0],b[2]):
    if r<.1: continue
    C.setdefault(z,[]).append((names[z][len(C.get(z,[]))],round(x/KX,3),round(y/KY,3),math.floor(r*100)/100))
cir=''
for f,rg in(('36081',range(6)),('36047',range(6,11))):
    cir+=f'    "{f}": ['+(',\n'+' '*14).join(f'("{NM[z]}", "{c[0]}", {c[1]:.3f}, {c[2]:.3f}, {c[3]})' for z in rg for c in C[z])+'],\n'
print(cir)
sub('scripts/make_regional_subgroups.py',[
('"Little Saigon", -117.960, 33.762, 5.0)],\n','"Little Saigon", -117.960, 33.762, 5.0)],\n'+cir),
('             "06059": "Rest of Orange County"}\n','             "06059": "Rest of Orange County"}   # not listed: the lowest value of each group in any area\n'),
('"""The county row at the lowest area\'s share, then a circle row for each other area."""\n    a0 = AREA_BASE[fips]\n    base = float(areas[a0]["share"])\n','''"""The county row at the lowest area's share, then a circle row for each other area."""
    cant = {a: float(r["share"]) for a, r in areas.items()}
    fz = {a: foochow_share(SURNAME_AREAS[a], c) if a in SURNAME_AREAS else 0.0 for a, c in cant.items()}
    a0 = AREA_BASE.get(fips)
    base = cant[a0] if a0 else min(cant.values())
    fbase = fz[a0] if a0 else min(fz.values())
    has_fz = any(fz.values())
'''),
])
