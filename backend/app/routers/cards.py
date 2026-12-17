import httpx
from fastapi import APIRouter, Depends, HTTPException, Query

from app.dependencies import get_current_user


router = APIRouter(
    prefix="/api/cards",
    tags=["Cards"],
    dependencies=[Depends(get_current_user)],
)

TCGDEX_URL = "https://api.tcgdex.net/v2/en/cards"


@router.get("/search")
def search_cards(
    name: str = Query(..., min_length=1, max_length=100),
    page: int = Query(1, ge=1),
):
    name = name.strip()

    if not name:
        raise HTTPException(
            status_code=422,
            detail="Card name cannot be empty",
        )

    # Search TCGdex for matching Pokemon cards
    try:
        response = httpx.get(
            TCGDEX_URL,
            params={
                "name": name,
                "pagination:page": page,
                "pagination:itemsPerPage": 20,
            },
            timeout=10,
        )

        response.raise_for_status()
        cards = response.json()

    except (httpx.HTTPError, ValueError):
        raise HTTPException(
            status_code=503,
            detail="Card search is temporarily unavailable",
        )

    # Return only the information needed by the frontend
    return [
        {
            "id": card["id"],
            "name": card["name"],
            "card_number": card["localId"],
            "image_url": (f"{card['image']}/high.webp" if card.get("image") else None),
        }
        for card in cards
    ]
