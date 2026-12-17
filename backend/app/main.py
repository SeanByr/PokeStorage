from fastapi import FastAPI

from app.routers import auth, cards


app = FastAPI(title="PokeStorage API")

# Register application routes
app.include_router(auth.router)
app.include_router(cards.router)


@app.get("/api/health")
def health_check():
    return {"status": "ok"}
