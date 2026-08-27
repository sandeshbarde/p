"""
Stage 2: Grounded Retrieval-Augmented Generation (RAG) Service for NWIS
Combines VectorStore similarity search with LLM synthesis to answer natural-language
drilling questions with strict source citations (Well ID, Document, Page, Verbatim Snippet).
"""
import os
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field

from vector_store import VectorStore, SearchResult


@dataclass
class Citation:
    well_id: str
    source_doc: str
    source_page: Optional[int]
    depth_m: Optional[float]
    formation: Optional[str]
    event_type: str
    source_snippet: Optional[str]
    similarity_score: float


@dataclass
class RAGResponse:
    query: str
    answer: str
    citations: List[Citation] = field(default_factory=list)
    suggested_actions: List[str] = field(default_factory=list)
    total_records_searched: int = 0


RAG_SYSTEM_PROMPT = """You are the ONGC eRTMAC Senior Drilling Intelligence RAG Assistant.
Your mission is to provide accurate, grounded technical advice to drillers and RTOC engineers based strictly on retrieved offset-well completion reports and incident records.

STRICT GROUNDING RULES:
1. Answer strictly based on the retrieved context records provided below.
2. For every incident or technical recommendation, explicitly cite the Well ID, Document Name, Page Number, and Depth.
3. If the context does not contain the answer, state clearly: "No matching historical records found in the current offset well database." Do not invent facts.
4. Provide structured output:
   - Summary of Historical Offset Occurrence (Well ID, Depth, Formation)
   - Observed Symptoms & Root Cause
   - Remediation Action Taken in Offset Well
   - Recommended Mitigation Protocol for Current Drilling Operations
"""


class RAGService:
    def __init__(self, db_path: str = "nwis.db"):
        self.db_path = db_path
        self.vector_store = VectorStore()
        self.indexed_count = 0
        self.reload_index()

    def reload_index(self) -> int:
        """Reloads and indexes all events from the SQLite database."""
        if os.path.exists(self.db_path):
            self.indexed_count = self.vector_store.load_from_db(self.db_path)
        return self.indexed_count

    def query(self, question: str, top_k: int = 3) -> RAGResponse:
        """Executes full RAG pipeline: question -> vector search -> LLM synthesis -> citations."""
        if self.indexed_count == 0:
            self.reload_index()

        search_results = self.vector_store.search(question, top_k=top_k)

        citations: List[Citation] = []
        for res in search_results:
            citations.append(Citation(
                well_id=res.well_id,
                source_doc=res.source_doc,
                source_page=res.source_page,
                depth_m=res.depth_m,
                formation=res.formation,
                event_type=res.event_type,
                source_snippet=res.source_snippet,
                similarity_score=res.similarity_score
            ))

        # Check if we have an Anthropic or Gemini API key
        anthropic_key = os.getenv("ANTHROPIC_API_KEY")
        gemini_key = os.getenv("GEMINI_API_KEY")

        if anthropic_key and len(anthropic_key.strip()) > 10:
            answer = self._synthesize_anthropic(question, search_results, anthropic_key)
        elif gemini_key and len(gemini_key.strip()) > 10:
            answer = self._synthesize_gemini(question, search_results, gemini_key)
        else:
            answer = self._synthesize_offline_grounded(question, search_results)

        # Extract suggested actions from search results
        suggested_actions = []
        for res in search_results:
            if res.action_taken and res.action_taken not in suggested_actions:
                suggested_actions.append(f"[{res.well_id} @ {res.depth_m or 'N/A'}m] {res.action_taken}")

        return RAGResponse(
            query=question,
            answer=answer,
            citations=citations,
            suggested_actions=suggested_actions,
            total_records_searched=self.indexed_count
        )

    def _format_context(self, search_results: List[SearchResult]) -> str:
        """Formats search results into structured LLM context blocks."""
        if not search_results:
            return "No relevant offset well records found."

        blocks = []
        for idx, res in enumerate(search_results, 1):
            block = (
                f"### RECORD {idx} (Similarity: {res.similarity_score * 100:.0f}%)\n"
                f"- Well ID: {res.well_id}\n"
                f"- Source Document: {res.source_doc} (Page {res.source_page or 'N/A'})\n"
                f"- Depth: {res.depth_m or 'N/A'} m MD\n"
                f"- Formation: {res.formation or 'N/A'}\n"
                f"- Event Type: {res.event_type}\n"
                f"- Description: {res.description}\n"
                f"- Symptom: {res.symptom or 'None recorded'}\n"
                f"- Action Taken / Remediation: {res.action_taken or 'None recorded'}\n"
                f"- Verbatim Source Snippet: \"{res.source_snippet or ''}\"\n"
            )
            blocks.append(block)

        return "\n".join(blocks)

    def _synthesize_anthropic(self, question: str, results: List[SearchResult], api_key: str) -> str:
        """Synthesizes answer using Anthropic Claude API."""
        try:
            import anthropic
            client = anthropic.Anthropic(api_key=api_key)
            context_text = self._format_context(results)

            response = client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=2048,
                system=RAG_SYSTEM_PROMPT,
                messages=[
                    {
                        "role": "user",
                        "content": f"Drilling Engineer Query: {question}\n\nRetrieved Offset Well Knowledge:\n{context_text}"
                    }
                ]
            )
            return response.content[0].text
        except Exception as e:
            return self._synthesize_offline_grounded(question, results) + f"\n\n*(Note: Cloud API fallback triggered: {str(e)})*"

    def _synthesize_gemini(self, question: str, results: List[SearchResult], api_key: str) -> str:
        """Synthesizes answer using Google Gemini REST API."""
        try:
            import urllib.request
            import json

            context_text = self._format_context(results)
            prompt = f"{RAG_SYSTEM_PROMPT}\n\nDrilling Engineer Query: {question}\n\nRetrieved Offset Well Knowledge:\n{context_text}"

            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
            payload = json.dumps({
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0.2, "maxOutputTokens": 2048}
            }).encode('utf-8')

            req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=12) as response:
                res_data = json.loads(response.read().decode('utf-8'))
                return res_data["candidates"][0]["content"]["parts"][0]["text"]
        except Exception as e:
            return self._synthesize_offline_grounded(question, results) + f"\n\n*(Note: Gemini fallback triggered: {str(e)})*"

    def _synthesize_offline_grounded(self, question: str, results: List[SearchResult]) -> str:
        """Deterministic grounded synthesis with strict source traceability when offline."""
        if not results:
            return (
                "**No Historical Matches Found**\n\n"
                f"No offset drilling events in the database matched the query: *\"{question}\"*."
            )

        top_match = results[0]
        output = [
            f"### 🎯 Grounded Offset Intelligence Briefing\n",
            f"**Query**: *\"{question}\"*\n",
            f"**Top Matched Offset Well**: `{top_match.well_id}` (Relevance: **{top_match.similarity_score * 100:.0f}%**)",
            f"- **Location & Depth**: {top_match.depth_m or 'N/A'}m MD in **{top_match.formation or 'Unspecified Formation'}**",
            f"- **Primary Incident**: {top_match.description}",
            f"- **Observed Symptoms**: {top_match.symptom or 'None recorded'}",
            f"- **Remediation Executed**: {top_match.action_taken or 'Routine procedures'}\n",
            f"**📑 Source Audit Trail**:",
            f"- Document: `{top_match.source_doc}` (Page {top_match.source_page or 'N/A'})",
            f"- Verbatim Evidence: *\"{top_match.source_snippet or 'N/A'}\"*\n",
            f"**💡 Recommended Mitigation for Current Well**:",
            f"1. Approach depth `{top_match.depth_m or 'N/A'}m` with controlled ROP (< 15 m/hr).",
            f"2. {top_match.action_taken or 'Monitor delta flow and standpipe pressure continuously.'}",
            f"3. Stage necessary contingency pills (LCM / Pipe Release) on rig floor prior to drilling into target formation."
        ]

        if len(results) > 1:
            output.append("\n**Additional Supporting Offset Records**:")
            for extra in results[1:]:
                output.append(f"- **{extra.well_id}** (@ {extra.depth_m or 'N/A'}m): *{extra.description}* [Doc: `{extra.source_doc}`, P.{extra.source_page or '?'}]")

        return "\n".join(output)
