from app.state import ClaimState
from app.llm import call_llm_json


def itemized_bill_agent_node(state: ClaimState) -> ClaimState:
    pages = state["pages"]
    indices = state["page_classes"].get("itemized_bill", [])

    if not indices:
        return {"bill_data": None}

    text_block = "\n\n".join(
        f"--- PAGE {i} ---\n{pages[i]}" for i in sorted(set(indices))
    )

    prompt = f"""You are an itemized medical bill extraction agent.

Extract all billed items from the document text below. For each item, extract:
- description
- quantity (if present, else null)
- unit_price (if present, else null)
- amount (the line total for that item, as a plain number)

Document text:
{text_block}

Return ONLY a JSON object in this format:
{{
  "items": [
    {{"description": "...", "quantity": null, "unit_price": null, "amount": 0.0}}
  ]
}}

Do not include a total_amount field - it will be computed separately.
Every numeric value must be a plain number (e.g. 1234.56), never an expression
or formula (e.g. do NOT write 100.0 + 50.0).
"""
    result = call_llm_json(prompt)

    items = result.get("items", []) or []
    total_amount = 0.0
    for item in items:
        amount = item.get("amount")
        if isinstance(amount, (int, float)):
            total_amount += amount

    return {"bill_data": {"items": items, "total_amount": round(total_amount, 2)}}