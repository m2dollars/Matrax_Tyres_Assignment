# MatraX Tyre Advisor — Multi-Agent Recommendation System

A small **multi-agent system** built with **LangGraph** that demonstrates agents **collaborating** to solve a real-world problem: **recommending the right MatraX tyres** for a customer's vehicle and use case.

---

## The Problem

Customers (or dealers) often describe their need in free text: *"I need tyres for my SUV, mainly highway and some light off-road in Europe."* Turning that into a **specific, safe, and well-explained recommendation** (PCR vs TBR, which pattern, any caveats) requires:

1. **Understanding** vehicle type, usage, terrain, and (for trucks) axle position.
2. **Matching** against the real product range (MatraX PCR, TBR, Matoro).
3. **Checking** suitability and safety (load/speed index, axle fitment).
4. **Explaining** the recommendation clearly and in line with the brand (Innovation, Design, Safety, Trust).

Doing this in one monolithic prompt is possible but brittle and hard to improve. Splitting it into **specialist agents** that collaborate over shared state makes the pipeline clear, testable, and easy to extend.

---

## Why Multi-Agent?

- **Separation of concerns**: Context extraction, product knowledge, safety, and final copy are different skills; each agent has one job.
- **Clear handoffs**: State flows in one direction (context → product → safety → recommendation), so debugging and iteration are straightforward.
- **Agent interaction**: The Product agent depends on the Context agent's output; Safety depends on both Context and Product; Recommendation synthesizes all three. That's real collaboration, not a single agent calling tools.
- **Alignment with the assignment**: The focus is on *thinking, architecture, and agent interaction* — this design makes those visible in the code and in the README.

---

## Project Structure

```
matrax-tyre-advisor/
├── README.md
├── requirements.txt
├── .env.example
├── run.py                 # CLI entry point
└── src/
    ├── state.py           # AdvisorState and sub-types
    ├── graph.py           # LangGraph definition and run_advisor()
    ├── knowledge.py       # MatraX product reference (for Product agent)
    └── agents/
        ├── context_agent.py
        ├── product_agent.py
        ├── safety_agent.py
        └── recommendation_agent.py
```

---

## How to Run

1. **Clone and install**
   ```bash
   cd matrax-tyre-advisor
   pip install -r requirements.txt
   ```

2. **Set your OpenAI API key**
   ```bash
   cp .env.example .env
   # Edit .env and set OPENAI_API_KEY=sk-...
   ```

3. **Run with a sample query**
   ```bash
   python run.py "I need tyres for my SUV, mainly highway and light off-road in Europe"
   ```
   Or run with no args to use the default example:
   ```bash
   python run.py
   ```

4. **Output**  
   The script prints the **final recommendation** and, for transparency, the **shortlisted product options** from the Product agent.

---

## Tech Stack

- **LangGraph** — graph orchestration and state flow
- **LangChain (OpenAI)** — LLM calls for each agent
- **Python 3.10+** — TypedDict for state

No UI; the assignment is about **thinking, architecture, and agent interaction**, not size or polish.

---

## Design Notes

- **Product knowledge** is in `src/knowledge.py` as a short reference (PCR/TBR/Matoro, patterns, use cases). The Product agent receives this as context and returns structured options; it could later be replaced by a RAG index over a full catalog.
- **Safety agent** does not look up real load/speed tables; it reasons from context and shortlist. A production version could call external APIs or tables.
- **Error handling**: If an agent fails to parse LLM output (e.g. invalid JSON), the pipeline still continues with fallback values so the flow and collaboration remain visible.

---

## License

MIT.
