#!/usr/bin/env python3
import os
import sys
from dotenv import load_dotenv

load_dotenv()

def main():
    if not os.getenv("OPENAI_API_KEY"):
        print("Error: OPENAI_API_KEY not set. Copy .env.example to .env and add your key.", file=sys.stderr)
        sys.exit(1)

    from src.graph import create_graph, run_advisor

    user_input = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else (
        "I need tyres for my SUV, mainly highway and some light off-road in Europe."
    )
    print("Input:", user_input)
    print("-" * 60)

    state = run_advisor(user_input)
    rec = state.get("recommendation") or ""
    if rec:
        print("Recommendation:\n")
        print(rec)
    else:
        print("No recommendation generated.")
        if state.get("error"):
            print("Error:", state["error"])
    print("-" * 60)
    if state.get("product_options"):
        print("Shortlisted options:", state["product_options"])


if __name__ == "__main__":
    main()
