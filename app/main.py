from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from app.pdf_utils import extract_pages_text
from app.graph import claim_graph

app = FastAPI(title="Claim Processing Pipeline")


@app.post("/api/process")
async def process_claim(claim_id: str = Form(...), file: UploadFile = File(...)):
    try:
        pdf_bytes = await file.read()
        pages = extract_pages_text(pdf_bytes)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception as error:
        raise HTTPException(status_code=500, detail=f"Processing failed: {error}")

    initial_state = {
        "claim_id": claim_id,
        "pages": pages,
    }

    try:
        result_state = claim_graph.invoke(initial_state)
    except ValueError as error:
        # e.g. an agent's LLM response couldn't be parsed as JSON
        raise HTTPException(status_code=502, detail=f"LLM extraction failed: {error}")
    except Exception as error:
        raise HTTPException(status_code=500, detail=f"Claim processing failed: {error}")

    return result_state["final_result"]


@app.get("/")
async def root():
    return {"status": "ok", "message": "Claim Processing Pipeline is running"}