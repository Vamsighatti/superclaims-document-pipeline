from app.state import ClaimState
from app.llm import call_llm_json

DOC_TYPES = [
    "claim_forms",
    "cheque_or_bank_details",
    "identity_document",
    "itemized_bill",
    "discharge_summary",
    "prescription",
    "investigation_report",
    "cash_receipt",
    "other",
]


def build_segregator_prompt(pages: list[str]) -> str:
    pages_block = ""
    for i, text in enumerate(pages):
        snippet = text[:1500]  # cap per-page text to keep prompt manageable
        pages_block += f"\n--- PAGE {i} ---\n{snippet}\n"

    prompt = f"""You are a document segregation agent for medical insurance claims.

You will be given the text content of each page of a multi-page PDF.
Classify EACH page into exactly ONE of these document types:
{", ".join(DOC_TYPES)}

Definitions:
- claim_forms: insurance claim form filled by patient/provider
- cheque_or_bank_details: cheque images, bank account details
- identity_document: government ID, driver's license, passport, etc.
- itemized_bill: hospital bill listing individual charges/items with costs
- discharge_summary: hospital discharge summary with diagnosis, admit/discharge dates
- prescription: doctor's prescription for medicines
- investigation_report: lab/diagnostic test reports (X-ray, blood test, etc.)
- cash_receipt: payment receipts
- other: anything that doesn't fit above

Pages:
{pages_block}

Return ONLY a JSON object mapping each document type to a list of page indices (0-based)
that belong to it. Every page index from 0 to {len(pages) - 1} must appear in exactly
one list. If a category has no pages, use an empty list.

Example format:
{{
  "claim_forms": [0],
  "cheque_or_bank_details": [1],
  "identity_document": [2],
  "itemized_bill": [],
  "discharge_summary": [3, 4],
  "prescription": [],
  "investigation_report": [],
  "cash_receipt": [],
  "other": []
}}

Return only the JSON object, no other text.
"""
    return prompt


def segregator_node(state: ClaimState) -> ClaimState:
    pages = state["pages"]
    prompt = build_segregator_prompt(pages)
    result = call_llm_json(prompt)

    # Ensure all doc types are present
    page_classes = {}
    for dt in DOC_TYPES:
        page_classes[dt] = result.get(dt, []) or []

    return {"page_classes": page_classes}
