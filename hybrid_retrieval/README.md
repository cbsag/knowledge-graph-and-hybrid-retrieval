# Hybrid Retrieval Update

This folder is the cleaned-up extension I added on top of the original course-enrollment knowledge-graph project so the repository better reflects the techniques I used later for course-enrollment QA.

I still have the original RDF/SPARQL and chatbot code in `../rdf_graph_construction` and `../sparql_chatbot_pipeline`. What I did not have in a clean form anymore was the later retrieval setup I used to combine:

- graph-based lookup for structured facts
- semantic retrieval for softer natural-language matching
- a hybrid path that uses both together

So this phase rebuilds that layer in a way that is easier to read and present.

## What This Update Adds

- course catalog loading from the original Concordia CSVs already in this repo
- prerequisite extraction from the free-text prerequisite field
- RDF graph construction over courses, prerequisites, topics, and program-planning profiles
- SPARQL-based retrieval for credits, prerequisites, descriptions, topics, and program membership
- vector retrieval over course descriptions, prerequisite text, and topic metadata
- optional LangChain + FAISS support, with a lighter TF-IDF fallback
- a small benchmark to compare graph, vector, and hybrid retrieval modes

## Important Note

The original project data already covers courses, descriptions, lectures, and topics. It does not contain a complete official program-requirements dataset, so the program layer in `data/program_profiles.json` is a curated planning view added for the enrollment QA extension. I am not presenting it as an official Concordia academic calendar export.

That is the honest boundary here:

- original CSVs and topic/course metadata: preserved from the earlier project
- hybrid retrieval update and program profiles: reconstructed and cleaned up from the later project direction

## Layout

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

## Example Usage

Build a graph export:

```bash
python scripts/build_graph.py
```

Ask a question:

```bash
python scripts/ask.py --mode hybrid --question "What are the prerequisites for COMP 352?"
python scripts/ask.py --mode graph --question "Which courses are in the Bachelor of Computer Science core planning view?"
python scripts/ask.py --mode vector --question "Which course is most relevant to information retrieval and web search?"
```

Run the benchmark:

```bash
python scripts/evaluate.py
```

## What I Would Say In An Interview

The earlier version of this project was a knowledge-graph and SPARQL system over Concordia course data. The update in this folder is the part that makes it look more like the retrieval systems work I did later: I kept the structured graph path for direct facts, added semantic retrieval over descriptions and topic metadata, and compared graph-only, vector-only, and hybrid retrieval modes for natural-language enrollment questions.
