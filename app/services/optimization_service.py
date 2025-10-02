import numpy as np
import pandas as pd
from scipy.optimize import minimize
from joblib import load
from app.schemas.optimization import OptimizationRequest, OptimizationOutput

model = load("models/modelo_lasso.joblib")
model_columns = load("models/model_columns.joblib")

# El optimizador ajustará los tonelajes. Para las otras variables,
# usaremos valores promedio o típicos. Puedes ajustarlos según tus datos.
VALORES_PROMEDIO = {
    'humedad_bagazo_pct': 50.0, 'ms_bagazo_pct': 50.0,
    'humedad_estiercol_pct': 12.0, 'ms_estiercol_pct': 88.0,
    'humedad_cafe_pct': 11.0, 'ms_cafe_pct': 89.0,
    'humedad_madera_pct': 12.0, 'ms_madera_pct': 88.0,
}

COMPONENTES = ['bagazo_de_cana', 'estiercol', 'cafe', 'madera']

def find_optimal_mix(request: OptimizationRequest) -> OptimizationOutput:
    
    def objective_function(x):
        """Función a minimizar: la diferencia con la energía objetivo."""
        tonelajes = {f"{comp}_ton": val for comp, val in zip(COMPONENTES, x)}
        
        input_dict = {
            **{f"{k.replace('_ton', '')}_tonelaje": v for k, v in tonelajes.items()},
            **VALORES_PROMEDIO,
            "total_biomass_ton": np.sum(x)
        }
        
        # Corrección de nombres para que coincidan con el entrenamiento
        input_dict_corrected = {
            "bagazo_de_cana_ton": input_dict.get("bagazo_de_cana_tonelaje", 0),
            "estiercol_ton": input_dict.get("estiercol_tonelaje", 0),
            "cafe_ton": input_dict.get("cafe_tonelaje", 0),
            "madera_ton": input_dict.get("madera_tonelaje", 0),
            **VALORES_PROMEDIO
        }
        input_dict_corrected["total_biomass_ton"] = np.sum(x)


        input_df = pd.DataFrame([input_dict_corrected]).reindex(columns=model_columns, fill_value=0)
        
        predicted_energy = model.predict(input_df)[0]
        return abs(predicted_energy - request.energia_objetivo)

    # --- Construcción de Límites y Restricciones ---
    bounds = [(0, None)] * len(COMPONENTES) # (min, max) para cada componente
    constraints = []

    # Aplicar restricciones desde el request
    restricciones = request.restricciones
    if restricciones.max_tonelaje_componente:
        for i, comp in enumerate(COMPONENTES):
            if comp in restricciones.max_tonelaje_componente:
                bounds[i] = (0, restricciones.max_tonelaje_componente[comp])

    if restricciones.excluir_componentes:
        for comp_excluido in restricciones.excluir_componentes:
            if comp_excluido in COMPONENTES:
                idx = COMPONENTES.index(comp_excluido)
                bounds[idx] = (0, 0) # Forzar a que sea 0

    if restricciones.max_porcentaje_componente:
        for comp, pct_max in restricciones.max_porcentaje_componente.items():
            if comp in COMPONENTES:
                idx = COMPONENTES.index(comp)
                # Restricción: x[idx] / sum(x) <= pct_max / 100  =>  (pct_max/100)*sum(x) - x[idx] >= 0
                constraint_func = lambda x, idx=idx, pct_max=pct_max: (pct_max / 100.0) * np.sum(x) - x[idx]
                constraints.append({'type': 'ineq', 'fun': constraint_func})
    
    # --- Ejecución del Optimizador ---
    initial_guess = [10] * len(COMPONENTES)
    result = minimize(objective_function, initial_guess, method='SLSQP', bounds=bounds, constraints=constraints)

    if not result.success:
        return OptimizationOutput(status="Fallido: No se encontró una solución con las restricciones dadas.", energia_alcanzada=0, mezcla_optima_ton={})

    energia_final = request.energia_objetivo - result.fun
    mezcla_final = {comp: round(val, 2) for comp, val in zip(COMPONENTES, result.x)}

    return OptimizationOutput(
        status="Éxito",
        energia_alcanzada=round(energia_final, 2),
        mezcla_optima_ton=mezcla_final
    )