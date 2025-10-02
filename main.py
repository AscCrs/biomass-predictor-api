from fastapi import FastAPI
from app.routes import predictions
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Biomass Energy Predictor",
    description="API para predecir energía generada a partir de combinaciones de compuestos de biomasa",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(predictions.router)

@app.get("/")
def root():
    return {"message": "Bienvenido a la API de predicción de energía por biomasa"}
