from app.state import ClaimState


def aggregator_node(state: ClaimState) -> ClaimState:
    final_result = {
        "claim_id": state["claim_id"],
        "page_classification": state["page_classes"],
        "identity_information": state.get("id_data"),
        "discharge_summary": state.get("discharge_data"),
        "itemized_bill": state.get("bill_data"),
    }
    return {"final_result": final_result}
