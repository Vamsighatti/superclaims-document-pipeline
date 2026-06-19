from app.state import ClaimState
from app.llm import call_llm_json


def id_agent_node(state: ClaimState) -> ClaimState:
    pages = state["pages"]
    indices = state["page_classes"].get("identity_document", []) + \
              state["page_classes"].get("claim_forms", [])

    if not indices:
        return {"id_data": None}

    text_block = "\n\n".join(
        f"--- PAGE {i} ---\n{pages[i]}" for i in sorted(set(indices))
    )

    prompt = f"""You are an identity/claim information extraction agent.

Extract the following fields from the document text below (use null if not found):
- patient_name
- date_of_birth
- id_number
- policy_number
- contact_number
- email
- address

Document text:
{text_block}

Return ONLY a JSON object with these fields.
"""
    result = call_llm_json(prompt)
    return {"id_data": result}
