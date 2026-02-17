import json
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

from src.state import AdvisorState, VehicleContext


SYSTEM_PROMPT = """You are the context specialist for a tyre recommendation system.
Your job is to extract structured information from the user's free-text input about their vehicle and usage.

Extract and return a JSON object with these fields (use null if unknown):
- vehicle_type: e.g. "passenger car", "SUV", "light truck", "heavy truck", "bus"
- use_case: e.g. "daily commute", "long haul", "regional delivery", "off-road", "mixed"
- terrain: e.g. "highway", "city", "mixed", "off-road"
- load_requirement: e.g. "normal", "heavy", "commercial"
- region: e.g. "Europe", "Africa", "Middle East" or null
- axle_position: only for trucks/buses — "steer", "drive", "trailer", or null for passenger
- raw_summary: one short paragraph summarizing the customer need

Reply with ONLY valid JSON, no markdown or extra text."""


def context_agent(state: AdvisorState) -> dict:
    """Parse user input into structured vehicle context. Writes to state.vehicle_context."""
    user_input = state.get("user_input") or ""
    if not user_input.strip():
        return {"vehicle_context": {"raw_summary": "No input provided."}, "error": "Missing user_input"}

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    response = llm.invoke(
        [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=f"User request:\n{user_input}"),
        ]
    )
    text = response.content.strip()
    # Strip markdown code block if present
    if text.startswith("```"):
        text = text.split("\n", 1)[-1].rsplit("```", 1)[0].strip()
    try:
        data = json.loads(text)
        context: VehicleContext = {k: v for k, v in data.items() if v is not None}
        return {"vehicle_context": context, "error": None}
    except json.JSONDecodeError:
        return {
            "vehicle_context": {"raw_summary": text or "Could not parse context."},
            "error": "Context agent could not produce valid JSON",
        }
