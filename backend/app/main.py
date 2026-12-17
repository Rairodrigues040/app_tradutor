from fastapi import FastAPI

from app.routes.translation_routes import router

app = FastAPI(
    title="PDF Translator API",
    description="API para tradução de documentos PDF",
    version="1.0.0"
)

app.include_router(
    router,
    prefix="/api/v1/translation",
    tags=["Translation"]
)


@app.get("/")
async def root():
    return {
        "message": "PDF Translator API is running!"
    }