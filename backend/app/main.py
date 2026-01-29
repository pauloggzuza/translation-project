from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.web.routes import router  # mantém seu router

app = FastAPI(title="Traducao Comum API", version="1.0.0")

# CORS: libera o Vite (5173) chamar a API (8001)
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

app.include_router(router)
