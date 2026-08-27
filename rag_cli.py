"""
Stage 2: Interactive RAG CLI Query Tool for NWIS
Allows petroleum engineers to ask natural-language drilling questions and receive
grounded answers with citations from the offset-well vector knowledge base.
"""
import sys
import argparse
from rag_service import RAGService


def print_response(response):
    print("\n" + "=" * 75)
    print(f"🤖 NWIS RAG DRILLING INTELLIGENCE RESPONSE")
    print("=" * 75)
    print(f"Query: {response.query}")
    print(f"Total Database Records Searched: {response.total_records_searched}")
    print("-" * 75)
    print(response.answer)
    print("-" * 75)
    print("📑 GROUNDED CITATIONS & EVIDENCE AUDIT:")
    if not response.citations:
        print("  (No citations found)")
    else:
        for idx, cit in enumerate(response.citations, 1):
            print(f"  [{idx}] Well: {cit.well_id} | Depth: {cit.depth_m or 'N/A'}m | Match: {cit.similarity_score * 100:.0f}%")
            print(f"      Doc: {cit.source_doc} (Page {cit.source_page or 'N/A'})")
            if cit.source_snippet:
                print(f"      Snippet: \"{cit.source_snippet}\"")
    print("=" * 75 + "\n")


def main():
    parser = argparse.ArgumentParser(description="NWIS Stage 2: RAG Natural Language Query Tool")
    parser.add_argument("query", nargs="?", help="Drilling question in plain English")
    parser.add_argument("--db", default="nwis.db", help="Path to SQLite database (default: nwis.db)")
    parser.add_argument("--top-k", type=int, default=3, help="Number of offset records to retrieve (default: 3)")
    parser.add_argument("-i", "--interactive", action="store_true", help="Launch interactive REPL mode")
    args = parser.parse_args()

    rag = RAGService(db_path=args.db)

    if args.interactive or not args.query:
        print("=" * 75)
        print("🎯 NWIS RAG COGNITIVE ASSISTANT — INTERACTIVE REPL")
        print(f"Indexed Database: {args.db} ({rag.indexed_count} event records)")
        print("Type your drilling question below (or 'exit' / 'quit' to close):")
        print("=" * 75)

        while True:
            try:
                user_input = input("\nDrilling Question ➜ ").strip()
                if not user_input:
                    continue
                if user_input.lower() in ["exit", "quit", "q"]:
                    print("Exiting NWIS RAG Assistant. Safe drilling!")
                    break
                response = rag.query(user_input, top_k=args.top_k)
                print_response(response)
            except (KeyboardInterrupt, EOFError):
                print("\nSession ended.")
                break
    else:
        response = rag.query(args.query, top_k=args.top_k)
        print_response(response)


if __name__ == "__main__":
    main()
