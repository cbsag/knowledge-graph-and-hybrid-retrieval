"""Vector retrieval over course and planning-profile text."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass

from .catalog import EnrollmentCatalog

TOKEN_PATTERN = re.compile(r"[a-zA-Z0-9]+")


@dataclass
class RetrievalHit:
    """One semantic retrieval result."""

    source_type: str
    source_id: str
    title: str
    score: float
    snippet: str


class HashedTextEmbeddings:
    """Lightweight embedding adapter that can be used with LangChain FAISS."""

    def __init__(self, dimension: int = 384) -> None:
        self.dimension = dimension

    def _embed(self, text: str) -> list[float]:
        vector = [0.0] * self.dimension
        for token in TOKEN_PATTERN.findall(text.lower()):
            index = hash(token) % self.dimension
            vector[index] += 1.0
        norm = math.sqrt(sum(value * value for value in vector)) or 1.0
        return [value / norm for value in vector]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._embed(text) for text in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._embed(text)


class EnrollmentVectorIndex:
    """Vector index with optional FAISS backend and TF-IDF fallback."""

    def __init__(self, backend: str, documents: list[dict[str, str]], payload: object) -> None:
        self.backend = backend
        self.documents = documents
        self.payload = payload

    @classmethod
    def from_catalog(
        cls,
        catalog: EnrollmentCatalog,
        prefer_faiss: bool = True,
    ) -> "EnrollmentVectorIndex":
        documents: list[dict[str, str]] = []

        for course in catalog.courses.values():
            text = " ".join(
                part
                for part in [
                    course.code,
                    course.title,
                    course.description,
                    course.prerequisite_text,
                    " ".join(course.topics),
                ]
                if part
            )
            documents.append(
                {
                    "source_type": "course",
                    "source_id": course.code,
                    "title": f"{course.code} - {course.title}",
                    "text": text,
                }
            )

        for program in catalog.programs.values():
            text = " ".join(
                [
                    program.name,
                    program.summary,
                    "required courses",
                    " ".join(program.required_courses),
                    "recommended courses",
                    " ".join(program.recommended_courses),
                ]
            )
            documents.append(
                {
                    "source_type": "program",
                    "source_id": program.key,
                    "title": program.name,
                    "text": text,
                }
            )

        if prefer_faiss:
            try:
                from langchain_community.vectorstores import FAISS
                from langchain_core.documents import Document

                embedding_model = HashedTextEmbeddings()
                langchain_docs = [
                    Document(page_content=document["text"], metadata=document) for document in documents
                ]
                vector_store = FAISS.from_documents(langchain_docs, embedding_model)
                return cls("faiss", documents, (vector_store, embedding_model))
            except ImportError:
                pass

        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.metrics.pairwise import cosine_similarity

        vectorizer = TfidfVectorizer(stop_words="english")
        matrix = vectorizer.fit_transform(document["text"] for document in documents)
        return cls("tfidf", documents, (vectorizer, matrix, cosine_similarity))

    def search(self, query: str, top_k: int = 3) -> list[RetrievalHit]:
        if self.backend == "faiss":
            vector_store, _embedding_model = self.payload
            hits = vector_store.similarity_search_with_score(query, k=top_k)
            return [
                RetrievalHit(
                    source_type=doc.metadata["source_type"],
                    source_id=doc.metadata["source_id"],
                    title=doc.metadata["title"],
                    score=1.0 / (1.0 + float(score)),
                    snippet=doc.page_content[:320],
                )
                for doc, score in hits
            ]

        vectorizer, matrix, cosine_similarity = self.payload
        query_vector = vectorizer.transform([query])
        similarities = cosine_similarity(query_vector, matrix).ravel()
        ranked_indices = similarities.argsort()[::-1][:top_k]
        results: list[RetrievalHit] = []
        for index in ranked_indices:
            document = self.documents[int(index)]
            results.append(
                RetrievalHit(
                    source_type=document["source_type"],
                    source_id=document["source_id"],
                    title=document["title"],
                    score=float(similarities[int(index)]),
                    snippet=document["text"][:320],
                )
            )
        return results

