from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers.analyze import router as analyze_router
from routers.answer import router as answer_router
from routers.export import router as export_router
from routers.history import router as history_router


app = FastAPI(
    title="BrieflyAI API",
    description="AI-powered project requirement analysis system",
    version="1.1.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://brieflyai-eight.vercel.app",
        "https://brieflyai-frontend.vercel.app",
        "http://localhost:5173",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(analyze_router)
app.include_router(answer_router)
app.include_router(export_router)
app.include_router(history_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to BrieflyAI Backend!",
        "status": "Running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }