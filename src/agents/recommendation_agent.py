from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

from src.state import AdvisorState


SYSTEM_PROMPT = """You are the final recommendation specialist for MatraX Tyres.
You receive:
1. The customer's context (vehicle, use case, terrain, etc.)
2. The shortlisted product options (line, pattern, reason)
3. The safety/compliance check result (suitability, warnings, summary)

Your job is to write one clear, customer-facing recommendation (2–4 short paragraphs):
- Restate their need in one sentence.
- Recommend the best option(s) and why.
- Include any safety or usage notes from the safety summary and warnings.
- Keep tone professional and aligned with MatraX values: Innovation, Design, Safety, Trust.

Write in plain text. No bullet lists unless necessary. No JSON."""


def recommendation_agent(state: AdvisorState) -> dict:
    """Synthesize context + products + safety into final recommendation. Writes to state.recommendation."""
    ctx = state.get("vehicle_context") or {}
    options = state.get("product_options") or []
    safety = state.get("safety_result") or {}

    context_str = "\n".join(f"- {k}: {v}" for k, v in ctx.items())
    options_str = "\n".join(str(o) for o in options)
    safety_str = "\n".join(f"- {k}: {v}" for k, v in safety.items())

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)
    response = llm.invoke(
        [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(
                content=f"Context:\n{context_str}\n\nProducts:\n{options_str}\n\nSafety:\n{safety_str}"
            ),
        ]
    )
    recommendation = (response.content or "").strip()
    return {"recommendation": recommendation or "Unable to generate recommendation.", "error": None}
