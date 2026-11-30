"""Physics Lab IA — API FastAPI. La clave de API vive solo en el servidor (.env)."""
import json, os, re
from pathlib import Path
import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import engine

load_dotenv(Path(__file__).parent.parent / ".env")
API_KEY = os.getenv("ANTHROPIC_API_KEY")
MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5-5")
FRONT = Path(__file__).parent.parent / "frontend"

app = FastAPI(title="Physics Lab IA")

SYSTEM = """Eres un profesor universitario de física. Responde SOLO con JSON válido (sin markdown) con este esquema:
{
 "tema": str, "subtema": str,
 "datos": [{"magnitud": str, "simbolo": str, "valor": number|str, "unidad": str, "texto": "fragmento EXACTO del enunciado donde aparece"}],
 "implicitos": [str], "incognitas": [{"magnitud": str, "simbolo": str, "unidad": str}],
 "leyes": [str], "irrelevante": [str], "faltan_datos": [str],
 "modelo": {"tipo": "mruv|mru|caida_libre|parabolico|otro",
            "params": {"x0":0,"v0":0,"a":0,"t":0,"angle":0,"h0":0,"g":9.8},
            "resultados_ia": {"alcance":0,"tiempo_vuelo":0,"altura_maxima":0,"x":0,"v":0}},
 "pasos": [{"titulo": str, "explicacion": str, "formula_latex": str, "narracion": str}],
 "errores_frecuentes": [str], "metodos_alternativos": [str],
 "resultado": {"valor": str, "unidad": str, "significado": str}
}
Los pasos deben ser 10: Comprensión, Identificación de datos, Representación gráfica, Fundamento teórico,
Selección de fórmulas, Despeje, Sustitución, Operaciones, Resultado final, Verificación.
No inventes datos: si falta información esencial, llénala en "faltan_datos" y no des resultado numérico.
Usa unidades SI salvo que se pida otra cosa. Escribe en español."""

class FileIn(BaseModel):
    b64: str
    media_type: str

class SolveIn(BaseModel):
    text: str = ""
    level: str = "universitario"
    config: dict = {}
    file: FileIn | None = None

class AskIn(BaseModel):
    question: str
    step: dict
    context: str = ""

async def call_claude(system, content, max_tokens=4000):
    if not API_KEY:
        raise HTTPException(500, "Falta ANTHROPIC_API_KEY en el servidor (.env)")
    async with httpx.AsyncClient(timeout=120) as c:
        r = await c.post("https://api.anthropic.com/v1/messages",
            headers={"x-api-key": API_KEY, "anthropic-version": "2023-06-01"},
            json={"model": MODEL, "max_tokens": max_tokens, "system": system,
                  "messages": [{"role": "user", "content": content}]})
    if r.status_code != 200:
        raise HTTPException(502, f"Error del proveedor de IA: {r.text[:300]}")
    return "".join(b.get("text", "") for b in r.json()["content"])

@app.post("/api/solve")
async def solve(body: SolveIn):
    cfg = body.config
    content = []
    if body.file:
        kind = "document" if body.file.media_type == "application/pdf" else "image"
        content.append({"type": kind, "source": {"type": "base64",
                        "media_type": body.file.media_type, "data": body.file.b64}})
    content.append({"type": "text", "text":
        f"Nivel: {body.level}. g={cfg.get('g', 9.8)} m/s². Decimales: {cfg.get('decimals', 2)}. "
        f"Resolución {'exacta' if cfg.get('exact') else 'aproximada'}. "
        f"Dificultad de la explicación: {cfg.get('difficulty', 'media')}.\n\nProblema:\n{body.text}"})
    raw = await call_claude(SYSTEM, content)
    raw = re.sub(r"^```(?:json)?|```$", "", raw.strip(), flags=re.M).strip()
    try:
        sol = json.loads(raw)
    except json.JSONDecodeError:
        raise HTTPException(502, "La IA devolvió un formato inválido; intenta de nuevo.")
    m = sol.get("modelo") or {}
    try:
        sol["verificacion"] = engine.verify(m.get("tipo"), m.get("params", {}), m.get("resultados_ia"))
    except Exception as e:  # el motor nunca debe tumbar la respuesta
        sol["verificacion"] = {"soportado": False, "error": str(e), "detalle": []}
    return sol

@app.post("/api/ask")
async def ask(body: AskIn):
    txt = await call_claude(
        "Eres un profesor de física paciente. Responde en español, breve y claro, solo sobre el paso indicado.",
        f"Contexto del problema:\n{body.context}\n\nPaso:\n{json.dumps(body.step, ensure_ascii=False)}\n\nPregunta del estudiante: {body.question}",
        800)
    return {"respuesta": txt}

@app.get("/")
def index():
    return FileResponse(FRONT / "index.html")

app.mount("/static", StaticFiles(directory=FRONT), name="static")
