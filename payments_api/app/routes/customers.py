from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse

router = APIRouter()


def get_service(request: Request):
    return request.app.state.service


@router.post("/customers", status_code=201)
async def create_customer(request: Request, service=Depends(get_service)):
    try:
        body = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"error": "Invalid request body"})

    name = body.get("name")
    email = body.get("email")

    if not name:
        return JSONResponse(status_code=400, content={"error": "name is required"})
    if not email:
        return JSONResponse(status_code=400, content={"error": "email is required"})

    try:
        customer = service.create_customer(name, email)
        return JSONResponse(status_code=201, content=customer)
    except ValueError as e:
        msg = str(e)
        if "already exists" in msg:
            return JSONResponse(status_code=409, content={"error": msg})
        return JSONResponse(status_code=400, content={"error": msg})
    except Exception:
        return JSONResponse(status_code=500, content={"error": "Something went wrong"})


@router.get("/customers/{id}")
async def get_customer(id: str, service=Depends(get_service)):
    try:
        customer = service.get_customer(id)
        return JSONResponse(status_code=200, content=customer)
    except ValueError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})
    except Exception:
        return JSONResponse(status_code=500, content={"error": "Something went wrong"})


@router.get("/customers/{id}/payments")
async def get_customer_payments(id: str, service=Depends(get_service)):
    try:
        payments = service.get_payments_for_customer(id)
        return JSONResponse(status_code=200, content=payments)
    except ValueError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})
    except Exception:
        return JSONResponse(status_code=500, content={"error": "Something went wrong"})
