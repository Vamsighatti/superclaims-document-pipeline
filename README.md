# Claim Processing Pipeline

A FastAPI service that processes PDF medical insurance claims using a LangGraph
multi-agent workflow: a segregator agent classifies pages into document types,
and three specialized extraction agents pull structured data from their
assigned pages. An aggregator combines everything into a final JSON response.

## Workflow

```
START -> Segregator Agent (AI) -> ID Agent            \
                                -> Discharge Summary Agent -> Aggregator -> END
                                -> Itemized Bill Agent     /
```

1. **Segregator Agent** - Reads the text of every page in the uploaded PDF and
   classifies each page into one of 9 document types: `claim_forms`,
   `cheque_or_bank_details`, `identity_document`, `itemized_bill`,
   `discharge_summary`, `prescription`, `investigation_report`,
   `cash_receipt`, `other`.
2. **ID Agent** - Receives only the pages classified as `identity_document`
   and `claim_forms`, and extracts patient name, DOB, ID numbers, policy
   details, contact info.
3. **Discharge Summary Agent** - Receives only the pages classified as
   `discharge_summary` and extracts diagnosis, admission/discharge dates,
   physician details, hospital name.
4. **Itemized Bill Agent** - Receives only the pages classified as
   `itemized_bill`, extracts each line item with cost, and computes the total.
5. **Aggregator** - Combines the page classification map and all three agent
   outputs into a single JSON response.

If a document type has no pages, the corresponding agent returns `null`
without making an unnecessary LLM call.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# add your ANTHROPIC_API_KEY to .env
```

## Run

```bash
uvicorn app.main:app --reload
```

## API

### POST /api/process

**Form data:**
- `claim_id` (string) - identifier for the claim
- `file` (PDF) - the claim document

**Example:**

```bash
curl -X POST http://localhost:8000/api/process \
  -F "claim_id=CLM-2024-789456" \
  -F "file=@sample_claim.pdf"
```

**Example response:**

```json
{
  "claim_id": "CLM-2024-789456",
  "page_classification": {
    "claim_forms": [0],
    "cheque_or_bank_details": [1],
    "identity_document": [2],
    "itemized_bill": [5],
    "discharge_summary": [3, 4],
    "prescription": [],
    "investigation_report": [],
    "cash_receipt": [],
    "other": []
  },
  "identity_information": {
    "patient_name": "John Michael Smith",
    "date_of_birth": "March 15, 1985",
    "id_number": "ID-987-654-321",
    "policy_number": "POL-987654321",
    "contact_number": "+1-555-0123",
    "email": "john.smith@email.com",
    "address": "456 Oak Street, Apt 12B, Springfield, IL 62701"
  },
  "discharge_summary": {
    "patient_name": "John Michael Smith",
    "diagnosis": "...",
    "admission_date": "January 20, 2025",
    "discharge_date": "...",
    "attending_physician": "...",
    "hospital_name": "City Medical Center",
    "treatment_summary": "..."
  },
  "itemized_bill": {
    "items": [
      {"description": "...", "quantity": 1, "unit_price": 100.0, "amount": 100.0}
    ],
    "total_amount": 100.0
  }
}
```

## Tech Stack

- FastAPI
- LangGraph
- LangChain (Groq / Llama 3.3 70B as the LLM backend)
- PyMuPDF (PDF text extraction)

## Project Structure

```
app/
  main.py               FastAPI app and /api/process endpoint
  graph.py              LangGraph workflow definition
  state.py              Shared graph state schema
  pdf_utils.py          PDF -> per-page text extraction
  llm.py                LLM client + JSON-output helper
  agents/
    segregator.py       Classifies pages into 9 document types
    id_agent.py          Extracts identity/policy info
    discharge_agent.py   Extracts discharge summary info
    itemized_bill_agent.py  Extracts billed items + total
    aggregator.py        Combines all results into final JSON
```

## Notes / Possible Improvements

- Currently uses extracted text per page. For scanned/image-only PDFs, the
  segregator and extraction agents could be extended to use vision models on
  page images (rendered via PyMuPDF) instead of/in addition to text.
- The segregator classifies pages in a single LLM call for efficiency; for
  very large PDFs this could be batched across multiple calls.
