import json
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

from src.state import AdvisorState, VehicleContext, ProductOption
from src.knowledge import MATRAX_PRODUCT_KNOWLEDGE


SYSTEM_PROMPT = """You are the product specialist for MatraX Tyres.
Given the customer's vehicle and usage context, recommend 1–3 specific MatraX tyre lines or patterns from the product knowledge below.
Return a JSON array of objects, each with: line, pattern, category, fitment, reason.
- line: e.g. "PCR", "TBR", "Matoro"
- pattern: specific pattern name(s) e.g. "Urcola+", "SI520", "Domec"
- category: e.g. "UHP", "SUV", "Long-haul"
- fitment: where it fits (e.g. "Passenger sedan", "Steer axle")
- reason: one sentence why this fits the customer

Use ONLY products mentioned in the product knowledge. Reply with ONLY the JSON array, no markdown or extra text."""


def product_agent(state: AdvisorState) -> dict:
    """Shortlist MatraX products from vehicle context. Writes to state.product_options."""
    ctx: VehicleContext = state.get("vehicle_context") or {}
    if not ctx:
        return {"product_options": [], "error": state.get("error") or "No context available."}

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    context_str = "\n".join(f"- {k}: {v}" for k, v in ctx.items())
    response = llm.invoke(
        [
            SystemMessage(content=SYSTEM_PROMPT + "\n\n" + MATRAX_PRODUCT_KNOWLEDGE),
            HumanMessage(content=f"Customer context:\n{context_str}"),
        ]
    )
    text = response.content.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[-1].rsplit("```", 1)[0].strip()
    try:
        arr = json.loads(text) if text.startswith("[") else json.loads("[" + text + "]")
        options: list[ProductOption] = [e for e in arr if isinstance(e, dict)]
        return {"product_options": options[:5], "error": None}
    except json.JSONDecodeError:
        return {"product_options": [], "error": "Product agent could not produce valid JSON"}

