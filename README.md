# GachaMath

Gacha de matemáticas: abre sobres y colecciona matemáticos, teoremas, definiciones, conjeturas, los siete problemas del milenio y tres legendarias más: Claude, ChatGPT y Lean.

**Juega en <https://aliceemadness.github.io/GachaMath/>**

La web es una página estática que se publica con GitHub Pages. Las cuentas, las colecciones y las reglas están en Supabase.

## Cómo está montado

| Carpeta | Qué contiene |
|---|---|
| `docs/` | La web, tal como la publica GitHub Pages |
| `data/` | Las cartas, sus explicaciones y los créditos de los retratos |
| `supabase/` | `instalar.sql`, con las tablas y las reglas del juego (se genera desde `plantilla.sql`) |
| `tools/` | Reglas del juego y programas para generar la web y bajar textos y retratos |
| `tests/` | Pruebas, incluidos los intentos de hacer trampas |

El navegador no puede leer ni escribir ninguna tabla. Solo puede llamar a unas pocas funciones de la base de datos, que deciden los sorteos, el reloj de los sobres y los intercambios. Cambiar el código de la página no da cartas ni sobres.

## Puesta en marcha

1. **Base de datos.** En Supabase, abre **SQL Editor**, pega `supabase/instalar.sql` entero y pulsa **Run**. Se puede repetir sin perder colecciones.
   Después, pega y ejecuta `supabase/secreto.sql` (ver «Puzles» más abajo): sin él, el Puzle sale como «llega pronto».
2. **Registro.** En **Authentication > Sign In / Providers**, activa **Allow new users to sign up**, desactiva **Confirm email** y guarda. Deja el proveedor **Email** activado, con 8 caracteres de contraseña como mínimo.
3. **Clave pública.** En **Settings > API Keys**, copia la clave `sb_publishable_...` en `docs/js/config.js`. Es pública por diseño. La clave secreta (`sb_secret_...`) no se usa y no debe aparecer nunca en este repositorio.
4. **Pages.** En GitHub, **Settings > Pages**: «Deploy from a branch», rama `main`, carpeta `/docs`.

Supabase exige un correo, así que cada cuenta usa uno interno, `usuario@gachamath.internal`, que no existe ni recibe nada. La base de datos rechaza cualquier otro. Como no hay correo, una contraseña olvidada no se puede recuperar desde la web; puedes cambiarla tú desde el panel de Supabase.

## Reglas

- Un sobre cada 5 minutos (4 los sábados y domingos, en hora de España), hasta 20 acumulados. Las cuentas nuevas empiezan con 10.
- Racha diaria: el día n seguido se recogen n sobres, hasta 7. Saltarse un día la reinicia.
- Cada sobre trae 5 cartas, y la quinta es siempre Rara o mejor.
- Rarezas, de mayor a menor: Legendaria, Mítica, Épica, Ultrarara, Rara y Común. Las Legendarias son los siete problemas del milenio y cuatro máquinas que demuestran: Claude, ChatGPT, Gemini y Lean.
- Si pasan 20 sobres seguidos sin Mítica ni Legendaria, el siguiente trae una seguro: Legendaria el 5 % de las veces y Mítica el resto.
- Cualquier carta puede salir en versión holo, 1 de cada 20 veces. Vale 10 veces más.
- Con 6 copias normales de una carta, 5 se cambian por una holo.
- Las minicolecciones (todas las cartas de una categoría, de un campo o de un grupo de la ANEM) dan sobres una vez, según su tamaño.
- Las cartas de la ANEM están en `data/anem.txt`: la cuarta columna son sus grupos (`jda-2026`, `comite-liga`...), que se definen en `GROUPS` de `tools/cartas.py`. Sus explicaciones están en `data/explicaciones_anem.txt` los logotipos en `data/logos/` y las fotos de las Juntas, ya recortadas en círculo, en `data/fotos/<id>.png`.
- La Ultralegendaria, «Matemáticas», solo puede salir a quien tiene todas las demás cartas: en la quinta carta de 1 de cada 500 sobres. Vale 25.000 puntos y no se puede intercambiar.
- Para intercambiar, los dos jugadores necesitan 12 horas de antigüedad y 30 sobres abiertos; un lado no puede valer más de 20 veces lo que el otro, hay un máximo de 5 intercambios al día y, con la misma persona, uno cada 3 días. Así no compensa crear cuentas falsas para pasarse cartas.
- Los logros cuentan las cartas que salen en tus sobres, no las que recibes.
- En el Mercado cada jugador puede tener 5 peticiones abiertas de cartas que le faltan. Los demás se las ofrecen con un intercambio normal, y la petición se cierra al recibir la carta.
- Al proponer un intercambio se puede añadir un mensaje de hasta 300 letras.
- Hay un chat global para los jugadores con sesión: un mensaje cada 3 segundos como mucho, 300 al día, y los mensajes se borran a los 7 días. Para borrar un mensaje a mano: `delete from juego.chat where id = …;` en el SQL Editor de Supabase.

- En Juegos hay tres minijuegos. **Cronología**: ordenar por año 4 cartas de más que Rara (en las personas, el año en que nacieron), en 40 segundos; 2 rondas seguidas dan 2 sobres. **Más alto o más bajo**: decir si una carta es más antigua o más moderna que la anterior, en 12 segundos; 5 aciertos seguidos dan 2 sobres. **Puzle**: montar en 6×6 piezas la foto de un matemático o de alguien de la ANEM da 1 sobre, y acertar quién es entre tres nombres, en 20 segundos, otro. Los juegos no tienen límite: cada racha completa y cada puzle dan sus sobres.
- El servidor elige las cartas y las piezas, guarda las respuestas y mide el tiempo; del Puzle repite los movimientos para ver que está montado, y no acepta uno hecho en menos de 30 segundos.

Los tiempos, los límites y las misiones están en `tools/reglas.py`. Las probabilidades y los puntos, en `tools/cartas.py`.

## Cambiar cartas o reglas

1. Edita los archivos de `data/` o `tools/reglas.py`. En `data/`, cada línea es una carta y las líneas `= Rareza` marcan dónde empieza cada rareza.
2. Ejecuta `python tools/construir.py` (Python 3.12 o posterior).
3. Vuelve a ejecutar `supabase/instalar.sql` en Supabase y sube los cambios a GitHub.

El nombre identifica a la carta en las colecciones. Si cambias el de una carta publicada, añádela a `RENAMED` en `tools/cartas.py` para que quienes la tenían la conserven.

La explicación larga de cada carta sale de la Wikipedia en español: `python tools/descargar_explicaciones.py` baja las que falten. Para escribir una tú, añádela a `data/explicaciones_propias.txt`, que tiene prioridad. Para bajar los retratos de matemáticos nuevos: `pip install pillow` y `python tools/descargar_retratos.py`.

Las cartas sin retrato llevan una ilustración propia, dibujada con Python en `tools/dibujos/`, una función por carta. Para crear las que falten: `pip install numpy scipy matplotlib networkx pillow mpmath` y `python tools/dibujos/generar.py`. Para rehacer una: `python tools/dibujos/generar.py id-de-la-carta`.

### Puzles

Las fotos de los puzles están en `docs/img/puzle/` con nombres al azar, para que no se sepa de quién es cada una. La lista que dice quién es cada foto está en `data/secreto/puzles.json` y en `supabase/secreto.sql`, que no se suben a GitHub. Para rehacerlas (por ejemplo, al añadir retratos o fotos): `pip install pillow`, `python tools/puzles.py`, y vuelve a ejecutar `supabase/secreto.sql` en Supabase. Guarda una copia de `data/secreto/puzles.json`: sin ella, la próxima vez los nombres serán otros.

## Probar en tu ordenador

Para ver la web conectada a tu proyecto de Supabase: `python -m http.server 8000 -d docs` y abre <http://localhost:8000>.

Para probar sin tocar tu proyecto, con un Postgres local:

```
pip install pgserver "psycopg[binary]"
python tests/test_reglas.py
python tests/entorno.py
```

## Créditos

Retratos de Wikimedia Commons, con autor y licencia en `data/creditos.json` y en la ficha de cada carta. El resto de ilustraciones son propias. Explicaciones adaptadas de la Wikipedia en español (CC BY-SA 4.0), con enlace al artículo en cada carta. Fórmulas con KaTeX (MIT). Tipografías Jost y Libre Caslon Text (SIL OFL).
