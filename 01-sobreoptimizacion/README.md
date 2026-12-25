# Experimento 1: sobreoptimización

La mejor de 1.000 estrategias ganó un 196,7 % en el backtest y un −0,1 % fuera de muestra, en un mercado simulado donde ninguna estrategia puede tener ventaja.

## Qué hace

1. Genera 10 años de precios diarios al azar, sin tendencia ni memoria (volatilidad diaria del 1 %).
2. Prueba 1.000 cruces de medias móviles con parámetros aleatorios: media rápida de 2 a 60 días, media lenta hasta 300, a favor o en contra de la tendencia.
3. Elige la estrategia con mejor ratio de Sharpe en los primeros 7 años (el backtest).
4. Mira qué hace esa estrategia en los 3 años siguientes, que no había visto (fuera de muestra).
5. Repite todo el proceso en 200 mercados aleatorios distintos.

## Resultados

| Medida | Backtest (7 años) | Fuera de muestra (3 años) |
| --- | --- | --- |
| Rentabilidad de la mejor estrategia | +196,7 % | −0,1 % |
| Ratio de Sharpe de la mejor | 0,98 | 0,00 |
| Caída máxima de la mejor | 25,1 % | 22,5 % |
| Sharpe medio de las diez mejores | 0,88 | 0,05 |
| 200 mercados: rentabilidad media de la mejor | +162,3 % | +2,0 % |
| 200 mercados: Sharpe medio de la mejor | 0,85 | −0,04 |

En el backtest gana el 50,7 % de las 1.000 estrategias, y 108 superan un Sharpe de 0,5. De las diez mejores, cinco ganan fuera de muestra y cinco pierden. En los 200 mercados, la mejor del backtest acaba en positivo fuera de muestra el 48 % de las veces.

Las cifras completas están en [resultados.json](resultados.json).

## Cómo ejecutarlo

```
python experimento.py                  # reproduce las cifras de arriba
python experimento.py --semilla 7      # otro mercado, otro resultado
python experimento.py --mercados 50    # menos repeticiones, más rápido
```

## Límites

- Los datos son simulados, no de un mercado real. Es deliberado: así se sabe de antemano que no hay ventaja.
- No se incluyen comisiones ni deslizamiento.
- Todas las estrategias son de la misma familia, así que muchas se parecen entre sí.
