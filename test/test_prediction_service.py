import pytest
from app.services.prediction_service import get_energy_prediction
from app.schemas.prediction import PredictionInput, PredictionOutput

def test_get_energy_prediction_success():
    """
    Prueba el caso de éxito para el servicio de predicción.
    Verifica que los cálculos y el tipo de respuesta sean correctos.
    """
    # 1. Arrange: Prepara los datos de entrada
    payload = PredictionInput(
        bagazo_de_cana_ton=10,
        estiercol_ton=10,
        cafe_ton=10,
        madera_ton=10,
        humedad_bagazo_pct=15,
        humedad_estiercol_pct=15,
        humedad_cafe_pct=15,
        humedad_madera_pct=15,
        ms_bagazo_pct=85,
        ms_estiercol_pct=85,
        ms_cafe_pct=85,
        ms_madera_pct=85
    )

    # 2. Act: Llama a la función que quieres probar
    result = get_energy_prediction(payload)

    # 3. Assert: Verifica que los resultados sean los esperados
    assert isinstance(result, PredictionOutput)
    assert result.total_biomasa_ton == 40.0
    assert result.composicion["cafe"].tonelaje == 10.0
    assert result.composicion["cafe"].porcentaje == 25.0
    # La energía predicha dependerá de tu modelo, pero puedes verificar que sea un número
    assert isinstance(result.energia_predicha_kwh, float)

def test_get_energy_prediction_zero_tonnage():
    """
    Prueba el caso donde el tonelaje total es cero.
    Verifica que la función lance el error correcto.
    """
    # 1. Arrange: Prepara datos de entrada inválidos
    payload = PredictionInput(
        bagazo_de_cana_ton=0, estiercol_ton=0, cafe_ton=0, madera_ton=0,
        humedad_bagazo_pct=0, humedad_estiercol_pct=0, humedad_cafe_pct=0,
        humedad_madera_pct=0, ms_bagazo_pct=0, ms_estiercol_pct=0,
        ms_cafe_pct=0, ms_madera_pct=0
    )

    # 2. Act & 3. Assert: Verifica que se lance un ValueError
    with pytest.raises(ValueError) as excinfo:
        get_energy_prediction(payload)
    
    # Opcional: Verifica el mensaje de error exacto
    assert "El tonelaje total no puede ser cero" in str(excinfo.value)