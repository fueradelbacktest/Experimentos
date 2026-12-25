"""Experimento 1 de Fuera del Backtest: sobreoptimización.

Genera un mercado al azar (sin tendencia ni memoria), prueba 1.000 estrategias
de cruce de medias con parámetros aleatorios, elige la mejor en el backtest y
mira qué hace en los años que no había visto. Después repite todo el proceso
en 200 mercados distintos.

En un mercado así ninguna estrategia puede tener ventaja: lo que gane, lo gana
por suerte. Eso permite ver cuánto "rinde" el simple hecho de buscar mucho.

Uso:
    python experimento.py                  # reproduce las cifras del vídeo
    python experimento.py --semilla 7      # otro mercado, otro resultado
    python experimento.py --mercados 50    # menos repeticiones, más rápido

Contenido educativo. No es una recomendación de inversión.
"""

import argparse
import json
from pathlib import Path

import numpy as np

N_ESTRATEGIAS = 1000
CALENTAMIENTO = 300    # barras previas para que todas las medias existan
N_DIAS = 2520          # 10 años de sesiones
CORTE = 1764           # 7 años de backtest; los 3 restantes, fuera de muestra
VOL_DIARIA = 0.01      # volatilidad diaria del 1 %, sin deriva
ANUAL = np.sqrt(252)


def crear_mercado(rng):
    """Rendimientos diarios al azar y su log-precio acumulado."""
    r = rng.normal(0.0, VOL_DIARIA, CALENTAMIENTO + N_DIAS)
    return r, np.cumsum(r)


def crear_estrategias(rng, n=N_ESTRATEGIAS):
    """n cruces de medias distintos: (media rápida, media lenta, dirección)."""
    vistas, salida = set(), []
    while len(salida) < n:
        rapida = int(rng.integers(2, 61))
        lenta = int(rng.integers(rapida + 5, 301))
        direccion = int(rng.choice([1, -1]))   # 1 sigue la tendencia, -1 va en contra
        clave = (rapida, lenta, direccion)
        if clave not in vistas:
            vistas.add(clave)
            salida.append(clave)
    return salida


def media_movil(x, n):
    c = np.cumsum(np.insert(x, 0, 0.0))
    out = np.full(len(x), np.nan)
    out[n - 1:] = (c[n:] - c[:-n]) / n
    return out


def simular(r, logp, estrategias):
    """Resultado diario de cada estrategia (una fila por estrategia)."""
    cache = {}

    def mm(n):
        if n not in cache:
            cache[n] = media_movil(logp, n)
        return cache[n]

    pnl = np.empty((len(estrategias), N_DIAS))
    for i, (rapida, lenta, direccion) in enumerate(estrategias):
        senal = direccion * np.sign(mm(rapida) - mm(lenta))
        posicion = np.roll(senal, 1)           # la señal de hoy se opera mañana
        pnl[i] = (posicion * r)[CALENTAMIENTO:]
    return pnl


def sharpe(x):
    return x.mean(axis=-1) / x.std(axis=-1, ddof=1) * ANUAL


def caida_maxima(x):
    curva = np.cumsum(x)
    return float(np.max(np.maximum.accumulate(curva) - curva))


def pct(x, decimales=1):
    return round(100 * float(x), decimales)


def experimento_principal(semilla):
    rng = np.random.default_rng(semilla)
    r, logp = crear_mercado(rng)
    estrategias = crear_estrategias(rng)
    pnl = simular(r, logp, estrategias)
    dentro, fuera = pnl[:, :CORTE], pnl[:, CORTE:]
    sh_dentro, sh_fuera = sharpe(dentro), sharpe(fuera)
    ret_dentro = np.expm1(dentro.sum(axis=1))
    ret_fuera = np.expm1(fuera.sum(axis=1))

    mejor = int(np.argmax(sh_dentro))
    top10 = np.argsort(-sh_dentro)[:10]
    rapida, lenta, direccion = estrategias[mejor]
    return {
        "semilla": semilla,
        "mejor": {
            "media_rapida": rapida,
            "media_lenta": lenta,
            "modo": "tendencia" if direccion == 1 else "contraria",
            "rentabilidad_backtest_pct": pct(ret_dentro[mejor]),
            "rentabilidad_anual_backtest_pct": pct(np.exp(dentro[mejor].sum() / 7) - 1),
            "sharpe_backtest": round(float(sh_dentro[mejor]), 2),
            "caida_maxima_backtest_pct": pct(1 - np.exp(-caida_maxima(dentro[mejor]))),
            "rentabilidad_fuera_pct": pct(ret_fuera[mejor]),
            "sharpe_fuera": round(float(sh_fuera[mejor]), 2),
            "caida_maxima_fuera_pct": pct(1 - np.exp(-caida_maxima(fuera[mejor]))),
        },
        "poblacion": {
            "pct_ganadoras_backtest": pct((ret_dentro > 0).mean()),
            "sharpe_backtest_mediana": round(float(np.median(sh_dentro)), 2),
            "n_con_sharpe_backtest_mayor_0_5": int((sh_dentro > 0.5).sum()),
        },
        "diez_mejores": {
            "ganadoras_fuera": int((ret_fuera[top10] > 0).sum()),
            "sharpe_backtest_medio": round(float(sh_dentro[top10].mean()), 2),
            "sharpe_fuera_medio": round(float(sh_fuera[top10].mean()), 2),
        },
    }


def repeticion(n_mercados):
    """Repite el experimento en n mercados y guarda solo la mejor de cada uno."""
    sh_d, sh_f, ret_d, ret_f = [], [], [], []
    for m in range(n_mercados):
        rng = np.random.default_rng(1000 + m)
        r, logp = crear_mercado(rng)
        pnl = simular(r, logp, crear_estrategias(rng))
        dentro, fuera = pnl[:, :CORTE], pnl[:, CORTE:]
        s = sharpe(dentro)
        j = int(np.argmax(s))
        sh_d.append(float(s[j]))
        sh_f.append(float(sharpe(fuera[j])))
        ret_d.append(float(np.expm1(dentro[j].sum())))
        ret_f.append(float(np.expm1(fuera[j].sum())))
    sh_d, sh_f, ret_d, ret_f = map(np.array, (sh_d, sh_f, ret_d, ret_f))
    return {
        "n_mercados": n_mercados,
        "sharpe_backtest_medio": round(float(sh_d.mean()), 2),
        "sharpe_fuera_medio": round(float(sh_f.mean()), 2),
        "rentabilidad_backtest_media_pct": pct(ret_d.mean()),
        "rentabilidad_fuera_media_pct": pct(ret_f.mean()),
        "rentabilidad_fuera_mediana_pct": pct(np.median(ret_f)),
        "pct_mejor_gana_fuera": pct((ret_f > 0).mean()),
        "pct_mejor_con_sharpe_backtest_mayor_0_5": pct((sh_d > 0.5).mean()),
    }


def sin_cero_negativo(o):
    """Evita que un valor redondeado a cero aparezca como -0.0."""
    if isinstance(o, dict):
        return {k: sin_cero_negativo(v) for k, v in o.items()}
    if isinstance(o, float) and o == 0:
        return 0.0
    return o


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--semilla", type=int, default=20261225)
    ap.add_argument("--mercados", type=int, default=200)
    ap.add_argument("--salida", type=Path, default=Path(__file__).with_name("resultados.json"))
    args = ap.parse_args()

    res = experimento_principal(args.semilla)
    res["repeticion"] = repeticion(args.mercados)
    res = sin_cero_negativo(res)
    args.salida.write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    m, rep = res["mejor"], res["repeticion"]
    print(f"Mejor de {N_ESTRATEGIAS}: medias {m['media_rapida']}/{m['media_lenta']} ({m['modo']})")
    print(f"  Backtest (7 años):         {m['rentabilidad_backtest_pct']:+.1f} %  Sharpe {m['sharpe_backtest']}")
    print(f"  Fuera de muestra (3 años): {m['rentabilidad_fuera_pct']:+.1f} %  Sharpe {m['sharpe_fuera']}")
    print(f"En {rep['n_mercados']} mercados, la mejor del backtest gana fuera de muestra "
          f"el {rep['pct_mejor_gana_fuera']} % de las veces.")
    print(f"Resultados guardados en {args.salida}")


if __name__ == "__main__":
    main()
