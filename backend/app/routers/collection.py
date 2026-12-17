import httpx

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, Field
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Card, CollectionItem, User


router = APIRouter(
    prefix="/api/collection",
    tags=["Collection"],
)

TCGDEX_URL = "https://api.tcgdex.net/v2/en/cards"


# Validate the information submitted by the user
class AddCardRequest(BaseModel):
    card_id: str = Field(
        min_length=1,
        max_length=100,
        pattern=r"^[a-zA-Z0-9._-]+$",
    )
    quantity: int = Field(default=1, ge=1, le=2147483647, strict=True)
    psa_grade: int | None = Field(default=None, ge=1, le=10, strict=True)


# Validate changes to an existing collection entry
class UpdateCardRequest(BaseModel):
    quantity: int = Field(ge=1, le=2147483647, strict=True)
    psa_grade: int | None = Field(ge=1, le=10, strict=True)


# Retrieve card details from TCGdex
def fetch_card(card_id: str):
    try:
        response = httpx.get(
            f"{TCGDEX_URL}/{card_id}",
            timeout=10,
        )

        if response.status_code == 404:
            raise HTTPException(
                status_code=404,
                detail="Card not found",
            )

        response.raise_for_status()
        card = response.json()

        if card["id"] != card_id:
            raise HTTPException(
                status_code=502,
                detail="Unexpected card details",
            )

        return {
            "id": card["id"],
            "name": card["name"],
            "set_name": card["set"]["name"],
            "card_number": card["localId"],
            "image_url": (f"{card['image']}/high.webp" if card.get("image") else None),
        }

    except (httpx.HTTPError, ValueError, KeyError, TypeError):
        raise HTTPException(
            status_code=503,
            detail="Unable to retrieve card details",
        )


@router.post("")
def add_card(
    request: AddCardRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Only request card information if it is not already stored
    card = db.get(Card, request.card_id)

    if card is None:
        card_details = fetch_card(request.card_id)

        db.execute(
            insert(Card)
            .values(**card_details)
            .on_conflict_do_nothing(index_elements=["id"])
        )

    # Add the card to the authenticated user's collection
    statement = insert(CollectionItem).values(
        user_id=current_user.id,
        card_id=request.card_id,
        quantity=request.quantity,
        psa_grade=request.psa_grade,
    )

    # Increase the quantity if the same card and grade already exist
    statement = statement.on_conflict_do_update(
        constraint="unique_collection_item",
        set_={
            "quantity": CollectionItem.quantity + request.quantity,
        },
        where=CollectionItem.quantity <= 2147483647 - request.quantity,
    ).returning(
        CollectionItem.id,
        CollectionItem.card_id,
        CollectionItem.quantity,
        CollectionItem.psa_grade,
    )

    item = db.execute(statement).mappings().one_or_none()

    if item is None:
        db.rollback()
        raise HTTPException(
            status_code=422,
            detail="Quantity exceeds the maximum allowed value",
        )

    db.commit()

    return dict(item)


# Retrieve all cards belonging to the authenticated user
@router.get("")
def get_collection(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Join collection entries with their stored card information
    statement = (
        select(
            CollectionItem.id,
            CollectionItem.card_id,
            CollectionItem.quantity,
            CollectionItem.psa_grade,
            Card.name,
            Card.set_name,
            Card.card_number,
            Card.image_url,
        )
        .join(Card, CollectionItem.card_id == Card.id)
        .where(CollectionItem.user_id == current_user.id)
        .order_by(Card.name, Card.id, CollectionItem.psa_grade)
    )

    results = db.execute(statement).mappings().all()

    return [dict(item) for item in results]


# Update the quantity and grade of an existing card
@router.put("/{item_id}")
def update_card(
    item_id: int,
    request: UpdateCardRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Only retrieve cards belonging to the authenticated user
    statement = select(CollectionItem).where(
        CollectionItem.id == item_id,
        CollectionItem.user_id == current_user.id,
    )

    item = db.scalar(statement)

    if item is None:
        raise HTTPException(
            status_code=404,
            detail="Collection item not found",
        )

    item.quantity = request.quantity
    item.psa_grade = request.psa_grade

    try:
        db.commit()

    except IntegrityError as error:
        db.rollback()

        # Prevent duplicate entries for the same card and grade
        if (
            getattr(getattr(error.orig, "diag", None), "constraint_name", None)
            == "unique_collection_item"
        ):
            raise HTTPException(
                status_code=409,
                detail="You already own this card with that grade",
            )

        raise

    db.refresh(item)

    return {
        "id": item.id,
        "card_id": item.card_id,
        "quantity": item.quantity,
        "psa_grade": item.psa_grade,
    }


# Remove a card from the authenticated user's collection
@router.delete("/{item_id}", status_code=204)
def delete_card(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Only allow users to delete their own collection entries
    statement = select(CollectionItem).where(
        CollectionItem.id == item_id,
        CollectionItem.user_id == current_user.id,
    )

    item = db.scalar(statement)

    if item is None:
        raise HTTPException(
            status_code=404,
            detail="Collection item not found",
        )

    db.delete(item)
    db.commit()

    return Response(status_code=204)
