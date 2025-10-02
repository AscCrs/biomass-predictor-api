from fastapi import APIRouter, HTTPException, UploadFile, File
from app.schemas.prediction import PredictionInput, PredictionOutput
from typing import List
from app.schemas.optimization import OptimizationRequest, OptimizationOutput
from app.services import optimization_service
from app.services import prediction_service

router = APIRouter()

@router.post("/predict", response_model=PredictionOutput)
def predict(payload: PredictionInput):
    try:
        return prediction_service.get_energy_prediction(payload)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Ocurrió un error interno: " + str(e))

@router.post("/predict/batch", response_model=List[PredictionOutput])
async def predict_batch(file: UploadFile = File(...)):
    """
    Recibe un archivo CSV, procesa cada fila y devuelve una lista de predicciones.
    """
    # Verifica que el archivo sea un CSV
    if file.content_type != 'text/csv':
        raise HTTPException(status_code=400, detail="El archivo debe ser de tipo CSV.")
    
    try:
        # Delega el procesamiento del archivo al servicio
        return await prediction_service.get_batch_predictions(file)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        # Sé más específico en los errores si es posible
        raise HTTPException(status_code=500, detail=f"Error al procesar el archivo: {e}")

@router.post("/optimize/mix", response_model=OptimizationOutput)
def optimize_mix(request: OptimizationRequest):
    """
    Encuentra la mezcla de biomasa óptima para alcanzar una energía objetivo
    dadas un conjunto de restricciones.
    """
    try:
        return optimization_service.find_optimal_mix(request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ocurrió un error durante la optimización: {e}")