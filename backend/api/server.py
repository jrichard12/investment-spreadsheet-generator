import os
import tempfile


from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from starlette.background import BackgroundTasks
from mangum import Mangum

from engine.engine import create_report_from_inputs
from file_generation.excel_generator import generate_investment_report


app = FastAPI(title="Investment Report API")

# Allow local dev from Vite default port
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Fallback realtor info so the block always renders even if the frontend
# doesn't supply contact details yet.
DEFAULT_REALTOR_INFO = {
    "name": "Brent Dietrich",
    "company": "Initia Real Estate",
    "phone": "(519) 331-0474",
    "email": "brentdietrich.initia@gmail.com",
    # "photo_path": "path/to/headshot.jpg",  # Defaulting to Brent's photo for now
}


def _transform_payload(payload: dict) -> dict:
    """Map frontend payload to engine input format."""
    rental_units = payload.get("rental_units", [])
    expenses_list = payload.get("expenses", [])

    units = {}
    for idx, unit in enumerate(rental_units, start=1):
        name = unit.get("name") or f"Unit {idx}"
        units[name] = {
            "monthly_rent": float(unit.get("monthly_rent") or 0),
            "vacancy_rate": float(unit.get("vacancy_rate") or 0),
            "months_occupied": int(unit.get("months_occupied") or 12),
        }

    expenses = {}
    for exp in expenses_list:
        if not exp.get("name"):
            continue
        expenses[exp["name"]] = float(exp.get("amount") or 0)

    return {
        "purchase_price": float(payload.get("purchase_price") or 0),
        "down_payment": float(payload.get("down_payment_rate") or 0),
        "interest_rate": float(payload.get("annual_interest_rate") or 0),
        "amortization_period": int(payload.get("amortization_years") or 0),
        "renovation_costs": float(payload.get("renovation_costs") or 0),
        "expenses": expenses,
        "rental_potential": {"units": units},
    }


@app.post("/api/report")
async def generate_report(payload: dict, background_tasks: BackgroundTasks):
    try:
        engine_inputs = _transform_payload(payload)
        realtor_info = payload.get("realtor_info") or DEFAULT_REALTOR_INFO
        report = create_report_from_inputs(engine_inputs, realtor_info=realtor_info)

        # Write to a temp file and stream back
        with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as tmp:
            output_path = tmp.name
        generate_investment_report(report=report, output_path=output_path)

        filename = payload.get("filename") or "investment_report.xlsx"
        background_tasks.add_task(os.remove, output_path)

        return FileResponse(
            output_path,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            filename=filename,
            background=background_tasks,
        )
    except Exception as exc:  
        raise HTTPException(status_code=500, detail=str(exc))

handler = Mangum(app)
