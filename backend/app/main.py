
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.models import (
    Restaurant,
    Dish,
    User,
    Cart,
    CartItem,
    Order,
    OrderItem,
    OrderConfirmation,
)

from app.routes.auth import router as auth_router
from app.routes.eval import router as eval_router
from app.routes.commerce import router as commerce_router
from app.routes.cart import router as cart_router
from app.routes.orders import router as orders_router
from app.routes.agent import router as agent_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Twiggy Genie API",
    description="AI-powered food ordering platform using MCP",
    version="1.0.0",
)

# Allow the React frontend to communicate with FastAPI.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(eval_router)
app.include_router(commerce_router)
app.include_router(cart_router)
app.include_router(orders_router)
app.include_router(agent_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to Twiggy Genie API!",
        "status": "running",
    }


@app.get("/health")
def health():
    return {"status": "healthy"}
