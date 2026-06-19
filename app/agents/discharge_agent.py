from app.state import ClaimState
from app.llm import call_llm_json


def discharge_agent_node(state: ClaimState) -> ClaimState:
    pages = state["pages"]
    indices = state["page_classes"].get("discharge_summary", [])

    if not indices:
        return {"discharge_data": None}

    text_block = "\n\n".join(
        f"--- PAGE {i} ---\n{pages[i]}" for i in sorted(set(indices))
    )

    prompt = f"""You are a discharge summary extraction agent.

Extract the following fields from the document text below (use null if not found):
- patient_name
- diagnosis
- admission_date
- discharge_date
- attending_physician
- hospital_name
- treatment_summary

Document text:
{text_block}

Return ONLY a JSON object with these fields.
"""
    result = call_llm_json(prompt)
    return {"discharge_data": result}
