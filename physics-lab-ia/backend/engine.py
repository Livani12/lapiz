"""Motor de cálculo independiente (SymPy). Verifica lo que dice la IA."""
import sympy as sp

def _f(x, nd=6):
    return round(float(x), nd)

def mruv(p):
    """x = x0 + v0 t + a t²/2 ; v = v0 + a t"""
    x0, v0, a, t = (p.get(k, 0) for k in ("x0", "v0", "a", "t"))
    T = sp.Rational(str(t)) if t is not None else 0
    x = sp.Rational(str(x0)) + sp.Rational(str(v0)) * T + sp.Rational(str(a)) * T**2 / 2
    v = sp.Rational(str(v0)) + sp.Rational(str(a)) * T
    return {"x": _f(x), "v": _f(v), "desplazamiento": _f(x - sp.Rational(str(x0)))}

def caida_libre(p):
    g = p.get("g", 9.8)
    return mruv({"x0": p.get("h0", 0), "v0": p.get("v0", 0), "a": -g, "t": p.get("t", 0)})

def parabolico(p):
    v0, ang = p["v0"], p.get("angle", 0)
    g, h0 = p.get("g", 9.8), p.get("h0", 0)
    t = sp.symbols("t", positive=True)
    th = sp.pi * sp.nsimplify(ang) / 180
    vx, vy = v0 * sp.cos(th), v0 * sp.sin(th)
    sols = sp.solve(sp.Eq(h0 + vy * t - sp.Rational(str(g)) * t**2 / 2, 0), t)
    tv = max(sols) if sols else sp.Integer(0)
    hmax = h0 + (vy**2 / (2 * g) if vy > 0 else 0)
    return {"tiempo_vuelo": _f(tv), "alcance": _f(vx * tv),
            "altura_maxima": _f(hmax), "vx": _f(vx), "vy0": _f(vy)}

MODELS = {"mruv": mruv, "mru": mruv, "caida_libre": caida_libre, "parabolico": parabolico}

def compute(tipo, params):
    if tipo not in MODELS:
        return None
    return MODELS[tipo](params)

def verify(tipo, params, ia_results, tol=0.02):
    """Compara resultados de la IA con SymPy. Devuelve lista de comparaciones."""
    ref = compute(tipo, params)
    if ref is None:
        return {"soportado": False, "detalle": []}
    det = []
    for k, v in (ia_results or {}).items():
        if k in ref:
            ok = abs(ref[k] - float(v)) <= tol * max(1e-9, abs(ref[k])) + 1e-6
            det.append({"magnitud": k, "ia": v, "sympy": ref[k], "ok": ok})
    return {"soportado": True, "referencia": ref, "detalle": det,
            "ok": all(d["ok"] for d in det) if det else None}
