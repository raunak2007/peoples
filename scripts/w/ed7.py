exec(open('./w/ed2.py').read().split("sub('scripts/cant")[0])
p='scripts/make_regional_subgroups.py'
sub(p,[('"Downtown Brooklyn and Williamsburg"','"Williamsburg and Bedford-Stuyvesant"'),
('import COUNTIES as SURNAME_COUNTIES,','import AREAS as SURNAME_AREAS, COUNTIES as SURNAME_COUNTIES,'),
('REST as SURNAME_REST, WORKPLACE, foochow_share','REST as SURNAME_REST, WORKPLACE, \\\n    foochow_share'),
('''                     f"(+/- {float(areas[a]['moe']):.2f}) of named")
''','''                     f"(+/- {float(areas[a]['moe']):.2f}) of " + ("named" if areas[a]["share"] == areas[a]["survey"] else
                     f"all speakers, corrected for 'Chinese' answers ({float(areas[a]['survey']):.2f} of named)"))
    mix = lambda c, f: dict(to_mix="|".join(f"{g}:{w:.3f}" for g, w in (("eas.han.cantonese", c), ("eas.han.foochow", f))
                                            if round(w, 3) > 0), share_of_from=f"{c + f:.3f}")
'''),
('source=PUMS_CITE, url=PUMS_URL, year="2024")\n    rows = [dict(common, place_type="admin2", place_name=county_place(county), to_mix=f"eas.han.cantonese:{base:.3f}",\n                 share_of_from=f"{base:.3f}", confidence="medium",\n                 note=f"{TAG}: {county}: base share, from {a0}: {say(a0)}. Circle rows raise the rest of the county")]',
'''url=PUMS_URL, year="2024",
                  source=PUMS_CITE + ("; " + SURNAME_CITE if has_fz else ""))
    origin = f"base share, from {a0}: {say(a0)}" if a0 else "lowest Cantonese and lowest Foochow share of any area"
    rows = [dict(common, place_type="admin2", place_name=county_place(county), **mix(base, fbase),
                 confidence="low" if has_fz else "medium",
                 note=f"{TAG}: {county}: {origin}. Circle rows raise the rest of the county")]'''),
('''        s = float(areas[a]["share"])
        add = (s - base) / (1 - base)
''','''        s, left = cant[a], 1 - base - fbase
        raised = f"{base:.2f} to {s:.2f}" + (f", Foochow {fbase:.2f} to {fz[a]:.2f}" if has_fz else "")
'''),
('''radius_km=km, to_mix=f"eas.han.cantonese:{add:.3f}", share_of_from=f"{add:.3f}",
                         confidence="low" if float''','''radius_km=km, **mix((s - base) / left, (fz[a] - fbase) / left),
                         confidence="low" if has_fz or float'''),
("Raises the county row's {base:.2f} to {s:.2f}","Raises the county row's {raised}"),
('# carries (area - base) / (1 - base). Circles must','# carries (area - base) / (1 - all base shares). Circles must'),
("# share or a neighbour's.\n","# share or a neighbour's. Queens and Brooklyn count people a circle misses at the base, mostly unspecified.\n")])
