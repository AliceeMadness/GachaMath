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
alter table juego.cartas add column if not exists grupos text[] not null default '{}';
-- Nombre y año, para los minijuegos (el año es null si no hay uno claro).
alter table juego.cartas add column if not exists nombre text not null default '';
alter table juego.cartas add column if not exists anio int;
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
-- Minijuegos: la ronda en curso de cada jugador en cada juego, con la respuesta. El navegador no la ve.
create table if not exists juego.partidas(
  jugador uuid not null references juego.jugadores(id) on delete cascade, juego text not null,
  datos jsonb not null, empezada bigint not null, primary key (jugador, juego));
-- Fotos del puzle: un nombre de archivo al azar para cada carta. Se rellena con supabase/secreto.sql,
-- que no se sube al repositorio: así el nombre del archivo no dice de quién es la cara.
create table if not exists juego.puzles(token text primary key, carta text not null);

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
alter table juego.partidas enable row level security;
alter table juego.puzles enable row level security;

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
insert into juego.cartas(id, rareza, tipo, campo, grupos, nombre, anio) values
  ('matematicas', 'ultralegendary', 'unica', '*', array[]::text[], 'Matemáticas', null),
  ('hipotesis-de-riemann', 'legendary', 'problemas', 'num', array[]::text[], 'Hipótesis de Riemann', 2026),
  ('p-versus-np', 'legendary', 'problemas', 'log', array[]::text[], 'P versus NP', 1971),
  ('conjetura-de-poincare', 'legendary', 'problemas', 'top', array[]::text[], 'Conjetura de Poincaré', 2002),
  ('conjetura-de-hodge', 'legendary', 'problemas', 'geo', array[]::text[], 'Conjetura de Hodge', 1950),
  ('existencia-de-yang-mills-y-salto-de-masa', 'legendary', 'problemas', 'apl', array[]::text[], 'Existencia de Yang-Mills y salto de masa', 2000),
  ('ecuaciones-de-navier-stokes', 'legendary', 'problemas', 'apl', array[]::text[], 'Ecuaciones de Navier-Stokes', 2000),
  ('conjetura-de-birch-y-swinnerton-dyer', 'legendary', 'problemas', 'num', array[]::text[], 'Conjetura de Birch y Swinnerton-Dyer', 2026),
  ('claude', 'legendary', 'maquinas', 'apl', array[]::text[], 'Claude', 2023),
  ('chatgpt', 'legendary', 'maquinas', 'apl', array[]::text[], 'ChatGPT', 2022),
  ('lean', 'legendary', 'maquinas', 'log', array[]::text[], 'Lean', 2013),
  ('gemini', 'legendary', 'maquinas', 'apl', array[]::text[], 'Gemini', 2023),
  ('euclides', 'mythic', 'matematicos', 'geo', array[]::text[], 'Euclides', null),
  ('arquimedes', 'mythic', 'matematicos', 'geo', array[]::text[], 'Arquímedes', 287),
  ('isaac-newton', 'mythic', 'matematicos', 'ana', array[]::text[], 'Isaac Newton', 1643),
  ('leonhard-euler', 'mythic', 'matematicos', 'ana', array[]::text[], 'Leonhard Euler', 1707),
  ('carl-friedrich-gauss', 'mythic', 'matematicos', 'num', array[]::text[], 'Carl Friedrich Gauss', 1777),
  ('bernhard-riemann', 'mythic', 'matematicos', 'ana', array[]::text[], 'Bernhard Riemann', 1826),
  ('david-hilbert', 'mythic', 'matematicos', 'log', array[]::text[], 'David Hilbert', 1862),
  ('emmy-noether', 'mythic', 'matematicos', 'alg', array[]::text[], 'Emmy Noether', 1882),
  ('srinivasa-ramanujan', 'mythic', 'matematicos', 'num', array[]::text[], 'Srinivasa Ramanujan', 1887),
  ('evariste-galois', 'mythic', 'matematicos', 'alg', array[]::text[], 'Évariste Galois', 1811),
  ('henri-poincare', 'mythic', 'matematicos', 'top', array[]::text[], 'Henri Poincaré', 1854),
  ('kurt-godel', 'mythic', 'matematicos', 'log', array[]::text[], 'Kurt Gödel', 1906),
  ('alexander-grothendieck', 'mythic', 'matematicos', 'geo', array[]::text[], 'Alexander Grothendieck', 1928),
  ('teorema-de-pitagoras', 'mythic', 'teoremas', 'geo', array[]::text[], 'Teorema de Pitágoras', null),
  ('ultimo-teorema-de-fermat', 'mythic', 'teoremas', 'num', array[]::text[], 'Último teorema de Fermat', 1995),
  ('teoremas-de-incompletitud-de-godel', 'mythic', 'teoremas', 'log', array[]::text[], 'Teoremas de incompletitud de Gödel', 1931),
  ('teorema-fundamental-del-calculo', 'mythic', 'teoremas', 'ana', array[]::text[], 'Teorema fundamental del cálculo', null),
  ('identidad-de-euler', 'mythic', 'teoremas', 'ana', array[]::text[], 'Identidad de Euler', 1748),
  ('teorema-fundamental-del-algebra', 'mythic', 'teoremas', 'alg', array[]::text[], 'Teorema fundamental del álgebra', 1799),
  ('teorema-de-los-numeros-primos', 'mythic', 'teoremas', 'num', array[]::text[], 'Teorema de los números primos', 1896),
  ('clasificacion-de-los-grupos-finitos-simples', 'mythic', 'teoremas', 'alg', array[]::text[], 'Clasificación de los grupos finitos simples', 2004),
  ('teorema-de-gauss-bonnet', 'mythic', 'teoremas', 'geo', array[]::text[], 'Teorema de Gauss-Bonnet', 1848),
  ('teorema-del-indice-de-atiyah-singer', 'mythic', 'teoremas', 'top', array[]::text[], 'Teorema del índice de Atiyah-Singer', 1963),
  ('teorema-de-modularidad', 'mythic', 'teoremas', 'num', array[]::text[], 'Teorema de modularidad', 2001),
  ('numero-pi', 'mythic', 'definiciones', 'geo', array[]::text[], 'Número π', null),
  ('numero-e', 'mythic', 'definiciones', 'ana', array[]::text[], 'Número e', null),
  ('infinito', 'mythic', 'definiciones', 'log', array[]::text[], 'Infinito', 1874),
  ('cero', 'mythic', 'definiciones', 'num', array[]::text[], 'Cero', null),
  ('derivada', 'mythic', 'definiciones', 'ana', array[]::text[], 'Derivada', null),
  ('programa-de-langlands', 'mythic', 'conjeturas', 'num', array[]::text[], 'Programa de Langlands', 1967),
  ('mecanismo-de-anticitera', 'mythic', 'instrumentos', 'geo', array[]::text[], 'Mecanismo de Anticitera', null),
  ('elementos-de-euclides', 'mythic', 'libros', 'geo', array[]::text[], 'Elementos de Euclides', null),
  ('principia-de-newton', 'mythic', 'libros', 'ana', array[]::text[], 'Principia de Newton', 1687),
  ('anem', 'mythic', 'anem', 'anem', array[]::text[], 'ANEM', null),
  ('enem', 'mythic', 'anem', 'anem', array[]::text[], 'ENEM', null),
  ('marina-benito-gascuena', 'mythic', 'anem', 'anem', array['jda-2026', 'jda-2025', 'comite-enem']::text[], 'Marina Benito Gascueña', null),
  ('laura-lorenzo-martin', 'mythic', 'anem', 'anem', array['jda-2026', 'jda-2025']::text[], 'Laura Lorenzo Martín', null),
  ('ivan-castro-sanchez', 'mythic', 'anem', 'anem', array['jda-2026', 'comite-liga']::text[], 'Iván Castro Sánchez', null),
  ('raquel-izquierdo-pato', 'mythic', 'anem', 'anem', array['jda-2026', 'jda-2025', 'comite-liga']::text[], 'Raquel Izquierdo Pato', null),
  ('javier-polo-noche', 'mythic', 'anem', 'anem', array['jda-2025']::text[], 'Javier Polo Noche', null),
  ('jose-molina-gil', 'mythic', 'anem', 'anem', array['jda-2025']::text[], 'José Molina Gil', null),
  ('santiago-puyol-miano', 'mythic', 'anem', 'anem', array['jda-2025']::text[], 'Santiago Puyol Miano', null),
  ('andrea-diaz-nava', 'mythic', 'anem', 'anem', array['jda-2025']::text[], 'Andrea Díaz Nava', null),
  ('marina-diaz-fernandez', 'mythic', 'anem', 'anem', array[]::text[], 'Marina Díaz Fernández', null),
  ('laura-maria-pons-isidro', 'mythic', 'anem', 'anem', array[]::text[], 'Laura María Pons Isidro', null),
  ('marina-polo-rodriguez', 'mythic', 'anem', 'anem', array[]::text[], 'Marina Polo Rodríguez', null),
  ('gottfried-wilhelm-leibniz', 'epic', 'matematicos', 'ana', array[]::text[], 'Gottfried Wilhelm Leibniz', 1646),
  ('pitagoras', 'epic', 'matematicos', 'geo', array[]::text[], 'Pitágoras', null),
  ('pierre-de-fermat', 'epic', 'matematicos', 'num', array[]::text[], 'Pierre de Fermat', 1607),
  ('joseph-louis-lagrange', 'epic', 'matematicos', 'ana', array[]::text[], 'Joseph-Louis Lagrange', 1736),
  ('augustin-louis-cauchy', 'epic', 'matematicos', 'ana', array[]::text[], 'Augustin-Louis Cauchy', 1789),
  ('georg-cantor', 'epic', 'matematicos', 'log', array[]::text[], 'Georg Cantor', 1845),
  ('john-von-neumann', 'epic', 'matematicos', 'apl', array[]::text[], 'John von Neumann', 1903),
  ('alan-turing', 'epic', 'matematicos', 'log', array[]::text[], 'Alan Turing', 1912),
  ('andrei-kolmogorov', 'epic', 'matematicos', 'pro', array[]::text[], 'Andréi Kolmogórov', 1903),
  ('niels-henrik-abel', 'epic', 'matematicos', 'alg', array[]::text[], 'Niels Henrik Abel', 1802),
  ('pierre-simon-laplace', 'epic', 'matematicos', 'pro', array[]::text[], 'Pierre-Simon Laplace', 1749),
  ('paul-erdos', 'epic', 'matematicos', 'com', array[]::text[], 'Paul Erdős', 1913),
  ('grigori-perelman', 'epic', 'matematicos', 'top', array[]::text[], 'Grigori Perelmán', 1966),
  ('andrew-wiles', 'epic', 'matematicos', 'num', array[]::text[], 'Andrew Wiles', 1953),
  ('terence-tao', 'epic', 'matematicos', 'ana', array[]::text[], 'Terence Tao', 1975),
  ('maryam-mirzajani', 'epic', 'matematicos', 'geo', array[]::text[], 'Maryam Mirzajani', 1977),
  ('hipatia', 'epic', 'matematicos', 'geo', array[]::text[], 'Hipatia', null),
  ('al-juarismi', 'epic', 'matematicos', 'alg', array[]::text[], 'Al-Juarismi', null),
  ('rene-descartes', 'epic', 'matematicos', 'geo', array[]::text[], 'René Descartes', 1596),
  ('blaise-pascal', 'epic', 'matematicos', 'pro', array[]::text[], 'Blaise Pascal', 1623),
  ('sofia-kovalevskaya', 'epic', 'matematicos', 'ana', array[]::text[], 'Sofia Kovalévskaya', 1850),
  ('levent-alpoge', 'epic', 'matematicos', 'num', array[]::text[], 'Levent Alpöge', 1992),
  ('teorema-de-los-cuatro-colores', 'epic', 'teoremas', 'com', array[]::text[], 'Teorema de los cuatro colores', 1976),
  ('teorema-fundamental-de-la-aritmetica', 'epic', 'teoremas', 'num', array[]::text[], 'Teorema fundamental de la aritmética', null),
  ('infinitud-de-los-numeros-primos', 'epic', 'teoremas', 'num', array[]::text[], 'Infinitud de los números primos', null),
  ('teorema-central-del-limite', 'epic', 'teoremas', 'pro', array[]::text[], 'Teorema central del límite', null),
  ('teorema-de-cantor', 'epic', 'teoremas', 'log', array[]::text[], 'Teorema de Cantor', 1891),
  ('teorema-de-stokes-generalizado', 'epic', 'teoremas', 'geo', array[]::text[], 'Teorema de Stokes generalizado', 1945),
  ('teorema-egregio', 'epic', 'teoremas', 'geo', array[]::text[], 'Teorema egregio', 1827),
  ('teorema-de-los-residuos', 'epic', 'teoremas', 'ana', array[]::text[], 'Teorema de los residuos', 1825),
  ('teorema-fundamental-de-la-teoria-de-galois', 'epic', 'teoremas', 'alg', array[]::text[], 'Teorema fundamental de la teoría de Galois', null),
  ('teorema-de-abel-ruffini', 'epic', 'teoremas', 'alg', array[]::text[], 'Teorema de Abel-Ruffini', 1824),
  ('teorema-de-noether', 'epic', 'teoremas', 'apl', array[]::text[], 'Teorema de Noether', 1918),
  ('teorema-de-green-tao', 'epic', 'teoremas', 'num', array[]::text[], 'Teorema de Green-Tao', 2004),
  ('teorema-de-geometrizacion', 'epic', 'teoremas', 'top', array[]::text[], 'Teorema de geometrización', null),
  ('teorema-de-riemann-roch', 'epic', 'teoremas', 'geo', array[]::text[], 'Teorema de Riemann-Roch', 1865),
  ('teorema-de-faltings', 'epic', 'teoremas', 'num', array[]::text[], 'Teorema de Faltings', 1983),
  ('indecidibilidad-del-problema-de-la-parada', 'epic', 'teoremas', 'log', array[]::text[], 'Indecidibilidad del problema de la parada', 1936),
  ('independencia-de-la-hipotesis-del-continuo', 'epic', 'teoremas', 'log', array[]::text[], 'Independencia de la hipótesis del continuo', 1940),
  ('paradoja-de-banach-tarski', 'epic', 'teoremas', 'log', array[]::text[], 'Paradoja de Banach-Tarski', 1924),
  ('conjeturas-de-weil', 'epic', 'teoremas', 'num', array[]::text[], 'Conjeturas de Weil', 1974),
  ('ley-de-reciprocidad-cuadratica', 'epic', 'teoremas', 'num', array[]::text[], 'Ley de reciprocidad cuadrática', 1801),
  ('teorema-del-punto-fijo-de-lefschetz', 'epic', 'teoremas', 'top', array[]::text[], 'Teorema del punto fijo de Lefschetz', 1926),
  ('teorema-de-hopf-rinow', 'epic', 'teoremas', 'geo', array[]::text[], 'Teorema de Hopf-Rinow', 1931),
  ('teorema-de-representacion-de-riesz', 'epic', 'teoremas', 'ana', array[]::text[], 'Teorema de representación de Riesz', 1907),
  ('teorema-de-wedderburn-artin', 'epic', 'teoremas', 'alg', array[]::text[], 'Teorema de Wedderburn-Artin', 1907),
  ('teorema-de-mihailescu', 'epic', 'teoremas', 'num', array[]::text[], 'Teorema de Mihăilescu', 2002),
  ('teorema-de-uniformizacion', 'epic', 'teoremas', 'ana', array[]::text[], 'Teorema de uniformización', 1907),
  ('teorema-de-matiyasevich', 'epic', 'teoremas', 'log', array[]::text[], 'Teorema de Matiyasévich', 1970),
  ('integral', 'epic', 'definiciones', 'ana', array[]::text[], 'Integral', null),
  ('unidad-imaginaria', 'epic', 'definiciones', 'alg', array[]::text[], 'Unidad imaginaria', 1572),
  ('numero-aureo', 'epic', 'definiciones', 'geo', array[]::text[], 'Número áureo', null),
  ('funcion-zeta-de-riemann', 'epic', 'definiciones', 'num', array[]::text[], 'Función zeta de Riemann', 1859),
  ('grupo', 'epic', 'definiciones', 'alg', array[]::text[], 'Grupo', null),
  ('conjunto-de-mandelbrot', 'epic', 'definiciones', 'din', array[]::text[], 'Conjunto de Mandelbrot', 1980),
  ('esquema', 'epic', 'definiciones', 'geo', array[]::text[], 'Esquema', 1960),
  ('maquina-de-turing', 'epic', 'definiciones', 'log', array[]::text[], 'Máquina de Turing', 1936),
  ('grupo-monstruo', 'epic', 'definiciones', 'alg', array[]::text[], 'Grupo monstruo', 1982),
  ('transformada-de-fourier', 'epic', 'definiciones', 'ana', array[]::text[], 'Transformada de Fourier', 1822),
  ('variedad', 'epic', 'definiciones', 'top', array[]::text[], 'Variedad', 1854),
  ('espacio-de-sobolev', 'epic', 'definiciones', 'ana', array[]::text[], 'Espacio de Sobolev', null),
  ('cohomologia', 'epic', 'definiciones', 'top', array[]::text[], 'Cohomología', 1935),
  ('homotopia', 'epic', 'definiciones', 'top', array[]::text[], 'Homotopía', null),
  ('modulo', 'epic', 'definiciones', 'alg', array[]::text[], 'Módulo', null),
  ('haz', 'epic', 'definiciones', 'geo', array[]::text[], 'Haz', 1946),
  ('superficie-de-riemann', 'epic', 'definiciones', 'ana', array[]::text[], 'Superficie de Riemann', 1851),
  ('clase-np', 'epic', 'definiciones', 'log', array[]::text[], 'Clase NP', 1971),
  ('integral-de-ito', 'epic', 'definiciones', 'pro', array[]::text[], 'Integral de Itô', 1944),
  ('variedad-de-calabi-yau', 'epic', 'definiciones', 'geo', array[]::text[], 'Variedad de Calabi-Yau', 1954),
  ('grupo-de-galois', 'epic', 'definiciones', 'alg', array[]::text[], 'Grupo de Galois', null),
  ('conjetura-de-goldbach', 'epic', 'conjeturas', 'num', array[]::text[], 'Conjetura de Goldbach', 1742),
  ('conjetura-de-los-primos-gemelos', 'epic', 'conjeturas', 'num', array[]::text[], 'Conjetura de los primos gemelos', 1849),
  ('conjetura-de-collatz', 'epic', 'conjeturas', 'din', array[]::text[], 'Conjetura de Collatz', 1937),
  ('conjetura-abc', 'epic', 'conjeturas', 'num', array[]::text[], 'Conjetura abc', 1985),
  ('conjetura-jacobiana', 'epic', 'conjeturas', 'alg', array[]::text[], 'Conjetura jacobiana', 1939),
  ('hipotesis-de-riemann-generalizada', 'epic', 'conjeturas', 'num', array[]::text[], 'Hipótesis de Riemann generalizada', 1884),
  ('conjetura-de-poincare-diferenciable-en-dimension-4', 'epic', 'conjeturas', 'top', array[]::text[], 'Conjetura de Poincaré diferenciable en dimensión 4', null),
  ('alphaproof', 'epic', 'maquinas', 'log', array[]::text[], 'AlphaProof', 2024),
  ('rocq', 'epic', 'maquinas', 'log', array[]::text[], 'Rocq', 1989),
  ('mathlib', 'epic', 'maquinas', 'log', array[]::text[], 'Mathlib', 2017),
  ('problemas-de-hilbert', 'epic', 'acertijos', 'log', array[]::text[], 'Problemas de Hilbert', 1900),
  ('tex', 'epic', 'software', 'apl', array[]::text[], 'TeX', 1978),
  ('oeis', 'epic', 'software', 'com', array[]::text[], 'OEIS', 1964),
  ('maquina-analitica', 'epic', 'instrumentos', 'log', array[]::text[], 'Máquina analítica', 1837),
  ('bombe', 'epic', 'instrumentos', 'log', array[]::text[], 'Bombe', 1940),
  ('eniac', 'epic', 'instrumentos', 'apl', array[]::text[], 'ENIAC', 1945),
  ('disquisitiones-arithmeticae', 'epic', 'libros', 'num', array[]::text[], 'Disquisitiones arithmeticae', 1801),
  ('al-jabr-de-al-juarismi', 'epic', 'libros', 'alg', array[]::text[], 'Al-jabr de Al-Juarismi', null),
  ('los-nueve-capitulos-sobre-el-arte-matematico', 'epic', 'libros', 'alg', array[]::text[], 'Los nueve capítulos sobre el arte matemático', null),
  ('principia-mathematica', 'epic', 'libros', 'log', array[]::text[], 'Principia Mathematica', 1910),
  ('la-geometrie', 'epic', 'libros', 'geo', array[]::text[], 'La Géométrie', 1637),
  ('ars-magna', 'epic', 'libros', 'alg', array[]::text[], 'Ars magna', 1545),
  ('sobre-los-numeros-computables', 'epic', 'articulos', 'log', array[]::text[], 'Sobre los números computables', 1936),
  ('sobre-proposiciones-formalmente-indecidibles', 'epic', 'articulos', 'log', array[]::text[], 'Sobre proposiciones formalmente indecidibles', 1931),
  ('una-teoria-matematica-de-la-comunicacion', 'epic', 'articulos', 'apl', array[]::text[], 'Una teoría matemática de la comunicación', 1948),
  ('sobre-el-numero-de-primos-menores-que-una-cantidad-dada', 'epic', 'articulos', 'num', array[]::text[], 'Sobre el número de primos menores que una cantidad dada', 1859),
  ('topos-atipicos', 'epic', 'divulgacion', 'top', array[]::text[], 'Topos Atípicos', null),
  ('mates-mike', 'epic', 'divulgacion', 'geo', array[]::text[], 'Mates Mike', null),
  ('numberphile', 'epic', 'divulgacion', 'num', array[]::text[], 'Numberphile', 2011),
  ('khan-academy', 'epic', 'divulgacion', 'ana', array[]::text[], 'Khan Academy', 2008),
  ('liga-matematica-iii-edicion', 'epic', 'anem', 'anem', array[]::text[], 'Liga Matemática, III Edición', 2025),
  ('liga-matematica-iv-edicion', 'epic', 'anem', 'anem', array[]::text[], 'Liga Matemática, IV Edición', 2026),
  ('dario-fuenmayor-catalani', 'epic', 'anem', 'anem', array['jda-2026']::text[], 'Darío Fuenmayor Catalani', null),
  ('jorge-rico-esteban', 'epic', 'anem', 'anem', array['jda-2026', 'jda-2025', 'comite-enem']::text[], 'Jorge Rico Esteban', null),
  ('juan-francisco-trinidad-navarro', 'epic', 'anem', 'anem', array['jda-2026']::text[], 'Juan Francisco Trinidad Navarro', null),
  ('noel-torella-romero', 'epic', 'anem', 'anem', array['jda-2026']::text[], 'Noel Torella Romero', null),
  ('pelayo-herrero-antolin', 'epic', 'anem', 'anem', array['jda-2026', 'jda-2025']::text[], 'Pelayo Herrero Antolín', null),
  ('lucas-senande-lopez', 'epic', 'anem', 'anem', array['jda-2026']::text[], 'Lucas Senande López', null),
  ('aniceto-campos-aragones', 'epic', 'anem', 'anem', array['jda-2026']::text[], 'Aniceto Campos Aragonés', null),
  ('alejandro-pousa-alonso', 'epic', 'anem', 'anem', array['jda-2026', 'jda-2025', 'comite-liga']::text[], 'Alejandro Pousa Alonso', null),
  ('adrian-montoya-pavon', 'epic', 'anem', 'anem', array['jda-2026', 'jda-2025']::text[], 'Adrián Montoya Pavón', null),
  ('alvaro-monteagudo-vicente', 'epic', 'anem', 'anem', array['jda-2026', 'comite-enem']::text[], 'Álvaro Monteagudo Vicente', null),
  ('lucia-qin-perera-grana', 'epic', 'anem', 'anem', array['comite-liga']::text[], 'Lucía Qin Perera Graña', null),
  ('diego-gonzalez-lozano', 'epic', 'anem', 'anem', array['comite-liga']::text[], 'Diego González Lozano', null),
  ('juan-perez-guerra', 'epic', 'anem', 'anem', array['comite-liga']::text[], 'Juan Pérez Guerra', null),
  ('inacio-suarez-camina', 'epic', 'anem', 'anem', array['comite-liga']::text[], 'Inácio Suárez Camiña', null),
  ('francisco-guevara-ortiz', 'epic', 'anem', 'anem', array['comite-liga']::text[], 'Francisco Guevara Ortiz', null),
  ('marc-girona', 'epic', 'anem', 'anem', array['comite-enem']::text[], 'Marc Girona', null),
  ('xavi-gonzalez', 'epic', 'anem', 'anem', array['comite-enem']::text[], 'Xavi González', null),
  ('elena-lin-moreno', 'epic', 'anem', 'anem', array['comite-enem']::text[], 'Elena Lin Moreno', null),
  ('vicent-anton', 'epic', 'anem', 'anem', array['comite-enem']::text[], 'Vicent Antón', null),
  ('alicia-canuto', 'epic', 'anem', 'anem', array['comite-enem']::text[], 'Alicia Canuto', null),
  ('laia-girona', 'epic', 'anem', 'anem', array['comite-enem']::text[], 'Laia Girona', null),
  ('diana-gukasova', 'epic', 'anem', 'anem', array['comite-enem']::text[], 'Diana Gukasova', null),
  ('maria-gonzalez-garcia', 'epic', 'anem', 'anem', array['jda-2025']::text[], 'María González García', null),
  ('adrian-toledo-martinez', 'epic', 'anem', 'anem', array['jda-2025']::text[], 'Adrián Toledo Martínez', null),
  ('ibai-otero-gomez', 'epic', 'anem', 'anem', array['jda-2025']::text[], 'Ibai Otero Gómez', null),
  ('maria-ruiz-de-temino-martin', 'epic', 'anem', 'anem', array['jda-2025']::text[], 'María Ruiz de Temiño Martín', null),
  ('fabricio-alessandro-olivos-hernandez', 'epic', 'anem', 'anem', array['jda-2025']::text[], 'Fabricio Alessandro Olivos Hernández', null),
  ('tales-de-mileto', 'ultrarare', 'matematicos', 'geo', array[]::text[], 'Tales de Mileto', null),
  ('apolonio-de-perga', 'ultrarare', 'matematicos', 'geo', array[]::text[], 'Apolonio de Perga', null),
  ('diofanto', 'ultrarare', 'matematicos', 'num', array[]::text[], 'Diofanto', null),
  ('eratostenes', 'ultrarare', 'matematicos', 'num', array[]::text[], 'Eratóstenes', null),
  ('brahmagupta', 'ultrarare', 'matematicos', 'num', array[]::text[], 'Brahmagupta', 598),
  ('aryabhata', 'ultrarare', 'matematicos', 'geo', array[]::text[], 'Aryabhata', 476),
  ('madhava-de-sangamagrama', 'ultrarare', 'matematicos', 'ana', array[]::text[], 'Madhava de Sangamagrama', null),
  ('liu-hui', 'ultrarare', 'matematicos', 'geo', array[]::text[], 'Liu Hui', null),
  ('omar-jayam', 'ultrarare', 'matematicos', 'alg', array[]::text[], 'Omar Jayam', 1048),
  ('leonardo-de-pisa-fibonacci', 'ultrarare', 'matematicos', 'num', array[]::text[], 'Leonardo de Pisa, Fibonacci', null),
  ('gerolamo-cardano', 'ultrarare', 'matematicos', 'alg', array[]::text[], 'Gerolamo Cardano', 1501),
  ('francois-viete', 'ultrarare', 'matematicos', 'alg', array[]::text[], 'François Viète', 1540),
  ('john-napier', 'ultrarare', 'matematicos', 'ana', array[]::text[], 'John Napier', 1550),
  ('jakob-bernoulli', 'ultrarare', 'matematicos', 'pro', array[]::text[], 'Jakob Bernoulli', 1655),
  ('johann-bernoulli', 'ultrarare', 'matematicos', 'ana', array[]::text[], 'Johann Bernoulli', 1667),
  ('jean-le-rond-d-alembert', 'ultrarare', 'matematicos', 'ana', array[]::text[], 'Jean le Rond d''Alembert', 1717),
  ('joseph-fourier', 'ultrarare', 'matematicos', 'ana', array[]::text[], 'Joseph Fourier', 1768),
  ('adrien-marie-legendre', 'ultrarare', 'matematicos', 'num', array[]::text[], 'Adrien-Marie Legendre', 1752),
  ('sophie-germain', 'ultrarare', 'matematicos', 'num', array[]::text[], 'Sophie Germain', 1776),
  ('carl-gustav-jacobi', 'ultrarare', 'matematicos', 'ana', array[]::text[], 'Carl Gustav Jacobi', 1804),
  ('peter-gustav-lejeune-dirichlet', 'ultrarare', 'matematicos', 'num', array[]::text[], 'Peter Gustav Lejeune Dirichlet', 1805),
  ('william-rowan-hamilton', 'ultrarare', 'matematicos', 'alg', array[]::text[], 'William Rowan Hamilton', 1805),
  ('nikolai-lobachevski', 'ultrarare', 'matematicos', 'geo', array[]::text[], 'Nikolái Lobachevski', 1792),
  ('janos-bolyai', 'ultrarare', 'matematicos', 'geo', array[]::text[], 'János Bolyai', 1802),
  ('karl-weierstrass', 'ultrarare', 'matematicos', 'ana', array[]::text[], 'Karl Weierstrass', 1815),
  ('arthur-cayley', 'ultrarare', 'matematicos', 'alg', array[]::text[], 'Arthur Cayley', 1821),
  ('george-boole', 'ultrarare', 'matematicos', 'log', array[]::text[], 'George Boole', 1815),
  ('ada-lovelace', 'ultrarare', 'matematicos', 'apl', array[]::text[], 'Ada Lovelace', 1815),
  ('richard-dedekind', 'ultrarare', 'matematicos', 'alg', array[]::text[], 'Richard Dedekind', 1831),
  ('felix-klein', 'ultrarare', 'matematicos', 'geo', array[]::text[], 'Felix Klein', 1849),
  ('sophus-lie', 'ultrarare', 'matematicos', 'alg', array[]::text[], 'Sophus Lie', 1842),
  ('gottlob-frege', 'ultrarare', 'matematicos', 'log', array[]::text[], 'Gottlob Frege', 1848),
  ('giuseppe-peano', 'ultrarare', 'matematicos', 'log', array[]::text[], 'Giuseppe Peano', 1858),
  ('jacques-hadamard', 'ultrarare', 'matematicos', 'ana', array[]::text[], 'Jacques Hadamard', 1865),
  ('elie-cartan', 'ultrarare', 'matematicos', 'geo', array[]::text[], 'Élie Cartan', 1869),
  ('henri-lebesgue', 'ultrarare', 'matematicos', 'ana', array[]::text[], 'Henri Lebesgue', 1875),
  ('g-h-hardy', 'ultrarare', 'matematicos', 'num', array[]::text[], 'G. H. Hardy', 1877),
  ('bertrand-russell', 'ultrarare', 'matematicos', 'log', array[]::text[], 'Bertrand Russell', 1872),
  ('hermann-weyl', 'ultrarare', 'matematicos', 'geo', array[]::text[], 'Hermann Weyl', 1885),
  ('stefan-banach', 'ultrarare', 'matematicos', 'ana', array[]::text[], 'Stefan Banach', 1892),
  ('alfred-tarski', 'ultrarare', 'matematicos', 'log', array[]::text[], 'Alfred Tarski', 1901),
  ('andre-weil', 'ultrarare', 'matematicos', 'num', array[]::text[], 'André Weil', 1906),
  ('jean-pierre-serre', 'ultrarare', 'matematicos', 'alg', array[]::text[], 'Jean-Pierre Serre', 1926),
  ('claude-shannon', 'ultrarare', 'matematicos', 'apl', array[]::text[], 'Claude Shannon', 1916),
  ('john-nash', 'ultrarare', 'matematicos', 'apl', array[]::text[], 'John Nash', 1928),
  ('paul-cohen', 'ultrarare', 'matematicos', 'log', array[]::text[], 'Paul Cohen', 1934),
  ('michael-atiyah', 'ultrarare', 'matematicos', 'top', array[]::text[], 'Michael Atiyah', 1929),
  ('robert-langlands', 'ultrarare', 'matematicos', 'num', array[]::text[], 'Robert Langlands', 1936),
  ('john-horton-conway', 'ultrarare', 'matematicos', 'com', array[]::text[], 'John Horton Conway', 1937),
  ('william-thurston', 'ultrarare', 'matematicos', 'top', array[]::text[], 'William Thurston', 1946),
  ('benoit-mandelbrot', 'ultrarare', 'matematicos', 'din', array[]::text[], 'Benoît Mandelbrot', 1924),
  ('edward-witten', 'ultrarare', 'matematicos', 'apl', array[]::text[], 'Edward Witten', 1951),
  ('maryna-viazovska', 'ultrarare', 'matematicos', 'num', array[]::text[], 'Maryna Viazovska', 1984),
  ('thomas-joannes-stieltjes', 'ultrarare', 'matematicos', 'ana', array[]::text[], 'Thomas Joannes Stieltjes', 1856),
  ('carl-runge', 'ultrarare', 'matematicos', 'apl', array[]::text[], 'Carl Runge', 1856),
  ('pierre-fatou', 'ultrarare', 'matematicos', 'ana', array[]::text[], 'Pierre Fatou', 1878),
  ('witold-hurewicz', 'ultrarare', 'matematicos', 'top', array[]::text[], 'Witold Hurewicz', 1904),
  ('samuel-eilenberg', 'ultrarare', 'matematicos', 'top', array[]::text[], 'Samuel Eilenberg', 1913),
  ('saunders-mac-lane', 'ultrarare', 'matematicos', 'alg', array[]::text[], 'Saunders Mac Lane', 1909),
  ('laurent-schwartz', 'ultrarare', 'matematicos', 'ana', array[]::text[], 'Laurent Schwartz', 1915),
  ('serguei-sobolev', 'ultrarare', 'matematicos', 'ana', array[]::text[], 'Serguéi Sóbolev', 1908),
  ('jean-leray', 'ultrarare', 'matematicos', 'ana', array[]::text[], 'Jean Leray', 1906),
  ('henri-cartan', 'ultrarare', 'matematicos', 'alg', array[]::text[], 'Henri Cartan', 1904),
  ('georges-de-rham', 'ultrarare', 'matematicos', 'top', array[]::text[], 'Georges de Rham', 1903),
  ('hassler-whitney', 'ultrarare', 'matematicos', 'top', array[]::text[], 'Hassler Whitney', 1907),
  ('richard-hamilton', 'ultrarare', 'matematicos', 'geo', array[]::text[], 'Richard Hamilton', 1943),
  ('vaughan-jones', 'ultrarare', 'matematicos', 'top', array[]::text[], 'Vaughan Jones', 1952),
  ('vladimir-voevodski', 'ultrarare', 'matematicos', 'alg', array[]::text[], 'Vladímir Voevodski', 1966),
  ('alain-connes', 'ultrarare', 'matematicos', 'geo', array[]::text[], 'Alain Connes', 1947),
  ('barry-mazur', 'ultrarare', 'matematicos', 'num', array[]::text[], 'Barry Mazur', 1937),
  ('saharon-shelah', 'ultrarare', 'matematicos', 'log', array[]::text[], 'Saharon Shelah', 1945),
  ('jean-bourgain', 'ultrarare', 'matematicos', 'ana', array[]::text[], 'Jean Bourgain', 1954),
  ('maxim-kontsevich', 'ultrarare', 'matematicos', 'geo', array[]::text[], 'Maxim Kontsevich', 1964),
  ('cathleen-morawetz', 'ultrarare', 'matematicos', 'ana', array[]::text[], 'Cathleen Morawetz', 1923),
  ('timothy-gowers', 'ultrarare', 'matematicos', 'com', array[]::text[], 'Timothy Gowers', 1963),
  ('richard-borcherds', 'ultrarare', 'matematicos', 'alg', array[]::text[], 'Richard Borcherds', 1959),
  ('michael-freedman', 'ultrarare', 'matematicos', 'top', array[]::text[], 'Michael Freedman', 1951),
  ('avi-wigderson', 'ultrarare', 'matematicos', 'log', array[]::text[], 'Avi Wigderson', 1956),
  ('tony-hoare', 'ultrarare', 'matematicos', 'log', array[]::text[], 'Tony Hoare', 1934),
  ('hillel-furstenberg', 'ultrarare', 'matematicos', 'din', array[]::text[], 'Hillel Furstenberg', 1935),
  ('wendelin-werner', 'ultrarare', 'matematicos', 'pro', array[]::text[], 'Wendelin Werner', 1968),
  ('teorema-del-valor-medio', 'ultrarare', 'teoremas', 'ana', array[]::text[], 'Teorema del valor medio', null),
  ('teorema-de-taylor', 'ultrarare', 'teoremas', 'ana', array[]::text[], 'Teorema de Taylor', 1715),
  ('teorema-de-bayes', 'ultrarare', 'teoremas', 'pro', array[]::text[], 'Teorema de Bayes', 1763),
  ('ley-de-los-grandes-numeros', 'ultrarare', 'teoremas', 'pro', array[]::text[], 'Ley de los grandes números', 1713),
  ('teorema-del-punto-fijo-de-brouwer', 'ultrarare', 'teoremas', 'top', array[]::text[], 'Teorema del punto fijo de Brouwer', 1911),
  ('teorema-del-punto-fijo-de-banach', 'ultrarare', 'teoremas', 'ana', array[]::text[], 'Teorema del punto fijo de Banach', 1922),
  ('teorema-de-la-bola-peluda', 'ultrarare', 'teoremas', 'top', array[]::text[], 'Teorema de la bola peluda', 1885),
  ('teorema-de-hahn-banach', 'ultrarare', 'teoremas', 'ana', array[]::text[], 'Teorema de Hahn-Banach', 1927),
  ('teorema-espectral', 'ultrarare', 'teoremas', 'alg', array[]::text[], 'Teorema espectral', null),
  ('teorema-de-liouville', 'ultrarare', 'teoremas', 'ana', array[]::text[], 'Teorema de Liouville', 1844),
  ('teorema-de-la-aplicacion-de-riemann', 'ultrarare', 'teoremas', 'ana', array[]::text[], 'Teorema de la aplicación de Riemann', 1851),
  ('formula-integral-de-cauchy', 'ultrarare', 'teoremas', 'ana', array[]::text[], 'Fórmula integral de Cauchy', 1831),
  ('teorema-chino-del-resto', 'ultrarare', 'teoremas', 'num', array[]::text[], 'Teorema chino del resto', null),
  ('pequeno-teorema-de-fermat', 'ultrarare', 'teoremas', 'num', array[]::text[], 'Pequeño teorema de Fermat', 1640),
  ('teorema-de-los-cuatro-cuadrados-de-lagrange', 'ultrarare', 'teoremas', 'num', array[]::text[], 'Teorema de los cuatro cuadrados de Lagrange', 1770),
  ('teorema-de-dirichlet-sobre-progresiones', 'ultrarare', 'teoremas', 'num', array[]::text[], 'Teorema de Dirichlet sobre progresiones', 1837),
  ('problema-de-basilea', 'ultrarare', 'teoremas', 'ana', array[]::text[], 'Problema de Basilea', 1734),
  ('formula-de-euler-para-poliedros', 'ultrarare', 'teoremas', 'top', array[]::text[], 'Fórmula de Euler para poliedros', 1758),
  ('teorema-de-la-curva-de-jordan', 'ultrarare', 'teoremas', 'top', array[]::text[], 'Teorema de la curva de Jordan', 1887),
  ('teorema-de-los-ceros-de-hilbert', 'ultrarare', 'teoremas', 'alg', array[]::text[], 'Teorema de los ceros de Hilbert', 1893),
  ('teorema-de-la-base-de-hilbert', 'ultrarare', 'teoremas', 'alg', array[]::text[], 'Teorema de la base de Hilbert', 1890),
  ('teoremas-de-sylow', 'ultrarare', 'teoremas', 'alg', array[]::text[], 'Teoremas de Sylow', 1872),
  ('teorema-de-feit-thompson', 'ultrarare', 'teoremas', 'alg', array[]::text[], 'Teorema de Feit-Thompson', 1963),
  ('teorema-de-cantor-bernstein-schroder', 'ultrarare', 'teoremas', 'log', array[]::text[], 'Teorema de Cantor-Bernstein-Schröder', null),
  ('teorema-de-completitud-de-godel', 'ultrarare', 'teoremas', 'log', array[]::text[], 'Teorema de completitud de Gödel', 1929),
  ('teorema-de-indefinibilidad-de-tarski', 'ultrarare', 'teoremas', 'log', array[]::text[], 'Teorema de indefinibilidad de Tarski', 1933),
  ('teorema-de-ramsey', 'ultrarare', 'teoremas', 'com', array[]::text[], 'Teorema de Ramsey', 1930),
  ('teorema-de-szemeredi', 'ultrarare', 'teoremas', 'com', array[]::text[], 'Teorema de Szemerédi', 1975),
  ('teorema-de-imposibilidad-de-arrow', 'ultrarare', 'teoremas', 'apl', array[]::text[], 'Teorema de imposibilidad de Arrow', 1951),
  ('teorema-de-nash', 'ultrarare', 'teoremas', 'apl', array[]::text[], 'Teorema de Nash', 1950),
  ('teorema-minimax', 'ultrarare', 'teoremas', 'apl', array[]::text[], 'Teorema minimax', 1928),
  ('teorema-de-muestreo-de-nyquist-shannon', 'ultrarare', 'teoremas', 'apl', array[]::text[], 'Teorema de muestreo de Nyquist-Shannon', 1949),
  ('teorema-de-codificacion-de-canal-de-shannon', 'ultrarare', 'teoremas', 'apl', array[]::text[], 'Teorema de codificación de canal de Shannon', 1948),
  ('trascendencia-de-pi', 'ultrarare', 'teoremas', 'num', array[]::text[], 'Trascendencia de π', 1882),
  ('irracionalidad-de-la-raiz-de-2', 'ultrarare', 'teoremas', 'num', array[]::text[], 'Irracionalidad de la raíz de 2', null),
  ('teorema-de-la-funcion-inversa', 'ultrarare', 'teoremas', 'ana', array[]::text[], 'Teorema de la función inversa', null),
  ('teorema-de-gelfond-schneider', 'ultrarare', 'teoremas', 'num', array[]::text[], 'Teorema de Gelfond-Schneider', 1934),
  ('teorema-del-panal', 'ultrarare', 'teoremas', 'geo', array[]::text[], 'Teorema del panal', 1999),
  ('conjetura-de-kepler', 'ultrarare', 'teoremas', 'geo', array[]::text[], 'Conjetura de Kepler', 1998),
  ('empaquetamiento-de-esferas-en-dimension-8', 'ultrarare', 'teoremas', 'geo', array[]::text[], 'Empaquetamiento de esferas en dimensión 8', 2016),
  ('teorema-de-zhang-sobre-huecos-entre-primos', 'ultrarare', 'teoremas', 'num', array[]::text[], 'Teorema de Zhang sobre huecos entre primos', 2013),
  ('lema-de-riemann-lebesgue', 'ultrarare', 'teoremas', 'ana', array[]::text[], 'Lema de Riemann-Lebesgue', 1854),
  ('teorema-de-la-aplicacion-abierta', 'ultrarare', 'teoremas', 'ana', array[]::text[], 'Teorema de la aplicación abierta', 1929),
  ('teorema-de-la-grafica-cerrada', 'ultrarare', 'teoremas', 'ana', array[]::text[], 'Teorema de la gráfica cerrada', 1932),
  ('principio-de-acotacion-uniforme', 'ultrarare', 'teoremas', 'ana', array[]::text[], 'Principio de acotación uniforme', 1927),
  ('teorema-de-banach-alaoglu', 'ultrarare', 'teoremas', 'ana', array[]::text[], 'Teorema de Banach-Alaoglu', 1940),
  ('teorema-de-plancherel', 'ultrarare', 'teoremas', 'ana', array[]::text[], 'Teorema de Plancherel', 1910),
  ('teorema-de-carleson', 'ultrarare', 'teoremas', 'ana', array[]::text[], 'Teorema de Carleson', 1966),
  ('teorema-de-arzela-ascoli', 'ultrarare', 'teoremas', 'ana', array[]::text[], 'Teorema de Arzelà-Ascoli', 1884),
  ('teorema-de-stone-weierstrass', 'ultrarare', 'teoremas', 'ana', array[]::text[], 'Teorema de Stone-Weierstrass', 1937),
  ('teorema-grande-de-picard', 'ultrarare', 'teoremas', 'ana', array[]::text[], 'Teorema grande de Picard', 1879),
  ('principio-del-modulo-maximo', 'ultrarare', 'teoremas', 'ana', array[]::text[], 'Principio del módulo máximo', null),
  ('teorema-de-rouche', 'ultrarare', 'teoremas', 'ana', array[]::text[], 'Teorema de Rouché', 1862),
  ('desigualdad-de-sobolev', 'ultrarare', 'teoremas', 'ana', array[]::text[], 'Desigualdad de Sobolev', 1938),
  ('teorema-de-lax-milgram', 'ultrarare', 'teoremas', 'ana', array[]::text[], 'Teorema de Lax-Milgram', 1954),
  ('teorema-de-cauchy-kovalevskaya', 'ultrarare', 'teoremas', 'ana', array[]::text[], 'Teorema de Cauchy-Kovalévskaya', 1875),
  ('principio-de-incertidumbre', 'ultrarare', 'teoremas', 'ana', array[]::text[], 'Principio de incertidumbre', 1927),
  ('teorema-de-gauss-lucas', 'ultrarare', 'teoremas', 'ana', array[]::text[], 'Teorema de Gauss-Lucas', 1874),
  ('teorema-de-la-estructura-de-los-grupos-abelianos', 'ultrarare', 'teoremas', 'alg', array[]::text[], 'Teorema de la estructura de los grupos abelianos', 1870),
  ('teorema-de-jordan-holder', 'ultrarare', 'teoremas', 'alg', array[]::text[], 'Teorema de Jordan-Hölder', 1869),
  ('teorema-de-burnside', 'ultrarare', 'teoremas', 'alg', array[]::text[], 'Teorema de Burnside', 1904),
  ('teorema-pequeno-de-wedderburn', 'ultrarare', 'teoremas', 'alg', array[]::text[], 'Teorema pequeño de Wedderburn', 1905),
  ('teorema-de-frobenius-sobre-algebras-de-division', 'ultrarare', 'teoremas', 'alg', array[]::text[], 'Teorema de Frobenius sobre álgebras de división', 1877),
  ('lema-de-schur', 'ultrarare', 'teoremas', 'alg', array[]::text[], 'Lema de Schur', 1905),
  ('teorema-de-maschke', 'ultrarare', 'teoremas', 'alg', array[]::text[], 'Teorema de Maschke', 1898),
  ('teorema-de-luroth', 'ultrarare', 'teoremas', 'alg', array[]::text[], 'Teorema de Lüroth', 1876),
  ('teorema-de-mordell-weil', 'ultrarare', 'teoremas', 'num', array[]::text[], 'Teorema de Mordell-Weil', 1922),
  ('teorema-de-mazur', 'ultrarare', 'teoremas', 'num', array[]::text[], 'Teorema de Mazur', 1977),
  ('teorema-de-roth', 'ultrarare', 'teoremas', 'num', array[]::text[], 'Teorema de Roth', 1955),
  ('teorema-de-las-unidades-de-dirichlet', 'ultrarare', 'teoremas', 'num', array[]::text[], 'Teorema de las unidades de Dirichlet', 1846),
  ('teorema-de-kronecker-weber', 'ultrarare', 'teoremas', 'num', array[]::text[], 'Teorema de Kronecker-Weber', 1853),
  ('teorema-de-los-numeros-poligonales', 'ultrarare', 'teoremas', 'num', array[]::text[], 'Teorema de los números poligonales', 1813),
  ('conjetura-debil-de-goldbach', 'ultrarare', 'teoremas', 'num', array[]::text[], 'Conjetura débil de Goldbach', 2013),
  ('teorema-de-chen', 'ultrarare', 'teoremas', 'num', array[]::text[], 'Teorema de Chen', 1973),
  ('teorema-de-hurewicz', 'ultrarare', 'teoremas', 'top', array[]::text[], 'Teorema de Hurewicz', 1935),
  ('dualidad-de-poincare', 'ultrarare', 'teoremas', 'top', array[]::text[], 'Dualidad de Poincaré', 1895),
  ('sucesion-de-mayer-vietoris', 'ultrarare', 'teoremas', 'top', array[]::text[], 'Sucesión de Mayer-Vietoris', 1929),
  ('teorema-de-poincare-hopf', 'ultrarare', 'teoremas', 'top', array[]::text[], 'Teorema de Poincaré-Hopf', 1885),
  ('teorema-de-inmersion-de-whitney', 'ultrarare', 'teoremas', 'top', array[]::text[], 'Teorema de inmersión de Whitney', 1944),
  ('teorema-de-tijonov', 'ultrarare', 'teoremas', 'top', array[]::text[], 'Teorema de Tíjonov', 1930),
  ('eversion-de-la-esfera', 'ultrarare', 'teoremas', 'top', array[]::text[], 'Eversión de la esfera', 1957),
  ('teorema-de-la-esfera', 'ultrarare', 'teoremas', 'geo', array[]::text[], 'Teorema de la esfera', 1960),
  ('teorema-de-bonnet-myers', 'ultrarare', 'teoremas', 'geo', array[]::text[], 'Teorema de Bonnet-Myers', 1941),
  ('teorema-de-cartan-hadamard', 'ultrarare', 'teoremas', 'geo', array[]::text[], 'Teorema de Cartan-Hadamard', 1898),
  ('teorema-de-hilbert-sobre-superficies', 'ultrarare', 'teoremas', 'geo', array[]::text[], 'Teorema de Hilbert sobre superficies', 1901),
  ('teorema-de-bezout', 'ultrarare', 'teoremas', 'geo', array[]::text[], 'Teorema de Bézout', 1779),
  ('las-27-rectas-de-una-superficie-cubica', 'ultrarare', 'teoremas', 'geo', array[]::text[], 'Las 27 rectas de una superficie cúbica', 1849),
  ('teorema-de-gromov-sobre-crecimiento', 'ultrarare', 'teoremas', 'geo', array[]::text[], 'Teorema de Gromov sobre crecimiento', 1981),
  ('teorema-de-wagner', 'ultrarare', 'teoremas', 'com', array[]::text[], 'Teorema de Wagner', 1937),
  ('teorema-de-robertson-seymour', 'ultrarare', 'teoremas', 'com', array[]::text[], 'Teorema de Robertson-Seymour', 1983),
  ('teorema-de-enumeracion-de-polya', 'ultrarare', 'teoremas', 'com', array[]::text[], 'Teorema de enumeración de Pólya', 1927),
  ('lema-local-de-lovasz', 'ultrarare', 'teoremas', 'com', array[]::text[], 'Lema local de Lovász', 1975),
  ('teorema-de-los-grafos-perfectos', 'ultrarare', 'teoremas', 'com', array[]::text[], 'Teorema de los grafos perfectos', 1972),
  ('lema-de-borel-cantelli', 'ultrarare', 'teoremas', 'pro', array[]::text[], 'Lema de Borel-Cantelli', 1909),
  ('ley-cero-uno-de-kolmogorov', 'ultrarare', 'teoremas', 'pro', array[]::text[], 'Ley cero-uno de Kolmogórov', 1933),
  ('lema-de-ito', 'ultrarare', 'teoremas', 'pro', array[]::text[], 'Lema de Itô', 1951),
  ('ley-del-logaritmo-iterado', 'ultrarare', 'teoremas', 'pro', array[]::text[], 'Ley del logaritmo iterado', 1924),
  ('desigualdad-de-chernoff', 'ultrarare', 'teoremas', 'pro', array[]::text[], 'Desigualdad de Chernoff', 1952),
  ('teorema-de-rice', 'ultrarare', 'teoremas', 'log', array[]::text[], 'Teorema de Rice', 1951),
  ('teorema-de-cook-levin', 'ultrarare', 'teoremas', 'log', array[]::text[], 'Teorema de Cook-Levin', 1971),
  ('teorema-de-goodstein', 'ultrarare', 'teoremas', 'log', array[]::text[], 'Teorema de Goodstein', 1944),
  ('teorema-de-hartman-grobman', 'ultrarare', 'teoremas', 'din', array[]::text[], 'Teorema de Hartman-Grobman', 1959),
  ('teorema-de-sharkovski', 'ultrarare', 'teoremas', 'din', array[]::text[], 'Teorema de Sharkovski', 1964),
  ('teorema-de-liouville-sobre-el-espacio-de-fases', 'ultrarare', 'teoremas', 'din', array[]::text[], 'Teorema de Liouville sobre el espacio de fases', 1838),
  ('teorema-de-aproximacion-universal', 'ultrarare', 'teoremas', 'apl', array[]::text[], 'Teorema de aproximación universal', 1989),
  ('teorema-de-polya-del-paseo-aleatorio', 'ultrarare', 'teoremas', 'pro', array[]::text[], 'Teorema de Pólya del paseo aleatorio', 1921),
  ('teorema-de-la-sensibilidad', 'ultrarare', 'teoremas', 'com', array[]::text[], 'Teorema de la sensibilidad', 2019),
  ('teorema-de-paris-harrington', 'ultrarare', 'teoremas', 'log', array[]::text[], 'Teorema de Paris-Harrington', 1977),
  ('hidra-de-kirby-paris', 'ultrarare', 'teoremas', 'log', array[]::text[], 'Hidra de Kirby-Paris', 1982),
  ('teorema-de-marden', 'ultrarare', 'teoremas', 'geo', array[]::text[], 'Teorema de Marden', 1864),
  ('limite', 'ultrarare', 'definiciones', 'ana', array[]::text[], 'Límite', null),
  ('axioma-de-eleccion', 'ultrarare', 'definiciones', 'log', array[]::text[], 'Axioma de elección', 1904),
  ('axiomas-zfc', 'ultrarare', 'definiciones', 'log', array[]::text[], 'Axiomas ZFC', 1908),
  ('espacio-de-hilbert', 'ultrarare', 'definiciones', 'ana', array[]::text[], 'Espacio de Hilbert', null),
  ('espacio-vectorial', 'ultrarare', 'definiciones', 'alg', array[]::text[], 'Espacio vectorial', 1888),
  ('categoria', 'ultrarare', 'definiciones', 'alg', array[]::text[], 'Categoría', 1945),
  ('curva-eliptica', 'ultrarare', 'definiciones', 'num', array[]::text[], 'Curva elíptica', null),
  ('forma-modular', 'ultrarare', 'definiciones', 'num', array[]::text[], 'Forma modular', null),
  ('numero-primo', 'ultrarare', 'definiciones', 'num', array[]::text[], 'Número primo', null),
  ('numero-complejo', 'ultrarare', 'definiciones', 'alg', array[]::text[], 'Número complejo', null),
  ('cuaterniones', 'ultrarare', 'definiciones', 'alg', array[]::text[], 'Cuaterniones', 1843),
  ('octoniones', 'ultrarare', 'definiciones', 'alg', array[]::text[], 'Octoniones', 1843),
  ('cinta-de-mobius', 'ultrarare', 'definiciones', 'top', array[]::text[], 'Cinta de Möbius', 1858),
  ('botella-de-klein', 'ultrarare', 'definiciones', 'top', array[]::text[], 'Botella de Klein', 1882),
  ('homologia', 'ultrarare', 'definiciones', 'top', array[]::text[], 'Homología', null),
  ('grupo-fundamental', 'ultrarare', 'definiciones', 'top', array[]::text[], 'Grupo fundamental', 1895),
  ('grupo-de-lie', 'ultrarare', 'definiciones', 'alg', array[]::text[], 'Grupo de Lie', null),
  ('tensor-de-curvatura-de-riemann', 'ultrarare', 'definiciones', 'geo', array[]::text[], 'Tensor de curvatura de Riemann', 1854),
  ('integral-de-lebesgue', 'ultrarare', 'definiciones', 'ana', array[]::text[], 'Integral de Lebesgue', 1902),
  ('distribucion-normal', 'ultrarare', 'definiciones', 'pro', array[]::text[], 'Distribución normal', 1733),
  ('atractor-de-lorenz', 'ultrarare', 'definiciones', 'din', array[]::text[], 'Atractor de Lorenz', 1963),
  ('fractal', 'ultrarare', 'definiciones', 'din', array[]::text[], 'Fractal', 1975),
  ('funcion-gamma', 'ultrarare', 'definiciones', 'ana', array[]::text[], 'Función gamma', 1729),
  ('ecuacion-de-schrodinger', 'ultrarare', 'definiciones', 'apl', array[]::text[], 'Ecuación de Schrödinger', 1926),
  ('ecuaciones-de-maxwell', 'ultrarare', 'definiciones', 'apl', array[]::text[], 'Ecuaciones de Maxwell', 1865),
  ('ecuaciones-de-campo-de-einstein', 'ultrarare', 'definiciones', 'apl', array[]::text[], 'Ecuaciones de campo de Einstein', 1915),
  ('numeros-p-adicos', 'ultrarare', 'definiciones', 'num', array[]::text[], 'Números p-ádicos', 1897),
  ('numero-de-graham', 'ultrarare', 'definiciones', 'com', array[]::text[], 'Número de Graham', 1977),
  ('numero-trascendente', 'ultrarare', 'definiciones', 'num', array[]::text[], 'Número trascendente', 1844),
  ('convergencia-uniforme', 'ultrarare', 'definiciones', 'ana', array[]::text[], 'Convergencia uniforme', null),
  ('espacio-dual', 'ultrarare', 'definiciones', 'ana', array[]::text[], 'Espacio dual', null),
  ('espacios-lp', 'ultrarare', 'definiciones', 'ana', array[]::text[], 'Espacios Lᵖ', 1910),
  ('medida-de-lebesgue', 'ultrarare', 'definiciones', 'ana', array[]::text[], 'Medida de Lebesgue', 1902),
  ('integral-de-riemann-stieltjes', 'ultrarare', 'definiciones', 'ana', array[]::text[], 'Integral de Riemann-Stieltjes', 1894),
  ('distribucion-o-funcion-generalizada', 'ultrarare', 'definiciones', 'ana', array[]::text[], 'Distribución o función generalizada', 1945),
  ('funcion-de-weierstrass', 'ultrarare', 'definiciones', 'ana', array[]::text[], 'Función de Weierstrass', 1872),
  ('algebra-de-lie', 'ultrarare', 'definiciones', 'alg', array[]::text[], 'Álgebra de Lie', null),
  ('representacion-de-un-grupo', 'ultrarare', 'definiciones', 'alg', array[]::text[], 'Representación de un grupo', 1896),
  ('grupo-simple', 'ultrarare', 'definiciones', 'alg', array[]::text[], 'Grupo simple', null),
  ('grupo-e8', 'ultrarare', 'definiciones', 'alg', array[]::text[], 'Grupo E₈', 1888),
  ('cuaterniones-de-hurwitz', 'ultrarare', 'definiciones', 'alg', array[]::text[], 'Cuaterniones de Hurwitz', 1919),
  ('numero-de-lefschetz', 'ultrarare', 'definiciones', 'top', array[]::text[], 'Número de Lefschetz', 1926),
  ('cohomologia-de-de-rham', 'ultrarare', 'definiciones', 'top', array[]::text[], 'Cohomología de De Rham', 1931),
  ('espacio-recubridor', 'ultrarare', 'definiciones', 'top', array[]::text[], 'Espacio recubridor', null),
  ('grupos-de-homotopia-superiores', 'ultrarare', 'definiciones', 'top', array[]::text[], 'Grupos de homotopía superiores', null),
  ('fibrado-de-hopf', 'ultrarare', 'definiciones', 'top', array[]::text[], 'Fibrado de Hopf', 1931),
  ('fibrado-vectorial', 'ultrarare', 'definiciones', 'geo', array[]::text[], 'Fibrado vectorial', null),
  ('esfera-exotica', 'ultrarare', 'definiciones', 'top', array[]::text[], 'Esfera exótica', 1956),
  ('k-teoria', 'ultrarare', 'definiciones', 'top', array[]::text[], 'K-teoría', null),
  ('curvatura-de-ricci', 'ultrarare', 'definiciones', 'geo', array[]::text[], 'Curvatura de Ricci', null),
  ('flujo-de-ricci', 'ultrarare', 'definiciones', 'geo', array[]::text[], 'Flujo de Ricci', 1982),
  ('conexion-de-levi-civita', 'ultrarare', 'definiciones', 'geo', array[]::text[], 'Conexión de Levi-Civita', 1917),
  ('forma-diferencial', 'ultrarare', 'definiciones', 'geo', array[]::text[], 'Forma diferencial', 1899),
  ('variedad-algebraica', 'ultrarare', 'definiciones', 'geo', array[]::text[], 'Variedad algebraica', null),
  ('variedad-simplectica', 'ultrarare', 'definiciones', 'geo', array[]::text[], 'Variedad simpléctica', null),
  ('geometria-no-conmutativa', 'ultrarare', 'definiciones', 'geo', array[]::text[], 'Geometría no conmutativa', null),
  ('funcion-l', 'ultrarare', 'definiciones', 'num', array[]::text[], 'Función L', 1837),
  ('invariante-j', 'ultrarare', 'definiciones', 'num', array[]::text[], 'Invariante j', null),
  ('adeles', 'ultrarare', 'definiciones', 'num', array[]::text[], 'Adeles', null),
  ('numeros-surreales', 'ultrarare', 'definiciones', 'num', array[]::text[], 'Números surreales', null),
  ('numeros-hiperreales', 'ultrarare', 'definiciones', 'log', array[]::text[], 'Números hiperreales', 1960),
  ('forcing', 'ultrarare', 'definiciones', 'log', array[]::text[], 'Forcing', 1963),
  ('cardinal-inaccesible', 'ultrarare', 'definiciones', 'log', array[]::text[], 'Cardinal inaccesible', 1930),
  ('problema-np-completo', 'ultrarare', 'definiciones', 'log', array[]::text[], 'Problema NP-completo', 1971),
  ('complejidad-de-kolmogorov', 'ultrarare', 'definiciones', 'log', array[]::text[], 'Complejidad de Kolmogórov', 1965),
  ('caos', 'ultrarare', 'definiciones', 'din', array[]::text[], 'Caos', null),
  ('ecuacion-diferencial-estocastica', 'ultrarare', 'definiciones', 'pro', array[]::text[], 'Ecuación diferencial estocástica', null),
  ('transporte-optimo', 'ultrarare', 'definiciones', 'apl', array[]::text[], 'Transporte óptimo', 1781),
  ('calculo-de-variaciones', 'ultrarare', 'definiciones', 'ana', array[]::text[], 'Cálculo de variaciones', null),
  ('red-neuronal', 'ultrarare', 'definiciones', 'apl', array[]::text[], 'Red neuronal', 1943),
  ('espacio-perfectoide', 'ultrarare', 'definiciones', 'num', array[]::text[], 'Espacio perfectoide', 2012),
  ('motivo', 'ultrarare', 'definiciones', 'geo', array[]::text[], 'Motivo', null),
  ('atractor-de-rossler', 'ultrarare', 'definiciones', 'din', array[]::text[], 'Atractor de Rössler', 1976),
  ('mapa-de-henon', 'ultrarare', 'definiciones', 'din', array[]::text[], 'Mapa de Hénon', 1976),
  ('hormiga-de-langton', 'ultrarare', 'definiciones', 'din', array[]::text[], 'Hormiga de Langton', 1986),
  ('regla-30', 'ultrarare', 'definiciones', 'din', array[]::text[], 'Regla 30', 1983),
  ('algoritmo-de-shor', 'ultrarare', 'definiciones', 'num', array[]::text[], 'Algoritmo de Shor', 1994),
  ('curva-del-dragon', 'ultrarare', 'definiciones', 'geo', array[]::text[], 'Curva del dragón', 1966),
  ('esponja-de-menger', 'ultrarare', 'definiciones', 'top', array[]::text[], 'Esponja de Menger', 1926),
  ('gomboc', 'ultrarare', 'definiciones', 'geo', array[]::text[], 'Gömböc', 2006),
  ('poliedro-de-szilassi', 'ultrarare', 'definiciones', 'top', array[]::text[], 'Poliedro de Szilassi', 1977),
  ('poliedros-de-kepler-poinsot', 'ultrarare', 'definiciones', 'geo', array[]::text[], 'Poliedros de Kepler-Poinsot', 1619),
  ('constante-de-chaitin', 'ultrarare', 'definiciones', 'log', array[]::text[], 'Constante de Chaitin', 1975),
  ('conjetura-de-schanuel', 'ultrarare', 'conjeturas', 'num', array[]::text[], 'Conjetura de Schanuel', null),
  ('conjetura-de-hadwiger', 'ultrarare', 'conjeturas', 'com', array[]::text[], 'Conjetura de Hadwiger', 1943),
  ('problema-del-subespacio-invariante', 'ultrarare', 'conjeturas', 'ana', array[]::text[], 'Problema del subespacio invariante', null),
  ('conjetura-de-artin-sobre-raices-primitivas', 'ultrarare', 'conjeturas', 'num', array[]::text[], 'Conjetura de Artin sobre raíces primitivas', 1927),
  ('problema-inverso-de-galois', 'ultrarare', 'conjeturas', 'alg', array[]::text[], 'Problema inverso de Galois', null),
  ('problema-16-de-hilbert', 'ultrarare', 'conjeturas', 'din', array[]::text[], 'Problema 16 de Hilbert', 1900),
  ('conjetura-de-erdos-sobre-progresiones-aritmeticas', 'ultrarare', 'conjeturas', 'num', array[]::text[], 'Conjetura de Erdős sobre progresiones aritméticas', 1973),
  ('conjetura-de-novikov', 'ultrarare', 'conjeturas', 'top', array[]::text[], 'Conjetura de Nóvikov', 1965),
  ('conjetura-de-hilbert-polya', 'ultrarare', 'conjeturas', 'num', array[]::text[], 'Conjetura de Hilbert-Pólya', null),
  ('conjetura-de-cramer', 'ultrarare', 'conjeturas', 'num', array[]::text[], 'Conjetura de Cramér', 1936),
  ('conjetura-de-caratheodory', 'ultrarare', 'conjeturas', 'geo', array[]::text[], 'Conjetura de Carathéodory', null),
  ('conjetura-de-kothe', 'ultrarare', 'conjeturas', 'alg', array[]::text[], 'Conjetura de Köthe', 1930),
  ('estructura-compleja-en-la-esfera-s6', 'ultrarare', 'conjeturas', 'geo', array[]::text[], 'Estructura compleja en la esfera S⁶', 1948),
  ('alphageometry', 'ultrarare', 'maquinas', 'geo', array[]::text[], 'AlphaGeometry', 2024),
  ('isabelle', 'ultrarare', 'maquinas', 'log', array[]::text[], 'Isabelle', 1986),
  ('hol-light', 'ultrarare', 'maquinas', 'log', array[]::text[], 'HOL Light', 1996),
  ('logic-theorist', 'ultrarare', 'maquinas', 'log', array[]::text[], 'Logic Theorist', 1956),
  ('paradoja-de-berry', 'ultrarare', 'paradojas', 'log', array[]::text[], 'Paradoja de Berry', 1908),
  ('paradoja-de-curry', 'ultrarare', 'paradojas', 'log', array[]::text[], 'Paradoja de Curry', 1942),
  ('paradoja-de-burali-forti', 'ultrarare', 'paradojas', 'log', array[]::text[], 'Paradoja de Burali-Forti', 1897),
  ('paradoja-de-skolem', 'ultrarare', 'paradojas', 'log', array[]::text[], 'Paradoja de Skolem', 1922),
  ('paradoja-de-braess', 'ultrarare', 'paradojas', 'apl', array[]::text[], 'Paradoja de Braess', 1968),
  ('paradoja-de-newcomb', 'ultrarare', 'paradojas', 'apl', array[]::text[], 'Paradoja de Newcomb', 1960),
  ('trompeta-de-gabriel', 'ultrarare', 'paradojas', 'ana', array[]::text[], 'Trompeta de Gabriel', 1643),
  ('paradoja-de-la-linea-de-costa', 'ultrarare', 'paradojas', 'geo', array[]::text[], 'Paradoja de la línea de costa', 1967),
  ('problema-de-la-bella-durmiente', 'ultrarare', 'paradojas', 'pro', array[]::text[], 'Problema de la bella durmiente', 2000),
  ('paradoja-de-olbers', 'ultrarare', 'paradojas', 'ana', array[]::text[], 'Paradoja de Olbers', 1823),
  ('decimo-problema-de-hilbert', 'ultrarare', 'acertijos', 'log', array[]::text[], 'Décimo problema de Hilbert', 1970),
  ('problema-de-la-aguja-de-kakeya', 'ultrarare', 'acertijos', 'geo', array[]::text[], 'Problema de la aguja de Kakeya', 1917),
  ('problema-de-plateau', 'ultrarare', 'acertijos', 'ana', array[]::text[], 'Problema de Plateau', 1873),
  ('problema-de-waring', 'ultrarare', 'acertijos', 'num', array[]::text[], 'Problema de Waring', 1770),
  ('problema-del-numero-de-besos', 'ultrarare', 'acertijos', 'geo', array[]::text[], 'Problema del número de besos', 1694),
  ('problema-de-los-puntos', 'ultrarare', 'acertijos', 'pro', array[]::text[], 'Problema de los puntos', 1654),
  ('mathematica', 'ultrarare', 'software', 'apl', array[]::text[], 'Mathematica', 1988),
  ('matlab', 'ultrarare', 'software', 'apl', array[]::text[], 'MATLAB', 1984),
  ('fortran', 'ultrarare', 'software', 'apl', array[]::text[], 'Fortran', 1957),
  ('latex', 'ultrarare', 'software', 'apl', array[]::text[], 'LaTeX', 1984),
  ('geogebra', 'ultrarare', 'software', 'geo', array[]::text[], 'GeoGebra', 2001),
  ('arxiv', 'ultrarare', 'software', 'apl', array[]::text[], 'arXiv', 1991),
  ('python', 'ultrarare', 'software', 'apl', array[]::text[], 'Python', 1991),
  ('gimps', 'ultrarare', 'software', 'num', array[]::text[], 'GIMPS', 1996),
  ('alphago', 'ultrarare', 'software', 'apl', array[]::text[], 'AlphaGo', 2016),
  ('hueso-de-ishango', 'ultrarare', 'instrumentos', 'num', array[]::text[], 'Hueso de Ishango', null),
  ('abaco', 'ultrarare', 'instrumentos', 'num', array[]::text[], 'Ábaco', null),
  ('maquina-diferencial', 'ultrarare', 'instrumentos', 'ana', array[]::text[], 'Máquina diferencial', 1822),
  ('regla-de-calculo', 'ultrarare', 'instrumentos', 'ana', array[]::text[], 'Regla de cálculo', 1622),
  ('pascalina', 'ultrarare', 'instrumentos', 'num', array[]::text[], 'Pascalina', 1642),
  ('colossus', 'ultrarare', 'instrumentos', 'log', array[]::text[], 'Colossus', 1943),
  ('maquina-enigma', 'ultrarare', 'instrumentos', 'com', array[]::text[], 'Máquina Enigma', 1918),
  ('z3-de-zuse', 'ultrarare', 'instrumentos', 'log', array[]::text[], 'Z3 de Zuse', 1941),
  ('almagesto', 'ultrarare', 'libros', 'geo', array[]::text[], 'Almagesto', null),
  ('papiro-de-rhind', 'ultrarare', 'libros', 'num', array[]::text[], 'Papiro de Rhind', null),
  ('tablilla-plimpton-322', 'ultrarare', 'libros', 'num', array[]::text[], 'Tablilla Plimpton 322', null),
  ('tablilla-ybc-7289', 'ultrarare', 'libros', 'num', array[]::text[], 'Tablilla YBC 7289', null),
  ('liber-abaci', 'ultrarare', 'libros', 'num', array[]::text[], 'Liber abaci', 1202),
  ('brahmasphutasiddhanta', 'ultrarare', 'libros', 'num', array[]::text[], 'Brahmasphutasiddhanta', 628),
  ('ars-conjectandi', 'ultrarare', 'libros', 'pro', array[]::text[], 'Ars conjectandi', 1713),
  ('fundamentos-de-la-geometria', 'ultrarare', 'libros', 'geo', array[]::text[], 'Fundamentos de la geometría', 1899),
  ('begriffsschrift', 'ultrarare', 'libros', 'log', array[]::text[], 'Begriffsschrift', 1879),
  ('elementos-de-matematica-de-bourbaki', 'ultrarare', 'libros', 'alg', array[]::text[], 'Elementos de matemática de Bourbaki', 1939),
  ('the-art-of-computer-programming', 'ultrarare', 'libros', 'com', array[]::text[], 'The Art of Computer Programming', 1968),
  ('elements-de-geometrie-algebrique', 'ultrarare', 'libros', 'geo', array[]::text[], 'Éléments de géométrie algébrique', 1960),
  ('teoria-de-juegos-y-comportamiento-economico', 'ultrarare', 'libros', 'apl', array[]::text[], 'Teoría de juegos y comportamiento económico', 1944),
  ('como-plantear-y-resolver-problemas', 'ultrarare', 'libros', 'log', array[]::text[], 'Cómo plantear y resolver problemas', 1945),
  ('godel-escher-bach', 'ultrarare', 'libros', 'log', array[]::text[], 'Gödel, Escher, Bach', 1979),
  ('teoria-analitica-del-calor', 'ultrarare', 'libros', 'ana', array[]::text[], 'Teoría analítica del calor', 1822),
  ('nova-methodus-pro-maximis-et-minimis', 'ultrarare', 'articulos', 'ana', array[]::text[], 'Nova methodus pro maximis et minimis', 1684),
  ('solutio-problematis-ad-geometriam-situs-pertinentis', 'ultrarare', 'articulos', 'com', array[]::text[], 'Solutio problematis ad geometriam situs pertinentis', 1736),
  ('memoria-de-galois', 'ultrarare', 'articulos', 'alg', array[]::text[], 'Memoria de Galois', 1831),
  ('sobre-las-hipotesis-en-que-se-funda-la-geometria', 'ultrarare', 'articulos', 'geo', array[]::text[], 'Sobre las hipótesis en que se funda la geometría', 1854),
  ('programa-de-erlangen', 'ultrarare', 'articulos', 'geo', array[]::text[], 'Programa de Erlangen', 1872),
  ('analysis-situs', 'ultrarare', 'articulos', 'top', array[]::text[], 'Analysis Situs', 1895),
  ('computing-machinery-and-intelligence', 'ultrarare', 'articulos', 'log', array[]::text[], 'Computing Machinery and Intelligence', 1950),
  ('puntos-de-equilibrio-en-juegos-de-n-personas', 'ultrarare', 'articulos', 'apl', array[]::text[], 'Puntos de equilibrio en juegos de n personas', 1950),
  ('deterministic-nonperiodic-flow', 'ultrarare', 'articulos', 'din', array[]::text[], 'Deterministic Nonperiodic Flow', 1963),
  ('the-complexity-of-theorem-proving-procedures', 'ultrarare', 'articulos', 'log', array[]::text[], 'The Complexity of Theorem-Proving Procedures', 1971),
  ('new-directions-in-cryptography', 'ultrarare', 'articulos', 'num', array[]::text[], 'New Directions in Cryptography', 1976),
  ('modular-elliptic-curves-and-fermat-s-last-theorem', 'ultrarare', 'articulos', 'num', array[]::text[], 'Modular Elliptic Curves and Fermat''s Last Theorem', 1995),
  ('the-entropy-formula-for-the-ricci-flow', 'ultrarare', 'articulos', 'top', array[]::text[], 'The Entropy Formula for the Ricci Flow', 2002),
  ('primes-is-in-p', 'ultrarare', 'articulos', 'num', array[]::text[], 'PRIMES is in P', 2002),
  ('carta-de-godel-a-von-neumann', 'ultrarare', 'articulos', 'log', array[]::text[], 'Carta de Gödel a von Neumann', 1956),
  ('nota-al-margen-de-fermat', 'ultrarare', 'articulos', 'num', array[]::text[], 'Nota al margen de Fermat', null),
  ('cartas-de-ramanujan-a-hardy', 'ultrarare', 'articulos', 'num', array[]::text[], 'Cartas de Ramanujan a Hardy', 1913),
  ('mathologer', 'ultrarare', 'divulgacion', 'ana', array[]::text[], 'Mathologer', null),
  ('stand-up-maths', 'ultrarare', 'divulgacion', 'com', array[]::text[], 'Stand-up Maths', null),
  ('vi-hart', 'ultrarare', 'divulgacion', 'geo', array[]::text[], 'Vi Hart', 2010),
  ('clara-grima', 'ultrarare', 'divulgacion', 'com', array[]::text[], 'Clara Grima', null),
  ('adrian-paenza', 'ultrarare', 'divulgacion', 'num', array[]::text[], 'Adrián Paenza', null),
  ('ian-stewart', 'ultrarare', 'divulgacion', 'din', array[]::text[], 'Ian Stewart', null),
  ('marcus-du-sautoy', 'ultrarare', 'divulgacion', 'num', array[]::text[], 'Marcus du Sautoy', null),
  ('hannah-fry', 'ultrarare', 'divulgacion', 'apl', array[]::text[], 'Hannah Fry', null),
  ('steven-strogatz', 'ultrarare', 'divulgacion', 'din', array[]::text[], 'Steven Strogatz', null),
  ('unicoos', 'ultrarare', 'divulgacion', 'ana', array[]::text[], 'Unicoos', null),
  ('quanta-magazine', 'ultrarare', 'divulgacion', 'log', array[]::text[], 'Quanta Magazine', 2012),
  ('enem-granada-2000', 'ultrarare', 'anem', 'anem', array['enem']::text[], 'ENEM Granada 2000', 2000),
  ('enem-sevilla-2001', 'ultrarare', 'anem', 'anem', array['enem']::text[], 'ENEM Sevilla 2001', 2001),
  ('enem-oviedo-2002', 'ultrarare', 'anem', 'anem', array['enem']::text[], 'ENEM Oviedo 2002', 2002),
  ('enem-santiago-de-compostela-2003', 'ultrarare', 'anem', 'anem', array['enem']::text[], 'ENEM Santiago de Compostela 2003', 2003),
  ('enem-alicante-2004', 'ultrarare', 'anem', 'anem', array['enem']::text[], 'ENEM Alicante 2004', 2004),
  ('enem-cadiz-2005', 'ultrarare', 'anem', 'anem', array['enem']::text[], 'ENEM Cádiz 2005', 2005),
  ('enem-salamanca-2006', 'ultrarare', 'anem', 'anem', array['enem']::text[], 'ENEM Salamanca 2006', 2006),
  ('enem-granada-2007', 'ultrarare', 'anem', 'anem', array['enem']::text[], 'ENEM Granada 2007', 2007),
  ('enem-valencia-2008', 'ultrarare', 'anem', 'anem', array['enem']::text[], 'ENEM València 2008', 2008),
  ('enem-madrid-2009', 'ultrarare', 'anem', 'anem', array['enem']::text[], 'ENEM Madrid 2009', 2009),
  ('enem-extremadura-2010', 'ultrarare', 'anem', 'anem', array['enem']::text[], 'ENEM Extremadura 2010', 2010),
  ('enem-la-laguna-2011', 'ultrarare', 'anem', 'anem', array['enem']::text[], 'ENEM La Laguna 2011', 2011),
  ('enem-murcia-2012', 'ultrarare', 'anem', 'anem', array['enem']::text[], 'ENEM Murcia 2012', 2012),
  ('enem-illes-balears-2013', 'ultrarare', 'anem', 'anem', array['enem']::text[], 'ENEM Illes Balears 2013', 2013),
  ('enem-malaga-2014', 'ultrarare', 'anem', 'anem', array['enem']::text[], 'ENEM Málaga 2014', 2014),
  ('enem-salamanca-2015', 'ultrarare', 'anem', 'anem', array['enem']::text[], 'ENEM Salamanca 2015', 2015),
  ('enem-barcelona-2016', 'ultrarare', 'anem', 'anem', array['enem']::text[], 'ENEM Barcelona 2016', 2016),
  ('enem-sevilla-2017', 'ultrarare', 'anem', 'anem', array['enem']::text[], 'ENEM Sevilla 2017', 2017),
  ('enem-valencia-2018', 'ultrarare', 'anem', 'anem', array['enem']::text[], 'ENEM València 2018', 2018),
  ('enem-granada-2019', 'ultrarare', 'anem', 'anem', array['enem']::text[], 'ENEM Granada 2019', 2019),
  ('enem-valladolid-2020', 'ultrarare', 'anem', 'anem', array['enem']::text[], 'ENEM Valladolid 2020', 2020),
  ('enem-murcia-2021', 'ultrarare', 'anem', 'anem', array['enem']::text[], 'ENEM Murcia 2021', 2021),
  ('enem-valencia-2022', 'ultrarare', 'anem', 'anem', array['enem']::text[], 'ENEM València 2022', 2022),
  ('enem-extremadura-2023', 'ultrarare', 'anem', 'anem', array['enem']::text[], 'ENEM Extremadura 2023', 2023),
  ('enem-madrid-2024', 'ultrarare', 'anem', 'anem', array['enem']::text[], 'ENEM Madrid 2024', 2024),
  ('enem-granada-2025', 'ultrarare', 'anem', 'anem', array['enem']::text[], 'ENEM Granada 2025', 2025),
  ('enem-santiago-de-compostela-2026', 'ultrarare', 'anem', 'anem', array['enem']::text[], 'ENEM Santiago de Compostela 2026', 2026),
  ('enem-valencia-2027', 'ultrarare', 'anem', 'anem', array['enem']::text[], 'ENEM València 2027', 2027),
  ('galuab', 'ultrarare', 'anem', 'anem', array['equipos']::text[], 'GalUAB', null),
  ('urracas-del-ebro', 'ultrarare', 'anem', 'anem', array['equipos']::text[], 'URracas del Ebro', null),
  ('gaub', 'ultrarare', 'anem', 'anem', array['equipos']::text[], 'GaUB', null),
  ('manzanitas', 'ultrarare', 'anem', 'anem', array['equipos']::text[], 'Manzanitas', null),
  ('funtor-de-breogan', 'ultrarare', 'anem', 'anem', array['equipos']::text[], 'Funtor de Breogán', null),
  ('ramanullan', 'ultrarare', 'anem', 'anem', array['equipos']::text[], 'RamanULLan', null),
  ('fibonachos', 'ultrarare', 'anem', 'anem', array['equipos']::text[], 'Fibonachos', null),
  ('los-atmosfericos', 'ultrarare', 'anem', 'anem', array['equipos']::text[], 'Los atmosféricos', null),
  ('los-manchematicos', 'ultrarare', 'anem', 'anem', array['equipos']::text[], 'Los Manchemáticos', null),
  ('dragon-de-heighway', 'ultrarare', 'anem', 'anem', array['equipos']::text[], 'Dragón de Heighway', null),
  ('factoriales', 'ultrarare', 'anem', 'anem', array['equipos']::text[], 'Factoriales', null),
  ('epsiloneta', 'ultrarare', 'anem', 'anem', array['equipos']::text[], 'Epsiloneta', null),
  ('poblema-fc', 'ultrarare', 'anem', 'anem', array['equipos']::text[], 'POBLEMA FC', null),
  ('pappus', 'ultrarare', 'anem', 'anem', array['equipos']::text[], 'PappUS', null),
  ('udgenius', 'ultrarare', 'anem', 'anem', array['equipos']::text[], 'UdGenius', null),
  ('eje-real', 'ultrarare', 'anem', 'anem', array['equipos']::text[], 'Eje Real', null),
  ('lugrange', 'ultrarare', 'anem', 'anem', array['equipos']::text[], 'LUGRANGE', null),
  ('topologos-anonimos', 'ultrarare', 'anem', 'anem', array['equipos']::text[], 'Topólogos Anónimos', null),
  ('deruvada', 'ultrarare', 'anem', 'anem', array['equipos']::text[], 'DerUVada', null),
  ('creo-que-da-cqd', 'ultrarare', 'anem', 'anem', array['equipos']::text[], 'Creo Que Da (CQD)', null),
  ('el-margen-de-fermat', 'ultrarare', 'anem', 'anem', array['equipos']::text[], 'El Margen de Fermat', null),
  ('ni-si-ninot', 'ultrarare', 'anem', 'anem', array['equipos']::text[], 'Ni sí ninot', null),
  ('equipo-sigma-algebra', 'ultrarare', 'anem', 'anem', array['equipos']::text[], 'Equipo Sigma Algebra', null),
  ('dragones-de-cantoblanco', 'ultrarare', 'anem', 'anem', array['equipos']::text[], 'Dragones de Cantoblanco', null),
  ('funcion-z-de-camaron', 'ultrarare', 'anem', 'anem', array['equipos']::text[], 'Función Z de Camarón', null),
  ('eulerianos', 'ultrarare', 'anem', 'anem', array['equipos']::text[], 'Eulerianos', null),
  ('los-incompletos-de-godel', 'ultrarare', 'anem', 'anem', array['equipos']::text[], 'Los incompletos de Gödel', null),
  ('zenon-de-elea', 'rare', 'matematicos', 'log', array[]::text[], 'Zenón de Elea', null),
  ('eudoxo-de-cnido', 'rare', 'matematicos', 'geo', array[]::text[], 'Eudoxo de Cnido', null),
  ('heron-de-alejandria', 'rare', 'matematicos', 'geo', array[]::text[], 'Herón de Alejandría', null),
  ('ptolomeo', 'rare', 'matematicos', 'geo', array[]::text[], 'Ptolomeo', null),
  ('menelao-de-alejandria', 'rare', 'matematicos', 'geo', array[]::text[], 'Menelao de Alejandría', null),
  ('papo-de-alejandria', 'rare', 'matematicos', 'geo', array[]::text[], 'Papo de Alejandría', null),
  ('zu-chongzhi', 'rare', 'matematicos', 'num', array[]::text[], 'Zu Chongzhi', 429),
  ('qin-jiushao', 'rare', 'matematicos', 'num', array[]::text[], 'Qin Jiushao', null),
  ('bhaskara-ii', 'rare', 'matematicos', 'alg', array[]::text[], 'Bhaskara II', 1114),
  ('al-kashi', 'rare', 'matematicos', 'num', array[]::text[], 'Al-Kashi', null),
  ('ibn-al-haytham', 'rare', 'matematicos', 'geo', array[]::text[], 'Ibn al-Haytham', null),
  ('nasir-al-din-al-tusi', 'rare', 'matematicos', 'geo', array[]::text[], 'Nasir al-Din al-Tusi', 1201),
  ('nicole-oresme', 'rare', 'matematicos', 'ana', array[]::text[], 'Nicole Oresme', null),
  ('niccolo-tartaglia', 'rare', 'matematicos', 'alg', array[]::text[], 'Niccolò Tartaglia', null),
  ('rafael-bombelli', 'rare', 'matematicos', 'alg', array[]::text[], 'Rafael Bombelli', 1526),
  ('simon-stevin', 'rare', 'matematicos', 'num', array[]::text[], 'Simon Stevin', 1548),
  ('johannes-kepler', 'rare', 'matematicos', 'geo', array[]::text[], 'Johannes Kepler', 1571),
  ('galileo-galilei', 'rare', 'matematicos', 'apl', array[]::text[], 'Galileo Galilei', 1564),
  ('marin-mersenne', 'rare', 'matematicos', 'num', array[]::text[], 'Marin Mersenne', 1588),
  ('girard-desargues', 'rare', 'matematicos', 'geo', array[]::text[], 'Girard Desargues', 1591),
  ('bonaventura-cavalieri', 'rare', 'matematicos', 'geo', array[]::text[], 'Bonaventura Cavalieri', 1598),
  ('john-wallis', 'rare', 'matematicos', 'ana', array[]::text[], 'John Wallis', 1616),
  ('christiaan-huygens', 'rare', 'matematicos', 'pro', array[]::text[], 'Christiaan Huygens', 1629),
  ('isaac-barrow', 'rare', 'matematicos', 'ana', array[]::text[], 'Isaac Barrow', 1630),
  ('james-gregory', 'rare', 'matematicos', 'ana', array[]::text[], 'James Gregory', 1638),
  ('seki-takakazu', 'rare', 'matematicos', 'alg', array[]::text[], 'Seki Takakazu', null),
  ('guillaume-de-l-hopital', 'rare', 'matematicos', 'ana', array[]::text[], 'Guillaume de L''Hôpital', 1661),
  ('abraham-de-moivre', 'rare', 'matematicos', 'pro', array[]::text[], 'Abraham de Moivre', 1667),
  ('brook-taylor', 'rare', 'matematicos', 'ana', array[]::text[], 'Brook Taylor', 1685),
  ('colin-maclaurin', 'rare', 'matematicos', 'ana', array[]::text[], 'Colin Maclaurin', 1698),
  ('daniel-bernoulli', 'rare', 'matematicos', 'apl', array[]::text[], 'Daniel Bernoulli', 1700),
  ('thomas-bayes', 'rare', 'matematicos', 'pro', array[]::text[], 'Thomas Bayes', null),
  ('maria-gaetana-agnesi', 'rare', 'matematicos', 'ana', array[]::text[], 'Maria Gaetana Agnesi', 1718),
  ('emilie-du-chatelet', 'rare', 'matematicos', 'apl', array[]::text[], 'Émilie du Châtelet', 1706),
  ('gaspard-monge', 'rare', 'matematicos', 'geo', array[]::text[], 'Gaspard Monge', 1746),
  ('paolo-ruffini', 'rare', 'matematicos', 'alg', array[]::text[], 'Paolo Ruffini', 1765),
  ('simeon-denis-poisson', 'rare', 'matematicos', 'pro', array[]::text[], 'Siméon Denis Poisson', 1781),
  ('bernard-bolzano', 'rare', 'matematicos', 'ana', array[]::text[], 'Bernard Bolzano', 1781),
  ('jean-victor-poncelet', 'rare', 'matematicos', 'geo', array[]::text[], 'Jean-Victor Poncelet', 1788),
  ('charles-babbage', 'rare', 'matematicos', 'apl', array[]::text[], 'Charles Babbage', 1791),
  ('george-green', 'rare', 'matematicos', 'ana', array[]::text[], 'George Green', 1793),
  ('gabriel-lame', 'rare', 'matematicos', 'geo', array[]::text[], 'Gabriel Lamé', 1795),
  ('jakob-steiner', 'rare', 'matematicos', 'geo', array[]::text[], 'Jakob Steiner', 1796),
  ('august-ferdinand-mobius', 'rare', 'matematicos', 'top', array[]::text[], 'August Ferdinand Möbius', 1790),
  ('hermann-grassmann', 'rare', 'matematicos', 'alg', array[]::text[], 'Hermann Grassmann', 1809),
  ('joseph-liouville', 'rare', 'matematicos', 'num', array[]::text[], 'Joseph Liouville', 1809),
  ('ernst-kummer', 'rare', 'matematicos', 'num', array[]::text[], 'Ernst Kummer', 1810),
  ('james-joseph-sylvester', 'rare', 'matematicos', 'alg', array[]::text[], 'James Joseph Sylvester', 1814),
  ('george-gabriel-stokes', 'rare', 'matematicos', 'apl', array[]::text[], 'George Gabriel Stokes', 1819),
  ('pafnuti-chebyshov', 'rare', 'matematicos', 'num', array[]::text[], 'Pafnuti Chebyshov', 1821),
  ('charles-hermite', 'rare', 'matematicos', 'num', array[]::text[], 'Charles Hermite', 1822),
  ('gotthold-eisenstein', 'rare', 'matematicos', 'num', array[]::text[], 'Gotthold Eisenstein', 1823),
  ('leopold-kronecker', 'rare', 'matematicos', 'num', array[]::text[], 'Leopold Kronecker', 1823),
  ('florence-nightingale', 'rare', 'matematicos', 'pro', array[]::text[], 'Florence Nightingale', 1820),
  ('james-clerk-maxwell', 'rare', 'matematicos', 'apl', array[]::text[], 'James Clerk Maxwell', 1831),
  ('camille-jordan', 'rare', 'matematicos', 'top', array[]::text[], 'Camille Jordan', 1838),
  ('georg-frobenius', 'rare', 'matematicos', 'alg', array[]::text[], 'Georg Frobenius', 1849),
  ('ferdinand-von-lindemann', 'rare', 'matematicos', 'num', array[]::text[], 'Ferdinand von Lindemann', 1852),
  ('gregorio-ricci-curbastro', 'rare', 'matematicos', 'geo', array[]::text[], 'Gregorio Ricci-Curbastro', 1853),
  ('andrei-markov', 'rare', 'matematicos', 'pro', array[]::text[], 'Andréi Márkov', 1856),
  ('aleksandr-liapunov', 'rare', 'matematicos', 'din', array[]::text[], 'Aleksandr Liapunov', 1857),
  ('vito-volterra', 'rare', 'matematicos', 'din', array[]::text[], 'Vito Volterra', 1860),
  ('hermann-minkowski', 'rare', 'matematicos', 'geo', array[]::text[], 'Hermann Minkowski', 1864),
  ('felix-hausdorff', 'rare', 'matematicos', 'top', array[]::text[], 'Felix Hausdorff', 1868),
  ('emile-borel', 'rare', 'matematicos', 'ana', array[]::text[], 'Émile Borel', 1871),
  ('ernst-zermelo', 'rare', 'matematicos', 'log', array[]::text[], 'Ernst Zermelo', 1871),
  ('tullio-levi-civita', 'rare', 'matematicos', 'geo', array[]::text[], 'Tullio Levi-Civita', 1873),
  ('constantin-caratheodory', 'rare', 'matematicos', 'ana', array[]::text[], 'Constantin Carathéodory', 1873),
  ('edmund-landau', 'rare', 'matematicos', 'num', array[]::text[], 'Edmund Landau', 1877),
  ('maurice-frechet', 'rare', 'matematicos', 'top', array[]::text[], 'Maurice Fréchet', 1878),
  ('albert-einstein', 'rare', 'matematicos', 'apl', array[]::text[], 'Albert Einstein', 1879),
  ('luitzen-brouwer', 'rare', 'matematicos', 'top', array[]::text[], 'Luitzen Brouwer', 1881),
  ('waclaw-sierpinski', 'rare', 'matematicos', 'log', array[]::text[], 'Wacław Sierpiński', 1882),
  ('george-david-birkhoff', 'rare', 'matematicos', 'din', array[]::text[], 'George David Birkhoff', 1884),
  ('john-edensor-littlewood', 'rare', 'matematicos', 'num', array[]::text[], 'John Edensor Littlewood', 1885),
  ('george-polya', 'rare', 'matematicos', 'com', array[]::text[], 'George Pólya', 1887),
  ('ronald-fisher', 'rare', 'matematicos', 'pro', array[]::text[], 'Ronald Fisher', 1890),
  ('norbert-wiener', 'rare', 'matematicos', 'pro', array[]::text[], 'Norbert Wiener', 1894),
  ('emil-artin', 'rare', 'matematicos', 'alg', array[]::text[], 'Emil Artin', 1898),
  ('oscar-zariski', 'rare', 'matematicos', 'geo', array[]::text[], 'Oscar Zariski', 1899),
  ('mary-cartwright', 'rare', 'matematicos', 'din', array[]::text[], 'Mary Cartwright', 1900),
  ('alonzo-church', 'rare', 'matematicos', 'log', array[]::text[], 'Alonzo Church', 1903),
  ('frank-ramsey', 'rare', 'matematicos', 'com', array[]::text[], 'Frank Ramsey', 1903),
  ('stanislaw-ulam', 'rare', 'matematicos', 'pro', array[]::text[], 'Stanisław Ulam', 1909),
  ('shiing-shen-chern', 'rare', 'matematicos', 'geo', array[]::text[], 'Shiing-Shen Chern', 1911),
  ('israel-gelfand', 'rare', 'matematicos', 'ana', array[]::text[], 'Israel Gelfand', 1913),
  ('kiyoshi-ito', 'rare', 'matematicos', 'pro', array[]::text[], 'Kiyoshi Itô', 1915),
  ('atle-selberg', 'rare', 'matematicos', 'num', array[]::text[], 'Atle Selberg', 1917),
  ('julia-robinson', 'rare', 'matematicos', 'log', array[]::text[], 'Julia Robinson', 1919),
  ('katherine-johnson', 'rare', 'matematicos', 'apl', array[]::text[], 'Katherine Johnson', 1918),
  ('harish-chandra', 'rare', 'matematicos', 'alg', array[]::text[], 'Harish-Chandra', 1923),
  ('rene-thom', 'rare', 'matematicos', 'top', array[]::text[], 'René Thom', 1923),
  ('yutaka-taniyama', 'rare', 'matematicos', 'num', array[]::text[], 'Yutaka Taniyama', 1927),
  ('goro-shimura', 'rare', 'matematicos', 'num', array[]::text[], 'Gorō Shimura', 1930),
  ('stephen-smale', 'rare', 'matematicos', 'din', array[]::text[], 'Stephen Smale', 1930),
  ('john-milnor', 'rare', 'matematicos', 'top', array[]::text[], 'John Milnor', 1931),
  ('roger-penrose', 'rare', 'matematicos', 'geo', array[]::text[], 'Roger Penrose', 1931),
  ('john-tate', 'rare', 'matematicos', 'num', array[]::text[], 'John Tate', 1925),
  ('yakov-sinai', 'rare', 'matematicos', 'din', array[]::text[], 'Yákov Sinái', 1935),
  ('vladimir-arnold', 'rare', 'matematicos', 'din', array[]::text[], 'Vladímir Arnold', 1937),
  ('donald-knuth', 'rare', 'matematicos', 'apl', array[]::text[], 'Donald Knuth', 1938),
  ('karen-uhlenbeck', 'rare', 'matematicos', 'geo', array[]::text[], 'Karen Uhlenbeck', 1942),
  ('mijail-gromov', 'rare', 'matematicos', 'geo', array[]::text[], 'Mijaíl Grómov', 1943),
  ('pierre-deligne', 'rare', 'matematicos', 'geo', array[]::text[], 'Pierre Deligne', 1944),
  ('shing-tung-yau', 'rare', 'matematicos', 'geo', array[]::text[], 'Shing-Tung Yau', 1949),
  ('simon-donaldson', 'rare', 'matematicos', 'top', array[]::text[], 'Simon Donaldson', 1957),
  ('gerd-faltings', 'rare', 'matematicos', 'num', array[]::text[], 'Gerd Faltings', 1954),
  ('alfred-haar', 'rare', 'matematicos', 'ana', array[]::text[], 'Alfréd Haar', 1885),
  ('frigyes-riesz', 'rare', 'matematicos', 'ana', array[]::text[], 'Frigyes Riesz', 1880),
  ('wilhelm-kutta', 'rare', 'matematicos', 'apl', array[]::text[], 'Wilhelm Kutta', 1867),
  ('otto-holder', 'rare', 'matematicos', 'alg', array[]::text[], 'Otto Hölder', 1859),
  ('rudolf-lipschitz', 'rare', 'matematicos', 'ana', array[]::text[], 'Rudolf Lipschitz', 1832),
  ('hermann-schwarz', 'rare', 'matematicos', 'ana', array[]::text[], 'Hermann Schwarz', 1843),
  ('ulisse-dini', 'rare', 'matematicos', 'ana', array[]::text[], 'Ulisse Dini', 1845),
  ('erhard-schmidt', 'rare', 'matematicos', 'ana', array[]::text[], 'Erhard Schmidt', 1876),
  ('otto-hesse', 'rare', 'matematicos', 'geo', array[]::text[], 'Otto Hesse', 1811),
  ('jean-frederic-frenet', 'rare', 'matematicos', 'geo', array[]::text[], 'Jean Frédéric Frenet', 1816),
  ('elwin-bruno-christoffel', 'rare', 'matematicos', 'geo', array[]::text[], 'Elwin Bruno Christoffel', 1829),
  ('eugenio-beltrami', 'rare', 'matematicos', 'geo', array[]::text[], 'Eugenio Beltrami', 1835),
  ('luigi-bianchi', 'rare', 'matematicos', 'geo', array[]::text[], 'Luigi Bianchi', 1856),
  ('ludwig-bieberbach', 'rare', 'matematicos', 'ana', array[]::text[], 'Ludwig Bieberbach', 1886),
  ('jean-baptiste-meusnier', 'rare', 'matematicos', 'geo', array[]::text[], 'Jean-Baptiste Meusnier', 1754),
  ('jesse-douglas', 'rare', 'matematicos', 'geo', array[]::text[], 'Jesse Douglas', 1897),
  ('lars-ahlfors', 'rare', 'matematicos', 'ana', array[]::text[], 'Lars Ahlfors', 1907),
  ('olga-ladyzhenskaya', 'rare', 'matematicos', 'ana', array[]::text[], 'Olga Ladýzhenskaya', 1922),
  ('olga-taussky-todd', 'rare', 'matematicos', 'alg', array[]::text[], 'Olga Taussky-Todd', 1906),
  ('emma-castelnuovo', 'rare', 'matematicos', 'geo', array[]::text[], 'Emma Castelnuovo', 1913),
  ('wolfgang-doeblin', 'rare', 'matematicos', 'pro', array[]::text[], 'Wolfgang Doeblin', 1915),
  ('joseph-doob', 'rare', 'matematicos', 'pro', array[]::text[], 'Joseph Doob', 1910),
  ('harald-cramer', 'rare', 'matematicos', 'pro', array[]::text[], 'Harald Cramér', 1893),
  ('jerzy-neyman', 'rare', 'matematicos', 'pro', array[]::text[], 'Jerzy Neyman', 1894),
  ('william-sealy-gosset', 'rare', 'matematicos', 'pro', array[]::text[], 'William Sealy Gosset', 1876),
  ('gertrude-cox', 'rare', 'matematicos', 'pro', array[]::text[], 'Gertrude Cox', 1900),
  ('andrei-tijonov', 'rare', 'matematicos', 'top', array[]::text[], 'Andréi Tíjonov', 1906),
  ('pavel-alexandrov', 'rare', 'matematicos', 'top', array[]::text[], 'Pável Alexándrov', 1896),
  ('pavel-urysohn', 'rare', 'matematicos', 'top', array[]::text[], 'Pável Urysohn', 1898),
  ('kurt-reidemeister', 'rare', 'matematicos', 'top', array[]::text[], 'Kurt Reidemeister', 1893),
  ('egbert-van-kampen', 'rare', 'matematicos', 'top', array[]::text[], 'Egbert van Kampen', 1908),
  ('marston-morse', 'rare', 'matematicos', 'top', array[]::text[], 'Marston Morse', 1892),
  ('james-waddell-alexander', 'rare', 'matematicos', 'top', array[]::text[], 'James Waddell Alexander', 1888),
  ('serguei-novikov', 'rare', 'matematicos', 'top', array[]::text[], 'Serguéi Nóvikov', 1938),
  ('daniel-quillen', 'rare', 'matematicos', 'alg', array[]::text[], 'Daniel Quillen', 1940),
  ('heisuke-hironaka', 'rare', 'matematicos', 'geo', array[]::text[], 'Heisuke Hironaka', 1931),
  ('kunihiko-kodaira', 'rare', 'matematicos', 'geo', array[]::text[], 'Kunihiko Kodaira', 1915),
  ('shigefumi-mori', 'rare', 'matematicos', 'geo', array[]::text[], 'Shigefumi Mori', 1951),
  ('teiji-takagi', 'rare', 'matematicos', 'num', array[]::text[], 'Teiji Takagi', 1875),
  ('shinichi-mochizuki', 'rare', 'matematicos', 'num', array[]::text[], 'Shinichi Mochizuki', 1969),
  ('wolfgang-krull', 'rare', 'matematicos', 'alg', array[]::text[], 'Wolfgang Krull', 1899),
  ('ernst-steinitz', 'rare', 'matematicos', 'alg', array[]::text[], 'Ernst Steinitz', 1871),
  ('joseph-wedderburn', 'rare', 'matematicos', 'alg', array[]::text[], 'Joseph Wedderburn', 1882),
  ('william-burnside', 'rare', 'matematicos', 'alg', array[]::text[], 'William Burnside', 1852),
  ('kurt-hensel', 'rare', 'matematicos', 'num', array[]::text[], 'Kurt Hensel', 1861),
  ('helmut-hasse', 'rare', 'matematicos', 'num', array[]::text[], 'Helmut Hasse', 1898),
  ('louis-mordell', 'rare', 'matematicos', 'num', array[]::text[], 'Louis Mordell', 1888),
  ('klaus-roth', 'rare', 'matematicos', 'num', array[]::text[], 'Klaus Roth', 1925),
  ('chen-jingrun', 'rare', 'matematicos', 'num', array[]::text[], 'Chen Jingrun', 1933),
  ('harald-helfgott', 'rare', 'matematicos', 'num', array[]::text[], 'Harald Helfgott', 1977),
  ('roger-apery', 'rare', 'matematicos', 'num', array[]::text[], 'Roger Apéry', 1916),
  ('edouard-lucas', 'rare', 'matematicos', 'num', array[]::text[], 'Édouard Lucas', 1842),
  ('derrick-henry-lehmer', 'rare', 'matematicos', 'num', array[]::text[], 'Derrick Henry Lehmer', 1905),
  ('adolf-hurwitz', 'rare', 'matematicos', 'num', array[]::text[], 'Adolf Hurwitz', 1859),
  ('rudolf-clebsch', 'rare', 'matematicos', 'geo', array[]::text[], 'Rudolf Clebsch', 1833),
  ('julius-plucker', 'rare', 'matematicos', 'geo', array[]::text[], 'Julius Plücker', 1801),
  ('max-dehn', 'rare', 'matematicos', 'top', array[]::text[], 'Max Dehn', 1878),
  ('ernst-witt', 'rare', 'matematicos', 'alg', array[]::text[], 'Ernst Witt', 1911),
  ('stephen-kleene', 'rare', 'matematicos', 'log', array[]::text[], 'Stephen Kleene', 1909),
  ('gerhard-gentzen', 'rare', 'matematicos', 'log', array[]::text[], 'Gerhard Gentzen', 1909),
  ('emil-post', 'rare', 'matematicos', 'log', array[]::text[], 'Emil Post', 1897),
  ('abraham-robinson', 'rare', 'matematicos', 'log', array[]::text[], 'Abraham Robinson', 1918),
  ('dana-scott', 'rare', 'matematicos', 'log', array[]::text[], 'Dana Scott', 1932),
  ('stephen-cook', 'rare', 'matematicos', 'log', array[]::text[], 'Stephen Cook', 1939),
  ('leonid-levin', 'rare', 'matematicos', 'log', array[]::text[], 'Leonid Levin', 1948),
  ('hilary-putnam', 'rare', 'matematicos', 'log', array[]::text[], 'Hilary Putnam', 1926),
  ('martin-davis', 'rare', 'matematicos', 'log', array[]::text[], 'Martin Davis', 1928),
  ('william-lawvere', 'rare', 'matematicos', 'alg', array[]::text[], 'William Lawvere', 1937),
  ('aleksandr-sharkovski', 'rare', 'matematicos', 'din', array[]::text[], 'Aleksandr Sharkovski', 1936),
  ('mitchell-feigenbaum', 'rare', 'matematicos', 'din', array[]::text[], 'Mitchell Feigenbaum', 1944),
  ('balthasar-van-der-pol', 'rare', 'matematicos', 'din', array[]::text[], 'Balthasar van der Pol', 1889),
  ('alfred-lotka', 'rare', 'matematicos', 'din', array[]::text[], 'Alfred Lotka', 1880),
  ('jurgen-moser', 'rare', 'matematicos', 'din', array[]::text[], 'Jürgen Moser', 1928),
  ('richard-courant', 'rare', 'matematicos', 'apl', array[]::text[], 'Richard Courant', 1888),
  ('kurt-otto-friedrichs', 'rare', 'matematicos', 'apl', array[]::text[], 'Kurt Otto Friedrichs', 1901),
  ('hans-lewy', 'rare', 'matematicos', 'ana', array[]::text[], 'Hans Lewy', 1904),
  ('peter-lax', 'rare', 'matematicos', 'apl', array[]::text[], 'Peter Lax', 1926),
  ('james-wilkinson', 'rare', 'matematicos', 'apl', array[]::text[], 'James Wilkinson', 1919),
  ('cleve-moler', 'rare', 'matematicos', 'apl', array[]::text[], 'Cleve Moler', 1939),
  ('leonid-kantorovich', 'rare', 'matematicos', 'apl', array[]::text[], 'Leonid Kantoróvich', 1912),
  ('george-dantzig', 'rare', 'matematicos', 'apl', array[]::text[], 'George Dantzig', 1914),
  ('richard-bellman', 'rare', 'matematicos', 'apl', array[]::text[], 'Richard Bellman', 1920),
  ('lloyd-shapley', 'rare', 'matematicos', 'apl', array[]::text[], 'Lloyd Shapley', 1923),
  ('andrew-yao', 'rare', 'matematicos', 'apl', array[]::text[], 'Andrew Yao', 1946),
  ('john-wallis-tukey', 'rare', 'matematicos', 'apl', array[]::text[], 'John Wallis Tukey', 1915),
  ('gabor-szego', 'rare', 'matematicos', 'ana', array[]::text[], 'Gábor Szegő', 1895),
  ('nilakantha-somayaji', 'rare', 'matematicos', 'ana', array[]::text[], 'Nilakantha Somayaji', 1444),
  ('lazare-carnot', 'rare', 'matematicos', 'geo', array[]::text[], 'Lazare Carnot', 1753),
  ('gaston-darboux', 'rare', 'matematicos', 'geo', array[]::text[], 'Gaston Darboux', 1842),
  ('federigo-enriques', 'rare', 'matematicos', 'geo', array[]::text[], 'Federigo Enriques', 1871),
  ('rene-baire', 'rare', 'matematicos', 'ana', array[]::text[], 'René Baire', 1874),
  ('jan-ukasiewicz', 'rare', 'matematicos', 'log', array[]::text[], 'Jan Łukasiewicz', 1878),
  ('thoralf-skolem', 'rare', 'matematicos', 'log', array[]::text[], 'Thoralf Skolem', 1887),
  ('jacques-herbrand', 'rare', 'matematicos', 'log', array[]::text[], 'Jacques Herbrand', 1908),
  ('vladimir-drinfeld', 'rare', 'matematicos', 'alg', array[]::text[], 'Vladímir Drinfeld', 1954),
  ('laurent-lafforgue', 'rare', 'matematicos', 'num', array[]::text[], 'Laurent Lafforgue', 1966),
  ('stanislav-smirnov', 'rare', 'matematicos', 'pro', array[]::text[], 'Stanislav Smirnov', 1970),
  ('elon-lindenstrauss', 'rare', 'matematicos', 'din', array[]::text[], 'Elon Lindenstrauss', 1970),
  ('curtis-mcmullen', 'rare', 'matematicos', 'din', array[]::text[], 'Curtis McMullen', 1958),
  ('pierre-louis-lions', 'rare', 'matematicos', 'ana', array[]::text[], 'Pierre-Louis Lions', 1956),
  ('jean-christophe-yoccoz', 'rare', 'matematicos', 'din', array[]::text[], 'Jean-Christophe Yoccoz', 1957),
  ('efim-zelmanov', 'rare', 'matematicos', 'alg', array[]::text[], 'Efim Zelmanov', 1955),
  ('raoul-bott', 'rare', 'matematicos', 'top', array[]::text[], 'Raoul Bott', 1923),
  ('isadore-singer', 'rare', 'matematicos', 'top', array[]::text[], 'Isadore Singer', 1924),
  ('louis-nirenberg', 'rare', 'matematicos', 'ana', array[]::text[], 'Louis Nirenberg', 1925),
  ('william-feller', 'rare', 'matematicos', 'pro', array[]::text[], 'William Feller', 1906),
  ('george-box', 'rare', 'matematicos', 'pro', array[]::text[], 'George Box', 1919),
  ('richard-karp', 'rare', 'matematicos', 'com', array[]::text[], 'Richard Karp', 1935),
  ('michael-rabin', 'rare', 'matematicos', 'log', array[]::text[], 'Michael Rabin', 1931),
  ('leslie-valiant', 'rare', 'matematicos', 'log', array[]::text[], 'Leslie Valiant', 1949),
  ('joan-birman', 'rare', 'matematicos', 'top', array[]::text[], 'Joan Birman', 1927),
  ('doris-schattschneider', 'rare', 'matematicos', 'geo', array[]::text[], 'Doris Schattschneider', 1939),
  ('rudolf-kalman', 'rare', 'matematicos', 'apl', array[]::text[], 'Rudolf Kálmán', 1930),
  ('david-ruelle', 'rare', 'matematicos', 'din', array[]::text[], 'David Ruelle', 1935),
  ('floris-takens', 'rare', 'matematicos', 'din', array[]::text[], 'Floris Takens', 1940),
  ('james-yorke', 'rare', 'matematicos', 'din', array[]::text[], 'James Yorke', 1941),
  ('douglas-hofstadter', 'rare', 'matematicos', 'log', array[]::text[], 'Douglas Hofstadter', 1945),
  ('elwyn-berlekamp', 'rare', 'matematicos', 'com', array[]::text[], 'Elwyn Berlekamp', 1940),
  ('richard-guy', 'rare', 'matematicos', 'com', array[]::text[], 'Richard Guy', 1916),
  ('bill-gosper', 'rare', 'matematicos', 'com', array[]::text[], 'Bill Gosper', 1943),
  ('jonathan-borwein', 'rare', 'matematicos', 'num', array[]::text[], 'Jonathan Borwein', 1951),
  ('daniel-shanks', 'rare', 'matematicos', 'num', array[]::text[], 'Daniel Shanks', 1917),
  ('fan-chung', 'rare', 'matematicos', 'com', array[]::text[], 'Fan Chung', 1949),
  ('robert-aumann', 'rare', 'matematicos', 'apl', array[]::text[], 'Robert Aumann', 1930),
  ('john-harsanyi', 'rare', 'matematicos', 'apl', array[]::text[], 'John Harsanyi', 1920),
  ('oskar-morgenstern', 'rare', 'matematicos', 'apl', array[]::text[], 'Oskar Morgenstern', 1902),
  ('harry-markowitz', 'rare', 'matematicos', 'apl', array[]::text[], 'Harry Markowitz', 1927),
  ('john-kelly-jr', 'rare', 'matematicos', 'pro', array[]::text[], 'John Kelly Jr.', 1923),
  ('edward-thorp', 'rare', 'matematicos', 'pro', array[]::text[], 'Edward Thorp', 1932),
  ('stephen-wolfram', 'rare', 'matematicos', 'com', array[]::text[], 'Stephen Wolfram', 1959),
  ('w-t-tutte', 'rare', 'matematicos', 'com', array[]::text[], 'W. T. Tutte', 1917),
  ('alfred-renyi', 'rare', 'matematicos', 'pro', array[]::text[], 'Alfréd Rényi', 1921),
  ('bela-bollobas', 'rare', 'matematicos', 'com', array[]::text[], 'Béla Bollobás', 1943),
  ('grigori-margulis', 'rare', 'matematicos', 'alg', array[]::text[], 'Grigori Margulis', 1946),
  ('oded-schramm', 'rare', 'matematicos', 'pro', array[]::text[], 'Oded Schramm', 1961),
  ('andrei-okunkov', 'rare', 'matematicos', 'pro', array[]::text[], 'Andréi Okúnkov', 1969),
  ('harry-kesten', 'rare', 'matematicos', 'pro', array[]::text[], 'Harry Kesten', 1931),
  ('s-r-srinivasa-varadhan', 'rare', 'matematicos', 'pro', array[]::text[], 'S. R. Srinivasa Varadhan', 1940),
  ('kenkichi-iwasawa', 'rare', 'matematicos', 'num', array[]::text[], 'Kenkichi Iwasawa', 1917),
  ('teorema-de-tales', 'rare', 'teoremas', 'geo', array[]::text[], 'Teorema de Tales', null),
  ('teorema-del-valor-intermedio', 'rare', 'teoremas', 'ana', array[]::text[], 'Teorema del valor intermedio', 1817),
  ('teorema-de-bolzano', 'rare', 'teoremas', 'ana', array[]::text[], 'Teorema de Bolzano', 1817),
  ('teorema-de-weierstrass', 'rare', 'teoremas', 'ana', array[]::text[], 'Teorema de Weierstrass', 1861),
  ('teorema-de-rolle', 'rare', 'teoremas', 'ana', array[]::text[], 'Teorema de Rolle', 1691),
  ('regla-de-l-hopital', 'rare', 'teoremas', 'ana', array[]::text[], 'Regla de L''Hôpital', 1694),
  ('teorema-de-bolzano-weierstrass', 'rare', 'teoremas', 'ana', array[]::text[], 'Teorema de Bolzano-Weierstrass', null),
  ('teorema-de-heine-borel', 'rare', 'teoremas', 'top', array[]::text[], 'Teorema de Heine-Borel', 1895),
  ('teorema-de-green', 'rare', 'teoremas', 'ana', array[]::text[], 'Teorema de Green', 1828),
  ('teorema-de-la-divergencia', 'rare', 'teoremas', 'ana', array[]::text[], 'Teorema de la divergencia', null),
  ('teorema-de-fubini', 'rare', 'teoremas', 'ana', array[]::text[], 'Teorema de Fubini', 1907),
  ('teorema-de-la-convergencia-dominada', 'rare', 'teoremas', 'ana', array[]::text[], 'Teorema de la convergencia dominada', 1904),
  ('teorema-de-wilson', 'rare', 'teoremas', 'num', array[]::text[], 'Teorema de Wilson', 1771),
  ('teorema-de-euler-sobre-congruencias', 'rare', 'teoremas', 'num', array[]::text[], 'Teorema de Euler sobre congruencias', 1763),
  ('identidad-de-bezout', 'rare', 'teoremas', 'num', array[]::text[], 'Identidad de Bézout', 1779),
  ('teorema-de-lagrange-sobre-grupos', 'rare', 'teoremas', 'alg', array[]::text[], 'Teorema de Lagrange sobre grupos', 1771),
  ('primer-teorema-de-isomorfia', 'rare', 'teoremas', 'alg', array[]::text[], 'Primer teorema de isomorfía', 1927),
  ('teorema-de-cayley', 'rare', 'teoremas', 'alg', array[]::text[], 'Teorema de Cayley', 1854),
  ('teorema-de-cayley-hamilton', 'rare', 'teoremas', 'alg', array[]::text[], 'Teorema de Cayley-Hamilton', null),
  ('teorema-rango-nulidad', 'rare', 'teoremas', 'alg', array[]::text[], 'Teorema rango-nulidad', 1884),
  ('teorema-de-rouche-frobenius', 'rare', 'teoremas', 'alg', array[]::text[], 'Teorema de Rouché-Frobenius', 1875),
  ('teorema-del-binomio', 'rare', 'teoremas', 'alg', array[]::text[], 'Teorema del binomio', null),
  ('formula-de-de-moivre', 'rare', 'teoremas', 'ana', array[]::text[], 'Fórmula de De Moivre', 1707),
  ('formula-de-euler', 'rare', 'teoremas', 'ana', array[]::text[], 'Fórmula de Euler', 1748),
  ('formula-de-stirling', 'rare', 'teoremas', 'ana', array[]::text[], 'Fórmula de Stirling', 1730),
  ('desigualdad-de-cauchy-schwarz', 'rare', 'teoremas', 'ana', array[]::text[], 'Desigualdad de Cauchy-Schwarz', 1821),
  ('desigualdad-triangular', 'rare', 'teoremas', 'geo', array[]::text[], 'Desigualdad triangular', null),
  ('desigualdad-isoperimetrica', 'rare', 'teoremas', 'geo', array[]::text[], 'Desigualdad isoperimétrica', null),
  ('desigualdad-de-jensen', 'rare', 'teoremas', 'ana', array[]::text[], 'Desigualdad de Jensen', 1906),
  ('desigualdad-de-chebyshev', 'rare', 'teoremas', 'pro', array[]::text[], 'Desigualdad de Chebyshev', 1867),
  ('problema-de-los-siete-puentes-de-konigsberg', 'rare', 'teoremas', 'com', array[]::text[], 'Problema de los siete puentes de Königsberg', 1736),
  ('teorema-de-kuratowski', 'rare', 'teoremas', 'com', array[]::text[], 'Teorema de Kuratowski', 1930),
  ('teorema-de-hall', 'rare', 'teoremas', 'com', array[]::text[], 'Teorema de Hall', 1935),
  ('teorema-de-turan', 'rare', 'teoremas', 'com', array[]::text[], 'Teorema de Turán', 1941),
  ('teorema-del-flujo-maximo-y-corte-minimo', 'rare', 'teoremas', 'com', array[]::text[], 'Teorema del flujo máximo y corte mínimo', 1956),
  ('teorema-de-los-numeros-pentagonales', 'rare', 'teoremas', 'num', array[]::text[], 'Teorema de los números pentagonales', 1750),
  ('teorema-de-borsuk-ulam', 'rare', 'teoremas', 'top', array[]::text[], 'Teorema de Borsuk-Ulam', 1933),
  ('teorema-del-sandwich-de-jamon', 'rare', 'teoremas', 'top', array[]::text[], 'Teorema del sándwich de jamón', 1938),
  ('teorema-de-seifert-van-kampen', 'rare', 'teoremas', 'top', array[]::text[], 'Teorema de Seifert-Van Kampen', 1931),
  ('teorema-de-clasificacion-de-superficies', 'rare', 'teoremas', 'top', array[]::text[], 'Teorema de clasificación de superficies', null),
  ('teorema-de-zermelo-del-buen-orden', 'rare', 'teoremas', 'log', array[]::text[], 'Teorema de Zermelo del buen orden', 1904),
  ('lema-de-zorn', 'rare', 'teoremas', 'log', array[]::text[], 'Lema de Zorn', 1935),
  ('teorema-de-lowenheim-skolem', 'rare', 'teoremas', 'log', array[]::text[], 'Teorema de Löwenheim-Skolem', 1915),
  ('teorema-de-compacidad', 'rare', 'teoremas', 'log', array[]::text[], 'Teorema de compacidad', 1930),
  ('teorema-de-perron-frobenius', 'rare', 'teoremas', 'alg', array[]::text[], 'Teorema de Perron-Frobenius', 1907),
  ('teorema-de-picard-lindelof', 'rare', 'teoremas', 'ana', array[]::text[], 'Teorema de Picard-Lindelöf', 1890),
  ('teorema-de-aproximacion-de-weierstrass', 'rare', 'teoremas', 'ana', array[]::text[], 'Teorema de aproximación de Weierstrass', 1885),
  ('teorema-de-baire', 'rare', 'teoremas', 'top', array[]::text[], 'Teorema de Baire', 1899),
  ('teorema-de-ptolomeo', 'rare', 'teoremas', 'geo', array[]::text[], 'Teorema de Ptolomeo', null),
  ('teorema-de-morley', 'rare', 'teoremas', 'geo', array[]::text[], 'Teorema de Morley', 1899),
  ('teorema-de-desargues', 'rare', 'teoremas', 'geo', array[]::text[], 'Teorema de Desargues', null),
  ('teorema-de-pascal', 'rare', 'teoremas', 'geo', array[]::text[], 'Teorema de Pascal', 1639),
  ('porismo-de-poncelet', 'rare', 'teoremas', 'geo', array[]::text[], 'Porismo de Poncelet', 1813),
  ('periodo-tres-implica-caos', 'rare', 'teoremas', 'din', array[]::text[], 'Período tres implica caos', 1975),
  ('teorema-de-poincare-bendixson', 'rare', 'teoremas', 'din', array[]::text[], 'Teorema de Poincaré-Bendixson', 1901),
  ('teorema-de-recurrencia-de-poincare', 'rare', 'teoremas', 'din', array[]::text[], 'Teorema de recurrencia de Poincaré', 1890),
  ('teorema-ergodico-de-birkhoff', 'rare', 'teoremas', 'din', array[]::text[], 'Teorema ergódico de Birkhoff', 1931),
  ('teorema-kam', 'rare', 'teoremas', 'din', array[]::text[], 'Teorema KAM', null),
  ('lema-de-yoneda', 'rare', 'teoremas', 'alg', array[]::text[], 'Lema de Yoneda', 1954),
  ('teorema-de-krull', 'rare', 'teoremas', 'alg', array[]::text[], 'Teorema de Krull', 1929),
  ('teorema-de-los-dos-cuadrados-de-fermat', 'rare', 'teoremas', 'num', array[]::text[], 'Teorema de los dos cuadrados de Fermat', 1749),
  ('teorema-de-euclides-euler', 'rare', 'teoremas', 'num', array[]::text[], 'Teorema de Euclides-Euler', null),
  ('postulado-de-bertrand', 'rare', 'teoremas', 'num', array[]::text[], 'Postulado de Bertrand', 1852),
  ('teorema-de-inmersion-de-nash', 'rare', 'teoremas', 'geo', array[]::text[], 'Teorema de inmersión de Nash', 1956),
  ('teorema-de-radon-nikodym', 'rare', 'teoremas', 'ana', array[]::text[], 'Teorema de Radon-Nikodym', 1913),
  ('lema-de-fatou', 'rare', 'teoremas', 'ana', array[]::text[], 'Lema de Fatou', 1906),
  ('teorema-de-la-convergencia-monotona', 'rare', 'teoremas', 'ana', array[]::text[], 'Teorema de la convergencia monótona', 1906),
  ('criterio-m-de-weierstrass', 'rare', 'teoremas', 'ana', array[]::text[], 'Criterio M de Weierstrass', 1880),
  ('teorema-de-dini', 'rare', 'teoremas', 'ana', array[]::text[], 'Teorema de Dini', 1878),
  ('teorema-de-reordenacion-de-riemann', 'rare', 'teoremas', 'ana', array[]::text[], 'Teorema de reordenación de Riemann', 1854),
  ('teorema-de-la-funcion-implicita', 'rare', 'teoremas', 'ana', array[]::text[], 'Teorema de la función implícita', 1878),
  ('teorema-de-stokes', 'rare', 'teoremas', 'ana', array[]::text[], 'Teorema de Stokes', 1850),
  ('teorema-de-la-integral-de-cauchy', 'rare', 'teoremas', 'ana', array[]::text[], 'Teorema de la integral de Cauchy', 1825),
  ('teorema-de-morera', 'rare', 'teoremas', 'ana', array[]::text[], 'Teorema de Morera', 1886),
  ('lema-de-schwarz', 'rare', 'teoremas', 'ana', array[]::text[], 'Lema de Schwarz', 1870),
  ('principio-de-identidad', 'rare', 'teoremas', 'ana', array[]::text[], 'Principio de identidad', null),
  ('principio-del-argumento', 'rare', 'teoremas', 'ana', array[]::text[], 'Principio del argumento', 1831),
  ('ecuaciones-de-cauchy-riemann', 'rare', 'teoremas', 'ana', array[]::text[], 'Ecuaciones de Cauchy-Riemann', null),
  ('desigualdad-de-holder', 'rare', 'teoremas', 'ana', array[]::text[], 'Desigualdad de Hölder', 1888),
  ('desigualdad-de-minkowski', 'rare', 'teoremas', 'ana', array[]::text[], 'Desigualdad de Minkowski', 1896),
  ('desigualdad-de-young', 'rare', 'teoremas', 'ana', array[]::text[], 'Desigualdad de Young', 1912),
  ('desigualdad-de-bessel', 'rare', 'teoremas', 'ana', array[]::text[], 'Desigualdad de Bessel', 1828),
  ('identidad-de-parseval', 'rare', 'teoremas', 'ana', array[]::text[], 'Identidad de Parseval', 1799),
  ('identidad-del-paralelogramo', 'rare', 'teoremas', 'ana', array[]::text[], 'Identidad del paralelogramo', null),
  ('teorema-de-la-proyeccion', 'rare', 'teoremas', 'ana', array[]::text[], 'Teorema de la proyección', null),
  ('teorema-de-convolucion', 'rare', 'teoremas', 'ana', array[]::text[], 'Teorema de convolución', null),
  ('teorema-de-fejer', 'rare', 'teoremas', 'ana', array[]::text[], 'Teorema de Fejér', 1900),
  ('teorema-de-lusin', 'rare', 'teoremas', 'ana', array[]::text[], 'Teorema de Lusin', 1912),
  ('teorema-de-egorov', 'rare', 'teoremas', 'ana', array[]::text[], 'Teorema de Egórov', 1911),
  ('teorema-de-diferenciacion-de-lebesgue', 'rare', 'teoremas', 'ana', array[]::text[], 'Teorema de diferenciación de Lebesgue', 1904),
  ('teorema-de-peano', 'rare', 'teoremas', 'ana', array[]::text[], 'Teorema de Peano', 1890),
  ('desigualdad-de-gronwall', 'rare', 'teoremas', 'ana', array[]::text[], 'Desigualdad de Grönwall', 1919),
  ('desigualdad-de-poincare', 'rare', 'teoremas', 'ana', array[]::text[], 'Desigualdad de Poincaré', 1890),
  ('segundo-teorema-de-isomorfia', 'rare', 'teoremas', 'alg', array[]::text[], 'Segundo teorema de isomorfía', 1927),
  ('teorema-de-cauchy-sobre-grupos', 'rare', 'teoremas', 'alg', array[]::text[], 'Teorema de Cauchy sobre grupos', 1845),
  ('formula-de-las-clases', 'rare', 'teoremas', 'alg', array[]::text[], 'Fórmula de las clases', null),
  ('lema-de-burnside', 'rare', 'teoremas', 'alg', array[]::text[], 'Lema de Burnside', null),
  ('teorema-de-la-orbita-y-el-estabilizador', 'rare', 'teoremas', 'alg', array[]::text[], 'Teorema de la órbita y el estabilizador', null),
  ('criterio-de-eisenstein', 'rare', 'teoremas', 'alg', array[]::text[], 'Criterio de Eisenstein', 1846),
  ('lema-de-gauss', 'rare', 'teoremas', 'alg', array[]::text[], 'Lema de Gauss', 1801),
  ('lema-de-nakayama', 'rare', 'teoremas', 'alg', array[]::text[], 'Lema de Nakayama', 1951),
  ('teorema-del-elemento-primitivo', 'rare', 'teoremas', 'alg', array[]::text[], 'Teorema del elemento primitivo', null),
  ('proceso-de-gram-schmidt', 'rare', 'teoremas', 'alg', array[]::text[], 'Proceso de Gram-Schmidt', 1883),
  ('ley-de-inercia-de-sylvester', 'rare', 'teoremas', 'alg', array[]::text[], 'Ley de inercia de Sylvester', 1852),
  ('teorema-de-los-circulos-de-gershgorin', 'rare', 'teoremas', 'alg', array[]::text[], 'Teorema de los círculos de Gershgorin', 1931),
  ('regla-de-los-signos-de-descartes', 'rare', 'teoremas', 'alg', array[]::text[], 'Regla de los signos de Descartes', 1637),
  ('formula-de-cardano', 'rare', 'teoremas', 'alg', array[]::text[], 'Fórmula de Cardano', 1545),
  ('producto-de-euler', 'rare', 'teoremas', 'num', array[]::text[], 'Producto de Euler', 1737),
  ('formula-de-inversion-de-mobius', 'rare', 'teoremas', 'num', array[]::text[], 'Fórmula de inversión de Möbius', 1832),
  ('teorema-de-aproximacion-de-dirichlet', 'rare', 'teoremas', 'num', array[]::text[], 'Teorema de aproximación de Dirichlet', 1842),
  ('teorema-de-lagrange-sobre-fracciones-continuas', 'rare', 'teoremas', 'num', array[]::text[], 'Teorema de Lagrange sobre fracciones continuas', 1770),
  ('teorema-de-zeckendorf', 'rare', 'teoremas', 'num', array[]::text[], 'Teorema de Zeckendorf', 1972),
  ('teorema-de-lucas', 'rare', 'teoremas', 'num', array[]::text[], 'Teorema de Lucas', 1878),
  ('lema-de-hensel', 'rare', 'teoremas', 'num', array[]::text[], 'Lema de Hensel', 1908),
  ('ley-de-benford', 'rare', 'teoremas', 'num', array[]::text[], 'Ley de Benford', 1881),
  ('teorema-de-los-tres-cuadrados', 'rare', 'teoremas', 'num', array[]::text[], 'Teorema de los tres cuadrados', 1798),
  ('lema-de-urysohn', 'rare', 'teoremas', 'top', array[]::text[], 'Lema de Urysohn', 1925),
  ('teorema-de-extension-de-tietze', 'rare', 'teoremas', 'top', array[]::text[], 'Teorema de extensión de Tietze', 1915),
  ('teorema-de-invariancia-del-dominio', 'rare', 'teoremas', 'top', array[]::text[], 'Teorema de invariancia del dominio', 1912),
  ('teorema-de-la-mariposa', 'rare', 'teoremas', 'geo', array[]::text[], 'Teorema de la mariposa', 1815),
  ('teorema-de-stewart', 'rare', 'teoremas', 'geo', array[]::text[], 'Teorema de Stewart', 1746),
  ('teorema-de-papo', 'rare', 'teoremas', 'geo', array[]::text[], 'Teorema de Papo', null),
  ('teorema-de-brianchon', 'rare', 'teoremas', 'geo', array[]::text[], 'Teorema de Brianchon', 1806),
  ('teorema-de-feuerbach', 'rare', 'teoremas', 'geo', array[]::text[], 'Teorema de Feuerbach', 1822),
  ('teorema-de-descartes-sobre-circulos', 'rare', 'teoremas', 'geo', array[]::text[], 'Teorema de Descartes sobre círculos', 1643),
  ('teorema-de-euler-del-triangulo', 'rare', 'teoremas', 'geo', array[]::text[], 'Teorema de Euler del triángulo', 1765),
  ('teorema-de-pappus-guldin', 'rare', 'teoremas', 'geo', array[]::text[], 'Teorema de Pappus-Guldin', null),
  ('principio-de-cavalieri', 'rare', 'teoremas', 'geo', array[]::text[], 'Principio de Cavalieri', 1635),
  ('teorema-de-poncelet-steiner', 'rare', 'teoremas', 'geo', array[]::text[], 'Teorema de Poncelet-Steiner', 1822),
  ('teorema-de-gauss-wantzel', 'rare', 'teoremas', 'geo', array[]::text[], 'Teorema de Gauss-Wantzel', 1801),
  ('teorema-de-holditch', 'rare', 'teoremas', 'geo', array[]::text[], 'Teorema de Holditch', 1858),
  ('teorema-fundamental-de-las-curvas', 'rare', 'teoremas', 'geo', array[]::text[], 'Teorema fundamental de las curvas', null),
  ('teorema-de-clairaut', 'rare', 'teoremas', 'geo', array[]::text[], 'Teorema de Clairaut', 1733),
  ('teorema-de-meusnier', 'rare', 'teoremas', 'geo', array[]::text[], 'Teorema de Meusnier', 1776),
  ('teorema-de-minkowski', 'rare', 'teoremas', 'num', array[]::text[], 'Teorema de Minkowski', 1889),
  ('teorema-de-helly', 'rare', 'teoremas', 'geo', array[]::text[], 'Teorema de Helly', 1913),
  ('teorema-de-dilworth', 'rare', 'teoremas', 'com', array[]::text[], 'Teorema de Dilworth', 1950),
  ('teorema-de-sperner', 'rare', 'teoremas', 'com', array[]::text[], 'Teorema de Sperner', 1928),
  ('lema-de-sperner', 'rare', 'teoremas', 'com', array[]::text[], 'Lema de Sperner', 1928),
  ('teorema-de-erdos-ko-rado', 'rare', 'teoremas', 'com', array[]::text[], 'Teorema de Erdős-Ko-Rado', 1961),
  ('teorema-de-erdos-szekeres', 'rare', 'teoremas', 'com', array[]::text[], 'Teorema de Erdős-Szekeres', 1935),
  ('teorema-de-van-der-waerden', 'rare', 'teoremas', 'com', array[]::text[], 'Teorema de Van der Waerden', 1927),
  ('teorema-de-konig', 'rare', 'teoremas', 'com', array[]::text[], 'Teorema de Kőnig', 1931),
  ('teorema-de-menger', 'rare', 'teoremas', 'com', array[]::text[], 'Teorema de Menger', 1927),
  ('teorema-de-dirac-sobre-ciclos', 'rare', 'teoremas', 'com', array[]::text[], 'Teorema de Dirac sobre ciclos', 1952),
  ('teorema-de-kirchhoff', 'rare', 'teoremas', 'com', array[]::text[], 'Teorema de Kirchhoff', 1847),
  ('teorema-de-vizing', 'rare', 'teoremas', 'com', array[]::text[], 'Teorema de Vizing', 1964),
  ('identidad-de-vandermonde', 'rare', 'teoremas', 'com', array[]::text[], 'Identidad de Vandermonde', 1303),
  ('teorema-de-los-monos-infinitos', 'rare', 'teoremas', 'pro', array[]::text[], 'Teorema de los monos infinitos', 1913),
  ('desigualdad-de-markov', 'rare', 'teoremas', 'pro', array[]::text[], 'Desigualdad de Márkov', null),
  ('teorema-de-gauss-markov', 'rare', 'teoremas', 'pro', array[]::text[], 'Teorema de Gauss-Márkov', 1823),
  ('cota-de-cramer-rao', 'rare', 'teoremas', 'pro', array[]::text[], 'Cota de Cramér-Rao', 1945),
  ('teorema-de-glivenko-cantelli', 'rare', 'teoremas', 'pro', array[]::text[], 'Teorema de Glivenko-Cantelli', 1933),
  ('teorema-del-votante', 'rare', 'teoremas', 'pro', array[]::text[], 'Teorema del votante', 1887),
  ('teorema-de-parada-opcional', 'rare', 'teoremas', 'pro', array[]::text[], 'Teorema de parada opcional', 1953),
  ('teorema-de-deduccion', 'rare', 'teoremas', 'log', array[]::text[], 'Teorema de deducción', 1930),
  ('teorema-de-la-jerarquia-temporal', 'rare', 'teoremas', 'log', array[]::text[], 'Teorema de la jerarquía temporal', 1965),
  ('teorema-del-valor-medio-de-cauchy', 'rare', 'teoremas', 'ana', array[]::text[], 'Teorema del valor medio de Cauchy', 1823),
  ('teorema-de-los-cinco-colores', 'rare', 'teoremas', 'com', array[]::text[], 'Teorema de los cinco colores', 1890),
  ('proceso-de-galton-watson', 'rare', 'teoremas', 'pro', array[]::text[], 'Proceso de Galton-Watson', 1874),
  ('urna-de-polya', 'rare', 'teoremas', 'pro', array[]::text[], 'Urna de Pólya', 1923),
  ('ley-del-arcoseno', 'rare', 'teoremas', 'pro', array[]::text[], 'Ley del arcoseno', 1939),
  ('teorema-de-de-finetti', 'rare', 'teoremas', 'pro', array[]::text[], 'Teorema de De Finetti', 1931),
  ('teorema-de-routh', 'rare', 'teoremas', 'geo', array[]::text[], 'Teorema de Routh', 1896),
  ('teorema-de-van-aubel', 'rare', 'teoremas', 'geo', array[]::text[], 'Teorema de Van Aubel', 1878),
  ('teorema-de-miquel', 'rare', 'teoremas', 'geo', array[]::text[], 'Teorema de Miquel', 1838),
  ('teorema-japones', 'rare', 'teoremas', 'geo', array[]::text[], 'Teorema japonés', null),
  ('teorema-de-erdos-mordell', 'rare', 'teoremas', 'geo', array[]::text[], 'Teorema de Erdős-Mordell', 1935),
  ('teorema-de-steiner-lehmus', 'rare', 'teoremas', 'geo', array[]::text[], 'Teorema de Steiner-Lehmus', 1840),
  ('recta-de-simson', 'rare', 'teoremas', 'geo', array[]::text[], 'Recta de Simson', 1797),
  ('teorema-de-pitot', 'rare', 'teoremas', 'geo', array[]::text[], 'Teorema de Pitot', 1725),
  ('teorema-de-los-tres-circulos-de-monge', 'rare', 'teoremas', 'geo', array[]::text[], 'Teorema de los tres círculos de Monge', null),
  ('teorema-de-schoenflies', 'rare', 'teoremas', 'top', array[]::text[], 'Teorema de Schoenflies', 1906),
  ('problema-de-dido', 'rare', 'teoremas', 'geo', array[]::text[], 'Problema de Dido', null),
  ('continuidad', 'rare', 'definiciones', 'ana', array[]::text[], 'Continuidad', null),
  ('serie-de-taylor', 'rare', 'definiciones', 'ana', array[]::text[], 'Serie de Taylor', 1715),
  ('serie-de-fourier', 'rare', 'definiciones', 'ana', array[]::text[], 'Serie de Fourier', 1807),
  ('funcion-holomorfa', 'rare', 'definiciones', 'ana', array[]::text[], 'Función holomorfa', null),
  ('delta-de-dirac', 'rare', 'definiciones', 'ana', array[]::text[], 'Delta de Dirac', 1927),
  ('transformada-de-laplace', 'rare', 'definiciones', 'ana', array[]::text[], 'Transformada de Laplace', 1785),
  ('gradiente', 'rare', 'definiciones', 'ana', array[]::text[], 'Gradiente', null),
  ('laplaciano', 'rare', 'definiciones', 'ana', array[]::text[], 'Laplaciano', 1782),
  ('ecuacion-diferencial', 'rare', 'definiciones', 'ana', array[]::text[], 'Ecuación diferencial', null),
  ('ecuacion-del-calor', 'rare', 'definiciones', 'apl', array[]::text[], 'Ecuación del calor', 1822),
  ('ecuacion-de-ondas', 'rare', 'definiciones', 'apl', array[]::text[], 'Ecuación de ondas', 1747),
  ('espacio-de-banach', 'rare', 'definiciones', 'ana', array[]::text[], 'Espacio de Banach', 1920),
  ('espacio-metrico', 'rare', 'definiciones', 'top', array[]::text[], 'Espacio métrico', 1906),
  ('topologia', 'rare', 'definiciones', 'top', array[]::text[], 'Topología', 1914),
  ('compacidad', 'rare', 'definiciones', 'top', array[]::text[], 'Compacidad', 1923),
  ('homeomorfismo', 'rare', 'definiciones', 'top', array[]::text[], 'Homeomorfismo', 1895),
  ('caracteristica-de-euler', 'rare', 'definiciones', 'top', array[]::text[], 'Característica de Euler', 1758),
  ('nudo', 'rare', 'definiciones', 'top', array[]::text[], 'Nudo', null),
  ('toro', 'rare', 'definiciones', 'top', array[]::text[], 'Toro', null),
  ('espacio-proyectivo', 'rare', 'definiciones', 'geo', array[]::text[], 'Espacio proyectivo', 1822),
  ('geodesica', 'rare', 'definiciones', 'geo', array[]::text[], 'Geodésica', null),
  ('geometria-hiperbolica', 'rare', 'definiciones', 'geo', array[]::text[], 'Geometría hiperbólica', null),
  ('anillo', 'rare', 'definiciones', 'alg', array[]::text[], 'Anillo', null),
  ('cuerpo', 'rare', 'definiciones', 'alg', array[]::text[], 'Cuerpo', 1871),
  ('ideal', 'rare', 'definiciones', 'alg', array[]::text[], 'Ideal', 1871),
  ('homomorfismo', 'rare', 'definiciones', 'alg', array[]::text[], 'Homomorfismo', null),
  ('grupo-simetrico', 'rare', 'definiciones', 'alg', array[]::text[], 'Grupo simétrico', 1815),
  ('autovalores-y-autovectores', 'rare', 'definiciones', 'alg', array[]::text[], 'Autovalores y autovectores', null),
  ('determinante', 'rare', 'definiciones', 'alg', array[]::text[], 'Determinante', 1683),
  ('cuerpo-finito', 'rare', 'definiciones', 'alg', array[]::text[], 'Cuerpo finito', 1830),
  ('producto-tensorial', 'rare', 'definiciones', 'alg', array[]::text[], 'Producto tensorial', 1938),
  ('funtor', 'rare', 'definiciones', 'alg', array[]::text[], 'Funtor', null),
  ('funcion-phi-de-euler', 'rare', 'definiciones', 'num', array[]::text[], 'Función φ de Euler', 1763),
  ('funcion-de-mobius', 'rare', 'definiciones', 'num', array[]::text[], 'Función de Möbius', 1832),
  ('congruencia', 'rare', 'definiciones', 'num', array[]::text[], 'Congruencia', 1801),
  ('fraccion-continua', 'rare', 'definiciones', 'num', array[]::text[], 'Fracción continua', 1737),
  ('ecuacion-de-pell', 'rare', 'definiciones', 'num', array[]::text[], 'Ecuación de Pell', null),
  ('numero-algebraico', 'rare', 'definiciones', 'num', array[]::text[], 'Número algebraico', null),
  ('constante-de-euler-mascheroni', 'rare', 'definiciones', 'ana', array[]::text[], 'Constante de Euler-Mascheroni', null),
  ('criptografia-rsa', 'rare', 'definiciones', 'num', array[]::text[], 'Criptografía RSA', 1977),
  ('numero-cardinal', 'rare', 'definiciones', 'log', array[]::text[], 'Número cardinal', 1878),
  ('numero-ordinal', 'rare', 'definiciones', 'log', array[]::text[], 'Número ordinal', 1883),
  ('axiomas-de-peano', 'rare', 'definiciones', 'log', array[]::text[], 'Axiomas de Peano', 1889),
  ('paradoja-de-russell', 'rare', 'definiciones', 'log', array[]::text[], 'Paradoja de Russell', 1901),
  ('calculo-lambda', 'rare', 'definiciones', 'log', array[]::text[], 'Cálculo lambda', 1936),
  ('funcion-de-ackermann', 'rare', 'definiciones', 'log', array[]::text[], 'Función de Ackermann', 1928),
  ('numero-de-ramsey', 'rare', 'definiciones', 'com', array[]::text[], 'Número de Ramsey', 1930),
  ('grafo', 'rare', 'definiciones', 'com', array[]::text[], 'Grafo', 1736),
  ('funcion-generatriz', 'rare', 'definiciones', 'com', array[]::text[], 'Función generatriz', 1730),
  ('numeros-de-catalan', 'rare', 'definiciones', 'com', array[]::text[], 'Números de Catalan', null),
  ('cadena-de-markov', 'rare', 'definiciones', 'pro', array[]::text[], 'Cadena de Márkov', 1906),
  ('movimiento-browniano', 'rare', 'definiciones', 'pro', array[]::text[], 'Movimiento browniano', null),
  ('martingala', 'rare', 'definiciones', 'pro', array[]::text[], 'Martingala', null),
  ('distribucion-de-poisson', 'rare', 'definiciones', 'pro', array[]::text[], 'Distribución de Poisson', 1837),
  ('espacio-de-probabilidad', 'rare', 'definiciones', 'pro', array[]::text[], 'Espacio de probabilidad', 1933),
  ('entropia-de-shannon', 'rare', 'definiciones', 'apl', array[]::text[], 'Entropía de Shannon', 1948),
  ('aplicacion-logistica', 'rare', 'definiciones', 'din', array[]::text[], 'Aplicación logística', 1976),
  ('conjunto-de-cantor', 'rare', 'definiciones', 'din', array[]::text[], 'Conjunto de Cantor', 1883),
  ('triangulo-de-sierpinski', 'rare', 'definiciones', 'din', array[]::text[], 'Triángulo de Sierpinski', 1915),
  ('curva-de-koch', 'rare', 'definiciones', 'din', array[]::text[], 'Curva de Koch', 1904),
  ('conjunto-de-julia', 'rare', 'definiciones', 'din', array[]::text[], 'Conjunto de Julia', 1918),
  ('exponente-de-liapunov', 'rare', 'definiciones', 'din', array[]::text[], 'Exponente de Liapunov', 1892),
  ('metodo-de-newton', 'rare', 'definiciones', 'apl', array[]::text[], 'Método de Newton', null),
  ('transformada-rapida-de-fourier', 'rare', 'definiciones', 'apl', array[]::text[], 'Transformada rápida de Fourier', 1965),
  ('equilibrio-de-nash', 'rare', 'definiciones', 'apl', array[]::text[], 'Equilibrio de Nash', 1950),
  ('multiplicadores-de-lagrange', 'rare', 'definiciones', 'apl', array[]::text[], 'Multiplicadores de Lagrange', 1788),
  ('teselacion-de-penrose', 'rare', 'definiciones', 'geo', array[]::text[], 'Teselación de Penrose', 1974),
  ('integral-de-lebesgue-stieltjes', 'rare', 'definiciones', 'ana', array[]::text[], 'Integral de Lebesgue-Stieltjes', null),
  ('integral-de-riemann', 'rare', 'definiciones', 'ana', array[]::text[], 'Integral de Riemann', 1854),
  ('sucesion-de-funciones', 'rare', 'definiciones', 'ana', array[]::text[], 'Sucesión de funciones', null),
  ('serie-de-potencias', 'rare', 'definiciones', 'ana', array[]::text[], 'Serie de potencias', null),
  ('serie-de-laurent', 'rare', 'definiciones', 'ana', array[]::text[], 'Serie de Laurent', 1843),
  ('continuidad-uniforme', 'rare', 'definiciones', 'ana', array[]::text[], 'Continuidad uniforme', 1870),
  ('sucesion-de-cauchy', 'rare', 'definiciones', 'ana', array[]::text[], 'Sucesión de Cauchy', 1821),
  ('funcion-lipschitziana', 'rare', 'definiciones', 'ana', array[]::text[], 'Función lipschitziana', 1864),
  ('funcion-de-variacion-acotada', 'rare', 'definiciones', 'ana', array[]::text[], 'Función de variación acotada', 1881),
  ('funcion-absolutamente-continua', 'rare', 'definiciones', 'ana', array[]::text[], 'Función absolutamente continua', 1905),
  ('limite-superior-e-inferior', 'rare', 'definiciones', 'ana', array[]::text[], 'Límite superior e inferior', null),
  ('matriz-jacobiana', 'rare', 'definiciones', 'ana', array[]::text[], 'Matriz jacobiana', 1841),
  ('matriz-hessiana', 'rare', 'definiciones', 'ana', array[]::text[], 'Matriz hessiana', null),
  ('divergencia', 'rare', 'definiciones', 'ana', array[]::text[], 'Divergencia', 1878),
  ('rotacional', 'rare', 'definiciones', 'ana', array[]::text[], 'Rotacional', 1871),
  ('convolucion', 'rare', 'definiciones', 'ana', array[]::text[], 'Convolución', null),
  ('escalera-del-diablo', 'rare', 'definiciones', 'ana', array[]::text[], 'Escalera del diablo', 1884),
  ('fenomeno-de-gibbs', 'rare', 'definiciones', 'ana', array[]::text[], 'Fenómeno de Gibbs', 1848),
  ('nucleo-de-dirichlet', 'rare', 'definiciones', 'ana', array[]::text[], 'Núcleo de Dirichlet', 1829),
  ('sigma-algebra', 'rare', 'definiciones', 'ana', array[]::text[], 'σ-álgebra', null),
  ('funcion-medible', 'rare', 'definiciones', 'ana', array[]::text[], 'Función medible', 1902),
  ('conjunto-de-vitali', 'rare', 'definiciones', 'ana', array[]::text[], 'Conjunto de Vitali', 1905),
  ('conjunto-de-medida-nula', 'rare', 'definiciones', 'ana', array[]::text[], 'Conjunto de medida nula', null),
  ('medida-de-haar', 'rare', 'definiciones', 'ana', array[]::text[], 'Medida de Haar', 1933),
  ('espacio-prehilbertiano', 'rare', 'definiciones', 'ana', array[]::text[], 'Espacio prehilbertiano', null),
  ('proyeccion-ortogonal', 'rare', 'definiciones', 'ana', array[]::text[], 'Proyección ortogonal', null),
  ('base-ortonormal', 'rare', 'definiciones', 'alg', array[]::text[], 'Base ortonormal', 1883),
  ('norma', 'rare', 'definiciones', 'ana', array[]::text[], 'Norma', null),
  ('operador-acotado', 'rare', 'definiciones', 'ana', array[]::text[], 'Operador acotado', null),
  ('operador-compacto', 'rare', 'definiciones', 'ana', array[]::text[], 'Operador compacto', null),
  ('operador-autoadjunto', 'rare', 'definiciones', 'ana', array[]::text[], 'Operador autoadjunto', null),
  ('espectro-de-un-operador', 'rare', 'definiciones', 'ana', array[]::text[], 'Espectro de un operador', null),
  ('convergencia-debil', 'rare', 'definiciones', 'ana', array[]::text[], 'Convergencia débil', null),
  ('derivada-debil', 'rare', 'definiciones', 'ana', array[]::text[], 'Derivada débil', null),
  ('algebra-de-banach', 'rare', 'definiciones', 'ana', array[]::text[], 'Álgebra de Banach', 1939),
  ('c-algebra', 'rare', 'definiciones', 'ana', array[]::text[], 'C*-álgebra', 1943),
  ('funcion-de-green', 'rare', 'definiciones', 'ana', array[]::text[], 'Función de Green', 1828),
  ('espacio-de-schwartz', 'rare', 'definiciones', 'ana', array[]::text[], 'Espacio de Schwartz', null),
  ('funcion-meromorfa', 'rare', 'definiciones', 'ana', array[]::text[], 'Función meromorfa', null),
  ('singularidad-esencial', 'rare', 'definiciones', 'ana', array[]::text[], 'Singularidad esencial', null),
  ('residuo', 'rare', 'definiciones', 'ana', array[]::text[], 'Residuo', 1826),
  ('indice-de-una-curva', 'rare', 'definiciones', 'ana', array[]::text[], 'Índice de una curva', null),
  ('transformacion-de-mobius', 'rare', 'definiciones', 'ana', array[]::text[], 'Transformación de Möbius', 1855),
  ('transformacion-conforme', 'rare', 'definiciones', 'ana', array[]::text[], 'Transformación conforme', 1825),
  ('esfera-de-riemann', 'rare', 'definiciones', 'ana', array[]::text[], 'Esfera de Riemann', 1857),
  ('continuacion-analitica', 'rare', 'definiciones', 'ana', array[]::text[], 'Continuación analítica', null),
  ('funcion-armonica', 'rare', 'definiciones', 'ana', array[]::text[], 'Función armónica', null),
  ('funcion-eliptica', 'rare', 'definiciones', 'ana', array[]::text[], 'Función elíptica', 1827),
  ('funcion-p-de-weierstrass', 'rare', 'definiciones', 'ana', array[]::text[], 'Función ℘ de Weierstrass', 1862),
  ('funcion-theta', 'rare', 'definiciones', 'ana', array[]::text[], 'Función theta', 1829),
  ('funcion-beta', 'rare', 'definiciones', 'ana', array[]::text[], 'Función beta', 1730),
  ('funciones-de-bessel', 'rare', 'definiciones', 'ana', array[]::text[], 'Funciones de Bessel', 1824),
  ('funcion-w-de-lambert', 'rare', 'definiciones', 'ana', array[]::text[], 'Función W de Lambert', null),
  ('funcion-hipergeometrica', 'rare', 'definiciones', 'ana', array[]::text[], 'Función hipergeométrica', 1812),
  ('integral-eliptica', 'rare', 'definiciones', 'ana', array[]::text[], 'Integral elíptica', null),
  ('polinomios-ortogonales', 'rare', 'definiciones', 'ana', array[]::text[], 'Polinomios ortogonales', null),
  ('polinomios-de-chebyshev', 'rare', 'definiciones', 'ana', array[]::text[], 'Polinomios de Chebyshev', 1854),
  ('polinomios-de-legendre', 'rare', 'definiciones', 'ana', array[]::text[], 'Polinomios de Legendre', 1782),
  ('polinomios-de-hermite', 'rare', 'definiciones', 'ana', array[]::text[], 'Polinomios de Hermite', 1864),
  ('dimension-de-hausdorff', 'rare', 'definiciones', 'din', array[]::text[], 'Dimensión de Hausdorff', 1918),
  ('grupo-ciclico', 'rare', 'definiciones', 'alg', array[]::text[], 'Grupo cíclico', null),
  ('subgrupo-normal', 'rare', 'definiciones', 'alg', array[]::text[], 'Subgrupo normal', 1832),
  ('grupo-cociente', 'rare', 'definiciones', 'alg', array[]::text[], 'Grupo cociente', 1889),
  ('grupo-alternado', 'rare', 'definiciones', 'alg', array[]::text[], 'Grupo alternado', null),
  ('grupo-diedrico', 'rare', 'definiciones', 'alg', array[]::text[], 'Grupo diédrico', null),
  ('grupo-libre', 'rare', 'definiciones', 'alg', array[]::text[], 'Grupo libre', 1882),
  ('accion-de-un-grupo', 'rare', 'definiciones', 'alg', array[]::text[], 'Acción de un grupo', null),
  ('clase-de-conjugacion', 'rare', 'definiciones', 'alg', array[]::text[], 'Clase de conjugación', null),
  ('producto-semidirecto', 'rare', 'definiciones', 'alg', array[]::text[], 'Producto semidirecto', null),
  ('grupo-resoluble', 'rare', 'definiciones', 'alg', array[]::text[], 'Grupo resoluble', null),
  ('grupo-lineal-general', 'rare', 'definiciones', 'alg', array[]::text[], 'Grupo lineal general', 1870),
  ('grupo-ortogonal', 'rare', 'definiciones', 'alg', array[]::text[], 'Grupo ortogonal', null),
  ('grafo-de-cayley', 'rare', 'definiciones', 'alg', array[]::text[], 'Grafo de Cayley', 1878),
  ('grupo-de-trenzas', 'rare', 'definiciones', 'alg', array[]::text[], 'Grupo de trenzas', 1925),
  ('grupo-cuaternio', 'rare', 'definiciones', 'alg', array[]::text[], 'Grupo cuaternio', 1843),
  ('extension-de-cuerpos', 'rare', 'definiciones', 'alg', array[]::text[], 'Extensión de cuerpos', 1910),
  ('clausura-algebraica', 'rare', 'definiciones', 'alg', array[]::text[], 'Clausura algebraica', 1910),
  ('polinomio-irreducible', 'rare', 'definiciones', 'alg', array[]::text[], 'Polinomio irreducible', null),
  ('polinomio-ciclotomico', 'rare', 'definiciones', 'alg', array[]::text[], 'Polinomio ciclotómico', 1801),
  ('anillos-zn', 'rare', 'definiciones', 'alg', array[]::text[], 'Anillos ℤₙ', 1801),
  ('cuerpos-zp', 'rare', 'definiciones', 'alg', array[]::text[], 'Cuerpos ℤₚ', 1801),
  ('dominio-de-integridad', 'rare', 'definiciones', 'alg', array[]::text[], 'Dominio de integridad', null),
  ('dominio-de-ideales-principales', 'rare', 'definiciones', 'alg', array[]::text[], 'Dominio de ideales principales', null),
  ('dominio-de-factorizacion-unica', 'rare', 'definiciones', 'alg', array[]::text[], 'Dominio de factorización única', null),
  ('ideal-primo', 'rare', 'definiciones', 'alg', array[]::text[], 'Ideal primo', 1871),
  ('ideal-maximal', 'rare', 'definiciones', 'alg', array[]::text[], 'Ideal maximal', null),
  ('anillo-cociente', 'rare', 'definiciones', 'alg', array[]::text[], 'Anillo cociente', null),
  ('anillo-noetheriano', 'rare', 'definiciones', 'alg', array[]::text[], 'Anillo noetheriano', 1921),
  ('enteros-de-gauss', 'rare', 'definiciones', 'num', array[]::text[], 'Enteros de Gauss', 1832),
  ('localizacion', 'rare', 'definiciones', 'alg', array[]::text[], 'Localización', 1938),
  ('sucesion-exacta', 'rare', 'definiciones', 'alg', array[]::text[], 'Sucesión exacta', 1941),
  ('caracter-de-un-grupo', 'rare', 'definiciones', 'alg', array[]::text[], 'Carácter de un grupo', 1896),
  ('sistema-de-raices', 'rare', 'definiciones', 'alg', array[]::text[], 'Sistema de raíces', null),
  ('diagrama-de-dynkin', 'rare', 'definiciones', 'alg', array[]::text[], 'Diagrama de Dynkin', 1947),
  ('algebra-de-clifford', 'rare', 'definiciones', 'alg', array[]::text[], 'Álgebra de Clifford', 1878),
  ('funtor-adjunto', 'rare', 'definiciones', 'alg', array[]::text[], 'Funtor adjunto', 1958),
  ('transformacion-natural', 'rare', 'definiciones', 'alg', array[]::text[], 'Transformación natural', 1945),
  ('topos', 'rare', 'definiciones', 'log', array[]::text[], 'Topos', null),
  ('base-de-grobner', 'rare', 'definiciones', 'alg', array[]::text[], 'Base de Gröbner', 1965),
  ('forma-canonica-de-jordan', 'rare', 'definiciones', 'alg', array[]::text[], 'Forma canónica de Jordan', 1870),
  ('descomposicion-en-valores-singulares', 'rare', 'definiciones', 'alg', array[]::text[], 'Descomposición en valores singulares', 1873),
  ('forma-cuadratica', 'rare', 'definiciones', 'alg', array[]::text[], 'Forma cuadrática', 1801),
  ('matriz-definida-positiva', 'rare', 'definiciones', 'alg', array[]::text[], 'Matriz definida positiva', null),
  ('producto-exterior', 'rare', 'definiciones', 'alg', array[]::text[], 'Producto exterior', 1844),
  ('tensor', 'rare', 'definiciones', 'alg', array[]::text[], 'Tensor', 1900),
  ('exponencial-de-una-matriz', 'rare', 'definiciones', 'alg', array[]::text[], 'Exponencial de una matriz', null),
  ('cuerpo-de-numeros', 'rare', 'definiciones', 'num', array[]::text[], 'Cuerpo de números', 1871),
  ('grupo-de-clases-de-ideales', 'rare', 'definiciones', 'num', array[]::text[], 'Grupo de clases de ideales', null),
  ('residuo-cuadratico', 'rare', 'definiciones', 'num', array[]::text[], 'Residuo cuadrático', null),
  ('simbolo-de-legendre', 'rare', 'definiciones', 'num', array[]::text[], 'Símbolo de Legendre', 1798),
  ('raiz-primitiva', 'rare', 'definiciones', 'num', array[]::text[], 'Raíz primitiva', null),
  ('funcion-contador-de-primos', 'rare', 'definiciones', 'num', array[]::text[], 'Función contador de primos', null),
  ('caracter-de-dirichlet', 'rare', 'definiciones', 'num', array[]::text[], 'Carácter de Dirichlet', 1837),
  ('serie-de-dirichlet', 'rare', 'definiciones', 'num', array[]::text[], 'Serie de Dirichlet', null),
  ('funcion-de-von-mangoldt', 'rare', 'definiciones', 'num', array[]::text[], 'Función de Von Mangoldt', null),
  ('numero-de-carmichael', 'rare', 'definiciones', 'num', array[]::text[], 'Número de Carmichael', 1910),
  ('numero-normal', 'rare', 'definiciones', 'num', array[]::text[], 'Número normal', 1909),
  ('numero-de-liouville', 'rare', 'definiciones', 'num', array[]::text[], 'Número de Liouville', 1844),
  ('constante-de-apery', 'rare', 'definiciones', 'num', array[]::text[], 'Constante de Apéry', 1978),
  ('particion-de-un-entero', 'rare', 'definiciones', 'num', array[]::text[], 'Partición de un entero', 1748),
  ('funcion-tau-de-ramanujan', 'rare', 'definiciones', 'num', array[]::text[], 'Función tau de Ramanujan', 1916),
  ('espiral-de-ulam', 'rare', 'definiciones', 'num', array[]::text[], 'Espiral de Ulam', 1963),
  ('numero-de-skewes', 'rare', 'definiciones', 'num', array[]::text[], 'Número de Skewes', 1933),
  ('ecuacion-diofantica', 'rare', 'definiciones', 'num', array[]::text[], 'Ecuación diofántica', null),
  ('funcion-divisor', 'rare', 'definiciones', 'num', array[]::text[], 'Función divisor', null),
  ('curva-modular', 'rare', 'definiciones', 'num', array[]::text[], 'Curva modular', null),
  ('numeros-constructibles', 'rare', 'definiciones', 'geo', array[]::text[], 'Números constructibles', 1837),
  ('test-de-miller-rabin', 'rare', 'definiciones', 'num', array[]::text[], 'Test de Miller-Rabin', 1976),
  ('superficie-minima', 'rare', 'definiciones', 'geo', array[]::text[], 'Superficie mínima', 1762),
  ('catenoide', 'rare', 'definiciones', 'geo', array[]::text[], 'Catenoide', 1744),
  ('helicoide', 'rare', 'definiciones', 'geo', array[]::text[], 'Helicoide', 1776),
  ('pseudoesfera', 'rare', 'definiciones', 'geo', array[]::text[], 'Pseudoesfera', 1868),
  ('curvatura-de-una-curva', 'rare', 'definiciones', 'geo', array[]::text[], 'Curvatura de una curva', null),
  ('torsion-de-una-curva', 'rare', 'definiciones', 'geo', array[]::text[], 'Torsión de una curva', null),
  ('triedro-de-frenet', 'rare', 'definiciones', 'geo', array[]::text[], 'Triedro de Frenet', 1847),
  ('primera-forma-fundamental', 'rare', 'definiciones', 'geo', array[]::text[], 'Primera forma fundamental', 1827),
  ('segunda-forma-fundamental', 'rare', 'definiciones', 'geo', array[]::text[], 'Segunda forma fundamental', 1827),
  ('curvatura-de-gauss', 'rare', 'definiciones', 'geo', array[]::text[], 'Curvatura de Gauss', 1827),
  ('curvatura-media', 'rare', 'definiciones', 'geo', array[]::text[], 'Curvatura media', 1831),
  ('curvaturas-principales', 'rare', 'definiciones', 'geo', array[]::text[], 'Curvaturas principales', 1760),
  ('aplicacion-de-gauss', 'rare', 'definiciones', 'geo', array[]::text[], 'Aplicación de Gauss', 1827),
  ('superficie-reglada', 'rare', 'definiciones', 'geo', array[]::text[], 'Superficie reglada', null),
  ('superficie-desarrollable', 'rare', 'definiciones', 'geo', array[]::text[], 'Superficie desarrollable', 1772),
  ('triangulo-geodesico', 'rare', 'definiciones', 'geo', array[]::text[], 'Triángulo geodésico', 1827),
  ('triangulo-esferico', 'rare', 'definiciones', 'geo', array[]::text[], 'Triángulo esférico', null),
  ('simbolos-de-christoffel', 'rare', 'definiciones', 'geo', array[]::text[], 'Símbolos de Christoffel', 1869),
  ('derivada-covariante', 'rare', 'definiciones', 'geo', array[]::text[], 'Derivada covariante', 1900),
  ('transporte-paralelo', 'rare', 'definiciones', 'geo', array[]::text[], 'Transporte paralelo', 1917),
  ('curvatura-seccional', 'rare', 'definiciones', 'geo', array[]::text[], 'Curvatura seccional', 1854),
  ('curvatura-escalar', 'rare', 'definiciones', 'geo', array[]::text[], 'Curvatura escalar', null),
  ('variedad-riemanniana', 'rare', 'definiciones', 'geo', array[]::text[], 'Variedad riemanniana', 1854),
  ('aplicacion-exponencial', 'rare', 'definiciones', 'geo', array[]::text[], 'Aplicación exponencial', null),
  ('campo-de-jacobi', 'rare', 'definiciones', 'geo', array[]::text[], 'Campo de Jacobi', null),
  ('formula-de-la-primera-variacion', 'rare', 'definiciones', 'geo', array[]::text[], 'Fórmula de la primera variación', null),
  ('formula-de-la-segunda-variacion', 'rare', 'definiciones', 'geo', array[]::text[], 'Fórmula de la segunda variación', null),
  ('holonomia', 'rare', 'definiciones', 'geo', array[]::text[], 'Holonomía', 1926),
  ('derivada-de-lie', 'rare', 'definiciones', 'geo', array[]::text[], 'Derivada de Lie', 1931),
  ('derivada-exterior', 'rare', 'definiciones', 'geo', array[]::text[], 'Derivada exterior', 1899),
  ('espacio-tangente', 'rare', 'definiciones', 'geo', array[]::text[], 'Espacio tangente', null),
  ('fibrado-principal', 'rare', 'definiciones', 'geo', array[]::text[], 'Fibrado principal', null),
  ('clases-de-chern', 'rare', 'definiciones', 'geo', array[]::text[], 'Clases de Chern', 1946),
  ('variedad-de-kahler', 'rare', 'definiciones', 'geo', array[]::text[], 'Variedad de Kähler', 1933),
  ('topologia-de-zariski', 'rare', 'definiciones', 'geo', array[]::text[], 'Topología de Zariski', null),
  ('genero-de-una-superficie', 'rare', 'definiciones', 'top', array[]::text[], 'Género de una superficie', null),
  ('grassmanniana', 'rare', 'definiciones', 'geo', array[]::text[], 'Grassmanniana', null),
  ('variedad-abeliana', 'rare', 'definiciones', 'geo', array[]::text[], 'Variedad abeliana', null),
  ('disco-de-poincare', 'rare', 'definiciones', 'geo', array[]::text[], 'Disco de Poincaré', 1868),
  ('razon-doble', 'rare', 'definiciones', 'geo', array[]::text[], 'Razón doble', null),
  ('inversion-geometrica', 'rare', 'definiciones', 'geo', array[]::text[], 'Inversión geométrica', null),
  ('proyeccion-estereografica', 'rare', 'definiciones', 'geo', array[]::text[], 'Proyección estereográfica', null),
  ('teseracto', 'rare', 'definiciones', 'geo', array[]::text[], 'Teseracto', 1888),
  ('grupos-cristalograficos-planos', 'rare', 'definiciones', 'geo', array[]::text[], 'Grupos cristalográficos planos', 1891),
  ('geometria-esferica', 'rare', 'definiciones', 'geo', array[]::text[], 'Geometría esférica', null),
  ('espacio-de-minkowski', 'rare', 'definiciones', 'geo', array[]::text[], 'Espacio de Minkowski', 1908),
  ('diagrama-de-voronoi', 'rare', 'definiciones', 'geo', array[]::text[], 'Diagrama de Voronói', 1908),
  ('triangulacion-de-delaunay', 'rare', 'definiciones', 'geo', array[]::text[], 'Triangulación de Delaunay', 1934),
  ('cuadratura-del-circulo', 'rare', 'definiciones', 'geo', array[]::text[], 'Cuadratura del círculo', null),
  ('duplicacion-del-cubo', 'rare', 'definiciones', 'geo', array[]::text[], 'Duplicación del cubo', null),
  ('triseccion-del-angulo', 'rare', 'definiciones', 'geo', array[]::text[], 'Trisección del ángulo', null),
  ('geometria-proyectiva', 'rare', 'definiciones', 'geo', array[]::text[], 'Geometría proyectiva', null),
  ('triangulacion', 'rare', 'definiciones', 'top', array[]::text[], 'Triangulación', 1899),
  ('complejo-simplicial', 'rare', 'definiciones', 'top', array[]::text[], 'Complejo simplicial', 1899),
  ('complejo-cw', 'rare', 'definiciones', 'top', array[]::text[], 'Complejo CW', 1949),
  ('numeros-de-betti', 'rare', 'definiciones', 'top', array[]::text[], 'Números de Betti', 1871),
  ('equivalencia-homotopica', 'rare', 'definiciones', 'top', array[]::text[], 'Equivalencia homotópica', null),
  ('espacio-simplemente-conexo', 'rare', 'definiciones', 'top', array[]::text[], 'Espacio simplemente conexo', null),
  ('grado-de-una-aplicacion', 'rare', 'definiciones', 'top', array[]::text[], 'Grado de una aplicación', 1911),
  ('espacio-de-hausdorff', 'rare', 'definiciones', 'top', array[]::text[], 'Espacio de Hausdorff', 1914),
  ('topologia-producto', 'rare', 'definiciones', 'top', array[]::text[], 'Topología producto', 1930),
  ('topologia-cociente', 'rare', 'definiciones', 'top', array[]::text[], 'Topología cociente', null),
  ('compactificacion-de-alexandrov', 'rare', 'definiciones', 'top', array[]::text[], 'Compactificación de Alexándrov', 1924),
  ('curva-seno-del-topologo', 'rare', 'definiciones', 'top', array[]::text[], 'Curva seno del topólogo', null),
  ('variedad-orientable', 'rare', 'definiciones', 'top', array[]::text[], 'Variedad orientable', null),
  ('plano-proyectivo-real', 'rare', 'definiciones', 'top', array[]::text[], 'Plano proyectivo real', null),
  ('suma-conexa', 'rare', 'definiciones', 'top', array[]::text[], 'Suma conexa', null),
  ('esfera-cornuda-de-alexander', 'rare', 'definiciones', 'top', array[]::text[], 'Esfera cornuda de Alexander', 1924),
  ('polinomio-de-jones', 'rare', 'definiciones', 'top', array[]::text[], 'Polinomio de Jones', 1984),
  ('polinomio-de-alexander', 'rare', 'definiciones', 'top', array[]::text[], 'Polinomio de Alexander', 1923),
  ('movimientos-de-reidemeister', 'rare', 'definiciones', 'top', array[]::text[], 'Movimientos de Reidemeister', 1927),
  ('numero-de-enlace', 'rare', 'definiciones', 'top', array[]::text[], 'Número de enlace', 1833),
  ('anillos-de-borromeo', 'rare', 'definiciones', 'top', array[]::text[], 'Anillos de Borromeo', null),
  ('funcion-de-morse', 'rare', 'definiciones', 'top', array[]::text[], 'Función de Morse', null),
  ('cobordismo', 'rare', 'definiciones', 'top', array[]::text[], 'Cobordismo', 1954),
  ('difeomorfismo', 'rare', 'definiciones', 'top', array[]::text[], 'Difeomorfismo', null),
  ('particion-de-la-unidad', 'rare', 'definiciones', 'top', array[]::text[], 'Partición de la unidad', 1937),
  ('homologia-persistente', 'rare', 'definiciones', 'top', array[]::text[], 'Homología persistente', 2000),
  ('espacio-metrico-completo', 'rare', 'definiciones', 'top', array[]::text[], 'Espacio métrico completo', null),
  ('grafo-plano', 'rare', 'definiciones', 'com', array[]::text[], 'Grafo plano', null),
  ('coloracion-de-grafos', 'rare', 'definiciones', 'com', array[]::text[], 'Coloración de grafos', 1852),
  ('polinomio-cromatico', 'rare', 'definiciones', 'com', array[]::text[], 'Polinomio cromático', 1912),
  ('grafo-de-petersen', 'rare', 'definiciones', 'com', array[]::text[], 'Grafo de Petersen', 1898),
  ('matriz-laplaciana', 'rare', 'definiciones', 'com', array[]::text[], 'Matriz laplaciana', 1847),
  ('grafo-aleatorio', 'rare', 'definiciones', 'com', array[]::text[], 'Grafo aleatorio', 1959),
  ('grafo-expansor', 'rare', 'definiciones', 'com', array[]::text[], 'Grafo expansor', 1973),
  ('menor-de-un-grafo', 'rare', 'definiciones', 'com', array[]::text[], 'Menor de un grafo', 1937),
  ('problema-del-viajante', 'rare', 'definiciones', 'com', array[]::text[], 'Problema del viajante', null),
  ('numeros-de-stirling', 'rare', 'definiciones', 'com', array[]::text[], 'Números de Stirling', 1730),
  ('numeros-de-bell', 'rare', 'definiciones', 'com', array[]::text[], 'Números de Bell', 1934),
  ('plano-de-fano', 'rare', 'definiciones', 'com', array[]::text[], 'Plano de Fano', 1892),
  ('matroide', 'rare', 'definiciones', 'com', array[]::text[], 'Matroide', 1935),
  ('tabla-de-young', 'rare', 'definiciones', 'com', array[]::text[], 'Tabla de Young', 1900),
  ('conjunto-parcialmente-ordenado', 'rare', 'definiciones', 'log', array[]::text[], 'Conjunto parcialmente ordenado', 1914),
  ('contraste-de-hipotesis', 'rare', 'definiciones', 'pro', array[]::text[], 'Contraste de hipótesis', null),
  ('intervalo-de-confianza', 'rare', 'definiciones', 'pro', array[]::text[], 'Intervalo de confianza', 1937),
  ('p-valor', 'rare', 'definiciones', 'pro', array[]::text[], 'P-valor', null),
  ('maxima-verosimilitud', 'rare', 'definiciones', 'pro', array[]::text[], 'Máxima verosimilitud', 1922),
  ('regresion-lineal', 'rare', 'definiciones', 'pro', array[]::text[], 'Regresión lineal', 1886),
  ('inferencia-bayesiana', 'rare', 'definiciones', 'pro', array[]::text[], 'Inferencia bayesiana', null),
  ('analisis-de-componentes-principales', 'rare', 'definiciones', 'pro', array[]::text[], 'Análisis de componentes principales', 1901),
  ('funcion-caracteristica', 'rare', 'definiciones', 'pro', array[]::text[], 'Función característica', null),
  ('esperanza-condicionada', 'rare', 'definiciones', 'pro', array[]::text[], 'Esperanza condicionada', 1933),
  ('proceso-estocastico', 'rare', 'definiciones', 'pro', array[]::text[], 'Proceso estocástico', null),
  ('paseo-aleatorio', 'rare', 'definiciones', 'pro', array[]::text[], 'Paseo aleatorio', 1905),
  ('proceso-de-poisson', 'rare', 'definiciones', 'pro', array[]::text[], 'Proceso de Poisson', null),
  ('distribucion-t-de-student', 'rare', 'definiciones', 'pro', array[]::text[], 'Distribución t de Student', 1908),
  ('distribucion-chi2', 'rare', 'definiciones', 'pro', array[]::text[], 'Distribución χ²', 1876),
  ('distribucion-de-cauchy', 'rare', 'definiciones', 'pro', array[]::text[], 'Distribución de Cauchy', null),
  ('distribucion-de-pareto', 'rare', 'definiciones', 'pro', array[]::text[], 'Distribución de Pareto', 1896),
  ('convergencia-en-probabilidad', 'rare', 'definiciones', 'pro', array[]::text[], 'Convergencia en probabilidad', null),
  ('convergencia-casi-segura', 'rare', 'definiciones', 'pro', array[]::text[], 'Convergencia casi segura', null),
  ('convergencia-en-distribucion', 'rare', 'definiciones', 'pro', array[]::text[], 'Convergencia en distribución', null),
  ('percolacion', 'rare', 'definiciones', 'pro', array[]::text[], 'Percolación', 1957),
  ('matriz-aleatoria', 'rare', 'definiciones', 'pro', array[]::text[], 'Matriz aleatoria', null),
  ('aguja-de-buffon', 'rare', 'definiciones', 'pro', array[]::text[], 'Aguja de Buffon', 1777),
  ('paradoja-de-san-petersburgo', 'rare', 'definiciones', 'pro', array[]::text[], 'Paradoja de San Petersburgo', 1713),
  ('paradoja-de-simpson', 'rare', 'definiciones', 'pro', array[]::text[], 'Paradoja de Simpson', 1903),
  ('paradoja-de-bertrand', 'rare', 'definiciones', 'pro', array[]::text[], 'Paradoja de Bertrand', 1889),
  ('metodo-de-montecarlo', 'rare', 'definiciones', 'apl', array[]::text[], 'Método de Montecarlo', null),
  ('hipotesis-del-continuo', 'rare', 'definiciones', 'log', array[]::text[], 'Hipótesis del continuo', 1878),
  ('conjunto-numerable', 'rare', 'definiciones', 'log', array[]::text[], 'Conjunto numerable', 1874),
  ('argumento-diagonal-de-cantor', 'rare', 'definiciones', 'log', array[]::text[], 'Argumento diagonal de Cantor', 1891),
  ('hotel-de-hilbert', 'rare', 'definiciones', 'log', array[]::text[], 'Hotel de Hilbert', 1924),
  ('logica-de-primer-orden', 'rare', 'definiciones', 'log', array[]::text[], 'Lógica de primer orden', 1879),
  ('modelo', 'rare', 'definiciones', 'log', array[]::text[], 'Modelo', null),
  ('tesis-de-church-turing', 'rare', 'definiciones', 'log', array[]::text[], 'Tesis de Church-Turing', 1936),
  ('conjunto-recursivamente-enumerable', 'rare', 'definiciones', 'log', array[]::text[], 'Conjunto recursivamente enumerable', 1944),
  ('funcion-recursiva', 'rare', 'definiciones', 'log', array[]::text[], 'Función recursiva', null),
  ('clase-p', 'rare', 'definiciones', 'log', array[]::text[], 'Clase P', 1965),
  ('castor-atareado', 'rare', 'definiciones', 'log', array[]::text[], 'Castor atareado', 1962),
  ('ultrafiltro', 'rare', 'definiciones', 'log', array[]::text[], 'Ultrafiltro', 1937),
  ('numero-de-godel', 'rare', 'definiciones', 'log', array[]::text[], 'Número de Gödel', 1931),
  ('logica-intuicionista', 'rare', 'definiciones', 'log', array[]::text[], 'Lógica intuicionista', 1930),
  ('teoria-de-tipos', 'rare', 'definiciones', 'log', array[]::text[], 'Teoría de tipos', 1908),
  ('asistente-de-demostracion', 'rare', 'definiciones', 'log', array[]::text[], 'Asistente de demostración', 1967),
  ('paradoja-del-mentiroso', 'rare', 'definiciones', 'log', array[]::text[], 'Paradoja del mentiroso', null),
  ('paradojas-de-zenon', 'rare', 'definiciones', 'ana', array[]::text[], 'Paradojas de Zenón', null),
  ('automata-finito', 'rare', 'definiciones', 'log', array[]::text[], 'Autómata finito', null),
  ('induccion-transfinita', 'rare', 'definiciones', 'log', array[]::text[], 'Inducción transfinita', 1897),
  ('diagrama-de-fases', 'rare', 'definiciones', 'din', array[]::text[], 'Diagrama de fases', null),
  ('punto-de-equilibrio', 'rare', 'definiciones', 'din', array[]::text[], 'Punto de equilibrio', null),
  ('estabilidad-de-liapunov', 'rare', 'definiciones', 'din', array[]::text[], 'Estabilidad de Liapunov', 1892),
  ('funcion-de-liapunov', 'rare', 'definiciones', 'din', array[]::text[], 'Función de Liapunov', 1892),
  ('nodo-foco-y-silla', 'rare', 'definiciones', 'din', array[]::text[], 'Nodo, foco y silla', 1881),
  ('ciclo-limite', 'rare', 'definiciones', 'din', array[]::text[], 'Ciclo límite', 1881),
  ('bifurcacion', 'rare', 'definiciones', 'din', array[]::text[], 'Bifurcación', 1885),
  ('bifurcacion-de-hopf', 'rare', 'definiciones', 'din', array[]::text[], 'Bifurcación de Hopf', 1929),
  ('constante-de-feigenbaum', 'rare', 'definiciones', 'din', array[]::text[], 'Constante de Feigenbaum', 1978),
  ('herradura-de-smale', 'rare', 'definiciones', 'din', array[]::text[], 'Herradura de Smale', 1960),
  ('seccion-de-poincare', 'rare', 'definiciones', 'din', array[]::text[], 'Sección de Poincaré', 1890),
  ('ergodicidad', 'rare', 'definiciones', 'din', array[]::text[], 'Ergodicidad', null),
  ('gato-de-arnold', 'rare', 'definiciones', 'din', array[]::text[], 'Gato de Arnold', null),
  ('oscilador-de-van-der-pol', 'rare', 'definiciones', 'din', array[]::text[], 'Oscilador de Van der Pol', 1920),
  ('ecuaciones-de-lotka-volterra', 'rare', 'definiciones', 'din', array[]::text[], 'Ecuaciones de Lotka-Volterra', 1925),
  ('modelo-sir', 'rare', 'definiciones', 'din', array[]::text[], 'Modelo SIR', 1927),
  ('sistema-hamiltoniano', 'rare', 'definiciones', 'din', array[]::text[], 'Sistema hamiltoniano', 1833),
  ('ecuacion-de-euler-lagrange', 'rare', 'definiciones', 'ana', array[]::text[], 'Ecuación de Euler-Lagrange', 1755),
  ('braquistocrona', 'rare', 'definiciones', 'ana', array[]::text[], 'Braquistócrona', 1696),
  ('ecuacion-en-derivadas-parciales', 'rare', 'definiciones', 'ana', array[]::text[], 'Ecuación en derivadas parciales', null),
  ('ecuacion-de-laplace', 'rare', 'definiciones', 'ana', array[]::text[], 'Ecuación de Laplace', 1782),
  ('ecuacion-de-poisson', 'rare', 'definiciones', 'ana', array[]::text[], 'Ecuación de Poisson', 1813),
  ('ecuacion-kdv', 'rare', 'definiciones', 'ana', array[]::text[], 'Ecuación KdV', 1895),
  ('soliton', 'rare', 'definiciones', 'ana', array[]::text[], 'Solitón', 1834),
  ('ecuacion-de-burgers', 'rare', 'definiciones', 'ana', array[]::text[], 'Ecuación de Burgers', null),
  ('solucion-debil', 'rare', 'definiciones', 'ana', array[]::text[], 'Solución débil', 1934),
  ('efecto-runge', 'rare', 'definiciones', 'apl', array[]::text[], 'Efecto Runge', 1901),
  ('nodos-de-chebyshev', 'rare', 'definiciones', 'apl', array[]::text[], 'Nodos de Chebyshev', null),
  ('metodos-de-runge-kutta', 'rare', 'definiciones', 'apl', array[]::text[], 'Métodos de Runge-Kutta', 1895),
  ('metodo-de-euler-implicito', 'rare', 'definiciones', 'apl', array[]::text[], 'Método de Euler implícito', null),
  ('problema-rigido', 'rare', 'definiciones', 'apl', array[]::text[], 'Problema rígido', 1952),
  ('metodo-multipaso', 'rare', 'definiciones', 'apl', array[]::text[], 'Método multipaso', 1883),
  ('metodo-de-crank-nicolson', 'rare', 'definiciones', 'apl', array[]::text[], 'Método de Crank-Nicolson', 1947),
  ('diferencias-finitas', 'rare', 'definiciones', 'apl', array[]::text[], 'Diferencias finitas', 1715),
  ('metodo-de-los-elementos-finitos', 'rare', 'definiciones', 'apl', array[]::text[], 'Método de los elementos finitos', 1943),
  ('condicion-cfl', 'rare', 'definiciones', 'apl', array[]::text[], 'Condición CFL', 1928),
  ('cuadratura-de-gauss', 'rare', 'definiciones', 'apl', array[]::text[], 'Cuadratura de Gauss', 1814),
  ('regla-de-simpson', 'rare', 'definiciones', 'apl', array[]::text[], 'Regla de Simpson', 1615),
  ('spline-cubico', 'rare', 'definiciones', 'apl', array[]::text[], 'Spline cúbico', 1946),
  ('curva-de-bezier', 'rare', 'definiciones', 'apl', array[]::text[], 'Curva de Bézier', null),
  ('descomposicion-lu', 'rare', 'definiciones', 'apl', array[]::text[], 'Descomposición LU', 1948),
  ('descomposicion-qr', 'rare', 'definiciones', 'apl', array[]::text[], 'Descomposición QR', 1961),
  ('descomposicion-de-cholesky', 'rare', 'definiciones', 'apl', array[]::text[], 'Descomposición de Cholesky', null),
  ('numero-de-condicion', 'rare', 'definiciones', 'apl', array[]::text[], 'Número de condición', 1948),
  ('coma-flotante', 'rare', 'definiciones', 'apl', array[]::text[], 'Coma flotante', 754),
  ('gradiente-conjugado', 'rare', 'definiciones', 'apl', array[]::text[], 'Gradiente conjugado', 1952),
  ('descenso-por-gradiente', 'rare', 'definiciones', 'apl', array[]::text[], 'Descenso por gradiente', 1847),
  ('programacion-lineal', 'rare', 'definiciones', 'apl', array[]::text[], 'Programación lineal', 1939),
  ('metodo-simplex', 'rare', 'definiciones', 'apl', array[]::text[], 'Método símplex', 1947),
  ('condiciones-de-karush-kuhn-tucker', 'rare', 'definiciones', 'apl', array[]::text[], 'Condiciones de Karush-Kuhn-Tucker', 1939),
  ('programacion-dinamica', 'rare', 'definiciones', 'apl', array[]::text[], 'Programación dinámica', null),
  ('ondicula', 'rare', 'definiciones', 'apl', array[]::text[], 'Ondícula', 1909),
  ('algoritmo-de-dijkstra', 'rare', 'definiciones', 'apl', array[]::text[], 'Algoritmo de Dijkstra', 1956),
  ('codigo-corrector-de-errores', 'rare', 'definiciones', 'apl', array[]::text[], 'Código corrector de errores', 1950),
  ('criptografia-de-curva-eliptica', 'rare', 'definiciones', 'apl', array[]::text[], 'Criptografía de curva elíptica', 1985),
  ('intercambio-de-diffie-hellman', 'rare', 'definiciones', 'apl', array[]::text[], 'Intercambio de Diffie-Hellman', 1976),
  ('dilema-del-prisionero', 'rare', 'definiciones', 'apl', array[]::text[], 'Dilema del prisionero', 1950),
  ('optimo-de-pareto', 'rare', 'definiciones', 'apl', array[]::text[], 'Óptimo de Pareto', 1906),
  ('valor-de-shapley', 'rare', 'definiciones', 'apl', array[]::text[], 'Valor de Shapley', 1953),
  ('modelo-de-black-scholes', 'rare', 'definiciones', 'apl', array[]::text[], 'Modelo de Black-Scholes', 1973),
  ('mapa-de-la-tienda', 'rare', 'definiciones', 'din', array[]::text[], 'Mapa de la tienda', null),
  ('billar-matematico', 'rare', 'definiciones', 'din', array[]::text[], 'Billar matemático', 1927),
  ('modelo-de-la-pila-de-arena', 'rare', 'definiciones', 'din', array[]::text[], 'Modelo de la pila de arena', 1987),
  ('ordenamiento-rapido', 'rare', 'definiciones', 'com', array[]::text[], 'Ordenamiento rápido', 1959),
  ('busqueda-binaria', 'rare', 'definiciones', 'com', array[]::text[], 'Búsqueda binaria', 1946),
  ('algoritmo-de-kruskal', 'rare', 'definiciones', 'com', array[]::text[], 'Algoritmo de Kruskal', 1956),
  ('algoritmo-de-prim', 'rare', 'definiciones', 'com', array[]::text[], 'Algoritmo de Prim', 1930),
  ('algoritmo-a', 'rare', 'definiciones', 'com', array[]::text[], 'Algoritmo A*', 1968),
  ('algoritmo-de-grover', 'rare', 'definiciones', 'com', array[]::text[], 'Algoritmo de Grover', 1996),
  ('algoritmo-de-karatsuba', 'rare', 'definiciones', 'num', array[]::text[], 'Algoritmo de Karatsuba', 1960),
  ('codificacion-de-huffman', 'rare', 'definiciones', 'apl', array[]::text[], 'Codificación de Huffman', 1952),
  ('algoritmo-de-gale-shapley', 'rare', 'definiciones', 'com', array[]::text[], 'Algoritmo de Gale-Shapley', 1962),
  ('algoritmo-de-strassen', 'rare', 'definiciones', 'alg', array[]::text[], 'Algoritmo de Strassen', 1969),
  ('deltoide', 'rare', 'definiciones', 'geo', array[]::text[], 'Deltoide', 1745),
  ('nefroide', 'rare', 'definiciones', 'geo', array[]::text[], 'Nefroide', null),
  ('espiral-de-teodoro', 'rare', 'definiciones', 'geo', array[]::text[], 'Espiral de Teodoro', null),
  ('curva-de-peano', 'rare', 'definiciones', 'top', array[]::text[], 'Curva de Peano', 1890),
  ('alfombra-de-sierpinski', 'rare', 'definiciones', 'top', array[]::text[], 'Alfombra de Sierpinski', 1916),
  ('arbol-de-pitagoras', 'rare', 'definiciones', 'geo', array[]::text[], 'Árbol de Pitágoras', 1942),
  ('curva-de-gosper', 'rare', 'definiciones', 'geo', array[]::text[], 'Curva de Gosper', 1973),
  ('solido-de-steinmetz', 'rare', 'definiciones', 'geo', array[]::text[], 'Sólido de Steinmetz', null),
  ('superficie-de-boy', 'rare', 'definiciones', 'top', array[]::text[], 'Superficie de Boy', 1901),
  ('cuerpos-de-meissner', 'rare', 'definiciones', 'geo', array[]::text[], 'Cuerpos de Meissner', 1911),
  ('oloide', 'rare', 'definiciones', 'geo', array[]::text[], 'Oloide', 1929),
  ('esfericon', 'rare', 'definiciones', 'geo', array[]::text[], 'Esfericón', 1969),
  ('poliedro-de-csaszar', 'rare', 'definiciones', 'top', array[]::text[], 'Poliedro de Császár', 1949),
  ('politopo-de-120-celdas', 'rare', 'definiciones', 'geo', array[]::text[], 'Politopo de 120 celdas', 1852),
  ('constante-de-kaprekar', 'rare', 'definiciones', 'num', array[]::text[], 'Constante de Kaprekar', 1949),
  ('constante-de-khinchin', 'rare', 'definiciones', 'num', array[]::text[], 'Constante de Khinchin', 1934),
  ('constante-de-champernowne', 'rare', 'definiciones', 'num', array[]::text[], 'Constante de Champernowne', 1933),
  ('sucesion-mirar-y-decir', 'rare', 'definiciones', 'com', array[]::text[], 'Sucesión mirar y decir', 1986),
  ('sucesion-de-recaman', 'rare', 'definiciones', 'num', array[]::text[], 'Sucesión de Recamán', 1991),
  ('numeros-felices', 'rare', 'definiciones', 'num', array[]::text[], 'Números felices', null),
  ('numeros-narcisistas', 'rare', 'definiciones', 'num', array[]::text[], 'Números narcisistas', 1940),
  ('numero-plastico', 'rare', 'definiciones', 'num', array[]::text[], 'Número plástico', 1928),
  ('numero-de-plata', 'rare', 'definiciones', 'num', array[]::text[], 'Número de plata', null),
  ('numeros-vampiro', 'rare', 'definiciones', 'num', array[]::text[], 'Números vampiro', 1994),
  ('numeros-de-smith', 'rare', 'definiciones', 'num', array[]::text[], 'Números de Smith', 1982),
  ('primo-de-wieferich', 'rare', 'definiciones', 'num', array[]::text[], 'Primo de Wieferich', 1909),
  ('sucesion-de-thue-morse', 'rare', 'definiciones', 'com', array[]::text[], 'Sucesión de Thue-Morse', 1851),
  ('sucesion-de-kolakoski', 'rare', 'definiciones', 'com', array[]::text[], 'Sucesión de Kolakoski', 1965),
  ('sucesion-de-golomb', 'rare', 'definiciones', 'num', array[]::text[], 'Sucesión de Golomb', 1966),
  ('sucesion-de-sylvester', 'rare', 'definiciones', 'num', array[]::text[], 'Sucesión de Sylvester', 1880),
  ('sucesion-de-padovan', 'rare', 'definiciones', 'num', array[]::text[], 'Sucesión de Padovan', 1994),
  ('transformada-de-radon', 'rare', 'definiciones', 'apl', array[]::text[], 'Transformada de Radon', 1917),
  ('transformada-z', 'rare', 'definiciones', 'apl', array[]::text[], 'Transformada Z', 1952),
  ('sedeniones', 'rare', 'definiciones', 'alg', array[]::text[], 'Sedeniones', null),
  ('pendientes-hawaianos', 'rare', 'definiciones', 'top', array[]::text[], 'Pendientes hawaianos', null),
  ('recta-larga', 'rare', 'definiciones', 'top', array[]::text[], 'Recta larga', 1924),
  ('combinador-y', 'rare', 'definiciones', 'log', array[]::text[], 'Combinador Y', null),
  ('problema-sat', 'rare', 'definiciones', 'log', array[]::text[], 'Problema SAT', 1971),
  ('logica-difusa', 'rare', 'definiciones', 'log', array[]::text[], 'Lógica difusa', 1965),
  ('correspondencia-de-curry-howard', 'rare', 'definiciones', 'log', array[]::text[], 'Correspondencia de Curry-Howard', 1934),
  ('bootstrap', 'rare', 'definiciones', 'pro', array[]::text[], 'Bootstrap', 1979),
  ('ley-de-zipf', 'rare', 'definiciones', 'apl', array[]::text[], 'Ley de Zipf', 1935),
  ('cuarteto-de-anscombe', 'rare', 'definiciones', 'pro', array[]::text[], 'Cuarteto de Anscombe', 1973),
  ('filtro-de-kalman', 'rare', 'definiciones', 'apl', array[]::text[], 'Filtro de Kalman', 1960),
  ('codigo-de-reed-solomon', 'rare', 'definiciones', 'apl', array[]::text[], 'Código de Reed-Solomon', 1960),
  ('teoria-de-colas', 'rare', 'definiciones', 'apl', array[]::text[], 'Teoría de colas', 1909),
  ('tautocrona', 'rare', 'definiciones', 'ana', array[]::text[], 'Tautócrona', 1659),
  ('problema-de-los-tres-cuerpos', 'rare', 'definiciones', 'din', array[]::text[], 'Problema de los tres cuerpos', 1687),
  ('puntos-de-lagrange', 'rare', 'definiciones', 'apl', array[]::text[], 'Puntos de Lagrange', 1772),
  ('conjetura-de-legendre', 'rare', 'conjeturas', 'num', array[]::text[], 'Conjetura de Legendre', null),
  ('existencia-de-perfectos-impares', 'rare', 'conjeturas', 'num', array[]::text[], 'Existencia de perfectos impares', null),
  ('conjetura-de-erdos-straus', 'rare', 'conjeturas', 'num', array[]::text[], 'Conjetura de Erdős-Straus', 1948),
  ('conjetura-de-beal', 'rare', 'conjeturas', 'num', array[]::text[], 'Conjetura de Beal', 1993),
  ('problema-del-cuadrado-inscrito', 'rare', 'conjeturas', 'top', array[]::text[], 'Problema del cuadrado inscrito', 1911),
  ('irracionalidad-de-la-constante-de-euler', 'rare', 'conjeturas', 'num', array[]::text[], 'Irracionalidad de la constante de Euler', null),
  ('problema-de-hadwiger-nelson', 'rare', 'conjeturas', 'com', array[]::text[], 'Problema de Hadwiger-Nelson', 1950),
  ('conjetura-de-los-conjuntos-cerrados-por-uniones', 'rare', 'conjeturas', 'com', array[]::text[], 'Conjetura de los conjuntos cerrados por uniones', 1979),
  ('conjetura-del-corredor-solitario', 'rare', 'conjeturas', 'num', array[]::text[], 'Conjetura del corredor solitario', 1967),
  ('problema-del-sofa', 'rare', 'conjeturas', 'geo', array[]::text[], 'Problema del sofá', 1966),
  ('problema-de-brocard', 'rare', 'conjeturas', 'num', array[]::text[], 'Problema de Brocard', 1876),
  ('conjetura-de-fermat-catalan', 'rare', 'conjeturas', 'num', array[]::text[], 'Conjetura de Fermat-Catalan', null),
  ('conjetura-de-buniakovski', 'rare', 'conjeturas', 'num', array[]::text[], 'Conjetura de Buniakovski', 1857),
  ('conjetura-de-reconstruccion', 'rare', 'conjeturas', 'com', array[]::text[], 'Conjetura de reconstrucción', 1942),
  ('conjetura-de-los-arboles-elegantes', 'rare', 'conjeturas', 'com', array[]::text[], 'Conjetura de los árboles elegantes', null),
  ('conjetura-de-barnette', 'rare', 'conjeturas', 'com', array[]::text[], 'Conjetura de Barnette', 1969),
  ('conjetura-de-andrews-curtis', 'rare', 'conjeturas', 'top', array[]::text[], 'Conjetura de Andrews-Curtis', 1965),
  ('conjetura-de-hadamard', 'rare', 'conjeturas', 'com', array[]::text[], 'Conjetura de Hadamard', 1933),
  ('conjetura-de-mertens', 'rare', 'conjeturas', 'num', array[]::text[], 'Conjetura de Mertens', 1897),
  ('conjetura-de-singmaster', 'rare', 'conjeturas', 'num', array[]::text[], 'Conjetura de Singmaster', 1971),
  ('conjetura-de-gilbreath', 'rare', 'conjeturas', 'num', array[]::text[], 'Conjetura de Gilbreath', 1878),
  ('normalidad-de-pi', 'rare', 'conjeturas', 'num', array[]::text[], 'Normalidad de π', null),
  ('problema-del-numero-de-beso', 'rare', 'conjeturas', 'geo', array[]::text[], 'Problema del número de beso', 1694),
  ('hipotesis-de-lindelof', 'rare', 'conjeturas', 'num', array[]::text[], 'Hipótesis de Lindelöf', 1908),
  ('conjetura-de-landau-sobre-n2-1', 'rare', 'conjeturas', 'num', array[]::text[], 'Conjetura de Landau sobre n² + 1', 1912),
  ('agda', 'rare', 'maquinas', 'log', array[]::text[], 'Agda', 2007),
  ('mizar', 'rare', 'maquinas', 'log', array[]::text[], 'Mizar', 1973),
  ('metamath', 'rare', 'maquinas', 'log', array[]::text[], 'Metamath', 1993),
  ('acl2', 'rare', 'maquinas', 'log', array[]::text[], 'ACL2', 1990),
  ('vampire', 'rare', 'maquinas', 'log', array[]::text[], 'Vampire', 1994),
  ('z3', 'rare', 'maquinas', 'log', array[]::text[], 'Z3', 2008),
  ('eqp', 'rare', 'maquinas', 'alg', array[]::text[], 'EQP', 1996),
  ('automath', 'rare', 'maquinas', 'log', array[]::text[], 'Automath', 1967),
  ('paradoja-de-richard', 'rare', 'paradojas', 'log', array[]::text[], 'Paradoja de Richard', 1905),
  ('paradoja-de-grelling-nelson', 'rare', 'paradojas', 'log', array[]::text[], 'Paradoja de Grelling-Nelson', 1908),
  ('paradoja-del-examen-sorpresa', 'rare', 'paradojas', 'log', array[]::text[], 'Paradoja del examen sorpresa', null),
  ('paradoja-del-barbero', 'rare', 'paradojas', 'log', array[]::text[], 'Paradoja del barbero', 1918),
  ('paradoja-de-galileo', 'rare', 'paradojas', 'log', array[]::text[], 'Paradoja de Galileo', 1638),
  ('paradoja-de-condorcet', 'rare', 'paradojas', 'apl', array[]::text[], 'Paradoja de Condorcet', 1785),
  ('paradoja-de-allais', 'rare', 'paradojas', 'apl', array[]::text[], 'Paradoja de Allais', 1953),
  ('paradoja-de-ellsberg', 'rare', 'paradojas', 'pro', array[]::text[], 'Paradoja de Ellsberg', 1961),
  ('paradoja-sorites', 'rare', 'paradojas', 'log', array[]::text[], 'Paradoja sorites', null),
  ('paradoja-del-cuervo', 'rare', 'paradojas', 'log', array[]::text[], 'Paradoja del cuervo', 1945),
  ('paradoja-de-yablo', 'rare', 'paradojas', 'log', array[]::text[], 'Paradoja de Yablo', 1993),
  ('paradoja-de-ross-littlewood', 'rare', 'paradojas', 'ana', array[]::text[], 'Paradoja de Ross-Littlewood', 1953),
  ('lampara-de-thomson', 'rare', 'paradojas', 'ana', array[]::text[], 'Lámpara de Thomson', 1954),
  ('paradoja-de-los-dos-sobres', 'rare', 'paradojas', 'pro', array[]::text[], 'Paradoja de los dos sobres', 1953),
  ('paradoja-de-parrondo', 'rare', 'paradojas', 'pro', array[]::text[], 'Paradoja de Parrondo', 1996),
  ('paradoja-de-fermi', 'rare', 'paradojas', 'pro', array[]::text[], 'Paradoja de Fermi', 1950),
  ('paradoja-de-d-alembert', 'rare', 'paradojas', 'apl', array[]::text[], 'Paradoja de d''Alembert', 1752),
  ('paradoja-de-stein', 'rare', 'paradojas', 'pro', array[]::text[], 'Paradoja de Stein', 1956),
  ('paradoja-de-borel-kolmogorov', 'rare', 'paradojas', 'pro', array[]::text[], 'Paradoja de Borel-Kolmogórov', 1909),
  ('dados-no-transitivos', 'rare', 'paradojas', 'pro', array[]::text[], 'Dados no transitivos', 1970),
  ('juego-de-penney', 'rare', 'paradojas', 'pro', array[]::text[], 'Juego de Penney', 1969),
  ('paradoja-de-alabama', 'rare', 'paradojas', 'apl', array[]::text[], 'Paradoja de Alabama', 1880),
  ('rueda-de-aristoteles', 'rare', 'paradojas', 'geo', array[]::text[], 'Rueda de Aristóteles', null),
  ('problema-de-apolonio', 'rare', 'acertijos', 'geo', array[]::text[], 'Problema de Apolonio', null),
  ('tercer-problema-de-hilbert', 'rare', 'acertijos', 'geo', array[]::text[], 'Tercer problema de Hilbert', 1900),
  ('problema-de-los-numeros-congruentes', 'rare', 'acertijos', 'num', array[]::text[], 'Problema de los números congruentes', null),
  ('problema-de-las-distancias-distintas-de-erdos', 'rare', 'acertijos', 'com', array[]::text[], 'Problema de las distancias distintas de Erdős', 1946),
  ('problema-de-los-36-oficiales', 'rare', 'acertijos', 'com', array[]::text[], 'Problema de los 36 oficiales', 1782),
  ('problema-de-thomson', 'rare', 'acertijos', 'geo', array[]::text[], 'Problema de Thomson', 1904),
  ('problema-de-los-100-prisioneros', 'rare', 'acertijos', 'pro', array[]::text[], 'Problema de los 100 prisioneros', 2003),
  ('problema-de-las-colegialas-de-kirkman', 'rare', 'acertijos', 'com', array[]::text[], 'Problema de las colegialas de Kirkman', 1850),
  ('problema-de-los-bloques-apilados', 'rare', 'acertijos', 'ana', array[]::text[], 'Problema de los bloques apilados', null),
  ('problema-de-malfatti', 'rare', 'acertijos', 'geo', array[]::text[], 'Problema de Malfatti', 1803),
  ('punto-de-fermat', 'rare', 'acertijos', 'geo', array[]::text[], 'Punto de Fermat', null),
  ('problema-del-cartero-chino', 'rare', 'acertijos', 'com', array[]::text[], 'Problema del cartero chino', 1962),
  ('problema-de-las-tres-casas', 'rare', 'acertijos', 'com', array[]::text[], 'Problema de las tres casas', 1913),
  ('problema-de-alhacen', 'rare', 'acertijos', 'geo', array[]::text[], 'Problema de Alhacén', null),
  ('problema-de-la-doble-burbuja', 'rare', 'acertijos', 'geo', array[]::text[], 'Problema de la doble burbuja', 2002),
  ('cubo-del-principe-rupert', 'rare', 'acertijos', 'geo', array[]::text[], 'Cubo del príncipe Rupert', null),
  ('hormiga-en-la-goma-elastica', 'rare', 'acertijos', 'ana', array[]::text[], 'Hormiga en la goma elástica', null),
  ('puzle-del-15', 'rare', 'acertijos', 'alg', array[]::text[], 'Puzle del 15', 1870),
  ('problema-de-las-doce-monedas', 'rare', 'acertijos', 'log', array[]::text[], 'Problema de las doce monedas', null),
  ('problema-de-los-ojos-azules', 'rare', 'acertijos', 'log', array[]::text[], 'Problema de los ojos azules', null),
  ('problema-de-la-secretaria', 'rare', 'acertijos', 'pro', array[]::text[], 'Problema de la secretaria', 1960),
  ('nim', 'rare', 'acertijos', 'com', array[]::text[], 'Nim', 1901),
  ('hex', 'rare', 'acertijos', 'com', array[]::text[], 'Hex', 1942),
  ('problema-de-la-mochila', 'rare', 'acertijos', 'apl', array[]::text[], 'Problema de la mochila', 1957),
  ('problema-de-josefo', 'rare', 'acertijos', 'com', array[]::text[], 'Problema de Josefo', null),
  ('maple', 'rare', 'software', 'apl', array[]::text[], 'Maple', 1982),
  ('macsyma', 'rare', 'software', 'apl', array[]::text[], 'Macsyma', 1968),
  ('sagemath', 'rare', 'software', 'alg', array[]::text[], 'SageMath', 2005),
  ('gap', 'rare', 'software', 'alg', array[]::text[], 'GAP', 1986),
  ('pari-gp', 'rare', 'software', 'num', array[]::text[], 'PARI/GP', 1985),
  ('r', 'rare', 'software', 'pro', array[]::text[], 'R', 1993),
  ('numpy', 'rare', 'software', 'apl', array[]::text[], 'NumPy', 2006),
  ('lisp', 'rare', 'software', 'log', array[]::text[], 'Lisp', 1958),
  ('logo', 'rare', 'software', 'geo', array[]::text[], 'Logo', 1967),
  ('visicalc', 'rare', 'software', 'apl', array[]::text[], 'VisiCalc', 1979),
  ('desmos', 'rare', 'software', 'ana', array[]::text[], 'Desmos', 2011),
  ('wolfram-alpha', 'rare', 'software', 'apl', array[]::text[], 'Wolfram Alpha', 2009),
  ('mathoverflow', 'rare', 'software', 'apl', array[]::text[], 'MathOverflow', 2009),
  ('y-cruncher', 'rare', 'software', 'num', array[]::text[], 'y-cruncher', 2009),
  ('polymath', 'rare', 'software', 'com', array[]::text[], 'Polymath', 2009),
  ('chinook', 'rare', 'software', 'com', array[]::text[], 'Chinook', 1989),
  ('quipu', 'rare', 'instrumentos', 'num', array[]::text[], 'Quipu', null),
  ('astrolabio', 'rare', 'instrumentos', 'geo', array[]::text[], 'Astrolabio', null),
  ('huesos-de-napier', 'rare', 'instrumentos', 'num', array[]::text[], 'Huesos de Napier', 1617),
  ('calculadora-de-leibniz', 'rare', 'instrumentos', 'num', array[]::text[], 'Calculadora de Leibniz', 1694),
  ('aritmometro', 'rare', 'instrumentos', 'num', array[]::text[], 'Aritmómetro', 1820),
  ('analizador-diferencial', 'rare', 'instrumentos', 'ana', array[]::text[], 'Analizador diferencial', 1931),
  ('deep-blue', 'rare', 'instrumentos', 'com', array[]::text[], 'Deep Blue', 1997),
  ('planimetro', 'rare', 'instrumentos', 'ana', array[]::text[], 'Planímetro', 1854),
  ('papiro-de-moscu', 'rare', 'libros', 'geo', array[]::text[], 'Papiro de Moscú', null),
  ('sulba-sutras', 'rare', 'libros', 'geo', array[]::text[], 'Sulba Sutras', null),
  ('el-arenario', 'rare', 'libros', 'num', array[]::text[], 'El arenario', null),
  ('palimpsesto-de-arquimedes', 'rare', 'libros', 'ana', array[]::text[], 'Palimpsesto de Arquímedes', null),
  ('lilavati', 'rare', 'libros', 'num', array[]::text[], 'Lilavati', 1150),
  ('analyse-des-infiniment-petits', 'rare', 'libros', 'ana', array[]::text[], 'Analyse des infiniment petits', 1696),
  ('the-doctrine-of-chances', 'rare', 'libros', 'pro', array[]::text[], 'The Doctrine of Chances', 1718),
  ('mecanique-analytique', 'rare', 'libros', 'apl', array[]::text[], 'Mécanique analytique', 1788),
  ('cours-d-analyse', 'rare', 'libros', 'ana', array[]::text[], 'Cours d''analyse', 1821),
  ('las-leyes-del-pensamiento', 'rare', 'libros', 'log', array[]::text[], 'Las leyes del pensamiento', 1854),
  ('was-sind-und-was-sollen-die-zahlen', 'rare', 'libros', 'log', array[]::text[], 'Was sind und was sollen die Zahlen?', 1888),
  ('arithmetices-principia', 'rare', 'libros', 'log', array[]::text[], 'Arithmetices principia', 1889),
  ('fundamentos-de-la-teoria-de-la-probabilidad', 'rare', 'libros', 'pro', array[]::text[], 'Fundamentos de la teoría de la probabilidad', 1933),
  ('apologia-de-un-matematico', 'rare', 'libros', 'num', array[]::text[], 'Apología de un matemático', 1940),
  ('que-son-las-matematicas', 'rare', 'libros', 'geo', array[]::text[], '¿Qué son las matemáticas?', 1941),
  ('matematicas-concretas', 'rare', 'libros', 'com', array[]::text[], 'Matemáticas concretas', 1989),
  ('planilandia', 'rare', 'libros', 'geo', array[]::text[], 'Planilandia', 1884),
  ('alicia-en-el-pais-de-las-maravillas', 'rare', 'libros', 'log', array[]::text[], 'Alicia en el país de las maravillas', 1865),
  ('el-hombre-que-calculaba', 'rare', 'libros', 'num', array[]::text[], 'El hombre que calculaba', 1938),
  ('el-diablo-de-los-numeros', 'rare', 'libros', 'num', array[]::text[], 'El diablo de los números', 1997),
  ('summa-de-arithmetica', 'rare', 'libros', 'num', array[]::text[], 'Summa de arithmetica', 1494),
  ('de-divina-proportione', 'rare', 'libros', 'geo', array[]::text[], 'De divina proportione', 1509),
  ('mirifici-logarithmorum-canonis-descriptio', 'rare', 'libros', 'ana', array[]::text[], 'Mirifici logarithmorum canonis descriptio', 1614),
  ('dialogos-sobre-dos-nuevas-ciencias', 'rare', 'libros', 'apl', array[]::text[], 'Diálogos sobre dos nuevas ciencias', 1638),
  ('horologium-oscillatorium', 'rare', 'libros', 'ana', array[]::text[], 'Horologium oscillatorium', 1673),
  ('tratado-del-triangulo-aritmetico', 'rare', 'libros', 'com', array[]::text[], 'Tratado del triángulo aritmético', 1654),
  ('cartas-a-una-princesa-de-alemania', 'rare', 'libros', 'apl', array[]::text[], 'Cartas a una princesa de Alemania', 1768),
  ('teoria-analitica-de-las-probabilidades', 'rare', 'libros', 'pro', array[]::text[], 'Teoría analítica de las probabilidades', 1812),
  ('moderne-algebra', 'rare', 'libros', 'alg', array[]::text[], 'Moderne Algebra', 1930),
  ('cibernetica', 'rare', 'libros', 'apl', array[]::text[], 'Cibernética', 1948),
  ('principles-of-mathematical-analysis', 'rare', 'libros', 'ana', array[]::text[], 'Principles of Mathematical Analysis', 1953),
  ('calculus-de-spivak', 'rare', 'libros', 'ana', array[]::text[], 'Calculus de Spivak', 1967),
  ('algebraic-topology-de-hatcher', 'rare', 'libros', 'top', array[]::text[], 'Algebraic Topology de Hatcher', 2002),
  ('algebraic-geometry-de-hartshorne', 'rare', 'libros', 'geo', array[]::text[], 'Algebraic Geometry de Hartshorne', 1977),
  ('categories-for-the-working-mathematician', 'rare', 'libros', 'alg', array[]::text[], 'Categories for the Working Mathematician', 1971),
  ('introduction-to-algorithms', 'rare', 'libros', 'com', array[]::text[], 'Introduction to Algorithms', 1990),
  ('pruebas-y-refutaciones', 'rare', 'libros', 'geo', array[]::text[], 'Pruebas y refutaciones', 1976),
  ('la-geometria-fractal-de-la-naturaleza', 'rare', 'libros', 'geo', array[]::text[], 'La geometría fractal de la naturaleza', 1982),
  ('carta-de-galois-a-chevalier', 'rare', 'articulos', 'alg', array[]::text[], 'Carta de Galois a Chevalier', 1832),
  ('invariante-variationsprobleme', 'rare', 'articulos', 'apl', array[]::text[], 'Invariante Variationsprobleme', 1918),
  ('sobre-grafos-aleatorios', 'rare', 'articulos', 'com', array[]::text[], 'Sobre grafos aleatorios', 1959),
  ('a-symbolic-analysis-of-relay-and-switching-circuits', 'rare', 'articulos', 'log', array[]::text[], 'A Symbolic Analysis of Relay and Switching Circuits', 1937),
  ('first-draft-of-a-report-on-the-edvac', 'rare', 'articulos', 'log', array[]::text[], 'First Draft of a Report on the EDVAC', 1945),
  ('equation-of-state-calculations-by-fast-computing-machines', 'rare', 'articulos', 'pro', array[]::text[], 'Equation of State Calculations by Fast Computing Machines', 1953),
  ('an-algorithm-for-the-machine-calculation-of-complex-fourier-series', 'rare', 'articulos', 'ana', array[]::text[], 'An Algorithm for the Machine Calculation of Complex Fourier Series', 1965),
  ('how-long-is-the-coast-of-britain', 'rare', 'articulos', 'geo', array[]::text[], 'How Long Is the Coast of Britain?', 1967),
  ('simple-mathematical-models-with-very-complicated-dynamics', 'rare', 'articulos', 'din', array[]::text[], 'Simple Mathematical Models with Very Complicated Dynamics', 1976),
  ('reducibility-among-combinatorial-problems', 'rare', 'articulos', 'log', array[]::text[], 'Reducibility Among Combinatorial Problems', 1972),
  ('articulo-del-rsa', 'rare', 'articulos', 'num', array[]::text[], 'Artículo del RSA', 1978),
  ('articulo-de-google', 'rare', 'articulos', 'apl', array[]::text[], 'Artículo de Google', 1998),
  ('articulo-de-la-retropropagacion', 'rare', 'articulos', 'apl', array[]::text[], 'Artículo de la retropropagación', 1986),
  ('every-planar-map-is-four-colorable', 'rare', 'articulos', 'com', array[]::text[], 'Every Planar Map is Four Colorable', 1977),
  ('carta-de-russell-a-frege', 'rare', 'articulos', 'log', array[]::text[], 'Carta de Russell a Frege', 1902),
  ('ensayo-de-bayes', 'rare', 'articulos', 'pro', array[]::text[], 'Ensayo de Bayes', 1763),
  ('diario-de-gauss', 'rare', 'articulos', 'num', array[]::text[], 'Diario de Gauss', 1796),
  ('carta-de-goldbach-a-euler', 'rare', 'articulos', 'num', array[]::text[], 'Carta de Goldbach a Euler', 1742),
  ('go-to-statement-considered-harmful', 'rare', 'articulos', 'log', array[]::text[], 'Go To Statement Considered Harmful', 1968),
  ('the-chemical-basis-of-morphogenesis', 'rare', 'articulos', 'apl', array[]::text[], 'The Chemical Basis of Morphogenesis', 1952),
  ('articulo-de-mcculloch-y-pitts', 'rare', 'articulos', 'log', array[]::text[], 'Artículo de McCulloch y Pitts', 1943),
  ('la-irrazonable-eficacia-de-las-matematicas', 'rare', 'articulos', 'apl', array[]::text[], 'La irrazonable eficacia de las matemáticas', 1960),
  ('articulo-de-bitcoin', 'rare', 'articulos', 'apl', array[]::text[], 'Artículo de Bitcoin', 2008),
  ('attention-is-all-you-need', 'rare', 'articulos', 'apl', array[]::text[], 'Attention Is All You Need', 2017),
  ('articulo-de-tohoku', 'rare', 'articulos', 'alg', array[]::text[], 'Artículo de Tôhoku', 1957),
  ('a-proof-of-the-kepler-conjecture', 'rare', 'articulos', 'geo', array[]::text[], 'A Proof of the Kepler Conjecture', 2005),
  ('formal-proof-the-four-color-theorem', 'rare', 'articulos', 'com', array[]::text[], 'Formal Proof: The Four-Color Theorem', 2008),
  ('articulo-de-cohen-sobre-el-continuo', 'rare', 'articulos', 'log', array[]::text[], 'Artículo de Cohen sobre el continuo', 1963),
  ('eugenia-cheng', 'rare', 'divulgacion', 'alg', array[]::text[], 'Eugenia Cheng', null),
  ('simon-singh', 'rare', 'divulgacion', 'num', array[]::text[], 'Simon Singh', null),
  ('julioprofe', 'rare', 'divulgacion', 'ana', array[]::text[], 'Julioprofe', null),
  ('gaussianos', 'rare', 'divulgacion', 'num', array[]::text[], 'Gaussianos', null),
  ('divulgamat', 'rare', 'divulgacion', 'num', array[]::text[], 'DivulgaMAT', null),
  ('michael-penn', 'rare', 'divulgacion', 'num', array[]::text[], 'Michael Penn', null),
  ('tadashi-tokieda', 'rare', 'divulgacion', 'geo', array[]::text[], 'Tadashi Tokieda', null),
  ('marta-macho-stadler', 'rare', 'divulgacion', 'top', array[]::text[], 'Marta Macho Stadler', null),
  ('pbs-infinite-series', 'rare', 'divulgacion', 'top', array[]::text[], 'PBS Infinite Series', 2016),
  ('blackpenredpen', 'rare', 'divulgacion', 'ana', array[]::text[], 'Blackpenredpen', null),
  ('jordan-ellenberg', 'rare', 'divulgacion', 'geo', array[]::text[], 'Jordan Ellenberg', null),
  ('keith-devlin', 'rare', 'divulgacion', 'log', array[]::text[], 'Keith Devlin', null),
  ('alex-bellos', 'rare', 'divulgacion', 'num', array[]::text[], 'Alex Bellos', null),
  ('universitat-d-alacant', 'rare', 'anem', 'anem', array['socias']::text[], 'Universitat d''Alacant', null),
  ('universidad-de-almeria', 'rare', 'anem', 'anem', array['socias']::text[], 'Universidad de Almería', null),
  ('universitat-autonoma-de-barcelona', 'rare', 'anem', 'anem', array['socias']::text[], 'Universitat Autònoma de Barcelona', null),
  ('universidad-autonoma-de-madrid', 'rare', 'anem', 'anem', array['socias']::text[], 'Universidad Autónoma de Madrid', null),
  ('universidad-de-cadiz', 'rare', 'anem', 'anem', array['socias']::text[], 'Universidad de Cádiz', null),
  ('universidad-de-cantabria', 'rare', 'anem', 'anem', array['socias']::text[], 'Universidad de Cantabria', null),
  ('universidad-carlos-iii-de-madrid', 'rare', 'anem', 'anem', array['socias']::text[], 'Universidad Carlos III de Madrid', null),
  ('universidad-de-castilla-la-mancha', 'rare', 'anem', 'anem', array['socias']::text[], 'Universidad de Castilla-La Mancha', null),
  ('universidad-complutense-de-madrid', 'rare', 'anem', 'anem', array['socias']::text[], 'Universidad Complutense de Madrid', null),
  ('universidad-de-extremadura', 'rare', 'anem', 'anem', array['socias']::text[], 'Universidad de Extremadura', null),
  ('universidad-de-granada', 'rare', 'anem', 'anem', array['socias']::text[], 'Universidad de Granada', null),
  ('universitat-jaume-i', 'rare', 'anem', 'anem', array['socias']::text[], 'Universitat Jaume I', null),
  ('universidad-de-la-laguna', 'rare', 'anem', 'anem', array['socias']::text[], 'Universidad de La Laguna', null),
  ('universidad-de-la-rioja', 'rare', 'anem', 'anem', array['socias']::text[], 'Universidad de La Rioja', null),
  ('universidad-de-malaga', 'rare', 'anem', 'anem', array['socias']::text[], 'Universidad de Málaga', null),
  ('universidad-nebrija', 'rare', 'anem', 'anem', array['socias']::text[], 'Universidad Nebrija', null),
  ('universidad-de-oviedo', 'rare', 'anem', 'anem', array['socias']::text[], 'Universidad de Oviedo', null),
  ('universidad-politecnica-de-madrid', 'rare', 'anem', 'anem', array['socias']::text[], 'Universidad Politécnica de Madrid', null),
  ('universitat-politecnica-de-valencia', 'rare', 'anem', 'anem', array['socias']::text[], 'Universitat Politècnica de València', null),
  ('universidad-publica-de-navarra', 'rare', 'anem', 'anem', array['socias']::text[], 'Universidad Pública de Navarra', null),
  ('universidad-rey-juan-carlos', 'rare', 'anem', 'anem', array['socias']::text[], 'Universidad Rey Juan Carlos', null),
  ('universidad-de-salamanca', 'rare', 'anem', 'anem', array['socias']::text[], 'Universidad de Salamanca', null),
  ('universidade-de-santiago-de-compostela', 'rare', 'anem', 'anem', array['socias']::text[], 'Universidade de Santiago de Compostela', null),
  ('universidad-de-sevilla', 'rare', 'anem', 'anem', array['socias']::text[], 'Universidad de Sevilla', null),
  ('universitat-de-valencia', 'rare', 'anem', 'anem', array['socias']::text[], 'Universitat de València', null),
  ('universidad-de-zaragoza', 'rare', 'anem', 'anem', array['socias']::text[], 'Universidad de Zaragoza', null),
  ('universidad-ceu-san-pablo', 'rare', 'anem', 'anem', array['socias']::text[], 'Universidad CEU San Pablo', null),
  ('cunef-universidad', 'rare', 'anem', 'anem', array['socias']::text[], 'CUNEF Universidad', null),
  ('universidad-de-cordoba', 'rare', 'anem', 'anem', array['socias']::text[], 'Universidad de Córdoba', null),
  ('aristoteles', 'common', 'matematicos', 'log', array[]::text[], 'Aristóteles', 384),
  ('platon', 'common', 'matematicos', 'geo', array[]::text[], 'Platón', null),
  ('democrito', 'common', 'matematicos', 'geo', array[]::text[], 'Demócrito', null),
  ('hiparco-de-nicea', 'common', 'matematicos', 'geo', array[]::text[], 'Hiparco de Nicea', null),
  ('ahmes', 'common', 'matematicos', 'num', array[]::text[], 'Ahmes', null),
  ('teano', 'common', 'matematicos', 'num', array[]::text[], 'Teano', null),
  ('al-karaji', 'common', 'matematicos', 'alg', array[]::text[], 'Al-Karaji', null),
  ('thabit-ibn-qurra', 'common', 'matematicos', 'num', array[]::text[], 'Thábit ibn Qurra', 836),
  ('al-biruni', 'common', 'matematicos', 'geo', array[]::text[], 'Al-Biruni', null),
  ('yang-hui', 'common', 'matematicos', 'com', array[]::text[], 'Yang Hui', null),
  ('luca-pacioli', 'common', 'matematicos', 'alg', array[]::text[], 'Luca Pacioli', null),
  ('johannes-muller-regiomontano', 'common', 'matematicos', 'geo', array[]::text[], 'Johannes Müller, Regiomontano', 1436),
  ('robert-recorde', 'common', 'matematicos', 'alg', array[]::text[], 'Robert Recorde', null),
  ('ludovico-ferrari', 'common', 'matematicos', 'alg', array[]::text[], 'Ludovico Ferrari', 1522),
  ('pedro-nunes', 'common', 'matematicos', 'geo', array[]::text[], 'Pedro Nunes', 1502),
  ('thomas-harriot', 'common', 'matematicos', 'alg', array[]::text[], 'Thomas Harriot', null),
  ('william-oughtred', 'common', 'matematicos', 'apl', array[]::text[], 'William Oughtred', 1574),
  ('henry-briggs', 'common', 'matematicos', 'ana', array[]::text[], 'Henry Briggs', 1561),
  ('evangelista-torricelli', 'common', 'matematicos', 'geo', array[]::text[], 'Evangelista Torricelli', 1608),
  ('gilles-de-roberval', 'common', 'matematicos', 'geo', array[]::text[], 'Gilles de Roberval', 1602),
  ('pierre-varignon', 'common', 'matematicos', 'geo', array[]::text[], 'Pierre Varignon', 1654),
  ('michel-rolle', 'common', 'matematicos', 'alg', array[]::text[], 'Michel Rolle', 1652),
  ('giovanni-ceva', 'common', 'matematicos', 'geo', array[]::text[], 'Giovanni Ceva', 1647),
  ('roger-cotes', 'common', 'matematicos', 'ana', array[]::text[], 'Roger Cotes', 1682),
  ('james-stirling', 'common', 'matematicos', 'ana', array[]::text[], 'James Stirling', 1692),
  ('gabriel-cramer', 'common', 'matematicos', 'alg', array[]::text[], 'Gabriel Cramer', 1704),
  ('etienne-bezout', 'common', 'matematicos', 'alg', array[]::text[], 'Étienne Bézout', 1730),
  ('christian-goldbach', 'common', 'matematicos', 'num', array[]::text[], 'Christian Goldbach', 1690),
  ('alexis-clairaut', 'common', 'matematicos', 'ana', array[]::text[], 'Alexis Clairaut', 1713),
  ('johann-heinrich-lambert', 'common', 'matematicos', 'num', array[]::text[], 'Johann Heinrich Lambert', 1728),
  ('alexandre-theophile-vandermonde', 'common', 'matematicos', 'alg', array[]::text[], 'Alexandre-Théophile Vandermonde', 1735),
  ('caspar-wessel', 'common', 'matematicos', 'alg', array[]::text[], 'Caspar Wessel', 1745),
  ('jean-robert-argand', 'common', 'matematicos', 'alg', array[]::text[], 'Jean-Robert Argand', 1768),
  ('lorenzo-mascheroni', 'common', 'matematicos', 'geo', array[]::text[], 'Lorenzo Mascheroni', 1750),
  ('mary-somerville', 'common', 'matematicos', 'apl', array[]::text[], 'Mary Somerville', 1780),
  ('friedrich-bessel', 'common', 'matematicos', 'ana', array[]::text[], 'Friedrich Bessel', 1784),
  ('claude-louis-navier', 'common', 'matematicos', 'apl', array[]::text[], 'Claude-Louis Navier', 1785),
  ('jacques-binet', 'common', 'matematicos', 'num', array[]::text[], 'Jacques Binet', 1786),
  ('michel-chasles', 'common', 'matematicos', 'geo', array[]::text[], 'Michel Chasles', 1793),
  ('charles-francois-sturm', 'common', 'matematicos', 'ana', array[]::text[], 'Charles-François Sturm', 1803),
  ('augustus-de-morgan', 'common', 'matematicos', 'log', array[]::text[], 'Augustus De Morgan', 1806),
  ('pierre-francois-verhulst', 'common', 'matematicos', 'din', array[]::text[], 'Pierre François Verhulst', 1804),
  ('johann-benedict-listing', 'common', 'matematicos', 'top', array[]::text[], 'Johann Benedict Listing', 1808),
  ('eugene-catalan', 'common', 'matematicos', 'com', array[]::text[], 'Eugène Catalan', 1814),
  ('ludwig-schlafli', 'common', 'matematicos', 'geo', array[]::text[], 'Ludwig Schläfli', 1814),
  ('francis-galton', 'common', 'matematicos', 'pro', array[]::text[], 'Francis Galton', 1822),
  ('enrico-betti', 'common', 'matematicos', 'top', array[]::text[], 'Enrico Betti', 1823),
  ('lewis-carroll', 'common', 'matematicos', 'log', array[]::text[], 'Lewis Carroll', 1832),
  ('john-venn', 'common', 'matematicos', 'log', array[]::text[], 'John Venn', 1834),
  ('ludwig-sylow', 'common', 'matematicos', 'alg', array[]::text[], 'Ludwig Sylow', 1832),
  ('ludwig-boltzmann', 'common', 'matematicos', 'pro', array[]::text[], 'Ludwig Boltzmann', 1844),
  ('thorvald-thiele', 'common', 'matematicos', 'pro', array[]::text[], 'Thorvald Thiele', 1838),
  ('gosta-mittag-leffler', 'common', 'matematicos', 'ana', array[]::text[], 'Gösta Mittag-Leffler', 1846),
  ('christine-ladd-franklin', 'common', 'matematicos', 'log', array[]::text[], 'Christine Ladd-Franklin', 1847),
  ('oliver-heaviside', 'common', 'matematicos', 'apl', array[]::text[], 'Oliver Heaviside', 1850),
  ('emile-picard', 'common', 'matematicos', 'ana', array[]::text[], 'Émile Picard', 1856),
  ('karl-pearson', 'common', 'matematicos', 'pro', array[]::text[], 'Karl Pearson', 1857),
  ('charlotte-angas-scott', 'common', 'matematicos', 'geo', array[]::text[], 'Charlotte Angas Scott', 1858),
  ('grace-chisholm-young', 'common', 'matematicos', 'ana', array[]::text[], 'Grace Chisholm Young', 1868),
  ('axel-thue', 'common', 'matematicos', 'num', array[]::text[], 'Axel Thue', 1863),
  ('helge-von-koch', 'common', 'matematicos', 'din', array[]::text[], 'Helge von Koch', 1870),
  ('philippa-fawcett', 'common', 'matematicos', 'apl', array[]::text[], 'Philippa Fawcett', 1868),
  ('thomas-bromwich', 'common', 'matematicos', 'ana', array[]::text[], 'Thomas Bromwich', 1875),
  ('issai-schur', 'common', 'matematicos', 'alg', array[]::text[], 'Issai Schur', 1875),
  ('paul-levy', 'common', 'matematicos', 'pro', array[]::text[], 'Paul Lévy', 1886),
  ('hugo-steinhaus', 'common', 'matematicos', 'ana', array[]::text[], 'Hugo Steinhaus', 1887),
  ('abraham-fraenkel', 'common', 'matematicos', 'log', array[]::text[], 'Abraham Fraenkel', 1891),
  ('gaston-julia', 'common', 'matematicos', 'din', array[]::text[], 'Gaston Julia', 1893),
  ('solomon-lefschetz', 'common', 'matematicos', 'top', array[]::text[], 'Solomon Lefschetz', 1884),
  ('heinz-hopf', 'common', 'matematicos', 'top', array[]::text[], 'Heinz Hopf', 1894),
  ('raymond-smullyan', 'common', 'matematicos', 'log', array[]::text[], 'Raymond Smullyan', 1919),
  ('kazimierz-kuratowski', 'common', 'matematicos', 'com', array[]::text[], 'Kazimierz Kuratowski', 1896),
  ('haskell-curry', 'common', 'matematicos', 'log', array[]::text[], 'Haskell Curry', 1900),
  ('paul-dirac', 'common', 'matematicos', 'apl', array[]::text[], 'Paul Dirac', 1902),
  ('grace-hopper', 'common', 'matematicos', 'apl', array[]::text[], 'Grace Hopper', 1906),
  ('harold-coxeter', 'common', 'matematicos', 'geo', array[]::text[], 'Harold Coxeter', 1907),
  ('lothar-collatz', 'common', 'matematicos', 'apl', array[]::text[], 'Lothar Collatz', 1910),
  ('pal-turan', 'common', 'matematicos', 'com', array[]::text[], 'Pál Turán', 1910),
  ('edward-lorenz', 'common', 'matematicos', 'din', array[]::text[], 'Edward Lorenz', 1917),
  ('martin-gardner', 'common', 'matematicos', 'com', array[]::text[], 'Martin Gardner', 1914),
  ('david-blackwell', 'common', 'matematicos', 'pro', array[]::text[], 'David Blackwell', 1919),
  ('richard-hamming', 'common', 'matematicos', 'apl', array[]::text[], 'Richard Hamming', 1915),
  ('edsger-dijkstra', 'common', 'matematicos', 'apl', array[]::text[], 'Edsger Dijkstra', 1930),
  ('ronald-graham', 'common', 'matematicos', 'com', array[]::text[], 'Ronald Graham', 1935),
  ('julio-rey-pastor', 'common', 'matematicos', 'geo', array[]::text[], 'Julio Rey Pastor', 1888),
  ('luis-santalo', 'common', 'matematicos', 'geo', array[]::text[], 'Luis Santaló', 1911),
  ('miguel-de-guzman', 'common', 'matematicos', 'ana', array[]::text[], 'Miguel de Guzmán', 1936),
  ('alicia-boole-stott', 'common', 'matematicos', 'geo', array[]::text[], 'Alicia Boole Stott', 1860),
  ('joan-clarke', 'common', 'matematicos', 'com', array[]::text[], 'Joan Clarke', 1917),
  ('dorothy-vaughan', 'common', 'matematicos', 'apl', array[]::text[], 'Dorothy Vaughan', 1910),
  ('manjul-bhargava', 'common', 'matematicos', 'num', array[]::text[], 'Manjul Bhargava', 1974),
  ('cedric-villani', 'common', 'matematicos', 'ana', array[]::text[], 'Cédric Villani', 1973),
  ('yitang-zhang', 'common', 'matematicos', 'num', array[]::text[], 'Yitang Zhang', 1955),
  ('ben-green', 'common', 'matematicos', 'num', array[]::text[], 'Ben Green', 1977),
  ('peter-scholze', 'common', 'matematicos', 'geo', array[]::text[], 'Peter Scholze', 1987),
  ('june-huh', 'common', 'matematicos', 'com', array[]::text[], 'June Huh', 1983),
  ('james-maynard', 'common', 'matematicos', 'num', array[]::text[], 'James Maynard', 1987),
  ('hugo-duminil-copin', 'common', 'matematicos', 'pro', array[]::text[], 'Hugo Duminil-Copin', 1985),
  ('artur-avila', 'common', 'matematicos', 'din', array[]::text[], 'Artur Ávila', 1979),
  ('alessio-figalli', 'common', 'matematicos', 'ana', array[]::text[], 'Alessio Figalli', 1984),
  ('caucher-birkar', 'common', 'matematicos', 'geo', array[]::text[], 'Caucher Birkar', 1978),
  ('akshay-venkatesh', 'common', 'matematicos', 'num', array[]::text[], 'Akshay Venkatesh', 1981),
  ('martin-hairer', 'common', 'matematicos', 'pro', array[]::text[], 'Martin Hairer', 1975),
  ('ingrid-daubechies', 'common', 'matematicos', 'apl', array[]::text[], 'Ingrid Daubechies', 1954),
  ('yuri-matiyasevich', 'common', 'matematicos', 'log', array[]::text[], 'Yuri Matiyasévich', 1947),
  ('endre-szemeredi', 'common', 'matematicos', 'com', array[]::text[], 'Endre Szemerédi', 1940),
  ('laszlo-lovasz', 'common', 'matematicos', 'com', array[]::text[], 'László Lovász', 1948),
  ('pedro-sanchez-ciruelo', 'common', 'matematicos', 'alg', array[]::text[], 'Pedro Sánchez Ciruelo', 1470),
  ('pedro-puig-adam', 'common', 'matematicos', 'geo', array[]::text[], 'Pedro Puig Adam', 1900),
  ('maria-josepa-wonenburger', 'common', 'matematicos', 'alg', array[]::text[], 'María Josepa Wonenburger', 1927),
  ('enrique-zuazua', 'common', 'matematicos', 'ana', array[]::text[], 'Enrique Zuazua', 1961),
  ('luis-caffarelli', 'common', 'matematicos', 'ana', array[]::text[], 'Luis Caffarelli', 1948),
  ('alberto-calderon', 'common', 'matematicos', 'ana', array[]::text[], 'Alberto Calderón', 1920),
  ('cora-sadosky', 'common', 'matematicos', 'ana', array[]::text[], 'Cora Sadosky', 1940),
  ('claire-voisin', 'common', 'matematicos', 'geo', array[]::text[], 'Claire Voisin', 1962),
  ('dusa-mcduff', 'common', 'matematicos', 'geo', array[]::text[], 'Dusa McDuff', 1945),
  ('frances-kirwan', 'common', 'matematicos', 'geo', array[]::text[], 'Frances Kirwan', 1959),
  ('nalini-anantharaman', 'common', 'matematicos', 'din', array[]::text[], 'Nalini Anantharaman', 1976),
  ('sylvia-serfaty', 'common', 'matematicos', 'ana', array[]::text[], 'Sylvia Serfaty', 1975),
  ('sun-yung-alice-chang', 'common', 'matematicos', 'geo', array[]::text[], 'Sun-Yung Alice Chang', 1948),
  ('marina-ratner', 'common', 'matematicos', 'din', array[]::text[], 'Marina Ratner', 1938),
  ('nina-uraltseva', 'common', 'matematicos', 'ana', array[]::text[], 'Nina Uráltseva', 1934),
  ('dorothy-wrinch', 'common', 'matematicos', 'apl', array[]::text[], 'Dorothy Wrinch', 1894),
  ('hedy-lamarr', 'common', 'matematicos', 'apl', array[]::text[], 'Hedy Lamarr', 1914),
  ('mary-jackson', 'common', 'matematicos', 'apl', array[]::text[], 'Mary Jackson', 1921),
  ('annie-easley', 'common', 'matematicos', 'apl', array[]::text[], 'Annie Easley', 1933),
  ('marjorie-rice', 'common', 'matematicos', 'geo', array[]::text[], 'Marjorie Rice', 1923),
  ('maurits-cornelis-escher', 'common', 'matematicos', 'geo', array[]::text[], 'Maurits Cornelis Escher', 1898),
  ('erno-rubik', 'common', 'matematicos', 'com', array[]::text[], 'Ernő Rubik', 1944),
  ('sam-loyd', 'common', 'matematicos', 'com', array[]::text[], 'Sam Loyd', 1841),
  ('solomon-golomb', 'common', 'matematicos', 'com', array[]::text[], 'Solomon Golomb', 1932),
  ('neil-sloane', 'common', 'matematicos', 'com', array[]::text[], 'Neil Sloane', 1939),
  ('simon-plouffe', 'common', 'matematicos', 'num', array[]::text[], 'Simon Plouffe', 1956),
  ('dattathreya-ramchandra-kaprekar', 'common', 'matematicos', 'num', array[]::text[], 'Dattathreya Ramchandra Kaprekar', 1905),
  ('shakuntala-devi', 'common', 'matematicos', 'num', array[]::text[], 'Shakuntala Devi', 1929),
  ('wang-zhenyi', 'common', 'matematicos', 'geo', array[]::text[], 'Wang Zhenyi', 1768),
  ('subbayya-sivasankaranarayana-pillai', 'common', 'matematicos', 'num', array[]::text[], 'Subbayya Sivasankaranarayana Pillai', 1901),
  ('calyampudi-radhakrishna-rao', 'common', 'matematicos', 'pro', array[]::text[], 'Calyampudi Radhakrishna Rao', 1920),
  ('prasanta-chandra-mahalanobis', 'common', 'matematicos', 'pro', array[]::text[], 'Prasanta Chandra Mahalanobis', 1893),
  ('hugo-hadwiger', 'common', 'matematicos', 'geo', array[]::text[], 'Hugo Hadwiger', 1908),
  ('klaus-wagner', 'common', 'matematicos', 'com', array[]::text[], 'Klaus Wagner', 1910),
  ('denes-konig', 'common', 'matematicos', 'com', array[]::text[], 'Dénes Kőnig', 1884),
  ('paul-halmos', 'common', 'matematicos', 'ana', array[]::text[], 'Paul Halmos', 1916),
  ('serge-lang', 'common', 'matematicos', 'num', array[]::text[], 'Serge Lang', 1927),
  ('walter-rudin', 'common', 'matematicos', 'ana', array[]::text[], 'Walter Rudin', 1921),
  ('michael-spivak', 'common', 'matematicos', 'geo', array[]::text[], 'Michael Spivak', 1940),
  ('tom-apostol', 'common', 'matematicos', 'ana', array[]::text[], 'Tom Apostol', 1923),
  ('gilbert-strang', 'common', 'matematicos', 'alg', array[]::text[], 'Gilbert Strang', 1934),
  ('grant-sanderson', 'common', 'matematicos', 'com', array[]::text[], 'Grant Sanderson', 1996),
  ('eduardo-saenz-de-cabezon', 'common', 'matematicos', 'alg', array[]::text[], 'Eduardo Sáenz de Cabezón', 1972),
  ('teorema-del-angulo-inscrito', 'common', 'teoremas', 'geo', array[]::text[], 'Teorema del ángulo inscrito', null),
  ('suma-de-los-angulos-de-un-triangulo', 'common', 'teoremas', 'geo', array[]::text[], 'Suma de los ángulos de un triángulo', null),
  ('teorema-del-seno', 'common', 'teoremas', 'geo', array[]::text[], 'Teorema del seno', null),
  ('teorema-del-coseno', 'common', 'teoremas', 'geo', array[]::text[], 'Teorema del coseno', null),
  ('teorema-de-la-altura', 'common', 'teoremas', 'geo', array[]::text[], 'Teorema de la altura', null),
  ('teorema-del-cateto', 'common', 'teoremas', 'geo', array[]::text[], 'Teorema del cateto', null),
  ('formula-de-heron', 'common', 'teoremas', 'geo', array[]::text[], 'Fórmula de Herón', null),
  ('teorema-de-pick', 'common', 'teoremas', 'geo', array[]::text[], 'Teorema de Pick', 1899),
  ('teorema-de-ceva', 'common', 'teoremas', 'geo', array[]::text[], 'Teorema de Ceva', 1678),
  ('teorema-de-menelao', 'common', 'teoremas', 'geo', array[]::text[], 'Teorema de Menelao', null),
  ('teorema-de-viviani', 'common', 'teoremas', 'geo', array[]::text[], 'Teorema de Viviani', null),
  ('teorema-de-varignon', 'common', 'teoremas', 'geo', array[]::text[], 'Teorema de Varignon', 1731),
  ('teorema-de-napoleon', 'common', 'teoremas', 'geo', array[]::text[], 'Teorema de Napoleón', null),
  ('recta-de-euler', 'common', 'teoremas', 'geo', array[]::text[], 'Recta de Euler', 1765),
  ('circunferencia-de-los-nueve-puntos', 'common', 'teoremas', 'geo', array[]::text[], 'Circunferencia de los nueve puntos', null),
  ('teorema-de-la-bisectriz', 'common', 'teoremas', 'geo', array[]::text[], 'Teorema de la bisectriz', null),
  ('teorema-de-las-cuerdas', 'common', 'teoremas', 'geo', array[]::text[], 'Teorema de las cuerdas', null),
  ('teorema-del-resto', 'common', 'teoremas', 'alg', array[]::text[], 'Teorema del resto', null),
  ('regla-de-ruffini', 'common', 'teoremas', 'alg', array[]::text[], 'Regla de Ruffini', 1809),
  ('formula-cuadratica', 'common', 'teoremas', 'alg', array[]::text[], 'Fórmula cuadrática', null),
  ('formulas-de-cardano-vieta', 'common', 'teoremas', 'alg', array[]::text[], 'Fórmulas de Cardano-Vieta', null),
  ('regla-de-cramer', 'common', 'teoremas', 'alg', array[]::text[], 'Regla de Cramer', 1750),
  ('teorema-de-las-raices-racionales', 'common', 'teoremas', 'alg', array[]::text[], 'Teorema de las raíces racionales', null),
  ('identidades-notables', 'common', 'teoremas', 'alg', array[]::text[], 'Identidades notables', null),
  ('algoritmo-de-euclides', 'common', 'teoremas', 'num', array[]::text[], 'Algoritmo de Euclides', null),
  ('lema-de-euclides', 'common', 'teoremas', 'num', array[]::text[], 'Lema de Euclides', null),
  ('criba-de-eratostenes', 'common', 'teoremas', 'num', array[]::text[], 'Criba de Eratóstenes', null),
  ('suma-de-gauss', 'common', 'teoremas', 'num', array[]::text[], 'Suma de Gauss', null),
  ('suma-de-una-serie-geometrica', 'common', 'teoremas', 'ana', array[]::text[], 'Suma de una serie geométrica', null),
  ('divergencia-de-la-serie-armonica', 'common', 'teoremas', 'ana', array[]::text[], 'Divergencia de la serie armónica', null),
  ('regla-de-la-cadena', 'common', 'teoremas', 'ana', array[]::text[], 'Regla de la cadena', 1676),
  ('regla-del-producto', 'common', 'teoremas', 'ana', array[]::text[], 'Regla del producto', 1684),
  ('integracion-por-partes', 'common', 'teoremas', 'ana', array[]::text[], 'Integración por partes', 1715),
  ('teorema-del-emparedado', 'common', 'teoremas', 'ana', array[]::text[], 'Teorema del emparedado', null),
  ('principio-del-palomar', 'common', 'teoremas', 'com', array[]::text[], 'Principio del palomar', 1834),
  ('principio-de-inclusion-exclusion', 'common', 'teoremas', 'com', array[]::text[], 'Principio de inclusión-exclusión', 1718),
  ('identidad-de-pascal', 'common', 'teoremas', 'com', array[]::text[], 'Identidad de Pascal', 1654),
  ('lema-del-apreton-de-manos', 'common', 'teoremas', 'com', array[]::text[], 'Lema del apretón de manos', 1736),
  ('formula-de-cayley-para-arboles', 'common', 'teoremas', 'com', array[]::text[], 'Fórmula de Cayley para árboles', 1889),
  ('leyes-de-de-morgan', 'common', 'teoremas', 'log', array[]::text[], 'Leyes de De Morgan', 1847),
  ('modus-ponens', 'common', 'teoremas', 'log', array[]::text[], 'Modus ponens', null),
  ('principio-de-induccion', 'common', 'teoremas', 'log', array[]::text[], 'Principio de inducción', null),
  ('teorema-de-la-probabilidad-total', 'common', 'teoremas', 'pro', array[]::text[], 'Teorema de la probabilidad total', null),
  ('paradoja-del-cumpleanos', 'common', 'teoremas', 'pro', array[]::text[], 'Paradoja del cumpleaños', 1939),
  ('problema-de-monty-hall', 'common', 'teoremas', 'pro', array[]::text[], 'Problema de Monty Hall', 1975),
  ('desigualdad-aritmetico-geometrica', 'common', 'teoremas', 'ana', array[]::text[], 'Desigualdad aritmético-geométrica', 1821),
  ('desigualdad-de-bernoulli', 'common', 'teoremas', 'ana', array[]::text[], 'Desigualdad de Bernoulli', 1689),
  ('suma-de-los-primeros-impares', 'common', 'teoremas', 'num', array[]::text[], 'Suma de los primeros impares', null),
  ('teorema-de-nicomaco', 'common', 'teoremas', 'num', array[]::text[], 'Teorema de Nicómaco', null),
  ('formula-de-binet', 'common', 'teoremas', 'num', array[]::text[], 'Fórmula de Binet', null),
  ('criterio-del-cociente', 'common', 'teoremas', 'ana', array[]::text[], 'Criterio del cociente', 1768),
  ('criterio-de-la-raiz', 'common', 'teoremas', 'ana', array[]::text[], 'Criterio de la raíz', 1821),
  ('criterio-integral', 'common', 'teoremas', 'ana', array[]::text[], 'Criterio integral', null),
  ('criterio-de-leibniz', 'common', 'teoremas', 'ana', array[]::text[], 'Criterio de Leibniz', 1682),
  ('criterio-de-comparacion', 'common', 'teoremas', 'ana', array[]::text[], 'Criterio de comparación', null),
  ('serie-de-leibniz-para-pi', 'common', 'teoremas', 'ana', array[]::text[], 'Serie de Leibniz para π', null),
  ('producto-de-wallis', 'common', 'teoremas', 'ana', array[]::text[], 'Producto de Wallis', 1655),
  ('integral-de-gauss', 'common', 'teoremas', 'ana', array[]::text[], 'Integral de Gauss', null),
  ('series-de-maclaurin', 'common', 'teoremas', 'ana', array[]::text[], 'Series de Maclaurin', 1742),
  ('regla-del-cociente', 'common', 'teoremas', 'ana', array[]::text[], 'Regla del cociente', 1684),
  ('teorema-de-schwarz', 'common', 'teoremas', 'ana', array[]::text[], 'Teorema de Schwarz', null),
  ('teorema-de-la-convergencia-monotona-de-sucesiones', 'common', 'teoremas', 'ana', array[]::text[], 'Teorema de la convergencia monótona de sucesiones', null),
  ('propiedad-arquimediana', 'common', 'teoremas', 'ana', array[]::text[], 'Propiedad arquimediana', null),
  ('teorema-de-los-intervalos-encajados', 'common', 'teoremas', 'ana', array[]::text[], 'Teorema de los intervalos encajados', 1872),
  ('densidad-de-los-racionales', 'common', 'teoremas', 'ana', array[]::text[], 'Densidad de los racionales', null),
  ('identidad-trigonometrica-fundamental', 'common', 'teoremas', 'geo', array[]::text[], 'Identidad trigonométrica fundamental', null),
  ('formula-del-angulo-suma', 'common', 'teoremas', 'geo', array[]::text[], 'Fórmula del ángulo suma', null),
  ('formula-del-angulo-doble', 'common', 'teoremas', 'geo', array[]::text[], 'Fórmula del ángulo doble', null),
  ('formulas-de-prostaferesis', 'common', 'teoremas', 'geo', array[]::text[], 'Fórmulas de prostaféresis', null),
  ('distancia-entre-dos-puntos', 'common', 'teoremas', 'geo', array[]::text[], 'Distancia entre dos puntos', null),
  ('teorema-de-tales-de-la-semicircunferencia', 'common', 'teoremas', 'geo', array[]::text[], 'Teorema de Tales de la semicircunferencia', null),
  ('formula-de-brahmagupta', 'common', 'teoremas', 'geo', array[]::text[], 'Fórmula de Brahmagupta', null),
  ('teorema-de-los-angulos-opuestos', 'common', 'teoremas', 'geo', array[]::text[], 'Teorema de los ángulos opuestos', null),
  ('suma-de-angulos-de-un-poligono', 'common', 'teoremas', 'geo', array[]::text[], 'Suma de ángulos de un polígono', null),
  ('teorema-de-la-galeria-de-arte', 'common', 'teoremas', 'geo', array[]::text[], 'Teorema de la galería de arte', 1975),
  ('diagonales-de-un-poligono', 'common', 'teoremas', 'geo', array[]::text[], 'Diagonales de un polígono', null),
  ('suma-de-los-primeros-cuadrados', 'common', 'teoremas', 'num', array[]::text[], 'Suma de los primeros cuadrados', null),
  ('criterio-de-divisibilidad-por-3-y-9', 'common', 'teoremas', 'num', array[]::text[], 'Criterio de divisibilidad por 3 y 9', null),
  ('criterio-de-divisibilidad-por-11', 'common', 'teoremas', 'num', array[]::text[], 'Criterio de divisibilidad por 11', null),
  ('identidad-de-brahmagupta', 'common', 'teoremas', 'num', array[]::text[], 'Identidad de Brahmagupta', null),
  ('identidad-de-sophie-germain', 'common', 'teoremas', 'num', array[]::text[], 'Identidad de Sophie Germain', null),
  ('identidad-de-cassini', 'common', 'teoremas', 'num', array[]::text[], 'Identidad de Cassini', 1680),
  ('regla-del-paralelogramo', 'common', 'teoremas', 'alg', array[]::text[], 'Regla del paralelogramo', 1586),
  ('desarrollo-de-laplace', 'common', 'teoremas', 'alg', array[]::text[], 'Desarrollo de Laplace', 1772),
  ('regla-de-sarrus', 'common', 'teoremas', 'alg', array[]::text[], 'Regla de Sarrus', null),
  ('determinante-de-un-producto', 'common', 'teoremas', 'alg', array[]::text[], 'Determinante de un producto', 1812),
  ('completar-el-cuadrado', 'common', 'teoremas', 'alg', array[]::text[], 'Completar el cuadrado', null),
  ('suma-de-los-binomios', 'common', 'teoremas', 'com', array[]::text[], 'Suma de los binomios', null),
  ('principio-de-multiplicacion', 'common', 'teoremas', 'com', array[]::text[], 'Principio de multiplicación', null),
  ('teorema-de-los-amigos-y-los-extranos', 'common', 'teoremas', 'com', array[]::text[], 'Teorema de los amigos y los extraños', 1955),
  ('distributividad-de-conjuntos', 'common', 'teoremas', 'log', array[]::text[], 'Distributividad de conjuntos', null),
  ('ley-del-tercio-excluso', 'common', 'teoremas', 'log', array[]::text[], 'Ley del tercio excluso', null),
  ('principio-de-explosion', 'common', 'teoremas', 'log', array[]::text[], 'Principio de explosión', null),
  ('buen-orden-de-los-naturales', 'common', 'teoremas', 'log', array[]::text[], 'Buen orden de los naturales', null),
  ('linealidad-de-la-esperanza', 'common', 'teoremas', 'pro', array[]::text[], 'Linealidad de la esperanza', null),
  ('regla-empirica', 'common', 'teoremas', 'pro', array[]::text[], 'Regla empírica', 1733),
  ('problema-del-coleccionista-de-cupones', 'common', 'teoremas', 'pro', array[]::text[], 'Problema del coleccionista de cupones', 1708),
  ('numero-natural', 'common', 'definiciones', 'num', array[]::text[], 'Número natural', null),
  ('numero-entero', 'common', 'definiciones', 'num', array[]::text[], 'Número entero', null),
  ('numero-racional', 'common', 'definiciones', 'num', array[]::text[], 'Número racional', null),
  ('numero-real', 'common', 'definiciones', 'num', array[]::text[], 'Número real', 1872),
  ('numero-irracional', 'common', 'definiciones', 'num', array[]::text[], 'Número irracional', null),
  ('numero-par-e-impar', 'common', 'definiciones', 'num', array[]::text[], 'Número par e impar', null),
  ('numero-compuesto', 'common', 'definiciones', 'num', array[]::text[], 'Número compuesto', null),
  ('numero-perfecto', 'common', 'definiciones', 'num', array[]::text[], 'Número perfecto', null),
  ('numeros-amigos', 'common', 'definiciones', 'num', array[]::text[], 'Números amigos', null),
  ('numeros-triangulares', 'common', 'definiciones', 'num', array[]::text[], 'Números triangulares', null),
  ('sucesion-de-fibonacci', 'common', 'definiciones', 'num', array[]::text[], 'Sucesión de Fibonacci', 1202),
  ('primos-de-mersenne', 'common', 'definiciones', 'num', array[]::text[], 'Primos de Mersenne', 1644),
  ('numero-de-fermat', 'common', 'definiciones', 'num', array[]::text[], 'Número de Fermat', 1640),
  ('maximo-comun-divisor', 'common', 'definiciones', 'num', array[]::text[], 'Máximo común divisor', null),
  ('minimo-comun-multiplo', 'common', 'definiciones', 'num', array[]::text[], 'Mínimo común múltiplo', null),
  ('numeros-de-bernoulli', 'common', 'definiciones', 'num', array[]::text[], 'Números de Bernoulli', null),
  ('numero-de-hardy-ramanujan', 'common', 'definiciones', 'num', array[]::text[], 'Número de Hardy-Ramanujan', 1729),
  ('fraccion', 'common', 'definiciones', 'num', array[]::text[], 'Fracción', null),
  ('porcentaje', 'common', 'definiciones', 'num', array[]::text[], 'Porcentaje', null),
  ('valor-absoluto', 'common', 'definiciones', 'num', array[]::text[], 'Valor absoluto', 1841),
  ('factorial', 'common', 'definiciones', 'com', array[]::text[], 'Factorial', 1808),
  ('permutacion', 'common', 'definiciones', 'com', array[]::text[], 'Permutación', null),
  ('combinacion', 'common', 'definiciones', 'com', array[]::text[], 'Combinación', null),
  ('triangulo-de-pascal', 'common', 'definiciones', 'com', array[]::text[], 'Triángulo de Pascal', null),
  ('arbol', 'common', 'definiciones', 'com', array[]::text[], 'Árbol', 1857),
  ('cuadrado-magico', 'common', 'definiciones', 'com', array[]::text[], 'Cuadrado mágico', null),
  ('cuadrado-latino', 'common', 'definiciones', 'com', array[]::text[], 'Cuadrado latino', 1782),
  ('camino-hamiltoniano', 'common', 'definiciones', 'com', array[]::text[], 'Camino hamiltoniano', 1857),
  ('camino-euleriano', 'common', 'definiciones', 'com', array[]::text[], 'Camino euleriano', 1736),
  ('punto', 'common', 'definiciones', 'geo', array[]::text[], 'Punto', null),
  ('recta', 'common', 'definiciones', 'geo', array[]::text[], 'Recta', null),
  ('angulo', 'common', 'definiciones', 'geo', array[]::text[], 'Ángulo', null),
  ('radian', 'common', 'definiciones', 'geo', array[]::text[], 'Radián', 1714),
  ('circunferencia', 'common', 'definiciones', 'geo', array[]::text[], 'Circunferencia', null),
  ('area-del-circulo', 'common', 'definiciones', 'geo', array[]::text[], 'Área del círculo', null),
  ('elipse', 'common', 'definiciones', 'geo', array[]::text[], 'Elipse', null),
  ('parabola', 'common', 'definiciones', 'geo', array[]::text[], 'Parábola', null),
  ('hiperbola', 'common', 'definiciones', 'geo', array[]::text[], 'Hipérbola', null),
  ('triangulo-equilatero', 'common', 'definiciones', 'geo', array[]::text[], 'Triángulo equilátero', null),
  ('hexagono-regular', 'common', 'definiciones', 'geo', array[]::text[], 'Hexágono regular', null),
  ('solidos-platonicos', 'common', 'definiciones', 'geo', array[]::text[], 'Sólidos platónicos', null),
  ('cubo', 'common', 'definiciones', 'geo', array[]::text[], 'Cubo', null),
  ('esfera', 'common', 'definiciones', 'geo', array[]::text[], 'Esfera', null),
  ('cono', 'common', 'definiciones', 'geo', array[]::text[], 'Cono', null),
  ('cilindro', 'common', 'definiciones', 'geo', array[]::text[], 'Cilindro', null),
  ('piramide', 'common', 'definiciones', 'geo', array[]::text[], 'Pirámide', null),
  ('teselacion', 'common', 'definiciones', 'geo', array[]::text[], 'Teselación', null),
  ('simetria', 'common', 'definiciones', 'geo', array[]::text[], 'Simetría', null),
  ('homotecia', 'common', 'definiciones', 'geo', array[]::text[], 'Homotecia', null),
  ('vector', 'common', 'definiciones', 'geo', array[]::text[], 'Vector', null),
  ('producto-escalar', 'common', 'definiciones', 'geo', array[]::text[], 'Producto escalar', null),
  ('producto-vectorial', 'common', 'definiciones', 'geo', array[]::text[], 'Producto vectorial', null),
  ('coordenadas-cartesianas', 'common', 'definiciones', 'geo', array[]::text[], 'Coordenadas cartesianas', 1637),
  ('coordenadas-polares', 'common', 'definiciones', 'geo', array[]::text[], 'Coordenadas polares', null),
  ('seno', 'common', 'definiciones', 'geo', array[]::text[], 'Seno', null),
  ('coseno', 'common', 'definiciones', 'geo', array[]::text[], 'Coseno', null),
  ('tangente', 'common', 'definiciones', 'geo', array[]::text[], 'Tangente', null),
  ('espiral-de-arquimedes', 'common', 'definiciones', 'geo', array[]::text[], 'Espiral de Arquímedes', null),
  ('espiral-logaritmica', 'common', 'definiciones', 'geo', array[]::text[], 'Espiral logarítmica', 1638),
  ('cicloide', 'common', 'definiciones', 'geo', array[]::text[], 'Cicloide', 1599),
  ('cardioide', 'common', 'definiciones', 'geo', array[]::text[], 'Cardioide', 1741),
  ('catenaria', 'common', 'definiciones', 'geo', array[]::text[], 'Catenaria', 1691),
  ('baricentro', 'common', 'definiciones', 'geo', array[]::text[], 'Baricentro', null),
  ('funcion', 'common', 'definiciones', 'ana', array[]::text[], 'Función', null),
  ('funcion-inyectiva', 'common', 'definiciones', 'ana', array[]::text[], 'Función inyectiva', null),
  ('funcion-sobreyectiva', 'common', 'definiciones', 'ana', array[]::text[], 'Función sobreyectiva', null),
  ('funcion-exponencial', 'common', 'definiciones', 'ana', array[]::text[], 'Función exponencial', 1748),
  ('logaritmo', 'common', 'definiciones', 'ana', array[]::text[], 'Logaritmo', 1614),
  ('sucesion', 'common', 'definiciones', 'ana', array[]::text[], 'Sucesión', null),
  ('progresion-aritmetica', 'common', 'definiciones', 'ana', array[]::text[], 'Progresión aritmética', null),
  ('progresion-geometrica', 'common', 'definiciones', 'ana', array[]::text[], 'Progresión geométrica', null),
  ('asintota', 'common', 'definiciones', 'ana', array[]::text[], 'Asíntota', null),
  ('funcion-convexa', 'common', 'definiciones', 'ana', array[]::text[], 'Función convexa', 1905),
  ('punto-de-inflexion', 'common', 'definiciones', 'ana', array[]::text[], 'Punto de inflexión', null),
  ('funciones-hiperbolicas', 'common', 'definiciones', 'ana', array[]::text[], 'Funciones hiperbólicas', 1757),
  ('polinomio', 'common', 'definiciones', 'alg', array[]::text[], 'Polinomio', null),
  ('ecuacion', 'common', 'definiciones', 'alg', array[]::text[], 'Ecuación', 1557),
  ('matriz', 'common', 'definiciones', 'alg', array[]::text[], 'Matriz', 1850),
  ('matriz-identidad', 'common', 'definiciones', 'alg', array[]::text[], 'Matriz identidad', 1858),
  ('matriz-inversa', 'common', 'definiciones', 'alg', array[]::text[], 'Matriz inversa', 1858),
  ('traza', 'common', 'definiciones', 'alg', array[]::text[], 'Traza', null),
  ('propiedad-conmutativa', 'common', 'definiciones', 'alg', array[]::text[], 'Propiedad conmutativa', 1814),
  ('propiedad-asociativa', 'common', 'definiciones', 'alg', array[]::text[], 'Propiedad asociativa', 1843),
  ('propiedad-distributiva', 'common', 'definiciones', 'alg', array[]::text[], 'Propiedad distributiva', 1814),
  ('discriminante', 'common', 'definiciones', 'alg', array[]::text[], 'Discriminante', 1851),
  ('conjunto', 'common', 'definiciones', 'log', array[]::text[], 'Conjunto', 1874),
  ('conjunto-vacio', 'common', 'definiciones', 'log', array[]::text[], 'Conjunto vacío', 1939),
  ('union-e-interseccion', 'common', 'definiciones', 'log', array[]::text[], 'Unión e intersección', null),
  ('conjunto-potencia', 'common', 'definiciones', 'log', array[]::text[], 'Conjunto potencia', 1891),
  ('producto-cartesiano', 'common', 'definiciones', 'log', array[]::text[], 'Producto cartesiano', null),
  ('diagrama-de-venn', 'common', 'definiciones', 'log', array[]::text[], 'Diagrama de Venn', 1880),
  ('tabla-de-verdad', 'common', 'definiciones', 'log', array[]::text[], 'Tabla de verdad', 1921),
  ('cuantificadores', 'common', 'definiciones', 'log', array[]::text[], 'Cuantificadores', 1879),
  ('reduccion-al-absurdo', 'common', 'definiciones', 'log', array[]::text[], 'Reducción al absurdo', null),
  ('relacion-de-equivalencia', 'common', 'definiciones', 'log', array[]::text[], 'Relación de equivalencia', null),
  ('algebra-de-boole', 'common', 'definiciones', 'log', array[]::text[], 'Álgebra de Boole', 1847),
  ('probabilidad', 'common', 'definiciones', 'pro', array[]::text[], 'Probabilidad', 1654),
  ('esperanza-matematica', 'common', 'definiciones', 'pro', array[]::text[], 'Esperanza matemática', 1657),
  ('varianza', 'common', 'definiciones', 'pro', array[]::text[], 'Varianza', 1918),
  ('desviacion-tipica', 'common', 'definiciones', 'pro', array[]::text[], 'Desviación típica', 1893),
  ('distribucion-binomial', 'common', 'definiciones', 'pro', array[]::text[], 'Distribución binomial', 1713),
  ('distribucion-uniforme', 'common', 'definiciones', 'pro', array[]::text[], 'Distribución uniforme', null),
  ('independencia-de-sucesos', 'common', 'definiciones', 'pro', array[]::text[], 'Independencia de sucesos', 1718),
  ('correlacion', 'common', 'definiciones', 'pro', array[]::text[], 'Correlación', null),
  ('media-mediana-y-moda', 'common', 'definiciones', 'pro', array[]::text[], 'Media, mediana y moda', null),
  ('minimos-cuadrados', 'common', 'definiciones', 'apl', array[]::text[], 'Mínimos cuadrados', 1805),
  ('interpolacion-de-lagrange', 'common', 'definiciones', 'apl', array[]::text[], 'Interpolación de Lagrange', 1779),
  ('eliminacion-de-gauss', 'common', 'definiciones', 'apl', array[]::text[], 'Eliminación de Gauss', null),
  ('metodo-de-biseccion', 'common', 'definiciones', 'apl', array[]::text[], 'Método de bisección', null),
  ('metodo-de-euler-explicito', 'common', 'definiciones', 'apl', array[]::text[], 'Método de Euler explícito', 1768),
  ('sistema-binario', 'common', 'definiciones', 'apl', array[]::text[], 'Sistema binario', 1703),
  ('algoritmo', 'common', 'definiciones', 'apl', array[]::text[], 'Algoritmo', null),
  ('notacion-o-grande', 'common', 'definiciones', 'apl', array[]::text[], 'Notación O grande', 1894),
  ('interes-compuesto', 'common', 'definiciones', 'apl', array[]::text[], 'Interés compuesto', null),
  ('automata-celular', 'common', 'definiciones', 'din', array[]::text[], 'Autómata celular', null),
  ('juego-de-la-vida', 'common', 'definiciones', 'din', array[]::text[], 'Juego de la vida', 1970),
  ('punto-fijo', 'common', 'definiciones', 'din', array[]::text[], 'Punto fijo', null),
  ('pendulo-doble', 'common', 'definiciones', 'din', array[]::text[], 'Péndulo doble', 1738),
  ('supremo', 'common', 'definiciones', 'ana', array[]::text[], 'Supremo', 1817),
  ('infimo', 'common', 'definiciones', 'ana', array[]::text[], 'Ínfimo', null),
  ('maximo-y-minimo', 'common', 'definiciones', 'ana', array[]::text[], 'Máximo y mínimo', null),
  ('convergencia-puntual', 'common', 'definiciones', 'ana', array[]::text[], 'Convergencia puntual', null),
  ('convergencia-absoluta', 'common', 'definiciones', 'ana', array[]::text[], 'Convergencia absoluta', null),
  ('radio-de-convergencia', 'common', 'definiciones', 'ana', array[]::text[], 'Radio de convergencia', 1821),
  ('serie-numerica', 'common', 'definiciones', 'ana', array[]::text[], 'Serie numérica', null),
  ('subsucesion', 'common', 'definiciones', 'ana', array[]::text[], 'Subsucesión', null),
  ('derivada-parcial', 'common', 'definiciones', 'ana', array[]::text[], 'Derivada parcial', null),
  ('derivada-direccional', 'common', 'definiciones', 'ana', array[]::text[], 'Derivada direccional', null),
  ('primitiva', 'common', 'definiciones', 'ana', array[]::text[], 'Primitiva', null),
  ('integral-impropia', 'common', 'definiciones', 'ana', array[]::text[], 'Integral impropia', 1823),
  ('integral-doble', 'common', 'definiciones', 'ana', array[]::text[], 'Integral doble', 1769),
  ('integral-de-linea', 'common', 'definiciones', 'ana', array[]::text[], 'Integral de línea', null),
  ('cambio-de-variable', 'common', 'definiciones', 'ana', array[]::text[], 'Cambio de variable', null),
  ('campo-vectorial', 'common', 'definiciones', 'ana', array[]::text[], 'Campo vectorial', null),
  ('campo-conservativo', 'common', 'definiciones', 'ana', array[]::text[], 'Campo conservativo', null),
  ('punto-critico', 'common', 'definiciones', 'ana', array[]::text[], 'Punto crítico', null),
  ('punto-de-silla', 'common', 'definiciones', 'ana', array[]::text[], 'Punto de silla', null),
  ('funcion-de-dirichlet', 'common', 'definiciones', 'ana', array[]::text[], 'Función de Dirichlet', 1829),
  ('funcion-de-thomae', 'common', 'definiciones', 'ana', array[]::text[], 'Función de Thomae', 1875),
  ('funcion-escalon-de-heaviside', 'common', 'definiciones', 'ana', array[]::text[], 'Función escalón de Heaviside', null),
  ('funcion-periodica', 'common', 'definiciones', 'ana', array[]::text[], 'Función periódica', null),
  ('funcion-par-e-impar', 'common', 'definiciones', 'ana', array[]::text[], 'Función par e impar', 1727),
  ('funcion-biyectiva', 'common', 'definiciones', 'ana', array[]::text[], 'Función biyectiva', null),
  ('funcion-inversa', 'common', 'definiciones', 'ana', array[]::text[], 'Función inversa', null),
  ('composicion-de-funciones', 'common', 'definiciones', 'ana', array[]::text[], 'Composición de funciones', null),
  ('parte-entera', 'common', 'definiciones', 'ana', array[]::text[], 'Parte entera', 1808),
  ('funcion-suave', 'common', 'definiciones', 'ana', array[]::text[], 'Función suave', null),
  ('funcion-error', 'common', 'definiciones', 'ana', array[]::text[], 'Función error', 1871),
  ('conjugado-complejo', 'common', 'definiciones', 'alg', array[]::text[], 'Conjugado complejo', 1821),
  ('modulo-de-un-numero-complejo', 'common', 'definiciones', 'alg', array[]::text[], 'Módulo de un número complejo', 1814),
  ('forma-polar', 'common', 'definiciones', 'alg', array[]::text[], 'Forma polar', null),
  ('raices-de-la-unidad', 'common', 'definiciones', 'alg', array[]::text[], 'Raíces de la unidad', null),
  ('acotacion-del-modulo', 'common', 'definiciones', 'ana', array[]::text[], 'Acotación del módulo', null),
  ('funcion-entera', 'common', 'definiciones', 'ana', array[]::text[], 'Función entera', null),
  ('polo', 'common', 'definiciones', 'ana', array[]::text[], 'Polo', null),
  ('base', 'common', 'definiciones', 'alg', array[]::text[], 'Base', null),
  ('dimension', 'common', 'definiciones', 'alg', array[]::text[], 'Dimensión', null),
  ('subespacio-vectorial', 'common', 'definiciones', 'alg', array[]::text[], 'Subespacio vectorial', null),
  ('independencia-lineal', 'common', 'definiciones', 'alg', array[]::text[], 'Independencia lineal', null),
  ('combinacion-lineal', 'common', 'definiciones', 'alg', array[]::text[], 'Combinación lineal', null),
  ('aplicacion-lineal', 'common', 'definiciones', 'alg', array[]::text[], 'Aplicación lineal', null),
  ('nucleo-de-una-aplicacion-lineal', 'common', 'definiciones', 'alg', array[]::text[], 'Núcleo de una aplicación lineal', null),
  ('rango-de-una-matriz', 'common', 'definiciones', 'alg', array[]::text[], 'Rango de una matriz', 1879),
  ('matriz-de-cambio-de-base', 'common', 'definiciones', 'alg', array[]::text[], 'Matriz de cambio de base', null),
  ('matriz-traspuesta', 'common', 'definiciones', 'alg', array[]::text[], 'Matriz traspuesta', 1858),
  ('matriz-simetrica', 'common', 'definiciones', 'alg', array[]::text[], 'Matriz simétrica', null),
  ('matriz-ortogonal', 'common', 'definiciones', 'alg', array[]::text[], 'Matriz ortogonal', null),
  ('matriz-hermitica', 'common', 'definiciones', 'alg', array[]::text[], 'Matriz hermítica', 1855),
  ('matriz-triangular', 'common', 'definiciones', 'alg', array[]::text[], 'Matriz triangular', null),
  ('matriz-diagonalizable', 'common', 'definiciones', 'alg', array[]::text[], 'Matriz diagonalizable', null),
  ('producto-de-matrices', 'common', 'definiciones', 'alg', array[]::text[], 'Producto de matrices', 1858),
  ('polinomio-caracteristico', 'common', 'definiciones', 'alg', array[]::text[], 'Polinomio característico', null),
  ('polinomio-minimo', 'common', 'definiciones', 'alg', array[]::text[], 'Polinomio mínimo', 1878),
  ('matriz-de-vandermonde', 'common', 'definiciones', 'alg', array[]::text[], 'Matriz de Vandermonde', null),
  ('matriz-nilpotente', 'common', 'definiciones', 'alg', array[]::text[], 'Matriz nilpotente', 1870),
  ('sistema-de-ecuaciones-lineales', 'common', 'definiciones', 'alg', array[]::text[], 'Sistema de ecuaciones lineales', null),
  ('ortogonalidad', 'common', 'definiciones', 'alg', array[]::text[], 'Ortogonalidad', null),
  ('espacio-afin', 'common', 'definiciones', 'geo', array[]::text[], 'Espacio afín', 1748),
  ('espacio-cociente', 'common', 'definiciones', 'alg', array[]::text[], 'Espacio cociente', null),
  ('suma-directa', 'common', 'definiciones', 'alg', array[]::text[], 'Suma directa', null),
  ('subgrupo', 'common', 'definiciones', 'alg', array[]::text[], 'Subgrupo', null),
  ('grupo-abeliano', 'common', 'definiciones', 'alg', array[]::text[], 'Grupo abeliano', null),
  ('grupo-de-klein', 'common', 'definiciones', 'alg', array[]::text[], 'Grupo de Klein', 1884),
  ('orden-de-un-elemento', 'common', 'definiciones', 'alg', array[]::text[], 'Orden de un elemento', null),
  ('clase-lateral', 'common', 'definiciones', 'alg', array[]::text[], 'Clase lateral', null),
  ('centro-de-un-grupo', 'common', 'definiciones', 'alg', array[]::text[], 'Centro de un grupo', null),
  ('conmutador', 'common', 'definiciones', 'alg', array[]::text[], 'Conmutador', null),
  ('isomorfismo', 'common', 'definiciones', 'alg', array[]::text[], 'Isomorfismo', null),
  ('caracteristica-de-un-anillo', 'common', 'definiciones', 'alg', array[]::text[], 'Característica de un anillo', null),
  ('divisor-de-cero', 'common', 'definiciones', 'alg', array[]::text[], 'Divisor de cero', null),
  ('elemento-invertible', 'common', 'definiciones', 'alg', array[]::text[], 'Elemento invertible', null),
  ('anillo-de-polinomios', 'common', 'definiciones', 'alg', array[]::text[], 'Anillo de polinomios', null),
  ('monoide', 'common', 'definiciones', 'alg', array[]::text[], 'Monoide', null),
  ('elemento-neutro', 'common', 'definiciones', 'alg', array[]::text[], 'Elemento neutro', null),
  ('reticulo', 'common', 'definiciones', 'log', array[]::text[], 'Retículo', null),
  ('divisibilidad', 'common', 'definiciones', 'num', array[]::text[], 'Divisibilidad', null),
  ('division-euclidea', 'common', 'definiciones', 'num', array[]::text[], 'División euclídea', null),
  ('numeros-coprimos', 'common', 'definiciones', 'num', array[]::text[], 'Números coprimos', null),
  ('inverso-modular', 'common', 'definiciones', 'num', array[]::text[], 'Inverso modular', 1801),
  ('primos-gemelos', 'common', 'definiciones', 'num', array[]::text[], 'Primos gemelos', null),
  ('primo-de-sophie-germain', 'common', 'definiciones', 'num', array[]::text[], 'Primo de Sophie Germain', null),
  ('ternas-pitagoricas', 'common', 'definiciones', 'num', array[]::text[], 'Ternas pitagóricas', null),
  ('numeros-de-lucas', 'common', 'definiciones', 'num', array[]::text[], 'Números de Lucas', 1878),
  ('numeros-poligonales', 'common', 'definiciones', 'num', array[]::text[], 'Números poligonales', null),
  ('cuadrado-perfecto', 'common', 'definiciones', 'num', array[]::text[], 'Cuadrado perfecto', null),
  ('numero-abundante', 'common', 'definiciones', 'num', array[]::text[], 'Número abundante', null),
  ('numero-capicua', 'common', 'definiciones', 'num', array[]::text[], 'Número capicúa', null),
  ('decimal-periodico', 'common', 'definiciones', 'num', array[]::text[], 'Decimal periódico', null),
  ('0-999', 'common', 'definiciones', 'num', array[]::text[], '0,999…', null),
  ('raiz-cuadrada', 'common', 'definiciones', 'num', array[]::text[], 'Raíz cuadrada', null),
  ('potencia', 'common', 'definiciones', 'num', array[]::text[], 'Potencia', null),
  ('proporcion', 'common', 'definiciones', 'num', array[]::text[], 'Proporción', null),
  ('notacion-cientifica', 'common', 'definiciones', 'num', array[]::text[], 'Notación científica', null),
  ('gugol', 'common', 'definiciones', 'num', array[]::text[], 'Gúgol', null),
  ('infinitesimo', 'common', 'definiciones', 'ana', array[]::text[], 'Infinitésimo', null),
  ('media-aritmetica-geometrica-y-armonica', 'common', 'definiciones', 'num', array[]::text[], 'Media aritmética, geométrica y armónica', null),
  ('triangulo-rectangulo', 'common', 'definiciones', 'geo', array[]::text[], 'Triángulo rectángulo', null),
  ('triangulo-isosceles', 'common', 'definiciones', 'geo', array[]::text[], 'Triángulo isósceles', null),
  ('cuadrado', 'common', 'definiciones', 'geo', array[]::text[], 'Cuadrado', null),
  ('paralelogramo', 'common', 'definiciones', 'geo', array[]::text[], 'Paralelogramo', null),
  ('rombo', 'common', 'definiciones', 'geo', array[]::text[], 'Rombo', null),
  ('trapecio', 'common', 'definiciones', 'geo', array[]::text[], 'Trapecio', null),
  ('poligono-regular', 'common', 'definiciones', 'geo', array[]::text[], 'Polígono regular', null),
  ('pentagono-regular', 'common', 'definiciones', 'geo', array[]::text[], 'Pentágono regular', null),
  ('heptadecagono', 'common', 'definiciones', 'geo', array[]::text[], 'Heptadecágono', 1796),
  ('mediatriz', 'common', 'definiciones', 'geo', array[]::text[], 'Mediatriz', null),
  ('circuncentro', 'common', 'definiciones', 'geo', array[]::text[], 'Circuncentro', null),
  ('incentro', 'common', 'definiciones', 'geo', array[]::text[], 'Incentro', null),
  ('ortocentro', 'common', 'definiciones', 'geo', array[]::text[], 'Ortocentro', null),
  ('semejanza-de-triangulos', 'common', 'definiciones', 'geo', array[]::text[], 'Semejanza de triángulos', null),
  ('rectas-paralelas', 'common', 'definiciones', 'geo', array[]::text[], 'Rectas paralelas', null),
  ('quinto-postulado-de-euclides', 'common', 'definiciones', 'geo', array[]::text[], 'Quinto postulado de Euclides', null),
  ('prisma', 'common', 'definiciones', 'geo', array[]::text[], 'Prisma', null),
  ('tetraedro-regular', 'common', 'definiciones', 'geo', array[]::text[], 'Tetraedro regular', null),
  ('octaedro-regular', 'common', 'definiciones', 'geo', array[]::text[], 'Octaedro regular', null),
  ('dodecaedro-regular', 'common', 'definiciones', 'geo', array[]::text[], 'Dodecaedro regular', null),
  ('icosaedro-regular', 'common', 'definiciones', 'geo', array[]::text[], 'Icosaedro regular', null),
  ('solidos-arquimedianos', 'common', 'definiciones', 'geo', array[]::text[], 'Sólidos arquimedianos', null),
  ('icosaedro-truncado', 'common', 'definiciones', 'geo', array[]::text[], 'Icosaedro truncado', null),
  ('poligono-estrellado', 'common', 'definiciones', 'geo', array[]::text[], 'Polígono estrellado', null),
  ('conica', 'common', 'definiciones', 'geo', array[]::text[], 'Cónica', null),
  ('excentricidad', 'common', 'definiciones', 'geo', array[]::text[], 'Excentricidad', null),
  ('elipsoide', 'common', 'definiciones', 'geo', array[]::text[], 'Elipsoide', null),
  ('paraboloide', 'common', 'definiciones', 'geo', array[]::text[], 'Paraboloide', null),
  ('hiperboloide', 'common', 'definiciones', 'geo', array[]::text[], 'Hiperboloide', 1669),
  ('lemniscata', 'common', 'definiciones', 'geo', array[]::text[], 'Lemniscata', 1694),
  ('astroide', 'common', 'definiciones', 'geo', array[]::text[], 'Astroide', null),
  ('curva-de-agnesi', 'common', 'definiciones', 'geo', array[]::text[], 'Curva de Agnesi', 1748),
  ('folium-de-descartes', 'common', 'definiciones', 'geo', array[]::text[], 'Folium de Descartes', 1638),
  ('clotoide', 'common', 'definiciones', 'geo', array[]::text[], 'Clotoide', 1744),
  ('tractriz', 'common', 'definiciones', 'geo', array[]::text[], 'Tractriz', 1692),
  ('helice', 'common', 'definiciones', 'geo', array[]::text[], 'Hélice', null),
  ('longitud-de-arco', 'common', 'definiciones', 'geo', array[]::text[], 'Longitud de arco', null),
  ('circunferencia-osculatriz', 'common', 'definiciones', 'geo', array[]::text[], 'Circunferencia osculatriz', 1686),
  ('evoluta', 'common', 'definiciones', 'geo', array[]::text[], 'Evoluta', 1673),
  ('isometria', 'common', 'definiciones', 'geo', array[]::text[], 'Isometría', null),
  ('rotacion', 'common', 'definiciones', 'geo', array[]::text[], 'Rotación', null),
  ('reflexion', 'common', 'definiciones', 'geo', array[]::text[], 'Reflexión', null),
  ('conjunto-convexo', 'common', 'definiciones', 'geo', array[]::text[], 'Conjunto convexo', null),
  ('envolvente-convexa', 'common', 'definiciones', 'geo', array[]::text[], 'Envolvente convexa', null),
  ('triangulo-de-reuleaux', 'common', 'definiciones', 'geo', array[]::text[], 'Triángulo de Reuleaux', 1876),
  ('coordenadas-esfericas', 'common', 'definiciones', 'geo', array[]::text[], 'Coordenadas esféricas', null),
  ('coordenadas-homogeneas', 'common', 'definiciones', 'geo', array[]::text[], 'Coordenadas homogéneas', 1827),
  ('coordenadas-baricentricas', 'common', 'definiciones', 'geo', array[]::text[], 'Coordenadas baricéntricas', 1827),
  ('loxodromica', 'common', 'definiciones', 'geo', array[]::text[], 'Loxodrómica', 1537),
  ('proyeccion-de-mercator', 'common', 'definiciones', 'geo', array[]::text[], 'Proyección de Mercator', 1569),
  ('conexion', 'common', 'definiciones', 'top', array[]::text[], 'Conexión', null),
  ('conexion-por-caminos', 'common', 'definiciones', 'top', array[]::text[], 'Conexión por caminos', null),
  ('conjunto-abierto', 'common', 'definiciones', 'top', array[]::text[], 'Conjunto abierto', null),
  ('conjunto-cerrado', 'common', 'definiciones', 'top', array[]::text[], 'Conjunto cerrado', 1884),
  ('frontera', 'common', 'definiciones', 'top', array[]::text[], 'Frontera', null),
  ('punto-de-acumulacion', 'common', 'definiciones', 'top', array[]::text[], 'Punto de acumulación', 1872),
  ('topologia-discreta', 'common', 'definiciones', 'top', array[]::text[], 'Topología discreta', null),
  ('simplice', 'common', 'definiciones', 'top', array[]::text[], 'Símplice', 1902),
  ('espacio-contractil', 'common', 'definiciones', 'top', array[]::text[], 'Espacio contráctil', null),
  ('nudo-trebol', 'common', 'definiciones', 'top', array[]::text[], 'Nudo trébol', 1847),
  ('enlace-de-hopf', 'common', 'definiciones', 'top', array[]::text[], 'Enlace de Hopf', null),
  ('bola-y-esfera', 'common', 'definiciones', 'top', array[]::text[], 'Bola y esfera', null),
  ('grafo-completo', 'common', 'definiciones', 'com', array[]::text[], 'Grafo completo', null),
  ('grafo-bipartito', 'common', 'definiciones', 'com', array[]::text[], 'Grafo bipartito', 1916),
  ('grafo-dirigido', 'common', 'definiciones', 'com', array[]::text[], 'Grafo dirigido', null),
  ('matriz-de-adyacencia', 'common', 'definiciones', 'com', array[]::text[], 'Matriz de adyacencia', null),
  ('arbol-generador', 'common', 'definiciones', 'com', array[]::text[], 'Árbol generador', 1926),
  ('grafo-dual', 'common', 'definiciones', 'com', array[]::text[], 'Grafo dual', null),
  ('numero-de-erdos', 'common', 'definiciones', 'com', array[]::text[], 'Número de Erdős', 1969),
  ('desarreglo', 'common', 'definiciones', 'com', array[]::text[], 'Desarreglo', 1708),
  ('coeficiente-multinomial', 'common', 'definiciones', 'com', array[]::text[], 'Coeficiente multinomial', 1695),
  ('combinaciones-con-repeticion', 'common', 'definiciones', 'com', array[]::text[], 'Combinaciones con repetición', null),
  ('torres-de-hanoi', 'common', 'definiciones', 'com', array[]::text[], 'Torres de Hanói', 1883),
  ('relacion-de-recurrencia', 'common', 'definiciones', 'com', array[]::text[], 'Relación de recurrencia', null),
  ('poliomino', 'common', 'definiciones', 'com', array[]::text[], 'Poliominó', 1953),
  ('problema-de-las-ocho-reinas', 'common', 'definiciones', 'com', array[]::text[], 'Problema de las ocho reinas', 1848),
  ('recorrido-del-caballo', 'common', 'definiciones', 'com', array[]::text[], 'Recorrido del caballo', null),
  ('cubo-de-rubik', 'common', 'definiciones', 'com', array[]::text[], 'Cubo de Rubik', 1974),
  ('sudoku', 'common', 'definiciones', 'com', array[]::text[], 'Sudoku', 1979),
  ('distancia-de-hamming', 'common', 'definiciones', 'com', array[]::text[], 'Distancia de Hamming', 1950),
  ('espacio-muestral', 'common', 'definiciones', 'pro', array[]::text[], 'Espacio muestral', 1931),
  ('variable-aleatoria', 'common', 'definiciones', 'pro', array[]::text[], 'Variable aleatoria', null),
  ('funcion-de-distribucion', 'common', 'definiciones', 'pro', array[]::text[], 'Función de distribución', null),
  ('funcion-de-densidad', 'common', 'definiciones', 'pro', array[]::text[], 'Función de densidad', null),
  ('probabilidad-condicionada', 'common', 'definiciones', 'pro', array[]::text[], 'Probabilidad condicionada', null),
  ('covarianza', 'common', 'definiciones', 'pro', array[]::text[], 'Covarianza', null),
  ('distribucion-de-bernoulli', 'common', 'definiciones', 'pro', array[]::text[], 'Distribución de Bernoulli', 1713),
  ('distribucion-geometrica', 'common', 'definiciones', 'pro', array[]::text[], 'Distribución geométrica', null),
  ('distribucion-exponencial', 'common', 'definiciones', 'pro', array[]::text[], 'Distribución exponencial', null),
  ('distribucion-hipergeometrica', 'common', 'definiciones', 'pro', array[]::text[], 'Distribución hipergeométrica', 1711),
  ('distribucion-gamma', 'common', 'definiciones', 'pro', array[]::text[], 'Distribución gamma', null),
  ('distribucion-beta', 'common', 'definiciones', 'pro', array[]::text[], 'Distribución beta', 1763),
  ('estimador-insesgado', 'common', 'definiciones', 'pro', array[]::text[], 'Estimador insesgado', null),
  ('cuasivarianza-muestral', 'common', 'definiciones', 'pro', array[]::text[], 'Cuasivarianza muestral', null),
  ('errores-de-tipo-i-y-ii', 'common', 'definiciones', 'pro', array[]::text[], 'Errores de tipo I y II', 1928),
  ('cuartiles', 'common', 'definiciones', 'pro', array[]::text[], 'Cuartiles', 1882),
  ('histograma', 'common', 'definiciones', 'pro', array[]::text[], 'Histograma', 1895),
  ('tipificacion', 'common', 'definiciones', 'pro', array[]::text[], 'Tipificación', null),
  ('ruina-del-jugador', 'common', 'definiciones', 'pro', array[]::text[], 'Ruina del jugador', 1657),
  ('subconjunto', 'common', 'definiciones', 'log', array[]::text[], 'Subconjunto', null),
  ('complementario', 'common', 'definiciones', 'log', array[]::text[], 'Complementario', null),
  ('implicacion', 'common', 'definiciones', 'log', array[]::text[], 'Implicación', null),
  ('contrarreciproco', 'common', 'definiciones', 'log', array[]::text[], 'Contrarrecíproco', null),
  ('tautologia', 'common', 'definiciones', 'log', array[]::text[], 'Tautología', 1921),
  ('axioma', 'common', 'definiciones', 'log', array[]::text[], 'Axioma', null),
  ('demostracion', 'common', 'definiciones', 'log', array[]::text[], 'Demostración', null),
  ('contraejemplo', 'common', 'definiciones', 'log', array[]::text[], 'Contraejemplo', null),
  ('relacion-de-orden', 'common', 'definiciones', 'log', array[]::text[], 'Relación de orden', null),
  ('conjunto-cociente', 'common', 'definiciones', 'log', array[]::text[], 'Conjunto cociente', null),
  ('particion-de-un-conjunto', 'common', 'definiciones', 'log', array[]::text[], 'Partición de un conjunto', null),
  ('aleph-cero', 'common', 'definiciones', 'log', array[]::text[], 'Aleph cero', 1895),
  ('problema-de-valor-inicial', 'common', 'definiciones', 'ana', array[]::text[], 'Problema de valor inicial', null),
  ('ecuacion-de-variables-separables', 'common', 'definiciones', 'ana', array[]::text[], 'Ecuación de variables separables', 1694),
  ('factor-integrante', 'common', 'definiciones', 'ana', array[]::text[], 'Factor integrante', null),
  ('wronskiano', 'common', 'definiciones', 'ana', array[]::text[], 'Wronskiano', 1812),
  ('problema-de-contorno', 'common', 'definiciones', 'ana', array[]::text[], 'Problema de contorno', null),
  ('oscilador-armonico', 'common', 'definiciones', 'din', array[]::text[], 'Oscilador armónico', 1678),
  ('pendulo-simple', 'common', 'definiciones', 'din', array[]::text[], 'Péndulo simple', null),
  ('curva-logistica', 'common', 'definiciones', 'din', array[]::text[], 'Curva logística', 1838),
  ('orbita', 'common', 'definiciones', 'din', array[]::text[], 'Órbita', null),
  ('atractor', 'common', 'definiciones', 'din', array[]::text[], 'Atractor', null),
  ('efecto-mariposa', 'common', 'definiciones', 'din', array[]::text[], 'Efecto mariposa', 1972),
  ('regla-del-trapecio', 'common', 'definiciones', 'apl', array[]::text[], 'Regla del trapecio', null),
  ('metodo-de-la-secante', 'common', 'definiciones', 'apl', array[]::text[], 'Método de la secante', null),
  ('iteracion-de-punto-fijo', 'common', 'definiciones', 'apl', array[]::text[], 'Iteración de punto fijo', null),
  ('metodo-de-jacobi', 'common', 'definiciones', 'apl', array[]::text[], 'Método de Jacobi', 1845),
  ('metodo-de-las-potencias', 'common', 'definiciones', 'apl', array[]::text[], 'Método de las potencias', 1929),
  ('error-absoluto-y-relativo', 'common', 'definiciones', 'apl', array[]::text[], 'Error absoluto y relativo', null),
  ('analisis-dimensional', 'common', 'definiciones', 'apl', array[]::text[], 'Análisis dimensional', 1822),
  ('funcion-hash', 'common', 'definiciones', 'apl', array[]::text[], 'Función hash', 1953),
  ('cuboide-de-euler-perfecto', 'common', 'conjeturas', 'num', array[]::text[], 'Cuboide de Euler perfecto', null),
  ('problema-de-los-numeros-de-lychrel', 'common', 'conjeturas', 'num', array[]::text[], 'Problema de los números de Lychrel', null),
  ('paradoja-del-nino-o-la-nina', 'common', 'paradojas', 'pro', array[]::text[], 'Paradoja del niño o la niña', 1959),
  ('falacia-del-jugador', 'common', 'paradojas', 'pro', array[]::text[], 'Falacia del jugador', 1814),
  ('paradoja-de-la-amistad', 'common', 'paradojas', 'com', array[]::text[], 'Paradoja de la amistad', 1991),
  ('paradoja-de-lindley', 'common', 'paradojas', 'pro', array[]::text[], 'Paradoja de Lindley', 1957),
  ('paradoja-del-cocodrilo', 'common', 'paradojas', 'log', array[]::text[], 'Paradoja del cocodrilo', null),
  ('paradoja-del-abogado', 'common', 'paradojas', 'log', array[]::text[], 'Paradoja del abogado', null),
  ('paradoja-del-prefacio', 'common', 'paradojas', 'log', array[]::text[], 'Paradoja del prefacio', 1965),
  ('paradoja-de-la-loteria', 'common', 'paradojas', 'pro', array[]::text[], 'Paradoja de la lotería', 1961),
  ('fenomeno-de-will-rogers', 'common', 'paradojas', 'pro', array[]::text[], 'Fenómeno de Will Rogers', null),
  ('paradoja-de-la-inspeccion', 'common', 'paradojas', 'pro', array[]::text[], 'Paradoja de la inspección', 1966),
  ('paradoja-de-hausdorff', 'common', 'paradojas', 'geo', array[]::text[], 'Paradoja de Hausdorff', 1914),
  ('paradoja-de-pasadena', 'common', 'paradojas', 'pro', array[]::text[], 'Paradoja de Pasadena', 2004),
  ('tarea-de-seleccion-de-wason', 'common', 'paradojas', 'log', array[]::text[], 'Tarea de selección de Wason', 1966),
  ('caja-de-bertrand', 'common', 'paradojas', 'pro', array[]::text[], 'Caja de Bertrand', 1889),
  ('paradoja-de-la-tarjeta-de-jourdain', 'common', 'paradojas', 'log', array[]::text[], 'Paradoja de la tarjeta de Jourdain', 1913),
  ('paradoja-de-tristram-shandy', 'common', 'paradojas', 'log', array[]::text[], 'Paradoja de Tristram Shandy', 1903),
  ('problema-de-tammes', 'common', 'acertijos', 'geo', array[]::text[], 'Problema de Tammes', 1930),
  ('problema-de-znam', 'common', 'acertijos', 'num', array[]::text[], 'Problema de Znám', 1972),
  ('problema-de-los-cuatro-cuatros', 'common', 'acertijos', 'num', array[]::text[], 'Problema de los cuatro cuatros', 1881),
  ('problema-de-lucas', 'common', 'acertijos', 'com', array[]::text[], 'Problema de Lucas', 1891),
  ('problema-de-la-cabra-que-pasta', 'common', 'acertijos', 'geo', array[]::text[], 'Problema de la cabra que pasta', 1748),
  ('problema-de-langford', 'common', 'acertijos', 'com', array[]::text[], 'Problema de Langford', 1958),
  ('problema-de-langley', 'common', 'acertijos', 'geo', array[]::text[], 'Problema de Langley', 1922),
  ('problema-de-las-cerillas-de-banach', 'common', 'acertijos', 'pro', array[]::text[], 'Problema de las cerillas de Banach', 1952),
  ('siete-barajadas', 'common', 'acertijos', 'pro', array[]::text[], 'Siete barajadas', 1992),
  ('barajado-perfecto', 'common', 'acertijos', 'com', array[]::text[], 'Barajado perfecto', null),
  ('problema-del-lobo-la-cabra-y-la-col', 'common', 'acertijos', 'log', array[]::text[], 'Problema del lobo, la cabra y la col', null),
  ('problema-de-los-misioneros-y-canibales', 'common', 'acertijos', 'log', array[]::text[], 'Problema de los misioneros y caníbales', null),
  ('problema-del-puente-y-la-linterna', 'common', 'acertijos', 'com', array[]::text[], 'Problema del puente y la linterna', 1981),
  ('problema-de-las-jarras-de-agua', 'common', 'acertijos', 'num', array[]::text[], 'Problema de las jarras de agua', null),
  ('problema-de-los-sombreros', 'common', 'acertijos', 'log', array[]::text[], 'Problema de los sombreros', null),
  ('problema-de-los-piratas', 'common', 'acertijos', 'apl', array[]::text[], 'Problema de los piratas', 1998),
  ('problema-de-los-tres-prisioneros', 'common', 'acertijos', 'pro', array[]::text[], 'Problema de los tres prisioneros', 1959),
  ('granos-de-trigo-en-el-tablero', 'common', 'acertijos', 'num', array[]::text[], 'Granos de trigo en el tablero', null),
  ('cuerda-alrededor-de-la-tierra', 'common', 'acertijos', 'geo', array[]::text[], 'Cuerda alrededor de la Tierra', 1702),
  ('cuadrado-magico-de-durero', 'common', 'acertijos', 'num', array[]::text[], 'Cuadrado mágico de Durero', 1514),
  ('cuadrado-magico-de-la-sagrada-familia', 'common', 'acertijos', 'num', array[]::text[], 'Cuadrado mágico de la Sagrada Familia', 1987),
  ('tangram', 'common', 'acertijos', 'geo', array[]::text[], 'Tangram', null),
  ('problema-de-la-mosca-y-los-trenes', 'common', 'acertijos', 'ana', array[]::text[], 'Problema de la mosca y los trenes', null),
  ('magma', 'common', 'software', 'alg', array[]::text[], 'Magma', 1993),
  ('macaulay2', 'common', 'software', 'alg', array[]::text[], 'Macaulay2', 1993),
  ('maxima', 'common', 'software', 'apl', array[]::text[], 'Maxima', 1982),
  ('octave', 'common', 'software', 'apl', array[]::text[], 'Octave', 1988),
  ('julia', 'common', 'software', 'apl', array[]::text[], 'Julia', 2012),
  ('sympy', 'common', 'software', 'alg', array[]::text[], 'SymPy', 2006),
  ('jupyter', 'common', 'software', 'apl', array[]::text[], 'Jupyter', 2014),
  ('derive', 'common', 'software', 'apl', array[]::text[], 'Derive', 1988),
  ('cabri-geometre', 'common', 'software', 'geo', array[]::text[], 'Cabri Géomètre', 1988),
  ('scratch', 'common', 'software', 'log', array[]::text[], 'Scratch', 2007),
  ('excel', 'common', 'software', 'apl', array[]::text[], 'Excel', 1985),
  ('manim', 'common', 'software', 'ana', array[]::text[], 'Manim', 2015),
  ('katex', 'common', 'software', 'apl', array[]::text[], 'KaTeX', 2014),
  ('mathjax', 'common', 'software', 'apl', array[]::text[], 'MathJax', 2009),
  ('overleaf', 'common', 'software', 'apl', array[]::text[], 'Overleaf', 2012),
  ('tikz', 'common', 'software', 'geo', array[]::text[], 'TikZ', 2005),
  ('lmfdb', 'common', 'software', 'num', array[]::text[], 'LMFDB', 2016),
  ('project-euler', 'common', 'software', 'num', array[]::text[], 'Project Euler', 2001),
  ('art-of-problem-solving', 'common', 'software', 'com', array[]::text[], 'Art of Problem Solving', 1993),
  ('mactutor', 'common', 'software', 'apl', array[]::text[], 'MacTutor', 1994),
  ('mathematics-genealogy-project', 'common', 'software', 'apl', array[]::text[], 'Mathematics Genealogy Project', 1996),
  ('zbmath', 'common', 'software', 'apl', array[]::text[], 'zbMATH', 1931),
  ('primegrid', 'common', 'software', 'num', array[]::text[], 'PrimeGrid', 2005),
  ('alphazero', 'common', 'software', 'com', array[]::text[], 'AlphaZero', 2017),
  ('stockfish', 'common', 'software', 'com', array[]::text[], 'Stockfish', 2008),
  ('compas', 'common', 'instrumentos', 'geo', array[]::text[], 'Compás', null),
  ('calculadora-hp-35', 'common', 'instrumentos', 'apl', array[]::text[], 'Calculadora HP-35', 1972),
  ('calculadora-grafica', 'common', 'instrumentos', 'ana', array[]::text[], 'Calculadora gráfica', 1985),
  ('bastones-de-genaille-lucas', 'common', 'instrumentos', 'num', array[]::text[], 'Bastones de Genaille-Lucas', 1891),
  ('introduccion-a-la-teoria-de-numeros-de-hardy-y-wright', 'common', 'libros', 'num', array[]::text[], 'Introducción a la teoría de números de Hardy y Wright', 1938),
  ('curso-de-matematica-pura', 'common', 'libros', 'ana', array[]::text[], 'Curso de matemática pura', 1908),
  ('caos-la-creacion-de-una-ciencia', 'common', 'libros', 'din', array[]::text[], 'Caos: la creación de una ciencia', 1987),
  ('el-enigma-de-fermat', 'common', 'libros', 'num', array[]::text[], 'El enigma de Fermat', 1997),
  ('los-codigos-secretos', 'common', 'libros', 'com', array[]::text[], 'Los códigos secretos', 1999),
  ('la-musica-de-los-numeros-primos', 'common', 'libros', 'num', array[]::text[], 'La música de los números primos', 2003),
  ('el-hombre-que-solo-amaba-los-numeros', 'common', 'libros', 'com', array[]::text[], 'El hombre que solo amaba los números', 1998),
  ('una-mente-maravillosa', 'common', 'libros', 'apl', array[]::text[], 'Una mente maravillosa', 1998),
  ('el-hombre-que-conocia-el-infinito', 'common', 'libros', 'num', array[]::text[], 'El hombre que conocía el infinito', 1991),
  ('logicomix', 'common', 'libros', 'log', array[]::text[], 'Logicomix', 2009),
  ('humble-pi', 'common', 'libros', 'apl', array[]::text[], 'Humble Pi', 2019),
  ('uno-dos-tres-infinito', 'common', 'libros', 'num', array[]::text[], 'Uno, dos, tres... infinito', 1947),
  ('el-tio-petros-y-la-conjetura-de-goldbach', 'common', 'libros', 'num', array[]::text[], 'El tío Petros y la conjetura de Goldbach', 1992),
  ('la-soledad-de-los-numeros-primos', 'common', 'libros', 'num', array[]::text[], 'La soledad de los números primos', 2008),
  ('el-curioso-incidente-del-perro-a-medianoche', 'common', 'libros', 'num', array[]::text[], 'El curioso incidente del perro a medianoche', 2003),
  ('la-formula-preferida-del-profesor', 'common', 'libros', 'num', array[]::text[], 'La fórmula preferida del profesor', 2003),
  ('el-teorema-del-loro', 'common', 'libros', 'num', array[]::text[], 'El teorema del loro', 1998),
  ('crimenes-imperceptibles', 'common', 'libros', 'log', array[]::text[], 'Crímenes imperceptibles', 2003),
  ('arcadia', 'common', 'libros', 'din', array[]::text[], 'Arcadia', 1993),
  ('mathematical-recreations-and-essays', 'common', 'libros', 'com', array[]::text[], 'Mathematical Recreations and Essays', 1892),
  ('the-canterbury-puzzles', 'common', 'libros', 'com', array[]::text[], 'The Canterbury Puzzles', 1907),
  ('cyclopedia-of-puzzles', 'common', 'libros', 'com', array[]::text[], 'Cyclopedia of Puzzles', 1914),
  ('winning-ways-for-your-mathematical-plays', 'common', 'libros', 'com', array[]::text[], 'Winning Ways for Your Mathematical Plays', 1982),
  ('on-numbers-and-games', 'common', 'libros', 'log', array[]::text[], 'On Numbers and Games', 1976),
  ('indra-s-pearls', 'common', 'libros', 'geo', array[]::text[], 'Indra''s Pearls', 2002),
  ('juegos-matematicos-de-martin-gardner', 'common', 'libros', 'com', array[]::text[], 'Juegos matemáticos de Martin Gardner', 1956),
  ('euclides-y-sus-rivales-modernos', 'common', 'libros', 'geo', array[]::text[], 'Euclides y sus rivales modernos', 1879),
  ('gravitation', 'common', 'libros', 'geo', array[]::text[], 'Gravitation', 1973),
  ('structure-and-interpretation-of-computer-programs', 'common', 'libros', 'log', array[]::text[], 'Structure and Interpretation of Computer Programs', 1985)
on conflict (id) do update set rareza = excluded.rareza, tipo = excluded.tipo, campo = excluded.campo,
  grupos = excluded.grupos, nombre = excluded.nombre, anio = excluded.anio, activa = true;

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
  ('m-all', 12, 'Saca todas las cartas de la colección', 'unique', 2391, 20, false),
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
  ('c-anem', 33, 'Toda la ANEM', 'tipo:anem', 126, 10, false),
  ('c-g-jda-2026', 34, 'Toda la Junta Directiva de la ANEM 2026-27', 'grupo:jda-2026', 14, 4, false),
  ('c-g-jda-2025', 35, 'Toda la Junta Directiva de la ANEM 2025-26', 'grupo:jda-2025', 16, 4, false),
  ('c-g-comite-enem', 36, 'Todo el Comité Organizador del ENEM València 2027', 'grupo:comite-enem', 10, 2, false),
  ('c-g-comite-liga', 37, 'Todo el Comité de la Liga Matemática', 'grupo:comite-liga', 8, 2, false),
  ('c-g-socias', 38, 'Todas las universidades socias de la ANEM', 'grupo:socias', 29, 4, false),
  ('c-g-equipos', 39, 'Todos los equipos de la IV Liga Matemática', 'grupo:equipos', 27, 4, false),
  ('c-g-enem', 40, 'Todos los ENEM, del I al XXVIII', 'grupo:enem', 28, 4, false),
  ('c-geo', 41, 'Toda la geometría', 'campo:geo', 394, 15, false),
  ('c-ana', 42, 'Todo el análisis', 'campo:ana', 359, 15, false),
  ('c-alg', 43, 'Toda el álgebra', 'campo:alg', 254, 15, false),
  ('c-num', 44, 'Toda la teoría de números', 'campo:num', 312, 15, false),
  ('c-top', 45, 'Toda la topología', 'campo:top', 138, 10, false),
  ('c-com', 46, 'Toda la combinatoria', 'campo:com', 166, 10, false),
  ('c-pro', 47, 'Toda la probabilidad', 'campo:pro', 161, 10, false),
  ('c-log', 48, 'Toda la lógica y los conjuntos', 'campo:log', 207, 10, false),
  ('c-din', 49, 'Todos los sistemas dinámicos', 'campo:din', 89, 6, false),
  ('c-apl', 50, 'Toda la matemática aplicada', 'campo:apl', 185, 10, false);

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
          -- Grupos de la ANEM: una carta puede estar en varios.
          when m.clave like 'grupo:%' then
            (select count(*) from juego.owned o join juego.cartas c on c.id = o.carta and c.activa
             where o.jugador = p.id and split_part(m.clave, ':', 2) = any(c.grupos))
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
declare v_da bigint := juego.valor(p_da); v_pide bigint := juego.valor(p_pide); v juego.jugadores; v_ultimo bigint;
begin
  -- Con la misma persona, un intercambio cada 3 días.
  select max(t.cerrado) into v_ultimo from juego.trades t
    where t.status = 'accepted' and ((t.src, t.dst) = (p_a, p_b) or (t.src, t.dst) = (p_b, p_a));
  if v_ultimo > p_ahora - 259200 then
    perform juego.fallo(409, 'Con la misma persona solo se puede intercambiar una vez cada 3 días. Podréis volver a hacerlo dentro de '
      || ceil((v_ultimo + 259200 - p_ahora) / 3600.0)::int || ' horas.');
  end if;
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

-- ---------------------------------------------------------------- minijuegos
--
-- El servidor elige cada pregunta, guarda la respuesta y mide el tiempo: el navegador solo
-- manda lo que ha hecho el jugador. Cambiar el código o las peticiones no da puntos ni sobres.
-- Cada premio se gana como mucho una vez al día.

-- Da los sobres de un minijuego y apunta cuántas veces se han ganado hoy. Devuelve los sobres dados.
create or replace function juego.da_premio(p_jugador uuid, p_clave text, p_premio int, p_ahora bigint) returns int
language plpgsql set search_path = '' as $$
declare v_packs int; v_tick bigint;
begin
  perform juego.suma(p_jugador, p_ahora, p_clave);
  select a.packs, a.tick into v_packs, v_tick
    from juego.jugadores j, juego.acumula(j.packs, j.tick, p_ahora) a where j.id = p_jugador;
  update juego.jugadores set packs = v_packs + p_premio, tick = v_tick where id = p_jugador;
  return p_premio;
end $$;

drop function if exists juego.premia(uuid, text, int, bigint);

-- Mejor marca de un juego (se guarda con el día 0) y la actualiza si p_n es mayor.
create or replace function juego.marca(p_jugador uuid, p_clave text, p_n int default 0) returns int
language sql set search_path = '' as $$
  insert into juego.progreso as g values (p_jugador, 0, p_clave, greatest(p_n, 0))
  on conflict (jugador, dia, clave) do update set n = greatest(g.n, excluded.n) returning n
$$;

-- Una carta al azar con año, separada 3 años o más de los de p_anios.
-- p_rarezas: solo de esas rarezas (null, de cualquiera).
drop function if exists juego.carta_con_anio(int[]);
create or replace function juego.carta_con_anio(p_anios int[], p_rarezas text[] default null) returns juego.cartas
language sql volatile set search_path = '' as $$
  select c.* from juego.cartas c where c.activa and c.anio is not null and c.rareza <> 'ultralegendary'
    and (p_rarezas is null or c.rareza = any (p_rarezas))
    and not exists (select 1 from unnest(p_anios) a where abs(a - c.anio) < 3)
  order by juego.azar() limit 1
$$;

create or replace function juego.partida(p_jugador uuid, p_juego text) returns juego.partidas
language sql set search_path = '' as $$
  select * from juego.partidas where jugador = p_jugador and juego = p_juego for update
$$;

create or replace function juego.guarda_partida(p_jugador uuid, p_juego text, p_datos jsonb, p_ahora bigint) returns void
language sql set search_path = '' as $$
  insert into juego.partidas values (p_jugador, p_juego, p_datos, p_ahora)
  on conflict (jugador, juego) do update set datos = excluded.datos, empezada = excluded.empezada
$$;

-- Cronología: ordenar 4 cartas de la más antigua a la más moderna en 40 s.
-- Una ronda nueva sigue la racha solo si la anterior se acertó; si se deja a medias, la racha vuelve a 0.
create or replace function public.gm_chrono_round() returns jsonb language plpgsql security definer set search_path = '' as $$
declare v juego.jugadores := juego.yo(true); v_ahora bigint := juego.ahora(); v_p juego.partidas := juego.partida(v.id, 'crono');
  v_racha int := 0; v_ids text[] := '{}'; v_anios int[] := '{}'; v_c juego.cartas;
begin
  if (v_p.datos->>'espera')::boolean then v_racha := (v_p.datos->>'racha')::int; end if;
  for i in 1..4 loop
    v_c := juego.carta_con_anio(v_anios, array['ultrarare', 'epic', 'mythic', 'legendary']);
    v_ids := v_ids || v_c.id;
    v_anios := v_anios || v_c.anio;
  end loop;
  perform juego.guarda_partida(v.id, 'crono', jsonb_build_object('cartas', v_ids, 'racha', v_racha), v_ahora);
  return jsonb_build_object('cards', to_jsonb(v_ids), 'streak', v_racha, 'seconds', 40);
end $$;

-- p_order: la lista de cartas de la ronda, de la más antigua a la más moderna.
create or replace function public.gm_chrono_answer(p_order jsonb) returns jsonb language plpgsql security definer set search_path = '' as $$
declare v juego.jugadores := juego.yo(true); v_ahora bigint := juego.ahora(); v_p juego.partidas := juego.partida(v.id, 'crono');
  v_orden text[]; v_bien text[]; v_anios jsonb; v_tarde boolean; v_ok boolean; v_racha int; v_premio int := 0;
begin
  if v_p.jugador is null or (v_p.datos->>'espera')::boolean then perform juego.fallo(409, 'Empieza una ronda primero.'); end if;
  select array_agg(c.id order by c.anio), jsonb_object_agg(c.id, c.anio) into v_bien, v_anios
    from juego.cartas c where c.id in (select jsonb_array_elements_text(v_p.datos->'cartas'));
  if jsonb_typeof(p_order) is distinct from 'array' or jsonb_array_length(p_order) > 10
     or exists (select 1 from jsonb_array_elements(p_order) e where jsonb_typeof(e) <> 'string') then
    perform juego.fallo(400, 'Ordena todas las cartas de la ronda.');
  end if;
  v_orden := array(select e from jsonb_array_elements_text(p_order) with ordinality t(e, k) order by k);
  if cardinality(v_orden) <> cardinality(v_bien) or not (v_orden @> v_bien) then
    perform juego.fallo(400, 'Ordena todas las cartas de la ronda.');
  end if;
  v_tarde := v_ahora - v_p.empezada > 40 + 2;
  v_ok := not v_tarde and v_orden = v_bien;
  v_racha := (v_p.datos->>'racha')::int + v_ok::int;
  -- Sin límite: cada 2 rondas seguidas, sus sobres.
  if v_ok and v_racha % 2 = 0 then v_premio := juego.da_premio(v.id, 'premio:crono', 2, v_ahora); end if;
  if v_ok then
    perform juego.guarda_partida(v.id, 'crono', jsonb_build_object('racha', v_racha, 'espera', true), v_ahora);
  else
    delete from juego.partidas where jugador = v.id and juego = 'crono';
  end if;
  return jsonb_build_object('ok', v_ok, 'late', v_tarde, 'order', to_jsonb(v_bien), 'years', v_anios, 'streak', v_racha,
    'best', juego.marca(v.id, 'marca:crono', v_racha), 'reward', v_premio);
end $$;

-- Más alto o más bajo: ¿la carta nueva es más antigua o más moderna que la que ya se ve?
create or replace function public.gm_hilo_round() returns jsonb language plpgsql security definer set search_path = '' as $$
declare v juego.jugadores := juego.yo(true); v_ahora bigint := juego.ahora(); v_p juego.partidas := juego.partida(v.id, 'hilo');
  v_racha int := 0; v_a juego.cartas; v_b juego.cartas;
begin
  if (v_p.datos->>'espera')::boolean then
    v_racha := (v_p.datos->>'racha')::int;
    select * into v_a from juego.cartas where id = v_p.datos->>'a';
  end if;
  if v_a.id is null or v_a.anio is null then v_a := juego.carta_con_anio('{}'); v_racha := 0; end if;
  v_b := juego.carta_con_anio(array[v_a.anio]);
  perform juego.guarda_partida(v.id, 'hilo', jsonb_build_object('a', v_a.id, 'b', v_b.id, 'racha', v_racha), v_ahora);
  return jsonb_build_object('a', v_a.id, 'year', v_a.anio, 'b', v_b.id, 'streak', v_racha, 'seconds', 12);
end $$;

create or replace function public.gm_hilo_answer(p_newer boolean) returns jsonb language plpgsql security definer set search_path = '' as $$
declare v juego.jugadores := juego.yo(true); v_ahora bigint := juego.ahora(); v_p juego.partidas := juego.partida(v.id, 'hilo');
  v_a juego.cartas; v_b juego.cartas; v_tarde boolean; v_ok boolean; v_racha int; v_premio int := 0;
begin
  if v_p.jugador is null or (v_p.datos->>'espera')::boolean then perform juego.fallo(409, 'Empieza una ronda primero.'); end if;
  if p_newer is null then perform juego.fallo(400, 'Elige si es más antigua o más moderna.'); end if;
  select * into v_a from juego.cartas where id = v_p.datos->>'a';
  select * into v_b from juego.cartas where id = v_p.datos->>'b';
  v_tarde := v_ahora - v_p.empezada > 12 + 2;
  v_ok := not v_tarde and (v_b.anio > v_a.anio) = p_newer;
  v_racha := (v_p.datos->>'racha')::int + v_ok::int;
  if v_ok and v_racha % 5 = 0 then v_premio := juego.da_premio(v.id, 'premio:hilo', 2, v_ahora); end if;
  if v_ok then
    perform juego.guarda_partida(v.id, 'hilo', jsonb_build_object('a', v_b.id, 'racha', v_racha, 'espera', true), v_ahora);
  else
    delete from juego.partidas where jugador = v.id and juego = 'hilo';
  end if;
  return jsonb_build_object('ok', v_ok, 'late', v_tarde, 'year', v_b.anio, 'streak', v_racha,
    'best', juego.marca(v.id, 'marca:hilo', v_racha), 'reward', v_premio);
end $$;

-- Puzle: una foto en 6 x 6 piezas desordenadas. La foto tiene un nombre de archivo al
-- azar (juego.puzles); de quién es solo se sabe al final. El servidor repite los cambios de piezas
-- para comprobar que el puzle queda montado.
create or replace function public.gm_puzzle_start() returns jsonb language plpgsql security definer set search_path = '' as $$
declare v juego.jugadores := juego.yo(true); v_ahora bigint := juego.ahora(); v_t text; v_perm int[];
  v_n int := 6 * 6;
begin
  select z.token into v_t from juego.puzles z join juego.cartas c on c.id = z.carta and c.activa order by juego.azar() limit 1;
  if v_t is null then perform juego.fallo(503, 'Los puzles todavía no están preparados.'); end if;
  loop
    select array_agg(i order by juego.azar()) into v_perm from generate_series(0, v_n - 1) i;
    -- Que no salga casi montado: como mucho una de cada seis piezas en su sitio.
    exit when (select count(*) from generate_subscripts(v_perm, 1) k where v_perm[k] = k - 1) <= v_n / 6;
  end loop;
  perform juego.guarda_partida(v.id, 'puzle', jsonb_build_object('token', v_t, 'piezas', v_perm, 'fase', 'puzle'), v_ahora);
  return jsonb_build_object('image', v_t, 'pieces', to_jsonb(v_perm), 'side', 6);
end $$;

-- p_swaps: lista de pares [i, j] de posiciones que se han intercambiado, en orden.
create or replace function public.gm_puzzle_solve(p_swaps jsonb) returns jsonb language plpgsql security definer set search_path = '' as $$
declare v juego.jugadores := juego.yo(true); v_ahora bigint := juego.ahora(); v_p juego.partidas := juego.partida(v.id, 'puzle');
  v_n int := 6 * 6; v_perm int[]; v_e jsonb; v_i int; v_j int; v_x int; v_premio int; v_c juego.cartas; v_opciones jsonb;
begin
  if v_p.jugador is null or v_p.datos->>'fase' <> 'puzle' then perform juego.fallo(409, 'Empieza un puzle primero.'); end if;
  if jsonb_typeof(p_swaps) is distinct from 'array' or jsonb_array_length(p_swaps) > 600 then
    perform juego.fallo(400, 'Movimientos no válidos.');
  end if;
  v_perm := array(select x::int from jsonb_array_elements_text(v_p.datos->'piezas') with ordinality t(x, k) order by k);
  for v_e in select e from jsonb_array_elements(p_swaps) e loop
    if jsonb_typeof(v_e) <> 'array' or jsonb_array_length(v_e) <> 2 or jsonb_typeof(v_e->0) <> 'number' or jsonb_typeof(v_e->1) <> 'number'
       or (v_e->>0) !~ '^\d{1,3}$' or (v_e->>1) !~ '^\d{1,3}$' then
      perform juego.fallo(400, 'Movimientos no válidos.');
    end if;
    v_i := (v_e->>0)::int + 1; v_j := (v_e->>1)::int + 1;
    if v_i > v_n or v_j > v_n then perform juego.fallo(400, 'Movimientos no válidos.'); end if;
    v_x := v_perm[v_i]; v_perm[v_i] := v_perm[v_j]; v_perm[v_j] := v_x;
  end loop;
  if exists (select 1 from generate_subscripts(v_perm, 1) k where v_perm[k] <> k - 1) then
    perform juego.fallo(409, 'El puzle todavía no está montado.');
  end if;
  if v_ahora - v_p.empezada < 30 then perform juego.fallo(409, 'Demasiado rápido para ser de verdad.'); end if;
  -- Tres nombres para elegir: el bueno y dos más del mismo tipo (matemáticos o gente de la ANEM), barajados.
  select c.* into v_c from juego.puzles z join juego.cartas c on c.id = z.carta where z.token = v_p.datos->>'token';
  select jsonb_agg(t.id order by juego.azar()) into v_opciones from (
    select v_c.id
    union all
    (select x.id from (select distinct c.id from juego.puzles z join juego.cartas c on c.id = z.carta and c.activa
       where c.id <> v_c.id and c.tipo = v_c.tipo) x order by juego.azar() limit 2)) t(id);
  perform juego.guarda_partida(v.id, 'puzle', v_p.datos || jsonb_build_object('fase', 'nombre', 'opciones', v_opciones), v_ahora);
  v_premio := juego.da_premio(v.id, 'premio:puzle', 1, v_ahora);  -- el puzle, sin límite
  return jsonb_build_object('reward', v_premio, 'seconds', v_ahora - v_p.empezada, 'options', v_opciones,
    'guessSeconds', 20);
end $$;

-- Un solo intento, en 20 s desde que se monta: p_pick es una de las tres cartas.
-- Sin elegir (null), el jugador se rinde.
drop function if exists public.gm_puzzle_guess(text);
create function public.gm_puzzle_guess(p_pick text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare v juego.jugadores := juego.yo(true); v_ahora bigint := juego.ahora(); v_p juego.partidas := juego.partida(v.id, 'puzle');
  v_c juego.cartas; v_ok boolean; v_premio int := 0;
begin
  if v_p.jugador is null or v_p.datos->>'fase' <> 'nombre' then perform juego.fallo(409, 'Monta el puzle primero.'); end if;
  if p_pick is not null and not (v_p.datos->'opciones') ? p_pick then perform juego.fallo(400, 'Elige uno de los tres nombres.'); end if;
  select c.* into v_c from juego.puzles z join juego.cartas c on c.id = z.carta where z.token = v_p.datos->>'token';
  v_ok := v_ahora - v_p.empezada <= 20 + 2 and p_pick is not distinct from v_c.id;
  delete from juego.partidas where jugador = v.id and juego = 'puzle';
  if v_ok then v_premio := juego.da_premio(v.id, 'premio:nombre', 1, v_ahora); end if;
  return jsonb_build_object('ok', v_ok, 'id', v_c.id, 'name', v_c.nombre, 'reward', v_premio);
end $$;

-- Ya no se escribe el nombre: se elige entre tres.
drop function if exists juego.acierta(text, text);
drop function if exists juego.distancia(text, text);
drop function if exists juego.palabras(text);

-- Lo que se ve al entrar en Juegos: récords y premios de hoy.
create or replace function public.gm_games() returns jsonb language plpgsql security definer set search_path = '' as $$
declare v juego.jugadores := juego.yo(); v_ahora bigint := juego.ahora();
  best text := 'select coalesce((select n from juego.progreso where jugador = $1 and dia = 0 and clave = $2), 0)';
  v_c int; v_h int;
begin
  execute best into v_c using v.id, 'marca:crono';
  execute best into v_h using v.id, 'marca:hilo';
  return jsonb_build_object(
    'chrono', jsonb_build_object('best', v_c, 'won', juego.hoy(v.id, v_ahora, 'premio:crono') > 0),
    'hilo', jsonb_build_object('best', v_h, 'won', juego.hoy(v.id, v_ahora, 'premio:hilo') > 0),
    'puzzle', jsonb_build_object('won', juego.hoy(v.id, v_ahora, 'premio:puzle') > 0, 'named', juego.hoy(v.id, v_ahora, 'premio:nombre') > 0,
                                 'ready', exists (select 1 from juego.puzles)));
end $$;

-- Por si han cambiado los puntos o las cartas.
do $$ begin perform juego.recalcula(id) from juego.jugadores; end $$;

-- ---------------------------------------------------------------- permisos

revoke all on all tables in schema juego from public, anon, authenticated;
revoke all on all functions in schema juego from public, anon, authenticated;
revoke all on function public.gm_me(), public.gm_player(text), public.gm_leaderboard(int, text), public.gm_names(text), public.gm_open(),
  public.gm_quests(), public.gm_claim(text), public.gm_daily(), public.gm_upgrade(text), public.gm_upgrade_all(), public.gm_market(), public.gm_request(text, boolean), public.gm_unrequest(bigint),
  public.gm_trade(text, jsonb, jsonb, text), public.gm_chat(bigint), public.gm_say(text),
  public.gm_answer(bigint, boolean), public.gm_trades(), public.gm_games(), public.gm_chrono_round(), public.gm_chrono_answer(jsonb), public.gm_hilo_round(), public.gm_hilo_answer(boolean),
  public.gm_puzzle_start(), public.gm_puzzle_solve(jsonb), public.gm_puzzle_guess(text) from public, anon, authenticated;
grant execute on function public.gm_player(text), public.gm_leaderboard(int, text) to anon, authenticated;
grant execute on function public.gm_names(text) to authenticated;
grant execute on function public.gm_me(), public.gm_open(), public.gm_quests(), public.gm_claim(text), public.gm_daily(), public.gm_upgrade(text),
  public.gm_upgrade_all(), public.gm_market(), public.gm_request(text, boolean), public.gm_unrequest(bigint),
  public.gm_trade(text, jsonb, jsonb, text), public.gm_chat(bigint), public.gm_say(text),
  public.gm_answer(bigint, boolean), public.gm_trades(), public.gm_games(), public.gm_chrono_round(), public.gm_chrono_answer(jsonb), public.gm_hilo_round(), public.gm_hilo_answer(boolean),
  public.gm_puzzle_start(), public.gm_puzzle_solve(jsonb), public.gm_puzzle_guess(text) to authenticated;

notify pgrst, 'reload schema';

select 'GachaMath instalado' as resultado, (select count(*) from juego.cartas where activa) as cartas,
       (select count(*) from juego.jugadores) as jugadores;
