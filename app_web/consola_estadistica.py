"""
Programa interactivo de consola: Distribución Exponencial y Distribución de Pareto.
Estadística — UTP 2026 (Mariano Alejandro Orrego Zapata y Felipe Ladino).

Características:
  - 100% biblioteca estándar de Python (sin librerías externas).
  - Salida de texto limpia sin bordes ASCII decorativos, pensada para funcionar
    con el Narrador de Windows, NVDA y JAWS.
  - Modo opcional de lectura en voz alta nativa de Windows (System.Speech).

Uso:
    python consola_estadistica.py
    python consola_estadistica.py --voz
"""

import argparse
import os
import platform
import subprocess
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import modelo_estadistico as mod

VOZ_ACTIVA = False


def hablar_windows(texto: str) -> None:
    """Lee un texto en voz alta usando el sintetizador nativo de Windows (si VOZ_ACTIVA)."""
    if not VOZ_ACTIVA or platform.system() != "Windows":
        return
    limpio = texto.replace("'", " ").replace("\n", ". ").strip()
    if not limpio:
        return
    ps_cmd = (
        "Add-Type -AssemblyName System.Speech; "
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
        "$v = $s.GetInstalledVoices() | Where-Object { $_.VoiceInfo.Culture.Name -like 'es*' } | Select-Object -First 1; "
        "if ($v) { $s.SelectVoice($v.VoiceInfo.Name) }; "
        f"$s.Speak('{limpio}')"
    )
    try:
        subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_cmd],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )
    except Exception:
        pass


def mostrar(texto: str, leer: bool = False) -> None:
    print(texto, flush=True)
    if leer:
        hablar_windows(texto)


def fmt_pct(prob: float) -> str:
    pct = prob * 100.0
    if pct == 0.0:
        return "0%"
    if pct < 0.0001:
        return f"{pct:.1e}%"
    if pct < 0.01:
        return f"{pct:.4f}%"
    return f"{pct:.2f}%"


def leer_texto(etiqueta: str, defecto: str) -> str:
    try:
        val = input(f"{etiqueta} [Enter para usar {defecto}]: ").strip()
    except EOFError:
        return defecto
    return val if val else defecto


def leer_float(etiqueta: str, defecto: float, minimo: float | None = None) -> float:
    while True:
        try:
            raw = input(f"{etiqueta} [Enter para usar {defecto}]: ").strip().replace(",", ".")
        except EOFError:
            return defecto
        if not raw:
            return defecto
        try:
            val = float(raw)
            if minimo is not None and val < minimo:
                mostrar(f"El valor debe ser mayor o igual a {minimo}. Intenta de nuevo.", leer=True)
                continue
            return val
        except ValueError:
            mostrar("Entrada no válida. Escribe un número.", leer=True)


def leer_int(etiqueta: str, defecto: int, minimo: int = 1, maximo: int = 20000) -> int:
    while True:
        try:
            raw = input(f"{etiqueta} [Enter para usar {defecto}]: ").strip()
        except EOFError:
            return defecto
        if not raw:
            return defecto
        try:
            val = int(raw)
            if val < minimo or val > maximo:
                mostrar(f"Escribe un entero entre {minimo} y {maximo}.", leer=True)
                continue
            return val
        except ValueError:
            mostrar("Entrada no válida. Escribe un número entero.", leer=True)


def modulo_exponencial() -> None:
    mostrar("")
    mostrar("Módulo 1: Distribución Exponencial.", leer=True)
    mostrar("Elige el modo de entrada:")
    mostrar("1. Ingresar parámetros propios")
    mostrar("2. Cargar ejemplo Soporte técnico (media 10 minutos)")
    mostrar("3. Cargar ejemplo Sensor industrial (media 24 meses)")
    modo = leer_texto("Opción", "1")

    if modo == "2":
        unidad, media, x1, x2, s, p_pct, n_sim = "min", 10.0, 5.0, 15.0, 10.0, 90.0, 1000
    elif modo == "3":
        unidad, media, x1, x2, s, p_pct, n_sim = "meses", 24.0, 6.0, 36.0, 12.0, 90.0, 1000
    else:
        unidad = leer_texto("Unidad de tiempo", "min")
        media = leer_float("Promedio entre eventos mu", 8.0, minimo=0.1)
        x1 = leer_float(f"Límite inferior x1 en {unidad}", 4.0, minimo=0.0)
        x2 = leer_float(f"Límite superior x2 en {unidad}", 12.0, minimo=0.0)
        s = leer_float(f"Tiempo ya transcurrido s para falta de memoria en {unidad}", 6.0, minimo=0.0)
        p_pct = leer_float("Percentil a calcular (porcentaje entre 1 y 99)", 90.0, minimo=1.0)
        p_pct = min(p_pct, 99.9)
        n_sim = leer_int("Número de muestras para simulación Monte Carlo", 1000, minimo=50, maximo=20000)

    res = mod.analizar_exponencial(media=media, x_menor=x1, x_mayor=x2, s_esperado=s, n_sim=n_sim)
    lam = res["parametros"]["lambda"]
    a, b = min(x1, x2), max(x1, x2)
    p_intervalo = mod.exponencial_cdf(b, lam) - mod.exponencial_cdf(a, lam)
    cuantil_p = mod.exponencial_cuantil(p_pct / 100.0, lam)

    lineas = [
        "",
        f"Resultados de Distribución Exponencial (media {media} {unidad}, tasa lambda {lam:.4f} por {unidad}):",
        f"Mediana: {res['momentos']['mediana']:.2f} {unidad}. Desviación estándar: {res['momentos']['desviacion']:.2f} {unidad}.",
        f"Probabilidad de X menor o igual a {x1} {unidad}: {fmt_pct(res['calculos']['p_menor'])}.",
        f"Probabilidad de X mayor a {x2} {unidad}: {fmt_pct(res['calculos']['p_mayor'])}.",
        f"Probabilidad en el intervalo entre {a} y {b} {unidad}: {fmt_pct(p_intervalo)}.",
        f"Percentil {p_pct:.0f}: {cuantil_p:.2f} {unidad}.",
        f"Falta de memoria: dado que ya pasaron {s} {unidad}, la probabilidad de superar {x2} {unidad} es {fmt_pct(res['calculos']['p_condicional'])} (equivale a esperar {res['calculos']['t_extra']:.1f} {unidad} adicionales desde cero).",
        f"Simulación Monte Carlo con {n_sim} muestras: media empírica {res['simulacion']['media_empirica']:.2f} {unidad}, mediana empírica {res['simulacion']['mediana_empirica']:.2f} {unidad}, frecuencia menor o igual a {x1} igual a {fmt_pct(res['simulacion']['p_menor_empirica'])}, mayor a {x2} igual a {fmt_pct(res['simulacion']['p_mayor_empirica'])}.",
    ]
    salida = "\n".join(lineas)
    mostrar(salida, leer=True)


def modulo_pareto() -> None:
    mostrar("")
    mostrar("Módulo 2: Distribución de Pareto.", leer=True)
    mostrar("Elige el modo de entrada:")
    mostrar("1. Ingresar parámetros propios")
    mostrar("2. Cargar ejemplo Siniestros de seguros (xm 10, alfa 2.5)")
    mostrar("3. Cargar ejemplo Principio 80/20 (xm 2, alfa 1.16)")
    modo = leer_texto("Opción", "1")

    if modo == "2":
        unidad, xm, alpha, umbral, pct = "M COP", 10.0, 2.5, 20.0, 95.0
    elif modo == "3":
        unidad, xm, alpha, umbral, pct = "M COP", 2.0, 1.16, 10.0, 95.0
    else:
        unidad = leer_texto("Unidad de medida", "M COP")
        xm = leer_float(f"Umbral mínimo xm en {unidad}", 5.0, minimo=0.1)
        alpha = leer_float("Índice de forma alfa", 2.2, minimo=0.35)
        umbral = leer_float(f"Valor crítico u en {unidad}", max(15.0, xm * 2.0), minimo=xm)
        pct = leer_float("Percentil de reserva (entre 50 y 99)", 95.0, minimo=50.0)
        pct = min(pct, 99.5)

    res = mod.analizar_pareto(xm=xm, alpha=alpha, umbral=umbral, percentil=pct / 100.0, n_sim=1000)
    m = res["momentos"]
    media_txt = f"{m['media']:.2f} {unidad}" if m["media"] is not None else "infinita (diverge porque alfa es menor o igual a 1)"
    sd_txt = f"{m['desviacion']:.2f} {unidad}" if m["desviacion"] is not None else "infinita (varianza diverge porque alfa es menor o igual a 2)"
    p_intervalo = mod.pareto_cdf(umbral, xm, alpha)
    mle = res["simulacion_puente"]["mle"]

    lineas = [
        "",
        f"Resultados de Distribución de Pareto (xm igual a {xm} {unidad}, alfa igual a {alpha}):",
        f"Régimen de momentos: {m['regimen']}.",
        f"Media esperada: {media_txt}.",
        f"Desviación estándar: {sd_txt}.",
        f"Mediana: {m['mediana']:.2f} {unidad}.",
        f"Probabilidad de estar entre {xm} y {umbral} {unidad}: {fmt_pct(p_intervalo)}.",
        f"Probabilidad de superar {umbral} {unidad}: {fmt_pct(res['calculos']['p_superar'])}.",
        f"Percentil {pct:.0f}: {res['calculos']['cuantil']:.2f} {unidad}.",
        f"Concentración de Lorenz: el 20 por ciento superior concentra el {m['top_20_concentracion'] * 100:.1f} por ciento del total. Índice de Gini: {m['gini']:.2f}.",
        f"Simulación puente desde Exponencial (1000 muestras): probabilidad empírica de superar {umbral} igual a {fmt_pct(res['simulacion_puente']['p_superar_empirica'])}, alfa estimado por MLE igual a {mle['alpha_mle']:.3f}.",
    ]
    salida = "\n".join(lineas)
    mostrar(salida, leer=True)


def modulo_mle() -> None:
    mostrar("")
    mostrar("Módulo 3: Estimador por Máxima Verosimilitud (MLE) para Pareto.", leer=True)
    defecto = "10.4, 11.8, 12.1, 14.5, 16.2, 19.8, 24.0, 31.5, 48.2"
    raw = leer_texto("Ingresa datos positivos separados por coma", defecto)
    datos = []
    for parte in raw.replace(";", ",").split(","):
        p = parte.strip()
        if not p:
            continue
        try:
            v = float(p)
            if v > 0:
                datos.append(v)
        except ValueError:
            pass

    out = mod.estimar_pareto_mle(datos)
    if "error" in out:
        mostrar(f"Error: {out['error']}", leer=True)
        return

    lineas = [
        "",
        f"Resultados MLE con {out['n']} observaciones:",
        f"Mínimo estimado xm: {out['xm_mle']:.2f}.",
        f"Índice de forma alfa estimado: {out['alpha_mle']:.3f}.",
        f"Media muestral: {out['media_muestral']:.2f}. Valor máximo observado: {out['maximo_observado']:.2f}.",
    ]
    mostrar("\n".join(lineas), leer=True)


def modulo_comparar() -> None:
    mostrar("")
    mostrar("Módulo 4: Comparación de colas con igual media.", leer=True)
    mostrar("1. Ingresar media y mínimo propios")
    mostrar("2. Cargar ejemplo Misma media mu igual a 2")
    mostrar("3. Cargar ejemplo Picos de red (mu igual a 3.5)")
    modo = leer_texto("Opción", "2")

    if modo == "2":
        media, xm = 2.0, 1.0
    elif modo == "3":
        media, xm = 3.5, 1.0
    else:
        xm = leer_float("Mínimo xm de Pareto", 1.0, minimo=0.1)
        media = leer_float(f"Media compartida mu (mayor a {xm + 0.15:.2f})", max(2.5, xm + 1.0), minimo=xm + 0.15)

    res = mod.comparar_colas_misma_media(media=media, xm=xm)
    lineas = [
        "",
        f"Comparación con media compartida {res['media']}: Exponencial con lambda {res['lambda']:.3f} frente a Pareto con xm {res['xm']} y alfa {res['alpha']:.2f}.",
    ]
    for row in res["tabla"]:
        r = row["razon"]
        razon_txt = f"{round(r)} veces mayor en Pareto" if r >= 10 else f"{r:.2f} veces"
        lineas.append(
            f"Umbral x igual a {row['umbral']}: Exponencial {fmt_pct(row['s_exp'])}, Pareto {fmt_pct(row['s_par'])}, razón {razon_txt}."
        )
    mostrar("\n".join(lineas), leer=True)


def mostrar_ayuda_accesibilidad() -> None:
    texto = (
        "\nAyuda de accesibilidad:\n"
        "Esta consola no usa cajas ni líneas decorativas para que el Narrador de Windows, NVDA o JAWS lean cada resultado sin ruido.\n"
        "Si ya usas el Narrador de Windows (Ctrl + Windows + Enter), deja la voz interna apagada para evitar doble audio.\n"
        "Si no tienes un lector de pantalla activo, puedes activar la voz interna de Windows con la opción 5 del menú principal.\n"
        "En la página web puedes navegar por las pestañas usando Tab y las flechas izquierda o derecha, y pulsar el botón Leer resultados."
    )
    mostrar(texto, leer=True)


def main() -> None:
    global VOZ_ACTIVA
    parser = argparse.ArgumentParser(description="Consola accesible · Distribución Exponencial y Pareto")
    parser.add_argument("--voz", action="store_true", help="Activar lectura por voz nativa de Windows desde el inicio")
    args = parser.parse_args()
    VOZ_ACTIVA = bool(args.voz)

    mostrar("Calculadora estadística de Distribución Exponencial y Distribución de Pareto.", leer=True)
    mostrar("Estadística, UTP 2026. Mariano Alejandro Orrego Zapata y Felipe Ladino.")

    while True:
        estado_voz = "Activada" if VOZ_ACTIVA else "Desactivada"
        mostrar("")
        mostrar("Menú principal:")
        mostrar("1. Distribución Exponencial (probabilidades, intervalo, falta de memoria y Monte Carlo)")
        mostrar("2. Distribución de Pareto (momentos, cola pesada, percentil, Lorenz y Gini)")
        mostrar("3. Estimador MLE de Pareto con datos numéricos")
        mostrar("4. Comparación de colas Exponencial frente a Pareto con igual media")
        mostrar(f"5. Voz hablada de Windows en consola (actualmente: {estado_voz})")
        mostrar("6. Ayuda para uso con Narrador de Windows")
        mostrar("0. Salir")

        try:
            opcion = input("Elige una opción (0 a 6): ").strip()
        except (EOFError, KeyboardInterrupt):
            mostrar("\nPrograma finalizado.")
            break

        if opcion == "1":
            modulo_exponencial()
        elif opcion == "2":
            modulo_pareto()
        elif opcion == "3":
            modulo_mle()
        elif opcion == "4":
            modulo_comparar()
        elif opcion == "5":
            VOZ_ACTIVA = not VOZ_ACTIVA
            msg = "Voz hablada de Windows activada." if VOZ_ACTIVA else "Voz hablada de Windows desactivada."
            mostrar(msg, leer=VOZ_ACTIVA)
        elif opcion == "6":
            mostrar_ayuda_accesibilidad()
        elif opcion == "0":
            mostrar("Hasta luego.", leer=True)
            break
        else:
            mostrar("Opción no reconocida. Escribe un número del 0 al 6.", leer=True)


if __name__ == "__main__":
    main()
