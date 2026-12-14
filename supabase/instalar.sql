-- GachaMath: tablas y reglas del juego para Supabase.
--
-- Se pega entero en Supabase > SQL Editor y se pulsa Run. Se puede ejecutar todas las
-- veces que haga falta: actualiza las cartas y las reglas sin tocar las colecciones.
--
-- El navegador no puede leer ni escribir ninguna tabla. Solo puede llamar a las
-- funciones gm_*, que deciden los sorteos, el reloj y los intercambios.

create schema if not exists juego;
revoke all on schema juego from public, anon, authenticated;

-- ---------------------------------------------------------------- tablas

create table if not exists juego.rarezas(
  id text primary key, orden int not null, puntos int not null, prob double precision not null);
create table if not exists juego.cartas(
  id text primary key, rareza text not null references juego.rarezas(id), activa boolean not null default true);
create table if not exists juego.misiones(
  id text primary key, orden int not null, texto text not null, clave text not null,
  meta int not null, premio int not null, diaria boolean not null);

create table if not exists juego.jugadores(
  id uuid primary key references auth.users(id) on delete cascade,
  nombre text not null, creado bigint not null, packs int not null check (packs >= 0), tick bigint not null,
  opened int not null default 0, score bigint not null default 0, uniq int not null default 0,
  holos int not null default 0, total int not null default 0);
create unique index if not exists jugadores_nombre on juego.jugadores(lower(nombre));
create index if not exists jugadores_score on juego.jugadores(score desc, creado, id);

create table if not exists juego.owned(
  jugador uuid not null references juego.jugadores(id) on delete cascade, carta text not null,
  n int not null default 0 check (n >= 0), h int not null default 0 check (h >= 0), last bigint not null,
  primary key (jugador, carta));
-- Cartas que han salido en los sobres de cada jugador. Los logros cuentan estas y no las recibidas.
create table if not exists juego.pulled(
  jugador uuid not null references juego.jugadores(id) on delete cascade, carta text not null,
  primary key (jugador, carta));
create table if not exists juego.trades(
  id bigint generated always as identity primary key,
  src uuid not null references juego.jugadores(id) on delete cascade,
  dst uuid not null references juego.jugadores(id) on delete cascade,
  status text not null default 'pending', creado bigint not null, cerrado bigint);
create index if not exists trades_src on juego.trades(src, status);
create index if not exists trades_dst on juego.trades(dst, status);
create table if not exists juego.trade_items(
  trade bigint not null references juego.trades(id) on delete cascade,
  lado text not null, carta text not null, holo boolean not null);
create index if not exists trade_items_trade on juego.trade_items(trade);
create table if not exists juego.progreso(
  jugador uuid not null references juego.jugadores(id) on delete cascade, dia int not null, clave text not null,
  n int not null, primary key (jugador, dia, clave));
create table if not exists juego.recogidas(
  jugador uuid not null references juego.jugadores(id) on delete cascade, mision text not null, dia int not null,
  primary key (jugador, mision, dia));

-- Segunda barrera: aunque alguien diera permisos por error, sin políticas no se lee nada.
alter table juego.rarezas enable row level security;
alter table juego.cartas enable row level security;
alter table juego.misiones enable row level security;
alter table juego.jugadores enable row level security;
alter table juego.owned enable row level security;
alter table juego.pulled enable row level security;
alter table juego.trades enable row level security;
alter table juego.trade_items enable row level security;
alter table juego.progreso enable row level security;
alter table juego.recogidas enable row level security;

-- ---------------------------------------------------------------- catálogo

insert into juego.rarezas(id, orden, puntos, prob) values
  ('common', 0, 10, 0.6),
  ('rare', 1, 30, 0.25),
  ('ultrarare', 2, 100, 0.1),
  ('epic', 3, 300, 0.038),
  ('mythic', 4, 1000, 0.01),
  ('legendary', 5, 5000, 0.002)
on conflict (id) do update set orden = excluded.orden, puntos = excluded.puntos, prob = excluded.prob;

update juego.cartas set activa = false;
insert into juego.cartas(id, rareza) values
  ('hipotesis-de-riemann', 'legendary'),
  ('p-versus-np', 'legendary'),
  ('conjetura-de-poincare', 'legendary'),
  ('conjetura-de-hodge', 'legendary'),
  ('existencia-de-yang-mills-y-salto-de-masa', 'legendary'),
  ('ecuaciones-de-navier-stokes', 'legendary'),
  ('conjetura-de-birch-y-swinnerton-dyer', 'legendary'),
  ('euclides', 'mythic'),
  ('arquimedes', 'mythic'),
  ('isaac-newton', 'mythic'),
  ('leonhard-euler', 'mythic'),
  ('carl-friedrich-gauss', 'mythic'),
  ('bernhard-riemann', 'mythic'),
  ('david-hilbert', 'mythic'),
  ('emmy-noether', 'mythic'),
  ('srinivasa-ramanujan', 'mythic'),
  ('evariste-galois', 'mythic'),
  ('henri-poincare', 'mythic'),
  ('kurt-godel', 'mythic'),
  ('alexander-grothendieck', 'mythic'),
  ('teorema-de-pitagoras', 'mythic'),
  ('ultimo-teorema-de-fermat', 'mythic'),
  ('teoremas-de-incompletitud-de-godel', 'mythic'),
  ('teorema-fundamental-del-calculo', 'mythic'),
  ('identidad-de-euler', 'mythic'),
  ('teorema-fundamental-del-algebra', 'mythic'),
  ('teorema-de-los-numeros-primos', 'mythic'),
  ('clasificacion-de-los-grupos-finitos-simples', 'mythic'),
  ('teorema-de-gauss-bonnet', 'mythic'),
  ('teorema-del-indice-de-atiyah-singer', 'mythic'),
  ('teorema-de-modularidad', 'mythic'),
  ('numero-pi', 'mythic'),
  ('numero-e', 'mythic'),
  ('infinito', 'mythic'),
  ('cero', 'mythic'),
  ('derivada', 'mythic'),
  ('programa-de-langlands', 'mythic'),
  ('gottfried-wilhelm-leibniz', 'epic'),
  ('pitagoras', 'epic'),
  ('pierre-de-fermat', 'epic'),
  ('joseph-louis-lagrange', 'epic'),
  ('augustin-louis-cauchy', 'epic'),
  ('georg-cantor', 'epic'),
  ('john-von-neumann', 'epic'),
  ('alan-turing', 'epic'),
  ('andrei-kolmogorov', 'epic'),
  ('niels-henrik-abel', 'epic'),
  ('pierre-simon-laplace', 'epic'),
  ('paul-erdos', 'epic'),
  ('grigori-perelman', 'epic'),
  ('andrew-wiles', 'epic'),
  ('terence-tao', 'epic'),
  ('maryam-mirzajani', 'epic'),
  ('hipatia', 'epic'),
  ('al-juarismi', 'epic'),
  ('rene-descartes', 'epic'),
  ('blaise-pascal', 'epic'),
  ('sofia-kovalevskaya', 'epic'),
  ('teorema-de-los-cuatro-colores', 'epic'),
  ('teorema-fundamental-de-la-aritmetica', 'epic'),
  ('infinitud-de-los-numeros-primos', 'epic'),
  ('teorema-central-del-limite', 'epic'),
  ('teorema-de-cantor', 'epic'),
  ('teorema-de-stokes-generalizado', 'epic'),
  ('teorema-egregio', 'epic'),
  ('teorema-de-los-residuos', 'epic'),
  ('teorema-fundamental-de-la-teoria-de-galois', 'epic'),
  ('teorema-de-abel-ruffini', 'epic'),
  ('teorema-de-noether', 'epic'),
  ('teorema-de-green-tao', 'epic'),
  ('teorema-de-geometrizacion', 'epic'),
  ('teorema-de-riemann-roch', 'epic'),
  ('teorema-de-faltings', 'epic'),
  ('indecidibilidad-del-problema-de-la-parada', 'epic'),
  ('independencia-de-la-hipotesis-del-continuo', 'epic'),
  ('paradoja-de-banach-tarski', 'epic'),
  ('conjeturas-de-weil', 'epic'),
  ('ley-de-reciprocidad-cuadratica', 'epic'),
  ('integral', 'epic'),
  ('unidad-imaginaria', 'epic'),
  ('numero-aureo', 'epic'),
  ('funcion-zeta-de-riemann', 'epic'),
  ('grupo', 'epic'),
  ('conjunto-de-mandelbrot', 'epic'),
  ('esquema', 'epic'),
  ('maquina-de-turing', 'epic'),
  ('grupo-monstruo', 'epic'),
  ('transformada-de-fourier', 'epic'),
  ('variedad', 'epic'),
  ('conjetura-de-goldbach', 'epic'),
  ('conjetura-de-los-primos-gemelos', 'epic'),
  ('conjetura-de-collatz', 'epic'),
  ('conjetura-abc', 'epic'),
  ('tales-de-mileto', 'ultrarare'),
  ('apolonio-de-perga', 'ultrarare'),
  ('diofanto', 'ultrarare'),
  ('eratostenes', 'ultrarare'),
  ('brahmagupta', 'ultrarare'),
  ('aryabhata', 'ultrarare'),
  ('madhava-de-sangamagrama', 'ultrarare'),
  ('liu-hui', 'ultrarare'),
  ('omar-jayam', 'ultrarare'),
  ('leonardo-de-pisa-fibonacci', 'ultrarare'),
  ('gerolamo-cardano', 'ultrarare'),
  ('francois-viete', 'ultrarare'),
  ('john-napier', 'ultrarare'),
  ('jakob-bernoulli', 'ultrarare'),
  ('johann-bernoulli', 'ultrarare'),
  ('jean-le-rond-d-alembert', 'ultrarare'),
  ('joseph-fourier', 'ultrarare'),
  ('adrien-marie-legendre', 'ultrarare'),
  ('sophie-germain', 'ultrarare'),
  ('carl-gustav-jacobi', 'ultrarare'),
  ('peter-gustav-lejeune-dirichlet', 'ultrarare'),
  ('william-rowan-hamilton', 'ultrarare'),
  ('nikolai-lobachevski', 'ultrarare'),
  ('janos-bolyai', 'ultrarare'),
  ('karl-weierstrass', 'ultrarare'),
  ('arthur-cayley', 'ultrarare'),
  ('george-boole', 'ultrarare'),
  ('ada-lovelace', 'ultrarare'),
  ('richard-dedekind', 'ultrarare'),
  ('felix-klein', 'ultrarare'),
  ('sophus-lie', 'ultrarare'),
  ('gottlob-frege', 'ultrarare'),
  ('giuseppe-peano', 'ultrarare'),
  ('jacques-hadamard', 'ultrarare'),
  ('elie-cartan', 'ultrarare'),
  ('henri-lebesgue', 'ultrarare'),
  ('g-h-hardy', 'ultrarare'),
  ('bertrand-russell', 'ultrarare'),
  ('hermann-weyl', 'ultrarare'),
  ('stefan-banach', 'ultrarare'),
  ('alfred-tarski', 'ultrarare'),
  ('andre-weil', 'ultrarare'),
  ('jean-pierre-serre', 'ultrarare'),
  ('claude-shannon', 'ultrarare'),
  ('john-nash', 'ultrarare'),
  ('paul-cohen', 'ultrarare'),
  ('michael-atiyah', 'ultrarare'),
  ('robert-langlands', 'ultrarare'),
  ('john-horton-conway', 'ultrarare'),
  ('william-thurston', 'ultrarare'),
  ('benoit-mandelbrot', 'ultrarare'),
  ('edward-witten', 'ultrarare'),
  ('maryna-viazovska', 'ultrarare'),
  ('teorema-del-valor-medio', 'ultrarare'),
  ('teorema-de-taylor', 'ultrarare'),
  ('teorema-de-bayes', 'ultrarare'),
  ('ley-de-los-grandes-numeros', 'ultrarare'),
  ('teorema-del-punto-fijo-de-brouwer', 'ultrarare'),
  ('teorema-del-punto-fijo-de-banach', 'ultrarare'),
  ('teorema-de-la-bola-peluda', 'ultrarare'),
  ('teorema-de-hahn-banach', 'ultrarare'),
  ('teorema-espectral', 'ultrarare'),
  ('teorema-de-liouville', 'ultrarare'),
  ('teorema-de-la-aplicacion-de-riemann', 'ultrarare'),
  ('formula-integral-de-cauchy', 'ultrarare'),
  ('teorema-chino-del-resto', 'ultrarare'),
  ('pequeno-teorema-de-fermat', 'ultrarare'),
  ('teorema-de-los-cuatro-cuadrados-de-lagrange', 'ultrarare'),
  ('teorema-de-dirichlet-sobre-progresiones', 'ultrarare'),
  ('problema-de-basilea', 'ultrarare'),
  ('formula-de-euler-para-poliedros', 'ultrarare'),
  ('teorema-de-la-curva-de-jordan', 'ultrarare'),
  ('teorema-de-los-ceros-de-hilbert', 'ultrarare'),
  ('teorema-de-la-base-de-hilbert', 'ultrarare'),
  ('teoremas-de-sylow', 'ultrarare'),
  ('teorema-de-feit-thompson', 'ultrarare'),
  ('teorema-de-cantor-bernstein-schroder', 'ultrarare'),
  ('teorema-de-completitud-de-godel', 'ultrarare'),
  ('teorema-de-indefinibilidad-de-tarski', 'ultrarare'),
  ('teorema-de-ramsey', 'ultrarare'),
  ('teorema-de-szemeredi', 'ultrarare'),
  ('teorema-de-imposibilidad-de-arrow', 'ultrarare'),
  ('teorema-de-nash', 'ultrarare'),
  ('teorema-minimax', 'ultrarare'),
  ('teorema-de-muestreo-de-nyquist-shannon', 'ultrarare'),
  ('teorema-de-codificacion-de-canal-de-shannon', 'ultrarare'),
  ('trascendencia-de-pi', 'ultrarare'),
  ('irracionalidad-de-la-raiz-de-2', 'ultrarare'),
  ('teorema-de-la-funcion-inversa', 'ultrarare'),
  ('teorema-de-gelfond-schneider', 'ultrarare'),
  ('teorema-del-panal', 'ultrarare'),
  ('conjetura-de-kepler', 'ultrarare'),
  ('empaquetamiento-de-esferas-en-dimension-8', 'ultrarare'),
  ('teorema-de-zhang-sobre-huecos-entre-primos', 'ultrarare'),
  ('limite', 'ultrarare'),
  ('axioma-de-eleccion', 'ultrarare'),
  ('axiomas-zfc', 'ultrarare'),
  ('espacio-de-hilbert', 'ultrarare'),
  ('espacio-vectorial', 'ultrarare'),
  ('categoria', 'ultrarare'),
  ('curva-eliptica', 'ultrarare'),
  ('forma-modular', 'ultrarare'),
  ('numero-primo', 'ultrarare'),
  ('numero-complejo', 'ultrarare'),
  ('cuaterniones', 'ultrarare'),
  ('octoniones', 'ultrarare'),
  ('cinta-de-mobius', 'ultrarare'),
  ('botella-de-klein', 'ultrarare'),
  ('homologia', 'ultrarare'),
  ('grupo-fundamental', 'ultrarare'),
  ('grupo-de-lie', 'ultrarare'),
  ('tensor-de-curvatura-de-riemann', 'ultrarare'),
  ('integral-de-lebesgue', 'ultrarare'),
  ('distribucion-normal', 'ultrarare'),
  ('atractor-de-lorenz', 'ultrarare'),
  ('fractal', 'ultrarare'),
  ('funcion-gamma', 'ultrarare'),
  ('ecuacion-de-schrodinger', 'ultrarare'),
  ('ecuaciones-de-maxwell', 'ultrarare'),
  ('ecuaciones-de-campo-de-einstein', 'ultrarare'),
  ('numeros-p-adicos', 'ultrarare'),
  ('numero-de-graham', 'ultrarare'),
  ('numero-trascendente', 'ultrarare'),
  ('conjetura-de-schanuel', 'ultrarare'),
  ('conjetura-de-hadwiger', 'ultrarare'),
  ('problema-del-subespacio-invariante', 'ultrarare'),
  ('zenon-de-elea', 'rare'),
  ('eudoxo-de-cnido', 'rare'),
  ('heron-de-alejandria', 'rare'),
  ('ptolomeo', 'rare'),
  ('menelao-de-alejandria', 'rare'),
  ('papo-de-alejandria', 'rare'),
  ('zu-chongzhi', 'rare'),
  ('qin-jiushao', 'rare'),
  ('bhaskara-ii', 'rare'),
  ('al-kashi', 'rare'),
  ('ibn-al-haytham', 'rare'),
  ('nasir-al-din-al-tusi', 'rare'),
  ('nicole-oresme', 'rare'),
  ('niccolo-tartaglia', 'rare'),
  ('rafael-bombelli', 'rare'),
  ('simon-stevin', 'rare'),
  ('johannes-kepler', 'rare'),
  ('galileo-galilei', 'rare'),
  ('marin-mersenne', 'rare'),
  ('girard-desargues', 'rare'),
  ('bonaventura-cavalieri', 'rare'),
  ('john-wallis', 'rare'),
  ('christiaan-huygens', 'rare'),
  ('isaac-barrow', 'rare'),
  ('james-gregory', 'rare'),
  ('seki-takakazu', 'rare'),
  ('guillaume-de-l-hopital', 'rare'),
  ('abraham-de-moivre', 'rare'),
  ('brook-taylor', 'rare'),
  ('colin-maclaurin', 'rare'),
  ('daniel-bernoulli', 'rare'),
  ('thomas-bayes', 'rare'),
  ('maria-gaetana-agnesi', 'rare'),
  ('emilie-du-chatelet', 'rare'),
  ('gaspard-monge', 'rare'),
  ('paolo-ruffini', 'rare'),
  ('simeon-denis-poisson', 'rare'),
  ('bernard-bolzano', 'rare'),
  ('jean-victor-poncelet', 'rare'),
  ('charles-babbage', 'rare'),
  ('george-green', 'rare'),
  ('gabriel-lame', 'rare'),
  ('jakob-steiner', 'rare'),
  ('august-ferdinand-mobius', 'rare'),
  ('hermann-grassmann', 'rare'),
  ('joseph-liouville', 'rare'),
  ('ernst-kummer', 'rare'),
  ('james-joseph-sylvester', 'rare'),
  ('george-gabriel-stokes', 'rare'),
  ('pafnuti-chebyshov', 'rare'),
  ('charles-hermite', 'rare'),
  ('gotthold-eisenstein', 'rare'),
  ('leopold-kronecker', 'rare'),
  ('florence-nightingale', 'rare'),
  ('james-clerk-maxwell', 'rare'),
  ('camille-jordan', 'rare'),
  ('georg-frobenius', 'rare'),
  ('ferdinand-von-lindemann', 'rare'),
  ('gregorio-ricci-curbastro', 'rare'),
  ('andrei-markov', 'rare'),
  ('aleksandr-liapunov', 'rare'),
  ('vito-volterra', 'rare'),
  ('hermann-minkowski', 'rare'),
  ('felix-hausdorff', 'rare'),
  ('emile-borel', 'rare'),
  ('ernst-zermelo', 'rare'),
  ('tullio-levi-civita', 'rare'),
  ('constantin-caratheodory', 'rare'),
  ('edmund-landau', 'rare'),
  ('maurice-frechet', 'rare'),
  ('albert-einstein', 'rare'),
  ('luitzen-brouwer', 'rare'),
  ('waclaw-sierpinski', 'rare'),
  ('george-david-birkhoff', 'rare'),
  ('john-edensor-littlewood', 'rare'),
  ('george-polya', 'rare'),
  ('ronald-fisher', 'rare'),
  ('norbert-wiener', 'rare'),
  ('emil-artin', 'rare'),
  ('oscar-zariski', 'rare'),
  ('mary-cartwright', 'rare'),
  ('alonzo-church', 'rare'),
  ('frank-ramsey', 'rare'),
  ('stanislaw-ulam', 'rare'),
  ('shiing-shen-chern', 'rare'),
  ('israel-gelfand', 'rare'),
  ('kiyoshi-ito', 'rare'),
  ('atle-selberg', 'rare'),
  ('julia-robinson', 'rare'),
  ('katherine-johnson', 'rare'),
  ('harish-chandra', 'rare'),
  ('rene-thom', 'rare'),
  ('yutaka-taniyama', 'rare'),
  ('goro-shimura', 'rare'),
  ('stephen-smale', 'rare'),
  ('john-milnor', 'rare'),
  ('roger-penrose', 'rare'),
  ('john-tate', 'rare'),
  ('yakov-sinai', 'rare'),
  ('vladimir-arnold', 'rare'),
  ('donald-knuth', 'rare'),
  ('karen-uhlenbeck', 'rare'),
  ('mijail-gromov', 'rare'),
  ('pierre-deligne', 'rare'),
  ('shing-tung-yau', 'rare'),
  ('simon-donaldson', 'rare'),
  ('gerd-faltings', 'rare'),
  ('teorema-de-tales', 'rare'),
  ('teorema-del-valor-intermedio', 'rare'),
  ('teorema-de-bolzano', 'rare'),
  ('teorema-de-weierstrass', 'rare'),
  ('teorema-de-rolle', 'rare'),
  ('regla-de-l-hopital', 'rare'),
  ('teorema-de-bolzano-weierstrass', 'rare'),
  ('teorema-de-heine-borel', 'rare'),
  ('teorema-de-green', 'rare'),
  ('teorema-de-la-divergencia', 'rare'),
  ('teorema-de-fubini', 'rare'),
  ('teorema-de-la-convergencia-dominada', 'rare'),
  ('teorema-de-wilson', 'rare'),
  ('teorema-de-euler-sobre-congruencias', 'rare'),
  ('identidad-de-bezout', 'rare'),
  ('teorema-de-lagrange-sobre-grupos', 'rare'),
  ('primer-teorema-de-isomorfia', 'rare'),
  ('teorema-de-cayley', 'rare'),
  ('teorema-de-cayley-hamilton', 'rare'),
  ('teorema-rango-nulidad', 'rare'),
  ('teorema-de-rouche-frobenius', 'rare'),
  ('teorema-del-binomio', 'rare'),
  ('formula-de-de-moivre', 'rare'),
  ('formula-de-euler', 'rare'),
  ('formula-de-stirling', 'rare'),
  ('desigualdad-de-cauchy-schwarz', 'rare'),
  ('desigualdad-triangular', 'rare'),
  ('desigualdad-isoperimetrica', 'rare'),
  ('desigualdad-de-jensen', 'rare'),
  ('desigualdad-de-chebyshev', 'rare'),
  ('teorema-de-los-siete-puentes-de-konigsberg', 'rare'),
  ('teorema-de-kuratowski', 'rare'),
  ('teorema-de-hall', 'rare'),
  ('teorema-de-turan', 'rare'),
  ('teorema-del-flujo-maximo-y-corte-minimo', 'rare'),
  ('teorema-de-los-numeros-pentagonales', 'rare'),
  ('teorema-de-borsuk-ulam', 'rare'),
  ('teorema-del-sandwich-de-jamon', 'rare'),
  ('teorema-de-seifert-van-kampen', 'rare'),
  ('teorema-de-clasificacion-de-superficies', 'rare'),
  ('teorema-de-zermelo-del-buen-orden', 'rare'),
  ('lema-de-zorn', 'rare'),
  ('teorema-de-lowenheim-skolem', 'rare'),
  ('teorema-de-compacidad', 'rare'),
  ('teorema-de-perron-frobenius', 'rare'),
  ('teorema-de-picard-lindelof', 'rare'),
  ('teorema-de-aproximacion-de-weierstrass', 'rare'),
  ('teorema-de-baire', 'rare'),
  ('teorema-de-ptolomeo', 'rare'),
  ('teorema-de-morley', 'rare'),
  ('teorema-de-desargues', 'rare'),
  ('teorema-de-pascal', 'rare'),
  ('porismo-de-poncelet', 'rare'),
  ('periodo-tres-implica-caos', 'rare'),
  ('teorema-de-poincare-bendixson', 'rare'),
  ('teorema-de-recurrencia-de-poincare', 'rare'),
  ('teorema-ergodico-de-birkhoff', 'rare'),
  ('teorema-kam', 'rare'),
  ('lema-de-yoneda', 'rare'),
  ('teorema-de-krull', 'rare'),
  ('teorema-de-los-dos-cuadrados-de-fermat', 'rare'),
  ('teorema-de-euclides-euler', 'rare'),
  ('postulado-de-bertrand', 'rare'),
  ('teorema-de-inmersion-de-nash', 'rare'),
  ('teorema-de-radon-nikodym', 'rare'),
  ('continuidad', 'rare'),
  ('serie-de-taylor', 'rare'),
  ('serie-de-fourier', 'rare'),
  ('funcion-holomorfa', 'rare'),
  ('delta-de-dirac', 'rare'),
  ('transformada-de-laplace', 'rare'),
  ('gradiente', 'rare'),
  ('laplaciano', 'rare'),
  ('ecuacion-diferencial', 'rare'),
  ('ecuacion-del-calor', 'rare'),
  ('ecuacion-de-ondas', 'rare'),
  ('espacio-de-banach', 'rare'),
  ('espacio-metrico', 'rare'),
  ('topologia', 'rare'),
  ('compacidad', 'rare'),
  ('homeomorfismo', 'rare'),
  ('caracteristica-de-euler', 'rare'),
  ('nudo', 'rare'),
  ('toro', 'rare'),
  ('espacio-proyectivo', 'rare'),
  ('geodesica', 'rare'),
  ('geometria-hiperbolica', 'rare'),
  ('anillo', 'rare'),
  ('cuerpo', 'rare'),
  ('ideal', 'rare'),
  ('homomorfismo', 'rare'),
  ('grupo-simetrico', 'rare'),
  ('autovalores-y-autovectores', 'rare'),
  ('determinante', 'rare'),
  ('cuerpo-finito', 'rare'),
  ('producto-tensorial', 'rare'),
  ('funtor', 'rare'),
  ('funcion-phi-de-euler', 'rare'),
  ('funcion-de-mobius', 'rare'),
  ('congruencia', 'rare'),
  ('fraccion-continua', 'rare'),
  ('ecuacion-de-pell', 'rare'),
  ('numero-algebraico', 'rare'),
  ('constante-de-euler-mascheroni', 'rare'),
  ('criptografia-rsa', 'rare'),
  ('numero-cardinal', 'rare'),
  ('numero-ordinal', 'rare'),
  ('axiomas-de-peano', 'rare'),
  ('paradoja-de-russell', 'rare'),
  ('calculo-lambda', 'rare'),
  ('funcion-de-ackermann', 'rare'),
  ('numero-de-ramsey', 'rare'),
  ('grafo', 'rare'),
  ('funcion-generatriz', 'rare'),
  ('numeros-de-catalan', 'rare'),
  ('cadena-de-markov', 'rare'),
  ('movimiento-browniano', 'rare'),
  ('martingala', 'rare'),
  ('distribucion-de-poisson', 'rare'),
  ('espacio-de-probabilidad', 'rare'),
  ('entropia-de-shannon', 'rare'),
  ('aplicacion-logistica', 'rare'),
  ('conjunto-de-cantor', 'rare'),
  ('triangulo-de-sierpinski', 'rare'),
  ('curva-de-koch', 'rare'),
  ('conjunto-de-julia', 'rare'),
  ('exponente-de-liapunov', 'rare'),
  ('metodo-de-newton', 'rare'),
  ('transformada-rapida-de-fourier', 'rare'),
  ('equilibrio-de-nash', 'rare'),
  ('multiplicadores-de-lagrange', 'rare'),
  ('teselacion-de-penrose', 'rare'),
  ('conjetura-de-legendre', 'rare'),
  ('existencia-de-perfectos-impares', 'rare'),
  ('conjetura-de-erdos-straus', 'rare'),
  ('conjetura-de-beal', 'rare'),
  ('problema-del-cuadrado-inscrito', 'rare'),
  ('irracionalidad-de-la-constante-de-euler', 'rare'),
  ('problema-de-hadwiger-nelson', 'rare'),
  ('aristoteles', 'common'),
  ('platon', 'common'),
  ('democrito', 'common'),
  ('hiparco-de-nicea', 'common'),
  ('ahmes', 'common'),
  ('teano', 'common'),
  ('al-karaji', 'common'),
  ('thabit-ibn-qurra', 'common'),
  ('al-biruni', 'common'),
  ('yang-hui', 'common'),
  ('luca-pacioli', 'common'),
  ('johannes-muller-regiomontano', 'common'),
  ('robert-recorde', 'common'),
  ('ludovico-ferrari', 'common'),
  ('pedro-nunes', 'common'),
  ('thomas-harriot', 'common'),
  ('william-oughtred', 'common'),
  ('henry-briggs', 'common'),
  ('evangelista-torricelli', 'common'),
  ('gilles-de-roberval', 'common'),
  ('pierre-varignon', 'common'),
  ('michel-rolle', 'common'),
  ('giovanni-ceva', 'common'),
  ('roger-cotes', 'common'),
  ('james-stirling', 'common'),
  ('gabriel-cramer', 'common'),
  ('etienne-bezout', 'common'),
  ('christian-goldbach', 'common'),
  ('alexis-clairaut', 'common'),
  ('johann-heinrich-lambert', 'common'),
  ('alexandre-theophile-vandermonde', 'common'),
  ('caspar-wessel', 'common'),
  ('jean-robert-argand', 'common'),
  ('lorenzo-mascheroni', 'common'),
  ('mary-somerville', 'common'),
  ('friedrich-bessel', 'common'),
  ('claude-louis-navier', 'common'),
  ('jacques-binet', 'common'),
  ('michel-chasles', 'common'),
  ('charles-francois-sturm', 'common'),
  ('augustus-de-morgan', 'common'),
  ('pierre-francois-verhulst', 'common'),
  ('johann-benedict-listing', 'common'),
  ('eugene-catalan', 'common'),
  ('ludwig-schlafli', 'common'),
  ('francis-galton', 'common'),
  ('enrico-betti', 'common'),
  ('lewis-carroll', 'common'),
  ('john-venn', 'common'),
  ('ludwig-sylow', 'common'),
  ('ludwig-boltzmann', 'common'),
  ('thorvald-thiele', 'common'),
  ('gosta-mittag-leffler', 'common'),
  ('christine-ladd-franklin', 'common'),
  ('oliver-heaviside', 'common'),
  ('emile-picard', 'common'),
  ('karl-pearson', 'common'),
  ('charlotte-angas-scott', 'common'),
  ('grace-chisholm-young', 'common'),
  ('axel-thue', 'common'),
  ('helge-von-koch', 'common'),
  ('philippa-fawcett', 'common'),
  ('thomas-bromwich', 'common'),
  ('issai-schur', 'common'),
  ('paul-levy', 'common'),
  ('hugo-steinhaus', 'common'),
  ('abraham-fraenkel', 'common'),
  ('gaston-julia', 'common'),
  ('solomon-lefschetz', 'common'),
  ('heinz-hopf', 'common'),
  ('raymond-smullyan', 'common'),
  ('kazimierz-kuratowski', 'common'),
  ('haskell-curry', 'common'),
  ('paul-dirac', 'common'),
  ('grace-hopper', 'common'),
  ('harold-coxeter', 'common'),
  ('lothar-collatz', 'common'),
  ('pal-turan', 'common'),
  ('edward-lorenz', 'common'),
  ('martin-gardner', 'common'),
  ('david-blackwell', 'common'),
  ('richard-hamming', 'common'),
  ('edsger-dijkstra', 'common'),
  ('ronald-graham', 'common'),
  ('julio-rey-pastor', 'common'),
  ('luis-santalo', 'common'),
  ('miguel-de-guzman', 'common'),
  ('alicia-boole-stott', 'common'),
  ('joan-clarke', 'common'),
  ('dorothy-vaughan', 'common'),
  ('manjul-bhargava', 'common'),
  ('cedric-villani', 'common'),
  ('yitang-zhang', 'common'),
  ('ben-green', 'common'),
  ('peter-scholze', 'common'),
  ('june-huh', 'common'),
  ('james-maynard', 'common'),
  ('hugo-duminil-copin', 'common'),
  ('artur-avila', 'common'),
  ('alessio-figalli', 'common'),
  ('caucher-birkar', 'common'),
  ('akshay-venkatesh', 'common'),
  ('martin-hairer', 'common'),
  ('ingrid-daubechies', 'common'),
  ('yuri-matiyasevich', 'common'),
  ('endre-szemeredi', 'common'),
  ('laszlo-lovasz', 'common'),
  ('teorema-del-angulo-inscrito', 'common'),
  ('suma-de-los-angulos-de-un-triangulo', 'common'),
  ('teorema-del-seno', 'common'),
  ('teorema-del-coseno', 'common'),
  ('teorema-de-la-altura', 'common'),
  ('teorema-del-cateto', 'common'),
  ('formula-de-heron', 'common'),
  ('teorema-de-pick', 'common'),
  ('teorema-de-ceva', 'common'),
  ('teorema-de-menelao', 'common'),
  ('teorema-de-viviani', 'common'),
  ('teorema-de-varignon', 'common'),
  ('teorema-de-napoleon', 'common'),
  ('recta-de-euler', 'common'),
  ('circunferencia-de-los-nueve-puntos', 'common'),
  ('teorema-de-la-bisectriz', 'common'),
  ('teorema-de-las-cuerdas', 'common'),
  ('teorema-del-resto', 'common'),
  ('regla-de-ruffini', 'common'),
  ('formula-cuadratica', 'common'),
  ('formulas-de-cardano-vieta', 'common'),
  ('regla-de-cramer', 'common'),
  ('teorema-de-las-raices-racionales', 'common'),
  ('identidades-notables', 'common'),
  ('algoritmo-de-euclides', 'common'),
  ('lema-de-euclides', 'common'),
  ('criba-de-eratostenes', 'common'),
  ('suma-de-gauss', 'common'),
  ('suma-de-una-serie-geometrica', 'common'),
  ('divergencia-de-la-serie-armonica', 'common'),
  ('regla-de-la-cadena', 'common'),
  ('regla-del-producto', 'common'),
  ('integracion-por-partes', 'common'),
  ('teorema-del-emparedado', 'common'),
  ('principio-del-palomar', 'common'),
  ('principio-de-inclusion-exclusion', 'common'),
  ('identidad-de-pascal', 'common'),
  ('lema-del-apreton-de-manos', 'common'),
  ('formula-de-cayley-para-arboles', 'common'),
  ('leyes-de-de-morgan', 'common'),
  ('modus-ponens', 'common'),
  ('principio-de-induccion', 'common'),
  ('teorema-de-la-probabilidad-total', 'common'),
  ('paradoja-del-cumpleanos', 'common'),
  ('problema-de-monty-hall', 'common'),
  ('desigualdad-aritmetico-geometrica', 'common'),
  ('desigualdad-de-bernoulli', 'common'),
  ('suma-de-los-primeros-impares', 'common'),
  ('teorema-de-nicomaco', 'common'),
  ('formula-de-binet', 'common'),
  ('numero-natural', 'common'),
  ('numero-entero', 'common'),
  ('numero-racional', 'common'),
  ('numero-real', 'common'),
  ('numero-irracional', 'common'),
  ('numero-par-e-impar', 'common'),
  ('numero-compuesto', 'common'),
  ('numero-perfecto', 'common'),
  ('numeros-amigos', 'common'),
  ('numeros-triangulares', 'common'),
  ('sucesion-de-fibonacci', 'common'),
  ('primos-de-mersenne', 'common'),
  ('numero-de-fermat', 'common'),
  ('maximo-comun-divisor', 'common'),
  ('minimo-comun-multiplo', 'common'),
  ('numeros-de-bernoulli', 'common'),
  ('numero-de-hardy-ramanujan', 'common'),
  ('fraccion', 'common'),
  ('porcentaje', 'common'),
  ('valor-absoluto', 'common'),
  ('factorial', 'common'),
  ('permutacion', 'common'),
  ('combinacion', 'common'),
  ('triangulo-de-pascal', 'common'),
  ('arbol', 'common'),
  ('cuadrado-magico', 'common'),
  ('cuadrado-latino', 'common'),
  ('camino-hamiltoniano', 'common'),
  ('camino-euleriano', 'common'),
  ('punto', 'common'),
  ('recta', 'common'),
  ('angulo', 'common'),
  ('radian', 'common'),
  ('circunferencia', 'common'),
  ('area-del-circulo', 'common'),
  ('elipse', 'common'),
  ('parabola', 'common'),
  ('hiperbola', 'common'),
  ('triangulo-equilatero', 'common'),
  ('hexagono-regular', 'common'),
  ('solidos-platonicos', 'common'),
  ('cubo', 'common'),
  ('esfera', 'common'),
  ('cono', 'common'),
  ('cilindro', 'common'),
  ('piramide', 'common'),
  ('teselacion', 'common'),
  ('simetria', 'common'),
  ('homotecia', 'common'),
  ('vector', 'common'),
  ('producto-escalar', 'common'),
  ('producto-vectorial', 'common'),
  ('coordenadas-cartesianas', 'common'),
  ('coordenadas-polares', 'common'),
  ('seno', 'common'),
  ('coseno', 'common'),
  ('tangente', 'common'),
  ('espiral-de-arquimedes', 'common'),
  ('espiral-logaritmica', 'common'),
  ('cicloide', 'common'),
  ('cardioide', 'common'),
  ('catenaria', 'common'),
  ('baricentro', 'common'),
  ('funcion', 'common'),
  ('funcion-inyectiva', 'common'),
  ('funcion-sobreyectiva', 'common'),
  ('funcion-exponencial', 'common'),
  ('logaritmo', 'common'),
  ('sucesion', 'common'),
  ('progresion-aritmetica', 'common'),
  ('progresion-geometrica', 'common'),
  ('asintota', 'common'),
  ('funcion-convexa', 'common'),
  ('punto-de-inflexion', 'common'),
  ('funciones-hiperbolicas', 'common'),
  ('polinomio', 'common'),
  ('ecuacion', 'common'),
  ('matriz', 'common'),
  ('matriz-identidad', 'common'),
  ('matriz-inversa', 'common'),
  ('traza', 'common'),
  ('propiedad-conmutativa', 'common'),
  ('propiedad-asociativa', 'common'),
  ('propiedad-distributiva', 'common'),
  ('discriminante', 'common'),
  ('conjunto', 'common'),
  ('conjunto-vacio', 'common'),
  ('union-e-interseccion', 'common'),
  ('conjunto-potencia', 'common'),
  ('producto-cartesiano', 'common'),
  ('diagrama-de-venn', 'common'),
  ('tabla-de-verdad', 'common'),
  ('cuantificadores', 'common'),
  ('reduccion-al-absurdo', 'common'),
  ('relacion-de-equivalencia', 'common'),
  ('algebra-de-boole', 'common'),
  ('probabilidad', 'common'),
  ('esperanza-matematica', 'common'),
  ('varianza', 'common'),
  ('desviacion-tipica', 'common'),
  ('distribucion-binomial', 'common'),
  ('distribucion-uniforme', 'common'),
  ('independencia-de-sucesos', 'common'),
  ('correlacion', 'common'),
  ('media-mediana-y-moda', 'common'),
  ('minimos-cuadrados', 'common'),
  ('interpolacion-de-lagrange', 'common'),
  ('eliminacion-de-gauss', 'common'),
  ('metodo-de-biseccion', 'common'),
  ('metodo-de-euler', 'common'),
  ('sistema-binario', 'common'),
  ('algoritmo', 'common'),
  ('notacion-o-grande', 'common'),
  ('interes-compuesto', 'common'),
  ('automata-celular', 'common'),
  ('juego-de-la-vida', 'common'),
  ('punto-fijo', 'common'),
  ('pendulo-doble', 'common'),
  ('cuboide-de-euler-perfecto', 'common'),
  ('problema-de-los-numeros-de-lychrel', 'common')
on conflict (id) do update set rareza = excluded.rareza, activa = true;

delete from juego.misiones;
insert into juego.misiones(id, orden, texto, clave, meta, premio, diaria) values
  ('d-open', 0, 'Abre 5 sobres', 'open', 5, 3, true),
  ('d-new', 1, 'Consigue 3 cartas que no tengas', 'new', 3, 2, true),
  ('d-ultra', 2, 'Saca una carta Ultrarare o mejor', 'ultra', 1, 2, true),
  ('d-holo', 3, 'Saca una carta holo', 'holo', 1, 1, true),
  ('d-trade', 4, 'Completa un intercambio', 'trade', 1, 1, true),
  ('m-50', 5, 'Saca 50 cartas distintas en tus sobres', 'unique', 50, 5, false),
  ('m-150', 6, 'Saca 150 cartas distintas en tus sobres', 'unique', 150, 10, false),
  ('m-300', 7, 'Saca 300 cartas distintas en tus sobres', 'unique', 300, 15, false),
  ('m-500', 8, 'Saca 500 cartas distintas en tus sobres', 'unique', 500, 20, false),
  ('m-all', 9, 'Saca todas las cartas de la colección', 'unique', 742, 50, false),
  ('m-mythic', 10, 'Saca tu primera Mythic', 'mythic', 1, 5, false),
  ('m-legend', 11, 'Saca tu primer problema del milenio', 'legendary', 1, 10, false),
  ('m-legends', 12, 'Saca los siete problemas del milenio', 'legendary', 7, 50, false),
  ('m-100p', 13, 'Abre 100 sobres', 'opened', 100, 10, false),
  ('m-1000p', 14, 'Abre 1000 sobres', 'opened', 1000, 40, false);

-- ---------------------------------------------------------------- piezas internas

create or replace function juego.ahora() returns bigint language sql volatile set search_path = '' as
$$ select floor(extract(epoch from clock_timestamp()))::bigint $$;

-- Número al azar entre 0 y 1. random() de Postgres se puede llegar a predecir; esto no.
create or replace function juego.azar() returns double precision language sql volatile set search_path = '' as
$$ select ('x' || substr(replace(gen_random_uuid()::text, '-', ''), 1, 12))::bit(48)::bigint / 281474976710656::double precision $$;

-- PTxyz hace que Supabase responda con el código HTTP xyz.
create or replace function juego.fallo(p_status int, p_texto text) returns void language plpgsql set search_path = '' as $$
begin
  raise exception using errcode = 'PT' || p_status, message = p_texto;
end $$;

-- Identidad de quien llama, sacada de su sesión firmada por Supabase. Con p_bloquea, sus
-- peticiones simultáneas esperan turno: dos a la vez no pueden gastar el mismo sobre.
create or replace function juego.yo(p_bloquea boolean default false) returns juego.jugadores
language plpgsql set search_path = '' as $$
declare v juego.jugadores;
begin
  if p_bloquea then
    select * into v from juego.jugadores where id = auth.uid() for no key update;
  else
    select * into v from juego.jugadores where id = auth.uid();
  end if;
  if v.id is null then perform juego.fallo(401, 'Inicia sesión para continuar.'); end if;
  return v;
end $$;

-- Sobres acumulados hasta ahora. Los de premio pueden pasar del máximo; mientras tanto el contador se detiene.
create or replace function juego.acumula(inout packs int, inout tick bigint, p_ahora bigint)
language plpgsql immutable set search_path = '' as $$
declare v_nuevos bigint := greatest(0, (p_ahora - tick) / 300);
begin
  if packs >= 20 then
    tick := p_ahora;
  elsif packs + v_nuevos >= 20 then
    packs := 20;
    tick := p_ahora;
  else
    packs := packs + v_nuevos;
    tick := tick + v_nuevos * 300;
  end if;
end $$;

create or replace function juego.estado_sobres(p_packs int, p_tick bigint, p_ahora bigint) returns jsonb
language sql immutable set search_path = '' as $$
  select jsonb_build_object('packs', p_packs, 'max', 20, 'every', 300,
    'next', case when p_packs >= 20 then null else p_tick + 300 - p_ahora end)
$$;

create or replace function juego.suma(p_jugador uuid, p_ahora bigint, p_clave text, p_n bigint default 1) returns void
language sql set search_path = '' as $$
  insert into juego.progreso as p select p_jugador, (p_ahora / 86400)::int, p_clave, p_n::int where p_n > 0
  on conflict (jugador, dia, clave) do update set n = p.n + excluded.n
$$;

create or replace function juego.hoy(p_jugador uuid, p_ahora bigint, p_clave text) returns int
language sql stable set search_path = '' as $$
  select coalesce((select n from juego.progreso where jugador = p_jugador and dia = p_ahora / 86400 and clave = p_clave), 0)
$$;

create or replace function juego.da_carta(p_jugador uuid, p_carta text, p_holo boolean, p_ahora bigint) returns void
language sql set search_path = '' as $$
  insert into juego.owned as o values (p_jugador, p_carta, (not p_holo)::int, p_holo::int, p_ahora)
  on conflict (jugador, carta) do update set n = o.n + excluded.n, h = o.h + excluded.h, last = excluded.last
$$;

-- La copia k vale 1/k; las holo cuentan primero y valen más.
create or replace function juego.recalcula(p_jugador uuid) returns void language sql set search_path = '' as $$
  update juego.jugadores j set score = t.score, uniq = t.uniq, holos = t.holos, total = t.total
  from (
    select coalesce(floor(round(sum(r.puntos * v.suma), 6)), 0)::bigint as score, count(*)::int as uniq,
           (count(*) filter (where o.h > 0))::int as holos, coalesce(sum(o.n + o.h), 0)::int as total
    from juego.owned o join juego.cartas c on c.id = o.carta and c.activa join juego.rarezas r on r.id = c.rareza
    cross join lateral (select sum(case when k <= o.h then 3 else 1 end / k::numeric) as suma
                        from generate_series(1, o.n + o.h) k) v
    where o.jugador = p_jugador) t
  where j.id = p_jugador
$$;

create or replace function juego.sortea(p_minimo int, out carta text, out holo boolean)
language plpgsql volatile set search_path = '' as $$
declare v_r record; v_x double precision; v_rareza text; v_n int;
begin
  v_x := juego.azar() * (select sum(prob) from juego.rarezas where orden >= p_minimo);
  for v_r in select * from juego.rarezas where orden >= p_minimo order by orden loop
    v_rareza := v_r.id;
    exit when v_x < v_r.prob;
    v_x := v_x - v_r.prob;
  end loop;
  select count(*) into v_n from juego.cartas where rareza = v_rareza and activa;
  v_n := floor(juego.azar() * v_n);
  select id into carta from juego.cartas where rareza = v_rareza and activa order by id offset v_n limit 1;
  holo := juego.azar() < 0.06;
end $$;

create or replace function juego.coleccion(p_jugador uuid) returns jsonb language sql stable set search_path = '' as $$
  select coalesce(jsonb_agg(jsonb_build_object('id', o.carta, 'n', o.n, 'h', o.h, 'last', o.last) order by o.last desc, o.carta), '[]')
  from juego.owned o join juego.cartas c on c.id = o.carta and c.activa where o.jugador = p_jugador
$$;

create or replace function juego.publico(p juego.jugadores) returns jsonb language sql stable set search_path = '' as $$
  select jsonb_build_object('name', p.nombre, 'score', p.score, 'unique', p.uniq, 'holos', p.holos, 'total', p.total,
    'opened', p.opened, 'created', p.creado, 'rank',
    (select 1 + count(*) from juego.jugadores x where x.score > p.score or (x.score = p.score and (x.creado, x.id) < (p.creado, p.id))))
$$;

create or replace function juego.busca(p_nombre text) returns juego.jugadores language plpgsql stable set search_path = '' as $$
declare v juego.jugadores;
begin
  select * into v from juego.jugadores where lower(nombre) = lower(p_nombre);
  if v.id is null then perform juego.fallo(404, 'No existe ningún jugador con ese nombre.'); end if;
  return v;
end $$;

create or replace function juego.lista_misiones(p juego.jugadores, p_ahora bigint)
returns table(id text, orden int, texto text, n int, meta int, premio int, diaria boolean, hecha boolean, recogida boolean)
language sql stable set search_path = '' as $$
  with sacadas as (
    select c.rareza from juego.pulled x join juego.cartas c on c.id = x.carta and c.activa where x.jugador = p.id
  ), q as (
    select m.*, case m.clave
        when 'unique' then (select count(*) from sacadas)
        when 'mythic' then (select count(*) from sacadas where rareza = 'mythic')
        when 'legendary' then (select count(*) from sacadas where rareza = 'legendary')
        when 'opened' then p.opened
        else juego.hoy(p.id, p_ahora, m.clave) end::int as va,
      exists(select 1 from juego.recogidas r where r.jugador = p.id and r.mision = m.id
             and r.dia = case when m.diaria then p_ahora / 86400 else 0 end) as ya
    from juego.misiones m)
  select q.id, q.orden, q.texto, case when ya then q.meta else least(va, q.meta) end, q.meta, q.premio, q.diaria,
         ya or va >= q.meta, ya from q
$$;

-- ---------------------------------------------------------------- lo que puede llamar la web

create or replace function public.gm_me() returns jsonb language plpgsql security definer set search_path = '' as $$
declare v juego.jugadores := juego.yo(); v_ahora bigint := juego.ahora(); v_packs int; v_tick bigint;
begin
  select a.packs, a.tick into v_packs, v_tick from juego.acumula(v.packs, v.tick, v_ahora) a;
  return juego.publico(v) || jsonb_build_object(
    'pack', juego.estado_sobres(v_packs, v_tick, v_ahora),
    'incoming', (select count(*) from juego.trades where dst = v.id and status = 'pending'),
    'claimable', (select count(*) from juego.lista_misiones(v, v_ahora) m where m.hecha and not m.recogida),
    'owned', juego.coleccion(v.id));
end $$;

create or replace function public.gm_player(p_name text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare v juego.jugadores := juego.busca(p_name);
begin
  return juego.publico(v) || jsonb_build_object('owned', juego.coleccion(v.id));
end $$;

create or replace function public.gm_leaderboard(p_page int default 1, p_q text default '') returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v_busca text := lower(left(coalesce(p_q, ''), 20)); v_total int; v_pages int; v_page int;
begin
  select count(*) into v_total from juego.jugadores where strpos(lower(nombre), v_busca) > 0 or v_busca = '';
  v_pages := greatest(1, ceil(v_total / 50.0));
  v_page := least(greatest(1, coalesce(p_page, 1)), v_pages);
  return jsonb_build_object('page', v_page, 'pages', v_pages, 'total', v_total,
    'players', (select count(*) from juego.jugadores),
    'rows', (select coalesce(jsonb_agg(jsonb_build_object('rank', t.rank, 'name', t.nombre, 'score', t.score,
                                                          'unique', t.uniq, 'holos', t.holos) order by t.rank), '[]')
             from (select * from (select nombre, score, uniq, holos, row_number() over (order by score desc, creado, id) as rank
                                  from juego.jugadores) x
                   where strpos(lower(x.nombre), v_busca) > 0 or v_busca = ''
                   order by x.rank limit 50 offset (v_page - 1) * 50) t));
end $$;

create or replace function public.gm_open() returns jsonb language plpgsql security definer set search_path = '' as $$
declare
  v juego.jugadores := juego.yo(true); v_ahora bigint := juego.ahora(); v_packs int; v_tick bigint;
  v_s record; v_orden int; v_nueva boolean; v_out jsonb := '[]'; v_nuevas int := 0; v_ultras int := 0; v_holos int := 0;
begin
  select a.packs, a.tick into v_packs, v_tick from juego.acumula(v.packs, v.tick, v_ahora) a;
  if v_packs < 1 then perform juego.fallo(409, 'No te quedan sobres. Espera al siguiente.'); end if;
  for i in 1..5 loop
    -- La última carta es siempre Rare o mejor.
    select * into v_s from juego.sortea(case when i = 5 then 1 else 0 end);
    select r.orden into v_orden from juego.cartas c join juego.rarezas r on r.id = c.rareza where c.id = v_s.carta;
    v_nueva := not exists(select 1 from juego.owned where jugador = v.id and carta = v_s.carta);
    perform juego.da_carta(v.id, v_s.carta, v_s.holo, v_ahora);
    insert into juego.pulled values (v.id, v_s.carta) on conflict do nothing;
    v_out := v_out || jsonb_build_object('id', v_s.carta, 'holo', v_s.holo, 'new', v_nueva, 'o', v_orden);
    v_nuevas := v_nuevas + v_nueva::int;
    v_ultras := v_ultras + (v_orden >= 2)::int;
    v_holos := v_holos + v_s.holo::int;
  end loop;
  update juego.jugadores set packs = v_packs - 1, tick = v_tick, opened = opened + 1 where id = v.id;
  perform juego.recalcula(v.id);
  perform juego.suma(v.id, v_ahora, 'open');
  perform juego.suma(v.id, v_ahora, 'new', v_nuevas);
  perform juego.suma(v.id, v_ahora, 'ultra', v_ultras);
  perform juego.suma(v.id, v_ahora, 'holo', v_holos);
  return jsonb_build_object(
    'cards', (select jsonb_agg(e - 'o' order by (e->>'o')::int, (e->>'holo')::boolean) from jsonb_array_elements(v_out) e),
    'pack', juego.estado_sobres(v_packs - 1, v_tick, v_ahora));
end $$;

create or replace function public.gm_quests() returns jsonb language plpgsql security definer set search_path = '' as $$
declare v juego.jugadores := juego.yo(); v_ahora bigint := juego.ahora();
begin
  return jsonb_build_object('reset', 86400 - v_ahora % 86400, 'quests',
    (select jsonb_agg(jsonb_build_object('id', m.id, 'text', m.texto, 'n', m.n, 'goal', m.meta, 'reward', m.premio,
                                         'daily', m.diaria, 'done', m.hecha, 'claimed', m.recogida) order by m.orden)
     from juego.lista_misiones(v, v_ahora) m));
end $$;

create or replace function public.gm_claim(p_id text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare v juego.jugadores := juego.yo(true); v_ahora bigint := juego.ahora(); v_m record; v_packs int; v_tick bigint;
begin
  select * into v_m from juego.lista_misiones(v, v_ahora) m where m.id = p_id;
  if v_m.id is null then perform juego.fallo(404, 'Esa misión no existe.'); end if;
  if v_m.recogida then perform juego.fallo(409, 'Ya has recogido esta recompensa.'); end if;
  if not v_m.hecha then perform juego.fallo(409, 'Todavía no has terminado esta misión.'); end if;
  insert into juego.recogidas values (v.id, p_id, case when v_m.diaria then v_ahora / 86400 else 0 end);
  select a.packs, a.tick into v_packs, v_tick from juego.acumula(v.packs, v.tick, v_ahora) a;
  update juego.jugadores set packs = v_packs + v_m.premio, tick = v_tick where id = v.id;
  return jsonb_build_object('reward', v_m.premio);
end $$;

-- ---------------------------------------------------------------- intercambios

-- Comprueba la lista que llega de la web y la devuelve limpia: [{"id", "holo"}].
create or replace function juego.lista_cartas(p jsonb) returns jsonb language plpgsql stable set search_path = '' as $$
declare v jsonb;
begin
  if p is null or jsonb_typeof(p) <> 'array' then perform juego.fallo(400, 'Elige al menos una carta de cada lado.'); end if;
  if jsonb_array_length(p) = 0 then perform juego.fallo(400, 'Elige al menos una carta de cada lado.'); end if;
  if jsonb_array_length(p) > 6 then
    perform juego.fallo(400, 'Puedes poner como máximo 6 cartas por lado.');
  end if;
  select jsonb_agg(jsonb_build_object('id', c.id, 'holo', coalesce(e->'holo' = 'true'::jsonb, false))) into v
  from jsonb_array_elements(p) e
  join juego.cartas c on jsonb_typeof(e) = 'object' and c.id = e->>'id' and c.activa;
  if coalesce(jsonb_array_length(v), 0) <> jsonb_array_length(p) then
    perform juego.fallo(400, 'Alguna de las cartas no existe.');
  end if;
  return v;
end $$;

create or replace function juego.tiene(p_jugador uuid, p_cartas jsonb) returns boolean language sql stable set search_path = '' as $$
  select not exists(
    select 1 from (select e->>'id' as id, (e->>'holo')::boolean as holo, count(*) as c
                   from jsonb_array_elements(p_cartas) e group by 1, 2) x
    left join juego.owned o on o.jugador = p_jugador and o.carta = x.id
    where coalesce(case when x.holo then o.h else o.n end, 0) < x.c)
$$;

create or replace function juego.valor(p_cartas jsonb) returns bigint language sql stable set search_path = '' as $$
  select sum(r.puntos * case when (e->>'holo')::boolean then 3 else 1 end)
  from jsonb_array_elements(p_cartas) e join juego.cartas c on c.id = e->>'id' join juego.rarezas r on r.id = c.rareza
$$;

-- Frenan las granjas de cuentas: crear muchas, abrir sus sobres y pasar lo bueno a una sola.
create or replace function juego.revisa_cambio(p_a uuid, p_b uuid, p_da jsonb, p_pide jsonb, p_ahora bigint) returns void
language plpgsql stable set search_path = '' as $$
declare v_da bigint := juego.valor(p_da); v_pide bigint := juego.valor(p_pide); v juego.jugadores;
begin
  if greatest(v_da, v_pide) > least(v_da, v_pide) * 3 then
    perform juego.fallo(400, 'El cambio está muy descompensado: un lado no puede valer más de 3 veces lo que el otro.');
  end if;
  for v in select * from juego.jugadores where id in (p_a, p_b) loop
    if p_ahora - v.creado < 259200 or v.opened < 30 then
      perform juego.fallo(403, v.nombre || ' aún no puede intercambiar. Hacen falta 3 días de antigüedad y 30 sobres abiertos.');
    end if;
    if juego.hoy(v.id, p_ahora, 'trade') >= 5 then
      perform juego.fallo(409, v.nombre || ' ya ha hecho 5 intercambios hoy.');
    end if;
  end loop;
end $$;

create or replace function public.gm_trade(p_to text, p_give jsonb, p_want jsonb) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  v juego.jugadores := juego.yo(true); v_otro juego.jugadores := juego.busca(p_to); v_ahora bigint := juego.ahora();
  v_da jsonb := juego.lista_cartas(p_give); v_pide jsonb := juego.lista_cartas(p_want); v_id bigint;
begin
  if v_otro.id = v.id then perform juego.fallo(400, 'No puedes intercambiar contigo.'); end if;
  perform juego.revisa_cambio(v.id, v_otro.id, v_da, v_pide, v_ahora);
  if (select count(*) from juego.trades where src = v.id and status = 'pending') >= 20 then
    perform juego.fallo(409, 'Tienes demasiadas propuestas pendientes. Cancela alguna.');
  end if;
  if juego.hoy(v.id, v_ahora, 'propose') >= 60 then
    perform juego.fallo(429, 'Has enviado demasiadas propuestas hoy. Vuelve mañana.');
  end if;
  if not juego.tiene(v.id, v_da) then perform juego.fallo(409, 'Ya no tienes alguna de las cartas que ofreces.'); end if;
  if not juego.tiene(v_otro.id, v_pide) then
    perform juego.fallo(409, 'El otro jugador ya no tiene alguna de esas cartas.');
  end if;
  perform juego.suma(v.id, v_ahora, 'propose');
  delete from juego.trades where src = v.id and status <> 'pending' and cerrado < v_ahora - 30 * 86400;
  insert into juego.trades(src, dst, creado) values (v.id, v_otro.id, v_ahora) returning id into v_id;
  insert into juego.trade_items
    select v_id, 'give', e->>'id', (e->>'holo')::boolean from jsonb_array_elements(v_da) e
    union all select v_id, 'want', e->>'id', (e->>'holo')::boolean from jsonb_array_elements(v_pide) e;
  return jsonb_build_object('id', v_id);
end $$;

create or replace function public.gm_answer(p_id bigint, p_accept boolean) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  v juego.jugadores := juego.yo(); v_ahora bigint := juego.ahora(); v_t juego.trades; v_i record; v_de uuid; v_a uuid;
  v_da jsonb; v_pide jsonb; v_status text;
begin
  select * into v_t from juego.trades where id = p_id and v.id in (src, dst) for update;
  if v_t.id is null then perform juego.fallo(404, 'Esa propuesta no existe.'); end if;
  if v_t.status <> 'pending' then perform juego.fallo(409, 'Esa propuesta ya está cerrada.'); end if;
  if p_accept is true then
    if v_t.dst <> v.id then perform juego.fallo(403, 'Solo puede aceptarla quien la recibe.'); end if;
    -- Se bloquean siempre en el mismo orden para que dos cambios cruzados no se queden esperándose.
    perform 1 from juego.jugadores where id in (v_t.src, v_t.dst) order by id for no key update;
    select jsonb_agg(jsonb_build_object('id', carta, 'holo', holo)) filter (where lado = 'give'),
           jsonb_agg(jsonb_build_object('id', carta, 'holo', holo)) filter (where lado = 'want')
      into v_da, v_pide from juego.trade_items where trade = v_t.id;
    v_da := juego.lista_cartas(v_da);
    v_pide := juego.lista_cartas(v_pide);
    perform juego.revisa_cambio(v_t.src, v_t.dst, v_da, v_pide, v_ahora);
    if not juego.tiene(v_t.src, v_da) or not juego.tiene(v_t.dst, v_pide) then
      perform juego.fallo(409, 'Uno de los dos ya no tiene alguna de las cartas.');
    end if;
    for v_i in select * from juego.trade_items where trade = v_t.id loop
      v_de := case when v_i.lado = 'give' then v_t.src else v_t.dst end;
      v_a := case when v_i.lado = 'give' then v_t.dst else v_t.src end;
      update juego.owned set n = n - (not v_i.holo)::int, h = h - v_i.holo::int where jugador = v_de and carta = v_i.carta;
      perform juego.da_carta(v_a, v_i.carta, v_i.holo, v_ahora);
    end loop;
    delete from juego.owned where jugador in (v_t.src, v_t.dst) and n = 0 and h = 0;
    perform juego.recalcula(v_t.src);
    perform juego.recalcula(v_t.dst);
    perform juego.suma(v_t.src, v_ahora, 'trade');
    perform juego.suma(v_t.dst, v_ahora, 'trade');
    v_status := 'accepted';
  else
    v_status := case when v_t.src = v.id then 'cancelled' else 'declined' end;
  end if;
  update juego.trades set status = v_status, cerrado = v_ahora where id = v_t.id;
  return jsonb_build_object('status', v_status);
end $$;

create or replace function public.gm_trades() returns jsonb language plpgsql security definer set search_path = '' as $$
declare v juego.jugadores := juego.yo();
begin
  return (
    select coalesce(jsonb_agg(jsonb_build_object('id', t.id, 'status', t.status, 'mine', t.mio, 'created', t.creado,
             'with', t.con, 'give', coalesce(i.mias, '[]'), 'get', coalesce(i.suyas, '[]'))
             order by t.status = 'pending' desc, coalesce(t.cerrado, t.creado) desc, t.id desc), '[]')
    from (select x.*, x.src = v.id as mio, j.nombre as con
          from juego.trades x join juego.jugadores j on j.id = case when x.src = v.id then x.dst else x.src end
          where v.id in (x.src, x.dst)
          order by x.status = 'pending' desc, coalesce(x.cerrado, x.creado) desc, x.id desc limit 80) t
    left join lateral (
      select jsonb_agg(jsonb_build_object('id', ti.carta, 'holo', ti.holo)) filter (where (ti.lado = 'give') = t.mio) as mias,
             jsonb_agg(jsonb_build_object('id', ti.carta, 'holo', ti.holo)) filter (where (ti.lado = 'give') <> t.mio) as suyas
      from juego.trade_items ti join juego.cartas c on c.id = ti.carta and c.activa where ti.trade = t.id) i on true);
end $$;

-- ---------------------------------------------------------------- altas

-- Cada cuenta nueva de Supabase recibe su jugador. Solo se admiten las que crea la web,
-- usuario@gachamath.internal, así que nadie puede registrarse con correos sueltos.
create or replace function juego.alta() returns trigger language plpgsql security definer set search_path = '' as $$
declare v_local text := split_part(new.email, '@', 1); v_nombre text; v_ahora bigint := juego.ahora();
begin
  if new.email is null or new.email !~ '^[a-z0-9_]{3,20}@gachamath\.internal$' then
    raise exception 'GachaMath: correo no permitido';
  end if;
  v_nombre := coalesce(new.raw_user_meta_data->>'username', new.raw_app_meta_data->>'username', v_local);
  if lower(v_nombre) <> v_local then v_nombre := v_local; end if;
  insert into juego.jugadores(id, nombre, creado, packs, tick) values (new.id, v_nombre, v_ahora, 10, v_ahora)
  on conflict (id) do nothing;
  return new;
end $$;

create or replace function juego.correo_fijo() returns trigger language plpgsql security definer set search_path = '' as $$
begin
  raise exception 'GachaMath: el correo de la cuenta no se puede cambiar';
end $$;

create or replace trigger gachamath_alta after insert on auth.users for each row execute function juego.alta();
create or replace trigger gachamath_correo after update of email on auth.users for each row
  when (old.email is distinct from new.email) execute function juego.correo_fijo();

-- Cuentas creadas antes de instalar esto.
insert into juego.jugadores(id, nombre, creado, packs, tick)
  select u.id, case when lower(u.raw_app_meta_data->>'username') = split_part(u.email, '@', 1)
                    then u.raw_app_meta_data->>'username' else split_part(u.email, '@', 1) end,
         juego.ahora(), 10, juego.ahora()
  from auth.users u where u.email ~ '^[a-z0-9_]{3,20}@gachamath\.internal$'
  on conflict do nothing;

-- ---------------------------------------------------------------- permisos

revoke all on all tables in schema juego from public, anon, authenticated;
revoke all on all functions in schema juego from public, anon, authenticated;
revoke all on function public.gm_me(), public.gm_player(text), public.gm_leaderboard(int, text), public.gm_open(),
  public.gm_quests(), public.gm_claim(text), public.gm_trade(text, jsonb, jsonb), public.gm_answer(bigint, boolean),
  public.gm_trades() from public, anon, authenticated;
grant execute on function public.gm_player(text), public.gm_leaderboard(int, text) to anon, authenticated;
grant execute on function public.gm_me(), public.gm_open(), public.gm_quests(), public.gm_claim(text),
  public.gm_trade(text, jsonb, jsonb), public.gm_answer(bigint, boolean), public.gm_trades() to authenticated;

notify pgrst, 'reload schema';

select 'GachaMath instalado' as resultado, (select count(*) from juego.cartas where activa) as cartas,
       (select count(*) from juego.jugadores) as jugadores;
