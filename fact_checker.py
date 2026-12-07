"""
FoKG Mini Project - starter fact checker (baseline).

What it does:
1. Reads facts from an .nt file (each fact is an rdf:Statement).
2. Gives every fact a truth score between 0.0 (false) and 1.0 (true).
   Baseline idea: ask DBpedia "does this exact triple exist?"
   yes -> 1.0, no -> 0.0, lookup failed -> 0.5
3. Writes result.ttl in the format GERBIL expects.
4. If the input has true/false labels (train file), it prints the ROC AUC.

Run:
    python fact_checker.py --input data/FoKG26-train.nt --output results/train_result.ttl
    python fact_checker.py --input data/FoKG26-test.nt  --output results/test_result.ttl
Quick setup test (only the first 10 facts):
    python fact_checker.py --input data/FoKG26-train.nt --output results/smoke.ttl --limit 10
"""

import argparse
import json
import os
import time

import requests
from rdflib import Graph, RDF, URIRef

TRUTH = URIRef("http://swc2017.aksw.org/hasTruthValue")
XSD_DOUBLE = "http://www.w3.org/2001/XMLSchema#double"
DBPEDIA_SPARQL = "https://dbpedia.org/sparql"
CACHE_FILE = "cache.json"


def load_facts(path):
    """Read all rdf:Statement facts from an N-Triples file."""
    g = Graph()
    g.parse(path, format="nt")
    facts = []
    for stmt in g.subjects(RDF.type, RDF.Statement):
        label = g.value(stmt, TRUTH)
        facts.append({
            "id": stmt,
            "s": g.value(stmt, RDF.subject),
            "p": g.value(stmt, RDF.predicate),
            "o": g.value(stmt, RDF.object),
            "label": float(label) if label is not None else None,
        })
    facts.sort(key=lambda f: str(f["id"]))
    return facts


def load_cache():
    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE, encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_cache(cache):
    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(cache, f)


def triple_in_dbpedia(s, p, o, cache):
    """Return True/False if DBpedia has the triple, or None if the lookup failed."""
    key = f"{s} {p} {o}"
    if key in cache:
        return cache[key]
    query = f"ASK {{ {s.n3()} {p.n3()} {o.n3()} }}"
    try:
        r = requests.get(
            DBPEDIA_SPARQL,
            params={"query": query, "format": "application/sparql-results+json"},
            timeout=30,
        )
        r.raise_for_status()
        answer = bool(r.json()["boolean"])
    except Exception as e:  # network problem, timeout, bad answer
        print(f"  lookup failed for {key[:80]}... ({type(e).__name__})")
        return None
    cache[key] = answer
    time.sleep(0.2)  # be polite to the public endpoint
    return answer


def score_fact(fact, cache):
    found = triple_in_dbpedia(fact["s"], fact["p"], fact["o"], cache)
    if found is None:
        return 0.5
    return 1.0 if found else 0.0


def write_results(facts, scores, path):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for fact, score in zip(facts, scores):
            f.write(f'<{fact["id"]}> <{TRUTH}> "{score}"^^<{XSD_DOUBLE}> .\n')


def check_result_file(path, expected):
    """Parse the result file again to be sure it is valid RDF."""
    g = Graph()
    g.parse(path, format="nt")
    n = len(set(g.subjects(TRUTH, None)))
    status = "OK" if n == expected else "PROBLEM"
    print(f"Result file check: {n} facts with a truth value (expected {expected}) -> {status}")


def print_auc(facts, scores):
    labels = [f["label"] for f in facts]
    if any(l is None for l in labels):
        print("No labels in this file (test data), so no AUC. Upload the result to GERBIL.")
        return
    if len(set(labels)) < 2:
        print("Need both true and false facts to compute AUC.")
        return
    from sklearn.metrics import roc_auc_score
    auc = roc_auc_score(labels, scores)
    print(f"Local ROC AUC on this file: {auc:.3f}  (pass needs > 0.60 in GERBIL)")


def main():
    parser = argparse.ArgumentParser(description="FoKG mini project fact checker")
    parser.add_argument("--input", required=True, help="path to the .nt file with facts")
    parser.add_argument("--output", required=True, help="where to write result.ttl")
    parser.add_argument("--limit", type=int, default=None, help="only score the first N facts")
    args = parser.parse_args()

    facts = load_facts(args.input)
    if args.limit:
        facts = facts[: args.limit]
    print(f"Loaded {len(facts)} facts from {args.input}")

    cache = load_cache()
    scores = []
    for i, fact in enumerate(facts, start=1):
        scores.append(score_fact(fact, cache))
        if i % 50 == 0:
            print(f"  scored {i}/{len(facts)}")
            save_cache(cache)
    save_cache(cache)

    write_results(facts, scores, args.output)
    print(f"Wrote {args.output}")
    check_result_file(args.output, len(facts))
    print_auc(facts, scores)


if __name__ == "__main__":
    main()
