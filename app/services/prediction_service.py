import pandas as pd
from io import StringIO
from typing import List
from fastapi import UploadFile
from joblib import load
from app.schemas.prediction import PredictionInput, ComponentInput, PredictionOutput, ComponentDetail

try:
    model = load("models/modelo_lasso.joblib")
    model_columns = load("models/model_columns.joblib")
except FileNotFoundError:
    raise RuntimeError("Archivos de modelo no encontrados.")

def get_energy_prediction(payload: PredictionInput) -> PredictionOutput:
    
    # 1. Calcular totales (accediendo a los atributos anidados)
    total_tonelaje = (payload.bagazo_de_cana.tonelaje + 
                      payload.estiercol.tonelaje + 
                      payload.cafe.tonelaje + 
                      payload.madera.tonelaje)

    if total_tonelaje == 0:
        raise ValueError("El tonelaje total no puede ser cero.")

    composicion = {
        "bagazo_de_cana": ComponentDetail(
            tonelaje=payload.bagazo_de_cana.tonelaje,
            porcentaje=round((payload.bagazo_de_cana.tonelaje / total_tonelaje) * 100, 2)
        ),
        "estiercol": ComponentDetail(
            tonelaje=payload.estiercol.tonelaje,
            porcentaje=round((payload.estiercol.tonelaje / total_tonelaje) * 100, 2)
        ),
        "cafe": ComponentDetail(
            tonelaje=payload.cafe.tonelaje,
            porcentaje=round((payload.cafe.tonelaje / total_tonelaje) * 100, 2)
        ),
        "madera": ComponentDetail(
            tonelaje=payload.madera.tonelaje,
            porcentaje=round((payload.madera.tonelaje / total_tonelaje) * 100, 2)
        )
    }

    # 2. Preparar datos para el modelo (aplanando la estructura)
    input_dict = {
        "bagazo_de_cana_ton": payload.bagazo_de_cana.tonelaje,
        "humedad_bagazo_pct": payload.bagazo_de_cana.humedad_pct,
        "ms_bagazo_pct": payload.bagazo_de_cana.ms_pct,
        "estiercol_ton": payload.estiercol.tonelaje,
        "humedad_estiercol_pct": payload.estiercol.humedad_pct,
        "ms_estiercol_pct": payload.estiercol.ms_pct,
        "cafe_ton": payload.cafe.tonelaje,
        "humedad_cafe_pct": payload.cafe.humedad_pct,
        "ms_cafe_pct": payload.cafe.ms_pct,
        "madera_ton": payload.madera.tonelaje,
        "humedad_madera_pct": payload.madera.humedad_pct,
        "ms_madera_pct": payload.madera.ms_pct,
        "total_biomass_ton": total_tonelaje
    }
    
    input_df = pd.DataFrame([input_dict]).reindex(columns=model_columns, fill_value=0)

    # 3. Realizar la predicción
    prediction = model.predict(input_df)

    # 4. Construir y devolver la respuesta
    return PredictionOutput(
        energia_predicha_kwh=round(prediction[0], 2),
        total_biomasa_ton=total_tonelaje,
        composicion=composicion
    )

async def get_batch_predictions(file: UploadFile) -> List[PredictionOutput]:
    """
    Lee un archivo CSV, lo convierte en una lista de predicciones.
    """
    # Leer el contenido del archivo de forma asíncrona
    contents = await file.read()
    
    # Decodificar bytes a string y leer con pandas
    try:
        data_str = contents.decode('utf-8')
        df = pd.read_csv(StringIO(data_str))
    except Exception as e:
        raise ValueError(f"No se pudo leer el archivo CSV. Error: {e}")

    # Lista para almacenar los resultados
    results = []

    # Iterar sobre cada fila del DataFrame
    for index, row in df.iterrows():
        try:
            # Crear el objeto de entrada anidado a partir de la fila del CSV
            payload = PredictionInput(
                bagazo_de_cana=ComponentInput(
                    tonelaje=row.get('bagazo_de_cana_tonelaje', 0),
                    humedad_pct=row.get('bagazo_de_cana_humedad_pct', 0),
                    ms_pct=row.get('bagazo_de_cana_ms_pct', 0)
                ),
                estiercol=ComponentInput(
                    tonelaje=row.get('estiercol_tonelaje', 0),
                    humedad_pct=row.get('estiercol_humedad_pct', 0),
                    ms_pct=row.get('estiercol_ms_pct', 0)
                ),
                cafe=ComponentInput(
                    tonelaje=row.get('cafe_tonelaje', 0),
                    humedad_pct=row.get('cafe_humedad_pct', 0),
                    ms_pct=row.get('cafe_ms_pct', 0)
                ),
                madera=ComponentInput(
                    tonelaje=row.get('madera_tonelaje', 0),
                    humedad_pct=row.get('madera_humedad_pct', 0),
                    ms_pct=row.get('madera_ms_pct', 0)
                )
            )
            
            # REUTILIZAR tu función de predicción individual
            prediction_result = get_energy_prediction(payload)
            results.append(prediction_result)

        except Exception as e:
            # Puedes decidir si saltar filas con errores o detener todo el proceso
            print(f"Error procesando la fila {index}: {e}. Saltando esta fila.")
            continue
            
    return results