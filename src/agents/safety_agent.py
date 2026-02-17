import json
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

from src.state import AdvisorState, VehicleContext, ProductOption, SafetyResult


SYSTEM_PROMPT = """You are the safety and compliance specialist for tyre recommendations.
Given the customer context and the shortlisted product options, check:
1. Suitability (vehicle type, load, use case)
2. Load index and speed index appropriateness (assume standard if not specified)
3. For TBR: axle position match (steer/drive/trailer)

Return a JSON object:
- suitable: boolean (overall)
- load_index_ok: boolean
- speed_index_ok: boolean
- warnings: array of strings (any caveats)
- summary: one short paragraph for the customer

Reply with ONLY valid JSON, no markdown or extra text."""


def safety_agent(state: AdvisorState) -> dict:
    """Validate shortlist against safety/compliance. Writes to state.safety_result."""
    ctx: VehicleContext = state.get("vehicle_context") or {}
    options: list[ProductOption] = state.get("product_options") or []
    if not options:
        return {
            "safety_result": {
                "suitable": False,
                "load_index_ok": False,
                "speed_index_ok": False,
                "warnings": ["No products to validate."],
                "summary": "No product shortlist available.",
            },
            "error": state.get("error"),
        }

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    context_str = "\n".join(f"- {k}: {v}" for k, v in ctx.items())
    options_str = "\n".join(str(o) for o in options)
    response = llm.invoke(
        [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=f"Context:\n{context_str}\n\nShortlisted options:\n{options_str}"),
        ]
    )
    text = response.content.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[-1].rsplit("```", 1)[0].strip()
    try:
        data = json.loads(text)
        result: SafetyResult = {
            "suitable": data.get("suitable", True),
            "load_index_ok": data.get("load_index_ok", True),
            "speed_index_ok": data.get("speed_index_ok", True),
            "warnings": data.get("warnings") or [],
            "summary": data.get("summary") or "No summary.",
        }
        return {"safety_result": result, "error": None}
    except (json.JSONDecodeError, TypeError):
        return {
            "safety_result": {
                "suitable": True,
                "load_index_ok": True,
                "speed_index_ok": True,
                "warnings": [],
                "summary": "Manual verification recommended.",
            },
            "error": "Safety agent could not produce valid JSON",
        }
