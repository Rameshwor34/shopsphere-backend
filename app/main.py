from fastapi import FastAPI

app = FastAPI(
    title="ShopSphere API",
    description="Professional E-Commerce Backend API",
    version="1.0.0",
)


from fastapi import FastAPI

app = FastAPI(
    title="ShopSphere API",
    description="Professional E-Commerce Backend API",
    version="1.0.0",
)


@app.get("/", tags=["Root"])
def root() -> dict[str, str]:
    return {
        "message": "Welcome to ShopSphere API",
        "status": "running",
    }
