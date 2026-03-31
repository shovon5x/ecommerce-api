from fastapi import FastAPI
from . import models
from .database import engine
from .routers import users, auth, products
from .routers import cart
from .routers import orders
models.Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(users.router)
app.include_router(auth.router)
app.include_router(products.router)
app.include_router(cart.router)
app.include_router(orders.router)

@app.get("/")
def root():
    return {"message": "Ecommerce API running"}
