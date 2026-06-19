from typing import TypedDict, Optional


class ClaimState(TypedDict, total=False):
    claim_id: str
    pages: list[str]                       # raw text per page
    page_classes: dict[str, list[int]]     # doc_type -> list of page indices
    id_data: Optional[dict]
    discharge_data: Optional[dict]
    bill_data: Optional[dict]
    final_result: dict
