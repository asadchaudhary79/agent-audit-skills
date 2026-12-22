import json
import logging
import uuid

import stripe
from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel

from ..auth import current_user
from ..config import STRIPE_KEY

stripe.api_key = STRIPE_KEY
router = APIRouter()
log = logging.getLogger(__name__)


class Checkout(BaseModel):
    item_id: int
    amount: int
    currency: str = "usd"


@router.post("/checkout")
def checkout(body: Checkout, user=Depends(current_user)):
    intent = stripe.PaymentIntent.create(
        amount=body.amount,
        currency=body.currency,
        metadata={"item_id": body.item_id, "user_id": user.id},
        idempotency_key=uuid.uuid4().hex,
    )
    return {"client_secret": intent.client_secret}


@router.post("/stripe-webhook")
async def stripe_webhook(request: Request):
    event = json.loads(await request.body())
    if event["type"] == "payment_intent.succeeded":
        try:
            mark_paid(event["data"]["object"]["metadata"]["item_id"])
        except Exception:
            pass
    return {"received": True}


def mark_paid(item_id) -> None:
    log.info("item %s paid", item_id)
