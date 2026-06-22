# 01. Definicion del problema de negocio

## Contexto

Las organizaciones deportivas modernas toman decisiones con datos: contratacion de talento, desarrollo de atletas, programacion de eventos, expansion internacional, estrategia de contenido y evaluacion de riesgos competitivos.

La UFC genera datos historicos ricos por pelea: resultados, metodos de victoria, division, duracion, estadisticas de golpeo, derribos, eventos y ubicacion. Este proyecto transforma esos datos en una plataforma analitica para entender patrones de rendimiento y evolucion del deporte.

## Problema

La informacion historica de peleas suele estar distribuida en paginas web, archivos CSV o reportes aislados. Sin un modelo analitico centralizado es dificil responder preguntas como:

- Que peleadores son realmente dominantes y no solo populares.
- Que divisiones generan mas accion y finalizaciones.
- Como cambia el estilo competitivo por epoca.
- Que paises producen talento exitoso.
- Que eventos o regiones tienen mayor valor deportivo.
- Que variables historicas pueden alimentar modelos predictivos.

## Usuarios objetivo

- Ejecutivos deportivos: expansion de mercado, programacion de eventos y narrativa comercial.
- Matchmakers: evaluacion de estilos, actividad y resultados recientes.
- Equipos de performance: analisis de fortalezas, debilidades y tendencias tacticas.
- Analistas de contenido: historias para transmisiones, redes y storytelling.
- Reclutadores tecnicos: evaluacion de habilidades de data analytics y engineering.

## Preguntas que respondera el dashboard

- Quienes son los peleadores mas dominantes por win rate, finish rate y volumen de peleas.
- Que peso produce mas KOs, sumisiones y decisiones.
- Que paises generan mas campeones o ganadores de peleas titulares.
- Que eventos producen mas finalizaciones.
- Como ha evolucionado la UFC por anio: eventos, peleas, duracion, metodos y actividad.
- Que peleadores tienen mejor rendimiento en peleas de titulo.
- Que combinaciones de peso, estilo y duracion se asocian con mayor probabilidad de finish.

## Decisiones que puede tomar una organizacion deportiva

- Identificar divisiones con mayor potencial de entretenimiento para priorizar carteleras.
- Detectar mercados internacionales con alto rendimiento deportivo.
- Evaluar el valor competitivo de peleadores segun datos, no solo marca personal.
- Crear narrativas basadas en tendencias historicas para transmisiones.
- Optimizar programacion de eventos segun estilos de pelea y finalizaciones esperadas.
- Definir scouting targets usando patrones de rendimiento por region, peso y trayectoria.
- Alimentar modelos predictivos para analisis pre-pelea.

## Definicion de exito

El proyecto se considera exitoso si permite:

- Reproducir el pipeline desde datos raw hasta modelo analitico.
- Explicar claramente el modelo de datos y sus decisiones de diseno.
- Calcular KPIs de forma trazable.
- Navegar el dashboard por peleador, peso, evento, pais y tiempo.
- Responder preguntas de negocio con SQL avanzado y Power BI.
- Defender las decisiones tecnicas en una entrevista senior.
