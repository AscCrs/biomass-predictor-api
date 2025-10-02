from pydantic import BaseModel, Field
from typing import Optional, Dict

class ConstraintsInput(BaseModel):
    """
    Define las restricciones para la optimización de la mezcla.
    Todos los campos son opcionales.
    """
    max_tonelaje_componente: Optional[Dict[str, float]] = Field(None, description="Límite máximo de toneladas por componente. Ej: {'cafe': 50, 'madera': 100}")
    max_porcentaje_componente: Optional[Dict[str, float]] = Field(None, description="Límite máximo de porcentaje por componente. Ej: {'estiercol': 30}")
    excluir_componentes: Optional[list[str]] = Field(None, description="Lista de componentes que no se deben usar. Ej: ['cafe']")

class OptimizationRequest(BaseModel):
    """
    Define la entrada para una solicitud de optimización.
    """
    energia_objetivo: float = Field(..., description="La cantidad de energía en kWh que se desea alcanzar.")
    restricciones: ConstraintsInput = Field(default_factory=ConstraintsInput, description="Restricciones a aplicar en la búsqueda.")

class OptimizationOutput(BaseModel):
    """
    Define la respuesta de una optimización exitosa.
    """
    status: str
    energia_alcanzada: float
    mezcla_optima_ton: Dict[str, float]