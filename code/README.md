# Are the Campaigns Working? — solución

Agente que, para cada request de `dataset/marketing_requests.csv`, decide qué anuncios financiar, en qué
scope y con cuánto presupuesto, y escribe una fila de `output.csv`. Incluye un evaluador determinista, un
LLM-juez, un comparador de modelos y trazas JSONL de cada caso.

## Puesta en marcha

```bash
cd code
python -m venv .venv && . .venv/bin/activate      # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env                               # pon aquí tus keys; .env nunca se sube ni se empaqueta
python -m pytest                                   # ~200 tests offline (mock); los de red se saltan sin key
```

Elige el archivo de perfiles con `LLM_CONFIG` (por defecto `config/models.yaml`; `config/models.free.yaml`
usa el plan gratuito de Gemini).

## Comandos

| Paso | Comando (desde `code/`) |
|---|---|
| Prueba en vivo de 3 requests reales | `python scripts/smoke_live.py --fresh` |
| Comparar modelos en una muestra de 12 casos con respuesta esperada | `python -m evals.compare --profiles agent_main,agent_alt --judge judge,judge_alt --sample 12` |
| Corrida completa → `../output.csv` (ver «Reproducir»; varios perfiles suman sus cuotas) | `python main.py --profile agent_alt` |
| Validar `output.csv` contra el contrato publicado | `python -m evals.validate_output` |
| Generar `evaluation/evaluation.md` (un veredicto por caso) y `evaluation/usage_report.md` | `python -m evals.report_run` |
| Empaquetar `code.zip` sin `.env` ni claves | `python scripts/package_code.py` |
| Dejar los 3 archivos de entrega en `../entrega/` (valida, reportes, zips, escaneo de secretos, orden) | `python scripts/prepare_submission.py` |

`main.py` guarda `output.csv` después de cada caso (Ctrl+C no pierde nada), primero repite sin cuota los casos
cuyas respuestas ya están en el caché, reparte el resto entre los perfiles indicados (cada modelo tiene su propia
cuota por minuto y por día; `--workers` no la aumenta), sigue con los demás si uno agota su cuota diaria, guarda
una traza por caso en `traces/runs/<run_id>/` y, en corridas completas, valida el archivo al terminar.

## Reproducir `output.csv` (un comando)

La corrida entregada usó el plan gratuito de Gemini (`config/models.free.yaml`) con el perfil ganador
`agent_alt` (`gemini-3.1-flash-lite`; `inspect_creative` usa el perfil `vision`, `gemini-3.5-flash-lite`).
Con `GEMINI_API_KEY` en `code/.env`, desde `code/` y con `dataset/` en la raíz del checkout:

```bash
LLM_CONFIG=config/models.free.yaml python main.py --profile agent_alt          # macOS / Linux
```
```powershell
$env:LLM_CONFIG="config/models.free.yaml"; python main.py --profile agent_alt  # Windows PowerShell
```

Escribe `../output.csv` (500 filas) y lo valida al terminar. El plan gratuito permite unas 500 requests por
día por modelo, así que una corrida desde cero puede necesitar dos días: si se agota la cuota, el mismo
comando continúa donde quedó. Para terminar el mismo día se puede repartir entre dos modelos con
`--profile agent_alt,agent_main` (el segundo tuvo peor calidad en la comparación).

## Cómo se usaron los resultados de la comparación

`python -m evals.compare --profiles agent_main,agent_alt --judge judge,judge_alt --sample 12` corre la misma
muestra estratificada de 12 casos con plan esperado con cada perfil, los evalúa con las mismas reglas
deterministas y la misma rúbrica, y usa como juez un modelo distinto del evaluado. Los reportes están en
`evals/reports/`:

- `compare-20261212-132549`: primera comparación. Ningún perfil pasó el umbral mínimo (≤ 20 % de fallos y
  ≥ 80 % de cumplimiento de presupuesto, elegibilidad, topes y guardrail). Los errores eran de restricciones
  duras (topes superados, pares sin dato secundario liquidado, aritmética del presupuesto), no de criterio.
  Por eso esas reglas pasaron a código (`tools/evidence.py` calcula los límites por anuncio × scope y
  `agent/guard.py` los hace cumplir y registra cada ajuste en la traza).
- `compare-20261212-150720`: con esos cambios los dos perfiles pasan el umbral. **Ganador: `agent_alt`**
  (calidad 0.781 frente a 0.695; el juez aprueba 12/12 frente a 6/12; el 83 % de sus planes cumplen los
  límites antes de cualquier ajuste del guard, frente al 67 %). Es el perfil de la corrida completa.

## Cómo revisa el evaluador las decisiones

`python -m evals.report_run` toma la última traza exitosa de cada caso y escribe `evaluation/evaluation.md`,
con un veredicto PASS/WARN/FAIL por caso. Cada veredicto incluye:

- la evidencia que el código recuperó al corte `as_of`;
- los creativos inspeccionados;
- las llamadas al modelo;
- los ajustes del guard;
- las comprobaciones deterministas: presupuesto, elegibilidad, topes, guardrail secundario y citas visibles
  al corte.

En la corrida entregada hubo 473 PASS, 27 WARN y 0 FAIL. `evaluation/usage_report.md` resume las llamadas,
los tokens y el costo: 0 USD, porque los dos modelos se usaron en el plan gratuito.

## Arquitectura agnóstica

Ningún archivo del agente, las herramientas o el evaluador conoce proveedores ni nombres de modelo: solo
**nombres de perfil** (`agent_main`, `vision`, `judge`…). Un test (`tests/test_registry.py`) falla si aparece
un nombre de modelo, de proveedor, una clase de adaptador o una variable de API key fuera de `llm/` y `config/`.

### Capas

```
 main.py · evals/compare.py · evals/judge.py · scripts/        ← punto de entrada; solo nombres de perfil
                     │
 agent/  planner.py (plan_case → fila CSV)  loop.py (bucle de herramientas, un turno = un chat())
                     │                                   │
 tools/  evidence.py (corte por as_of)  inspect_creative.py (get_client("vision"))
                     │
 llm/    registry.py  get_client("perfil") ← config/models.yaml + variables de entorno
           ├─ FallbackClient   perfil principal → secundarios tras N reintentos (fallback.py)
           ├─ CachedClient     caché en disco, independiente del proveedor (cache.py)
           └─ LLMClient (base.py): tipos neutrales, reintentos+backoff, salida estructurada, ledger, observadores
                ├─ AnthropicClient        anthropic_client.py        (Messages API)
                ├─ OpenAIClient           openai_client.py           (Chat Completions + servidores compatibles)
                ├─ OpenAIResponsesClient  openai_responses_client.py (Responses API)
                └─ MockClient             mock_client.py             (guion offline para tests)
                     │
                 SDK del proveedor  (solo se importa dentro de llm/)

 traces/ observa cada chat() vía llm.observe() → JSONL con el mismo esquema para todos los proveedores
```

El contrato está en `llm/base.py`: `LLMClient.chat(messages, tools, response_schema=None, **opts) -> LLMResponse`
con tipos neutrales (`Message`, `TextPart`, `ImagePart`, `ToolSpec`, `ToolCall`, `LLMResponse`, `Usage`) y
errores neutrales (`RateLimitError`, `TransientError`, `ContextLengthError`, `BadRequestError`, `AuthError`,
`StructuredOutputError`). `chat()` es de un solo turno; el bucle de herramientas vive en `agent/loop.py`.

### Cómo añadir un proveedor nuevo

1. **Adaptador** — crea `llm/<proveedor>_client.py` con una subclase de `LLMClient`:
   - `provider = "<nombre>"` y un `__init__(model, *, api_key=None, api_key_env=..., base_url=None, sdk_client=None, **kw)`
     que lea la key **solo** del entorno (lanza `AuthError` si falta), importe el SDK de forma perezosa, cree el
     cliente con reintentos del SDK desactivados (los hace la base) y acepte `sdk_client` para tests.
   - `_chat(messages, tools, response_schema, opts) -> LLMResponse` (único método abstracto). Por convención se
     divide en `to_request(...)` (neutral → formato del proveedor: system prompt, herramientas, `tool_choice`,
     imágenes, resultados de herramientas, salida estructurada, `max_tokens`) y `from_response(raw)` (formato del
     proveedor → `LLMResponse`: texto, `ToolCall` con `arguments` como dict, `stop_reason` ∈
     `end|tool_use|max_tokens|other`, `Usage` con tokens de entrada sin caché, salida, lectura y escritura de caché).
   - Lanza los errores del SDK **sin envolverlos**: `classify_sdk_error` los traduce por código HTTP y mensaje.
     Si el proveedor usa otro paquete HTTP, añádelo a `_PROVIDER_MODULES` en `base.py` para que se reintente.
   - Si el proveedor exige reenviar datos propios en el turno siguiente (bloques de razonamiento, firmas),
     guárdalos en `LLMResponse.opaque` con una etiqueta propia y reenvíalos en `to_request`.
   - Opcional: `_repair_messages` si la reparación de salida inválida necesita otro formato.
2. **Registro** — en `llm/registry.py`, añade el nombre a `Provider`, su variable de key a `DEFAULT_KEY_ENV` y un
   caso en `_construct`. Añade la variable (sin valor) a `.env.example`.
3. **Tests de contrato** — en `tests/test_llm_contract.py` crea un `Harness` con `sdk_client` (SDK real sobre
   un transporte HTTP falso), `client_cls`, `encode_reply`, `encode_fail` y `decode` (petición → forma neutral), y
   agrégalo a `HARNESSES`. Con eso el adaptador corre automáticamente:
   - los ~21 casos de contrato (`test_llm_contract.py`): texto, uso de tokens, system prompt, tool calls y
     `tool_choice`, ida y vuelta con el loop, llamadas paralelas, errores de herramienta, imágenes de usuario y
     de herramienta, salida estructurada y su reparación, `max_tokens`, reintentos 429/5xx y errores no reintentables;
   - la comparación de trazas (`test_traces.py`), que exige el **mismo esquema** que el mock;
   - y, con su key en el entorno, `python -m pytest -m integration` contra la API real.
4. Comprueba `python -m pytest` en verde (incluida la guardia anti-hardcoding).

### Cómo cambiar de modelo

Todo se hace en `config/models.yaml` (o en otro archivo seleccionado con `LLM_CONFIG`); el código no cambia:

```yaml
profiles:
  agent_main:                     # el agente usa este nombre; aquí decides proveedor y modelo
    provider: anthropic           # anthropic | openai | openai-responses | mock
    model: <id del modelo>
    temperature: null             # null = no se envía
    max_tokens: 8192
    max_retries: 5                # N reintentos antes del fallback
    max_rpm: 14                   # tope de requests/minuto del lado del cliente (compartido por proveedor:modelo)
    fallback: {profiles: [agent_alt], triggers: [rate_limit, transient, invalid_output], cooldown_s: 300}
  local_agent:                    # cualquier servidor compatible con OpenAI
    provider: openai
    model: <id>
    base_url: http://localhost:8000/v1
    api_key_env: LOCAL_LLM_API_KEY
    client: {max_tokens_param: max_tokens, structured_mode: json_object}
pricing:                          # USD por millón de tokens, para usage_report.md y el comparador
  "anthropic:<id del modelo>": {input: 0.0, output: 0.0}
```

- Para probar otro modelo sin tocar el agente: crea un perfil nuevo y pásalo con `--profile` a `main.py` o a
  `evals.compare`.
- El juez siempre usa un modelo distinto del agente evaluado (`evals/judge.py` descarta perfiles con el mismo
  `proveedor:modelo` y desactiva su fallback); el reporte comparativo lo deja registrado.
- Las keys nunca van en el YAML: cada perfil lee la variable de `api_key_env` (o la del proveedor por defecto).
- Errores de cuota: un 429 por minuto se reintenta esperando el `retry in Ns` que indica el proveedor; una cuota
  diaria o de facturación agotada (`QuotaExhaustedError`) no se reintenta y activa el fallback a otro modelo.

## Evaluación y trazas

- `traces/`: un JSONL por caso (`run_start`, `llm_call`, `tool_call`, `fallback`, `run_end`), esquema versionado en
  `traces/schema.json`; `traces.reader` es la única interfaz que usa el evaluador.
- `evals/deterministic.py`: presupuesto, elegibilidad, topes (scope y límites por anuncio vigentes a `as_of`),
  guardrail secundario con datos liquidados, evidencia citada válida al corte y acuerdo con el plan esperado.
  Calibrado: los 37 planes de `sample_output.csv` pasan todas las reglas.
- `evals/rubrics.yaml` + `evals/judge.py`: rúbrica única (evidencia, razonamiento, decisión) para el LLM-juez.
- `evals/compare.py`: misma muestra, mismas reglas y rúbrica para cada perfil; reporte en markdown y CSV.

## Notas de seguridad

- Las API keys se leen **solo** de variables de entorno (o de `code/.env`, excluido de git y de `code.zip`).
  El código guarda únicamente el **nombre** de la variable (`api_key_env`, `DEFAULT_KEY_ENV`); si falta,
  el cliente falla de inmediato con `AuthError`.
- `scripts/package_code.py` aborta el empaquetado si encuentra un archivo de claves, un string con formato
  de key (Anthropic, OpenAI, Google, Groq, GitHub, bloques de clave privada) o el valor de cualquier variable
  `*_KEY`/`*_TOKEN` del entorno; `tests/test_package.py` lo verifica.
- Falsos positivos conocidos de escáneres de secretos (CWE-798): reglas que marcan cualquier literal asignado a
  un nombre con *key* o *token*. No son secretos:
  - `llm/anthropic_client.py` `API_KEY_ENV = "ANTHROPIC_API_KEY"` y `tests/` `api_key_env="GROQ_API_KEY"`: nombres de
    variables de entorno.
  - `"max_tokens"`, `"max_completion_tokens"`: nombres de parámetros y motivos de parada (`stop_reason`) de las
    APIs (`llm/anthropic_client.py`, `llm/openai_client.py`, `tests/test_llm.py`, `tests/test_llm_contract.py`).
  - `tests/test_package.py`: datos de prueba del propio escáner; las keys falsas se construyen en tiempo de
    ejecución para no dejar literales con formato de key.

## Reproducibilidad

Las salidas de los modelos no son deterministas (la API actual de Anthropic no acepta `temperature`). El caché
en disco (`.llm_cache/`) hace que repetir una request idéntica devuelva la misma respuesta sin costo; borra la
carpeta o usa `--fresh` en `smoke_live.py` para forzar llamadas nuevas. El caché no va en `code.zip`, así que
repetir la corrida vuelve a llamar al modelo y algunas filas pueden diferir de las entregadas; las trazas en
`traces/runs/` guardan las respuestas exactas que produjeron `output.csv`.
