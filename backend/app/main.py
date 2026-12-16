from fastapi import FastAPI

from app.routers import auth


app = FastAPI(title="PokeStorage API")

# Register application routes
app.include_router(auth.router)


@app.get("/api/health")
def health_check():
    return {"status": "ok"}
