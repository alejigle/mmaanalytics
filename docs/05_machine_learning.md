# 05. Machine Learning opcional

## Objetivo

Crear modelos predictivos como extension del proyecto analitico, no como reemplazo del dashboard.

Casos sugeridos:

- Prediccion de ganador.
- Probabilidad de KO.
- Probabilidad de sumision.
- Probabilidad de decision.

## Dataset

Usar `mart_fighter_fight_results` para construir features historicas previas a cada pelea. Es importante evitar data leakage: las variables deben calcularse solo con peleas anteriores a la pelea objetivo.

## Features candidatas

- Win rate historico antes de la pelea.
- Finish rate historico.
- KO rate historico.
- Submission rate historico.
- Average fight time historico.
- Significant strikes per minute historico.
- Takedown accuracy historica.
- Actividad reciente: peleas en ultimos 365 dias.
- Racha de victorias.
- Experiencia total en UFC.
- Diferencia de edad, alcance y altura si los datos estan disponibles.
- Diferencia de descanso desde pelea anterior.
- Cambio de division.
- Indicador de pelea titular.

## Targets

- `winner_is_red`: clasificacion binaria.
- `is_ko`: probabilidad de KO.
- `is_submission`: probabilidad de sumision.
- `is_finish`: probabilidad de finalizacion.

## Modelos recomendados

- Logistic Regression como baseline interpretable.
- Random Forest para no linealidad.
- Gradient Boosting o XGBoost/LightGBM si se permite dependencia adicional.

## Evaluacion

Metricas:

- ROC AUC
- Precision, recall y F1
- Log loss
- Brier score para calibracion
- Confusion matrix

Validacion:

- Split temporal, no aleatorio.
- Entrenar con anios antiguos y probar con anios recientes.
- Medir drift por epoca y division.

## Feature importance

Entregar:

- Importancia global por modelo.
- SHAP opcional para interpretabilidad.
- Comparacion de importancia por target.

## Riesgos

- Odds de apuestas no incluidas pueden contener informacion de mercado muy fuerte.
- Datos incompletos en eventos antiguos.
- Cambios de reglas y formatos historicos.
- Nacionalidad, estilo y campeonatos pueden requerir enrichment externo.

## Entrevista

Punto fuerte para explicar: el modelo usa features historicas anteriores a la pelea. Esto demuestra madurez analitica porque evita entrenar con informacion que no existia al momento de la prediccion.
