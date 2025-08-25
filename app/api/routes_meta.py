from fastapi import APIRouter, HTTPException
from app.services.jagriti_client import get_jagriti_client

router = APIRouter()

@router.get("/states")
async def list_states():
    client = get_jagriti_client()
    states = await client.get_states()
    if not states:
        # In live mode, this often means selectors changed
        return []
    return states

@router.get("/commissions/{state_id}")
async def list_commissions(state_id: int):
    client = get_jagriti_client()
    comms = await client.get_commissions(state_id)
    return comms
