"""France: children of immigrants by origin and département (D-059).

The FRA adapter gives every non-immigrant to `nwe.french_people` (INSEE "immigré" = born abroad as a
foreigner), so the 8.0 million descendants of immigrants (born in France with at least one immigrant
parent; INSEE, enquête Emploi 2025) are all counted as French. Here convert rows
(taxonomy/overlays/convert_fra_1_descendants.csv, one per département, admin2) move a share of each
département's `nwe.french_people` into the origin mixes of those descendants.

- National totals: INSEE "Origine géographique des descendants d'immigrés", données annuelles 2025
  (13 origin groups). A descendant with one immigrant parent (36 to 76 % by origin) counts half: the
  other parent is mostly French-born, and the map has one dot per person, so half of them are shown with
  the immigrant parent's origin (JUDGEMENT). Origine inconnue (6,000) is left out.
- How many in each département: INSEE's share of descendants in the population (Immigrés et
  descendants d'immigrés, édition 2023, figure 30, 2020-21), scaled to the 2025 total; where INSEE
  gives "ns" (small samples), the model below, scaled the same way.
- Their origins within the département: for six origins with distinctive surnames (Maghreb, Portugal, Spain and Italy,
  Sahel, Turkey, Southeast Asia), the département shares of births 1971-2000 under those surnames in
  INSEE's Fichier des noms (names given 30+ times in a département). Surnames are classed by pattern
  lists below plus a timing rule for the Maghreb (rare in France before 1941); Sephardic and Maltese
  names, mostly French at birth (pieds-noirs), are left out. Births are counted where they happened,
  and Paris's maternity wards served the suburbs, so Paris, Hauts-de-Seine, Seine-Saint-Denis and
  Val-de-Marne are pooled and the pool split by each origin's immigrants. Maghrebi births are split between Algeria
  and Morocco-Tunisia by the département's immigrants. The other origins follow their immigrants
  (RP 2022 TD_IMG1B_V2 where the département has it, else its région's V2 shares within V1, national for Corsica).
- Origin mixes: each V2 country's row in sources/FRA/crosswalk.csv (the origin country's own mix), within
  a group weighted by the département's immigrants from each country. Remainder categories (other
  Europe, other Africa, other Asia, other America) are left out of the mixes.

Not covered: grandchildren of immigrants (no source), harkis' and other French-at-birth families, and
people from the overseas departments and their children.

Inputs (not committed): --insee (folder with TD_IMG1A_2022.csv, TD_IMG1B_V1_2022.csv,
TD_IMG1B_V2_2022.csv, demo-etran-origine-desc-immig.xlsx, noms2008dep_txt.zip), --fra-adm2 (geoBoundaries
gbOpen FRA ADM2), --gadm-fra (gadm41_FRA_2.json.zip, for département codes).
"""
from __future__ import annotations

import argparse
import csv
import io
import re
import sys
import unicodedata
import zipfile
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_us_diaspora_origins as D  # noqa: E402

ROOT = D.ROOT
OUT = ROOT / "taxonomy" / "overlays" / "convert_fra_1_descendants.csv"
TAG = "D-059"
URL = "https://www.insee.fr/fr/statistiques/4186761"
NOMS = "https://www.insee.fr/fr/statistiques/3536630"
# INSEE group (row label in the 2025 table) -> V2 codes, surname class
GROUPS = {
    "Algérie": (["15"], "maghreb"),
    "Maroc, Tunisie": (["16", "17"], "maghreb"),
    "Afrique sahélienne": (["18", "21", "29"], "sahel"),
    "Afrique guinéenne ou centrale": (["19", "20", "22", "23", "27", "28"], None),
    "Portugal": (["01"], "portugal"),
    "Espagne, Italie": (["02", "03"], "spain_italy"),
    "Autres pays de l'Union européenne à 27": (["05", "06", "07", "08", "09", "10"], None),
    "Autres pays d'Europe": (["04", "11", "12", "13"], None),
    "dont Turquie": (["31"], "turkey"),
    "dont Asie du Sud-Est": (["33", "34"], "seasia"),
    "Amérique, Océanie": (["41", "42", "43", "44", "45", "47"], None),
}
# Groups the table gives only as differences
DERIVED = {
    "Autres pays d'Afrique (rest)": ("Autres pays d'Afrique", ["Afrique sahélienne", "Afrique guinéenne ou centrale"],
                                     ["24", "25", "26"]),
    "Moyen-Orient": ("Turquie, Moyen-Orient", ["dont Turquie"], ["35"]),
    "Autres pays d'Asie (rest)": ("Autres pays d'Asie", ["dont Asie du Sud-Est"], ["32", "36", "37", "38", "39"]),
}
V1_OF = {"01": "02", "02": "03", "03": "04", "15": "07", "16": "08", "17": "09", "31": "11"}
V1_OF.update({c: "05" for c in ("05", "06", "07", "08", "09", "10")})
V1_OF.update({c: "06" for c in ("04", "11", "12", "13", "14")})
V1_OF.update({c: "10" for c in ("18", "19", "20", "21", "22", "23", "24", "25", "26", "27", "28", "29", "30")})
V1_OF.update({c: "12" for c in [f"{i}" for i in range(32, 48)]})

PT = re.compile(r"^(DA|DOS|DAS) |^(PEREIRA|FERREIRA|RODRIGUES|FERNANDES|GONCALVES|MARTINS|LOPES|RIBEIRO|GOMES|MARQUES|ALVES|TEIXEIRA|PINTO|DIAS|MENDES|PIRES|MONTEIRO|VIEIRA|MOREIRA|CORREIA|OLIVEIRA|CARVALHO|SANTOS|SOARES|MACHADO|ANTUNES|SILVA|CARDOSO|DUARTE|NUNES|COELHO|AFONSO|BARBOSA|ESTEVES|LOURENCO|DOMINGUES|SIMOES|ALMEIDA|PINHEIRO|TAVARES|VAZ|MORAIS|AZEVEDO|CUNHA|FONSECA|FARIA|MATIAS|DE ARAUJO|CARNEIRO|NOGUEIRA|HENRIQUES|ANDRADE|PEIXOTO|NETO|SALGADO|CORDEIRO|REBELO|CARREIRA|LOUREIRO|MORGADO|LEITAO|MATEUS|MACEDO|MARINHO|DOMINGOS|SAMPAIO|VELOSO|CHAVES|SIMAO|FILIPE|MARTINHO|MADEIRA|GUIMARAES|BRANDAO|AMARO|PIMENTA|FREIRE|COUTO|BARATA|COUTINHO|DIOGO|VEIGA|BRANCO|SEQUEIRA|MAGALHAES|FIGUEIREDO|LOBO|CAMPOS|CASTRO|ROCHA|MATOS|BAPTISTA|BATISTA|NEVES|FREITAS|GUERREIRO|RAPOSO|ABREU|VALENTE|PAIVA|LEITE|MOTA|COSTA|SOUSA|SOUZA|JESUS|ARAUJO|QUEIROS|MESQUITA|SARAIVA|LEAL)$|^DE (OLIVEIRA|SOUSA|ALMEIDA|CARVALHO|FREITAS|JESUS|MATOS|ABREU|SA|PINHO|AZEVEDO|BRITO|MELO|MOURA|CASTRO)$")
ES = re.compile(r"^(GARCIA|LOPEZ|SANCHEZ|FERNANDEZ|RODRIGUEZ|GONZALEZ|GOMEZ|RUIZ|NAVARRO|GIMENEZ|JIMENEZ|MORENO|TORRES|DIAZ|MUNOZ|ALVAREZ|MARTINEZ|PEREZ|HERNANDEZ|RAMIREZ|SERRANO|ROMERO|MOLINA|ALONSO|CANO|ORTEGA|SEGURA|MORALES|GUTIERREZ|DOMINGUEZ|ORTIZ|FUENTES|DELGADO|MEDINA|PARRA|VAZQUEZ|BLANCO|SUAREZ|CASTILLO|RUBIO|IGLESIAS|NUNEZ|LOZANO|CABRERA|HIDALGO|SANTIAGO|CORTES|FLORES|RAMOS|VICENTE|ESTEBAN|AGUILAR|PASCUAL|HERRERA|MONTOYA|PADILLA|ROJAS|CALVO|SORIANO|PRIETO|GALLEGO|CRESPO|BRAVO|CARRASCO|REYES|BENITEZ|SANZ|CABALLERO|SALAZAR|ARIAS|AYALA|ESPINOSA|CAMPILLO|PAREDES|ZAMORA|MESA|POVEDA|CASTELLANO)$")
IT = re.compile(r"(?:INI|ELLI|ETTI|UCCI|ACCI|OTTI|ATTI|OLLI|UZZI|AZZI|ONE|ESE|ARDI|ALDI|IERI|OLO|ELLO|ETTO|ANTE|ATO|ITO|INO|ANO|ONI)$")
TR = re.compile(r"^(YILMAZ|YILDIRIM|COSKUN|YUKSEL|KILINC|KAYA|YILDIZ|SAHIN|DEMIR|CELIK|AYDIN|OZTURK|ARSLAN|ASLAN|DOGAN|KILIC|OZDEMIR|CETIN|KARA|KOC|KURT|POLAT|AKSOY|ERDOGAN|OZKAN|SIMSEK|YAVUZ|GUNES|CAKIR|ACAR|TURAN|ERDEM|AKTAS|BULUT|YUCEL|GUL|KOSE|COBAN|TEKIN|ALTUN|OZCAN|KARAKAYA|AKGUL|AY|TAS|UNAL|ATES|BOZKURT|KAPLAN|SEN|DURAN|ISIK|KESKIN|BAYRAK|KORKMAZ|ALTINTAS|OZER|SARI|ALKAN|BAS|UZUN|KARATAS|AVCI|CINAR|GULER|ORHAN|EROL|BALCI)$")
SEA = re.compile(r"^(NGUYEN|TRAN|PHAM|LE|HOANG|HUYNH|PHAN|VU|VO|DANG|BUI|DO|NGO|DUONG|TRUONG|LAM|DINH|LUONG|TRINH|MAI|VUONG|QUACH|TA|DOAN|CAO|THAI|LUU|HA|CHAU|TANG|SOK|SENG|CHEA|UNG|HUY|TAN|SOU|YANG|VANG|XIONG|LY|LIM|LAO|HO)$")
SAH = re.compile(r"^(TRAORE|DIALLO|CAMARA|COULIBALY|TOURE|DIA|KEBE|SALL|KANOUTE|SIBY|KOITA|SANGARE|TOUNKARA|KABA|SOUKOUNA|SAMBA|CISSOKHO|SAKO|WAGUE|DIAKHITE|DIAW|HAIDARA|TALL|MEITE|KARAMOKO|CISSE|FOFANA|DIARRA|SYLLA|DRAME|KEITA|KONATE|SISSOKO|DIABY|DIOP|SOW|SY|DIAKITE|N'DIAYE|NDIAYE|SIDIBE|SOUMARE|DOUCOURE|NIAKATE|DEMBELE|DIAWARA|GASSAMA|BA|MENDY|GOMIS|SAKHO|KANTE|KONE|BATHILY|SACKO|TIMERA|SAMASSA|MAGASSA|DIAGNE|FALL|GUEYE|SECK|FAYE|SARR|THIAM|WADE|DIENG|KANE|DIAGOURAGA|TANDIA|DIAKHABY|DIABIRA|SIMAGA|CISSOKO|MARIKO|SOUMAH|BARRY|BALDE|BAH|KAMARA|SANOGO|DOUMBIA|KONTE|DIABATE|BAMBA|OUATTARA|DIOUF|NIANG|NDOYE|LO|MBAYE|DIATTA|SANE|BADJI|MANGA)$")
EXCL = re.compile(r"^(UZAN|BISMUTH|CHOUKROUN|CHEKROUN|HAGEGE|JOURNO|ZEITOUN|FELLOUS|GUETTA|CAMILLERI|AZZOPARDI|SPITERI|BALDACCHINO|PORTELLI|FARRUGIA|ATTARD|DEBONO|GRIMA|BORG|MIFSUD|CARUANA|ZAMMIT|VELLA|SCIBERRAS|GAUCI|GIACALONE|COHEN|LEVY|DAHAN|TAIEB|BENHAMOU|AMAR|ATTIAS|BENSIMON|ELBAZ|ZERBIB|BENSOUSSAN|AZOULAY|ABITBOL|BENICHOU|BENAYOUN|HAZAN|SEBBAN|GUEDJ|ATTAL|BOUKOBZA|TORDJMAN|ABOU|BENSAID|BENAROCHE|CHETRIT|ELKAIM|MAMANE|SITBON|TOLEDANO|ZAOUI|BITTON|BENZAQUEN|SEBAG|SAADA|BENGUIGUI|AKNIN|KNAFO|OHAYON|SULTAN|NAKACHE|TEBOUL|BOUAZIZ|HADDAD|MIMOUN|BENAIM|ASSOULINE|DRAI|MELLUL|ELMALEH|BENHAIM|MOYAL|BENZAKEN|MARCIANO|ATLAN|SAYAG|BENAMOU|BENILLOUZ|DAYAN|CHICHE|BENCHETRIT|GABAY|LELLOUCHE|SAADOUN|AMSELLEM|HALIMI|BENLOLO|ZENOU|SEBBAG|EZRA|ATTALI|ALLOUCHE|FITOUSSI|BOUSKILA|TOUBOUL|BENACHE|ATTIA|ZRIHEN|CHEMLA|SUISSA|SERFATY|BENZIMRA)$")
MAGEND = re.compile(r"(?:AOUI|OUI|ANI|IDI|ATI|ICHE|OUCHE|OUNE|ALI|AMI|IRI|ZID|DDI|SSI|DJI|HDI|RBI|LHI|DHI|HI|BI|KI|NI|RI|SI|TI|DI|ZI|LI|MI|FI|AOUA|OUA|ELLAH|ADI|OUANE|ANE|ACHE|OUM|OUD|OUL|OUB|IMA|AYA|IA|EB|EF|ED|EK|EM|ER|AL|AR|AN|AM|AS|AF|AH|AD|AK|AB|AJ|IZ|OZ|AZ|IB|IL|IM|IN|IR|IS|IT|OU|DJ|KH|CH|GH|SH|TH)$")
MAGSTART = re.compile(r"^(?:BEN|BOU|ABD|AIT|EL |OULD|HADJ|MOHAMED|MOHAMMED|MOUSSA|SAID|ALI)")
PARIS = ["75", "92", "93", "94"]   # Paris and the petite couronne: surname births pooled, split by immigrants
NEW = ["_1971_1980", "_1981_1990", "_1991_2000"]
OLD = ["_1891_1900", "_1901_1910", "_1911_1920", "_1921_1930", "_1931_1940"]


def classify(n: pd.DataFrame) -> pd.Series:
    new, old = n[NEW].sum(axis=1), n[OLD].sum(axis=1)
    recent = (new >= 60) & (old <= 0.05 * new)
    idx = n.index.to_series()
    cls = pd.Series("", index=n.index)
    cls[idx.str.match(EXCL)] = "excluded"
    for name, rx in (("portugal", PT), ("spain_italy", ES), ("turkey", TR), ("seasia", SEA), ("sahel", SAH)):
        cls[idx.str.match(rx) & (cls == "")] = name
    cls[idx.str.contains(IT) & (cls == "") & (new >= 60) & (old > 0.05 * new)] = "spain_italy"
    mag = recent & ((idx.str.contains(MAGEND) & ~idx.str.contains(" ")) | idx.str.match(MAGSTART))
    cls[mag & (cls == "")] = "maghreb"
    return cls


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.replace("\xa0", " ").strip()).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", s)


def dep_of_com(code: str) -> str:
    return code[:3] if code.startswith("97") else code[:2]


def departements(insee: Path, adm2: Path, gadm_fra: Path):
    """geoBoundaries name per département code, non-immigrants, immigrants by V2 country (V2 where the
    département has it, else its région's V2 shares within V1, national for Corsica), région names."""
    import geopandas as gpd
    # départements: geoBoundaries name, région
    g = gpd.read_file(adm2)
    with zipfile.ZipFile(gadm_fra) as z:
        ga = gpd.read_file(io.BytesIO(z.read(z.namelist()[0])))
    gb = {norm(n): n for n in g.shapeName}
    gb.setdefault(norm("Côtes-d'Armor"), gb.get(norm("Côtes d'Armor")))
    name = {r.CC_2: gb[norm(r.NAME_2)] for r in ga.itertuples()}
    if len(name) != 96 or None in name.values():
        raise SystemExit("département names do not all match geoBoundaries FRA ADM2")

    # non-immigrants and immigrants by département
    i1a = pd.read_csv(insee / "TD_IMG1A_2022.csv", sep=";", dtype={"CODGEO": str})
    i1a = i1a[i1a.NIVGEO == "COM"]
    i1a["dep"] = i1a.CODGEO.map(dep_of_com)
    nonimm = i1a[i1a.IMMI == 2].groupby("dep").NB.sum().reindex(list(name)).fillna(0)

    def tab(f, var):
        d = pd.read_csv(insee / f, sep=";", dtype={"CODGEO": str, var: str, "SEXE": str, "AGE4": str})
        d = d[(d.SEXE == "ENS") & (d.AGE4 == "ENS") & (d[var] != "ENS")]
        return d
    v1 = tab("TD_IMG1B_V1_2022.csv", "PNAI12_A")
    v2 = tab("TD_IMG1B_V2_2022.csv", "PNAI48_A")
    V1 = v1[v1.NIVGEO == "DEP"].pivot_table(index="CODGEO", columns="PNAI12_A", values="NB", aggfunc="sum").reindex(list(name)).fillna(0)
    V2d = v2[v2.NIVGEO == "DEP"].pivot_table(index="CODGEO", columns="PNAI48_A", values="NB", aggfunc="sum")
    V2r = v2[v2.NIVGEO == "REG"].pivot_table(index="LIBGEO", columns="PNAI48_A", values="NB", aggfunc="sum")
    regname = {r.CC_2: r.NAME_1 for r in ga.itertuples()}
    rk = {norm(k): k for k in V2r.index}
    imm = pd.DataFrame(0.0, index=list(name), columns=sorted(V1_OF))
    for dep in name:
        if dep in V2d.index:
            imm.loc[dep] = V2d.loc[dep].reindex(imm.columns).fillna(0)
            continue
        key = rk.get(norm(regname[dep]))
        reg = (V2r.loc[key] if key else V2r.sum()).reindex(imm.columns).fillna(0)     # Corsica: no V2, national shares
        for code in imm.columns:
            same = [c for c in imm.columns if V1_OF[c] == V1_OF[code]]
            tot = reg[same].sum()
            imm.loc[dep, code] = V1.loc[dep, V1_OF[code]] * (reg[code] / tot if tot else 0)

    return name, nonimm, imm, regname


def main():
    sys.path.insert(0, str(ROOT))
    ap = argparse.ArgumentParser()
    for a in ("insee", "fra-adm2", "gadm-fra"):
        ap.add_argument(f"--{a}", type=Path, required=True)
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    leaf = D.leaves()

    name, nonimm, imm, regname = departements(a.insee, a.fra_adm2, a.gadm_fra)

    # descendants: national effective totals
    x = pd.read_excel(a.insee / "demo-etran-origine-desc-immig.xlsx", header=None)
    x = x[pd.to_numeric(x[1], errors="coerce").notna()]
    tab25 = {str(r[0]).strip(): (float(r[1]) * 1000, float(r[3]) / 100) for r in x.itertuples(index=False)}
    raw = {k: tab25[k][0] for k in GROUPS}
    p1 = {k: tab25[k][1] for k in GROUPS}
    codes = {k: v[0] for k, v in GROUPS.items()}
    surn = {k: v[1] for k, v in GROUPS.items()}
    for k, (parent, minus, cs) in DERIVED.items():
        n0 = tab25[parent][0] - sum(tab25[m][0] for m in minus)
        raw[k], p1[k] = n0, tab25[parent][1]
        codes[k], surn[k] = cs, None

    # surname geography
    with zipfile.ZipFile(a.insee / "noms2008dep_txt.zip") as z:
        nm = pd.read_csv(z.open(z.namelist()[0]), sep="\t", encoding="latin-1", dtype={"DEP": str})
    nm = nm[nm.NOM != "AUTRES NOMS"]
    cls = classify(nm.groupby("NOM")[NEW + OLD].sum())
    nm["cls"] = nm.NOM.map(cls)
    nm["b"] = nm[NEW].sum(axis=1)
    nm = nm[nm.DEP.isin(name)]
    nm = nm[~((nm.cls == "spain_italy") & nm.DEP.isin(["2A", "2B"]))]        # Corsican names
    geo = nm[nm.cls != ""].pivot_table(index="DEP", columns="cls", values="b", aggfunc="sum").reindex(list(name)).fillna(0)
    print("surname births 1971-2000 by class:", {k: int(v) for k, v in geo.sum().items()})

    # per-département counts per group
    cnt = pd.DataFrame(index=list(name))
    alg, mt = imm["15"], imm["16"] + imm["17"]
    for k in raw:
        if surn[k] == "maghreb":
            share = (alg if k == "Algérie" else mt) / (alg + mt).where(alg + mt > 0, 1)
            w = geo["maghreb"] * share
        elif surn[k]:
            w = geo[surn[k]].copy()
        else:
            w = imm[codes[k]].sum(axis=1)
        if surn[k]:                     # births are counted where they happened: pool Paris's maternity wards
            iw = (imm[codes[k]].sum(axis=1) if surn[k] != "maghreb" else (alg if k == "Algérie" else mt))[PARIS]
            w[PARIS] = w[PARIS].sum() * iw / iw.sum()
        cnt[k] = raw[k] * w / w.sum()
    # département totals: INSEE's shares of descendants (2020-21), the model where INSEE has "ns";
    # scaled to the 2025 total; one-parent descendants count half
    f30 = pd.read_excel(a.insee / "IMMFRA23-F30.xlsx", sheet_name="Figure 2", header=None, dtype=str)
    f30 = f30[f30[0].isin(name)].set_index(0)[2].str.strip()
    pop = nonimm + imm.sum(axis=1)
    tot = pd.Series({d: float(f30[d]) / 100 * pop[d] if d in f30 and f30[d] not in ("ns", "nd", "") else float("nan")
                     for d in name})
    model = cnt.sum(axis=1)
    known = tot.notna()
    tot[~known] = model[~known] * tot[known].sum() / model[known].sum()
    tot *= sum(raw.values()) / tot.sum()
    print(f"INSEE département shares for {known.sum()} of {len(name)}; model / INSEE in Seine-Saint-Denis "
          f"{model['93'] / tot['93']:.2f}, Paris {model['75'] / tot['75']:.2f}, Rhône {model['69'] / tot['69']:.2f}")
    cnt = cnt.div(model, axis=0).mul(tot, axis=0) * pd.Series({k: 1 - p1[k] / 2 for k in raw})
    imm_geo = {k: imm[codes[k]].sum(axis=1) for k in surn if surn[k]}
    for k, s in imm_geo.items():
        print(f"  {k}: correlation of surname and immigrant geography {cnt[k].corr(s):.2f}")

    # origin mixes from the crosswalk
    xw = {}
    with (ROOT / "sources" / "FRA" / "crosswalk.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            xw.setdefault(r["source_code"][3:], {})[r["group_id"]] = float(r["share"])
    rows = []
    tot_desc = 0.0
    for dep in name:
        mix = {}
        for k in raw:
            wc = imm.loc[dep, codes[k]]
            if wc.sum() <= 0:
                wc = imm[codes[k]].sum()
            wc = wc / wc.sum()
            for code, wv in wc.items():
                for gg, s in xw[code].items():
                    mix[gg] = mix.get(gg, 0.0) + cnt.loc[dep, k] * wv * s
        m = pd.Series(mix)
        m = m[m.index.isin(leaf) & ~m.index.str.startswith("unk.")]
        n_desc = cnt.loc[dep].sum()
        share = n_desc / nonimm[dep]
        tot_desc += n_desc
        m = m[m / m.sum() >= 0.001]
        spec = "|".join(f"{gg}:{v / m.sum():.4f}" for gg, v in m.sort_values(ascending=False).items())
        top = ", ".join(f"{k} {cnt.loc[dep, k]:,.0f}" for k in cnt.loc[dep].sort_values(ascending=False).index[:3])
        rows.append(dict(iso3="FRA", place_type="admin2", place_name=name[dep], lon="", lat="", radius_km="",
                         from_group="nwe.french_people", to_mix=spec, share_of_from=f"{share:.4f}",
                         source=("INSEE, descendants of immigrants by département (IMMFRA23 figure 30, 2020-21) scaled to the 2025 total "
                                 "(Origine géographique des descendants d'immigrés, données annuelles 2025, enquête Emploi); "
                                 "one-parent descendants counted half; placed by INSEE Fichier des noms births 1971-2000 by "
                                 "surname class (Maghreb, Portugal, Spain-Italy, Sahel, Turkey, Southeast Asia; Paris and the petite couronne pooled) or by RP 2022 "
                                 "immigrants (TD_IMG1B); mixes: the origin countries' rows in sources/FRA/crosswalk.csv"),
                         url=URL, year="2025", confidence="low",
                         note=f"{TAG}: {name[dep]} ({dep}); {n_desc:,.0f} descendants of immigrants ({share:.1%} of "
                              f"non-immigrants); largest: {top}"))
    print(f"descendants placed {tot_desc:,.0f} (effective); share of non-immigrants {tot_desc / nonimm.sum():.3f}")
    for dep in ["93", "75", "13", "69", "59", "95", "94", "92", "31", "67", "29"]:
        print(f"  {dep} {name[dep]}: {cnt.loc[dep].sum() / nonimm[dep]:.1%} of non-immigrants; "
              + ", ".join(f"{k} {v:,.0f}" for k, v in cnt.loc[dep].sort_values(ascending=False).head(4).items()))
    bad = {s.split(":")[0] for r in rows for s in r["to_mix"].split("|")} - leaf
    if bad:
        raise SystemExit(f"not leaves: {bad}")
    if a.write:
        with OUT.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=D.FIELDS)
            w.writeheader()
            w.writerows(rows)
        print(f"wrote {OUT.relative_to(ROOT)} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
