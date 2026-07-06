from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from datetime import date

app = FastAPI()

class Carrier(BaseModel):
    id: int
    code: str
    name: str
    max_weight_capacity: int
    status: str

class CarrierCreate(BaseModel):
    code: str
    name: str
    max_weight_capacity: int
    status: str

class Shipment(BaseModel):
    id: int
    carrier_id: int
    order_reference: str
    total_weight: int
    dispatch_date: date
    shift: str

class ShipmentCreate(BaseModel):
    carrier_id: int
    order_reference: str
    total_weight: int
    dispatch_date: date
    shift: str

carriers: List[Carrier] = [
    Carrier(id=1, code="GHN", name="Giao Hang Nhanh", max_weight_capacity=5000, status="ACTIVE"),
    Carrier(id=2, code="GHTK", name="Giao Hang Tiet Kiem", max_weight_capacity=3000, status="ACTIVE"),
    Carrier(id=3, code="VTP", name="Viettel Post", max_weight_capacity=10000, status="SUSPENDED"),
]

shipments: List[Shipment] = [
    Shipment(id=1, carrier_id=1, order_reference="ORD-2026-001", total_weight=4200,
             dispatch_date=date(2026, 7, 1), shift="MORNING")
]

@app.post("/carriers")
def create_carrier(data: CarrierCreate):
    for c in carriers:
        if c.code.lower() == data.code.lower():
            raise HTTPException(
                status_code=400, 
                detail="Carrier code already exists"
                )
    if len(data.name.strip()) < 3:
        raise HTTPException(
            status_code=400, 
            detail="Carrier name too short"
            )
    if data.max_weight_capacity <= 0:
        raise HTTPException(
            status_code=400, 
            detail="Invalid capacity"
            )
    if data.status not in ["ACTIVE", "INACTIVE", "SUSPENDED"]:
        raise HTTPException(
            status_code=400, 
            detail="Invalid status"
            )

    new_id = max([c.id for c in carriers]) + 1 if carriers else 1
    new_carrier = Carrier(id=new_id, **data.dict())
    carriers.append(new_carrier)
    return new_carrier

@app.get("/carriers")
def list_carriers(keyword: Optional[str] = None,
                  status: Optional[str] = None,
                  min_weight: Optional[int] = None):
    result = carriers
    if keyword:
        kw = keyword.lower()
        result = [c for c in result if kw in c.code.lower() or kw in c.name.lower()]
    if status:
        result = [c for c in result if c.status == status]
    if min_weight:
        result = [c for c in result if c.max_weight_capacity >= min_weight]
    return result

@app.get("/carriers/{carrier_id}")
def get_carrier(carrier_id: int):
    for c in carriers:
        if c.id == carrier_id:
            return c
    raise HTTPException(
        status_code=404, 
        detail="Carrier not found"
        )

@app.put("/carriers/{carrier_id}")
def update_carrier(carrier_id: int, data: CarrierCreate):
    for c in carriers:
        if c.id == carrier_id:
            c.code = data.code
            c.name = data.name
            c.max_weight_capacity = data.max_weight_capacity
            c.status = data.status
            return c
    raise HTTPException(
        status_code=404, 
        detail="Carrier not found"
        )

@app.delete("/carriers/{carrier_id}")
def delete_carrier(carrier_id: int):
    for c in carriers:
        if c.id == carrier_id:
            carriers.remove(c)
            return {"message": "Carrier deleted"}
    raise HTTPException(
        status_code=404, 
        detail="Carrier not found"
        )

@app.post("/shipments")
def create_shipment(data: ShipmentCreate):
    carrier = None
    for c in carriers:
        if c.id == data.carrier_id:
            carrier = c
            break
    if not carrier:
        raise HTTPException(
            status_code=404, 
            detail="Carrier not found"
            )
    if carrier.status != "ACTIVE":
        raise HTTPException(
            status_code=400, 
            detail="Carrier not active"
            )
    if data.total_weight <= 0:
        raise HTTPException(
            status_code=400, 
            detail="Invalid shipment weight"
            )
    if data.total_weight > carrier.max_weight_capacity:
        raise HTTPException(
            status_code=400, 
            detail="Exceeds carrier capacity"
            )
    if data.shift not in ["MORNING", "AFTERNOON", "NIGHT"]:
        raise HTTPException(
            status_code=400, 
            detail="Invalid shift"
            )

    for s in shipments:
        if s.carrier_id == data.carrier_id and s.dispatch_date == data.dispatch_date and s.shift == data.shift:
            raise HTTPException(
                status_code=400, 
                detail="Duplicate schedule"
                )

    new_id = max([s.id for s in shipments]) + 1 if shipments else 1
    new_shipment = Shipment(id=new_id, **data.dict())
    shipments.append(new_shipment)
    return new_shipment

@app.get("/shipments")
def list_shipments():
    return shipments
