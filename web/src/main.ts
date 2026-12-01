import * as maplibregl from "maplibre-gl";
import type { ExpressionSpecification, StyleSpecification } from "maplibre-gl";
import { Protocol } from "pmtiles";

// ---------------------------------------------------------------- data contract (pipeline/webdata.py)
interface L1 { gid: number; id: string; name: string; hex: string }
interface Node { g: number; id: string; n: string; lv: number; p: number | null; e?: string | null; a?: string[]; t?: string[]; c: number; h?: string | null; l: number }
interface Groups { l1: L1[]; macro: { g: number; id: string; name: string }[]; nodes: Node[]; full_zoom: number; thin: number; people_per_dot: number }
interface Country {
  name: string; tier: string; tier_label: string; year: string | number | null; title: string; publisher: string; url: string;
  licence: string; basis: string[]; problems: string[]; stale: boolean; estimated: boolean; unit_level: string; people: number;
  top: [number, number][];
}

const BASE = (import.meta.env.VITE_DATA_BASE as string | undefined) ?? "./";
const DOTS_URL = (import.meta.env.VITE_DOTS_URL as string | undefined) ?? new URL(`${BASE}tiles/dots.pmtiles`, location.href).href;
const BASEMAP_URL = (import.meta.env.VITE_BASEMAP_URL as string | undefined) ?? new URL(`${BASE}tiles/basemap.pmtiles`, location.href).href;

const protocol = new Protocol();
maplibregl.addProtocol("pmtiles", protocol.tile);

const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
const fmt = (n: number) => n >= 1e9 ? (n / 1e9).toFixed(2) + "B" : n >= 1e6 ? (n / 1e6).toFixed(n >= 1e7 ? 0 : 1) + "M" : n >= 1e3 ? Math.round(n / 1e3) + "k" : String(Math.round(n));
const fold = (s: string) => s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
const esc = (s: string) => s.replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]!));

// ---------------------------------------------------------------- colour helpers (OKLCH)
function oklchToHex(L: number, C: number, h: number): string {
  for (let c = C; c >= 0; c -= 0.005) {
    const a = c * Math.cos(h * Math.PI / 180), b = c * Math.sin(h * Math.PI / 180);
    const l_ = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3, m_ = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3,
      s_ = (L - 0.0894841775 * a - 1.291485548 * b) ** 3;
    const rgb = [4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_, -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_,
      -0.0041960863 * l_ - 0.7034186147 * m_ + 1.707614701 * s_];
    if (rgb.every(v => v >= -1e-4 && v <= 1.0001) || c <= 0.005) {
      return "#" + rgb.map(v => { v = Math.min(1, Math.max(0, v)); const s = v <= 0.0031308 ? 12.92 * v : 1.055 * v ** (1 / 2.4) - 0.055; return Math.round(s * 255).toString(16).padStart(2, "0"); }).join("");
    }
  }
  return "#888888";
}
function hexToOklch(hex: string): [number, number, number] {
  const lin = [1, 3, 5].map(i => { const c = parseInt(hex.slice(i, i + 2), 16) / 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; });
  const l = Math.cbrt(0.4122214708 * lin[0] + 0.5363325363 * lin[1] + 0.0514459929 * lin[2]);
  const m = Math.cbrt(0.2119034982 * lin[0] + 0.6806995451 * lin[1] + 0.1073969566 * lin[2]);
  const s = Math.cbrt(0.0883024619 * lin[0] + 0.2817188376 * lin[1] + 0.6299787005 * lin[2]);
  const L = 0.2104542553 * l + 0.793617785 * m - 0.0040720468 * s, a = 1.9779984951 * l - 2.428592205 * m + 0.4505937099 * s,
    b = 0.0259040371 * l + 0.7827717662 * m - 0.808675766 * s;
  return [L, Math.hypot(a, b), (Math.atan2(b, a) * 180 / Math.PI + 360) % 360];
}

// ---------------------------------------------------------------- state
let G: Groups; let C: Record<string, Country>;
const byGid = new Map<number, Node>(); const kids = new Map<number, Node[]>(); const l1Of = new Map<number, number>();
const leavesUnder = new Map<number, number[]>();
const hidden = new Set<number>();          // hidden leaf gids
let drill: number | null = null;           // L1 gid being drilled into
let drillMode: "cluster" | "group" = "cluster";
let dotScale = 1;
let shaded = true;                         // colour dots by group shade (D-029) or flat family colour
const overrides = new Map<number, string>(); // user-picked colours per leaf gid
let map: maplibregl.Map;

async function load() {
  const [g, c] = await Promise.all([fetch(`${BASE}data/groups.json`).then(r => r.json()), fetch(`${BASE}data/countries.json`).then(r => r.json())]);
  G = g; C = c;
  for (const n of G.nodes) { byGid.set(n.g, n); if (n.p !== null) { if (!kids.has(n.p)) kids.set(n.p, []); kids.get(n.p)!.push(n); } }
  for (const arr of kids.values()) arr.sort((a, b) => b.c - a.c || a.n.localeCompare(b.n));
  for (const n of G.nodes) l1Of.set(n.g, n.l);   // family (L1) gid, for colours
  const collect = (g: number): number[] => { const k = kids.get(g); if (!k || !k.length) return [g]; return k.flatMap(x => collect(x.g)); };
  for (const n of G.nodes) leavesUnder.set(n.g, collect(n.g));
}

// ---------------------------------------------------------------- style
function l1Colour(): ExpressionSpecification {
  if (shaded || overrides.size) {
    const pairs: (number | string)[] = [];
    for (const n of G.nodes) {
      if (n.c > 0 && !(kids.get(n.g)?.length)) {
        const c = overrides.get(n.g) ?? (shaded ? n.h : null);
        if (c) pairs.push(n.g, c);
      }
    }
    const flat = ["match", ["get", "l1"], ...G.l1.flatMap(l => [l.gid, l.hex]), "#888888"];
    return ["match", ["get", "gid"], ...pairs, flat] as unknown as ExpressionSpecification;
  }
  return ["match", ["get", "l1"], ...G.l1.flatMap(l => [l.gid, l.hex]), "#888888"] as unknown as ExpressionSpecification;
}
function drillColour(l1gid: number): ExpressionSpecification {
  const l1 = G.l1.find(l => l.gid === l1gid)!;
  const [L, Cc, h] = hexToOklch(l1.hex);
  const pairs: (number | string)[] = [];
  const l2s = (kids.get(l1gid) ?? []).filter(n => n.c > 0);
  if (drillMode === "cluster") {
    l2s.forEach((l2, i) => {
      const t = l2s.length === 1 ? 0 : i / (l2s.length - 1);
      const hex = oklchToHex(Math.min(0.9, Math.max(0.6, L + (i % 2 ? 0.1 : -0.06))), Math.max(0.09, Cc), h - 70 + 140 * t);
      for (const leaf of leavesUnder.get(l2.g)!) pairs.push(leaf, hex);
    });
  } else {
    const leaves = l2s.flatMap(l2 => leavesUnder.get(l2.g)!).map(g => byGid.get(g)!).filter(n => n.c > 0).sort((a, b) => b.c - a.c);
    leaves.forEach((n, i) => pairs.push(n.g, oklchToHex([0.72, 0.84, 0.62][i % 3], 0.15, (h + i * 137.508) % 360)));
  }
  if (!pairs.length) return l1Colour();
  return ["match", ["get", "gid"], ...pairs, "#3a4250"] as unknown as ExpressionSpecification;
}
function radius(): ExpressionSpecification {
  const s = dotScale;
  // Low and mid zooms keep few dots (1 per 2^(12-z) x 100 people), so they are drawn larger to
  // read as a density field; full detail (z12+) uses small dots.
  return ["interpolate", ["linear"], ["zoom"], 1, 1.1 * s, 4, 1.7 * s, 7, 2.1 * s, 10, 1.8 * s, 12, 2.0 * s, 14, 3.2 * s];
}
function filter(): ExpressionSpecification | null {
  const conds: unknown[] = [];
  if (hidden.size) conds.push(["!", ["in", ["get", "gid"], ["literal", [...hidden]]]]);
  if (drill !== null) conds.push(["==", ["get", "l1"], drill]);
  if (!conds.length) return null;
  return (conds.length === 1 ? conds[0] : ["all", ...conds]) as ExpressionSpecification;
}
function tierColour(): ExpressionSpecification {
  const col: Record<string, string> = { "1": "#3d8bfd", "2": "#4fb0a0", "2a": "#4fb0a0", "2b": "#86b25a", "3": "#d9a441", "4": "#d0605e" };
  const pairs = Object.entries(C).flatMap(([iso, c]) => [iso, col[String(c.tier)] ?? "#555"]);
  return ["match", ["get", "iso3"], ...pairs, "#333"] as unknown as ExpressionSpecification;
}

function style(): StyleSpecification {
  return {
    version: 8,
    glyphs: new URL(`${BASE}tiles/fonts/`, location.href).href + "{fontstack}/{range}.pbf",
    sources: {
      base: { type: "vector", url: `pmtiles://${BASEMAP_URL}`, attribution: "Basemap: Natural Earth" },
      dots: { type: "vector", url: `pmtiles://${DOTS_URL}`, attribution: "Population grid: WorldPop (CC BY 4.0) · Group data: national sources, see Sources" },
    },
    layers: [
      { id: "bg", type: "background", paint: { "background-color": "#0d1117" } },
      { id: "land", type: "fill", source: "base", "source-layer": "land", paint: { "fill-color": "#151b23" } },
      { id: "lakes", type: "fill", source: "base", "source-layer": "lakes", paint: { "fill-color": "#0d1117" } },
      { id: "quality", type: "fill", source: "base", "source-layer": "countries", layout: { visibility: "none" }, paint: { "fill-color": "#333", "fill-opacity": 0.35 } },
      { id: "country-hit", type: "fill", source: "base", "source-layer": "countries", paint: { "fill-color": "#000", "fill-opacity": 0 } },
      { id: "borders", type: "line", source: "base", "source-layer": "boundaries", paint: { "line-color": "#3a4655", "line-width": ["interpolate", ["linear"], ["zoom"], 1, 0.4, 8, 1.1] } },
      { id: "disputed", type: "line", source: "base", "source-layer": "disputed", paint: { "line-color": "#3a4655", "line-width": 0.8, "line-dasharray": [3, 3] } },
      { id: "dots", type: "circle", source: "dots", "source-layer": "dots",
        paint: { "circle-color": l1Colour(), "circle-radius": radius(), "circle-opacity": ["interpolate", ["linear"], ["zoom"], 3, 0.8, 9, 0.9], "circle-stroke-width": 0 } },
      { id: "borders-top", type: "line", source: "base", "source-layer": "boundaries", minzoom: 3,
        paint: { "line-color": "#6b7786", "line-opacity": 0.35, "line-width": 0.6 } },
      { id: "country-labels", type: "symbol", source: "base", "source-layer": "countries", minzoom: 2, maxzoom: 6,
        layout: { "text-field": ["get", "name"], "text-font": ["Noto Sans Medium"], "text-size": ["interpolate", ["linear"], ["zoom"], 2, 10, 5, 13],
          "text-transform": "uppercase", "text-letter-spacing": 0.08, "text-max-width": 8, "symbol-placement": "point" },
        paint: { "text-color": "#aeb8c4", "text-halo-color": "#0d1117", "text-halo-width": 1.6, "text-opacity": 0.85 } },
      { id: "place-labels", type: "symbol", source: "base", "source-layer": "places", minzoom: 4,
        filter: ["<=", ["get", "rank"], ["step", ["zoom"], 2, 5, 4, 6, 6, 7, 8, 8, 10]],
        layout: { "text-field": ["get", "name"], "text-font": ["Noto Sans Regular"], "text-size": ["interpolate", ["linear"], ["zoom"], 4, 10, 10, 14],
          "text-anchor": "top", "text-offset": [0, 0.3], "symbol-sort-key": ["get", "rank"] },
        paint: { "text-color": "#e4e8ee", "text-halo-color": "#0d1117", "text-halo-width": 1.8 } },
    ],
  } as StyleSpecification;
}

function applyStyle() {
  if (!map.getLayer("dots")) return;
  map.setPaintProperty("dots", "circle-color", drill !== null ? drillColour(drill) : l1Colour());
  map.setPaintProperty("dots", "circle-radius", radius());
  map.setFilter("dots", filter());
  writeHash();
}

// ---------------------------------------------------------------- legend
function nodeColour(n: Node): string {
  const o = overrides.get(n.g);
  if (o) return o;
  if (shaded && n.h) return n.h;
  return G.l1.find(l => l.gid === l1Of.get(n.g))!.hex;
}
let picker: HTMLInputElement | null = null;
function pickColour(n: Node, sw: HTMLElement) {
  if (!picker) { picker = document.createElement("input"); picker.type = "color"; picker.className = "visually-hidden"; document.body.appendChild(picker); }
  picker.value = nodeColour(n);
  picker.oninput = () => {
    for (const leaf of leavesUnder.get(n.g)!) overrides.set(leaf, picker!.value);
    sw.style.background = picker!.value; applyStyle();
  };
  picker.click();
}
function state(g: number): "on" | "off" | "mixed" {
  const ls = leavesUnder.get(g)!.filter(x => (byGid.get(x)?.c ?? 0) > 0);
  const h = ls.filter(x => hidden.has(x)).length;
  return h === 0 ? "on" : h === ls.length ? "off" : "mixed";
}
function renderLegend() {
  const host = $("legend");
  host.innerHTML = "";
  const roots = G.nodes.filter(n => n.lv === 0);   // top-level groups (D-033)
  for (const r of roots) host.appendChild(renderNode(r));
  syncChecks();
}
function renderNode(n: Node): HTMLElement {
  const wrap = document.createElement("div");
  wrap.setAttribute("role", "treeitem");
  wrap.dataset.g = String(n.g);
  const ch = (kids.get(n.g) ?? []).filter(k => k.c > 0);
  const row = document.createElement("div");
  row.className = `node l${n.lv}${n.c > 0 ? "" : " empty"}`;
  const tw = document.createElement("button");
  tw.className = "tw"; tw.type = "button"; tw.textContent = "▸";
  tw.setAttribute("aria-label", `Expand ${n.n}`);
  if (!ch.length) tw.setAttribute("aria-hidden", "true");
  const cb = document.createElement("input");
  cb.type = "checkbox"; cb.id = `cb-${n.g}`; cb.dataset.g = String(n.g);
  const lbl = document.createElement("label");
  lbl.className = "lbl"; lbl.htmlFor = cb.id;
  lbl.title = [n.n, n.e, ...(n.a ?? [])].filter(Boolean).join(" · ");
  lbl.innerHTML = `<span class="nm">${esc(n.n)}</span>`;
  const sw = document.createElement("button");
  sw.type = "button"; sw.className = "sw"; sw.style.background = nodeColour(n);
  sw.title = `Change the colour of ${n.n}`; sw.setAttribute("aria-label", sw.title);
  sw.addEventListener("click", e => { e.preventDefault(); pickColour(n, sw); });
  lbl.prepend(sw);
  const ct = document.createElement("span");
  ct.className = "ct"; ct.textContent = fmt(n.c);
  row.append(tw, cb, lbl, ct);
  wrap.appendChild(row);
  let box: HTMLElement | null = null;
  tw.addEventListener("click", () => {
    if (!ch.length) return;
    if (!box) { box = document.createElement("div"); box.className = "children"; box.setAttribute("role", "group"); box.hidden = true; for (const k of ch) box.appendChild(renderNode(k)); wrap.appendChild(box); syncChecks(); }
    const open = box.hidden; box.hidden = !open; tw.textContent = open ? "▾" : "▸"; wrap.setAttribute("aria-expanded", String(open));
  });
  wrap.setAttribute("aria-expanded", "false");
  cb.addEventListener("change", () => {
    const ls = leavesUnder.get(n.g)!;
    if (cb.checked) ls.forEach(x => hidden.delete(x)); else ls.forEach(x => hidden.add(x));
    syncChecks(); applyStyle();
  });
  if (n.lv === 1) {
    const d = document.createElement("button");
    d.type = "button"; d.className = "drill"; d.textContent = "◐";
    d.title = `Show only ${n.n}, coloured by cluster`; d.setAttribute("aria-label", d.title);
    d.addEventListener("click", () => setDrill(drill === n.g ? null : n.g));
    row.insertBefore(d, ct);
    row.classList.add("has-drill");
  }
  return wrap;
}
function syncChecks() {
  document.querySelectorAll<HTMLInputElement>("#legend input[type=checkbox]").forEach(cb => {
    const s = state(Number(cb.dataset.g));
    cb.checked = s !== "off"; cb.indeterminate = s === "mixed";
  });
}
function expandTo(g: number) {
  const path: number[] = []; let x = byGid.get(g)!;
  while (x.p !== null) { path.unshift(x.p); x = byGid.get(x.p)!; }
  for (const p of path) {
    const el = document.querySelector<HTMLElement>(`#legend [data-g="${p}"]`);
    if (el && el.getAttribute("aria-expanded") !== "true") el.querySelector<HTMLButtonElement>(":scope > .node .tw")?.click();
  }
  const row = document.querySelector<HTMLElement>(`#legend [data-g="${g}"] > .node`);
  if (row) { row.scrollIntoView({ block: "center" }); row.classList.add("flash"); setTimeout(() => row.classList.remove("flash"), 1500); }
}

function setDrill(g: number | null) {
  drill = g;
  const note = $("drill-note");
  if (g === null) { note.hidden = true; }
  else {
    const l1 = byGid.get(g)!;
    note.hidden = false;
    note.innerHTML = `Showing <b>${esc(l1.n)}</b> by <select id="drill-mode" aria-label="Colour by"><option value="cluster">cluster</option><option value="group">group</option></select> <button type="button" id="drill-exit">All groups</button>`;
    const sel = note.querySelector<HTMLSelectElement>("#drill-mode")!; sel.value = drillMode;
    sel.addEventListener("change", () => { drillMode = sel.value as "cluster" | "group"; applyStyle(); });
    note.querySelector("#drill-exit")!.addEventListener("click", () => setDrill(null));
  }
  applyStyle();
}

// ---------------------------------------------------------------- search
function setupSearch() {
  const q = $("q") as HTMLInputElement, res = $("results");
  const idx = G.nodes.filter(n => n.c > 0).map(n => ({ n, keys: [n.n, n.e ?? "", ...(n.a ?? [])].map(fold) }));
  let items: Node[] = []; let sel = -1;
  const draw = () => {
    res.innerHTML = items.map((n, i) => {
      const path: string[] = []; let x = n; while (x.p !== null) { x = byGid.get(x.p)!; path.unshift(x.n); }
      return `<li role="option" data-i="${i}" aria-selected="${i === sel}"><span class="sw" style="width:9px;height:9px;border-radius:50%;background:${nodeColour(n)}"></span><span>${esc(n.n)}${n.e ? ` <span class="path">${esc(n.e)}</span>` : ""}<br><span class="path">${esc(path.join(" › "))}</span></span><span class="path">${fmt(n.c)}</span></li>`;
    }).join("");
    res.hidden = items.length === 0;
  };
  const pick = (n: Node) => { res.hidden = true; q.value = n.n; expandTo(n.g); };
  q.addEventListener("input", () => {
    const s = fold(q.value.trim());
    items = s.length < 2 ? [] : idx.filter(x => x.keys.some(k => k.includes(s))).sort((a, b) => {
      const ap = a.keys.some(k => k.startsWith(s)) ? 0 : 1, bp = b.keys.some(k => k.startsWith(s)) ? 0 : 1;
      return ap - bp || b.n.c - a.n.c;
    }).slice(0, 12).map(x => x.n);
    sel = -1; draw();
  });
  q.addEventListener("keydown", e => {
    if (e.key === "ArrowDown") { sel = Math.min(items.length - 1, sel + 1); draw(); e.preventDefault(); }
    else if (e.key === "ArrowUp") { sel = Math.max(0, sel - 1); draw(); e.preventDefault(); }
    else if (e.key === "Enter" && items.length) { pick(items[Math.max(0, sel)]); }
    else if (e.key === "Escape") { res.hidden = true; }
  });
  res.addEventListener("click", e => { const li = (e.target as HTMLElement).closest("li"); if (li) pick(items[Number(li.dataset.i)]); });
}

// ---------------------------------------------------------------- country panel and quality overlay
function showCountry(iso: string, fallbackName: string) {
  const el = $("country");
  const c = C[iso];
  if (!c) {
    el.innerHTML = `<h2><span>${esc(fallbackName)}</span><button class="close" type="button" aria-label="Close">×</button></h2><p>No dots yet for this area.</p>`;
  } else {
    const badges = [`<span class="badge">Tier ${esc(String(c.tier))}</span>`, c.estimated ? `<span class="badge estimated">Estimated</span>` : "",
      c.stale ? `<span class="badge stale">Out of date: displacement since the source year</span>` : ""].join("");
    const mix = c.top.slice(0, 10).map(([g, p]) => { const n = byGid.get(g); return n ? `<span class="sw" style="background:${nodeColour(n)}"></span><span>${esc(n.n)}</span><span class="ct">${(100 * p / c.people).toFixed(1)}%</span>` : ""; }).join("");
    el.innerHTML = `<h2><span>${esc(c.name)}</span><button class="close" type="button" aria-label="Close">×</button></h2>
      <div>${badges}</div><p style="margin:8px 0 0;color:var(--muted);font-size:13px">${esc(c.tier_label)}</p>
      <dl><dt>Source</dt><dd>${c.url ? `<a href="${esc(c.url)}" target="_blank" rel="noopener">${esc(c.title)}</a>` : esc(c.title)}</dd>
      <dt>Publisher</dt><dd>${esc(c.publisher)}</dd><dt>Year</dt><dd>${esc(String(c.year ?? "—"))}</dd>
      <dt>Counted as</dt><dd>${esc(c.basis.join(", "))}</dd><dt>Smallest area</dt><dd>${esc(c.unit_level)}</dd>
      <dt>Licence</dt><dd>${esc(c.licence)}</dd><dt>People</dt><dd>${fmt(c.people)}</dd></dl>
      ${c.problems.length ? `<div style="font-size:13px;color:var(--muted)">Known problems</div><ul>${c.problems.map(p => `<li>${esc(p)}</li>`).join("")}</ul>` : ""}
      <div style="font-size:13px;color:var(--muted);margin-top:10px">Largest groups</div><div class="mix">${mix}</div>`;
  }
  el.hidden = false;
  el.querySelector(".close")!.addEventListener("click", () => { el.hidden = true; });
}
function setupQuality() {
  const box = $("quality") as HTMLInputElement, leg = $("quality-legend");
  leg.innerHTML = [["#3d8bfd", "1 · Small-area census ethnicity"], ["#4fb0a0", "2 · District census ethnicity"], ["#86b25a", "2b · District, from a census sample"],
    ["#d9a441", "3 · Proxy: language, citizenship, birthplace"], ["#d0605e", "4 · Estimated from maps and surveys"], ["#333", "No data yet"]]
    .map(([c, t]) => `<i style="background:${c}"></i><span>${t}</span>`).join("");
  box.addEventListener("change", () => {
    map.setPaintProperty("quality", "fill-color", tierColour());
    map.setLayoutProperty("quality", "visibility", box.checked ? "visible" : "none");
    leg.hidden = !box.checked; writeHash();
  });
}

// ---------------------------------------------------------------- URL state
const enc = (xs: number[]) => xs.sort((a, b) => a - b).map(x => x.toString(36)).join(".");
const dec = (s: string) => s ? s.split(".").map(x => parseInt(x, 36)).filter(Number.isFinite) : [];
function writeHash() {
  const p = new URLSearchParams(location.hash.slice(1));
  const allLeaves = G.nodes.filter(n => n.c > 0 && !(kids.get(n.g)?.length)).map(n => n.g);
  p.delete("hide"); p.delete("show");
  if (hidden.size) {
    const shown = allLeaves.filter(g => !hidden.has(g));
    if (shown.length < hidden.size) p.set("show", enc(shown)); else p.set("hide", enc([...hidden]));
  }
  if (drill !== null) p.set("drill", String(drill)); else p.delete("drill");
  if (drillMode === "group") p.set("by", "group"); else p.delete("by");
  if (!shaded) p.set("flat", "1"); else p.delete("flat");
  if (($("quality") as HTMLInputElement).checked) p.set("quality", "1"); else p.delete("quality");
  history.replaceState(null, "", "#" + p.toString().replace(/%2F/g, "/"));
}
function readHash() {
  const p = new URLSearchParams(location.hash.slice(1));
  const allLeaves = G.nodes.filter(n => n.c > 0 && !(kids.get(n.g)?.length)).map(n => n.g);
  if (p.get("show")) { const s = new Set(dec(p.get("show")!)); allLeaves.forEach(g => { if (!s.has(g)) hidden.add(g); }); }
  else dec(p.get("hide") ?? "").forEach(g => hidden.add(g));
  if (p.get("by") === "group") drillMode = "group";
  if (p.get("flat") === "1") shaded = false;
  const d = Number(p.get("drill")); if (d) drill = d;
  if (p.get("quality") === "1") ($("quality") as HTMLInputElement).checked = true;
}

function updateRatio() {
  const z = Math.min(G.full_zoom, Math.floor(map.getZoom()));
  const r = G.people_per_dot * Math.pow(G.thin, G.full_zoom - z);
  $("ratio").textContent = r < 1000 ? String(Math.round(r)) : fmt(Math.round(r / 100) * 100);
}

// ---------------------------------------------------------------- boot
async function main() {
  await load();
  readHash();
  map = new maplibregl.Map({
    container: "map", style: style(), center: [20, 25], zoom: 2, maxZoom: 14, minZoom: 1, hash: "map",
    attributionControl: { compact: true }, renderWorldCopies: false,
    // Phones: cap the drawing resolution; millions of circles at 3x pixel density are slow.
    pixelRatio: Math.min(window.devicePixelRatio || 1, matchMedia("(pointer: coarse)").matches ? 1.5 : 2), fadeDuration: 0,
  });
  map.addControl(new maplibregl.NavigationControl({ showCompass: false }), "top-right");
  map.on("load", () => {
    applyStyle(); updateRatio();
    if (($("quality") as HTMLInputElement).checked) { map.setPaintProperty("quality", "fill-color", tierColour()); map.setLayoutProperty("quality", "visibility", "visible"); $("quality-legend").hidden = false; }
  });
  map.on("zoomend", updateRatio);
  const tip = new maplibregl.Popup({ closeButton: false, closeOnClick: false, offset: 8, className: "dot-tip" });
  if (!matchMedia("(pointer: coarse)").matches) map.on("mousemove", "dots", e => {
    const f = e.features?.[0]; const n = f && byGid.get(Number(f.properties.gid));
    if (!n) return;
    const l1 = G.l1.find(l => l.gid === l1Of.get(n.g))!;
    map.getCanvas().style.cursor = "default";
    tip.setLngLat(e.lngLat).setHTML(`<b>${esc(n.n)}</b><br><span>${esc(l1.name)}</span>`).addTo(map);
  });
  map.on("mouseleave", "dots", () => { tip.remove(); map.getCanvas().style.cursor = ""; });
  const shadeBox = $("shade") as HTMLInputElement;
  shadeBox.checked = shaded;
  shadeBox.addEventListener("change", () => { shaded = shadeBox.checked; renderLegend(); applyStyle(); });
  map.on("click", e => {
    const f = map.queryRenderedFeatures(e.point, { layers: ["country-hit"] })[0];
    if (f) showCountry(String(f.properties.iso3), String(f.properties.name));
  });
  renderLegend(); setupSearch(); setupQuality();
  if (drill !== null) setDrill(drill);
  $("show-all").addEventListener("click", () => { hidden.clear(); syncChecks(); applyStyle(); });
  $("hide-all").addEventListener("click", () => { G.nodes.forEach(n => { if (!(kids.get(n.g)?.length)) hidden.add(n.g); }); syncChecks(); applyStyle(); });
  $("dotsize").addEventListener("input", e => { dotScale = Number((e.target as HTMLInputElement).value); applyStyle(); });
  const panel = $("panel"), handle = $("sheet-handle");
  panel.dataset.open = "false";
  handle.addEventListener("click", () => { const o = panel.dataset.open !== "true"; panel.dataset.open = String(o); handle.setAttribute("aria-expanded", String(o)); });
}
main();
