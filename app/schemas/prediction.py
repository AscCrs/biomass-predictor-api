from pydantic import BaseModel, Field
from typing import Optional, Dict

class ComponentInput(BaseModel):
    """Define las características de un único componente de biomasa."""
    tonelaje: float = Field(0.0, description="Tonelaje del componente")
    humedad_pct: float = Field(0.0, description="Porcentaje de humedad")
    ms_pct: float = Field(0.0, description="Porcentaje de materia seca")

class PredictionInput(BaseModel):
    """
    Define la entrada de la predicción, agrupando la biomasa por componentes.
    Cada componente es opcional y sus valores por defecto son 0.
    """
    bagazo_de_cana: Optional[ComponentInput] = Field(default_factory=ComponentInput)
    estiercol: Optional[ComponentInput] = Field(default_factory=ComponentInput)
    cafe: Optional[ComponentInput] = Field(default_factory=ComponentInput)
    madera: Optional[ComponentInput] = Field(default_factory=ComponentInput)

# Los esquemas de salida no cambian
class ComponentDetail(BaseModel):
    """Detalla la cantidad y el porcentaje de un solo componente."""
    tonelaje: float
    porcentaje: float

class OptimalSuggestion(BaseModel):
    """
    Define la estructura para la mezcla óptima sugerida.
    """
    energia_predicha_kwh: float = Field(..., description="Energía que generaría la mezcla optimizada.")
    composicion: Dict[str, ComponentDetail] = Field(..., description="Composición detallada de la mezcla optimizada.")

class PredictionOutput(BaseModel):
    """
    Define la respuesta de la predicción, que ahora incluye una sugerencia opcional.
    """
    energia_predicha_kwh: float
    total_biomasa_ton: float
    composicion: Dict[str, ComponentDetail]
    sugerencia_optima: Optional[OptimalSuggestion] = Field(None, description="Una mezcla alternativa sugerida para maximizar la energía con el mismo tonelaje total.")