# Thompson Axiomata LLC — Brent Alexander Thompson
"""Draw a one-page map of any ontology: main branches, sizes and key relations.

uv run python -m src.ontology_map ontology/core.ttl --title "My ontology" --out docs/ontology-map.svg
"""
from __future__ import annotations

import argparse
import re
from collections import Counter, defaultdict
from html import escape
from pathlib import Path

import pyoxigraph as ox

PREFIX = """PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#> PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#> """
BFO = {"BFO_0000040": "material entity", "BFO_0000015": "process", "BFO_0000031": "generically dependent continuant",
       "BFO_0000004": "independent continuant", "BFO_0000020": "specifically dependent continuant",
       "BFO_0000019": "quality", "BFO_0000023": "role", "BFO_0000029": "site", "BFO_0000016": "disposition"}
COLORS = ("#008881", "#23617a", "#0c2946", "#b45f2a")
MARK = ('<path fill="#54d1c9" d="M32 5 2 56.96 32 39.64Z"/><path fill="#d8efeb" d="M32 5 62 56.96 32 39.64Z"/>'
        '<path fill="#6fa8bd" d="M2 56.96 62 56.96 32 39.64Z"/>')


def read(files: list[str]) -> dict:
    store = ox.Store()
    for file in files:
        fmt = ox.RdfFormat.from_extension(Path(file).suffix[1:]) or ox.RdfFormat.RDF_XML  # .owl is usually RDF/XML
        store.bulk_load(path=file, format=fmt)
    ask = lambda q: list(store.query(PREFIX + q, use_default_graph_as_union=True))
    gone = {r[0].value for r in ask("SELECT ?x { ?x owl:deprecated ?d FILTER(STR(?d) = 'true') FILTER(isIRI(?x)) }")}
    classes = {r[0].value for r in ask("SELECT DISTINCT ?c { VALUES ?t { owl:Class rdfs:Class } ?c a ?t FILTER(isIRI(?c)) }")} - gone
    labels: dict[str, str] = {}
    for r in ask("SELECT ?x ?l { ?x rdfs:label|skos:prefLabel ?l FILTER(isIRI(?x) && LANG(?l) IN ('', 'en', 'en-us', 'en-gb')) }"):
        labels.setdefault(r[0].value, r[1].value)
    children, parents = defaultdict(set), defaultdict(set)
    for r in ask("SELECT ?c ?p { ?c rdfs:subClassOf ?p FILTER(isIRI(?c) && isIRI(?p) && ?c != ?p) }"):
        if r[0].value in classes:
            parents[r[0].value].add(r[1].value)
            children[r[1].value].add(r[0].value)
    ends = ask("SELECT ?p ?d ?r ?t { VALUES ?t { owl:ObjectProperty owl:DatatypeProperty rdf:Property } "
               "?p a ?t ; rdfs:domain ?d ; rdfs:range ?r FILTER(isIRI(?d) && isIRI(?r)) } ORDER BY ?p")
    count = lambda t: len({r[0].value for r in ask(f"SELECT DISTINCT ?x {{ ?x a {t} FILTER(isIRI(?x)) }}")} - gone)
    return dict(classes=classes, labels=labels, children=children, parents=parents,
                ends=[[x.value for x in r] for r in ends],
                stats=[("classes", len(classes)), ("relations", count("owl:ObjectProperty")),
                       ("attributes", count("owl:DatatypeProperty")), ("individuals", count("owl:NamedIndividual"))])


def words(local: str) -> str:
    text = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", local).replace("_", " ")
    return text.lower() if local[:1].islower() else text


def name(g: dict, iri: str) -> str:
    local = re.split(r"[#/]", iri)[-1]
    return g["labels"].get(iri) or BFO.get(local) or words(local)


def below(g: dict, iri: str) -> set[str]:
    seen, todo = set(), [iri]
    while todo:
        for child in g["children"].get(todo.pop(), ()):
            if child not in seen:
                seen.add(child)
                todo.append(child)
    return seen - {iri}


def branches(g: dict, limit: int = 8) -> tuple[list[str], int]:
    """Top classes, opening up the largest one until there are enough to be useful."""
    size = lambda c: len(below(g, c))
    tops = [c for c in g["classes"] if not g["parents"][c] & g["classes"]]
    if len(tops) > limit:  # ignore stray unplaced classes in large ontologies
        tops = [c for c in tops if size(c)] or tops
    for _ in range(12):
        big = max(tops, key=lambda c: (size(c), c), default=None)
        kids = [c for c in g["children"].get(big, ()) if c not in tops]
        if not kids or size(big) < 0.5 * len(g["classes"]) or len([c for c in tops if size(c)]) >= limit:
            break
        tops = [c for c in tops if c != big] + kids
    tops.sort(key=lambda c: (-size(c), name(g, c).lower()))
    return tops[:limit], max(0, len(tops) - limit)


def draw(g: dict, title: str, credit: str) -> str:
    cut = lambda s, n: escape(s if len(s) <= n else s[:n - 1].rstrip() + "…")
    tops, more = branches(g)
    out, y = [], 150
    say = lambda x, y, s, size=15, fill="#19242d", extra="": out.append(
        f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {extra}>{s}</text>')
    x = 40
    for label, n in g["stats"]:
        if n:
            say(x, y + 32, f"{n:,}", 34, "#008881", 'font-weight="700"')
            say(x, y + 56, label if n != 1 else {"classes": "class"}.get(label, label[:-1]), 15, "#4c5d69")
            x += 170
    y += 92
    columns = min(4, max(1, len(tops)))
    width = (1120 - 20 * (columns - 1)) / columns
    fit = int(width / 8.8)
    tall = 100 + 22 * max((min(5, len(g["children"].get(t, ())) or 4) for t in tops), default=1)
    for i, top in enumerate(tops):
        if i % columns == 0 and i:
            y += tall + 18
        left, color = 40 + (i % columns) * (width + 20), COLORS[i % 4]
        under = below(g, top)
        kids = sorted(g["children"].get(top, ()), key=lambda c: (-len(below(g, c)), name(g, c).lower()))
        rows = [name(g, c) for c in kids]
        if not rows:
            rows = sorted({name(g, p) for p, d, _, t in g["ends"] if d == top and t.endswith("DatatypeProperty")})
        out.append(f'<rect x="{left}" y="{y}" width="{width}" height="{tall}" rx="14" fill="#fff" stroke="#dce3eb"/>'
                   f'<rect x="{left}" y="{y + 18}" width="5" height="40" rx="2" fill="{color}"/>')
        say(left + 20, y + 36, cut(name(g, top), fit + 2), 18 if len(name(g, top)) < fit - 3 else 15, color, 'font-weight="700"')
        outside = sorted(p for p in g["parents"][top] if p not in g["classes"])
        note = f"{len(under):,} classes" if len(under) > 1 else "1 class" if under else \
               f"a kind of {name(g, outside[0])}" if outside else "no subclasses"
        say(left + 20, y + 58, cut(note, fit + 3), 13, "#4c5d69")
        for j, row in enumerate(rows[:4]):
            say(left + 20, y + 86 + j * 22, cut(row, fit + 1), 14)
        if len(rows) > 4:
            say(left + 20, y + 174, f"+ {len(rows) - 4:,} more", 13, "#4c5d69")
    y += tall + 18
    if more:
        say(40, y + 4, f"+ {more:,} smaller branches", 14, "#4c5d69")
        y += 26
    # One line per relation, preferring those that touch the best connected classes.
    use = Counter(c for _, d, r, t in g["ends"] if not t.endswith("DatatypeProperty") for c in (d, r))
    links = {}
    for p, d, r, t in g["ends"]:
        if d != r and d in g["classes"] and r in g["classes"] and (r, d) not in links.values():  # skip inverses
            links.setdefault(p, (d, r))
    if links:
        say(40, y + 22, "How things connect", 18, "#0c2946", 'font-weight="700"')
        y += 40
        for p, (d, r) in sorted(links.items(), key=lambda k: (-use[k[1][0]] - use[k[1][1]], k[0]))[:5]:
            for bx, text in ((40, name(g, d)), (820, name(g, r))):
                out.append(f'<rect x="{bx}" y="{y}" width="340" height="34" rx="17" fill="#d8efeb"/>')
                say(bx + 170, y + 22, cut(text, 40), 14, "#00504e", 'text-anchor="middle"')
            out.append(f'<path d="M390 {y + 17}H806" stroke="#71818c" stroke-width="1.5" marker-end="url(#a)"/>')
            label = cut(name(g, p), 40)
            w = len(label) * 7.6 + 24
            out.append(f'<rect x="{598 - w / 2}" y="{y + 4}" width="{w}" height="26" fill="#f7f9fc"/>')
            say(598, y + 22, label, 14, "#4c5d69", 'text-anchor="middle"')
            y += 44
    height = y + 74
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 {height}" role="img" '
            f'aria-label="Map of {escape(title, True)}" font-family="Roboto, Segoe UI, Helvetica, Arial, sans-serif">\n'
            f'<!-- Map drawn by Thompson Axiomata LLC — Brent Alexander Thompson -->\n'
            '<defs><marker id="a" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="8" markerHeight="8" orient="auto">'
            '<path d="M0 0 8 4 0 8Z" fill="#71818c"/></marker></defs>\n'
            f'<rect width="1200" height="{height}" fill="#f7f9fc"/><rect width="1200" height="120" fill="#101920"/>\n'
            f'<text x="40" y="58" font-size="32" font-weight="700" fill="#fff">{cut(title, 58)}</text>'
            f'<text x="40" y="90" font-size="16" fill="#a7bac7">{cut(credit, 110)}</text>'
            f'<g transform="translate(1096 28)">{MARK}</g>\n' + "\n".join(out) +
            f'\n<text x="40" y="{height - 26}" font-size="14" fill="#4c5d69">Map by Brent Alexander Thompson · '
            f'Thompson Axiomata LLC · thompsonaxiomata.com/atlas</text>\n</svg>\n')


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("files", nargs="+")
    p.add_argument("--title", required=True)
    p.add_argument("--credit", default="", help="who publishes the ontology")
    p.add_argument("--out", default="ontology-map.svg")
    a = p.parse_args()
    Path(a.out).write_text(draw(read(a.files), a.title, a.credit), encoding="utf-8")
    print("Wrote", a.out)


if __name__ == "__main__":
    main()
