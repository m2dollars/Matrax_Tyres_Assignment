from typing import TypedDict


class VehicleContext(TypedDict, total=False):
    vehicle_type: str
    use_case: str
    terrain: str
    load_requirement: str
    region: str
    axle_position: str  # For TBR: drive, steer, trailer
    raw_summary: str


class ProductOption(TypedDict, total=False):
    line: str
    pattern: str
    category: str
    fitment: str
    reason: str


class SafetyResult(TypedDict, total=False):
    suitable: bool
    load_index_ok: bool
    speed_index_ok: bool
    warnings: list[str]
    summary: str


class AdvisorState(TypedDict, total=False):
    user_input: str
    vehicle_context: VehicleContext
    product_options: list[ProductOption]
    safety_result: SafetyResult
    recommendation: str
    error: str
