# 🧪 Physics Lab IA – Tu profesor virtual de Física

Aplicación web que resuelve problemas de física paso a paso (10 pasos), con pizarra interactiva,
narración por voz, simulaciones con controles deslizantes y exportación. Un **motor SymPy independiente**
verifica los resultados que da la IA.

## Estructura
```
backend/   FastAPI + motor SymPy (engine.py) + llamada a la IA (main.py)
frontend/  index.html (KaTeX, Plotly, SVG; sin build)
```

## Instalación
```bash
git clone <tu-repo> && cd physics-lab-ia
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r backend/requirements.txt
cp .env.example .env        # edita y coloca ANTHROPIC_API_KEY
uvicorn backend.main:app --reload --app-dir .
```
Abre http://localhost:8000

## Uso
Escribe el problema, sube una foto/PDF o pega una imagen (Ctrl+V), elige el nivel y pulsa **Resolver**.
Usa ⏮ ▶ ⏭ 🔁 para la clase en pizarra; 🔊 activa la voz (Web Speech API del navegador).

## Verificación SymPy
Soporta: MRU/MRUV, caída libre y movimiento parabólico. Si la IA y SymPy discrepan >2 %, se muestra
una advertencia. Para otros temas aparece "Sin verificación SymPy".

## Cómo ampliar
- Añade nuevos modelos en `backend/engine.py` (`MODELS`) e indícalos en el prompt `SYSTEM` de `main.py`.
- Figuras y simulaciones nuevas: funciones `drawBoard` y `simulate` en `frontend/index.html`.

## Publicar en GitHub
```bash
git init && git add . && git commit -m "Physics Lab IA"
git branch -M main && git remote add origin https://github.com/TU_USUARIO/physics-lab-ia.git && git push -u origin main
```
`.env` está en `.gitignore`: la clave nunca se sube.

## Limitaciones actuales
Figuras automáticas solo para parabólico y 1D; el PDF usa la impresión del navegador; Word se exporta como HTML (.doc).
