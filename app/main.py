from fastapi import FastAPI

from api.categories.routes import router as categories_router
from api.products.routes import router as products_router
from api.auth.routes import router as auth_router

app = FastAPI(
    title="ShopSphere API",
    description="Professional E-Commerce Backend API",
    version="1.0.0",
)


app.include_router(categories_router)
app.include_router(products_router)
app.include_router(auth_router)

@app.get("/", tags=["Root"])
def root() -> dict[str, str]:
    return {
        "message": "Welcome to ShopSphere API",
        "status": "running",
    }