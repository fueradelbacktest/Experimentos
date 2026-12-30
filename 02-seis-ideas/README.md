# Experimento 2: seis ideas antes de programar un bot

Un bot sin stop ganó 73 operaciones seguidas. La número 74 sigue abierta catorce años después y llegó a perder lo mismo que 143 ganancias juntas.

## Qué hace

| Archivo | Prueba |
| --- | --- |
| `0_revisar_datos.py` | Busca duplicados, velas incoherentes, huecos y saltos en los CSV |
| `1_stop.py` | Entradas al azar en EURUSD: sin stop, y con un stop fijo moviendo solo el take profit |
| `2_atr.py` | Oro: stop fijo de 10 dólares contra stop de un ATR, año a año |
| `3_complejidad.py` | Ruptura de rango en 11 mercados y 66 variantes, añadiendo filtros elegidos en el backtest (primer 60 % del histórico) |
| `4_muestra.py` | Cuántos bots sin ventaja parecen buenos según su número de operaciones |
| `5a_bots.py` y `5b_carteras.py` | Tres bots parecidos contra tres descorrelacionados, elegidos con datos anteriores a 2019 |
| `6_datos_defectuosos.py` | El mismo bot con datos limpios y con 40 velas estropeadas |

## Resultados

| Idea | Resultado |
| --- | --- |
| 1. Stop antes que take profit | Con el mismo stop, el acierto va del 80 % al 25 % según el objetivo, y la media por operación se queda prácticamente en cero |
| 2. ATR antes que pips fijos | Un stop de 10 dólares en el oro salta el 2 % de las veces en 2004 y el 76 % en 2025. El de un ATR, entre el 10 % y el 14 % todos los años |
| 3. Sencillo antes que complejo | Profit factor de 1,00 a 2,25 en el backtest con seis filtros. Fuera de muestra, 1,10 |
| 4. Unas 500 operaciones | Bots sin ventaja con profit factor de 1,3 o más: 28 % con 30 operaciones, 10 % con 100 y 0,2 % con 500 |
| 5. Descorrelacionar | Correlación de los bots parecidos: 0,37 en semanas normales y 0,58 en las más volátiles. En la cartera mezclada: −0,04 y 0,32 |
| 6. Datos de calidad | 40 velas falsas entre 108.859 llevan el profit factor de 0,96 a 1,59 |

Las cifras completas están en [resultados.json](resultados.json).

## Cómo ejecutarlo

Los precios no se incluyen. Hacen falta CSV de velas de una hora con las columnas `Date,Time,Open,High,Low,Close` (fecha `20080107`, hora `00:00:00`), uno por mercado: AUDCAD, EURGBP, EURUSD, GBPJPY, GBPUSD, GER40, US100, US30, USDCAD, USDJPY y XAUUSD.

```
python experimento.py                         # con los CSV en la carpeta datos
DATOS=/ruta/a/tus/csv python experimento.py   # con los CSV en otra carpeta
```

Con precios de otro proveedor las cifras cambiarán un poco.

## Límites

- No se incluyen comisiones, spread ni deslizamiento.
- Si el stop y el objetivo caen en la misma vela, cuenta el stop.
- Los datos de 2025 llegan hasta julio.
- La caída máxima de las dos carteras de la idea 5 es parecida (8,2 y 7,4): mezclar bots suaviza los golpes, no los evita.
- El efecto de las velas falsas depende del bot. Con entradas más cercanas al precio es mucho menor.
