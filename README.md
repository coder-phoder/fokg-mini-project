# FoKG Mini Project – Fact Checking Engine

Foundations of Knowledge Graphs, Paderborn University, WS 2026/27.

**Team:** Name 1 (matriculation no.), Name 2, Name 3
**GERBIL team name:** your-team-name

## What it does

Reads facts (RDF statements) and gives each one a truth score from 0.0 (false) to 1.0 (true).
The output `result.ttl` can be uploaded to GERBIL.

Current approach: for each fact, ask DBpedia (public SPARQL endpoint) whether the exact
triple exists. Yes → 1.0, no → 0.0, lookup failed → 0.5.

## Requirements

- Python 3.9 or newer
- Internet connection (the code queries https://dbpedia.org/sparql)

## How to run

```bash
# 1. Get the code
git clone <your-repo-url>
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

## Files

| File | Purpose |
|---|---|
| `fact_checker.py` | Main script |
| `requirements.txt` | Python packages |
| `data/` | Train and test data from PANDA |
| `results/` | Generated result files |

## Results

| Dataset | ROC AUC (GERBIL) | GERBIL link |
|---|---|---|
| Train | – | – |
| Test | – | – |
