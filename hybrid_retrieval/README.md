# Hybrid Retrieval

This folder is the cleaner rebuild of the later retrieval layer I added on top of the original course-enrollment knowledge-graph project.

The earlier project already had the RDF/SPARQL side in place. What I wanted to preserve here was the next step: combining structured graph answers with semantic retrieval so the system could handle natural-language enrollment questions more flexibly.

## What is in here

- catalog loading from the Concordia course and topic CSVs already in this repository
- prerequisite extraction from free-text prerequisite fields
- RDF graph construction over courses, prerequisites, topics, and planning profiles
- graph-based answering for direct facts such as credits, prerequisites, topics, and program membership
- vector retrieval over course descriptions, prerequisite text, and topic metadata
- hybrid answering that combines graph results with semantic evidence

## Retrieval setup

The semantic retrieval layer supports two paths:

- `LangChain + FAISS` when those dependencies are installed
- `TF-IDF` fallback when I want to keep the setup lighter

That means the repo can show the intended retrieval design without depending on one exact environment.

## Folder layout

```text
hybrid_retrieval/
├── benchmarks/
├── data/
├── scripts/
└── src/enrollment_hybrid/
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Example commands

Build the graph export:

```bash
python scripts/build_graph.py
```

Ask a question in hybrid mode:

```bash
python scripts/ask.py --mode hybrid --question "What are the prerequisites for COMP 352?"
```

Try graph-only and vector-only retrieval:

```bash
python scripts/ask.py --mode graph --question "Which courses are in the Bachelor of Computer Science core planning view?"
python scripts/ask.py --mode vector --question "Which course is most relevant to information retrieval and web search?"
```

Run the small benchmark:

```bash
python scripts/evaluate.py
```

## Note on scope

The original project data already covered courses, descriptions, lectures, and topics. The program profiles in `data/program_profiles.json` are a curated planning layer I added for the enrollment QA extension. I kept that separation explicit because I wanted the repo to be honest about what is original and what was cleaned up later.
