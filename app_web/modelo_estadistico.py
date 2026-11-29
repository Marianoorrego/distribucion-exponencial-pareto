"""
Motor estadístico en Python: Distribución Exponencial y Distribución de Pareto.
Implementación directa usando solo la biblioteca estándar (math y random).

Utilidad práctica:
  - Distribución Exponencial: modela tiempos de espera entre eventos aleatorios
    a tasa constante (llamadas, filas, vida útil sin desgaste) y verifica la
    propiedad de falta de memoria.
  - Distribución de Pareto: modela fenómenos de alta concentración y pérdidas
    extremas (seguros, ingresos, tráfico web), calcula cuantiles de riesgo,
    curva de Lorenz (80/20) y estima parámetros por máxima verosimilitud (MLE).
"""

import math
import random


# =============================================================================
# 1. DISTRIBUCIÓN EXPONENCIAL: X ~ Exp(lambda)
# =============================================================================

def exponencial_pdf(x: float, lam: float) -> float:
    """Función de densidad f(x) = lambda * exp(-lambda * x) para x >= 0."""
    if x < 0:
        return 0.0
    return lam * math.exp(-lam * x)


def exponencial_cdf(x: float, lam: float) -> float:
    """Función acumulada F(x) = P(X <= x) = 1 - exp(-lambda * x)."""
    if x < 0:
        return 0.0
    return 1.0 - math.exp(-lam * x)


def exponencial_supervivencia(x: float, lam: float) -> float:
    """Función de supervivencia S(x) = P(X > x) = exp(-lambda * x)."""
    if x < 0:
        return 1.0
    return math.exp(-lam * x)


def exponencial_cuantil(p: float, lam: float) -> float:
    """Inversa de la CDF: F(x_p) = p  =>  x_p = -ln(1 - p) / lambda."""
    p = min(max(p, 1e-9), 1.0 - 1e-9)
    return -math.log(1.0 - p) / lam


def simular_exponencial(lam: float, n: int = 1000, semilla: int | None = None) -> list[float]:
    """Genera n observaciones de Exp(lambda) por transformada inversa: X = -ln(U) / lambda."""
    rng = random.Random(semilla) if semilla is not None else random
    muestras = []
    for _ in range(n):
        u = max(rng.random(), 1e-12)
        muestras.append(-math.log(u) / lam)
    return muestras


def analizar_exponencial(
    media: float = 10.0,
    x_menor: float = 5.0,
    x_mayor: float = 15.0,
    s_esperado: float = 10.0,
    n_sim: int = 1000,
) -> dict:
    media = max(float(media), 0.1)
    lam = 1.0 / media
    x_menor = max(float(x_menor), 0.0)
    x_mayor = max(float(x_mayor), 0.0)
    s_esperado = max(float(s_esperado), 0.0)
    n_sim = max(50, min(int(n_sim), 20000))

    p_menor = exponencial_cdf(x_menor, lam)
    p_mayor = exponencial_supervivencia(x_mayor, lam)

    # Propiedad de falta de memoria: P(X > s + t | X > s) = P(X > t)
    t_extra = max(x_mayor - s_esperado, 0.0)
    p_cond_cociente = (
        exponencial_supervivencia(s_esperado + t_extra, lam)
        / exponencial_supervivencia(s_esperado, lam)
    )
    p_cond_atajo = exponencial_supervivencia(t_extra, lam)
    mediana = exponencial_cuantil(0.5, lam)

    # Simulación Monte Carlo en Python
    muestras = simular_exponencial(lam, n_sim)
    media_emp = sum(muestras) / len(muestras)
    muestras_ord = sorted(muestras)
    mediana_emp = muestras_ord[len(muestras_ord) // 2]
    p_menor_emp = sum(1 for v in muestras if v <= x_menor) / len(muestras)
    p_mayor_emp = sum(1 for v in muestras if v > x_mayor) / len(muestras)

    x_max = max(media * 3.8, x_mayor * 1.35, 5.0)
    n_pts = 160
    curva = [
        {
            "x": round(x_max * i / (n_pts - 1), 4),
            "pdf": exponencial_pdf(x_max * i / (n_pts - 1), lam),
            "cdf": exponencial_cdf(x_max * i / (n_pts - 1), lam),
        }
        for i in range(n_pts)
    ]

    n_bins = 24
    ancho = x_max / n_bins
    conteos = [0] * n_bins
    for v in muestras:
        idx = int(v / ancho)
        if 0 <= idx < n_bins:
            conteos[idx] += 1
    histograma = [
        {
            "x0": round(i * ancho, 4),
            "x1": round((i + 1) * ancho, 4),
            "densidad": conteos[i] / (len(muestras) * ancho),
        }
        for i in range(n_bins)
    ]

    return {
        "parametros": {"media": media, "lambda": lam},
        "momentos": {
            "media": media,
            "varianza": media ** 2,
            "desviacion": media,
            "mediana": mediana,
            "asimetria": 2.0,
            "exceso_curtosis": 6.0,
        },
        "calculos": {
            "x_menor": x_menor,
            "p_menor": p_menor,
            "x_mayor": x_mayor,
            "p_mayor": p_mayor,
            "s_esperado": s_esperado,
            "t_extra": t_extra,
            "p_condicional": p_cond_cociente,
            "p_atajo": p_cond_atajo,
        },
        "simulacion": {
            "n": n_sim,
            "media_empirica": media_emp,
            "mediana_empirica": mediana_emp,
            "p_menor_empirica": p_menor_emp,
            "p_mayor_empirica": p_mayor_emp,
            "histograma": histograma,
        },
        "x_max": x_max,
        "curva": curva,
    }


# =============================================================================
# 2. DISTRIBUCIÓN DE PARETO: Y ~ Pareto(x_m, alpha)
# =============================================================================

def pareto_pdf(x: float, xm: float, alpha: float) -> float:
    """Función de densidad f(x) = alpha * x_m^alpha / x^(alpha + 1) para x >= x_m."""
    if x < xm:
        return 0.0
    return (alpha * (xm ** alpha)) / (x ** (alpha + 1.0))


def pareto_cdf(x: float, xm: float, alpha: float) -> float:
    """Función acumulada F(x) = 1 - (x_m / x)^alpha."""
    if x < xm:
        return 0.0
    return 1.0 - (xm / x) ** alpha


def pareto_supervivencia(x: float, xm: float, alpha: float) -> float:
    """Función de supervivencia S(x) = P(X > x) = (x_m / x)^alpha."""
    if x < xm:
        return 1.0
    return (xm / x) ** alpha


def pareto_cuantil(p: float, xm: float, alpha: float) -> float:
    """Inversa de la CDF: x_p = x_m * (1 - p)^(-1 / alpha)."""
    p = min(max(p, 1e-6), 0.9999)
    return xm * ((1.0 - p) ** (-1.0 / alpha))


def pareto_momentos(xm: float, alpha: float) -> dict:
    """Calcula momentos verificando si existen según el índice de forma alpha."""
    mediana = xm * (2.0 ** (1.0 / alpha))
    media = (alpha * xm / (alpha - 1.0)) if alpha > 1.0 else None
    if alpha > 2.0:
        varianza = (alpha * (xm ** 2)) / (((alpha - 1.0) ** 2) * (alpha - 2.0))
        desviacion = math.sqrt(varianza)
    else:
        varianza = None
        desviacion = None

    if alpha <= 1.0:
        regimen = "Sin media ni varianza finitas (α ≤ 1)"
        regimen_nivel = "critico"
    elif alpha <= 2.0:
        regimen = "Media finita, varianza infinita (1 < α ≤ 2)"
        regimen_nivel = "alerta"
    else:
        regimen = "Media y varianza finitas (α > 2)"
        regimen_nivel = "finito"

    top_20 = (0.20 ** (1.0 - 1.0 / alpha)) if alpha > 1.0 else 1.0
    gini = (1.0 / (2.0 * alpha - 1.0)) if alpha > 1.0 else 1.0

    return {
        "media": media,
        "varianza": varianza,
        "desviacion": desviacion,
        "mediana": mediana,
        "regimen": regimen,
        "regimen_nivel": regimen_nivel,
        "top_20_concentracion": top_20,
        "gini": gini,
    }


def simular_pareto_desde_exponencial(xm: float, alpha: float, n: int = 1000) -> list[float]:
    """
    Transformación exacta entre distribuciones:
    Si X ~ Exp(alpha), entonces Y = x_m * exp(X) ~ Pareto(x_m, alpha).
    """
    exponenciales = simular_exponencial(alpha, n)
    return [xm * math.exp(x) for x in exponenciales]


def estimar_pareto_mle(datos: list[float]) -> dict:
    """
    Estimación por máxima verosimilitud (MLE) para una muestra Pareto:
        x_m_hat   = min(datos)
        alpha_hat = n / sum(ln(y_i / x_m_hat))
    """
    limpios = [float(v) for v in datos if float(v) > 0]
    if len(limpios) < 2:
        return {"error": "Ingresa al menos 2 valores numéricos positivos."}
    xm_hat = min(limpios)
    suma_logs = sum(math.log(y / xm_hat) for y in limpios)
    if suma_logs <= 0:
        return {"error": "Todos los valores son iguales; no se puede estimar α."}
    alpha_hat = len(limpios) / suma_logs
    return {
        "n": len(limpios),
        "xm_mle": xm_hat,
        "alpha_mle": alpha_hat,
        "media_muestral": sum(limpios) / len(limpios),
        "maximo_observado": max(limpios),
    }


def analizar_pareto(
    xm: float = 10.0,
    alpha: float = 2.5,
    umbral: float = 20.0,
    percentil: float = 0.95,
    n_sim: int = 1000,
) -> dict:
    xm = max(float(xm), 0.1)
    alpha = max(float(alpha), 0.35)
    umbral = max(float(umbral), xm)
    percentil = min(max(float(percentil), 0.05), 0.995)
    n_sim = max(50, min(int(n_sim), 20000))

    momentos = pareto_momentos(xm, alpha)
    p_superar = pareto_supervivencia(umbral, xm, alpha)
    valor_cuantil = pareto_cuantil(percentil, xm, alpha)

    muestras = simular_pareto_desde_exponencial(xm, alpha, n_sim)
    mle = estimar_pareto_mle(muestras)
    p_superar_emp = sum(1 for v in muestras if v > umbral) / len(muestras)

    x_max = max(xm * 5.2, umbral * 1.8, min(valor_cuantil * 1.25, xm * 12.0))
    n_pts = 160
    curva = []
    for i in range(n_pts):
        xv = xm + (x_max - xm) * i / (n_pts - 1)
        curva.append({
            "x": round(xv, 4),
            "pdf": pareto_pdf(xv, xm, alpha),
            "cdf": pareto_cdf(xv, xm, alpha),
            "surv": pareto_supervivencia(xv, xm, alpha),
        })

    lorenz = []
    for i in range(101):
        u = i / 100.0
        if alpha > 1.0:
            L = 1.0 - ((1.0 - u) ** (1.0 - 1.0 / alpha))
        else:
            L = 0.0 if u < 1.0 else 1.0
        lorenz.append({"u": round(u * 100, 1), "L": round(L * 100, 2)})

    return {
        "parametros": {"xm": xm, "alpha": alpha},
        "momentos": momentos,
        "calculos": {
            "umbral": umbral,
            "p_superar": p_superar,
            "percentil": percentil,
            "cuantil": valor_cuantil,
        },
        "simulacion_puente": {
            "n": n_sim,
            "p_superar_empirica": p_superar_emp,
            "mle": mle,
        },
        "x_max": x_max,
        "curva": curva,
        "lorenz": lorenz,
    }


# =============================================================================
# 3. COMPARACIÓN: COLA LIGERA (EXPONENCIAL) VS. COLA PESADA (PARETO)
# =============================================================================

def comparar_colas_misma_media(media: float = 2.0, xm: float = 1.0) -> dict:
    """
    Iguala la media μ > x_m de ambas distribuciones:
        lambda = 1 / μ
        alpha  = μ / (μ - x_m)
    """
    xm = max(float(xm), 0.1)
    media = max(float(media), xm + 0.15)
    lam = 1.0 / media
    alpha = media / (media - xm)

    umbrales = [
        round(xm * 2.5, 2),
        round(xm * 5.0, 2),
        round(xm * 10.0, 2),
        round(xm * 20.0, 2),
        round(xm * 40.0, 2),
    ]
    tabla = []
    for u in umbrales:
        se = exponencial_supervivencia(u, lam)
        sp = pareto_supervivencia(u, xm, alpha)
        razon = (sp / se) if se > 1e-300 else float("inf")
        tabla.append({
            "umbral": u,
            "s_exp": se,
            "s_par": sp,
            "razon": razon,
        })

    x_lin_max = xm * 24.0
    semi_log = [
        {
            "x": round(xm + (x_lin_max - xm) * i / 119.0, 4),
            "s_exp": exponencial_supervivencia(xm + (x_lin_max - xm) * i / 119.0, lam),
            "s_par": pareto_supervivencia(xm + (x_lin_max - xm) * i / 119.0, xm, alpha),
        }
        for i in range(120)
    ]

    log_min = math.log10(xm)
    log_max = math.log10(xm * 50.0)
    log_log = []
    for i in range(120):
        x = 10.0 ** (log_min + (log_max - log_min) * i / 119.0)
        log_log.append({
            "x": round(x, 4),
            "s_exp": exponencial_supervivencia(x, lam),
            "s_par": pareto_supervivencia(x, xm, alpha),
        })

    return {
        "media": media,
        "xm": xm,
        "lambda": lam,
        "alpha": alpha,
        "tabla": tabla,
        "semi_log": semi_log,
        "log_log": log_log,
    }


if __name__ == "__main__":
    exp_res = analizar_exponencial(media=10.0, x_menor=5.0, x_mayor=15.0, s_esperado=10.0)
    par_res = analizar_pareto(xm=10.0, alpha=2.5, umbral=20.0, percentil=0.95)
    comp = comparar_colas_misma_media(media=2.0, xm=1.0)

    print("Exponencial (μ=10): λ =", round(exp_res["parametros"]["lambda"], 3),
          "| P(X<=5) =", f"{exp_res['calculos']['p_menor']*100:.2f}%",
          "| P(X>15|X>10) =", f"{exp_res['calculos']['p_condicional']*100:.2f}%")
    print("Pareto (xm=10, α=2.5): E[X] =", round(par_res["momentos"]["media"], 2),
          "| P(X>20) =", f"{par_res['calculos']['p_superar']*100:.2f}%",
          "| x_0.95 =", round(par_res["calculos"]["cuantil"], 2))
    print("Comparación (μ=2): razón en x=20 ->", round(comp["tabla"][3]["razon"], 1), "x")
