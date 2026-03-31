from __future__ import annotations

from dataclasses import asdict, dataclass
from functools import lru_cache
from pathlib import Path

from rdflib import Graph, URIRef
from rdflib.namespace import DCTERMS, OWL, RDF, RDFS, SKOS

PROJECT_ROOT = Path(__file__).resolve().parents[1]

NAMESPACE_BASE = "http://www.geoiot.org/ontology"
NAMESPACE_HASH = f"{NAMESPACE_BASE}#"
NAMESPACE_CE = "http://www.geoiot.org/ontology/campus-energy#"

SOURCES = [
    {
        "name": "Campus-Energy Primary",
        "path": PROJECT_ROOT / "ontology_sources" / "ontology.ttl",
        "format": "turtle",
    },
    {
        "name": "GeoIoT OWL Supplemental",
        "path": PROJECT_ROOT / "ontology_sources" / "geoiot-ontology.owl",
        "format": "xml",
    },
    {
        "name": "Campus-Energy Mirror",
        "path": PROJECT_ROOT / "ontology_sources" / "campus-energy-ontology.ttl",
        "format": "turtle",
    },
]


@dataclass
class TermRecord:
    uri: str
    local_name: str
    module: str
    term_type: str
    label: str
    comment: str
    slug: str


def local_name_for(uri: str) -> str:
    if "#" in uri:
        return uri.split("#", 1)[1]
    return uri.rstrip("/").rsplit("/", 1)[-1]


def slugify(value: str) -> str:
    return "".join(ch if ch.isalnum() or ch in "._-" else "-" for ch in value).strip("-") or "term"


def is_target_term(uri: str) -> bool:
    return uri.startswith(NAMESPACE_HASH) or uri.startswith(NAMESPACE_CE)


def module_for(uri: str) -> str:
    if uri.startswith(NAMESPACE_CE):
        return "campus-energy"
    return "geoiot-core"


def short_uri(uri: str) -> str:
    if uri.startswith(NAMESPACE_CE):
        return "ce:" + local_name_for(uri)
    if uri.startswith(NAMESPACE_HASH):
        return "geoiot:" + local_name_for(uri)
    return uri


def classify_type(graph: Graph, term: URIRef) -> str:
    type_set = {obj for obj in graph.objects(term, RDF.type) if isinstance(obj, URIRef)}
    if OWL.Class in type_set:
        return "Class"
    if OWL.ObjectProperty in type_set:
        return "Object Property"
    if OWL.DatatypeProperty in type_set:
        return "Datatype Property"
    if OWL.AnnotationProperty in type_set:
        return "Annotation Property"
    if OWL.NamedIndividual in type_set:
        return "Named Individual"
    return "Resource"


def first_literal(graph: Graph, term: URIRef, predicates: list[URIRef]) -> str:
    for predicate in predicates:
        for obj in graph.objects(term, predicate):
            text = str(obj).strip()
            if text:
                return text
    return ""


@lru_cache(maxsize=1)
def load_ontology_data() -> dict:
    merged = Graph()
    for source in SOURCES:
        if not source["path"].exists():
            continue
        merged.parse(source["path"].as_posix(), format=source["format"])

    term_uris: set[URIRef] = set()
    for subject in merged.subjects():
        if isinstance(subject, URIRef) and is_target_term(str(subject)):
            term_uris.add(subject)

    terms: list[TermRecord] = []
    for term in sorted(term_uris, key=lambda value: str(value).lower()):
        uri = str(term)
        local_name = local_name_for(uri)
        if not local_name:
            continue
        terms.append(
            TermRecord(
                uri=uri,
                local_name=local_name,
                module=module_for(uri),
                term_type=classify_type(merged, term),
                label=first_literal(merged, term, [RDFS.label, SKOS.prefLabel]) or short_uri(uri),
                comment=first_literal(merged, term, [RDFS.comment, DCTERMS.description]),
                slug=slugify(local_name),
            )
        )

    by_type: dict[str, list[TermRecord]] = {}
    for term in terms:
        by_type.setdefault(term.term_type, []).append(term)

    for key in by_type:
        by_type[key] = sorted(by_type[key], key=lambda item: item.local_name.lower())

    by_slug = {term.slug: term for term in terms}
    return {
        "terms": terms,
        "by_type": dict(sorted(by_type.items())),
        "by_slug": by_slug,
        "count": len(terms),
        "merged_graph": merged,
    }


def terms_as_dicts() -> list[dict]:
    return [asdict(t) for t in load_ontology_data()["terms"]]
