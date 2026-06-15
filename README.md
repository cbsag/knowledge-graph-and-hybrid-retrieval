# Knowledge-Graph and Hybrid Retrieval for Course Enrollment

This repository comes from an earlier project where I built a question-answering system over Concordia course data. The original version of the work was centered on RDF, SPARQL, and course-content retrieval. I later extended the same idea with a hybrid retrieval setup, so I cleaned that part up here to better reflect the project direction I describe in my CV.

## What the project covers

- building an RDF knowledge graph from course, topic, and prerequisite data
- querying structured course information with SPARQL
- linking course content and topic metadata to question answering
- adding semantic retrieval over course descriptions and topic text
- comparing graph-based, vector-based, and hybrid retrieval for enrollment-style questions

## Repository structure

- `rdf_graph_construction/`: RDF graph construction, vocabularies, and source lecture/course material links
- `sparql_chatbot_pipeline/`: the earlier SPARQL, Fuseki, and chatbot-oriented pipeline
- `hybrid_retrieval/`: the newer retrieval layer with graph, vector, and hybrid QA modes
- `legacy_rdf_snapshot/`: an older snapshot I kept for reference while rebuilding the repo

## What is new in this version

The part I rebuilt more cleanly is the hybrid retrieval layer in `hybrid_retrieval/`.

That update adds:

- prerequisite extraction from catalog metadata
- a combined graph and semantic retrieval pipeline
- optional LangChain + FAISS retrieval support
- a TF-IDF fallback so the project still works as a lightweight retrieval setup
- small benchmark examples for graph, vector, and hybrid question answering

## Project note

I still had the original course-project code and data, but I did not have every later experiment revision in a clean repo state. Because of that, this repository keeps the earlier codebase intact and adds a cleaner hybrid retrieval layer beside it instead of pretending everything was recovered exactly as it was.

The course and topic CSVs are from the original project work. The program-planning layer in `hybrid_retrieval/data/program_profiles.json` is a curated extension I added for enrollment-style QA, not an official academic calendar export.

## Where to start

If you want the original graph pipeline, start with `rdf_graph_construction/` and `sparql_chatbot_pipeline/`.

If you want the version that best reflects the later retrieval work, start with `hybrid_retrieval/`.
