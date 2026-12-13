from fastapi import FastAPI

app = FastAPI(title="PokeStorage")


@app.get("/api/health")
def health_check():
    return {"status": "ok"}
