import copy
import textwrap

import pytest
import yaml

from pipeline import palette, taxonomy


@pytest.fixture(scope="module")
def loaded():
    raw, tax = taxonomy.load_groups()
    colours = yaml.safe_load(taxonomy.COLOURS.read_text())
    return raw, tax, colours


def test_repository_taxonomy_is_valid(loaded):
    raw, _, colours = loaded
    assert taxonomy.validate_taxonomy(raw, colours) == []


def test_21_top_level_groups(loaded):  # 23 in the brief; 2 dissolved by D-031
    _, tax, _ = loaded
    assert sum(1 for n in tax.nodes.values() if n.level == 1) == 21


def test_every_l1_has_an_l2(loaded):
    _, tax, _ = loaded
    for n in tax.nodes.values():
        if n.level == 1:
            assert tax.children(n.id), n.id


def test_palette_passes(loaded):
    _, _, colours = loaded
    _, fails = palette.report(colours)
    assert fails == []


def test_palette_hex_matches_oklch(loaded):
    _, _, colours = loaded
    for k, v in colours["l1"].items():
        assert v["hex"] == palette.oklch_to_hex(*v["oklch"]), f"{k}: run `dots palette --write`"


def _mini():
    return [
        dict(id="a", gid=1, name="A", level=1, parent=None),
        dict(id="a.x", gid=101, name="X", level=2, parent="a"),
        dict(id="a.x1", gid=1000, name="X1", level=3, parent="a.x"),
    ]


@pytest.mark.parametrize("mutate, expected", [
    (lambda r: r[1].update(id="a"), "duplicate id"),
    (lambda r: r[2].update(gid=101), "duplicate gid"),
    (lambda r: r[2].update(parent="nope"), "does not exist"),
    (lambda r: r[2].update(level=4), "parent a.x is level 2"),
    (lambda r: r[1].update(gid=5), "outside range"),
    (lambda r: r[2].update(tags=["bogus"]), "unknown tags"),
    (lambda r: (r[1].update(parent="a.x1", level=4, gid=1001), r[2].update(level=3)), ""),
])
def test_validator_catches_errors(mutate, expected):
    raw = copy.deepcopy(_mini())
    mutate(raw)
    errs = taxonomy.validate_taxonomy(raw)
    assert errs, "expected at least one error"
    assert any(expected in e for e in errs), errs


def test_crosswalk_validation(tmp_path, loaded):
    _, tax, _ = loaded
    good = tmp_path / "good.csv"
    good.write_text(textwrap.dedent("""\
        source_code,source_label,group_id,share,basis,confidence,note
        01,"White and Black Caribbean",afd.afro_caribbean,0.5,self_id,medium,split of a mixed category
        01,"White and Black Caribbean",nwe.britain_ireland,0.5,self_id,medium,split of a mixed category
        02,Indian,sas.northwest,1,self_id,high,
        """))
    assert taxonomy.validate_crosswalk(good, tax) == []

    bad = tmp_path / "bad.csv"
    bad.write_text(textwrap.dedent("""\
        source_code,source_label,group_id,share,basis,confidence,note
        01,X,afd.afro_caribbean,0.5,self_id,medium,
        02,Y,nope.nothing,1,vibes,certain,
        """))
    errs = taxonomy.validate_crosswalk(bad, tax)
    assert any("sum to 0.5" in e for e in errs)
    assert any("unknown group_id" in e for e in errs)
    assert any("bad basis" in e for e in errs)
    assert any("bad confidence" in e for e in errs)
