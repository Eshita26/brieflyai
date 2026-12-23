from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers.analyze import router as analyze_router
from routers.answer import router as answer_router
from routers.export import router as export_router


app = FastAPI(
    title="BrieflyAI API",
    description="AI-powered project requirement analysis system",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(analyze_router)
app.include_router(answer_router)
app.include_router(export_router)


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