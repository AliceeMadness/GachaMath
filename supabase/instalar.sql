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
-- Categoría y campo, para las minicolecciones.
alter table juego.cartas add column if not exists tipo text not null default '';
alter table juego.cartas add column if not exists campo text not null default '';
create table if not exists juego.misiones(
  id text primary key, orden int not null, texto text not null, clave text not null,
  meta int not null, premio int not null, diaria boolean not null);

create table if not exists juego.jugadores(
  id uuid primary key references auth.users(id) on delete cascade,
  nombre text not null, creado bigint not null, packs int not null check (packs >= 0), tick bigint not null,
  opened int not null default 0, score bigint not null default 0, uniq int not null default 0,
  holos int not null default 0, total int not null default 0);
-- Sobres seguidos sin Mythic ni Legendary, para el sistema de pena.
alter table juego.jugadores add column if not exists sequia int not null default 0;
-- Racha diaria: días seguidos recogiendo sobres y último día (desde 1970) en que se recogieron.
alter table juego.jugadores add column if not exists racha int not null default 0;
alter table juego.jugadores add column if not exists racha_dia int not null default -1;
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
-- Mercado: cartas que un jugador pide. Los demás se las ofrecen con un intercambio normal.
create table if not exists juego.pedidos(
  id bigint generated always as identity primary key,
  jugador uuid not null references juego.jugadores(id) on delete cascade,
  carta text not null, holo boolean not null, creado bigint not null,
  unique (jugador, carta, holo));
create index if not exists pedidos_creado on juego.pedidos(creado desc, id desc);
-- Mensaje opcional de quien propone un intercambio.
alter table juego.trades add column if not exists mensaje text;
-- Chat global. Los mensajes de más de 7 días se borran.
create table if not exists juego.chat(
  id bigint generated always as identity primary key,
  jugador uuid not null references juego.jugadores(id) on delete cascade,
  texto text not null, creado bigint not null);
create index if not exists chat_jugador on juego.chat(jugador, id desc);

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
alter table juego.pedidos enable row level security;
alter table juego.chat enable row level security;

-- ---------------------------------------------------------------- catálogo

insert into juego.rarezas(id, orden, puntos, prob) values
  ('common', 0, 10, 0.6),
  ('rare', 1, 30, 0.25),
  ('ultrarare', 2, 100, 0.1),
  ('epic', 3, 300, 0.038),
  ('mythic', 4, 1000, 0.01),
  ('legendary', 5, 5000, 0.002),
  ('ultralegendary', 6, 25000, 0)
on conflict (id) do update set orden = excluded.orden, puntos = excluded.puntos, prob = excluded.prob;

update juego.cartas set activa = false;
insert into juego.cartas(id, rareza, tipo, campo) values
  ('matematicas', 'ultralegendary', 'unica', '*'),
  ('hipotesis-de-riemann', 'legendary', 'problemas', 'num'),
  ('p-versus-np', 'legendary', 'problemas', 'log'),
  ('conjetura-de-poincare', 'legendary', 'problemas', 'top'),
  ('conjetura-de-hodge', 'legendary', 'problemas', 'geo'),
  ('existencia-de-yang-mills-y-salto-de-masa', 'legendary', 'problemas', 'apl'),
  ('ecuaciones-de-navier-stokes', 'legendary', 'problemas', 'apl'),
  ('conjetura-de-birch-y-swinnerton-dyer', 'legendary', 'problemas', 'num'),
  ('claude', 'legendary', 'maquinas', 'apl'),
  ('chatgpt', 'legendary', 'maquinas', 'apl'),
  ('lean', 'legendary', 'maquinas', 'log'),
  ('gemini', 'legendary', 'maquinas', 'apl'),
  ('euclides', 'mythic', 'matematicos', 'geo'),
  ('arquimedes', 'mythic', 'matematicos', 'geo'),
  ('isaac-newton', 'mythic', 'matematicos', 'ana'),
  ('leonhard-euler', 'mythic', 'matematicos', 'ana'),
  ('carl-friedrich-gauss', 'mythic', 'matematicos', 'num'),
  ('bernhard-riemann', 'mythic', 'matematicos', 'ana'),
  ('david-hilbert', 'mythic', 'matematicos', 'log'),
  ('emmy-noether', 'mythic', 'matematicos', 'alg'),
  ('srinivasa-ramanujan', 'mythic', 'matematicos', 'num'),
  ('evariste-galois', 'mythic', 'matematicos', 'alg'),
  ('henri-poincare', 'mythic', 'matematicos', 'top'),
  ('kurt-godel', 'mythic', 'matematicos', 'log'),
  ('alexander-grothendieck', 'mythic', 'matematicos', 'geo'),
  ('teorema-de-pitagoras', 'mythic', 'teoremas', 'geo'),
  ('ultimo-teorema-de-fermat', 'mythic', 'teoremas', 'num'),
  ('teoremas-de-incompletitud-de-godel', 'mythic', 'teoremas', 'log'),
  ('teorema-fundamental-del-calculo', 'mythic', 'teoremas', 'ana'),
  ('identidad-de-euler', 'mythic', 'teoremas', 'ana'),
  ('teorema-fundamental-del-algebra', 'mythic', 'teoremas', 'alg'),
  ('teorema-de-los-numeros-primos', 'mythic', 'teoremas', 'num'),
  ('clasificacion-de-los-grupos-finitos-simples', 'mythic', 'teoremas', 'alg'),
  ('teorema-de-gauss-bonnet', 'mythic', 'teoremas', 'geo'),
  ('teorema-del-indice-de-atiyah-singer', 'mythic', 'teoremas', 'top'),
  ('teorema-de-modularidad', 'mythic', 'teoremas', 'num'),
  ('numero-pi', 'mythic', 'definiciones', 'geo'),
  ('numero-e', 'mythic', 'definiciones', 'ana'),
  ('infinito', 'mythic', 'definiciones', 'log'),
  ('cero', 'mythic', 'definiciones', 'num'),
  ('derivada', 'mythic', 'definiciones', 'ana'),
  ('programa-de-langlands', 'mythic', 'conjeturas', 'num'),
  ('mecanismo-de-anticitera', 'mythic', 'instrumentos', 'geo'),
  ('elementos-de-euclides', 'mythic', 'libros', 'geo'),
  ('principia-de-newton', 'mythic', 'libros', 'ana'),
  ('gottfried-wilhelm-leibniz', 'epic', 'matematicos', 'ana'),
  ('pitagoras', 'epic', 'matematicos', 'geo'),
  ('pierre-de-fermat', 'epic', 'matematicos', 'num'),
  ('joseph-louis-lagrange', 'epic', 'matematicos', 'ana'),
  ('augustin-louis-cauchy', 'epic', 'matematicos', 'ana'),
  ('georg-cantor', 'epic', 'matematicos', 'log'),
  ('john-von-neumann', 'epic', 'matematicos', 'apl'),
  ('alan-turing', 'epic', 'matematicos', 'log'),
  ('andrei-kolmogorov', 'epic', 'matematicos', 'pro'),
  ('niels-henrik-abel', 'epic', 'matematicos', 'alg'),
  ('pierre-simon-laplace', 'epic', 'matematicos', 'pro'),
  ('paul-erdos', 'epic', 'matematicos', 'com'),
  ('grigori-perelman', 'epic', 'matematicos', 'top'),
  ('andrew-wiles', 'epic', 'matematicos', 'num'),
  ('terence-tao', 'epic', 'matematicos', 'ana'),
  ('maryam-mirzajani', 'epic', 'matematicos', 'geo'),
  ('hipatia', 'epic', 'matematicos', 'geo'),
  ('al-juarismi', 'epic', 'matematicos', 'alg'),
  ('rene-descartes', 'epic', 'matematicos', 'geo'),
  ('blaise-pascal', 'epic', 'matematicos', 'pro'),
  ('sofia-kovalevskaya', 'epic', 'matematicos', 'ana'),
  ('levent-alpoge', 'epic', 'matematicos', 'num'),
  ('teorema-de-los-cuatro-colores', 'epic', 'teoremas', 'com'),
  ('teorema-fundamental-de-la-aritmetica', 'epic', 'teoremas', 'num'),
  ('infinitud-de-los-numeros-primos', 'epic', 'teoremas', 'num'),
  ('teorema-central-del-limite', 'epic', 'teoremas', 'pro'),
  ('teorema-de-cantor', 'epic', 'teoremas', 'log'),
  ('teorema-de-stokes-generalizado', 'epic', 'teoremas', 'geo'),
  ('teorema-egregio', 'epic', 'teoremas', 'geo'),
  ('teorema-de-los-residuos', 'epic', 'teoremas', 'ana'),
  ('teorema-fundamental-de-la-teoria-de-galois', 'epic', 'teoremas', 'alg'),
  ('teorema-de-abel-ruffini', 'epic', 'teoremas', 'alg'),
  ('teorema-de-noether', 'epic', 'teoremas', 'apl'),
  ('teorema-de-green-tao', 'epic', 'teoremas', 'num'),
  ('teorema-de-geometrizacion', 'epic', 'teoremas', 'top'),
  ('teorema-de-riemann-roch', 'epic', 'teoremas', 'geo'),
  ('teorema-de-faltings', 'epic', 'teoremas', 'num'),
  ('indecidibilidad-del-problema-de-la-parada', 'epic', 'teoremas', 'log'),
  ('independencia-de-la-hipotesis-del-continuo', 'epic', 'teoremas', 'log'),
  ('paradoja-de-banach-tarski', 'epic', 'teoremas', 'log'),
  ('conjeturas-de-weil', 'epic', 'teoremas', 'num'),
  ('ley-de-reciprocidad-cuadratica', 'epic', 'teoremas', 'num'),
  ('teorema-del-punto-fijo-de-lefschetz', 'epic', 'teoremas', 'top'),
  ('teorema-de-hopf-rinow', 'epic', 'teoremas', 'geo'),
  ('teorema-de-representacion-de-riesz', 'epic', 'teoremas', 'ana'),
  ('teorema-de-wedderburn-artin', 'epic', 'teoremas', 'alg'),
  ('teorema-de-mihailescu', 'epic', 'teoremas', 'num'),
  ('teorema-de-uniformizacion', 'epic', 'teoremas', 'ana'),
  ('teorema-de-matiyasevich', 'epic', 'teoremas', 'log'),
  ('integral', 'epic', 'definiciones', 'ana'),
  ('unidad-imaginaria', 'epic', 'definiciones', 'alg'),
  ('numero-aureo', 'epic', 'definiciones', 'geo'),
  ('funcion-zeta-de-riemann', 'epic', 'definiciones', 'num'),
  ('grupo', 'epic', 'definiciones', 'alg'),
  ('conjunto-de-mandelbrot', 'epic', 'definiciones', 'din'),
  ('esquema', 'epic', 'definiciones', 'geo'),
  ('maquina-de-turing', 'epic', 'definiciones', 'log'),
  ('grupo-monstruo', 'epic', 'definiciones', 'alg'),
  ('transformada-de-fourier', 'epic', 'definiciones', 'ana'),
  ('variedad', 'epic', 'definiciones', 'top'),
  ('espacio-de-sobolev', 'epic', 'definiciones', 'ana'),
  ('cohomologia', 'epic', 'definiciones', 'top'),
  ('homotopia', 'epic', 'definiciones', 'top'),
  ('modulo', 'epic', 'definiciones', 'alg'),
  ('haz', 'epic', 'definiciones', 'geo'),
  ('superficie-de-riemann', 'epic', 'definiciones', 'ana'),
  ('clase-np', 'epic', 'definiciones', 'log'),
  ('integral-de-ito', 'epic', 'definiciones', 'pro'),
  ('variedad-de-calabi-yau', 'epic', 'definiciones', 'geo'),
  ('grupo-de-galois', 'epic', 'definiciones', 'alg'),
  ('conjetura-de-goldbach', 'epic', 'conjeturas', 'num'),
  ('conjetura-de-los-primos-gemelos', 'epic', 'conjeturas', 'num'),
  ('conjetura-de-collatz', 'epic', 'conjeturas', 'din'),
  ('conjetura-abc', 'epic', 'conjeturas', 'num'),
  ('conjetura-jacobiana', 'epic', 'conjeturas', 'alg'),
  ('hipotesis-de-riemann-generalizada', 'epic', 'conjeturas', 'num'),
  ('conjetura-de-poincare-diferenciable-en-dimension-4', 'epic', 'conjeturas', 'top'),
  ('alphaproof', 'epic', 'maquinas', 'log'),
  ('rocq', 'epic', 'maquinas', 'log'),
  ('mathlib', 'epic', 'maquinas', 'log'),
  ('problemas-de-hilbert', 'epic', 'acertijos', 'log'),
  ('tex', 'epic', 'software', 'apl'),
  ('oeis', 'epic', 'software', 'com'),
  ('maquina-analitica', 'epic', 'instrumentos', 'log'),
  ('bombe', 'epic', 'instrumentos', 'log'),
  ('eniac', 'epic', 'instrumentos', 'apl'),
  ('disquisitiones-arithmeticae', 'epic', 'libros', 'num'),
  ('al-jabr-de-al-juarismi', 'epic', 'libros', 'alg'),
  ('los-nueve-capitulos-sobre-el-arte-matematico', 'epic', 'libros', 'alg'),
  ('principia-mathematica', 'epic', 'libros', 'log'),
  ('la-geometrie', 'epic', 'libros', 'geo'),
  ('ars-magna', 'epic', 'libros', 'alg'),
  ('sobre-los-numeros-computables', 'epic', 'articulos', 'log'),
  ('sobre-proposiciones-formalmente-indecidibles', 'epic', 'articulos', 'log'),
  ('una-teoria-matematica-de-la-comunicacion', 'epic', 'articulos', 'apl'),
  ('sobre-el-numero-de-primos-menores-que-una-cantidad-dada', 'epic', 'articulos', 'num'),
  ('topos-atipicos', 'epic', 'divulgacion', 'top'),
  ('mates-mike', 'epic', 'divulgacion', 'geo'),
  ('numberphile', 'epic', 'divulgacion', 'num'),
  ('khan-academy', 'epic', 'divulgacion', 'ana'),
  ('tales-de-mileto', 'ultrarare', 'matematicos', 'geo'),
  ('apolonio-de-perga', 'ultrarare', 'matematicos', 'geo'),
  ('diofanto', 'ultrarare', 'matematicos', 'num'),
  ('eratostenes', 'ultrarare', 'matematicos', 'num'),
  ('brahmagupta', 'ultrarare', 'matematicos', 'num'),
  ('aryabhata', 'ultrarare', 'matematicos', 'geo'),
  ('madhava-de-sangamagrama', 'ultrarare', 'matematicos', 'ana'),
  ('liu-hui', 'ultrarare', 'matematicos', 'geo'),
  ('omar-jayam', 'ultrarare', 'matematicos', 'alg'),
  ('leonardo-de-pisa-fibonacci', 'ultrarare', 'matematicos', 'num'),
  ('gerolamo-cardano', 'ultrarare', 'matematicos', 'alg'),
  ('francois-viete', 'ultrarare', 'matematicos', 'alg'),
  ('john-napier', 'ultrarare', 'matematicos', 'ana'),
  ('jakob-bernoulli', 'ultrarare', 'matematicos', 'pro'),
  ('johann-bernoulli', 'ultrarare', 'matematicos', 'ana'),
  ('jean-le-rond-d-alembert', 'ultrarare', 'matematicos', 'ana'),
  ('joseph-fourier', 'ultrarare', 'matematicos', 'ana'),
  ('adrien-marie-legendre', 'ultrarare', 'matematicos', 'num'),
  ('sophie-germain', 'ultrarare', 'matematicos', 'num'),
  ('carl-gustav-jacobi', 'ultrarare', 'matematicos', 'ana'),
  ('peter-gustav-lejeune-dirichlet', 'ultrarare', 'matematicos', 'num'),
  ('william-rowan-hamilton', 'ultrarare', 'matematicos', 'alg'),
  ('nikolai-lobachevski', 'ultrarare', 'matematicos', 'geo'),
  ('janos-bolyai', 'ultrarare', 'matematicos', 'geo'),
  ('karl-weierstrass', 'ultrarare', 'matematicos', 'ana'),
  ('arthur-cayley', 'ultrarare', 'matematicos', 'alg'),
  ('george-boole', 'ultrarare', 'matematicos', 'log'),
  ('ada-lovelace', 'ultrarare', 'matematicos', 'apl'),
  ('richard-dedekind', 'ultrarare', 'matematicos', 'alg'),
  ('felix-klein', 'ultrarare', 'matematicos', 'geo'),
  ('sophus-lie', 'ultrarare', 'matematicos', 'alg'),
  ('gottlob-frege', 'ultrarare', 'matematicos', 'log'),
  ('giuseppe-peano', 'ultrarare', 'matematicos', 'log'),
  ('jacques-hadamard', 'ultrarare', 'matematicos', 'ana'),
  ('elie-cartan', 'ultrarare', 'matematicos', 'geo'),
  ('henri-lebesgue', 'ultrarare', 'matematicos', 'ana'),
  ('g-h-hardy', 'ultrarare', 'matematicos', 'num'),
  ('bertrand-russell', 'ultrarare', 'matematicos', 'log'),
  ('hermann-weyl', 'ultrarare', 'matematicos', 'geo'),
  ('stefan-banach', 'ultrarare', 'matematicos', 'ana'),
  ('alfred-tarski', 'ultrarare', 'matematicos', 'log'),
  ('andre-weil', 'ultrarare', 'matematicos', 'num'),
  ('jean-pierre-serre', 'ultrarare', 'matematicos', 'alg'),
  ('claude-shannon', 'ultrarare', 'matematicos', 'apl'),
  ('john-nash', 'ultrarare', 'matematicos', 'apl'),
  ('paul-cohen', 'ultrarare', 'matematicos', 'log'),
  ('michael-atiyah', 'ultrarare', 'matematicos', 'top'),
  ('robert-langlands', 'ultrarare', 'matematicos', 'num'),
  ('john-horton-conway', 'ultrarare', 'matematicos', 'com'),
  ('william-thurston', 'ultrarare', 'matematicos', 'top'),
  ('benoit-mandelbrot', 'ultrarare', 'matematicos', 'din'),
  ('edward-witten', 'ultrarare', 'matematicos', 'apl'),
  ('maryna-viazovska', 'ultrarare', 'matematicos', 'num'),
  ('thomas-joannes-stieltjes', 'ultrarare', 'matematicos', 'ana'),
  ('carl-runge', 'ultrarare', 'matematicos', 'apl'),
  ('pierre-fatou', 'ultrarare', 'matematicos', 'ana'),
  ('witold-hurewicz', 'ultrarare', 'matematicos', 'top'),
  ('samuel-eilenberg', 'ultrarare', 'matematicos', 'top'),
  ('saunders-mac-lane', 'ultrarare', 'matematicos', 'alg'),
  ('laurent-schwartz', 'ultrarare', 'matematicos', 'ana'),
  ('serguei-sobolev', 'ultrarare', 'matematicos', 'ana'),
  ('jean-leray', 'ultrarare', 'matematicos', 'ana'),
  ('henri-cartan', 'ultrarare', 'matematicos', 'alg'),
  ('georges-de-rham', 'ultrarare', 'matematicos', 'top'),
  ('hassler-whitney', 'ultrarare', 'matematicos', 'top'),
  ('richard-hamilton', 'ultrarare', 'matematicos', 'geo'),
  ('vaughan-jones', 'ultrarare', 'matematicos', 'top'),
  ('vladimir-voevodski', 'ultrarare', 'matematicos', 'alg'),
  ('alain-connes', 'ultrarare', 'matematicos', 'geo'),
  ('barry-mazur', 'ultrarare', 'matematicos', 'num'),
  ('saharon-shelah', 'ultrarare', 'matematicos', 'log'),
  ('jean-bourgain', 'ultrarare', 'matematicos', 'ana'),
  ('maxim-kontsevich', 'ultrarare', 'matematicos', 'geo'),
  ('cathleen-morawetz', 'ultrarare', 'matematicos', 'ana'),
  ('timothy-gowers', 'ultrarare', 'matematicos', 'com'),
  ('richard-borcherds', 'ultrarare', 'matematicos', 'alg'),
  ('michael-freedman', 'ultrarare', 'matematicos', 'top'),
  ('avi-wigderson', 'ultrarare', 'matematicos', 'log'),
  ('tony-hoare', 'ultrarare', 'matematicos', 'log'),
  ('hillel-furstenberg', 'ultrarare', 'matematicos', 'din'),
  ('wendelin-werner', 'ultrarare', 'matematicos', 'pro'),
  ('teorema-del-valor-medio', 'ultrarare', 'teoremas', 'ana'),
  ('teorema-de-taylor', 'ultrarare', 'teoremas', 'ana'),
  ('teorema-de-bayes', 'ultrarare', 'teoremas', 'pro'),
  ('ley-de-los-grandes-numeros', 'ultrarare', 'teoremas', 'pro'),
  ('teorema-del-punto-fijo-de-brouwer', 'ultrarare', 'teoremas', 'top'),
  ('teorema-del-punto-fijo-de-banach', 'ultrarare', 'teoremas', 'ana'),
  ('teorema-de-la-bola-peluda', 'ultrarare', 'teoremas', 'top'),
  ('teorema-de-hahn-banach', 'ultrarare', 'teoremas', 'ana'),
  ('teorema-espectral', 'ultrarare', 'teoremas', 'alg'),
  ('teorema-de-liouville', 'ultrarare', 'teoremas', 'ana'),
  ('teorema-de-la-aplicacion-de-riemann', 'ultrarare', 'teoremas', 'ana'),
  ('formula-integral-de-cauchy', 'ultrarare', 'teoremas', 'ana'),
  ('teorema-chino-del-resto', 'ultrarare', 'teoremas', 'num'),
  ('pequeno-teorema-de-fermat', 'ultrarare', 'teoremas', 'num'),
  ('teorema-de-los-cuatro-cuadrados-de-lagrange', 'ultrarare', 'teoremas', 'num'),
  ('teorema-de-dirichlet-sobre-progresiones', 'ultrarare', 'teoremas', 'num'),
  ('problema-de-basilea', 'ultrarare', 'teoremas', 'ana'),
  ('formula-de-euler-para-poliedros', 'ultrarare', 'teoremas', 'top'),
  ('teorema-de-la-curva-de-jordan', 'ultrarare', 'teoremas', 'top'),
  ('teorema-de-los-ceros-de-hilbert', 'ultrarare', 'teoremas', 'alg'),
  ('teorema-de-la-base-de-hilbert', 'ultrarare', 'teoremas', 'alg'),
  ('teoremas-de-sylow', 'ultrarare', 'teoremas', 'alg'),
  ('teorema-de-feit-thompson', 'ultrarare', 'teoremas', 'alg'),
  ('teorema-de-cantor-bernstein-schroder', 'ultrarare', 'teoremas', 'log'),
  ('teorema-de-completitud-de-godel', 'ultrarare', 'teoremas', 'log'),
  ('teorema-de-indefinibilidad-de-tarski', 'ultrarare', 'teoremas', 'log'),
  ('teorema-de-ramsey', 'ultrarare', 'teoremas', 'com'),
  ('teorema-de-szemeredi', 'ultrarare', 'teoremas', 'com'),
  ('teorema-de-imposibilidad-de-arrow', 'ultrarare', 'teoremas', 'apl'),
  ('teorema-de-nash', 'ultrarare', 'teoremas', 'apl'),
  ('teorema-minimax', 'ultrarare', 'teoremas', 'apl'),
  ('teorema-de-muestreo-de-nyquist-shannon', 'ultrarare', 'teoremas', 'apl'),
  ('teorema-de-codificacion-de-canal-de-shannon', 'ultrarare', 'teoremas', 'apl'),
  ('trascendencia-de-pi', 'ultrarare', 'teoremas', 'num'),
  ('irracionalidad-de-la-raiz-de-2', 'ultrarare', 'teoremas', 'num'),
  ('teorema-de-la-funcion-inversa', 'ultrarare', 'teoremas', 'ana'),
  ('teorema-de-gelfond-schneider', 'ultrarare', 'teoremas', 'num'),
  ('teorema-del-panal', 'ultrarare', 'teoremas', 'geo'),
  ('conjetura-de-kepler', 'ultrarare', 'teoremas', 'geo'),
  ('empaquetamiento-de-esferas-en-dimension-8', 'ultrarare', 'teoremas', 'geo'),
  ('teorema-de-zhang-sobre-huecos-entre-primos', 'ultrarare', 'teoremas', 'num'),
  ('lema-de-riemann-lebesgue', 'ultrarare', 'teoremas', 'ana'),
  ('teorema-de-la-aplicacion-abierta', 'ultrarare', 'teoremas', 'ana'),
  ('teorema-de-la-grafica-cerrada', 'ultrarare', 'teoremas', 'ana'),
  ('principio-de-acotacion-uniforme', 'ultrarare', 'teoremas', 'ana'),
  ('teorema-de-banach-alaoglu', 'ultrarare', 'teoremas', 'ana'),
  ('teorema-de-plancherel', 'ultrarare', 'teoremas', 'ana'),
  ('teorema-de-carleson', 'ultrarare', 'teoremas', 'ana'),
  ('teorema-de-arzela-ascoli', 'ultrarare', 'teoremas', 'ana'),
  ('teorema-de-stone-weierstrass', 'ultrarare', 'teoremas', 'ana'),
  ('teorema-grande-de-picard', 'ultrarare', 'teoremas', 'ana'),
  ('principio-del-modulo-maximo', 'ultrarare', 'teoremas', 'ana'),
  ('teorema-de-rouche', 'ultrarare', 'teoremas', 'ana'),
  ('desigualdad-de-sobolev', 'ultrarare', 'teoremas', 'ana'),
  ('teorema-de-lax-milgram', 'ultrarare', 'teoremas', 'ana'),
  ('teorema-de-cauchy-kovalevskaya', 'ultrarare', 'teoremas', 'ana'),
  ('principio-de-incertidumbre', 'ultrarare', 'teoremas', 'ana'),
  ('teorema-de-gauss-lucas', 'ultrarare', 'teoremas', 'ana'),
  ('teorema-de-la-estructura-de-los-grupos-abelianos', 'ultrarare', 'teoremas', 'alg'),
  ('teorema-de-jordan-holder', 'ultrarare', 'teoremas', 'alg'),
  ('teorema-de-burnside', 'ultrarare', 'teoremas', 'alg'),
  ('teorema-pequeno-de-wedderburn', 'ultrarare', 'teoremas', 'alg'),
  ('teorema-de-frobenius-sobre-algebras-de-division', 'ultrarare', 'teoremas', 'alg'),
  ('lema-de-schur', 'ultrarare', 'teoremas', 'alg'),
  ('teorema-de-maschke', 'ultrarare', 'teoremas', 'alg'),
  ('teorema-de-luroth', 'ultrarare', 'teoremas', 'alg'),
  ('teorema-de-mordell-weil', 'ultrarare', 'teoremas', 'num'),
  ('teorema-de-mazur', 'ultrarare', 'teoremas', 'num'),
  ('teorema-de-roth', 'ultrarare', 'teoremas', 'num'),
  ('teorema-de-las-unidades-de-dirichlet', 'ultrarare', 'teoremas', 'num'),
  ('teorema-de-kronecker-weber', 'ultrarare', 'teoremas', 'num'),
  ('teorema-de-los-numeros-poligonales', 'ultrarare', 'teoremas', 'num'),
  ('conjetura-debil-de-goldbach', 'ultrarare', 'teoremas', 'num'),
  ('teorema-de-chen', 'ultrarare', 'teoremas', 'num'),
  ('teorema-de-hurewicz', 'ultrarare', 'teoremas', 'top'),
  ('dualidad-de-poincare', 'ultrarare', 'teoremas', 'top'),
  ('sucesion-de-mayer-vietoris', 'ultrarare', 'teoremas', 'top'),
  ('teorema-de-poincare-hopf', 'ultrarare', 'teoremas', 'top'),
  ('teorema-de-inmersion-de-whitney', 'ultrarare', 'teoremas', 'top'),
  ('teorema-de-tijonov', 'ultrarare', 'teoremas', 'top'),
  ('eversion-de-la-esfera', 'ultrarare', 'teoremas', 'top'),
  ('teorema-de-la-esfera', 'ultrarare', 'teoremas', 'geo'),
  ('teorema-de-bonnet-myers', 'ultrarare', 'teoremas', 'geo'),
  ('teorema-de-cartan-hadamard', 'ultrarare', 'teoremas', 'geo'),
  ('teorema-de-hilbert-sobre-superficies', 'ultrarare', 'teoremas', 'geo'),
  ('teorema-de-bezout', 'ultrarare', 'teoremas', 'geo'),
  ('las-27-rectas-de-una-superficie-cubica', 'ultrarare', 'teoremas', 'geo'),
  ('teorema-de-gromov-sobre-crecimiento', 'ultrarare', 'teoremas', 'geo'),
  ('teorema-de-wagner', 'ultrarare', 'teoremas', 'com'),
  ('teorema-de-robertson-seymour', 'ultrarare', 'teoremas', 'com'),
  ('teorema-de-enumeracion-de-polya', 'ultrarare', 'teoremas', 'com'),
  ('lema-local-de-lovasz', 'ultrarare', 'teoremas', 'com'),
  ('teorema-de-los-grafos-perfectos', 'ultrarare', 'teoremas', 'com'),
  ('lema-de-borel-cantelli', 'ultrarare', 'teoremas', 'pro'),
  ('ley-cero-uno-de-kolmogorov', 'ultrarare', 'teoremas', 'pro'),
  ('lema-de-ito', 'ultrarare', 'teoremas', 'pro'),
  ('ley-del-logaritmo-iterado', 'ultrarare', 'teoremas', 'pro'),
  ('desigualdad-de-chernoff', 'ultrarare', 'teoremas', 'pro'),
  ('teorema-de-rice', 'ultrarare', 'teoremas', 'log'),
  ('teorema-de-cook-levin', 'ultrarare', 'teoremas', 'log'),
  ('teorema-de-goodstein', 'ultrarare', 'teoremas', 'log'),
  ('teorema-de-hartman-grobman', 'ultrarare', 'teoremas', 'din'),
  ('teorema-de-sharkovski', 'ultrarare', 'teoremas', 'din'),
  ('teorema-de-liouville-sobre-el-espacio-de-fases', 'ultrarare', 'teoremas', 'din'),
  ('teorema-de-aproximacion-universal', 'ultrarare', 'teoremas', 'apl'),
  ('teorema-de-polya-del-paseo-aleatorio', 'ultrarare', 'teoremas', 'pro'),
  ('teorema-de-la-sensibilidad', 'ultrarare', 'teoremas', 'com'),
  ('teorema-de-paris-harrington', 'ultrarare', 'teoremas', 'log'),
  ('hidra-de-kirby-paris', 'ultrarare', 'teoremas', 'log'),
  ('teorema-de-marden', 'ultrarare', 'teoremas', 'geo'),
  ('limite', 'ultrarare', 'definiciones', 'ana'),
  ('axioma-de-eleccion', 'ultrarare', 'definiciones', 'log'),
  ('axiomas-zfc', 'ultrarare', 'definiciones', 'log'),
  ('espacio-de-hilbert', 'ultrarare', 'definiciones', 'ana'),
  ('espacio-vectorial', 'ultrarare', 'definiciones', 'alg'),
  ('categoria', 'ultrarare', 'definiciones', 'alg'),
  ('curva-eliptica', 'ultrarare', 'definiciones', 'num'),
  ('forma-modular', 'ultrarare', 'definiciones', 'num'),
  ('numero-primo', 'ultrarare', 'definiciones', 'num'),
  ('numero-complejo', 'ultrarare', 'definiciones', 'alg'),
  ('cuaterniones', 'ultrarare', 'definiciones', 'alg'),
  ('octoniones', 'ultrarare', 'definiciones', 'alg'),
  ('cinta-de-mobius', 'ultrarare', 'definiciones', 'top'),
  ('botella-de-klein', 'ultrarare', 'definiciones', 'top'),
  ('homologia', 'ultrarare', 'definiciones', 'top'),
  ('grupo-fundamental', 'ultrarare', 'definiciones', 'top'),
  ('grupo-de-lie', 'ultrarare', 'definiciones', 'alg'),
  ('tensor-de-curvatura-de-riemann', 'ultrarare', 'definiciones', 'geo'),
  ('integral-de-lebesgue', 'ultrarare', 'definiciones', 'ana'),
  ('distribucion-normal', 'ultrarare', 'definiciones', 'pro'),
  ('atractor-de-lorenz', 'ultrarare', 'definiciones', 'din'),
  ('fractal', 'ultrarare', 'definiciones', 'din'),
  ('funcion-gamma', 'ultrarare', 'definiciones', 'ana'),
  ('ecuacion-de-schrodinger', 'ultrarare', 'definiciones', 'apl'),
  ('ecuaciones-de-maxwell', 'ultrarare', 'definiciones', 'apl'),
  ('ecuaciones-de-campo-de-einstein', 'ultrarare', 'definiciones', 'apl'),
  ('numeros-p-adicos', 'ultrarare', 'definiciones', 'num'),
  ('numero-de-graham', 'ultrarare', 'definiciones', 'com'),
  ('numero-trascendente', 'ultrarare', 'definiciones', 'num'),
  ('convergencia-uniforme', 'ultrarare', 'definiciones', 'ana'),
  ('espacio-dual', 'ultrarare', 'definiciones', 'ana'),
  ('espacios-lp', 'ultrarare', 'definiciones', 'ana'),
  ('medida-de-lebesgue', 'ultrarare', 'definiciones', 'ana'),
  ('integral-de-riemann-stieltjes', 'ultrarare', 'definiciones', 'ana'),
  ('distribucion-o-funcion-generalizada', 'ultrarare', 'definiciones', 'ana'),
  ('funcion-de-weierstrass', 'ultrarare', 'definiciones', 'ana'),
  ('algebra-de-lie', 'ultrarare', 'definiciones', 'alg'),
  ('representacion-de-un-grupo', 'ultrarare', 'definiciones', 'alg'),
  ('grupo-simple', 'ultrarare', 'definiciones', 'alg'),
  ('grupo-e8', 'ultrarare', 'definiciones', 'alg'),
  ('cuaterniones-de-hurwitz', 'ultrarare', 'definiciones', 'alg'),
  ('numero-de-lefschetz', 'ultrarare', 'definiciones', 'top'),
  ('cohomologia-de-de-rham', 'ultrarare', 'definiciones', 'top'),
  ('espacio-recubridor', 'ultrarare', 'definiciones', 'top'),
  ('grupos-de-homotopia-superiores', 'ultrarare', 'definiciones', 'top'),
  ('fibrado-de-hopf', 'ultrarare', 'definiciones', 'top'),
  ('fibrado-vectorial', 'ultrarare', 'definiciones', 'geo'),
  ('esfera-exotica', 'ultrarare', 'definiciones', 'top'),
  ('k-teoria', 'ultrarare', 'definiciones', 'top'),
  ('curvatura-de-ricci', 'ultrarare', 'definiciones', 'geo'),
  ('flujo-de-ricci', 'ultrarare', 'definiciones', 'geo'),
  ('conexion-de-levi-civita', 'ultrarare', 'definiciones', 'geo'),
  ('forma-diferencial', 'ultrarare', 'definiciones', 'geo'),
  ('variedad-algebraica', 'ultrarare', 'definiciones', 'geo'),
  ('variedad-simplectica', 'ultrarare', 'definiciones', 'geo'),
  ('geometria-no-conmutativa', 'ultrarare', 'definiciones', 'geo'),
  ('funcion-l', 'ultrarare', 'definiciones', 'num'),
  ('invariante-j', 'ultrarare', 'definiciones', 'num'),
  ('adeles', 'ultrarare', 'definiciones', 'num'),
  ('numeros-surreales', 'ultrarare', 'definiciones', 'num'),
  ('numeros-hiperreales', 'ultrarare', 'definiciones', 'log'),
  ('forcing', 'ultrarare', 'definiciones', 'log'),
  ('cardinal-inaccesible', 'ultrarare', 'definiciones', 'log'),
  ('problema-np-completo', 'ultrarare', 'definiciones', 'log'),
  ('complejidad-de-kolmogorov', 'ultrarare', 'definiciones', 'log'),
  ('caos', 'ultrarare', 'definiciones', 'din'),
  ('ecuacion-diferencial-estocastica', 'ultrarare', 'definiciones', 'pro'),
  ('transporte-optimo', 'ultrarare', 'definiciones', 'apl'),
  ('calculo-de-variaciones', 'ultrarare', 'definiciones', 'ana'),
  ('red-neuronal', 'ultrarare', 'definiciones', 'apl'),
  ('espacio-perfectoide', 'ultrarare', 'definiciones', 'num'),
  ('motivo', 'ultrarare', 'definiciones', 'geo'),
  ('atractor-de-rossler', 'ultrarare', 'definiciones', 'din'),
  ('mapa-de-henon', 'ultrarare', 'definiciones', 'din'),
  ('hormiga-de-langton', 'ultrarare', 'definiciones', 'din'),
  ('regla-30', 'ultrarare', 'definiciones', 'din'),
  ('algoritmo-de-shor', 'ultrarare', 'definiciones', 'num'),
  ('curva-del-dragon', 'ultrarare', 'definiciones', 'geo'),
  ('esponja-de-menger', 'ultrarare', 'definiciones', 'top'),
  ('gomboc', 'ultrarare', 'definiciones', 'geo'),
  ('poliedro-de-szilassi', 'ultrarare', 'definiciones', 'top'),
  ('poliedros-de-kepler-poinsot', 'ultrarare', 'definiciones', 'geo'),
  ('constante-de-chaitin', 'ultrarare', 'definiciones', 'log'),
  ('conjetura-de-schanuel', 'ultrarare', 'conjeturas', 'num'),
  ('conjetura-de-hadwiger', 'ultrarare', 'conjeturas', 'com'),
  ('problema-del-subespacio-invariante', 'ultrarare', 'conjeturas', 'ana'),
  ('conjetura-de-artin-sobre-raices-primitivas', 'ultrarare', 'conjeturas', 'num'),
  ('problema-inverso-de-galois', 'ultrarare', 'conjeturas', 'alg'),
  ('problema-16-de-hilbert', 'ultrarare', 'conjeturas', 'din'),
  ('conjetura-de-erdos-sobre-progresiones-aritmeticas', 'ultrarare', 'conjeturas', 'num'),
  ('conjetura-de-novikov', 'ultrarare', 'conjeturas', 'top'),
  ('conjetura-de-hilbert-polya', 'ultrarare', 'conjeturas', 'num'),
  ('conjetura-de-cramer', 'ultrarare', 'conjeturas', 'num'),
  ('conjetura-de-caratheodory', 'ultrarare', 'conjeturas', 'geo'),
  ('conjetura-de-kothe', 'ultrarare', 'conjeturas', 'alg'),
  ('estructura-compleja-en-la-esfera-s6', 'ultrarare', 'conjeturas', 'geo'),
  ('alphageometry', 'ultrarare', 'maquinas', 'geo'),
  ('isabelle', 'ultrarare', 'maquinas', 'log'),
  ('hol-light', 'ultrarare', 'maquinas', 'log'),
  ('logic-theorist', 'ultrarare', 'maquinas', 'log'),
  ('paradoja-de-berry', 'ultrarare', 'paradojas', 'log'),
  ('paradoja-de-curry', 'ultrarare', 'paradojas', 'log'),
  ('paradoja-de-burali-forti', 'ultrarare', 'paradojas', 'log'),
  ('paradoja-de-skolem', 'ultrarare', 'paradojas', 'log'),
  ('paradoja-de-braess', 'ultrarare', 'paradojas', 'apl'),
  ('paradoja-de-newcomb', 'ultrarare', 'paradojas', 'apl'),
  ('trompeta-de-gabriel', 'ultrarare', 'paradojas', 'ana'),
  ('paradoja-de-la-linea-de-costa', 'ultrarare', 'paradojas', 'geo'),
  ('problema-de-la-bella-durmiente', 'ultrarare', 'paradojas', 'pro'),
  ('paradoja-de-olbers', 'ultrarare', 'paradojas', 'ana'),
  ('decimo-problema-de-hilbert', 'ultrarare', 'acertijos', 'log'),
  ('problema-de-la-aguja-de-kakeya', 'ultrarare', 'acertijos', 'geo'),
  ('problema-de-plateau', 'ultrarare', 'acertijos', 'ana'),
  ('problema-de-waring', 'ultrarare', 'acertijos', 'num'),
  ('problema-del-numero-de-besos', 'ultrarare', 'acertijos', 'geo'),
  ('problema-de-los-puntos', 'ultrarare', 'acertijos', 'pro'),
  ('mathematica', 'ultrarare', 'software', 'apl'),
  ('matlab', 'ultrarare', 'software', 'apl'),
  ('fortran', 'ultrarare', 'software', 'apl'),
  ('latex', 'ultrarare', 'software', 'apl'),
  ('geogebra', 'ultrarare', 'software', 'geo'),
  ('arxiv', 'ultrarare', 'software', 'apl'),
  ('python', 'ultrarare', 'software', 'apl'),
  ('gimps', 'ultrarare', 'software', 'num'),
  ('alphago', 'ultrarare', 'software', 'apl'),
  ('hueso-de-ishango', 'ultrarare', 'instrumentos', 'num'),
  ('abaco', 'ultrarare', 'instrumentos', 'num'),
  ('maquina-diferencial', 'ultrarare', 'instrumentos', 'ana'),
  ('regla-de-calculo', 'ultrarare', 'instrumentos', 'ana'),
  ('pascalina', 'ultrarare', 'instrumentos', 'num'),
  ('colossus', 'ultrarare', 'instrumentos', 'log'),
  ('maquina-enigma', 'ultrarare', 'instrumentos', 'com'),
  ('z3-de-zuse', 'ultrarare', 'instrumentos', 'log'),
  ('almagesto', 'ultrarare', 'libros', 'geo'),
  ('papiro-de-rhind', 'ultrarare', 'libros', 'num'),
  ('tablilla-plimpton-322', 'ultrarare', 'libros', 'num'),
  ('tablilla-ybc-7289', 'ultrarare', 'libros', 'num'),
  ('liber-abaci', 'ultrarare', 'libros', 'num'),
  ('brahmasphutasiddhanta', 'ultrarare', 'libros', 'num'),
  ('ars-conjectandi', 'ultrarare', 'libros', 'pro'),
  ('fundamentos-de-la-geometria', 'ultrarare', 'libros', 'geo'),
  ('begriffsschrift', 'ultrarare', 'libros', 'log'),
  ('elementos-de-matematica-de-bourbaki', 'ultrarare', 'libros', 'alg'),
  ('the-art-of-computer-programming', 'ultrarare', 'libros', 'com'),
  ('elements-de-geometrie-algebrique', 'ultrarare', 'libros', 'geo'),
  ('teoria-de-juegos-y-comportamiento-economico', 'ultrarare', 'libros', 'apl'),
  ('como-plantear-y-resolver-problemas', 'ultrarare', 'libros', 'log'),
  ('godel-escher-bach', 'ultrarare', 'libros', 'log'),
  ('teoria-analitica-del-calor', 'ultrarare', 'libros', 'ana'),
  ('nova-methodus-pro-maximis-et-minimis', 'ultrarare', 'articulos', 'ana'),
  ('solutio-problematis-ad-geometriam-situs-pertinentis', 'ultrarare', 'articulos', 'com'),
  ('memoria-de-galois', 'ultrarare', 'articulos', 'alg'),
  ('sobre-las-hipotesis-en-que-se-funda-la-geometria', 'ultrarare', 'articulos', 'geo'),
  ('programa-de-erlangen', 'ultrarare', 'articulos', 'geo'),
  ('analysis-situs', 'ultrarare', 'articulos', 'top'),
  ('computing-machinery-and-intelligence', 'ultrarare', 'articulos', 'log'),
  ('puntos-de-equilibrio-en-juegos-de-n-personas', 'ultrarare', 'articulos', 'apl'),
  ('deterministic-nonperiodic-flow', 'ultrarare', 'articulos', 'din'),
  ('the-complexity-of-theorem-proving-procedures', 'ultrarare', 'articulos', 'log'),
  ('new-directions-in-cryptography', 'ultrarare', 'articulos', 'num'),
  ('modular-elliptic-curves-and-fermat-s-last-theorem', 'ultrarare', 'articulos', 'num'),
  ('the-entropy-formula-for-the-ricci-flow', 'ultrarare', 'articulos', 'top'),
  ('primes-is-in-p', 'ultrarare', 'articulos', 'num'),
  ('carta-de-godel-a-von-neumann', 'ultrarare', 'articulos', 'log'),
  ('nota-al-margen-de-fermat', 'ultrarare', 'articulos', 'num'),
  ('cartas-de-ramanujan-a-hardy', 'ultrarare', 'articulos', 'num'),
  ('mathologer', 'ultrarare', 'divulgacion', 'ana'),
  ('stand-up-maths', 'ultrarare', 'divulgacion', 'com'),
  ('vi-hart', 'ultrarare', 'divulgacion', 'geo'),
  ('clara-grima', 'ultrarare', 'divulgacion', 'com'),
  ('adrian-paenza', 'ultrarare', 'divulgacion', 'num'),
  ('ian-stewart', 'ultrarare', 'divulgacion', 'din'),
  ('marcus-du-sautoy', 'ultrarare', 'divulgacion', 'num'),
  ('hannah-fry', 'ultrarare', 'divulgacion', 'apl'),
  ('steven-strogatz', 'ultrarare', 'divulgacion', 'din'),
  ('unicoos', 'ultrarare', 'divulgacion', 'ana'),
  ('quanta-magazine', 'ultrarare', 'divulgacion', 'log'),
  ('zenon-de-elea', 'rare', 'matematicos', 'log'),
  ('eudoxo-de-cnido', 'rare', 'matematicos', 'geo'),
  ('heron-de-alejandria', 'rare', 'matematicos', 'geo'),
  ('ptolomeo', 'rare', 'matematicos', 'geo'),
  ('menelao-de-alejandria', 'rare', 'matematicos', 'geo'),
  ('papo-de-alejandria', 'rare', 'matematicos', 'geo'),
  ('zu-chongzhi', 'rare', 'matematicos', 'num'),
  ('qin-jiushao', 'rare', 'matematicos', 'num'),
  ('bhaskara-ii', 'rare', 'matematicos', 'alg'),
  ('al-kashi', 'rare', 'matematicos', 'num'),
  ('ibn-al-haytham', 'rare', 'matematicos', 'geo'),
  ('nasir-al-din-al-tusi', 'rare', 'matematicos', 'geo'),
  ('nicole-oresme', 'rare', 'matematicos', 'ana'),
  ('niccolo-tartaglia', 'rare', 'matematicos', 'alg'),
  ('rafael-bombelli', 'rare', 'matematicos', 'alg'),
  ('simon-stevin', 'rare', 'matematicos', 'num'),
  ('johannes-kepler', 'rare', 'matematicos', 'geo'),
  ('galileo-galilei', 'rare', 'matematicos', 'apl'),
  ('marin-mersenne', 'rare', 'matematicos', 'num'),
  ('girard-desargues', 'rare', 'matematicos', 'geo'),
  ('bonaventura-cavalieri', 'rare', 'matematicos', 'geo'),
  ('john-wallis', 'rare', 'matematicos', 'ana'),
  ('christiaan-huygens', 'rare', 'matematicos', 'pro'),
  ('isaac-barrow', 'rare', 'matematicos', 'ana'),
  ('james-gregory', 'rare', 'matematicos', 'ana'),
  ('seki-takakazu', 'rare', 'matematicos', 'alg'),
  ('guillaume-de-l-hopital', 'rare', 'matematicos', 'ana'),
  ('abraham-de-moivre', 'rare', 'matematicos', 'pro'),
  ('brook-taylor', 'rare', 'matematicos', 'ana'),
  ('colin-maclaurin', 'rare', 'matematicos', 'ana'),
  ('daniel-bernoulli', 'rare', 'matematicos', 'apl'),
  ('thomas-bayes', 'rare', 'matematicos', 'pro'),
  ('maria-gaetana-agnesi', 'rare', 'matematicos', 'ana'),
  ('emilie-du-chatelet', 'rare', 'matematicos', 'apl'),
  ('gaspard-monge', 'rare', 'matematicos', 'geo'),
  ('paolo-ruffini', 'rare', 'matematicos', 'alg'),
  ('simeon-denis-poisson', 'rare', 'matematicos', 'pro'),
  ('bernard-bolzano', 'rare', 'matematicos', 'ana'),
  ('jean-victor-poncelet', 'rare', 'matematicos', 'geo'),
  ('charles-babbage', 'rare', 'matematicos', 'apl'),
  ('george-green', 'rare', 'matematicos', 'ana'),
  ('gabriel-lame', 'rare', 'matematicos', 'geo'),
  ('jakob-steiner', 'rare', 'matematicos', 'geo'),
  ('august-ferdinand-mobius', 'rare', 'matematicos', 'top'),
  ('hermann-grassmann', 'rare', 'matematicos', 'alg'),
  ('joseph-liouville', 'rare', 'matematicos', 'num'),
  ('ernst-kummer', 'rare', 'matematicos', 'num'),
  ('james-joseph-sylvester', 'rare', 'matematicos', 'alg'),
  ('george-gabriel-stokes', 'rare', 'matematicos', 'apl'),
  ('pafnuti-chebyshov', 'rare', 'matematicos', 'num'),
  ('charles-hermite', 'rare', 'matematicos', 'num'),
  ('gotthold-eisenstein', 'rare', 'matematicos', 'num'),
  ('leopold-kronecker', 'rare', 'matematicos', 'num'),
  ('florence-nightingale', 'rare', 'matematicos', 'pro'),
  ('james-clerk-maxwell', 'rare', 'matematicos', 'apl'),
  ('camille-jordan', 'rare', 'matematicos', 'top'),
  ('georg-frobenius', 'rare', 'matematicos', 'alg'),
  ('ferdinand-von-lindemann', 'rare', 'matematicos', 'num'),
  ('gregorio-ricci-curbastro', 'rare', 'matematicos', 'geo'),
  ('andrei-markov', 'rare', 'matematicos', 'pro'),
  ('aleksandr-liapunov', 'rare', 'matematicos', 'din'),
  ('vito-volterra', 'rare', 'matematicos', 'din'),
  ('hermann-minkowski', 'rare', 'matematicos', 'geo'),
  ('felix-hausdorff', 'rare', 'matematicos', 'top'),
  ('emile-borel', 'rare', 'matematicos', 'ana'),
  ('ernst-zermelo', 'rare', 'matematicos', 'log'),
  ('tullio-levi-civita', 'rare', 'matematicos', 'geo'),
  ('constantin-caratheodory', 'rare', 'matematicos', 'ana'),
  ('edmund-landau', 'rare', 'matematicos', 'num'),
  ('maurice-frechet', 'rare', 'matematicos', 'top'),
  ('albert-einstein', 'rare', 'matematicos', 'apl'),
  ('luitzen-brouwer', 'rare', 'matematicos', 'top'),
  ('waclaw-sierpinski', 'rare', 'matematicos', 'log'),
  ('george-david-birkhoff', 'rare', 'matematicos', 'din'),
  ('john-edensor-littlewood', 'rare', 'matematicos', 'num'),
  ('george-polya', 'rare', 'matematicos', 'com'),
  ('ronald-fisher', 'rare', 'matematicos', 'pro'),
  ('norbert-wiener', 'rare', 'matematicos', 'pro'),
  ('emil-artin', 'rare', 'matematicos', 'alg'),
  ('oscar-zariski', 'rare', 'matematicos', 'geo'),
  ('mary-cartwright', 'rare', 'matematicos', 'din'),
  ('alonzo-church', 'rare', 'matematicos', 'log'),
  ('frank-ramsey', 'rare', 'matematicos', 'com'),
  ('stanislaw-ulam', 'rare', 'matematicos', 'pro'),
  ('shiing-shen-chern', 'rare', 'matematicos', 'geo'),
  ('israel-gelfand', 'rare', 'matematicos', 'ana'),
  ('kiyoshi-ito', 'rare', 'matematicos', 'pro'),
  ('atle-selberg', 'rare', 'matematicos', 'num'),
  ('julia-robinson', 'rare', 'matematicos', 'log'),
  ('katherine-johnson', 'rare', 'matematicos', 'apl'),
  ('harish-chandra', 'rare', 'matematicos', 'alg'),
  ('rene-thom', 'rare', 'matematicos', 'top'),
  ('yutaka-taniyama', 'rare', 'matematicos', 'num'),
  ('goro-shimura', 'rare', 'matematicos', 'num'),
  ('stephen-smale', 'rare', 'matematicos', 'din'),
  ('john-milnor', 'rare', 'matematicos', 'top'),
  ('roger-penrose', 'rare', 'matematicos', 'geo'),
  ('john-tate', 'rare', 'matematicos', 'num'),
  ('yakov-sinai', 'rare', 'matematicos', 'din'),
  ('vladimir-arnold', 'rare', 'matematicos', 'din'),
  ('donald-knuth', 'rare', 'matematicos', 'apl'),
  ('karen-uhlenbeck', 'rare', 'matematicos', 'geo'),
  ('mijail-gromov', 'rare', 'matematicos', 'geo'),
  ('pierre-deligne', 'rare', 'matematicos', 'geo'),
  ('shing-tung-yau', 'rare', 'matematicos', 'geo'),
  ('simon-donaldson', 'rare', 'matematicos', 'top'),
  ('gerd-faltings', 'rare', 'matematicos', 'num'),
  ('alfred-haar', 'rare', 'matematicos', 'ana'),
  ('frigyes-riesz', 'rare', 'matematicos', 'ana'),
  ('wilhelm-kutta', 'rare', 'matematicos', 'apl'),
  ('otto-holder', 'rare', 'matematicos', 'alg'),
  ('rudolf-lipschitz', 'rare', 'matematicos', 'ana'),
  ('hermann-schwarz', 'rare', 'matematicos', 'ana'),
  ('ulisse-dini', 'rare', 'matematicos', 'ana'),
  ('erhard-schmidt', 'rare', 'matematicos', 'ana'),
  ('otto-hesse', 'rare', 'matematicos', 'geo'),
  ('jean-frederic-frenet', 'rare', 'matematicos', 'geo'),
  ('elwin-bruno-christoffel', 'rare', 'matematicos', 'geo'),
  ('eugenio-beltrami', 'rare', 'matematicos', 'geo'),
  ('luigi-bianchi', 'rare', 'matematicos', 'geo'),
  ('ludwig-bieberbach', 'rare', 'matematicos', 'ana'),
  ('jean-baptiste-meusnier', 'rare', 'matematicos', 'geo'),
  ('jesse-douglas', 'rare', 'matematicos', 'geo'),
  ('lars-ahlfors', 'rare', 'matematicos', 'ana'),
  ('olga-ladyzhenskaya', 'rare', 'matematicos', 'ana'),
  ('olga-taussky-todd', 'rare', 'matematicos', 'alg'),
  ('emma-castelnuovo', 'rare', 'matematicos', 'geo'),
  ('wolfgang-doeblin', 'rare', 'matematicos', 'pro'),
  ('joseph-doob', 'rare', 'matematicos', 'pro'),
  ('harald-cramer', 'rare', 'matematicos', 'pro'),
  ('jerzy-neyman', 'rare', 'matematicos', 'pro'),
  ('william-sealy-gosset', 'rare', 'matematicos', 'pro'),
  ('gertrude-cox', 'rare', 'matematicos', 'pro'),
  ('andrei-tijonov', 'rare', 'matematicos', 'top'),
  ('pavel-alexandrov', 'rare', 'matematicos', 'top'),
  ('pavel-urysohn', 'rare', 'matematicos', 'top'),
  ('kurt-reidemeister', 'rare', 'matematicos', 'top'),
  ('egbert-van-kampen', 'rare', 'matematicos', 'top'),
  ('marston-morse', 'rare', 'matematicos', 'top'),
  ('james-waddell-alexander', 'rare', 'matematicos', 'top'),
  ('serguei-novikov', 'rare', 'matematicos', 'top'),
  ('daniel-quillen', 'rare', 'matematicos', 'alg'),
  ('heisuke-hironaka', 'rare', 'matematicos', 'geo'),
  ('kunihiko-kodaira', 'rare', 'matematicos', 'geo'),
  ('shigefumi-mori', 'rare', 'matematicos', 'geo'),
  ('teiji-takagi', 'rare', 'matematicos', 'num'),
  ('shinichi-mochizuki', 'rare', 'matematicos', 'num'),
  ('wolfgang-krull', 'rare', 'matematicos', 'alg'),
  ('ernst-steinitz', 'rare', 'matematicos', 'alg'),
  ('joseph-wedderburn', 'rare', 'matematicos', 'alg'),
  ('william-burnside', 'rare', 'matematicos', 'alg'),
  ('kurt-hensel', 'rare', 'matematicos', 'num'),
  ('helmut-hasse', 'rare', 'matematicos', 'num'),
  ('louis-mordell', 'rare', 'matematicos', 'num'),
  ('klaus-roth', 'rare', 'matematicos', 'num'),
  ('chen-jingrun', 'rare', 'matematicos', 'num'),
  ('harald-helfgott', 'rare', 'matematicos', 'num'),
  ('roger-apery', 'rare', 'matematicos', 'num'),
  ('edouard-lucas', 'rare', 'matematicos', 'num'),
  ('derrick-henry-lehmer', 'rare', 'matematicos', 'num'),
  ('adolf-hurwitz', 'rare', 'matematicos', 'num'),
  ('rudolf-clebsch', 'rare', 'matematicos', 'geo'),
  ('julius-plucker', 'rare', 'matematicos', 'geo'),
  ('max-dehn', 'rare', 'matematicos', 'top'),
  ('ernst-witt', 'rare', 'matematicos', 'alg'),
  ('stephen-kleene', 'rare', 'matematicos', 'log'),
  ('gerhard-gentzen', 'rare', 'matematicos', 'log'),
  ('emil-post', 'rare', 'matematicos', 'log'),
  ('abraham-robinson', 'rare', 'matematicos', 'log'),
  ('dana-scott', 'rare', 'matematicos', 'log'),
  ('stephen-cook', 'rare', 'matematicos', 'log'),
  ('leonid-levin', 'rare', 'matematicos', 'log'),
  ('hilary-putnam', 'rare', 'matematicos', 'log'),
  ('martin-davis', 'rare', 'matematicos', 'log'),
  ('william-lawvere', 'rare', 'matematicos', 'alg'),
  ('aleksandr-sharkovski', 'rare', 'matematicos', 'din'),
  ('mitchell-feigenbaum', 'rare', 'matematicos', 'din'),
  ('balthasar-van-der-pol', 'rare', 'matematicos', 'din'),
  ('alfred-lotka', 'rare', 'matematicos', 'din'),
  ('jurgen-moser', 'rare', 'matematicos', 'din'),
  ('richard-courant', 'rare', 'matematicos', 'apl'),
  ('kurt-otto-friedrichs', 'rare', 'matematicos', 'apl'),
  ('hans-lewy', 'rare', 'matematicos', 'ana'),
  ('peter-lax', 'rare', 'matematicos', 'apl'),
  ('james-wilkinson', 'rare', 'matematicos', 'apl'),
  ('cleve-moler', 'rare', 'matematicos', 'apl'),
  ('leonid-kantorovich', 'rare', 'matematicos', 'apl'),
  ('george-dantzig', 'rare', 'matematicos', 'apl'),
  ('richard-bellman', 'rare', 'matematicos', 'apl'),
  ('lloyd-shapley', 'rare', 'matematicos', 'apl'),
  ('andrew-yao', 'rare', 'matematicos', 'apl'),
  ('john-wallis-tukey', 'rare', 'matematicos', 'apl'),
  ('gabor-szego', 'rare', 'matematicos', 'ana'),
  ('nilakantha-somayaji', 'rare', 'matematicos', 'ana'),
  ('lazare-carnot', 'rare', 'matematicos', 'geo'),
  ('gaston-darboux', 'rare', 'matematicos', 'geo'),
  ('federigo-enriques', 'rare', 'matematicos', 'geo'),
  ('rene-baire', 'rare', 'matematicos', 'ana'),
  ('jan-ukasiewicz', 'rare', 'matematicos', 'log'),
  ('thoralf-skolem', 'rare', 'matematicos', 'log'),
  ('jacques-herbrand', 'rare', 'matematicos', 'log'),
  ('vladimir-drinfeld', 'rare', 'matematicos', 'alg'),
  ('laurent-lafforgue', 'rare', 'matematicos', 'num'),
  ('stanislav-smirnov', 'rare', 'matematicos', 'pro'),
  ('elon-lindenstrauss', 'rare', 'matematicos', 'din'),
  ('curtis-mcmullen', 'rare', 'matematicos', 'din'),
  ('pierre-louis-lions', 'rare', 'matematicos', 'ana'),
  ('jean-christophe-yoccoz', 'rare', 'matematicos', 'din'),
  ('efim-zelmanov', 'rare', 'matematicos', 'alg'),
  ('raoul-bott', 'rare', 'matematicos', 'top'),
  ('isadore-singer', 'rare', 'matematicos', 'top'),
  ('louis-nirenberg', 'rare', 'matematicos', 'ana'),
  ('william-feller', 'rare', 'matematicos', 'pro'),
  ('george-box', 'rare', 'matematicos', 'pro'),
  ('richard-karp', 'rare', 'matematicos', 'com'),
  ('michael-rabin', 'rare', 'matematicos', 'log'),
  ('leslie-valiant', 'rare', 'matematicos', 'log'),
  ('joan-birman', 'rare', 'matematicos', 'top'),
  ('doris-schattschneider', 'rare', 'matematicos', 'geo'),
  ('rudolf-kalman', 'rare', 'matematicos', 'apl'),
  ('david-ruelle', 'rare', 'matematicos', 'din'),
  ('floris-takens', 'rare', 'matematicos', 'din'),
  ('james-yorke', 'rare', 'matematicos', 'din'),
  ('douglas-hofstadter', 'rare', 'matematicos', 'log'),
  ('elwyn-berlekamp', 'rare', 'matematicos', 'com'),
  ('richard-guy', 'rare', 'matematicos', 'com'),
  ('bill-gosper', 'rare', 'matematicos', 'com'),
  ('jonathan-borwein', 'rare', 'matematicos', 'num'),
  ('daniel-shanks', 'rare', 'matematicos', 'num'),
  ('fan-chung', 'rare', 'matematicos', 'com'),
  ('robert-aumann', 'rare', 'matematicos', 'apl'),
  ('john-harsanyi', 'rare', 'matematicos', 'apl'),
  ('oskar-morgenstern', 'rare', 'matematicos', 'apl'),
  ('harry-markowitz', 'rare', 'matematicos', 'apl'),
  ('john-kelly-jr', 'rare', 'matematicos', 'pro'),
  ('edward-thorp', 'rare', 'matematicos', 'pro'),
  ('stephen-wolfram', 'rare', 'matematicos', 'com'),
  ('w-t-tutte', 'rare', 'matematicos', 'com'),
  ('alfred-renyi', 'rare', 'matematicos', 'pro'),
  ('bela-bollobas', 'rare', 'matematicos', 'com'),
  ('grigori-margulis', 'rare', 'matematicos', 'alg'),
  ('oded-schramm', 'rare', 'matematicos', 'pro'),
  ('andrei-okunkov', 'rare', 'matematicos', 'pro'),
  ('harry-kesten', 'rare', 'matematicos', 'pro'),
  ('s-r-srinivasa-varadhan', 'rare', 'matematicos', 'pro'),
  ('kenkichi-iwasawa', 'rare', 'matematicos', 'num'),
  ('teorema-de-tales', 'rare', 'teoremas', 'geo'),
  ('teorema-del-valor-intermedio', 'rare', 'teoremas', 'ana'),
  ('teorema-de-bolzano', 'rare', 'teoremas', 'ana'),
  ('teorema-de-weierstrass', 'rare', 'teoremas', 'ana'),
  ('teorema-de-rolle', 'rare', 'teoremas', 'ana'),
  ('regla-de-l-hopital', 'rare', 'teoremas', 'ana'),
  ('teorema-de-bolzano-weierstrass', 'rare', 'teoremas', 'ana'),
  ('teorema-de-heine-borel', 'rare', 'teoremas', 'top'),
  ('teorema-de-green', 'rare', 'teoremas', 'ana'),
  ('teorema-de-la-divergencia', 'rare', 'teoremas', 'ana'),
  ('teorema-de-fubini', 'rare', 'teoremas', 'ana'),
  ('teorema-de-la-convergencia-dominada', 'rare', 'teoremas', 'ana'),
  ('teorema-de-wilson', 'rare', 'teoremas', 'num'),
  ('teorema-de-euler-sobre-congruencias', 'rare', 'teoremas', 'num'),
  ('identidad-de-bezout', 'rare', 'teoremas', 'num'),
  ('teorema-de-lagrange-sobre-grupos', 'rare', 'teoremas', 'alg'),
  ('primer-teorema-de-isomorfia', 'rare', 'teoremas', 'alg'),
  ('teorema-de-cayley', 'rare', 'teoremas', 'alg'),
  ('teorema-de-cayley-hamilton', 'rare', 'teoremas', 'alg'),
  ('teorema-rango-nulidad', 'rare', 'teoremas', 'alg'),
  ('teorema-de-rouche-frobenius', 'rare', 'teoremas', 'alg'),
  ('teorema-del-binomio', 'rare', 'teoremas', 'alg'),
  ('formula-de-de-moivre', 'rare', 'teoremas', 'ana'),
  ('formula-de-euler', 'rare', 'teoremas', 'ana'),
  ('formula-de-stirling', 'rare', 'teoremas', 'ana'),
  ('desigualdad-de-cauchy-schwarz', 'rare', 'teoremas', 'ana'),
  ('desigualdad-triangular', 'rare', 'teoremas', 'geo'),
  ('desigualdad-isoperimetrica', 'rare', 'teoremas', 'geo'),
  ('desigualdad-de-jensen', 'rare', 'teoremas', 'ana'),
  ('desigualdad-de-chebyshev', 'rare', 'teoremas', 'pro'),
  ('problema-de-los-siete-puentes-de-konigsberg', 'rare', 'teoremas', 'com'),
  ('teorema-de-kuratowski', 'rare', 'teoremas', 'com'),
  ('teorema-de-hall', 'rare', 'teoremas', 'com'),
  ('teorema-de-turan', 'rare', 'teoremas', 'com'),
  ('teorema-del-flujo-maximo-y-corte-minimo', 'rare', 'teoremas', 'com'),
  ('teorema-de-los-numeros-pentagonales', 'rare', 'teoremas', 'num'),
  ('teorema-de-borsuk-ulam', 'rare', 'teoremas', 'top'),
  ('teorema-del-sandwich-de-jamon', 'rare', 'teoremas', 'top'),
  ('teorema-de-seifert-van-kampen', 'rare', 'teoremas', 'top'),
  ('teorema-de-clasificacion-de-superficies', 'rare', 'teoremas', 'top'),
  ('teorema-de-zermelo-del-buen-orden', 'rare', 'teoremas', 'log'),
  ('lema-de-zorn', 'rare', 'teoremas', 'log'),
  ('teorema-de-lowenheim-skolem', 'rare', 'teoremas', 'log'),
  ('teorema-de-compacidad', 'rare', 'teoremas', 'log'),
  ('teorema-de-perron-frobenius', 'rare', 'teoremas', 'alg'),
  ('teorema-de-picard-lindelof', 'rare', 'teoremas', 'ana'),
  ('teorema-de-aproximacion-de-weierstrass', 'rare', 'teoremas', 'ana'),
  ('teorema-de-baire', 'rare', 'teoremas', 'top'),
  ('teorema-de-ptolomeo', 'rare', 'teoremas', 'geo'),
  ('teorema-de-morley', 'rare', 'teoremas', 'geo'),
  ('teorema-de-desargues', 'rare', 'teoremas', 'geo'),
  ('teorema-de-pascal', 'rare', 'teoremas', 'geo'),
  ('porismo-de-poncelet', 'rare', 'teoremas', 'geo'),
  ('periodo-tres-implica-caos', 'rare', 'teoremas', 'din'),
  ('teorema-de-poincare-bendixson', 'rare', 'teoremas', 'din'),
  ('teorema-de-recurrencia-de-poincare', 'rare', 'teoremas', 'din'),
  ('teorema-ergodico-de-birkhoff', 'rare', 'teoremas', 'din'),
  ('teorema-kam', 'rare', 'teoremas', 'din'),
  ('lema-de-yoneda', 'rare', 'teoremas', 'alg'),
  ('teorema-de-krull', 'rare', 'teoremas', 'alg'),
  ('teorema-de-los-dos-cuadrados-de-fermat', 'rare', 'teoremas', 'num'),
  ('teorema-de-euclides-euler', 'rare', 'teoremas', 'num'),
  ('postulado-de-bertrand', 'rare', 'teoremas', 'num'),
  ('teorema-de-inmersion-de-nash', 'rare', 'teoremas', 'geo'),
  ('teorema-de-radon-nikodym', 'rare', 'teoremas', 'ana'),
  ('lema-de-fatou', 'rare', 'teoremas', 'ana'),
  ('teorema-de-la-convergencia-monotona', 'rare', 'teoremas', 'ana'),
  ('criterio-m-de-weierstrass', 'rare', 'teoremas', 'ana'),
  ('teorema-de-dini', 'rare', 'teoremas', 'ana'),
  ('teorema-de-reordenacion-de-riemann', 'rare', 'teoremas', 'ana'),
  ('teorema-de-la-funcion-implicita', 'rare', 'teoremas', 'ana'),
  ('teorema-de-stokes', 'rare', 'teoremas', 'ana'),
  ('teorema-de-la-integral-de-cauchy', 'rare', 'teoremas', 'ana'),
  ('teorema-de-morera', 'rare', 'teoremas', 'ana'),
  ('lema-de-schwarz', 'rare', 'teoremas', 'ana'),
  ('principio-de-identidad', 'rare', 'teoremas', 'ana'),
  ('principio-del-argumento', 'rare', 'teoremas', 'ana'),
  ('ecuaciones-de-cauchy-riemann', 'rare', 'teoremas', 'ana'),
  ('desigualdad-de-holder', 'rare', 'teoremas', 'ana'),
  ('desigualdad-de-minkowski', 'rare', 'teoremas', 'ana'),
  ('desigualdad-de-young', 'rare', 'teoremas', 'ana'),
  ('desigualdad-de-bessel', 'rare', 'teoremas', 'ana'),
  ('identidad-de-parseval', 'rare', 'teoremas', 'ana'),
  ('identidad-del-paralelogramo', 'rare', 'teoremas', 'ana'),
  ('teorema-de-la-proyeccion', 'rare', 'teoremas', 'ana'),
  ('teorema-de-convolucion', 'rare', 'teoremas', 'ana'),
  ('teorema-de-fejer', 'rare', 'teoremas', 'ana'),
  ('teorema-de-lusin', 'rare', 'teoremas', 'ana'),
  ('teorema-de-egorov', 'rare', 'teoremas', 'ana'),
  ('teorema-de-diferenciacion-de-lebesgue', 'rare', 'teoremas', 'ana'),
  ('teorema-de-peano', 'rare', 'teoremas', 'ana'),
  ('desigualdad-de-gronwall', 'rare', 'teoremas', 'ana'),
  ('desigualdad-de-poincare', 'rare', 'teoremas', 'ana'),
  ('segundo-teorema-de-isomorfia', 'rare', 'teoremas', 'alg'),
  ('teorema-de-cauchy-sobre-grupos', 'rare', 'teoremas', 'alg'),
  ('formula-de-las-clases', 'rare', 'teoremas', 'alg'),
  ('lema-de-burnside', 'rare', 'teoremas', 'alg'),
  ('teorema-de-la-orbita-y-el-estabilizador', 'rare', 'teoremas', 'alg'),
  ('criterio-de-eisenstein', 'rare', 'teoremas', 'alg'),
  ('lema-de-gauss', 'rare', 'teoremas', 'alg'),
  ('lema-de-nakayama', 'rare', 'teoremas', 'alg'),
  ('teorema-del-elemento-primitivo', 'rare', 'teoremas', 'alg'),
  ('proceso-de-gram-schmidt', 'rare', 'teoremas', 'alg'),
  ('ley-de-inercia-de-sylvester', 'rare', 'teoremas', 'alg'),
  ('teorema-de-los-circulos-de-gershgorin', 'rare', 'teoremas', 'alg'),
  ('regla-de-los-signos-de-descartes', 'rare', 'teoremas', 'alg'),
  ('formula-de-cardano', 'rare', 'teoremas', 'alg'),
  ('producto-de-euler', 'rare', 'teoremas', 'num'),
  ('formula-de-inversion-de-mobius', 'rare', 'teoremas', 'num'),
  ('teorema-de-aproximacion-de-dirichlet', 'rare', 'teoremas', 'num'),
  ('teorema-de-lagrange-sobre-fracciones-continuas', 'rare', 'teoremas', 'num'),
  ('teorema-de-zeckendorf', 'rare', 'teoremas', 'num'),
  ('teorema-de-lucas', 'rare', 'teoremas', 'num'),
  ('lema-de-hensel', 'rare', 'teoremas', 'num'),
  ('ley-de-benford', 'rare', 'teoremas', 'num'),
  ('teorema-de-los-tres-cuadrados', 'rare', 'teoremas', 'num'),
  ('lema-de-urysohn', 'rare', 'teoremas', 'top'),
  ('teorema-de-extension-de-tietze', 'rare', 'teoremas', 'top'),
  ('teorema-de-invariancia-del-dominio', 'rare', 'teoremas', 'top'),
  ('teorema-de-la-mariposa', 'rare', 'teoremas', 'geo'),
  ('teorema-de-stewart', 'rare', 'teoremas', 'geo'),
  ('teorema-de-papo', 'rare', 'teoremas', 'geo'),
  ('teorema-de-brianchon', 'rare', 'teoremas', 'geo'),
  ('teorema-de-feuerbach', 'rare', 'teoremas', 'geo'),
  ('teorema-de-descartes-sobre-circulos', 'rare', 'teoremas', 'geo'),
  ('teorema-de-euler-del-triangulo', 'rare', 'teoremas', 'geo'),
  ('teorema-de-pappus-guldin', 'rare', 'teoremas', 'geo'),
  ('principio-de-cavalieri', 'rare', 'teoremas', 'geo'),
  ('teorema-de-poncelet-steiner', 'rare', 'teoremas', 'geo'),
  ('teorema-de-gauss-wantzel', 'rare', 'teoremas', 'geo'),
  ('teorema-de-holditch', 'rare', 'teoremas', 'geo'),
  ('teorema-fundamental-de-las-curvas', 'rare', 'teoremas', 'geo'),
  ('teorema-de-clairaut', 'rare', 'teoremas', 'geo'),
  ('teorema-de-meusnier', 'rare', 'teoremas', 'geo'),
  ('teorema-de-minkowski', 'rare', 'teoremas', 'num'),
  ('teorema-de-helly', 'rare', 'teoremas', 'geo'),
  ('teorema-de-dilworth', 'rare', 'teoremas', 'com'),
  ('teorema-de-sperner', 'rare', 'teoremas', 'com'),
  ('lema-de-sperner', 'rare', 'teoremas', 'com'),
  ('teorema-de-erdos-ko-rado', 'rare', 'teoremas', 'com'),
  ('teorema-de-erdos-szekeres', 'rare', 'teoremas', 'com'),
  ('teorema-de-van-der-waerden', 'rare', 'teoremas', 'com'),
  ('teorema-de-konig', 'rare', 'teoremas', 'com'),
  ('teorema-de-menger', 'rare', 'teoremas', 'com'),
  ('teorema-de-dirac-sobre-ciclos', 'rare', 'teoremas', 'com'),
  ('teorema-de-kirchhoff', 'rare', 'teoremas', 'com'),
  ('teorema-de-vizing', 'rare', 'teoremas', 'com'),
  ('identidad-de-vandermonde', 'rare', 'teoremas', 'com'),
  ('teorema-de-los-monos-infinitos', 'rare', 'teoremas', 'pro'),
  ('desigualdad-de-markov', 'rare', 'teoremas', 'pro'),
  ('teorema-de-gauss-markov', 'rare', 'teoremas', 'pro'),
  ('cota-de-cramer-rao', 'rare', 'teoremas', 'pro'),
  ('teorema-de-glivenko-cantelli', 'rare', 'teoremas', 'pro'),
  ('teorema-del-votante', 'rare', 'teoremas', 'pro'),
  ('teorema-de-parada-opcional', 'rare', 'teoremas', 'pro'),
  ('teorema-de-deduccion', 'rare', 'teoremas', 'log'),
  ('teorema-de-la-jerarquia-temporal', 'rare', 'teoremas', 'log'),
  ('teorema-del-valor-medio-de-cauchy', 'rare', 'teoremas', 'ana'),
  ('teorema-de-los-cinco-colores', 'rare', 'teoremas', 'com'),
  ('proceso-de-galton-watson', 'rare', 'teoremas', 'pro'),
  ('urna-de-polya', 'rare', 'teoremas', 'pro'),
  ('ley-del-arcoseno', 'rare', 'teoremas', 'pro'),
  ('teorema-de-de-finetti', 'rare', 'teoremas', 'pro'),
  ('teorema-de-routh', 'rare', 'teoremas', 'geo'),
  ('teorema-de-van-aubel', 'rare', 'teoremas', 'geo'),
  ('teorema-de-miquel', 'rare', 'teoremas', 'geo'),
  ('teorema-japones', 'rare', 'teoremas', 'geo'),
  ('teorema-de-erdos-mordell', 'rare', 'teoremas', 'geo'),
  ('teorema-de-steiner-lehmus', 'rare', 'teoremas', 'geo'),
  ('recta-de-simson', 'rare', 'teoremas', 'geo'),
  ('teorema-de-pitot', 'rare', 'teoremas', 'geo'),
  ('teorema-de-los-tres-circulos-de-monge', 'rare', 'teoremas', 'geo'),
  ('teorema-de-schoenflies', 'rare', 'teoremas', 'top'),
  ('problema-de-dido', 'rare', 'teoremas', 'geo'),
  ('continuidad', 'rare', 'definiciones', 'ana'),
  ('serie-de-taylor', 'rare', 'definiciones', 'ana'),
  ('serie-de-fourier', 'rare', 'definiciones', 'ana'),
  ('funcion-holomorfa', 'rare', 'definiciones', 'ana'),
  ('delta-de-dirac', 'rare', 'definiciones', 'ana'),
  ('transformada-de-laplace', 'rare', 'definiciones', 'ana'),
  ('gradiente', 'rare', 'definiciones', 'ana'),
  ('laplaciano', 'rare', 'definiciones', 'ana'),
  ('ecuacion-diferencial', 'rare', 'definiciones', 'ana'),
  ('ecuacion-del-calor', 'rare', 'definiciones', 'apl'),
  ('ecuacion-de-ondas', 'rare', 'definiciones', 'apl'),
  ('espacio-de-banach', 'rare', 'definiciones', 'ana'),
  ('espacio-metrico', 'rare', 'definiciones', 'top'),
  ('topologia', 'rare', 'definiciones', 'top'),
  ('compacidad', 'rare', 'definiciones', 'top'),
  ('homeomorfismo', 'rare', 'definiciones', 'top'),
  ('caracteristica-de-euler', 'rare', 'definiciones', 'top'),
  ('nudo', 'rare', 'definiciones', 'top'),
  ('toro', 'rare', 'definiciones', 'top'),
  ('espacio-proyectivo', 'rare', 'definiciones', 'geo'),
  ('geodesica', 'rare', 'definiciones', 'geo'),
  ('geometria-hiperbolica', 'rare', 'definiciones', 'geo'),
  ('anillo', 'rare', 'definiciones', 'alg'),
  ('cuerpo', 'rare', 'definiciones', 'alg'),
  ('ideal', 'rare', 'definiciones', 'alg'),
  ('homomorfismo', 'rare', 'definiciones', 'alg'),
  ('grupo-simetrico', 'rare', 'definiciones', 'alg'),
  ('autovalores-y-autovectores', 'rare', 'definiciones', 'alg'),
  ('determinante', 'rare', 'definiciones', 'alg'),
  ('cuerpo-finito', 'rare', 'definiciones', 'alg'),
  ('producto-tensorial', 'rare', 'definiciones', 'alg'),
  ('funtor', 'rare', 'definiciones', 'alg'),
  ('funcion-phi-de-euler', 'rare', 'definiciones', 'num'),
  ('funcion-de-mobius', 'rare', 'definiciones', 'num'),
  ('congruencia', 'rare', 'definiciones', 'num'),
  ('fraccion-continua', 'rare', 'definiciones', 'num'),
  ('ecuacion-de-pell', 'rare', 'definiciones', 'num'),
  ('numero-algebraico', 'rare', 'definiciones', 'num'),
  ('constante-de-euler-mascheroni', 'rare', 'definiciones', 'ana'),
  ('criptografia-rsa', 'rare', 'definiciones', 'num'),
  ('numero-cardinal', 'rare', 'definiciones', 'log'),
  ('numero-ordinal', 'rare', 'definiciones', 'log'),
  ('axiomas-de-peano', 'rare', 'definiciones', 'log'),
  ('paradoja-de-russell', 'rare', 'definiciones', 'log'),
  ('calculo-lambda', 'rare', 'definiciones', 'log'),
  ('funcion-de-ackermann', 'rare', 'definiciones', 'log'),
  ('numero-de-ramsey', 'rare', 'definiciones', 'com'),
  ('grafo', 'rare', 'definiciones', 'com'),
  ('funcion-generatriz', 'rare', 'definiciones', 'com'),
  ('numeros-de-catalan', 'rare', 'definiciones', 'com'),
  ('cadena-de-markov', 'rare', 'definiciones', 'pro'),
  ('movimiento-browniano', 'rare', 'definiciones', 'pro'),
  ('martingala', 'rare', 'definiciones', 'pro'),
  ('distribucion-de-poisson', 'rare', 'definiciones', 'pro'),
  ('espacio-de-probabilidad', 'rare', 'definiciones', 'pro'),
  ('entropia-de-shannon', 'rare', 'definiciones', 'apl'),
  ('aplicacion-logistica', 'rare', 'definiciones', 'din'),
  ('conjunto-de-cantor', 'rare', 'definiciones', 'din'),
  ('triangulo-de-sierpinski', 'rare', 'definiciones', 'din'),
  ('curva-de-koch', 'rare', 'definiciones', 'din'),
  ('conjunto-de-julia', 'rare', 'definiciones', 'din'),
  ('exponente-de-liapunov', 'rare', 'definiciones', 'din'),
  ('metodo-de-newton', 'rare', 'definiciones', 'apl'),
  ('transformada-rapida-de-fourier', 'rare', 'definiciones', 'apl'),
  ('equilibrio-de-nash', 'rare', 'definiciones', 'apl'),
  ('multiplicadores-de-lagrange', 'rare', 'definiciones', 'apl'),
  ('teselacion-de-penrose', 'rare', 'definiciones', 'geo'),
  ('integral-de-lebesgue-stieltjes', 'rare', 'definiciones', 'ana'),
  ('integral-de-riemann', 'rare', 'definiciones', 'ana'),
  ('sucesion-de-funciones', 'rare', 'definiciones', 'ana'),
  ('serie-de-potencias', 'rare', 'definiciones', 'ana'),
  ('serie-de-laurent', 'rare', 'definiciones', 'ana'),
  ('continuidad-uniforme', 'rare', 'definiciones', 'ana'),
  ('sucesion-de-cauchy', 'rare', 'definiciones', 'ana'),
  ('funcion-lipschitziana', 'rare', 'definiciones', 'ana'),
  ('funcion-de-variacion-acotada', 'rare', 'definiciones', 'ana'),
  ('funcion-absolutamente-continua', 'rare', 'definiciones', 'ana'),
  ('limite-superior-e-inferior', 'rare', 'definiciones', 'ana'),
  ('matriz-jacobiana', 'rare', 'definiciones', 'ana'),
  ('matriz-hessiana', 'rare', 'definiciones', 'ana'),
  ('divergencia', 'rare', 'definiciones', 'ana'),
  ('rotacional', 'rare', 'definiciones', 'ana'),
  ('convolucion', 'rare', 'definiciones', 'ana'),
  ('escalera-del-diablo', 'rare', 'definiciones', 'ana'),
  ('fenomeno-de-gibbs', 'rare', 'definiciones', 'ana'),
  ('nucleo-de-dirichlet', 'rare', 'definiciones', 'ana'),
  ('sigma-algebra', 'rare', 'definiciones', 'ana'),
  ('funcion-medible', 'rare', 'definiciones', 'ana'),
  ('conjunto-de-vitali', 'rare', 'definiciones', 'ana'),
  ('conjunto-de-medida-nula', 'rare', 'definiciones', 'ana'),
  ('medida-de-haar', 'rare', 'definiciones', 'ana'),
  ('espacio-prehilbertiano', 'rare', 'definiciones', 'ana'),
  ('proyeccion-ortogonal', 'rare', 'definiciones', 'ana'),
  ('base-ortonormal', 'rare', 'definiciones', 'alg'),
  ('norma', 'rare', 'definiciones', 'ana'),
  ('operador-acotado', 'rare', 'definiciones', 'ana'),
  ('operador-compacto', 'rare', 'definiciones', 'ana'),
  ('operador-autoadjunto', 'rare', 'definiciones', 'ana'),
  ('espectro-de-un-operador', 'rare', 'definiciones', 'ana'),
  ('convergencia-debil', 'rare', 'definiciones', 'ana'),
  ('derivada-debil', 'rare', 'definiciones', 'ana'),
  ('algebra-de-banach', 'rare', 'definiciones', 'ana'),
  ('c-algebra', 'rare', 'definiciones', 'ana'),
  ('funcion-de-green', 'rare', 'definiciones', 'ana'),
  ('espacio-de-schwartz', 'rare', 'definiciones', 'ana'),
  ('funcion-meromorfa', 'rare', 'definiciones', 'ana'),
  ('singularidad-esencial', 'rare', 'definiciones', 'ana'),
  ('residuo', 'rare', 'definiciones', 'ana'),
  ('indice-de-una-curva', 'rare', 'definiciones', 'ana'),
  ('transformacion-de-mobius', 'rare', 'definiciones', 'ana'),
  ('transformacion-conforme', 'rare', 'definiciones', 'ana'),
  ('esfera-de-riemann', 'rare', 'definiciones', 'ana'),
  ('continuacion-analitica', 'rare', 'definiciones', 'ana'),
  ('funcion-armonica', 'rare', 'definiciones', 'ana'),
  ('funcion-eliptica', 'rare', 'definiciones', 'ana'),
  ('funcion-p-de-weierstrass', 'rare', 'definiciones', 'ana'),
  ('funcion-theta', 'rare', 'definiciones', 'ana'),
  ('funcion-beta', 'rare', 'definiciones', 'ana'),
  ('funciones-de-bessel', 'rare', 'definiciones', 'ana'),
  ('funcion-w-de-lambert', 'rare', 'definiciones', 'ana'),
  ('funcion-hipergeometrica', 'rare', 'definiciones', 'ana'),
  ('integral-eliptica', 'rare', 'definiciones', 'ana'),
  ('polinomios-ortogonales', 'rare', 'definiciones', 'ana'),
  ('polinomios-de-chebyshev', 'rare', 'definiciones', 'ana'),
  ('polinomios-de-legendre', 'rare', 'definiciones', 'ana'),
  ('polinomios-de-hermite', 'rare', 'definiciones', 'ana'),
  ('dimension-de-hausdorff', 'rare', 'definiciones', 'din'),
  ('grupo-ciclico', 'rare', 'definiciones', 'alg'),
  ('subgrupo-normal', 'rare', 'definiciones', 'alg'),
  ('grupo-cociente', 'rare', 'definiciones', 'alg'),
  ('grupo-alternado', 'rare', 'definiciones', 'alg'),
  ('grupo-diedrico', 'rare', 'definiciones', 'alg'),
  ('grupo-libre', 'rare', 'definiciones', 'alg'),
  ('accion-de-un-grupo', 'rare', 'definiciones', 'alg'),
  ('clase-de-conjugacion', 'rare', 'definiciones', 'alg'),
  ('producto-semidirecto', 'rare', 'definiciones', 'alg'),
  ('grupo-resoluble', 'rare', 'definiciones', 'alg'),
  ('grupo-lineal-general', 'rare', 'definiciones', 'alg'),
  ('grupo-ortogonal', 'rare', 'definiciones', 'alg'),
  ('grafo-de-cayley', 'rare', 'definiciones', 'alg'),
  ('grupo-de-trenzas', 'rare', 'definiciones', 'alg'),
  ('grupo-cuaternio', 'rare', 'definiciones', 'alg'),
  ('extension-de-cuerpos', 'rare', 'definiciones', 'alg'),
  ('clausura-algebraica', 'rare', 'definiciones', 'alg'),
  ('polinomio-irreducible', 'rare', 'definiciones', 'alg'),
  ('polinomio-ciclotomico', 'rare', 'definiciones', 'alg'),
  ('anillos-zn', 'rare', 'definiciones', 'alg'),
  ('cuerpos-zp', 'rare', 'definiciones', 'alg'),
  ('dominio-de-integridad', 'rare', 'definiciones', 'alg'),
  ('dominio-de-ideales-principales', 'rare', 'definiciones', 'alg'),
  ('dominio-de-factorizacion-unica', 'rare', 'definiciones', 'alg'),
  ('ideal-primo', 'rare', 'definiciones', 'alg'),
  ('ideal-maximal', 'rare', 'definiciones', 'alg'),
  ('anillo-cociente', 'rare', 'definiciones', 'alg'),
  ('anillo-noetheriano', 'rare', 'definiciones', 'alg'),
  ('enteros-de-gauss', 'rare', 'definiciones', 'num'),
  ('localizacion', 'rare', 'definiciones', 'alg'),
  ('sucesion-exacta', 'rare', 'definiciones', 'alg'),
  ('caracter-de-un-grupo', 'rare', 'definiciones', 'alg'),
  ('sistema-de-raices', 'rare', 'definiciones', 'alg'),
  ('diagrama-de-dynkin', 'rare', 'definiciones', 'alg'),
  ('algebra-de-clifford', 'rare', 'definiciones', 'alg'),
  ('funtor-adjunto', 'rare', 'definiciones', 'alg'),
  ('transformacion-natural', 'rare', 'definiciones', 'alg'),
  ('topos', 'rare', 'definiciones', 'log'),
  ('base-de-grobner', 'rare', 'definiciones', 'alg'),
  ('forma-canonica-de-jordan', 'rare', 'definiciones', 'alg'),
  ('descomposicion-en-valores-singulares', 'rare', 'definiciones', 'alg'),
  ('forma-cuadratica', 'rare', 'definiciones', 'alg'),
  ('matriz-definida-positiva', 'rare', 'definiciones', 'alg'),
  ('producto-exterior', 'rare', 'definiciones', 'alg'),
  ('tensor', 'rare', 'definiciones', 'alg'),
  ('exponencial-de-una-matriz', 'rare', 'definiciones', 'alg'),
  ('cuerpo-de-numeros', 'rare', 'definiciones', 'num'),
  ('grupo-de-clases-de-ideales', 'rare', 'definiciones', 'num'),
  ('residuo-cuadratico', 'rare', 'definiciones', 'num'),
  ('simbolo-de-legendre', 'rare', 'definiciones', 'num'),
  ('raiz-primitiva', 'rare', 'definiciones', 'num'),
  ('funcion-contador-de-primos', 'rare', 'definiciones', 'num'),
  ('caracter-de-dirichlet', 'rare', 'definiciones', 'num'),
  ('serie-de-dirichlet', 'rare', 'definiciones', 'num'),
  ('funcion-de-von-mangoldt', 'rare', 'definiciones', 'num'),
  ('numero-de-carmichael', 'rare', 'definiciones', 'num'),
  ('numero-normal', 'rare', 'definiciones', 'num'),
  ('numero-de-liouville', 'rare', 'definiciones', 'num'),
  ('constante-de-apery', 'rare', 'definiciones', 'num'),
  ('particion-de-un-entero', 'rare', 'definiciones', 'num'),
  ('funcion-tau-de-ramanujan', 'rare', 'definiciones', 'num'),
  ('espiral-de-ulam', 'rare', 'definiciones', 'num'),
  ('numero-de-skewes', 'rare', 'definiciones', 'num'),
  ('ecuacion-diofantica', 'rare', 'definiciones', 'num'),
  ('funcion-divisor', 'rare', 'definiciones', 'num'),
  ('curva-modular', 'rare', 'definiciones', 'num'),
  ('numeros-constructibles', 'rare', 'definiciones', 'geo'),
  ('test-de-miller-rabin', 'rare', 'definiciones', 'num'),
  ('superficie-minima', 'rare', 'definiciones', 'geo'),
  ('catenoide', 'rare', 'definiciones', 'geo'),
  ('helicoide', 'rare', 'definiciones', 'geo'),
  ('pseudoesfera', 'rare', 'definiciones', 'geo'),
  ('curvatura-de-una-curva', 'rare', 'definiciones', 'geo'),
  ('torsion-de-una-curva', 'rare', 'definiciones', 'geo'),
  ('triedro-de-frenet', 'rare', 'definiciones', 'geo'),
  ('primera-forma-fundamental', 'rare', 'definiciones', 'geo'),
  ('segunda-forma-fundamental', 'rare', 'definiciones', 'geo'),
  ('curvatura-de-gauss', 'rare', 'definiciones', 'geo'),
  ('curvatura-media', 'rare', 'definiciones', 'geo'),
  ('curvaturas-principales', 'rare', 'definiciones', 'geo'),
  ('aplicacion-de-gauss', 'rare', 'definiciones', 'geo'),
  ('superficie-reglada', 'rare', 'definiciones', 'geo'),
  ('superficie-desarrollable', 'rare', 'definiciones', 'geo'),
  ('triangulo-geodesico', 'rare', 'definiciones', 'geo'),
  ('triangulo-esferico', 'rare', 'definiciones', 'geo'),
  ('simbolos-de-christoffel', 'rare', 'definiciones', 'geo'),
  ('derivada-covariante', 'rare', 'definiciones', 'geo'),
  ('transporte-paralelo', 'rare', 'definiciones', 'geo'),
  ('curvatura-seccional', 'rare', 'definiciones', 'geo'),
  ('curvatura-escalar', 'rare', 'definiciones', 'geo'),
  ('variedad-riemanniana', 'rare', 'definiciones', 'geo'),
  ('aplicacion-exponencial', 'rare', 'definiciones', 'geo'),
  ('campo-de-jacobi', 'rare', 'definiciones', 'geo'),
  ('formula-de-la-primera-variacion', 'rare', 'definiciones', 'geo'),
  ('formula-de-la-segunda-variacion', 'rare', 'definiciones', 'geo'),
  ('holonomia', 'rare', 'definiciones', 'geo'),
  ('derivada-de-lie', 'rare', 'definiciones', 'geo'),
  ('derivada-exterior', 'rare', 'definiciones', 'geo'),
  ('espacio-tangente', 'rare', 'definiciones', 'geo'),
  ('fibrado-principal', 'rare', 'definiciones', 'geo'),
  ('clases-de-chern', 'rare', 'definiciones', 'geo'),
  ('variedad-de-kahler', 'rare', 'definiciones', 'geo'),
  ('topologia-de-zariski', 'rare', 'definiciones', 'geo'),
  ('genero-de-una-superficie', 'rare', 'definiciones', 'top'),
  ('grassmanniana', 'rare', 'definiciones', 'geo'),
  ('variedad-abeliana', 'rare', 'definiciones', 'geo'),
  ('disco-de-poincare', 'rare', 'definiciones', 'geo'),
  ('razon-doble', 'rare', 'definiciones', 'geo'),
  ('inversion-geometrica', 'rare', 'definiciones', 'geo'),
  ('proyeccion-estereografica', 'rare', 'definiciones', 'geo'),
  ('teseracto', 'rare', 'definiciones', 'geo'),
  ('grupos-cristalograficos-planos', 'rare', 'definiciones', 'geo'),
  ('geometria-esferica', 'rare', 'definiciones', 'geo'),
  ('espacio-de-minkowski', 'rare', 'definiciones', 'geo'),
  ('diagrama-de-voronoi', 'rare', 'definiciones', 'geo'),
  ('triangulacion-de-delaunay', 'rare', 'definiciones', 'geo'),
  ('cuadratura-del-circulo', 'rare', 'definiciones', 'geo'),
  ('duplicacion-del-cubo', 'rare', 'definiciones', 'geo'),
  ('triseccion-del-angulo', 'rare', 'definiciones', 'geo'),
  ('geometria-proyectiva', 'rare', 'definiciones', 'geo'),
  ('triangulacion', 'rare', 'definiciones', 'top'),
  ('complejo-simplicial', 'rare', 'definiciones', 'top'),
  ('complejo-cw', 'rare', 'definiciones', 'top'),
  ('numeros-de-betti', 'rare', 'definiciones', 'top'),
  ('equivalencia-homotopica', 'rare', 'definiciones', 'top'),
  ('espacio-simplemente-conexo', 'rare', 'definiciones', 'top'),
  ('grado-de-una-aplicacion', 'rare', 'definiciones', 'top'),
  ('espacio-de-hausdorff', 'rare', 'definiciones', 'top'),
  ('topologia-producto', 'rare', 'definiciones', 'top'),
  ('topologia-cociente', 'rare', 'definiciones', 'top'),
  ('compactificacion-de-alexandrov', 'rare', 'definiciones', 'top'),
  ('curva-seno-del-topologo', 'rare', 'definiciones', 'top'),
  ('variedad-orientable', 'rare', 'definiciones', 'top'),
  ('plano-proyectivo-real', 'rare', 'definiciones', 'top'),
  ('suma-conexa', 'rare', 'definiciones', 'top'),
  ('esfera-cornuda-de-alexander', 'rare', 'definiciones', 'top'),
  ('polinomio-de-jones', 'rare', 'definiciones', 'top'),
  ('polinomio-de-alexander', 'rare', 'definiciones', 'top'),
  ('movimientos-de-reidemeister', 'rare', 'definiciones', 'top'),
  ('numero-de-enlace', 'rare', 'definiciones', 'top'),
  ('anillos-de-borromeo', 'rare', 'definiciones', 'top'),
  ('funcion-de-morse', 'rare', 'definiciones', 'top'),
  ('cobordismo', 'rare', 'definiciones', 'top'),
  ('difeomorfismo', 'rare', 'definiciones', 'top'),
  ('particion-de-la-unidad', 'rare', 'definiciones', 'top'),
  ('homologia-persistente', 'rare', 'definiciones', 'top'),
  ('espacio-metrico-completo', 'rare', 'definiciones', 'top'),
  ('grafo-plano', 'rare', 'definiciones', 'com'),
  ('coloracion-de-grafos', 'rare', 'definiciones', 'com'),
  ('polinomio-cromatico', 'rare', 'definiciones', 'com'),
  ('grafo-de-petersen', 'rare', 'definiciones', 'com'),
  ('matriz-laplaciana', 'rare', 'definiciones', 'com'),
  ('grafo-aleatorio', 'rare', 'definiciones', 'com'),
  ('grafo-expansor', 'rare', 'definiciones', 'com'),
  ('menor-de-un-grafo', 'rare', 'definiciones', 'com'),
  ('problema-del-viajante', 'rare', 'definiciones', 'com'),
  ('numeros-de-stirling', 'rare', 'definiciones', 'com'),
  ('numeros-de-bell', 'rare', 'definiciones', 'com'),
  ('plano-de-fano', 'rare', 'definiciones', 'com'),
  ('matroide', 'rare', 'definiciones', 'com'),
  ('tabla-de-young', 'rare', 'definiciones', 'com'),
  ('conjunto-parcialmente-ordenado', 'rare', 'definiciones', 'log'),
  ('contraste-de-hipotesis', 'rare', 'definiciones', 'pro'),
  ('intervalo-de-confianza', 'rare', 'definiciones', 'pro'),
  ('p-valor', 'rare', 'definiciones', 'pro'),
  ('maxima-verosimilitud', 'rare', 'definiciones', 'pro'),
  ('regresion-lineal', 'rare', 'definiciones', 'pro'),
  ('inferencia-bayesiana', 'rare', 'definiciones', 'pro'),
  ('analisis-de-componentes-principales', 'rare', 'definiciones', 'pro'),
  ('funcion-caracteristica', 'rare', 'definiciones', 'pro'),
  ('esperanza-condicionada', 'rare', 'definiciones', 'pro'),
  ('proceso-estocastico', 'rare', 'definiciones', 'pro'),
  ('paseo-aleatorio', 'rare', 'definiciones', 'pro'),
  ('proceso-de-poisson', 'rare', 'definiciones', 'pro'),
  ('distribucion-t-de-student', 'rare', 'definiciones', 'pro'),
  ('distribucion-chi2', 'rare', 'definiciones', 'pro'),
  ('distribucion-de-cauchy', 'rare', 'definiciones', 'pro'),
  ('distribucion-de-pareto', 'rare', 'definiciones', 'pro'),
  ('convergencia-en-probabilidad', 'rare', 'definiciones', 'pro'),
  ('convergencia-casi-segura', 'rare', 'definiciones', 'pro'),
  ('convergencia-en-distribucion', 'rare', 'definiciones', 'pro'),
  ('percolacion', 'rare', 'definiciones', 'pro'),
  ('matriz-aleatoria', 'rare', 'definiciones', 'pro'),
  ('aguja-de-buffon', 'rare', 'definiciones', 'pro'),
  ('paradoja-de-san-petersburgo', 'rare', 'definiciones', 'pro'),
  ('paradoja-de-simpson', 'rare', 'definiciones', 'pro'),
  ('paradoja-de-bertrand', 'rare', 'definiciones', 'pro'),
  ('metodo-de-montecarlo', 'rare', 'definiciones', 'apl'),
  ('hipotesis-del-continuo', 'rare', 'definiciones', 'log'),
  ('conjunto-numerable', 'rare', 'definiciones', 'log'),
  ('argumento-diagonal-de-cantor', 'rare', 'definiciones', 'log'),
  ('hotel-de-hilbert', 'rare', 'definiciones', 'log'),
  ('logica-de-primer-orden', 'rare', 'definiciones', 'log'),
  ('modelo', 'rare', 'definiciones', 'log'),
  ('tesis-de-church-turing', 'rare', 'definiciones', 'log'),
  ('conjunto-recursivamente-enumerable', 'rare', 'definiciones', 'log'),
  ('funcion-recursiva', 'rare', 'definiciones', 'log'),
  ('clase-p', 'rare', 'definiciones', 'log'),
  ('castor-atareado', 'rare', 'definiciones', 'log'),
  ('ultrafiltro', 'rare', 'definiciones', 'log'),
  ('numero-de-godel', 'rare', 'definiciones', 'log'),
  ('logica-intuicionista', 'rare', 'definiciones', 'log'),
  ('teoria-de-tipos', 'rare', 'definiciones', 'log'),
  ('asistente-de-demostracion', 'rare', 'definiciones', 'log'),
  ('paradoja-del-mentiroso', 'rare', 'definiciones', 'log'),
  ('paradojas-de-zenon', 'rare', 'definiciones', 'ana'),
  ('automata-finito', 'rare', 'definiciones', 'log'),
  ('induccion-transfinita', 'rare', 'definiciones', 'log'),
  ('diagrama-de-fases', 'rare', 'definiciones', 'din'),
  ('punto-de-equilibrio', 'rare', 'definiciones', 'din'),
  ('estabilidad-de-liapunov', 'rare', 'definiciones', 'din'),
  ('funcion-de-liapunov', 'rare', 'definiciones', 'din'),
  ('nodo-foco-y-silla', 'rare', 'definiciones', 'din'),
  ('ciclo-limite', 'rare', 'definiciones', 'din'),
  ('bifurcacion', 'rare', 'definiciones', 'din'),
  ('bifurcacion-de-hopf', 'rare', 'definiciones', 'din'),
  ('constante-de-feigenbaum', 'rare', 'definiciones', 'din'),
  ('herradura-de-smale', 'rare', 'definiciones', 'din'),
  ('seccion-de-poincare', 'rare', 'definiciones', 'din'),
  ('ergodicidad', 'rare', 'definiciones', 'din'),
  ('gato-de-arnold', 'rare', 'definiciones', 'din'),
  ('oscilador-de-van-der-pol', 'rare', 'definiciones', 'din'),
  ('ecuaciones-de-lotka-volterra', 'rare', 'definiciones', 'din'),
  ('modelo-sir', 'rare', 'definiciones', 'din'),
  ('sistema-hamiltoniano', 'rare', 'definiciones', 'din'),
  ('ecuacion-de-euler-lagrange', 'rare', 'definiciones', 'ana'),
  ('braquistocrona', 'rare', 'definiciones', 'ana'),
  ('ecuacion-en-derivadas-parciales', 'rare', 'definiciones', 'ana'),
  ('ecuacion-de-laplace', 'rare', 'definiciones', 'ana'),
  ('ecuacion-de-poisson', 'rare', 'definiciones', 'ana'),
  ('ecuacion-kdv', 'rare', 'definiciones', 'ana'),
  ('soliton', 'rare', 'definiciones', 'ana'),
  ('ecuacion-de-burgers', 'rare', 'definiciones', 'ana'),
  ('solucion-debil', 'rare', 'definiciones', 'ana'),
  ('efecto-runge', 'rare', 'definiciones', 'apl'),
  ('nodos-de-chebyshev', 'rare', 'definiciones', 'apl'),
  ('metodos-de-runge-kutta', 'rare', 'definiciones', 'apl'),
  ('metodo-de-euler-implicito', 'rare', 'definiciones', 'apl'),
  ('problema-rigido', 'rare', 'definiciones', 'apl'),
  ('metodo-multipaso', 'rare', 'definiciones', 'apl'),
  ('metodo-de-crank-nicolson', 'rare', 'definiciones', 'apl'),
  ('diferencias-finitas', 'rare', 'definiciones', 'apl'),
  ('metodo-de-los-elementos-finitos', 'rare', 'definiciones', 'apl'),
  ('condicion-cfl', 'rare', 'definiciones', 'apl'),
  ('cuadratura-de-gauss', 'rare', 'definiciones', 'apl'),
  ('regla-de-simpson', 'rare', 'definiciones', 'apl'),
  ('spline-cubico', 'rare', 'definiciones', 'apl'),
  ('curva-de-bezier', 'rare', 'definiciones', 'apl'),
  ('descomposicion-lu', 'rare', 'definiciones', 'apl'),
  ('descomposicion-qr', 'rare', 'definiciones', 'apl'),
  ('descomposicion-de-cholesky', 'rare', 'definiciones', 'apl'),
  ('numero-de-condicion', 'rare', 'definiciones', 'apl'),
  ('coma-flotante', 'rare', 'definiciones', 'apl'),
  ('gradiente-conjugado', 'rare', 'definiciones', 'apl'),
  ('descenso-por-gradiente', 'rare', 'definiciones', 'apl'),
  ('programacion-lineal', 'rare', 'definiciones', 'apl'),
  ('metodo-simplex', 'rare', 'definiciones', 'apl'),
  ('condiciones-de-karush-kuhn-tucker', 'rare', 'definiciones', 'apl'),
  ('programacion-dinamica', 'rare', 'definiciones', 'apl'),
  ('ondicula', 'rare', 'definiciones', 'apl'),
  ('algoritmo-de-dijkstra', 'rare', 'definiciones', 'apl'),
  ('codigo-corrector-de-errores', 'rare', 'definiciones', 'apl'),
  ('criptografia-de-curva-eliptica', 'rare', 'definiciones', 'apl'),
  ('intercambio-de-diffie-hellman', 'rare', 'definiciones', 'apl'),
  ('dilema-del-prisionero', 'rare', 'definiciones', 'apl'),
  ('optimo-de-pareto', 'rare', 'definiciones', 'apl'),
  ('valor-de-shapley', 'rare', 'definiciones', 'apl'),
  ('modelo-de-black-scholes', 'rare', 'definiciones', 'apl'),
  ('mapa-de-la-tienda', 'rare', 'definiciones', 'din'),
  ('billar-matematico', 'rare', 'definiciones', 'din'),
  ('modelo-de-la-pila-de-arena', 'rare', 'definiciones', 'din'),
  ('ordenamiento-rapido', 'rare', 'definiciones', 'com'),
  ('busqueda-binaria', 'rare', 'definiciones', 'com'),
  ('algoritmo-de-kruskal', 'rare', 'definiciones', 'com'),
  ('algoritmo-de-prim', 'rare', 'definiciones', 'com'),
  ('algoritmo-a', 'rare', 'definiciones', 'com'),
  ('algoritmo-de-grover', 'rare', 'definiciones', 'com'),
  ('algoritmo-de-karatsuba', 'rare', 'definiciones', 'num'),
  ('codificacion-de-huffman', 'rare', 'definiciones', 'apl'),
  ('algoritmo-de-gale-shapley', 'rare', 'definiciones', 'com'),
  ('algoritmo-de-strassen', 'rare', 'definiciones', 'alg'),
  ('deltoide', 'rare', 'definiciones', 'geo'),
  ('nefroide', 'rare', 'definiciones', 'geo'),
  ('espiral-de-teodoro', 'rare', 'definiciones', 'geo'),
  ('curva-de-peano', 'rare', 'definiciones', 'top'),
  ('alfombra-de-sierpinski', 'rare', 'definiciones', 'top'),
  ('arbol-de-pitagoras', 'rare', 'definiciones', 'geo'),
  ('curva-de-gosper', 'rare', 'definiciones', 'geo'),
  ('solido-de-steinmetz', 'rare', 'definiciones', 'geo'),
  ('superficie-de-boy', 'rare', 'definiciones', 'top'),
  ('cuerpos-de-meissner', 'rare', 'definiciones', 'geo'),
  ('oloide', 'rare', 'definiciones', 'geo'),
  ('esfericon', 'rare', 'definiciones', 'geo'),
  ('poliedro-de-csaszar', 'rare', 'definiciones', 'top'),
  ('politopo-de-120-celdas', 'rare', 'definiciones', 'geo'),
  ('constante-de-kaprekar', 'rare', 'definiciones', 'num'),
  ('constante-de-khinchin', 'rare', 'definiciones', 'num'),
  ('constante-de-champernowne', 'rare', 'definiciones', 'num'),
  ('sucesion-mirar-y-decir', 'rare', 'definiciones', 'com'),
  ('sucesion-de-recaman', 'rare', 'definiciones', 'num'),
  ('numeros-felices', 'rare', 'definiciones', 'num'),
  ('numeros-narcisistas', 'rare', 'definiciones', 'num'),
  ('numero-plastico', 'rare', 'definiciones', 'num'),
  ('numero-de-plata', 'rare', 'definiciones', 'num'),
  ('numeros-vampiro', 'rare', 'definiciones', 'num'),
  ('numeros-de-smith', 'rare', 'definiciones', 'num'),
  ('primo-de-wieferich', 'rare', 'definiciones', 'num'),
  ('sucesion-de-thue-morse', 'rare', 'definiciones', 'com'),
  ('sucesion-de-kolakoski', 'rare', 'definiciones', 'com'),
  ('sucesion-de-golomb', 'rare', 'definiciones', 'num'),
  ('sucesion-de-sylvester', 'rare', 'definiciones', 'num'),
  ('sucesion-de-padovan', 'rare', 'definiciones', 'num'),
  ('transformada-de-radon', 'rare', 'definiciones', 'apl'),
  ('transformada-z', 'rare', 'definiciones', 'apl'),
  ('sedeniones', 'rare', 'definiciones', 'alg'),
  ('pendientes-hawaianos', 'rare', 'definiciones', 'top'),
  ('recta-larga', 'rare', 'definiciones', 'top'),
  ('combinador-y', 'rare', 'definiciones', 'log'),
  ('problema-sat', 'rare', 'definiciones', 'log'),
  ('logica-difusa', 'rare', 'definiciones', 'log'),
  ('correspondencia-de-curry-howard', 'rare', 'definiciones', 'log'),
  ('bootstrap', 'rare', 'definiciones', 'pro'),
  ('ley-de-zipf', 'rare', 'definiciones', 'apl'),
  ('cuarteto-de-anscombe', 'rare', 'definiciones', 'pro'),
  ('filtro-de-kalman', 'rare', 'definiciones', 'apl'),
  ('codigo-de-reed-solomon', 'rare', 'definiciones', 'apl'),
  ('teoria-de-colas', 'rare', 'definiciones', 'apl'),
  ('tautocrona', 'rare', 'definiciones', 'ana'),
  ('problema-de-los-tres-cuerpos', 'rare', 'definiciones', 'din'),
  ('puntos-de-lagrange', 'rare', 'definiciones', 'apl'),
  ('conjetura-de-legendre', 'rare', 'conjeturas', 'num'),
  ('existencia-de-perfectos-impares', 'rare', 'conjeturas', 'num'),
  ('conjetura-de-erdos-straus', 'rare', 'conjeturas', 'num'),
  ('conjetura-de-beal', 'rare', 'conjeturas', 'num'),
  ('problema-del-cuadrado-inscrito', 'rare', 'conjeturas', 'top'),
  ('irracionalidad-de-la-constante-de-euler', 'rare', 'conjeturas', 'num'),
  ('problema-de-hadwiger-nelson', 'rare', 'conjeturas', 'com'),
  ('conjetura-de-los-conjuntos-cerrados-por-uniones', 'rare', 'conjeturas', 'com'),
  ('conjetura-del-corredor-solitario', 'rare', 'conjeturas', 'num'),
  ('problema-del-sofa', 'rare', 'conjeturas', 'geo'),
  ('problema-de-brocard', 'rare', 'conjeturas', 'num'),
  ('conjetura-de-fermat-catalan', 'rare', 'conjeturas', 'num'),
  ('conjetura-de-buniakovski', 'rare', 'conjeturas', 'num'),
  ('conjetura-de-reconstruccion', 'rare', 'conjeturas', 'com'),
  ('conjetura-de-los-arboles-elegantes', 'rare', 'conjeturas', 'com'),
  ('conjetura-de-barnette', 'rare', 'conjeturas', 'com'),
  ('conjetura-de-andrews-curtis', 'rare', 'conjeturas', 'top'),
  ('conjetura-de-hadamard', 'rare', 'conjeturas', 'com'),
  ('conjetura-de-mertens', 'rare', 'conjeturas', 'num'),
  ('conjetura-de-singmaster', 'rare', 'conjeturas', 'num'),
  ('conjetura-de-gilbreath', 'rare', 'conjeturas', 'num'),
  ('normalidad-de-pi', 'rare', 'conjeturas', 'num'),
  ('problema-del-numero-de-beso', 'rare', 'conjeturas', 'geo'),
  ('hipotesis-de-lindelof', 'rare', 'conjeturas', 'num'),
  ('conjetura-de-landau-sobre-n2-1', 'rare', 'conjeturas', 'num'),
  ('agda', 'rare', 'maquinas', 'log'),
  ('mizar', 'rare', 'maquinas', 'log'),
  ('metamath', 'rare', 'maquinas', 'log'),
  ('acl2', 'rare', 'maquinas', 'log'),
  ('vampire', 'rare', 'maquinas', 'log'),
  ('z3', 'rare', 'maquinas', 'log'),
  ('eqp', 'rare', 'maquinas', 'alg'),
  ('automath', 'rare', 'maquinas', 'log'),
  ('paradoja-de-richard', 'rare', 'paradojas', 'log'),
  ('paradoja-de-grelling-nelson', 'rare', 'paradojas', 'log'),
  ('paradoja-del-examen-sorpresa', 'rare', 'paradojas', 'log'),
  ('paradoja-del-barbero', 'rare', 'paradojas', 'log'),
  ('paradoja-de-galileo', 'rare', 'paradojas', 'log'),
  ('paradoja-de-condorcet', 'rare', 'paradojas', 'apl'),
  ('paradoja-de-allais', 'rare', 'paradojas', 'apl'),
  ('paradoja-de-ellsberg', 'rare', 'paradojas', 'pro'),
  ('paradoja-sorites', 'rare', 'paradojas', 'log'),
  ('paradoja-del-cuervo', 'rare', 'paradojas', 'log'),
  ('paradoja-de-yablo', 'rare', 'paradojas', 'log'),
  ('paradoja-de-ross-littlewood', 'rare', 'paradojas', 'ana'),
  ('lampara-de-thomson', 'rare', 'paradojas', 'ana'),
  ('paradoja-de-los-dos-sobres', 'rare', 'paradojas', 'pro'),
  ('paradoja-de-parrondo', 'rare', 'paradojas', 'pro'),
  ('paradoja-de-fermi', 'rare', 'paradojas', 'pro'),
  ('paradoja-de-d-alembert', 'rare', 'paradojas', 'apl'),
  ('paradoja-de-stein', 'rare', 'paradojas', 'pro'),
  ('paradoja-de-borel-kolmogorov', 'rare', 'paradojas', 'pro'),
  ('dados-no-transitivos', 'rare', 'paradojas', 'pro'),
  ('juego-de-penney', 'rare', 'paradojas', 'pro'),
  ('paradoja-de-alabama', 'rare', 'paradojas', 'apl'),
  ('rueda-de-aristoteles', 'rare', 'paradojas', 'geo'),
  ('problema-de-apolonio', 'rare', 'acertijos', 'geo'),
  ('tercer-problema-de-hilbert', 'rare', 'acertijos', 'geo'),
  ('problema-de-los-numeros-congruentes', 'rare', 'acertijos', 'num'),
  ('problema-de-las-distancias-distintas-de-erdos', 'rare', 'acertijos', 'com'),
  ('problema-de-los-36-oficiales', 'rare', 'acertijos', 'com'),
  ('problema-de-thomson', 'rare', 'acertijos', 'geo'),
  ('problema-de-los-100-prisioneros', 'rare', 'acertijos', 'pro'),
  ('problema-de-las-colegialas-de-kirkman', 'rare', 'acertijos', 'com'),
  ('problema-de-los-bloques-apilados', 'rare', 'acertijos', 'ana'),
  ('problema-de-malfatti', 'rare', 'acertijos', 'geo'),
  ('punto-de-fermat', 'rare', 'acertijos', 'geo'),
  ('problema-del-cartero-chino', 'rare', 'acertijos', 'com'),
  ('problema-de-las-tres-casas', 'rare', 'acertijos', 'com'),
  ('problema-de-alhacen', 'rare', 'acertijos', 'geo'),
  ('problema-de-la-doble-burbuja', 'rare', 'acertijos', 'geo'),
  ('cubo-del-principe-rupert', 'rare', 'acertijos', 'geo'),
  ('hormiga-en-la-goma-elastica', 'rare', 'acertijos', 'ana'),
  ('puzle-del-15', 'rare', 'acertijos', 'alg'),
  ('problema-de-las-doce-monedas', 'rare', 'acertijos', 'log'),
  ('problema-de-los-ojos-azules', 'rare', 'acertijos', 'log'),
  ('problema-de-la-secretaria', 'rare', 'acertijos', 'pro'),
  ('nim', 'rare', 'acertijos', 'com'),
  ('hex', 'rare', 'acertijos', 'com'),
  ('problema-de-la-mochila', 'rare', 'acertijos', 'apl'),
  ('problema-de-josefo', 'rare', 'acertijos', 'com'),
  ('maple', 'rare', 'software', 'apl'),
  ('macsyma', 'rare', 'software', 'apl'),
  ('sagemath', 'rare', 'software', 'alg'),
  ('gap', 'rare', 'software', 'alg'),
  ('pari-gp', 'rare', 'software', 'num'),
  ('r', 'rare', 'software', 'pro'),
  ('numpy', 'rare', 'software', 'apl'),
  ('lisp', 'rare', 'software', 'log'),
  ('logo', 'rare', 'software', 'geo'),
  ('visicalc', 'rare', 'software', 'apl'),
  ('desmos', 'rare', 'software', 'ana'),
  ('wolfram-alpha', 'rare', 'software', 'apl'),
  ('mathoverflow', 'rare', 'software', 'apl'),
  ('y-cruncher', 'rare', 'software', 'num'),
  ('polymath', 'rare', 'software', 'com'),
  ('chinook', 'rare', 'software', 'com'),
  ('quipu', 'rare', 'instrumentos', 'num'),
  ('astrolabio', 'rare', 'instrumentos', 'geo'),
  ('huesos-de-napier', 'rare', 'instrumentos', 'num'),
  ('calculadora-de-leibniz', 'rare', 'instrumentos', 'num'),
  ('aritmometro', 'rare', 'instrumentos', 'num'),
  ('analizador-diferencial', 'rare', 'instrumentos', 'ana'),
  ('deep-blue', 'rare', 'instrumentos', 'com'),
  ('planimetro', 'rare', 'instrumentos', 'ana'),
  ('papiro-de-moscu', 'rare', 'libros', 'geo'),
  ('sulba-sutras', 'rare', 'libros', 'geo'),
  ('el-arenario', 'rare', 'libros', 'num'),
  ('palimpsesto-de-arquimedes', 'rare', 'libros', 'ana'),
  ('lilavati', 'rare', 'libros', 'num'),
  ('analyse-des-infiniment-petits', 'rare', 'libros', 'ana'),
  ('the-doctrine-of-chances', 'rare', 'libros', 'pro'),
  ('mecanique-analytique', 'rare', 'libros', 'apl'),
  ('cours-d-analyse', 'rare', 'libros', 'ana'),
  ('las-leyes-del-pensamiento', 'rare', 'libros', 'log'),
  ('was-sind-und-was-sollen-die-zahlen', 'rare', 'libros', 'log'),
  ('arithmetices-principia', 'rare', 'libros', 'log'),
  ('fundamentos-de-la-teoria-de-la-probabilidad', 'rare', 'libros', 'pro'),
  ('apologia-de-un-matematico', 'rare', 'libros', 'num'),
  ('que-son-las-matematicas', 'rare', 'libros', 'geo'),
  ('matematicas-concretas', 'rare', 'libros', 'com'),
  ('planilandia', 'rare', 'libros', 'geo'),
  ('alicia-en-el-pais-de-las-maravillas', 'rare', 'libros', 'log'),
  ('el-hombre-que-calculaba', 'rare', 'libros', 'num'),
  ('el-diablo-de-los-numeros', 'rare', 'libros', 'num'),
  ('summa-de-arithmetica', 'rare', 'libros', 'num'),
  ('de-divina-proportione', 'rare', 'libros', 'geo'),
  ('mirifici-logarithmorum-canonis-descriptio', 'rare', 'libros', 'ana'),
  ('dialogos-sobre-dos-nuevas-ciencias', 'rare', 'libros', 'apl'),
  ('horologium-oscillatorium', 'rare', 'libros', 'ana'),
  ('tratado-del-triangulo-aritmetico', 'rare', 'libros', 'com'),
  ('cartas-a-una-princesa-de-alemania', 'rare', 'libros', 'apl'),
  ('teoria-analitica-de-las-probabilidades', 'rare', 'libros', 'pro'),
  ('moderne-algebra', 'rare', 'libros', 'alg'),
  ('cibernetica', 'rare', 'libros', 'apl'),
  ('principles-of-mathematical-analysis', 'rare', 'libros', 'ana'),
  ('calculus-de-spivak', 'rare', 'libros', 'ana'),
  ('algebraic-topology-de-hatcher', 'rare', 'libros', 'top'),
  ('algebraic-geometry-de-hartshorne', 'rare', 'libros', 'geo'),
  ('categories-for-the-working-mathematician', 'rare', 'libros', 'alg'),
  ('introduction-to-algorithms', 'rare', 'libros', 'com'),
  ('pruebas-y-refutaciones', 'rare', 'libros', 'geo'),
  ('la-geometria-fractal-de-la-naturaleza', 'rare', 'libros', 'geo'),
  ('carta-de-galois-a-chevalier', 'rare', 'articulos', 'alg'),
  ('invariante-variationsprobleme', 'rare', 'articulos', 'apl'),
  ('sobre-grafos-aleatorios', 'rare', 'articulos', 'com'),
  ('a-symbolic-analysis-of-relay-and-switching-circuits', 'rare', 'articulos', 'log'),
  ('first-draft-of-a-report-on-the-edvac', 'rare', 'articulos', 'log'),
  ('equation-of-state-calculations-by-fast-computing-machines', 'rare', 'articulos', 'pro'),
  ('an-algorithm-for-the-machine-calculation-of-complex-fourier-series', 'rare', 'articulos', 'ana'),
  ('how-long-is-the-coast-of-britain', 'rare', 'articulos', 'geo'),
  ('simple-mathematical-models-with-very-complicated-dynamics', 'rare', 'articulos', 'din'),
  ('reducibility-among-combinatorial-problems', 'rare', 'articulos', 'log'),
  ('articulo-del-rsa', 'rare', 'articulos', 'num'),
  ('articulo-de-google', 'rare', 'articulos', 'apl'),
  ('articulo-de-la-retropropagacion', 'rare', 'articulos', 'apl'),
  ('every-planar-map-is-four-colorable', 'rare', 'articulos', 'com'),
  ('carta-de-russell-a-frege', 'rare', 'articulos', 'log'),
  ('ensayo-de-bayes', 'rare', 'articulos', 'pro'),
  ('diario-de-gauss', 'rare', 'articulos', 'num'),
  ('carta-de-goldbach-a-euler', 'rare', 'articulos', 'num'),
  ('go-to-statement-considered-harmful', 'rare', 'articulos', 'log'),
  ('the-chemical-basis-of-morphogenesis', 'rare', 'articulos', 'apl'),
  ('articulo-de-mcculloch-y-pitts', 'rare', 'articulos', 'log'),
  ('la-irrazonable-eficacia-de-las-matematicas', 'rare', 'articulos', 'apl'),
  ('articulo-de-bitcoin', 'rare', 'articulos', 'apl'),
  ('attention-is-all-you-need', 'rare', 'articulos', 'apl'),
  ('articulo-de-tohoku', 'rare', 'articulos', 'alg'),
  ('a-proof-of-the-kepler-conjecture', 'rare', 'articulos', 'geo'),
  ('formal-proof-the-four-color-theorem', 'rare', 'articulos', 'com'),
  ('articulo-de-cohen-sobre-el-continuo', 'rare', 'articulos', 'log'),
  ('eugenia-cheng', 'rare', 'divulgacion', 'alg'),
  ('simon-singh', 'rare', 'divulgacion', 'num'),
  ('julioprofe', 'rare', 'divulgacion', 'ana'),
  ('gaussianos', 'rare', 'divulgacion', 'num'),
  ('divulgamat', 'rare', 'divulgacion', 'num'),
  ('michael-penn', 'rare', 'divulgacion', 'num'),
  ('tadashi-tokieda', 'rare', 'divulgacion', 'geo'),
  ('marta-macho-stadler', 'rare', 'divulgacion', 'top'),
  ('pbs-infinite-series', 'rare', 'divulgacion', 'top'),
  ('blackpenredpen', 'rare', 'divulgacion', 'ana'),
  ('jordan-ellenberg', 'rare', 'divulgacion', 'geo'),
  ('keith-devlin', 'rare', 'divulgacion', 'log'),
  ('alex-bellos', 'rare', 'divulgacion', 'num'),
  ('aristoteles', 'common', 'matematicos', 'log'),
  ('platon', 'common', 'matematicos', 'geo'),
  ('democrito', 'common', 'matematicos', 'geo'),
  ('hiparco-de-nicea', 'common', 'matematicos', 'geo'),
  ('ahmes', 'common', 'matematicos', 'num'),
  ('teano', 'common', 'matematicos', 'num'),
  ('al-karaji', 'common', 'matematicos', 'alg'),
  ('thabit-ibn-qurra', 'common', 'matematicos', 'num'),
  ('al-biruni', 'common', 'matematicos', 'geo'),
  ('yang-hui', 'common', 'matematicos', 'com'),
  ('luca-pacioli', 'common', 'matematicos', 'alg'),
  ('johannes-muller-regiomontano', 'common', 'matematicos', 'geo'),
  ('robert-recorde', 'common', 'matematicos', 'alg'),
  ('ludovico-ferrari', 'common', 'matematicos', 'alg'),
  ('pedro-nunes', 'common', 'matematicos', 'geo'),
  ('thomas-harriot', 'common', 'matematicos', 'alg'),
  ('william-oughtred', 'common', 'matematicos', 'apl'),
  ('henry-briggs', 'common', 'matematicos', 'ana'),
  ('evangelista-torricelli', 'common', 'matematicos', 'geo'),
  ('gilles-de-roberval', 'common', 'matematicos', 'geo'),
  ('pierre-varignon', 'common', 'matematicos', 'geo'),
  ('michel-rolle', 'common', 'matematicos', 'alg'),
  ('giovanni-ceva', 'common', 'matematicos', 'geo'),
  ('roger-cotes', 'common', 'matematicos', 'ana'),
  ('james-stirling', 'common', 'matematicos', 'ana'),
  ('gabriel-cramer', 'common', 'matematicos', 'alg'),
  ('etienne-bezout', 'common', 'matematicos', 'alg'),
  ('christian-goldbach', 'common', 'matematicos', 'num'),
  ('alexis-clairaut', 'common', 'matematicos', 'ana'),
  ('johann-heinrich-lambert', 'common', 'matematicos', 'num'),
  ('alexandre-theophile-vandermonde', 'common', 'matematicos', 'alg'),
  ('caspar-wessel', 'common', 'matematicos', 'alg'),
  ('jean-robert-argand', 'common', 'matematicos', 'alg'),
  ('lorenzo-mascheroni', 'common', 'matematicos', 'geo'),
  ('mary-somerville', 'common', 'matematicos', 'apl'),
  ('friedrich-bessel', 'common', 'matematicos', 'ana'),
  ('claude-louis-navier', 'common', 'matematicos', 'apl'),
  ('jacques-binet', 'common', 'matematicos', 'num'),
  ('michel-chasles', 'common', 'matematicos', 'geo'),
  ('charles-francois-sturm', 'common', 'matematicos', 'ana'),
  ('augustus-de-morgan', 'common', 'matematicos', 'log'),
  ('pierre-francois-verhulst', 'common', 'matematicos', 'din'),
  ('johann-benedict-listing', 'common', 'matematicos', 'top'),
  ('eugene-catalan', 'common', 'matematicos', 'com'),
  ('ludwig-schlafli', 'common', 'matematicos', 'geo'),
  ('francis-galton', 'common', 'matematicos', 'pro'),
  ('enrico-betti', 'common', 'matematicos', 'top'),
  ('lewis-carroll', 'common', 'matematicos', 'log'),
  ('john-venn', 'common', 'matematicos', 'log'),
  ('ludwig-sylow', 'common', 'matematicos', 'alg'),
  ('ludwig-boltzmann', 'common', 'matematicos', 'pro'),
  ('thorvald-thiele', 'common', 'matematicos', 'pro'),
  ('gosta-mittag-leffler', 'common', 'matematicos', 'ana'),
  ('christine-ladd-franklin', 'common', 'matematicos', 'log'),
  ('oliver-heaviside', 'common', 'matematicos', 'apl'),
  ('emile-picard', 'common', 'matematicos', 'ana'),
  ('karl-pearson', 'common', 'matematicos', 'pro'),
  ('charlotte-angas-scott', 'common', 'matematicos', 'geo'),
  ('grace-chisholm-young', 'common', 'matematicos', 'ana'),
  ('axel-thue', 'common', 'matematicos', 'num'),
  ('helge-von-koch', 'common', 'matematicos', 'din'),
  ('philippa-fawcett', 'common', 'matematicos', 'apl'),
  ('thomas-bromwich', 'common', 'matematicos', 'ana'),
  ('issai-schur', 'common', 'matematicos', 'alg'),
  ('paul-levy', 'common', 'matematicos', 'pro'),
  ('hugo-steinhaus', 'common', 'matematicos', 'ana'),
  ('abraham-fraenkel', 'common', 'matematicos', 'log'),
  ('gaston-julia', 'common', 'matematicos', 'din'),
  ('solomon-lefschetz', 'common', 'matematicos', 'top'),
  ('heinz-hopf', 'common', 'matematicos', 'top'),
  ('raymond-smullyan', 'common', 'matematicos', 'log'),
  ('kazimierz-kuratowski', 'common', 'matematicos', 'com'),
  ('haskell-curry', 'common', 'matematicos', 'log'),
  ('paul-dirac', 'common', 'matematicos', 'apl'),
  ('grace-hopper', 'common', 'matematicos', 'apl'),
  ('harold-coxeter', 'common', 'matematicos', 'geo'),
  ('lothar-collatz', 'common', 'matematicos', 'apl'),
  ('pal-turan', 'common', 'matematicos', 'com'),
  ('edward-lorenz', 'common', 'matematicos', 'din'),
  ('martin-gardner', 'common', 'matematicos', 'com'),
  ('david-blackwell', 'common', 'matematicos', 'pro'),
  ('richard-hamming', 'common', 'matematicos', 'apl'),
  ('edsger-dijkstra', 'common', 'matematicos', 'apl'),
  ('ronald-graham', 'common', 'matematicos', 'com'),
  ('julio-rey-pastor', 'common', 'matematicos', 'geo'),
  ('luis-santalo', 'common', 'matematicos', 'geo'),
  ('miguel-de-guzman', 'common', 'matematicos', 'ana'),
  ('alicia-boole-stott', 'common', 'matematicos', 'geo'),
  ('joan-clarke', 'common', 'matematicos', 'com'),
  ('dorothy-vaughan', 'common', 'matematicos', 'apl'),
  ('manjul-bhargava', 'common', 'matematicos', 'num'),
  ('cedric-villani', 'common', 'matematicos', 'ana'),
  ('yitang-zhang', 'common', 'matematicos', 'num'),
  ('ben-green', 'common', 'matematicos', 'num'),
  ('peter-scholze', 'common', 'matematicos', 'geo'),
  ('june-huh', 'common', 'matematicos', 'com'),
  ('james-maynard', 'common', 'matematicos', 'num'),
  ('hugo-duminil-copin', 'common', 'matematicos', 'pro'),
  ('artur-avila', 'common', 'matematicos', 'din'),
  ('alessio-figalli', 'common', 'matematicos', 'ana'),
  ('caucher-birkar', 'common', 'matematicos', 'geo'),
  ('akshay-venkatesh', 'common', 'matematicos', 'num'),
  ('martin-hairer', 'common', 'matematicos', 'pro'),
  ('ingrid-daubechies', 'common', 'matematicos', 'apl'),
  ('yuri-matiyasevich', 'common', 'matematicos', 'log'),
  ('endre-szemeredi', 'common', 'matematicos', 'com'),
  ('laszlo-lovasz', 'common', 'matematicos', 'com'),
  ('pedro-sanchez-ciruelo', 'common', 'matematicos', 'alg'),
  ('pedro-puig-adam', 'common', 'matematicos', 'geo'),
  ('maria-josepa-wonenburger', 'common', 'matematicos', 'alg'),
  ('enrique-zuazua', 'common', 'matematicos', 'ana'),
  ('luis-caffarelli', 'common', 'matematicos', 'ana'),
  ('alberto-calderon', 'common', 'matematicos', 'ana'),
  ('cora-sadosky', 'common', 'matematicos', 'ana'),
  ('claire-voisin', 'common', 'matematicos', 'geo'),
  ('dusa-mcduff', 'common', 'matematicos', 'geo'),
  ('frances-kirwan', 'common', 'matematicos', 'geo'),
  ('nalini-anantharaman', 'common', 'matematicos', 'din'),
  ('sylvia-serfaty', 'common', 'matematicos', 'ana'),
  ('sun-yung-alice-chang', 'common', 'matematicos', 'geo'),
  ('marina-ratner', 'common', 'matematicos', 'din'),
  ('nina-uraltseva', 'common', 'matematicos', 'ana'),
  ('dorothy-wrinch', 'common', 'matematicos', 'apl'),
  ('hedy-lamarr', 'common', 'matematicos', 'apl'),
  ('mary-jackson', 'common', 'matematicos', 'apl'),
  ('annie-easley', 'common', 'matematicos', 'apl'),
  ('marjorie-rice', 'common', 'matematicos', 'geo'),
  ('maurits-cornelis-escher', 'common', 'matematicos', 'geo'),
  ('erno-rubik', 'common', 'matematicos', 'com'),
  ('sam-loyd', 'common', 'matematicos', 'com'),
  ('solomon-golomb', 'common', 'matematicos', 'com'),
  ('neil-sloane', 'common', 'matematicos', 'com'),
  ('simon-plouffe', 'common', 'matematicos', 'num'),
  ('dattathreya-ramchandra-kaprekar', 'common', 'matematicos', 'num'),
  ('shakuntala-devi', 'common', 'matematicos', 'num'),
  ('wang-zhenyi', 'common', 'matematicos', 'geo'),
  ('subbayya-sivasankaranarayana-pillai', 'common', 'matematicos', 'num'),
  ('calyampudi-radhakrishna-rao', 'common', 'matematicos', 'pro'),
  ('prasanta-chandra-mahalanobis', 'common', 'matematicos', 'pro'),
  ('hugo-hadwiger', 'common', 'matematicos', 'geo'),
  ('klaus-wagner', 'common', 'matematicos', 'com'),
  ('denes-konig', 'common', 'matematicos', 'com'),
  ('paul-halmos', 'common', 'matematicos', 'ana'),
  ('serge-lang', 'common', 'matematicos', 'num'),
  ('walter-rudin', 'common', 'matematicos', 'ana'),
  ('michael-spivak', 'common', 'matematicos', 'geo'),
  ('tom-apostol', 'common', 'matematicos', 'ana'),
  ('gilbert-strang', 'common', 'matematicos', 'alg'),
  ('grant-sanderson', 'common', 'matematicos', 'com'),
  ('eduardo-saenz-de-cabezon', 'common', 'matematicos', 'alg'),
  ('teorema-del-angulo-inscrito', 'common', 'teoremas', 'geo'),
  ('suma-de-los-angulos-de-un-triangulo', 'common', 'teoremas', 'geo'),
  ('teorema-del-seno', 'common', 'teoremas', 'geo'),
  ('teorema-del-coseno', 'common', 'teoremas', 'geo'),
  ('teorema-de-la-altura', 'common', 'teoremas', 'geo'),
  ('teorema-del-cateto', 'common', 'teoremas', 'geo'),
  ('formula-de-heron', 'common', 'teoremas', 'geo'),
  ('teorema-de-pick', 'common', 'teoremas', 'geo'),
  ('teorema-de-ceva', 'common', 'teoremas', 'geo'),
  ('teorema-de-menelao', 'common', 'teoremas', 'geo'),
  ('teorema-de-viviani', 'common', 'teoremas', 'geo'),
  ('teorema-de-varignon', 'common', 'teoremas', 'geo'),
  ('teorema-de-napoleon', 'common', 'teoremas', 'geo'),
  ('recta-de-euler', 'common', 'teoremas', 'geo'),
  ('circunferencia-de-los-nueve-puntos', 'common', 'teoremas', 'geo'),
  ('teorema-de-la-bisectriz', 'common', 'teoremas', 'geo'),
  ('teorema-de-las-cuerdas', 'common', 'teoremas', 'geo'),
  ('teorema-del-resto', 'common', 'teoremas', 'alg'),
  ('regla-de-ruffini', 'common', 'teoremas', 'alg'),
  ('formula-cuadratica', 'common', 'teoremas', 'alg'),
  ('formulas-de-cardano-vieta', 'common', 'teoremas', 'alg'),
  ('regla-de-cramer', 'common', 'teoremas', 'alg'),
  ('teorema-de-las-raices-racionales', 'common', 'teoremas', 'alg'),
  ('identidades-notables', 'common', 'teoremas', 'alg'),
  ('algoritmo-de-euclides', 'common', 'teoremas', 'num'),
  ('lema-de-euclides', 'common', 'teoremas', 'num'),
  ('criba-de-eratostenes', 'common', 'teoremas', 'num'),
  ('suma-de-gauss', 'common', 'teoremas', 'num'),
  ('suma-de-una-serie-geometrica', 'common', 'teoremas', 'ana'),
  ('divergencia-de-la-serie-armonica', 'common', 'teoremas', 'ana'),
  ('regla-de-la-cadena', 'common', 'teoremas', 'ana'),
  ('regla-del-producto', 'common', 'teoremas', 'ana'),
  ('integracion-por-partes', 'common', 'teoremas', 'ana'),
  ('teorema-del-emparedado', 'common', 'teoremas', 'ana'),
  ('principio-del-palomar', 'common', 'teoremas', 'com'),
  ('principio-de-inclusion-exclusion', 'common', 'teoremas', 'com'),
  ('identidad-de-pascal', 'common', 'teoremas', 'com'),
  ('lema-del-apreton-de-manos', 'common', 'teoremas', 'com'),
  ('formula-de-cayley-para-arboles', 'common', 'teoremas', 'com'),
  ('leyes-de-de-morgan', 'common', 'teoremas', 'log'),
  ('modus-ponens', 'common', 'teoremas', 'log'),
  ('principio-de-induccion', 'common', 'teoremas', 'log'),
  ('teorema-de-la-probabilidad-total', 'common', 'teoremas', 'pro'),
  ('paradoja-del-cumpleanos', 'common', 'teoremas', 'pro'),
  ('problema-de-monty-hall', 'common', 'teoremas', 'pro'),
  ('desigualdad-aritmetico-geometrica', 'common', 'teoremas', 'ana'),
  ('desigualdad-de-bernoulli', 'common', 'teoremas', 'ana'),
  ('suma-de-los-primeros-impares', 'common', 'teoremas', 'num'),
  ('teorema-de-nicomaco', 'common', 'teoremas', 'num'),
  ('formula-de-binet', 'common', 'teoremas', 'num'),
  ('criterio-del-cociente', 'common', 'teoremas', 'ana'),
  ('criterio-de-la-raiz', 'common', 'teoremas', 'ana'),
  ('criterio-integral', 'common', 'teoremas', 'ana'),
  ('criterio-de-leibniz', 'common', 'teoremas', 'ana'),
  ('criterio-de-comparacion', 'common', 'teoremas', 'ana'),
  ('serie-de-leibniz-para-pi', 'common', 'teoremas', 'ana'),
  ('producto-de-wallis', 'common', 'teoremas', 'ana'),
  ('integral-de-gauss', 'common', 'teoremas', 'ana'),
  ('series-de-maclaurin', 'common', 'teoremas', 'ana'),
  ('regla-del-cociente', 'common', 'teoremas', 'ana'),
  ('teorema-de-schwarz', 'common', 'teoremas', 'ana'),
  ('teorema-de-la-convergencia-monotona-de-sucesiones', 'common', 'teoremas', 'ana'),
  ('propiedad-arquimediana', 'common', 'teoremas', 'ana'),
  ('teorema-de-los-intervalos-encajados', 'common', 'teoremas', 'ana'),
  ('densidad-de-los-racionales', 'common', 'teoremas', 'ana'),
  ('identidad-trigonometrica-fundamental', 'common', 'teoremas', 'geo'),
  ('formula-del-angulo-suma', 'common', 'teoremas', 'geo'),
  ('formula-del-angulo-doble', 'common', 'teoremas', 'geo'),
  ('formulas-de-prostaferesis', 'common', 'teoremas', 'geo'),
  ('distancia-entre-dos-puntos', 'common', 'teoremas', 'geo'),
  ('teorema-de-tales-de-la-semicircunferencia', 'common', 'teoremas', 'geo'),
  ('formula-de-brahmagupta', 'common', 'teoremas', 'geo'),
  ('teorema-de-los-angulos-opuestos', 'common', 'teoremas', 'geo'),
  ('suma-de-angulos-de-un-poligono', 'common', 'teoremas', 'geo'),
  ('teorema-de-la-galeria-de-arte', 'common', 'teoremas', 'geo'),
  ('diagonales-de-un-poligono', 'common', 'teoremas', 'geo'),
  ('suma-de-los-primeros-cuadrados', 'common', 'teoremas', 'num'),
  ('criterio-de-divisibilidad-por-3-y-9', 'common', 'teoremas', 'num'),
  ('criterio-de-divisibilidad-por-11', 'common', 'teoremas', 'num'),
  ('identidad-de-brahmagupta', 'common', 'teoremas', 'num'),
  ('identidad-de-sophie-germain', 'common', 'teoremas', 'num'),
  ('identidad-de-cassini', 'common', 'teoremas', 'num'),
  ('regla-del-paralelogramo', 'common', 'teoremas', 'alg'),
  ('desarrollo-de-laplace', 'common', 'teoremas', 'alg'),
  ('regla-de-sarrus', 'common', 'teoremas', 'alg'),
  ('determinante-de-un-producto', 'common', 'teoremas', 'alg'),
  ('completar-el-cuadrado', 'common', 'teoremas', 'alg'),
  ('suma-de-los-binomios', 'common', 'teoremas', 'com'),
  ('principio-de-multiplicacion', 'common', 'teoremas', 'com'),
  ('teorema-de-los-amigos-y-los-extranos', 'common', 'teoremas', 'com'),
  ('distributividad-de-conjuntos', 'common', 'teoremas', 'log'),
  ('ley-del-tercio-excluso', 'common', 'teoremas', 'log'),
  ('principio-de-explosion', 'common', 'teoremas', 'log'),
  ('buen-orden-de-los-naturales', 'common', 'teoremas', 'log'),
  ('linealidad-de-la-esperanza', 'common', 'teoremas', 'pro'),
  ('regla-empirica', 'common', 'teoremas', 'pro'),
  ('problema-del-coleccionista-de-cupones', 'common', 'teoremas', 'pro'),
  ('numero-natural', 'common', 'definiciones', 'num'),
  ('numero-entero', 'common', 'definiciones', 'num'),
  ('numero-racional', 'common', 'definiciones', 'num'),
  ('numero-real', 'common', 'definiciones', 'num'),
  ('numero-irracional', 'common', 'definiciones', 'num'),
  ('numero-par-e-impar', 'common', 'definiciones', 'num'),
  ('numero-compuesto', 'common', 'definiciones', 'num'),
  ('numero-perfecto', 'common', 'definiciones', 'num'),
  ('numeros-amigos', 'common', 'definiciones', 'num'),
  ('numeros-triangulares', 'common', 'definiciones', 'num'),
  ('sucesion-de-fibonacci', 'common', 'definiciones', 'num'),
  ('primos-de-mersenne', 'common', 'definiciones', 'num'),
  ('numero-de-fermat', 'common', 'definiciones', 'num'),
  ('maximo-comun-divisor', 'common', 'definiciones', 'num'),
  ('minimo-comun-multiplo', 'common', 'definiciones', 'num'),
  ('numeros-de-bernoulli', 'common', 'definiciones', 'num'),
  ('numero-de-hardy-ramanujan', 'common', 'definiciones', 'num'),
  ('fraccion', 'common', 'definiciones', 'num'),
  ('porcentaje', 'common', 'definiciones', 'num'),
  ('valor-absoluto', 'common', 'definiciones', 'num'),
  ('factorial', 'common', 'definiciones', 'com'),
  ('permutacion', 'common', 'definiciones', 'com'),
  ('combinacion', 'common', 'definiciones', 'com'),
  ('triangulo-de-pascal', 'common', 'definiciones', 'com'),
  ('arbol', 'common', 'definiciones', 'com'),
  ('cuadrado-magico', 'common', 'definiciones', 'com'),
  ('cuadrado-latino', 'common', 'definiciones', 'com'),
  ('camino-hamiltoniano', 'common', 'definiciones', 'com'),
  ('camino-euleriano', 'common', 'definiciones', 'com'),
  ('punto', 'common', 'definiciones', 'geo'),
  ('recta', 'common', 'definiciones', 'geo'),
  ('angulo', 'common', 'definiciones', 'geo'),
  ('radian', 'common', 'definiciones', 'geo'),
  ('circunferencia', 'common', 'definiciones', 'geo'),
  ('area-del-circulo', 'common', 'definiciones', 'geo'),
  ('elipse', 'common', 'definiciones', 'geo'),
  ('parabola', 'common', 'definiciones', 'geo'),
  ('hiperbola', 'common', 'definiciones', 'geo'),
  ('triangulo-equilatero', 'common', 'definiciones', 'geo'),
  ('hexagono-regular', 'common', 'definiciones', 'geo'),
  ('solidos-platonicos', 'common', 'definiciones', 'geo'),
  ('cubo', 'common', 'definiciones', 'geo'),
  ('esfera', 'common', 'definiciones', 'geo'),
  ('cono', 'common', 'definiciones', 'geo'),
  ('cilindro', 'common', 'definiciones', 'geo'),
  ('piramide', 'common', 'definiciones', 'geo'),
  ('teselacion', 'common', 'definiciones', 'geo'),
  ('simetria', 'common', 'definiciones', 'geo'),
  ('homotecia', 'common', 'definiciones', 'geo'),
  ('vector', 'common', 'definiciones', 'geo'),
  ('producto-escalar', 'common', 'definiciones', 'geo'),
  ('producto-vectorial', 'common', 'definiciones', 'geo'),
  ('coordenadas-cartesianas', 'common', 'definiciones', 'geo'),
  ('coordenadas-polares', 'common', 'definiciones', 'geo'),
  ('seno', 'common', 'definiciones', 'geo'),
  ('coseno', 'common', 'definiciones', 'geo'),
  ('tangente', 'common', 'definiciones', 'geo'),
  ('espiral-de-arquimedes', 'common', 'definiciones', 'geo'),
  ('espiral-logaritmica', 'common', 'definiciones', 'geo'),
  ('cicloide', 'common', 'definiciones', 'geo'),
  ('cardioide', 'common', 'definiciones', 'geo'),
  ('catenaria', 'common', 'definiciones', 'geo'),
  ('baricentro', 'common', 'definiciones', 'geo'),
  ('funcion', 'common', 'definiciones', 'ana'),
  ('funcion-inyectiva', 'common', 'definiciones', 'ana'),
  ('funcion-sobreyectiva', 'common', 'definiciones', 'ana'),
  ('funcion-exponencial', 'common', 'definiciones', 'ana'),
  ('logaritmo', 'common', 'definiciones', 'ana'),
  ('sucesion', 'common', 'definiciones', 'ana'),
  ('progresion-aritmetica', 'common', 'definiciones', 'ana'),
  ('progresion-geometrica', 'common', 'definiciones', 'ana'),
  ('asintota', 'common', 'definiciones', 'ana'),
  ('funcion-convexa', 'common', 'definiciones', 'ana'),
  ('punto-de-inflexion', 'common', 'definiciones', 'ana'),
  ('funciones-hiperbolicas', 'common', 'definiciones', 'ana'),
  ('polinomio', 'common', 'definiciones', 'alg'),
  ('ecuacion', 'common', 'definiciones', 'alg'),
  ('matriz', 'common', 'definiciones', 'alg'),
  ('matriz-identidad', 'common', 'definiciones', 'alg'),
  ('matriz-inversa', 'common', 'definiciones', 'alg'),
  ('traza', 'common', 'definiciones', 'alg'),
  ('propiedad-conmutativa', 'common', 'definiciones', 'alg'),
  ('propiedad-asociativa', 'common', 'definiciones', 'alg'),
  ('propiedad-distributiva', 'common', 'definiciones', 'alg'),
  ('discriminante', 'common', 'definiciones', 'alg'),
  ('conjunto', 'common', 'definiciones', 'log'),
  ('conjunto-vacio', 'common', 'definiciones', 'log'),
  ('union-e-interseccion', 'common', 'definiciones', 'log'),
  ('conjunto-potencia', 'common', 'definiciones', 'log'),
  ('producto-cartesiano', 'common', 'definiciones', 'log'),
  ('diagrama-de-venn', 'common', 'definiciones', 'log'),
  ('tabla-de-verdad', 'common', 'definiciones', 'log'),
  ('cuantificadores', 'common', 'definiciones', 'log'),
  ('reduccion-al-absurdo', 'common', 'definiciones', 'log'),
  ('relacion-de-equivalencia', 'common', 'definiciones', 'log'),
  ('algebra-de-boole', 'common', 'definiciones', 'log'),
  ('probabilidad', 'common', 'definiciones', 'pro'),
  ('esperanza-matematica', 'common', 'definiciones', 'pro'),
  ('varianza', 'common', 'definiciones', 'pro'),
  ('desviacion-tipica', 'common', 'definiciones', 'pro'),
  ('distribucion-binomial', 'common', 'definiciones', 'pro'),
  ('distribucion-uniforme', 'common', 'definiciones', 'pro'),
  ('independencia-de-sucesos', 'common', 'definiciones', 'pro'),
  ('correlacion', 'common', 'definiciones', 'pro'),
  ('media-mediana-y-moda', 'common', 'definiciones', 'pro'),
  ('minimos-cuadrados', 'common', 'definiciones', 'apl'),
  ('interpolacion-de-lagrange', 'common', 'definiciones', 'apl'),
  ('eliminacion-de-gauss', 'common', 'definiciones', 'apl'),
  ('metodo-de-biseccion', 'common', 'definiciones', 'apl'),
  ('metodo-de-euler-explicito', 'common', 'definiciones', 'apl'),
  ('sistema-binario', 'common', 'definiciones', 'apl'),
  ('algoritmo', 'common', 'definiciones', 'apl'),
  ('notacion-o-grande', 'common', 'definiciones', 'apl'),
  ('interes-compuesto', 'common', 'definiciones', 'apl'),
  ('automata-celular', 'common', 'definiciones', 'din'),
  ('juego-de-la-vida', 'common', 'definiciones', 'din'),
  ('punto-fijo', 'common', 'definiciones', 'din'),
  ('pendulo-doble', 'common', 'definiciones', 'din'),
  ('supremo', 'common', 'definiciones', 'ana'),
  ('infimo', 'common', 'definiciones', 'ana'),
  ('maximo-y-minimo', 'common', 'definiciones', 'ana'),
  ('convergencia-puntual', 'common', 'definiciones', 'ana'),
  ('convergencia-absoluta', 'common', 'definiciones', 'ana'),
  ('radio-de-convergencia', 'common', 'definiciones', 'ana'),
  ('serie-numerica', 'common', 'definiciones', 'ana'),
  ('subsucesion', 'common', 'definiciones', 'ana'),
  ('derivada-parcial', 'common', 'definiciones', 'ana'),
  ('derivada-direccional', 'common', 'definiciones', 'ana'),
  ('primitiva', 'common', 'definiciones', 'ana'),
  ('integral-impropia', 'common', 'definiciones', 'ana'),
  ('integral-doble', 'common', 'definiciones', 'ana'),
  ('integral-de-linea', 'common', 'definiciones', 'ana'),
  ('cambio-de-variable', 'common', 'definiciones', 'ana'),
  ('campo-vectorial', 'common', 'definiciones', 'ana'),
  ('campo-conservativo', 'common', 'definiciones', 'ana'),
  ('punto-critico', 'common', 'definiciones', 'ana'),
  ('punto-de-silla', 'common', 'definiciones', 'ana'),
  ('funcion-de-dirichlet', 'common', 'definiciones', 'ana'),
  ('funcion-de-thomae', 'common', 'definiciones', 'ana'),
  ('funcion-escalon-de-heaviside', 'common', 'definiciones', 'ana'),
  ('funcion-periodica', 'common', 'definiciones', 'ana'),
  ('funcion-par-e-impar', 'common', 'definiciones', 'ana'),
  ('funcion-biyectiva', 'common', 'definiciones', 'ana'),
  ('funcion-inversa', 'common', 'definiciones', 'ana'),
  ('composicion-de-funciones', 'common', 'definiciones', 'ana'),
  ('parte-entera', 'common', 'definiciones', 'ana'),
  ('funcion-suave', 'common', 'definiciones', 'ana'),
  ('funcion-error', 'common', 'definiciones', 'ana'),
  ('conjugado-complejo', 'common', 'definiciones', 'alg'),
  ('modulo-de-un-numero-complejo', 'common', 'definiciones', 'alg'),
  ('forma-polar', 'common', 'definiciones', 'alg'),
  ('raices-de-la-unidad', 'common', 'definiciones', 'alg'),
  ('acotacion-del-modulo', 'common', 'definiciones', 'ana'),
  ('funcion-entera', 'common', 'definiciones', 'ana'),
  ('polo', 'common', 'definiciones', 'ana'),
  ('base', 'common', 'definiciones', 'alg'),
  ('dimension', 'common', 'definiciones', 'alg'),
  ('subespacio-vectorial', 'common', 'definiciones', 'alg'),
  ('independencia-lineal', 'common', 'definiciones', 'alg'),
  ('combinacion-lineal', 'common', 'definiciones', 'alg'),
  ('aplicacion-lineal', 'common', 'definiciones', 'alg'),
  ('nucleo-de-una-aplicacion-lineal', 'common', 'definiciones', 'alg'),
  ('rango-de-una-matriz', 'common', 'definiciones', 'alg'),
  ('matriz-de-cambio-de-base', 'common', 'definiciones', 'alg'),
  ('matriz-traspuesta', 'common', 'definiciones', 'alg'),
  ('matriz-simetrica', 'common', 'definiciones', 'alg'),
  ('matriz-ortogonal', 'common', 'definiciones', 'alg'),
  ('matriz-hermitica', 'common', 'definiciones', 'alg'),
  ('matriz-triangular', 'common', 'definiciones', 'alg'),
  ('matriz-diagonalizable', 'common', 'definiciones', 'alg'),
  ('producto-de-matrices', 'common', 'definiciones', 'alg'),
  ('polinomio-caracteristico', 'common', 'definiciones', 'alg'),
  ('polinomio-minimo', 'common', 'definiciones', 'alg'),
  ('matriz-de-vandermonde', 'common', 'definiciones', 'alg'),
  ('matriz-nilpotente', 'common', 'definiciones', 'alg'),
  ('sistema-de-ecuaciones-lineales', 'common', 'definiciones', 'alg'),
  ('ortogonalidad', 'common', 'definiciones', 'alg'),
  ('espacio-afin', 'common', 'definiciones', 'geo'),
  ('espacio-cociente', 'common', 'definiciones', 'alg'),
  ('suma-directa', 'common', 'definiciones', 'alg'),
  ('subgrupo', 'common', 'definiciones', 'alg'),
  ('grupo-abeliano', 'common', 'definiciones', 'alg'),
  ('grupo-de-klein', 'common', 'definiciones', 'alg'),
  ('orden-de-un-elemento', 'common', 'definiciones', 'alg'),
  ('clase-lateral', 'common', 'definiciones', 'alg'),
  ('centro-de-un-grupo', 'common', 'definiciones', 'alg'),
  ('conmutador', 'common', 'definiciones', 'alg'),
  ('isomorfismo', 'common', 'definiciones', 'alg'),
  ('caracteristica-de-un-anillo', 'common', 'definiciones', 'alg'),
  ('divisor-de-cero', 'common', 'definiciones', 'alg'),
  ('elemento-invertible', 'common', 'definiciones', 'alg'),
  ('anillo-de-polinomios', 'common', 'definiciones', 'alg'),
  ('monoide', 'common', 'definiciones', 'alg'),
  ('elemento-neutro', 'common', 'definiciones', 'alg'),
  ('reticulo', 'common', 'definiciones', 'log'),
  ('divisibilidad', 'common', 'definiciones', 'num'),
  ('division-euclidea', 'common', 'definiciones', 'num'),
  ('numeros-coprimos', 'common', 'definiciones', 'num'),
  ('inverso-modular', 'common', 'definiciones', 'num'),
  ('primos-gemelos', 'common', 'definiciones', 'num'),
  ('primo-de-sophie-germain', 'common', 'definiciones', 'num'),
  ('ternas-pitagoricas', 'common', 'definiciones', 'num'),
  ('numeros-de-lucas', 'common', 'definiciones', 'num'),
  ('numeros-poligonales', 'common', 'definiciones', 'num'),
  ('cuadrado-perfecto', 'common', 'definiciones', 'num'),
  ('numero-abundante', 'common', 'definiciones', 'num'),
  ('numero-capicua', 'common', 'definiciones', 'num'),
  ('decimal-periodico', 'common', 'definiciones', 'num'),
  ('0-999', 'common', 'definiciones', 'num'),
  ('raiz-cuadrada', 'common', 'definiciones', 'num'),
  ('potencia', 'common', 'definiciones', 'num'),
  ('proporcion', 'common', 'definiciones', 'num'),
  ('notacion-cientifica', 'common', 'definiciones', 'num'),
  ('gugol', 'common', 'definiciones', 'num'),
  ('infinitesimo', 'common', 'definiciones', 'ana'),
  ('media-aritmetica-geometrica-y-armonica', 'common', 'definiciones', 'num'),
  ('triangulo-rectangulo', 'common', 'definiciones', 'geo'),
  ('triangulo-isosceles', 'common', 'definiciones', 'geo'),
  ('cuadrado', 'common', 'definiciones', 'geo'),
  ('paralelogramo', 'common', 'definiciones', 'geo'),
  ('rombo', 'common', 'definiciones', 'geo'),
  ('trapecio', 'common', 'definiciones', 'geo'),
  ('poligono-regular', 'common', 'definiciones', 'geo'),
  ('pentagono-regular', 'common', 'definiciones', 'geo'),
  ('heptadecagono', 'common', 'definiciones', 'geo'),
  ('mediatriz', 'common', 'definiciones', 'geo'),
  ('circuncentro', 'common', 'definiciones', 'geo'),
  ('incentro', 'common', 'definiciones', 'geo'),
  ('ortocentro', 'common', 'definiciones', 'geo'),
  ('semejanza-de-triangulos', 'common', 'definiciones', 'geo'),
  ('rectas-paralelas', 'common', 'definiciones', 'geo'),
  ('quinto-postulado-de-euclides', 'common', 'definiciones', 'geo'),
  ('prisma', 'common', 'definiciones', 'geo'),
  ('tetraedro-regular', 'common', 'definiciones', 'geo'),
  ('octaedro-regular', 'common', 'definiciones', 'geo'),
  ('dodecaedro-regular', 'common', 'definiciones', 'geo'),
  ('icosaedro-regular', 'common', 'definiciones', 'geo'),
  ('solidos-arquimedianos', 'common', 'definiciones', 'geo'),
  ('icosaedro-truncado', 'common', 'definiciones', 'geo'),
  ('poligono-estrellado', 'common', 'definiciones', 'geo'),
  ('conica', 'common', 'definiciones', 'geo'),
  ('excentricidad', 'common', 'definiciones', 'geo'),
  ('elipsoide', 'common', 'definiciones', 'geo'),
  ('paraboloide', 'common', 'definiciones', 'geo'),
  ('hiperboloide', 'common', 'definiciones', 'geo'),
  ('lemniscata', 'common', 'definiciones', 'geo'),
  ('astroide', 'common', 'definiciones', 'geo'),
  ('curva-de-agnesi', 'common', 'definiciones', 'geo'),
  ('folium-de-descartes', 'common', 'definiciones', 'geo'),
  ('clotoide', 'common', 'definiciones', 'geo'),
  ('tractriz', 'common', 'definiciones', 'geo'),
  ('helice', 'common', 'definiciones', 'geo'),
  ('longitud-de-arco', 'common', 'definiciones', 'geo'),
  ('circunferencia-osculatriz', 'common', 'definiciones', 'geo'),
  ('evoluta', 'common', 'definiciones', 'geo'),
  ('isometria', 'common', 'definiciones', 'geo'),
  ('rotacion', 'common', 'definiciones', 'geo'),
  ('reflexion', 'common', 'definiciones', 'geo'),
  ('conjunto-convexo', 'common', 'definiciones', 'geo'),
  ('envolvente-convexa', 'common', 'definiciones', 'geo'),
  ('triangulo-de-reuleaux', 'common', 'definiciones', 'geo'),
  ('coordenadas-esfericas', 'common', 'definiciones', 'geo'),
  ('coordenadas-homogeneas', 'common', 'definiciones', 'geo'),
  ('coordenadas-baricentricas', 'common', 'definiciones', 'geo'),
  ('loxodromica', 'common', 'definiciones', 'geo'),
  ('proyeccion-de-mercator', 'common', 'definiciones', 'geo'),
  ('conexion', 'common', 'definiciones', 'top'),
  ('conexion-por-caminos', 'common', 'definiciones', 'top'),
  ('conjunto-abierto', 'common', 'definiciones', 'top'),
  ('conjunto-cerrado', 'common', 'definiciones', 'top'),
  ('frontera', 'common', 'definiciones', 'top'),
  ('punto-de-acumulacion', 'common', 'definiciones', 'top'),
  ('topologia-discreta', 'common', 'definiciones', 'top'),
  ('simplice', 'common', 'definiciones', 'top'),
  ('espacio-contractil', 'common', 'definiciones', 'top'),
  ('nudo-trebol', 'common', 'definiciones', 'top'),
  ('enlace-de-hopf', 'common', 'definiciones', 'top'),
  ('bola-y-esfera', 'common', 'definiciones', 'top'),
  ('grafo-completo', 'common', 'definiciones', 'com'),
  ('grafo-bipartito', 'common', 'definiciones', 'com'),
  ('grafo-dirigido', 'common', 'definiciones', 'com'),
  ('matriz-de-adyacencia', 'common', 'definiciones', 'com'),
  ('arbol-generador', 'common', 'definiciones', 'com'),
  ('grafo-dual', 'common', 'definiciones', 'com'),
  ('numero-de-erdos', 'common', 'definiciones', 'com'),
  ('desarreglo', 'common', 'definiciones', 'com'),
  ('coeficiente-multinomial', 'common', 'definiciones', 'com'),
  ('combinaciones-con-repeticion', 'common', 'definiciones', 'com'),
  ('torres-de-hanoi', 'common', 'definiciones', 'com'),
  ('relacion-de-recurrencia', 'common', 'definiciones', 'com'),
  ('poliomino', 'common', 'definiciones', 'com'),
  ('problema-de-las-ocho-reinas', 'common', 'definiciones', 'com'),
  ('recorrido-del-caballo', 'common', 'definiciones', 'com'),
  ('cubo-de-rubik', 'common', 'definiciones', 'com'),
  ('sudoku', 'common', 'definiciones', 'com'),
  ('distancia-de-hamming', 'common', 'definiciones', 'com'),
  ('espacio-muestral', 'common', 'definiciones', 'pro'),
  ('variable-aleatoria', 'common', 'definiciones', 'pro'),
  ('funcion-de-distribucion', 'common', 'definiciones', 'pro'),
  ('funcion-de-densidad', 'common', 'definiciones', 'pro'),
  ('probabilidad-condicionada', 'common', 'definiciones', 'pro'),
  ('covarianza', 'common', 'definiciones', 'pro'),
  ('distribucion-de-bernoulli', 'common', 'definiciones', 'pro'),
  ('distribucion-geometrica', 'common', 'definiciones', 'pro'),
  ('distribucion-exponencial', 'common', 'definiciones', 'pro'),
  ('distribucion-hipergeometrica', 'common', 'definiciones', 'pro'),
  ('distribucion-gamma', 'common', 'definiciones', 'pro'),
  ('distribucion-beta', 'common', 'definiciones', 'pro'),
  ('estimador-insesgado', 'common', 'definiciones', 'pro'),
  ('cuasivarianza-muestral', 'common', 'definiciones', 'pro'),
  ('errores-de-tipo-i-y-ii', 'common', 'definiciones', 'pro'),
  ('cuartiles', 'common', 'definiciones', 'pro'),
  ('histograma', 'common', 'definiciones', 'pro'),
  ('tipificacion', 'common', 'definiciones', 'pro'),
  ('ruina-del-jugador', 'common', 'definiciones', 'pro'),
  ('subconjunto', 'common', 'definiciones', 'log'),
  ('complementario', 'common', 'definiciones', 'log'),
  ('implicacion', 'common', 'definiciones', 'log'),
  ('contrarreciproco', 'common', 'definiciones', 'log'),
  ('tautologia', 'common', 'definiciones', 'log'),
  ('axioma', 'common', 'definiciones', 'log'),
  ('demostracion', 'common', 'definiciones', 'log'),
  ('contraejemplo', 'common', 'definiciones', 'log'),
  ('relacion-de-orden', 'common', 'definiciones', 'log'),
  ('conjunto-cociente', 'common', 'definiciones', 'log'),
  ('particion-de-un-conjunto', 'common', 'definiciones', 'log'),
  ('aleph-cero', 'common', 'definiciones', 'log'),
  ('problema-de-valor-inicial', 'common', 'definiciones', 'ana'),
  ('ecuacion-de-variables-separables', 'common', 'definiciones', 'ana'),
  ('factor-integrante', 'common', 'definiciones', 'ana'),
  ('wronskiano', 'common', 'definiciones', 'ana'),
  ('problema-de-contorno', 'common', 'definiciones', 'ana'),
  ('oscilador-armonico', 'common', 'definiciones', 'din'),
  ('pendulo-simple', 'common', 'definiciones', 'din'),
  ('curva-logistica', 'common', 'definiciones', 'din'),
  ('orbita', 'common', 'definiciones', 'din'),
  ('atractor', 'common', 'definiciones', 'din'),
  ('efecto-mariposa', 'common', 'definiciones', 'din'),
  ('regla-del-trapecio', 'common', 'definiciones', 'apl'),
  ('metodo-de-la-secante', 'common', 'definiciones', 'apl'),
  ('iteracion-de-punto-fijo', 'common', 'definiciones', 'apl'),
  ('metodo-de-jacobi', 'common', 'definiciones', 'apl'),
  ('metodo-de-las-potencias', 'common', 'definiciones', 'apl'),
  ('error-absoluto-y-relativo', 'common', 'definiciones', 'apl'),
  ('analisis-dimensional', 'common', 'definiciones', 'apl'),
  ('funcion-hash', 'common', 'definiciones', 'apl'),
  ('cuboide-de-euler-perfecto', 'common', 'conjeturas', 'num'),
  ('problema-de-los-numeros-de-lychrel', 'common', 'conjeturas', 'num'),
  ('paradoja-del-nino-o-la-nina', 'common', 'paradojas', 'pro'),
  ('falacia-del-jugador', 'common', 'paradojas', 'pro'),
  ('paradoja-de-la-amistad', 'common', 'paradojas', 'com'),
  ('paradoja-de-lindley', 'common', 'paradojas', 'pro'),
  ('paradoja-del-cocodrilo', 'common', 'paradojas', 'log'),
  ('paradoja-del-abogado', 'common', 'paradojas', 'log'),
  ('paradoja-del-prefacio', 'common', 'paradojas', 'log'),
  ('paradoja-de-la-loteria', 'common', 'paradojas', 'pro'),
  ('fenomeno-de-will-rogers', 'common', 'paradojas', 'pro'),
  ('paradoja-de-la-inspeccion', 'common', 'paradojas', 'pro'),
  ('paradoja-de-hausdorff', 'common', 'paradojas', 'geo'),
  ('paradoja-de-pasadena', 'common', 'paradojas', 'pro'),
  ('tarea-de-seleccion-de-wason', 'common', 'paradojas', 'log'),
  ('caja-de-bertrand', 'common', 'paradojas', 'pro'),
  ('paradoja-de-la-tarjeta-de-jourdain', 'common', 'paradojas', 'log'),
  ('paradoja-de-tristram-shandy', 'common', 'paradojas', 'log'),
  ('problema-de-tammes', 'common', 'acertijos', 'geo'),
  ('problema-de-znam', 'common', 'acertijos', 'num'),
  ('problema-de-los-cuatro-cuatros', 'common', 'acertijos', 'num'),
  ('problema-de-lucas', 'common', 'acertijos', 'com'),
  ('problema-de-la-cabra-que-pasta', 'common', 'acertijos', 'geo'),
  ('problema-de-langford', 'common', 'acertijos', 'com'),
  ('problema-de-langley', 'common', 'acertijos', 'geo'),
  ('problema-de-las-cerillas-de-banach', 'common', 'acertijos', 'pro'),
  ('siete-barajadas', 'common', 'acertijos', 'pro'),
  ('barajado-perfecto', 'common', 'acertijos', 'com'),
  ('problema-del-lobo-la-cabra-y-la-col', 'common', 'acertijos', 'log'),
  ('problema-de-los-misioneros-y-canibales', 'common', 'acertijos', 'log'),
  ('problema-del-puente-y-la-linterna', 'common', 'acertijos', 'com'),
  ('problema-de-las-jarras-de-agua', 'common', 'acertijos', 'num'),
  ('problema-de-los-sombreros', 'common', 'acertijos', 'log'),
  ('problema-de-los-piratas', 'common', 'acertijos', 'apl'),
  ('problema-de-los-tres-prisioneros', 'common', 'acertijos', 'pro'),
  ('granos-de-trigo-en-el-tablero', 'common', 'acertijos', 'num'),
  ('cuerda-alrededor-de-la-tierra', 'common', 'acertijos', 'geo'),
  ('cuadrado-magico-de-durero', 'common', 'acertijos', 'num'),
  ('cuadrado-magico-de-la-sagrada-familia', 'common', 'acertijos', 'num'),
  ('tangram', 'common', 'acertijos', 'geo'),
  ('problema-de-la-mosca-y-los-trenes', 'common', 'acertijos', 'ana'),
  ('magma', 'common', 'software', 'alg'),
  ('macaulay2', 'common', 'software', 'alg'),
  ('maxima', 'common', 'software', 'apl'),
  ('octave', 'common', 'software', 'apl'),
  ('julia', 'common', 'software', 'apl'),
  ('sympy', 'common', 'software', 'alg'),
  ('jupyter', 'common', 'software', 'apl'),
  ('derive', 'common', 'software', 'apl'),
  ('cabri-geometre', 'common', 'software', 'geo'),
  ('scratch', 'common', 'software', 'log'),
  ('excel', 'common', 'software', 'apl'),
  ('manim', 'common', 'software', 'ana'),
  ('katex', 'common', 'software', 'apl'),
  ('mathjax', 'common', 'software', 'apl'),
  ('overleaf', 'common', 'software', 'apl'),
  ('tikz', 'common', 'software', 'geo'),
  ('lmfdb', 'common', 'software', 'num'),
  ('project-euler', 'common', 'software', 'num'),
  ('art-of-problem-solving', 'common', 'software', 'com'),
  ('mactutor', 'common', 'software', 'apl'),
  ('mathematics-genealogy-project', 'common', 'software', 'apl'),
  ('zbmath', 'common', 'software', 'apl'),
  ('primegrid', 'common', 'software', 'num'),
  ('alphazero', 'common', 'software', 'com'),
  ('stockfish', 'common', 'software', 'com'),
  ('compas', 'common', 'instrumentos', 'geo'),
  ('calculadora-hp-35', 'common', 'instrumentos', 'apl'),
  ('calculadora-grafica', 'common', 'instrumentos', 'ana'),
  ('bastones-de-genaille-lucas', 'common', 'instrumentos', 'num'),
  ('introduccion-a-la-teoria-de-numeros-de-hardy-y-wright', 'common', 'libros', 'num'),
  ('curso-de-matematica-pura', 'common', 'libros', 'ana'),
  ('caos-la-creacion-de-una-ciencia', 'common', 'libros', 'din'),
  ('el-enigma-de-fermat', 'common', 'libros', 'num'),
  ('los-codigos-secretos', 'common', 'libros', 'com'),
  ('la-musica-de-los-numeros-primos', 'common', 'libros', 'num'),
  ('el-hombre-que-solo-amaba-los-numeros', 'common', 'libros', 'com'),
  ('una-mente-maravillosa', 'common', 'libros', 'apl'),
  ('el-hombre-que-conocia-el-infinito', 'common', 'libros', 'num'),
  ('logicomix', 'common', 'libros', 'log'),
  ('humble-pi', 'common', 'libros', 'apl'),
  ('uno-dos-tres-infinito', 'common', 'libros', 'num'),
  ('el-tio-petros-y-la-conjetura-de-goldbach', 'common', 'libros', 'num'),
  ('la-soledad-de-los-numeros-primos', 'common', 'libros', 'num'),
  ('el-curioso-incidente-del-perro-a-medianoche', 'common', 'libros', 'num'),
  ('la-formula-preferida-del-profesor', 'common', 'libros', 'num'),
  ('el-teorema-del-loro', 'common', 'libros', 'num'),
  ('crimenes-imperceptibles', 'common', 'libros', 'log'),
  ('arcadia', 'common', 'libros', 'din'),
  ('mathematical-recreations-and-essays', 'common', 'libros', 'com'),
  ('the-canterbury-puzzles', 'common', 'libros', 'com'),
  ('cyclopedia-of-puzzles', 'common', 'libros', 'com'),
  ('winning-ways-for-your-mathematical-plays', 'common', 'libros', 'com'),
  ('on-numbers-and-games', 'common', 'libros', 'log'),
  ('indra-s-pearls', 'common', 'libros', 'geo'),
  ('juegos-matematicos-de-martin-gardner', 'common', 'libros', 'com'),
  ('euclides-y-sus-rivales-modernos', 'common', 'libros', 'geo'),
  ('gravitation', 'common', 'libros', 'geo'),
  ('structure-and-interpretation-of-computer-programs', 'common', 'libros', 'log')
on conflict (id) do update set rareza = excluded.rareza, tipo = excluded.tipo, campo = excluded.campo, activa = true;

-- Cartas que han cambiado de nombre: quien las tenía las conserva.
update juego.owned x set carta = r.ahora from (values
  ('metodo-de-euler', 'metodo-de-euler-explicito'),
  ('teorema-de-los-siete-puentes-de-konigsberg', 'problema-de-los-siete-puentes-de-konigsberg')) r(antes, ahora) where x.carta = r.antes;
update juego.pulled x set carta = r.ahora from (values
  ('metodo-de-euler', 'metodo-de-euler-explicito'),
  ('teorema-de-los-siete-puentes-de-konigsberg', 'problema-de-los-siete-puentes-de-konigsberg')) r(antes, ahora) where x.carta = r.antes;
update juego.trade_items x set carta = r.ahora from (values
  ('metodo-de-euler', 'metodo-de-euler-explicito'),
  ('teorema-de-los-siete-puentes-de-konigsberg', 'problema-de-los-siete-puentes-de-konigsberg')) r(antes, ahora) where x.carta = r.antes;

delete from juego.misiones;
insert into juego.misiones(id, orden, texto, clave, meta, premio, diaria) values
  ('d-open', 0, 'Abre 5 sobres', 'open', 5, 1, true),
  ('d-new', 1, 'Consigue 3 cartas que no tengas', 'new', 3, 1, true),
  ('d-ultra', 2, 'Saca una carta Ultrarara o mejor', 'ultra', 1, 1, true),
  ('d-open-15', 3, 'Abre 15 sobres', 'open', 15, 2, true),
  ('d-trade', 4, 'Completa un intercambio', 'trade', 1, 1, true),
  ('m-50', 5, 'Saca 50 cartas distintas en tus sobres', 'unique', 50, 2, false),
  ('m-150', 6, 'Saca 150 cartas distintas en tus sobres', 'unique', 150, 3, false),
  ('m-300', 7, 'Saca 300 cartas distintas en tus sobres', 'unique', 300, 4, false),
  ('m-500', 8, 'Saca 500 cartas distintas en tus sobres', 'unique', 500, 5, false),
  ('m-750', 9, 'Saca 750 cartas distintas en tus sobres', 'unique', 750, 6, false),
  ('m-1000', 10, 'Saca 1000 cartas distintas en tus sobres', 'unique', 1000, 8, false),
  ('m-1500', 11, 'Saca 1500 cartas distintas en tus sobres', 'unique', 1500, 10, false),
  ('m-all', 12, 'Saca todas las cartas de la colección', 'unique', 2265, 20, false),
  ('m-mythic', 13, 'Saca tu primera Mítica', 'mythic', 1, 2, false),
  ('m-legend', 14, 'Saca tu primera Legendaria', 'legendary', 1, 5, false),
  ('m-legends', 15, 'Saca todas las Legendarias', 'legendary', 11, 20, false),
  ('m-holo', 16, 'Saca tu primera carta holo', 'holos', 1, 1, false),
  ('m-holo-10', 17, 'Saca 10 cartas holo', 'holos', 10, 3, false),
  ('m-100p', 18, 'Abre 100 sobres', 'opened', 100, 3, false),
  ('m-1000p', 19, 'Abre 1000 sobres', 'opened', 1000, 10, false),
  ('c-matematicos', 20, 'Todos los matemáticos', 'tipo:matematicos', 512, 15, false),
  ('c-teoremas', 21, 'Todos los teoremas', 'tipo:teoremas', 419, 15, false),
  ('c-definiciones', 22, 'Todas las definiciones', 'tipo:definiciones', 912, 15, false),
  ('c-conjeturas', 23, 'Todas las conjeturas', 'tipo:conjeturas', 48, 6, false),
  ('c-problemas', 24, 'Los siete problemas del milenio', 'tipo:problemas', 7, 2, false),
  ('c-maquinas', 25, 'Todas las máquinas que demuestran', 'tipo:maquinas', 19, 4, false),
  ('c-paradojas', 26, 'Todas las paradojas', 'tipo:paradojas', 49, 6, false),
  ('c-acertijos', 27, 'Todos los problemas y acertijos', 'tipo:acertijos', 55, 6, false),
  ('c-software', 28, 'Todo el software', 'tipo:software', 52, 6, false),
  ('c-instrumentos', 29, 'Todas las máquinas e instrumentos', 'tipo:instrumentos', 24, 4, false),
  ('c-libros', 30, 'Todos los libros', 'tipo:libros', 91, 6, false),
  ('c-articulos', 31, 'Todos los artículos y cartas', 'tipo:articulos', 49, 6, false),
  ('c-divulgacion', 32, 'Toda la divulgación', 'tipo:divulgacion', 28, 4, false),
  ('c-geo', 33, 'Toda la geometría', 'campo:geo', 394, 15, false),
  ('c-ana', 34, 'Todo el análisis', 'campo:ana', 359, 15, false),
  ('c-alg', 35, 'Toda el álgebra', 'campo:alg', 254, 15, false),
  ('c-num', 36, 'Toda la teoría de números', 'campo:num', 312, 15, false),
  ('c-top', 37, 'Toda la topología', 'campo:top', 138, 10, false),
  ('c-com', 38, 'Toda la combinatoria', 'campo:com', 166, 10, false),
  ('c-pro', 39, 'Toda la probabilidad', 'campo:pro', 161, 10, false),
  ('c-log', 40, 'Toda la lógica y los conjuntos', 'campo:log', 207, 10, false),
  ('c-din', 41, 'Todos los sistemas dinámicos', 'campo:din', 89, 6, false),
  ('c-apl', 42, 'Toda la matemática aplicada', 'campo:apl', 185, 10, false);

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

-- Segundos que tarda el sobre que empieza a contar en p_t: menos los sábados y domingos, en hora de España.
create or replace function juego.intervalo(p_t bigint) returns int language sql stable set search_path = '' as $$
  select case when extract(isodow from to_timestamp(p_t) at time zone 'Europe/Madrid') >= 6
              then 240 else 300 end
$$;

-- Sobres acumulados hasta ahora. Los de premio pueden pasar del máximo; mientras tanto el contador se detiene.
-- Cada sobre tarda lo que marque el momento en que empieza a contar; como mucho son 20 vueltas.
create or replace function juego.acumula(inout packs int, inout tick bigint, p_ahora bigint)
language plpgsql stable set search_path = '' as $$
declare v_paso int;
begin
  loop
    if packs >= 20 then
      tick := p_ahora;
      return;
    end if;
    v_paso := juego.intervalo(tick);
    exit when tick + v_paso > p_ahora;
    packs := packs + 1;
    tick := tick + v_paso;
  end loop;
end $$;

create or replace function juego.estado_sobres(p_packs int, p_tick bigint, p_ahora bigint) returns jsonb
language sql stable set search_path = '' as $$
  select jsonb_build_object('packs', p_packs, 'max', 20, 'every', juego.intervalo(p_tick),
    'next', case when p_packs >= 20 then null else p_tick + juego.intervalo(p_tick) - p_ahora end)
$$;

-- Estado de la racha: días seguidos (0 si se ha roto), si hoy ya se ha recogido y cuántos sobres
-- da la próxima recogida (hoy si aún no se ha hecho; si no, mañana).
create or replace function juego.racha(p juego.jugadores, p_ahora bigint) returns jsonb
language sql stable set search_path = '' as $$
  select jsonb_build_object('day', d, 'claimed', hoy, 'reward', least(d + 1, 7))
  from (select case when p.racha_dia >= p_ahora / 86400 - 1 then p.racha else 0 end as d,
               p.racha_dia = p_ahora / 86400 as hoy) x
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

-- Al recibir una carta se borran las peticiones del mercado que cumple. Una holo cumple también la normal.
create or replace function juego.cumple(p_jugador uuid, p_carta text, p_holo boolean) returns void
language sql set search_path = '' as $$
  delete from juego.pedidos where jugador = p_jugador and carta = p_carta and (holo = p_holo or not holo)
$$;

-- La copia k vale 1/k; las holo cuentan primero y valen más.
create or replace function juego.recalcula(p_jugador uuid) returns void language sql set search_path = '' as $$
  update juego.jugadores j set score = t.score, uniq = t.uniq, holos = t.holos, total = t.total
  from (
    select coalesce(floor(round(sum(r.puntos * v.suma), 6)), 0)::bigint as score, count(*)::int as uniq,
           (count(*) filter (where o.h > 0))::int as holos, coalesce(sum(o.n + o.h), 0)::int as total
    from juego.owned o join juego.cartas c on c.id = o.carta and c.activa join juego.rarezas r on r.id = c.rareza
    cross join lateral (select sum(case when k <= o.h then 10 else 1 end / k::numeric) as suma
                        from generate_series(1, o.n + o.h) k) v
    where o.jugador = p_jugador) t
  where j.id = p_jugador
$$;

-- Con p_rareza, la carta es de esa rareza; si no, se sortea entre las de orden p_minimo o más.
drop function if exists juego.sortea(int);
create or replace function juego.sortea(p_minimo int, p_rareza text default null, out carta text, out holo boolean)
language plpgsql volatile set search_path = '' as $$
declare v_r record; v_x double precision; v_rareza text := p_rareza; v_n int;
begin
  if v_rareza is null then
    -- Las rarezas con probabilidad 0 (la Ultralegendaria) no salen nunca en el sorteo normal.
    v_x := juego.azar() * (select sum(prob) from juego.rarezas where orden >= p_minimo and prob > 0);
    for v_r in select * from juego.rarezas where orden >= p_minimo and prob > 0 order by orden loop
      v_rareza := v_r.id;
      exit when v_x < v_r.prob;
      v_x := v_x - v_r.prob;
    end loop;
  end if;
  select count(*) into v_n from juego.cartas where rareza = v_rareza and activa;
  v_n := floor(juego.azar() * v_n);
  select id into carta from juego.cartas where rareza = v_rareza and activa order by id offset v_n limit 1;
  holo := juego.azar() < 0.05;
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

-- Tiene todas las cartas activas menos la Ultralegendaria: entonces puede salirle esta.
create or replace function juego.completa(p_jugador uuid) returns boolean language sql stable set search_path = '' as $$
  select (select count(*) from juego.owned o join juego.cartas c on c.id = o.carta and c.activa and c.rareza <> 'ultralegendary'
          where o.jugador = p_jugador)
      >= (select count(*) from juego.cartas where activa and rareza <> 'ultralegendary')
$$;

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
        when 'holos' then (select coalesce(sum(n), 0) from juego.progreso where jugador = p.id and clave = 'holo')
        else case
          -- Minicolecciones: cartas de esa categoría o campo que tiene ahora, también las recibidas.
          when m.clave like 'tipo:%' or m.clave like 'campo:%' then
            (select count(*) from juego.owned o join juego.cartas c on c.id = o.carta and c.activa
             where o.jugador = p.id and split_part(m.clave, ':', 2) = case when m.clave like 'tipo:%' then c.tipo else c.campo end)
          else juego.hoy(p.id, p_ahora, m.clave) end end::int as va,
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
    'pity', greatest(1, 20 + 1 - v.sequia),
    'streak', juego.racha(v, v_ahora),
    'ultra', juego.completa(v.id),
    'incoming', (select count(*) from juego.trades where dst = v.id and status = 'pending'),
    'chat', (select coalesce(max(id), 0) from juego.chat),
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
declare v_busca text := lower(left(coalesce(p_q, ''), 25)); v_total int; v_pages int; v_page int;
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

-- Sugerencias para el buscador: primero los nombres que empiezan por el texto, luego los que lo contienen.
create or replace function public.gm_names(p_q text) returns jsonb
language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_agg(x.nombre order by x.pos > 1, x.score desc, lower(x.nombre)), '[]')
  from (select nombre, score, strpos(lower(nombre), b) as pos
        from juego.jugadores, (select lower(left(btrim(coalesce(p_q, '')), 25)) as b) q
        where b <> '' and strpos(lower(nombre), b) > 0 and id is distinct from auth.uid()
        order by strpos(lower(nombre), b) > 1, score desc, lower(nombre) limit 8) x
$$;

create or replace function public.gm_open() returns jsonb language plpgsql security definer set search_path = '' as $$
declare
  v juego.jugadores := juego.yo(true); v_ahora bigint := juego.ahora(); v_packs int; v_tick bigint;
  v_s record; v_orden int; v_rareza text; v_nueva boolean; v_out jsonb := '[]'; v_nuevas int := 0; v_ultras int := 0; v_holos int := 0;
  -- Sistema de pena: tras 20 sobres sin Mythic ni Legendary, la última carta es una de ellas.
  v_pena boolean := v.sequia >= 20; v_alta boolean := false;
  -- Ultralegendaria: solo para quien ya tiene todas las demás, en la última carta.
  v_ultra boolean := juego.completa(v.id) and juego.azar() < 0.002;
begin
  select a.packs, a.tick into v_packs, v_tick from juego.acumula(v.packs, v.tick, v_ahora) a;
  if v_packs < 1 then perform juego.fallo(409, 'No te quedan sobres. Espera al siguiente.'); end if;
  for i in 1..5 loop
    -- La última carta es siempre Rare o mejor.
    if i = 5 and v_ultra then
      select c.id as carta, juego.azar() < 0.05 as holo into v_s from juego.cartas c where c.rareza = 'ultralegendary' and c.activa
        order by c.id limit 1;
      if v_s.carta is null then
        select * into v_s from juego.sortea(1);
      end if;
    elsif i = 5 and v_pena then
      select * into v_s from juego.sortea(0, case when juego.azar() < 0.05 then 'legendary' else 'mythic' end);
    else
      select * into v_s from juego.sortea(case when i = 5 then 1 else 0 end);
    end if;
    select r.orden, r.id into v_orden, v_rareza from juego.cartas c join juego.rarezas r on r.id = c.rareza where c.id = v_s.carta;
    v_alta := v_alta or v_rareza in ('mythic', 'legendary', 'ultralegendary');
    v_nueva := not exists(select 1 from juego.owned where jugador = v.id and carta = v_s.carta);
    perform juego.da_carta(v.id, v_s.carta, v_s.holo, v_ahora);
    perform juego.cumple(v.id, v_s.carta, v_s.holo);
    insert into juego.pulled values (v.id, v_s.carta) on conflict do nothing;
    -- Entre paréntesis: sin ellos, el {} se añadiría a la lista como otra carta.
    v_out := v_out || (jsonb_build_object('id', v_s.carta, 'holo', v_s.holo, 'new', v_nueva, 'o', v_orden)
      || case when i = 5 and v_pena and not v_ultra then '{"pity": true}'::jsonb else '{}' end);
    v_nuevas := v_nuevas + v_nueva::int;
    v_ultras := v_ultras + (v_orden >= 2)::int;
    v_holos := v_holos + v_s.holo::int;
  end loop;
  update juego.jugadores set packs = v_packs - 1, tick = v_tick, opened = opened + 1,
    sequia = case when v_alta then 0 else sequia + 1 end where id = v.id;
  perform juego.recalcula(v.id);
  perform juego.suma(v.id, v_ahora, 'open');
  perform juego.suma(v.id, v_ahora, 'new', v_nuevas);
  perform juego.suma(v.id, v_ahora, 'ultra', v_ultras);
  perform juego.suma(v.id, v_ahora, 'holo', v_holos);
  return jsonb_build_object(
    'cards', (select jsonb_agg(e - 'o' order by (e->>'o')::int, (e->>'holo')::boolean) from jsonb_array_elements(v_out) e),
    'pack', juego.estado_sobres(v_packs - 1, v_tick, v_ahora),
    'pity', case when v_alta then 20 + 1 else greatest(1, 20 - v.sequia) end);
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

-- Mejora a holo: 5 copias normales repetidas de una carta se cambian por una holo de esa carta.
-- Siempre queda al menos una normal.
create or replace function public.gm_upgrade(p_id text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare v juego.jugadores := juego.yo(true); v_o juego.owned;
begin
  select o.* into v_o from juego.owned o join juego.cartas c on c.id = o.carta and c.activa
    where o.jugador = v.id and o.carta = p_id for update of o;
  if v_o.carta is null then perform juego.fallo(404, 'No tienes esa carta.'); end if;
  if v_o.n < 5 + 1 then
    perform juego.fallo(409, 'Hacen falta 5 copias normales repetidas, además de la tuya.');
  end if;
  update juego.owned set n = n - 5, h = h + 1, last = juego.ahora() where jugador = v.id and carta = p_id;
  perform juego.cumple(v.id, p_id, true);
  perform juego.recalcula(v.id);
  return jsonb_build_object('id', p_id, 'n', v_o.n - 5, 'h', v_o.h + 1);
end $$;

-- Mejora a holo todas las cartas que se pueda de una vez: de cada una, tantas holo como
-- grupos de 5 repetidas haya, y siempre queda al menos una normal.
create or replace function public.gm_upgrade_all() returns jsonb language plpgsql security definer set search_path = '' as $$
declare v juego.jugadores := juego.yo(true); v_cartas int; v_holos int;
begin
  with m as (
    update juego.owned o set n = o.n - 5 * x.k, h = o.h + x.k, last = juego.ahora()
    from (select w.carta, (w.n - 1) / 5 as k from juego.owned w
          join juego.cartas c on c.id = w.carta and c.activa
          where w.jugador = v.id and w.n > 5) x
    where o.jugador = v.id and o.carta = x.carta
    returning o.carta, x.k),
  -- Una holo cumple las peticiones del mercado de esa carta, la normal y la holo.
  d as (delete from juego.pedidos p using m where p.jugador = v.id and p.carta = m.carta)
  select count(*), coalesce(sum(k), 0) into v_cartas, v_holos from m;
  if v_cartas = 0 then perform juego.fallo(409, 'No tienes ninguna carta con 5 copias normales repetidas.'); end if;
  perform juego.recalcula(v.id);
  return jsonb_build_object('cards', v_cartas, 'holos', v_holos);
end $$;

-- Sobres de la racha diaria, una vez al día. Como los de las misiones, pueden pasar del máximo.
create or replace function public.gm_daily() returns jsonb language plpgsql security definer set search_path = '' as $$
declare
  v juego.jugadores := juego.yo(true); v_ahora bigint := juego.ahora(); v_dia int := v_ahora / 86400;
  v_racha int; v_premio int; v_packs int; v_tick bigint;
begin
  if v.racha_dia = v_dia then perform juego.fallo(409, 'Ya has recogido los sobres de hoy. Vuelve mañana.'); end if;
  v_racha := case when v.racha_dia = v_dia - 1 then v.racha + 1 else 1 end;
  v_premio := least(v_racha, 7);
  select a.packs, a.tick into v_packs, v_tick from juego.acumula(v.packs, v.tick, v_ahora) a;
  update juego.jugadores set packs = v_packs + v_premio, tick = v_tick, racha = v_racha, racha_dia = v_dia where id = v.id;
  return jsonb_build_object('reward', v_premio, 'day', v_racha, 'pack', juego.estado_sobres(v_packs + v_premio, v_tick, v_ahora));
end $$;

-- ---------------------------------------------------------------- mercado

-- Tus peticiones y las últimas de los demás.
create or replace function public.gm_market() returns jsonb language plpgsql security definer set search_path = '' as $$
declare v juego.jugadores := juego.yo();
begin
  return jsonb_build_object(
    'mine', (select coalesce(jsonb_agg(jsonb_build_object('id', p.id, 'name', v.nombre, 'card', p.carta, 'holo', p.holo, 'created', p.creado) order by p.creado desc, p.id desc), '[]')
             from juego.pedidos p join juego.cartas c on c.id = p.carta and c.activa where p.jugador = v.id),
    'others', (select coalesce(jsonb_agg(jsonb_build_object('id', t.id, 'name', t.nombre, 'card', t.carta, 'holo', t.holo, 'created', t.creado) order by t.creado desc, t.id desc), '[]')
               from (select p.*, j.nombre from juego.pedidos p join juego.cartas c on c.id = p.carta and c.activa
                     join juego.jugadores j on j.id = p.jugador
                     where p.jugador <> v.id order by p.creado desc, p.id desc limit 200) t));
end $$;

-- Pedir una carta que te falta: la normal si no tienes ninguna copia, la holo si no la tienes en holo.
create or replace function public.gm_request(p_id text, p_holo boolean) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v juego.jugadores := juego.yo(true); v_ahora bigint := juego.ahora(); v_c juego.cartas; v_o juego.owned; v_id bigint;
begin
  select * into v_c from juego.cartas where id = p_id and activa;
  if v_c.id is null or p_holo is null then perform juego.fallo(404, 'Esa carta no existe.'); end if;
  if v_c.rareza = 'ultralegendary' then perform juego.fallo(400, 'La carta Ultralegendaria no se puede intercambiar.'); end if;
  select * into v_o from juego.owned where jugador = v.id and carta = p_id;
  if coalesce(v_o.h, 0) > 0 or (not p_holo and coalesce(v_o.n, 0) > 0) then
    perform juego.fallo(409, 'Ya tienes esa carta.');
  end if;
  if (select count(*) from juego.pedidos where jugador = v.id) >= 5 then
    perform juego.fallo(409, 'Puedes tener como máximo 5 peticiones. Retira alguna.');
  end if;
  if juego.hoy(v.id, v_ahora, 'request') >= 30 then
    perform juego.fallo(429, 'Has hecho demasiadas peticiones hoy. Vuelve mañana.');
  end if;
  insert into juego.pedidos(jugador, carta, holo, creado) values (v.id, p_id, p_holo, v_ahora)
    on conflict do nothing returning id into v_id;
  if v_id is null then perform juego.fallo(409, 'Ya has pedido esa carta.'); end if;
  perform juego.suma(v.id, v_ahora, 'request');
  return jsonb_build_object('id', v_id);
end $$;

create or replace function public.gm_unrequest(p_id bigint) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v juego.jugadores := juego.yo();
begin
  delete from juego.pedidos where id = p_id and jugador = v.id;
  if not found then perform juego.fallo(404, 'Esa petición no existe.'); end if;
  return '{}'::jsonb;
end $$;

-- ---------------------------------------------------------------- mensajes

-- Limpia un texto escrito por un jugador: sin caracteres de control ni espacios de sobra.
create or replace function juego.texto(p text, p_max int) returns text language sql immutable set search_path = '' as $$
  select nullif(left(btrim(regexp_replace(coalesce(p, ''), '[[:space:][:cntrl:]]+', ' ', 'g')), p_max), '')
$$;

-- Mensajes del chat posteriores a p_after (los últimos 100 como mucho), del más viejo al más nuevo.
create or replace function public.gm_chat(p_after bigint default 0) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v juego.jugadores := juego.yo();
begin
  return (select coalesce(jsonb_agg(jsonb_build_object('id', t.id, 'name', t.nombre, 'text', t.texto, 'created', t.creado,
                                                      'mine', t.jugador = v.id) order by t.id), '[]')
          from (select c.*, j.nombre from juego.chat c join juego.jugadores j on j.id = c.jugador
                where c.id > coalesce(p_after, 0) order by c.id desc limit 100) t);
end $$;

create or replace function public.gm_say(p_text text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v juego.jugadores := juego.yo(true); v_ahora bigint := juego.ahora(); v_texto text := juego.texto(p_text, 300 + 1);
begin
  if v_texto is null then perform juego.fallo(400, 'Escribe algo antes de enviar.'); end if;
  if length(v_texto) > 300 then perform juego.fallo(400, 'El mensaje puede tener como máximo 300 letras.'); end if;
  if exists(select 1 from juego.chat where jugador = v.id and creado > v_ahora - 3) then
    perform juego.fallo(429, 'Espera un momento antes de enviar otro mensaje.');
  end if;
  if juego.hoy(v.id, v_ahora, 'chat') >= 300 then
    perform juego.fallo(429, 'Has enviado demasiados mensajes hoy. Vuelve mañana.');
  end if;
  perform juego.suma(v.id, v_ahora, 'chat');
  delete from juego.chat where creado < v_ahora - 7 * 86400;
  insert into juego.chat(jugador, texto, creado) values (v.id, v_texto, v_ahora);
  return '{}'::jsonb;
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
  if exists(select 1 from jsonb_array_elements(v) e join juego.cartas c on c.id = e->>'id' where c.rareza = 'ultralegendary') then
    perform juego.fallo(400, 'La carta Ultralegendaria no se puede intercambiar.');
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
  select sum(r.puntos * case when (e->>'holo')::boolean then 10 else 1 end)
  from jsonb_array_elements(p_cartas) e join juego.cartas c on c.id = e->>'id' join juego.rarezas r on r.id = c.rareza
$$;

-- Frenan las granjas de cuentas: crear muchas, abrir sus sobres y pasar lo bueno a una sola.
create or replace function juego.revisa_cambio(p_a uuid, p_b uuid, p_da jsonb, p_pide jsonb, p_ahora bigint) returns void
language plpgsql stable set search_path = '' as $$
declare v_da bigint := juego.valor(p_da); v_pide bigint := juego.valor(p_pide); v juego.jugadores;
begin
  if greatest(v_da, v_pide) > least(v_da, v_pide) * 20 then
    perform juego.fallo(400, 'El cambio está muy descompensado: un lado no puede valer más de 20 veces lo que el otro.');
  end if;
  for v in select * from juego.jugadores where id in (p_a, p_b) loop
    if p_ahora - v.creado < 43200 or v.opened < 30 then
      perform juego.fallo(403, v.nombre || ' aún no puede intercambiar. Hacen falta 12 horas de antigüedad y 30 sobres abiertos.');
    end if;
    if juego.hoy(v.id, p_ahora, 'trade') >= 5 then
      perform juego.fallo(409, v.nombre || ' ya ha hecho 5 intercambios hoy.');
    end if;
  end loop;
end $$;

drop function if exists public.gm_trade(text, jsonb, jsonb);
create or replace function public.gm_trade(p_to text, p_give jsonb, p_want jsonb, p_note text default null) returns jsonb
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
  if length(juego.texto(p_note, 300 + 1)) > 300 then
    perform juego.fallo(400, 'El mensaje puede tener como máximo 300 letras.');
  end if;
  insert into juego.trades(src, dst, creado, mensaje) values (v.id, v_otro.id, v_ahora, juego.texto(p_note, 300))
    returning id into v_id;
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
      perform juego.cumple(v_a, v_i.carta, v_i.holo);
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
             'with', t.con, 'note', t.mensaje, 'give', coalesce(i.mias, '[]'), 'get', coalesce(i.suyas, '[]'))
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
  if new.email is null or new.email !~ '^[a-z0-9_]{3,25}@gachamath\.internal$' then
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
  from auth.users u where u.email ~ '^[a-z0-9_]{3,25}@gachamath\.internal$'
  on conflict do nothing;

-- Por si han cambiado los puntos o las cartas.
do $$ begin perform juego.recalcula(id) from juego.jugadores; end $$;

-- ---------------------------------------------------------------- permisos

revoke all on all tables in schema juego from public, anon, authenticated;
revoke all on all functions in schema juego from public, anon, authenticated;
revoke all on function public.gm_me(), public.gm_player(text), public.gm_leaderboard(int, text), public.gm_names(text), public.gm_open(),
  public.gm_quests(), public.gm_claim(text), public.gm_daily(), public.gm_upgrade(text), public.gm_upgrade_all(), public.gm_market(), public.gm_request(text, boolean), public.gm_unrequest(bigint),
  public.gm_trade(text, jsonb, jsonb, text), public.gm_chat(bigint), public.gm_say(text),
  public.gm_answer(bigint, boolean), public.gm_trades() from public, anon, authenticated;
grant execute on function public.gm_player(text), public.gm_leaderboard(int, text) to anon, authenticated;
grant execute on function public.gm_names(text) to authenticated;
grant execute on function public.gm_me(), public.gm_open(), public.gm_quests(), public.gm_claim(text), public.gm_daily(), public.gm_upgrade(text),
  public.gm_upgrade_all(), public.gm_market(), public.gm_request(text, boolean), public.gm_unrequest(bigint),
  public.gm_trade(text, jsonb, jsonb, text), public.gm_chat(bigint), public.gm_say(text),
  public.gm_answer(bigint, boolean), public.gm_trades() to authenticated;

notify pgrst, 'reload schema';

select 'GachaMath instalado' as resultado, (select count(*) from juego.cartas where activa) as cartas,
       (select count(*) from juego.jugadores) as jugadores;
