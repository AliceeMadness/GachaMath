"""Descarga la explicación larga de cada carta de la Wikipedia en español.

Guarda data/explicaciones.json. Solo baja las cartas que aún no tienen texto, así
que basta con volver a ejecutarlo al añadir cartas. Para rehacer una, borra su
entrada del JSON; para rehacerlas todas, añade --todo. Las de data/explicaciones_propias.txt no se descargan.
"""
import html, json, re, sys, time, urllib.error, urllib.parse, urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from cartas import CARDS, OWN_TEXTS

OUT = ROOT / "data" / "explicaciones.json"
MIN, MAX = 750, 1500
# Cartas cuyo nombre no coincide con el del artículo, o coincide con otra cosa.
TITULOS = {
    "clasificacion-de-los-grupos-finitos-simples": "Teorema de clasificación de grupos simples",
    "teorema-de-modularidad": "Teorema de Taniyama-Shimura", "teorema-egregio": "Theorema egregium",
    "teorema-de-geometrizacion": "Conjetura de geometrización de Thurston",
    "indecidibilidad-del-problema-de-la-parada": "Problema de la parada",
    "independencia-de-la-hipotesis-del-continuo": "Hipótesis del continuo",
    "grupo": "Grupo (matemática)", "esquema": "Esquema (matemática)", "variedad": "Variedad (matemáticas)",
    "teorema-de-liouville": "Teorema de Liouville (análisis complejo)",
    "teorema-de-la-aplicacion-de-riemann": "Teorema de representación conforme de Riemann",
    "teorema-de-dirichlet-sobre-progresiones": "Teorema de Dirichlet sobre progresiones aritméticas",
    "formula-de-euler-para-poliedros": "Teorema de Euler para poliedros", "teorema-minimax": "Minimax",
    "teorema-de-codificacion-de-canal-de-shannon": "Segundo teorema de Shannon",
    "trascendencia-de-pi": "Teorema de Lindemann-Weierstrass",
    "irracionalidad-de-la-raiz-de-2": "Raíz cuadrada de dos", "teorema-del-panal": "Conjetura del panal de abeja",
    "limite": "Límite (matemática)", "axiomas-zfc": "Axiomas de Zermelo-Fraenkel", "homologia": "Homología (matemática)",
    "teorema-de-euler-sobre-congruencias": "Teorema de Euler",
    "teorema-de-lagrange-sobre-grupos": "Teorema de Lagrange (teoría de grupos)",
    "desigualdad-isoperimetrica": "Isoperimetría",
    "problema-de-los-siete-puentes-de-konigsberg": "Problema de los puentes de Königsberg",
    "teorema-de-los-numeros-pentagonales": "Teorema del número pentagonal",
    "teorema-de-zermelo-del-buen-orden": "Teorema del buen orden", "teorema-de-baire": "Teorema de categorías de Baire",
    "teorema-de-los-dos-cuadrados-de-fermat": "Teorema de Fermat sobre la suma de dos cuadrados",
    "continuidad": "Función continua", "ecuacion-de-ondas": "Ecuación de onda", "nudo": "Nudo (matemática)",
    "cuerpo": "Cuerpo (matemáticas)", "ideal": "Ideal (teoría de anillos)",
    "autovalores-y-autovectores": "Vector, valor y espacio propios", "determinante": "Determinante (matemática)",
    "congruencia": "Congruencia (teoría de números)", "criptografia-rsa": "RSA",
    "numero-ordinal": "Número ordinal (teoría de conjuntos)", "exponente-de-liapunov": "Exponente de Lyapunov",
    "teorema-del-angulo-inscrito": "Ángulo inscrito", "teorema-de-las-cuerdas": "Potencia de un punto",
    "formulas-de-cardano-vieta": "Relaciones de Cardano-Vieta",
    "teorema-de-las-raices-racionales": "Teorema de la raíz racional", "suma-de-una-serie-geometrica": "Serie geométrica",
    "divergencia-de-la-serie-armonica": "Serie armónica (matemática)", "regla-del-producto": "Regla del producto (cálculo)",
    "formula-de-cayley-para-arboles": "Fórmula de Cayley",
    "desigualdad-aritmetico-geometrica": "Desigualdad de las medias aritmética y geométrica",
    "numero-par-e-impar": "Números pares e impares", "primos-de-mersenne": "Número primo de Mersenne",
    "combinacion": "Combinación (matemáticas)", "punto": "Punto (geometría)", "area-del-circulo": "Círculo",
    "parabola": "Parábola (matemática)", "cono": "Cono (geometría)", "piramide": "Pirámide (geometría)",
    "seno": "Seno (trigonometría)", "tangente": "Tangente (trigonometría)", "funcion": "Función (matemática)",
    "sucesion": "Sucesión (matemática)", "matriz": "Matriz (matemática)", "traza": "Traza (álgebra lineal)",
    "distribucion-uniforme": "Distribución uniforme continua", "media-mediana-y-moda": "Medida de tendencia central",
    "cuboide-de-euler-perfecto": "Ladrillo de Euler", "problema-de-los-numeros-de-lychrel": "Número de Lychrel",
    "toro": "Toro (geometría)", "categoria": "Teoría de categorías", "arbol": "Árbol (teoría de grafos)", "anillo": "Anillo (matemática)",
    "modulo": "Módulo (matemática)",
    # Cartas nuevas con nombres que también son otra cosa.
    "r": "R (lenguaje de programación)", "julia": "Julia (lenguaje de programación)", "python": "Python",
    "logo": "Logo (lenguaje de programación)", "lisp": "Lisp", "excel": "Microsoft Excel", "octave": "GNU Octave",
    "scratch": "Scratch (lenguaje de programación)", "compas": "Compás (instrumento)", "quipu": "Cuipu",
    "deep-blue": "Deep Blue (computadora)", "z3-de-zuse": "Z3 (computadora)", "tex": "TeX", "latex": "LaTeX",
    "ian-stewart": "Ian Stewart (matemático)", "gimps": "Great Internet Mersenne Prime Search",
    "codificacion-de-huffman": "Algoritmo de Huffman", "ordenamiento-rapido": "Quicksort",
    "algoritmo-a": "Algoritmo de búsqueda A*", "teorema-japones": "Teorema japonés para polígonos cíclicos",
    "mapa-de-la-tienda": "Función tienda", "numeros-felices": "Número feliz", "numeros-narcisistas": "Número narcisista",
    "numeros-vampiro": "Número vampiro", "numeros-de-smith": "Número de Smith", "primo-de-wieferich": "Número primo de Wieferich",
    "constante-de-kaprekar": "6174", "sucesion-mirar-y-decir": "Secuencia de Conway",
    "recta-larga": "Recta larga (topología)", "politopo-de-120-celdas": "120-celdas",
    "bootstrap": "Bootstrapping (estadística)", "problema-sat": "Problema de satisfacibilidad booleana",
    "principia-de-newton": "Philosophiæ naturalis principia mathematica", "rocq": "Coq",
    "al-jabr-de-al-juarismi": "Compendio de cálculo por reintegración y comparación",
    "problema-de-los-36-oficiales": "El problema de los treinta y seis oficiales",
    "problema-de-los-bloques-apilados": "Problema del apilado de bloques",
    "problema-de-malfatti": "Círculos de Malfatti", "problema-de-las-tres-casas": "Problema de los tres servicios",
    "fenomeno-de-will-rogers": "Fenómeno Will Rogers",
    "clase-np": "NP (clase de complejidad)",
    "clase-p": "P (clase de complejidad)",
    "espacios-lp": "Espacio Lp",
    "distribucion-o-funcion-generalizada": "Teoría de distribuciones",
    "grupo-e8": "E8 (matemáticas)",
    "cuaterniones-de-hurwitz": "Cuaternión de Hurwitz",
    "numeros-hiperreales": "Número hiperreal",
    "numeros-surreales": "Número surreal",
    "problema-np-completo": "NP-completo",
    "caos": "Teoría del caos",
    "red-neuronal": "Red neuronal artificial",
    "transporte-optimo": "Teoría del transporte",
    "motivo": "Motivo (geometría algebraica)",
    "funcion-absolutamente-continua": "Continuidad absoluta",
    "funcion-de-variacion-acotada": "Variación acotada",
    "limite-superior-e-inferior": "Límite superior y límite inferior",
    "divergencia": "Divergencia (matemática)",
    "escalera-del-diablo": "Función de Cantor",
    "sigma-algebra": "Σ-álgebra",
    "norma": "Norma vectorial",
    "residuo": "Residuo (análisis complejo)",
    "funcion-p-de-weierstrass": "Función elíptica de Weierstrass",
    "funciones-de-bessel": "Función de Bessel",
    "accion-de-un-grupo": "Acción (matemática)",
    "anillos-zn": "Aritmética modular",
    "cuerpos-zp": "Aritmética modular",
    "enteros-de-gauss": "Entero gaussiano",
    "localizacion": "Localización de un anillo",
    "funtor-adjunto": "Funtores adjuntos",
    "exponencial-de-una-matriz": "Matriz exponencial",
    "cuerpo-de-numeros": "Cuerpo de números algebraicos",
    "maximo-y-minimo": "Extremos de una función",
    "serie-numerica": "Serie (matemática)",
    "primitiva": "Integración indefinida",
    "integral-doble": "Integral múltiple",
    "cambio-de-variable": "Métodos de integración",
    "punto-critico": "Punto crítico (matemáticas)",
    "funcion-par-e-impar": "Funciones pares e impares",
    "funcion-inversa": "Función recíproca",
    "composicion-de-funciones": "Función compuesta",
    "parte-entera": "Funciones de parte entera",
    "conjugado-complejo": "Conjugado (matemática)",
    "forma-polar": "Número complejo",
    "modulo-de-un-numero-complejo": "Valor absoluto",
    "raices-de-la-unidad": "Raíz de la unidad",
    "polo": "Polo (análisis complejo)",
    "base": "Base (álgebra)",
    "dimension": "Dimensión de un espacio vectorial",
    "independencia-lineal": "Dependencia e independencia lineal",
    "nucleo-de-una-aplicacion-lineal": "Núcleo (matemática)",
    "rango-de-una-matriz": "Rango (álgebra lineal)",
    "matriz-de-cambio-de-base": "Cambio de base",
    "matriz-traspuesta": "Matriz transpuesta",
    "producto-de-matrices": "Multiplicación de matrices",
    "ortogonalidad": "Ortogonalidad (matemáticas)",
    "orden-de-un-elemento": "Orden (teoría de grupos)",
    "conmutador": "Conmutador (matemática)",
    "caracteristica-de-un-anillo": "Característica (matemática)",
    "elemento-invertible": "Unidad (teoría de anillos)",
    "reticulo": "Retículo (matemáticas)",
    "funcion-contador-de-primos": "Función contador de números primos",
    "particion-de-un-entero": "Partición (teoría de números)",
    "numeros-constructibles": "Número construible",
    "test-de-miller-rabin": "Test de primalidad de Miller-Rabin",
    "curvatura-de-una-curva": "Curvatura",
    "triedro-de-frenet": "Fórmulas de Frenet-Serret",
    "curvaturas-principales": "Curvatura principal",
    "clases-de-chern": "Clase de Chern",
    "genero-de-una-superficie": "Género (matemáticas)",
    "disco-de-poincare": "Modelo del disco de Poincaré",
    "inversion-geometrica": "Inversión (geometría)",
    "grupos-cristalograficos-planos": "Grupo del papel pintado",
    "diagrama-de-voronoi": "Polígonos de Thiessen",
    "variedad-orientable": "Orientabilidad",
    "espacio-de-minkowski": "Espacio-tiempo de Minkowski",
    "triangulacion": "Triangulación (topología)",
    "numeros-de-betti": "Número de Betti",
    "anillos-de-borromeo": "Nudo borromeo",
    "movimientos-de-reidemeister": "Movimiento de Reidemeister",
    "funcion-de-morse": "Teoría de Morse",
    "inverso-modular": "Inverso multiplicativo (aritmética modular)",
    "primos-gemelos": "Números primos gemelos",
    "primo-de-sophie-germain": "Número primo de Sophie Germain",
    "ternas-pitagoricas": "Terna pitagórica",
    "numeros-de-lucas": "Número de Lucas",
    "numeros-poligonales": "Número poligonal",
    "numero-capicua": "Capicúa",
    "decimal-periodico": "Número decimal periódico",
    "0-999": "0,9 periódico",
    "potencia": "Potenciación",
    "proporcion": "Proporcionalidad",
    "media-aritmetica-geometrica-y-armonica": "Media (matemáticas)",
    "trapecio": "Trapecio (geometría)",
    "semejanza-de-triangulos": "Semejanza (geometría)",
    "rectas-paralelas": "Paralelismo (matemática)",
    "prisma": "Prisma (geometría)",
    "tetraedro-regular": "Tetraedro",
    "octaedro-regular": "Octaedro",
    "dodecaedro-regular": "Dodecaedro",
    "icosaedro-regular": "Icosaedro",
    "conica": "Sección cónica",
    "excentricidad": "Excentricidad (matemática)",
    "rotacion": "Rotación (matemáticas)",
    "reflexion": "Reflexión (matemática)",
    "helice": "Hélice (geometría)",
    "conexion": "Conjunto conexo",
    "conexion-por-caminos": "Conjunto conexo",
    "frontera": "Frontera (topología)",
    "simplice": "Símplex",
    "nudo-trebol": "Nudo de trébol",
    "bola-y-esfera": "Bola (topología)",
    "p-valor": "Valor p",
    "paseo-aleatorio": "Camino aleatorio",
    "argumento-diagonal-de-cantor": "Argumento de la diagonal de Cantor",
    "hotel-de-hilbert": "El hotel infinito de Hilbert",
    "modelo": "Teoría de modelos",
    "castor-atareado": "Busy beaver",
    "numero-de-godel": "Numeración de Gödel",
    "asistente-de-demostracion": "Demostración interactiva de teoremas",
    "bifurcacion": "Teoría de bifurcaciones",
    "constante-de-feigenbaum": "Números de Feigenbaum",
    "ergodicidad": "Teoría ergódica",
    "gato-de-arnold": "Mapa del gato de Arnold",
    "ecuacion-kdv": "Ecuación de Korteweg-de Vries",
    "problema-rigido": "Ecuación rígida",
    "efecto-runge": "Fenómeno de Runge",
    "metodos-de-runge-kutta": "Método de Runge-Kutta",
    "metodo-de-euler-implicito": "Método de Euler hacia atrás",
    "metodo-de-euler-explicito": "Método de Euler",
    "diferencias-finitas": "Diferencia finita",
    "cuadratura-de-gauss": "Cuadratura gaussiana",
    "spline-cubico": "Spline",
    "descomposicion-lu": "Factorización LU",
    "descomposicion-qr": "Factorización QR",
    "descomposicion-de-cholesky": "Factorización de Cholesky",
    "gradiente-conjugado": "Método del gradiente conjugado",
    "metodo-simplex": "Algoritmo símplex",
    "codigo-corrector-de-errores": "Detección y corrección de errores",
    "intercambio-de-diffie-hellman": "Diffie-Hellman",
    "optimo-de-pareto": "Eficiencia de Pareto",
    "desarreglo": "Subfactorial",
    "recorrido-del-caballo": "Problema del caballo",
    "cuasivarianza-muestral": "Varianza",
    "cuartiles": "Cuartil",
    "estimador-insesgado": "Sesgo estadístico",
    "tipificacion": "Unidad tipificada",
    "complementario": "Conjunto complementario",
    "implicacion": "Condicional material",
    "demostracion": "Demostración matemática",
    "relacion-de-orden": "Conjunto parcialmente ordenado",
    "ecuacion-de-variables-separables": "Separación de variables",
    "curva-logistica": "Función logística",
    "orbita": "Órbita (dinámica)",
    "error-absoluto-y-relativo": "Error de aproximación",
    "errores-de-tipo-i-y-ii": "Errores de tipo I y de tipo II",
    "teorema-de-la-aplicacion-abierta": "Teorema de la función abierta",
    "principio-de-acotacion-uniforme": "Teorema de Banach-Steinhaus",
    "teorema-grande-de-picard": "Teorema de Picard",
    "principio-de-incertidumbre": "Relación de indeterminación de Heisenberg",
    "teorema-de-los-numeros-poligonales": "Teorema del número poligonal de Fermat",
    "teorema-de-la-estructura-de-los-grupos-abelianos": "Grupo abeliano finitamente generado",
    "teorema-de-gromov-sobre-crecimiento": "Teorema de Gromov sobre grupos de crecimiento polinómico",
    "teorema-de-frobenius-sobre-algebras-de-division": "Teorema de Frobenius (álgebra)",
    "teorema-de-liouville-sobre-el-espacio-de-fases": "Teorema de Liouville (mecánica hamiltoniana)",
    "las-27-rectas-de-una-superficie-cubica": "Superficie cúbica",
    "teorema-de-matiyasevich": "Décimo problema de Hilbert",
    "teorema-de-los-grafos-perfectos": "Grafo perfecto",
    "teorema-de-la-integral-de-cauchy": "Teorema integral de Cauchy",
    "segundo-teorema-de-isomorfia": "Teoremas de isomorfía",
    "teorema-de-cauchy-sobre-grupos": "Teorema de Cauchy (teoría de grupos)",
    "formula-de-las-clases": "Clase de conjugación",
    "teorema-de-la-orbita-y-el-estabilizador": "Acción (matemática)",
    "proceso-de-gram-schmidt": "Proceso de ortogonalización de Gram-Schmidt",
    "formula-de-cardano": "Ecuación de tercer grado",
    "teorema-de-los-tres-cuadrados": "Teorema de los tres cuadrados de Legendre",
    "teorema-de-papo": "Teorema del hexágono de Pappus",
    "teorema-de-descartes-sobre-circulos": "Teorema de los círculos de Descartes",
    "teorema-de-clairaut": "Relación de Clairaut",
    "teorema-de-los-monos-infinitos": "Teorema del mono infinito",
    "criterio-del-cociente": "Criterio de d'Alembert",
    "criterio-integral": "Criterio de la integral de Cauchy",
    "criterio-de-comparacion": "Criterio de comparación directa",
    "serie-de-leibniz-para-pi": "Serie de Leibniz",
    "series-de-maclaurin": "Serie de Taylor",
    "teorema-de-schwarz": "Teorema de Clairaut",
    "teorema-de-los-intervalos-encajados": "Principio de los intervalos encajados",
    "identidad-trigonometrica-fundamental": "Identidad trigonométrica pitagórica",
    "formulas-de-prostaferesis": "Prostaféresis",
    "distancia-entre-dos-puntos": "Distancia euclidiana",
    "teorema-de-tales-de-la-semicircunferencia": "Teorema de Tales",
    "teorema-de-la-galeria-de-arte": "Problema de la galería de arte",
    "criterio-de-divisibilidad-por-3-y-9": "Criterios de divisibilidad",
    "desarrollo-de-laplace": "Teorema de Laplace",
    "ley-del-tercio-excluso": "Principio del tercero excluido",
    "regla-empirica": "Regla 68-95-99.7",
    "buen-orden-de-los-naturales": "Principio de buena ordenación",
    "hipotesis-de-riemann-generalizada": "Hipótesis generalizada de Riemann",
    "problema-16-de-hilbert": "Decimosexto problema de Hilbert",
    "conjetura-de-landau-sobre-n2-1": "Problemas de Landau",
    "problema-del-numero-de-beso": "Número de osculación",
    "normalidad-de-pi": "Número normal",
    "densidad-de-los-racionales": "Número racional",
    "teorema-de-wedderburn-artin": "Teorema de Artin-Wedderburn",
    "haz": "Haces (herramienta matemática)",
    "integral-de-ito": "Cálculo de Itô",
    "teorema-de-jordan-holder": "Serie de composición",
    "teorema-pequeno-de-wedderburn": "Pequeño teorema de Wedderburn",
    "teorema-de-bonnet-myers": "Teorema de Myers",
    "teorema-de-cartan-hadamard": "Teorema de Cartan–Hadamard",
    "desigualdad-de-chernoff": "Cotas de Chernoff",
    "teorema-de-sharkovski": "Teorema de Sarkovskii",
    "representacion-de-un-grupo": "Representación de grupo",
    "grupos-de-homotopia-superiores": "Grupo de homotopía",
    "fibrado-de-hopf": "Fibración de Hopf",
    "invariante-j": "J-invariante",
    "forcing": "Forzado (matemáticas)",
    "conjetura-de-artin-sobre-raices-primitivas": "Conjetura de Artin sobre raíces primitivas",
    "criterio-m-de-weierstrass": "Prueba M de Weierstrass",
    "teorema-de-reordenacion-de-riemann": "Teorema de Riemann (series)",
    "desigualdad-de-gronwall": "Lema de Gronwall",
    "teorema-de-los-circulos-de-gershgorin": "Teorema de Gerschgorin",
    "teorema-de-invariancia-del-dominio": "Invarianza del dominio",
    "teorema-de-euler-del-triangulo": "Teorema geométrico de Euler",
    "teorema-de-pappus-guldin": "Teorema del centroide de Pappus",
    "teorema-fundamental-de-las-curvas": "Teorema fundamental de la teoría local de curvas",
    "teorema-de-konig": "Teorema de König (teoría de grafos)",
    "teorema-de-parada-opcional": "Teorema de la parada opcional",
    "teorema-de-deduccion": "Teorema de la deducción",
    "integral-de-lebesgue-stieltjes": "Integración de Lebesgue–Stieltjes",
    "indice-de-una-curva": "Índice (análisis complejo)",
    "grupo-cuaternio": "Grupo cuaterniónico",
    "caracter-de-un-grupo": "Teoría de caracteres",
    "raiz-primitiva": "Raíz primitiva módulo n",
    "aplicacion-exponencial": "Aplicación exponencial (geometría de Riemann)",
    "grassmanniana": "Grasmaniano",
    "complejo-cw": "CW-complejo",
    "equivalencia-homotopica": "Homotopía",
    "compactificacion-de-alexandrov": "Compactificación de Alexándrov",
    "numero-de-enlace": "Índice de ligazón",
    "menor-de-un-grafo": "Menor (teoría de grafos)",
    "esperanza-condicionada": "Esperanza condicional",
    "convergencia-en-distribucion": "Convergencia de variables aleatorias",
    "ultrafiltro": "Ultrafiltro",
    "diagrama-de-fases": "Retrato de fase",
    "metodo-multipaso": "Método lineal multipaso",
    "condicion-cfl": "Número de Courant-Friedrichs-Levy",
    "descenso-por-gradiente": "Descenso del gradiente",
    "problema-del-sofa": "Problema del sofá",
    "identidad-de-cassini": "Identidades de Cassini y Catalan",
    "principio-de-multiplicacion": "Principio del producto (combinatoria)",
    "espacio-cociente": "Espacio cociente (álgebra lineal)",
    "coordenadas-baricentricas": "Coordenadas baricéntricas (n-simplex)",
    "enlace-de-hopf": "Eslabón de Hopf",
    "arbol-generador": "Árbol de expansión",
    "ruina-del-jugador": "Ruina del apostador",
    "aleph-cero": "Álef (cardinales)",
    "problema-de-contorno": "Problema de condición de frontera",
    "iteracion-de-punto-fijo": "Método del punto fijo",
}


def get(url):
    for attempt in range(8):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "article-fetcher/1.0 (python-urllib)"})
            return urllib.request.urlopen(req, timeout=40).read().decode("utf8")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if e.code not in (429, 503):
                raise
            time.sleep(int(e.headers.get("Retry-After") or 5) + attempt * 3)
        except (urllib.error.URLError, TimeoutError):
            time.sleep(5 + attempt * 5)
    raise RuntimeError("demasiados reintentos: " + url)


def api(host, **params):
    params.update(format="json", formatversion=2, redirects=1)
    return json.loads(get(f"https://{host}.wikipedia.org/w/api.php?" + urllib.parse.urlencode(params)))


def article(title):
    """(título real, HTML del cuerpo), o None si no existe o es una página de desambiguación."""
    page = get("https://es.wikipedia.org/wiki/" + urllib.parse.quote(title.replace(" ", "_")))
    if not page or "Wikipedia:Desambiguaci" in page:
        return None
    real = re.search(r"<title>(.*?) - Wikipedia", page).group(1)
    start = page.index('id="mw-content-text"')
    return html.unescape(real), page[page.index(">", start) + 1:]


# Comandos que la Wikipedia acepta y KaTeX no.
KATEX = [(r"\\mbox\b", r"\\text"), (r"\\sen(?![a-z])", r"\\operatorname{sen}"), (r"\\and(?![a-z])", r"\\land"),
         (r"\\or(?![a-z])", r"\\lor"), (r"\{align\*?\}", "{aligned}"), (r"\{alignat\}\{\d\}", "{aligned}"), (r"\{alignat\}", "{aligned}"),
         (r"\\sgn(?![a-z])", r"\\operatorname{sgn}"), (r"\\,\s*(?=['^_])", ""),
         (r"(\\hat|[_^])\s*(\\(?:math[a-z]+|vec)\{\w\})", r"\1{\2}"), (r"(?<!\\)(\\\\)*\\$", "")]


class Article(HTMLParser):
    """Convierte el artículo en párrafos, con las fórmulas entre \\( y \\)."""
    VOID = {"br", "img", "hr", "input", "link", "meta", "wbr", "source", "col", "area"}
    SKIP_TAGS = {"table", "style", "script", "figure", "math", "sup.reference", "ol", "gallery"}
    SKIP_CLASS = re.compile(r"reference|infobox|hatnote|noprint|thumb|mw-editsection|rellink|toc|navbox|metadata|mw-empty|gallery|error")
    BLOCKS = {"p", "li", "dd", "blockquote"}
    END = re.compile(r"véase|referencia|nota|bibliograf|enlaces|fuentes|lecturas|galería|obras? |publicaci", re.I)

    def __init__(self):
        super().__init__()
        self.stack, self.skip, self.blocks, self.buf = [], 0, [], ""
        self.heading = None
        self.ended = False

    def flush(self):
        text = re.sub(r"\[\s*(?:cita requerida|\d+|n \d+)[^\]]*\]", "", self.buf)
        text = re.sub(r"[​⁠﻿]", "", text)
        text = re.sub(r"/[^/\s][^/]{0,60}/\s*ⓘ|ⓘ|[?]?ⓘ|\[[^\]]{1,40}\]ⓘ", "", text)  # pronunciación
        text = re.sub(r"\(\s*[,;]?\s*(?=[^\s\\])", "(", re.sub(r"\s+", " ", text)).strip()
        text = re.sub(r"\s+([,.;:)])(?!\S*\\\))", r"\1", text)
        self.buf = ""
        if text and not self.ended and not text.startswith("Este artículo "):
            self.blocks.append(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "math" and not self.skip:
            # La página trae el LaTeX original en data-mw.
            tex = json.loads(attrs.get("data-mw") or "{}").get("body", {}).get("extsrc") or ""
            tex = re.sub(r"\s+", " ", tex).strip()
            for pattern, new in KATEX:
                tex = re.sub(pattern, new, tex)
            space = "" if not self.buf or self.buf[-1] in " (¿«\xa0" else " "
            self.buf += f"{space}\\({tex}\\)" if tex and self.heading is None else ""
        if tag in self.VOID:
            if tag == "br":
                self.buf += " "
            return
        # Los enunciados de los teoremas van en una tabla con este margen.
        statement = tag == "table" and "margin-right:4em" in (attrs.get("style") or "")
        skip = tag in self.SKIP_TAGS and not statement or bool(self.SKIP_CLASS.search(attrs.get("class") or ""))
        if not self.skip and (tag in self.BLOCKS or tag in ("h2", "h3", "h4", "ul", "dl")):
            self.flush()
            if tag in ("h2", "h3", "h4"):
                self.heading = ""
        if tag in ("sup", "sub") and not skip and not self.skip and self.heading is None:
            self.small = len(self.buf)
        self.stack.append((tag, skip))
        self.skip += skip

    small = None

    def handle_endtag(self, tag):
        if tag in self.VOID or not any(t == tag for t, _ in self.stack):
            return
        while self.stack:
            t, skip = self.stack.pop()
            self.skip -= skip
            if t == tag:
                break
        if self.skip:
            return
        if tag in ("sup", "sub") and self.small is not None:
            inner = self.buf[self.small:].strip()
            if self.buf[:self.small][-1:] not in "».,”" and re.fullmatch(r"[\w+\-−*/(), ]{1,15}", inner) and inner not in ("o", "a", "er", "os", "as"):
                mark = "^" if tag == "sup" else "_"
                self.buf = self.buf[:self.small] + f"\\({mark}{{{inner.replace('−', '-')}}}\\)"
            self.small = None
        elif tag in ("h2", "h3", "h4"):
            if tag == "h2":
                self.ended = self.ended or bool(self.END.search(self.heading or ""))
                if not self.ended:
                    self.blocks.append("##")
            self.heading = None
        elif tag in self.BLOCKS:
            self.flush()

    def handle_data(self, data):
        if self.skip:
            return
        if self.heading is not None:
            self.heading += data
        else:
            self.buf += data


def summarize(blocks):
    """La introducción entera si cabe, más lo que siga hasta tener un texto con cuerpo."""
    out, size = [], 0
    for block in blocks:
        if block == "##":
            if size >= MIN:
                break
            continue
        if out and out[-1].endswith(":") and len(block) < 70 and re.match(r"(Teorema|Lema|Desigualdad|Regla|Fórmula|Corolario)[^.:]*$", block):
            continue  # título del recuadro del enunciado
        if size >= MIN and size + len(block) > MAX and not out[-1].endswith(":"):
            break
        if size + len(block) > MAX + 500:
            cut = ""
            for sentence in re.split(r"(?<=[.!?]) (?=[A-ZÁÉÍÓÚÑ¿¡])", block):
                if size + len(cut) + len(sentence) > MAX + 200 or cut.count("\\(") != cut.count("\\)"):
                    break
                cut = (cut + " " + sentence).strip()
            if cut:
                out.append(cut)
            break
        out.append(block)
        size += len(block)
    while out and out[-1].endswith((":", ",", ";")):
        out.pop()
    return "\n".join(out)


def titles():
    found, people = {}, [c for c in CARDS if c.get("wiki")]
    for i in range(0, len(people), 40):
        group = people[i:i + 40]
        q = api("en", action="query", titles="|".join(c["wiki"] for c in group), prop="langlinks", lllang="es", lllimit=500)["query"]
        alias = {r["from"]: r["to"] for k in ("normalized", "redirects") for r in q.get(k, [])}
        pages = {p["title"]: p for p in q["pages"]}
        for c in group:
            t = c["wiki"]
            while t in alias:
                t = alias[t]
            links = pages.get(t, {}).get("langlinks")
            found[c["id"]] = links[0]["title"] if links else c["name"]
    return found


def main():
    done = json.loads(OUT.read_text("utf8")) if OUT.exists() and "--todo" not in sys.argv else {}
    todo = [c for c in CARDS if c["id"] not in done and c["id"] not in OWN_TEXTS]
    people = titles() if any(c.get("wiki") for c in todo) else {}
    missing = []
    for n, card in enumerate(todo, 1):
        title = TITULOS.get(card["id"]) or people.get(card["id"]) or card["name"]
        time.sleep(1)
        page = article(title)
        if not page:
            missing.append(f"{card['id']} ({title})")
            continue
        reader = Article()
        reader.feed(page[1])
        reader.flush()
        text = summarize(reader.blocks)
        if len(text) < 200:
            missing.append(f"{card['id']} ({title}: solo {len(text)} caracteres)")
            continue
        done[card["id"]] = {"titulo": page[0], "texto": text}
        if n % 25 == 0 or n == len(todo):
            print(f"{n}/{len(todo)}", flush=True)
            OUT.write_text(json.dumps(done, ensure_ascii=False, indent=0), "utf8")
    OUT.write_text(json.dumps(done, ensure_ascii=False, indent=0), "utf8")
    print("Sin texto:", *missing, sep="\n  ")


if __name__ == "__main__":
    main()
