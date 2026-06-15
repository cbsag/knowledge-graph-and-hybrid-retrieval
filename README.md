# Knowledge-Graph and Hybrid Retrieval for Course Enrollment

This repository is the original course-project codebase I used for the Concordia course-enrollment and course-content question answering system.

The older work is kept in:

- `rdf_graph_construction/` for the RDF and vocabulary construction work
- `sparql_chatbot_pipeline/` for the Fuseki/SPARQL + chatbot pipeline

I no longer have every later experiment revision in the exact form I used back then, so I added a cleaner extension in:

- `hybrid_retrieval/`

That phase is the part that best reflects the later techniques I describe in my CV:

- RDF triples and SPARQL lookups for structured course facts
- prerequisite extraction from course catalog metadata
- curated program-planning profiles for enrollment-style QA
- semantic retrieval over course descriptions and topic metadata
- hybrid retrieval that combines graph answers with vector evidence

The original course-project code is intentionally left in place instead of being rewritten, and the newer layer is added beside it so the evolution is easier to explain.

I also kept a local archive copy of the original project while rebuilding this repository, but the public repo stays focused on the cleaned project structure and the hybrid retrieval update.
