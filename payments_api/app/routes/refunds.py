from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse

router = APIRouter()


def get_service(request: Request):
    return request.app.state.service


@router.post("/refunds", status_code=201)
async def create_refund(request: Request, service=Depends(get_service)):
    try:
        body = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"error": "Invalid request body"})

    payment_id = body.get("paymentId")
    amount = body.get("amount")

    if not payment_id:
        return JSONResponse(status_code=400, content={"error": "paymentId is required"})
    if amount is None:
        return JSONResponse(status_code=400, content={"error": "amount is required"})

    try:
        refund = service.refund(payment_id, amount)
        return JSONResponse(status_code=201, content=refund)
    except ValueError as e:
        msg = str(e)
        if "not found" in msg.lower():
            return JSONResponse(status_code=404, content={"error": msg})
        if "exceeds" in msg.lower():
            return JSONResponse(status_code=422, content={"error": msg})
        return JSONResponse(status_code=400, content={"error": msg})
    except Exception:
        return JSONResponse(status_code=500, content={"error": "Something went wrong"})


@router.get("/refunds/{id}")
async def get_refund(id: str, service=Depends(get_service)):
    try:
        refund = service.get_refund(id)
        return JSONResponse(status_code=200, content=refund)
    except ValueError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})
    except Exception:
        return JSONResponse(status_code=500, content={"error": "Something went wrong"})
