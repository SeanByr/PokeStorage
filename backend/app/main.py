from fastapi import FastAPI

from app.routers import auth, cards, collection


app = FastAPI(title="PokeStorage API")

# Register application routes
app.include_router(auth.router)
app.include_router(cards.router)
app.include_router(collection.router)


@app.get("/api/health")
def health_check():
    return {"status": "ok"}
