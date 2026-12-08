# FoKG Mini Project – Fact Checking Engine

Foundations of Knowledge Graphs (L.079.05732), Paderborn University, WS 2026/27.

**Team:** Krish Parikh
**GERBIL team name:** Krish Parikh

## What it does

Reads facts (reified RDF statements) and gives each one a truth score from 0.0 (false) to 1.0 (true).
The output file (`result.ttl` format) can be uploaded to GERBIL for evaluation.

**Approach:** for each fact `(subject, predicate, object)`, the program asks DBpedia
(public SPARQL endpoint, `https://dbpedia.org/sparql`) whether this exact triple exists:

| DBpedia answer | Score |
|---|---|
| Triple exists | 1.0 |
| Triple does not exist | 0.0 |
| Lookup failed (timeout / no connection) | 0.5 |

Answers are saved in `cache.json`, so running the program again is fast and only failed lookups are retried.

## Requirements

- Python 3.9 or newer
- Internet connection (the code queries https://dbpedia.org/sparql)

## How to run

```bash
# 1. Get the code
git clone https://github.com/coder-phoder/fokg-mini-project.git
cd fokg-mini-project

# 2. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install packages
pip install -r requirements.txt

# 4. Score the training data (prints local ROC AUC)
python fact_checker.py --input data/FoKG26-train.nt --output results/train_result.ttl

# 5. Score the test data (upload this file to GERBIL)
python fact_checker.py --input data/FoKG26-test.nt --output results/test_result.ttl
```

Quick check that everything works (first 10 facts only, a few seconds):

```bash
python fact_checker.py --input data/FoKG26-train.nt --output results/smoke.ttl --limit 10
```

Each full run takes a few minutes (one DBpedia query per fact).

## Output format

One line per fact, as required by GERBIL:

```
<http://swc2017.aksw.org/task2/dataset/stmt_0> <http://swc2017.aksw.org/hasTruthValue> "1.0"^^<http://www.w3.org/2001/XMLSchema#double> .
```

## Files

| File | Purpose |
|---|---|
| `fact_checker.py` | Main script (load facts → score with DBpedia → write result file → check file → print AUC) |
| `requirements.txt` | Python packages (rdflib, requests, scikit-learn) |
| `data/` | Train (`FoKG26-train.nt`, 765 facts) and test (`FoKG26-test.nt`, 327 facts) data from PANDA |
| `results/` | Generated result files |

## Results

| Dataset | ROC AUC (GERBIL) | GERBIL experiment |
|---|---|---|
| FoKG 2026 Train | 0.9235 | https://gerbil-kbc.aksw.org/gerbil/experiment?id=202612080000 |
| FoKG 2026 Test | 0.9049 | https://gerbil-kbc.aksw.org/gerbil/experiment?id=202612080001 |
