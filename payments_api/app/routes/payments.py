from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse

router = APIRouter()


def get_service(request: Request):
    return request.app.state.service


@router.post("/payments", status_code=201)
async def create_payment(request: Request, service=Depends(get_service)):
    try:
        body = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"error": "Invalid request body"})

    customer_id = body.get("customerId")
    amount = body.get("amount")
    currency = body.get("currency")

    if amount is None:
        return JSONResponse(status_code=400, content={"error": "amount is required"})
    if not currency:
        return JSONResponse(status_code=400, content={"error": "currency is required"})
    if not customer_id:
        return JSONResponse(status_code=400, content={"error": "customerId is required"})

    try:
        payment = service.create_payment(customer_id, amount, currency)
        return JSONResponse(status_code=201, content=payment)
    except ValueError as e:
        return JSONResponse(status_code=400, content={"error": str(e)})
    except Exception:
        return JSONResponse(status_code=500, content={"error": "Something went wrong"})


@router.get("/payments")
async def list_payments(request: Request, service=Depends(get_service)):
    try:
        payments = service.get_all_payments()
        return JSONResponse(status_code=200, content=payments)
    except Exception:
        return JSONResponse(status_code=500, content={"error": "Something went wrong"})


@router.get("/payments/{id}")
async def get_payment(id: str, service=Depends(get_service)):
    try:
        payment = service.get_payment(id)
        return JSONResponse(status_code=200, content=payment)
    except ValueError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})
    except Exception:
        return JSONResponse(status_code=500, content={"error": "Something went wrong"})


@router.post("/payments/{id}/capture")
async def capture_payment(id: str, service=Depends(get_service)):
    try:
        payment = service.capture(id)
        return JSONResponse(status_code=200, content=payment)
    except ValueError as e:
        msg = str(e)
        if "not found" in msg.lower():
            return JSONResponse(status_code=404, content={"error": msg})
        return JSONResponse(status_code=409, content={"error": msg})
    except Exception:
        return JSONResponse(status_code=500, content={"error": "Something went wrong"})


@router.post("/payments/{id}/fail")
async def fail_payment(id: str, service=Depends(get_service)):
    try:
        payment = service.fail(id)
        return JSONResponse(status_code=200, content=payment)
    except ValueError as e:
        msg = str(e)
        if "not found" in msg.lower():
            return JSONResponse(status_code=404, content={"error": msg})
        return JSONResponse(status_code=409, content={"error": msg})
    except Exception:
        return JSONResponse(status_code=500, content={"error": "Something went wrong"})
