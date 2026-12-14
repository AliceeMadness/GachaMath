# GachaMath

Gacha de matemáticas: abre sobres y colecciona matemáticos, teoremas, definiciones, conjeturas y los siete problemas del milenio.

## Arrancar

Solo hace falta Python 3.12 o posterior, sin instalar nada más:

```
python app.py
```

Abre <http://localhost:8000>. Las cuentas y las cartas de los jugadores se guardan en `gachamath.db`, que se crea solo. Haz copia de ese archivo si no quieres perder las partidas.

| Variable | Para qué sirve | Por defecto |
|---|---|---|
| `PORT` | Puerto | `8000` |
| `HOST` | `0.0.0.0` para que entren otros equipos de tu red | `127.0.0.1` |
| `GACHAMATH_DB` | Ruta de la base de datos | `gachamath.db` |
| `SUPABASE_URL` y `SUPABASE_SECRET_KEY` | Guardan las cuentas en Supabase (ver más abajo) | cuentas en local |
| `TRUST_PROXY` | `1` si hay un proxy delante que pone `X-Forwarded-For` y `X-Forwarded-Proto` | desactivado |

Las variables se pueden poner también en un archivo `.env` (copia `.env.example`). Ese archivo no se sube a GitHub.

Para publicarlo en internet usa un servidor WSGI de verdad, siempre con HTTPS y con disco persistente para la base de datos. En Linux, por ejemplo: `gunicorn --threads 8 app:application`. Usa un solo proceso: los límites de intentos se guardan en memoria.

## Cuentas con Supabase

Supabase Auth guarda los usuarios y las contraseñas. Las cartas, los sobres y los intercambios siguen en `gachamath.db`, porque las reglas las aplica este servidor.

1. Crea un proyecto en <https://supabase.com/dashboard>.
2. En **Authentication > Sign In / Providers**, deja activado **Email** y desactiva **Allow new users to sign up**. Las altas las hace solo este servidor.
3. En **Settings > API Keys**, copia la clave secreta (`sb_secret_...`). En **Connect**, copia la dirección del proyecto.
4. Copia `.env.example` como `.env` y pon los dos valores.
5. Comprueba la conexión con `python app.py --probar-supabase`. Crea una cuenta de prueba, entra y la borra.
6. Arranca con `python app.py`. Debe decir «Cuentas en Supabase».

Supabase exige un correo, así que el servidor usa uno interno, `usuario@gachamath.internal`, que no existe ni recibe nada. Las cuentas creadas antes en local se pasan a Supabase la primera vez que cada jugador entra.

La clave secreta da acceso total al proyecto: no la pongas nunca en `static/` ni la subas a GitHub. Si publicas la web, activa **Authentication > Rate Limits > Enable IP address forwarding** para que los límites de Supabase cuenten por jugador y no para todos a la vez.

## Reglas

- Un sobre cada 5 minutos, hasta 20 acumulados. Las cuentas nuevas empiezan con 10.
- Cada sobre trae 5 cartas, y la quinta es siempre Rare o mejor.
- Rarezas, de mayor a menor: Legendary, Mythic, Epic, Ultrarare, Rare y Common. Las Legendary son los problemas del milenio.

- Para intercambiar, los dos jugadores necesitan 3 días de antigüedad y 30 sobres abiertos; un lado no puede valer más de 3 veces lo que el otro, y hay un máximo de 5 intercambios al día. Así no compensa crear cuentas falsas para pasarse cartas.
- Los logros cuentan las cartas que salen en tus sobres, no las que recibes.

Los tiempos y límites están al principio de `gacha/game.py`, junto con las misiones. Las probabilidades y los puntos están en `gacha/cards.py`.

## Añadir o cambiar cartas

Edita los archivos de `data/` y reinicia el servidor. Cada línea es una carta y las líneas `= Rareza` marcan dónde empieza cada rareza. Para cambiar una carta de rareza, mueve su línea.

El nombre identifica a la carta en las colecciones: si cambias el nombre de una carta publicada, quienes la tenían dejan de verla.

La explicación larga de cada carta sale de la Wikipedia en español: `python tools/descargar_explicaciones.py` baja las que falten a `data/explicaciones.json`. Para escribir una tú, añádela a `data/explicaciones_propias.txt`, que tiene prioridad.

Para bajar los retratos de matemáticos nuevos: `pip install pillow` y `python tools/descargar_retratos.py`. Los que no tienen imagen libre usan un dibujo generado.

## Pruebas

```
python tests/test_game.py
python tests/test_seguridad.py
```

## Créditos

Retratos de Wikimedia Commons, con autor y licencia en `data/creditos.json` y en la ficha de cada carta. Explicaciones adaptadas de la Wikipedia en español (CC BY-SA 4.0), con enlace al artículo en cada carta. Fórmulas con KaTeX (MIT). Tipografías Jost y Libre Caslon Text (SIL OFL).
