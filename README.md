# Fuera del Backtest

Código de los experimentos del canal de YouTube **Fuera del Backtest**: cada vídeo, un experimento de trading algorítmico.

Aquí no hay señales ni estrategias para operar. Hay pruebas reproducibles sobre por qué tantas estrategias que brillan en un backtest fallan fuera de él: sobreoptimización, sesgos, costes y gestión del riesgo.

## Experimentos

| N.º | Tema | Carpeta |
| --- | --- | --- |
| 1 | Sobreoptimización: la mejor de 1.000 estrategias al azar | [01-sobreoptimizacion](01-sobreoptimizacion) |
| 2 | Seis ideas antes de programar un bot | [02-seis-ideas](02-seis-ideas) |

## Cómo ejecutarlos

Hace falta Python 3.9 o superior.

```
pip install -r requirements.txt
python 01-sobreoptimizacion/experimento.py
```

Cada experimento escribe sus cifras en un archivo `resultados.json` dentro de su carpeta. Cambia la semilla y compruébalo por tu cuenta.

## Licencia

El código se publica bajo la [licencia MIT](LICENSE): puedes usarlo, modificarlo y compartirlo libremente, citando su origen.

## Aviso

Contenido exclusivamente educativo. No es asesoramiento financiero ni una recomendación de inversión. Operar en los mercados conlleva riesgo de pérdida.
