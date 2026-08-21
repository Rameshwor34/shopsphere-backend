from fastapi import FastAPI

from api.auth.routes import router as auth_router
from api.cart.routes import router as cart_router
from api.categories.routes import router as categories_router
from api.products.routes import router as products_router
from api.wishlist.routes import router as wishlist_router
from api.inventory.routes import router as inventory_router
from api.orders import router as orders_router
from api.coupons.routes import router as coupons_router
from api.reviews.routes import router as reviews_router
from api.notifications.routes import router as notifications_router

app = FastAPI(
    title="ShopSphere API",
    description="Professional E-Commerce Backend API",
    version="1.0.0",
)


app.include_router(categories_router)
app.include_router(products_router)
app.include_router(auth_router)
app.include_router(cart_router)
app.include_router(wishlist_router)
app.include_router(inventory_router)
app.include_router(orders_router)
app.include_router(coupons_router)
app.include_router(reviews_router)
app.include_router(notifications_router)

@app.get(
    "/",
    tags=["Root"],
)
def root() -> dict[str, str]:
    return {
        "message": "Welcome to ShopSphere API",
        "status": "running",
    }




