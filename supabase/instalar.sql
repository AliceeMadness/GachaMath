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
insert into juego.cartas(id, rareza, tipo, campo, grupos) values
  ('matematicas', 'ultralegendary', 'unica', '*', array[]::text[]),
  ('hipotesis-de-riemann', 'legendary', 'problemas', 'num', array[]::text[]),
  ('p-versus-np', 'legendary', 'problemas', 'log', array[]::text[]),
  ('conjetura-de-poincare', 'legendary', 'problemas', 'top', array[]::text[]),
  ('conjetura-de-hodge', 'legendary', 'problemas', 'geo', array[]::text[]),
  ('existencia-de-yang-mills-y-salto-de-masa', 'legendary', 'problemas', 'apl', array[]::text[]),
  ('ecuaciones-de-navier-stokes', 'legendary', 'problemas', 'apl', array[]::text[]),
  ('conjetura-de-birch-y-swinnerton-dyer', 'legendary', 'problemas', 'num', array[]::text[]),
  ('claude', 'legendary', 'maquinas', 'apl', array[]::text[]),
  ('chatgpt', 'legendary', 'maquinas', 'apl', array[]::text[]),
  ('lean', 'legendary', 'maquinas', 'log', array[]::text[]),
  ('gemini', 'legendary', 'maquinas', 'apl', array[]::text[]),
  ('euclides', 'mythic', 'matematicos', 'geo', array[]::text[]),
  ('arquimedes', 'mythic', 'matematicos', 'geo', array[]::text[]),
  ('isaac-newton', 'mythic', 'matematicos', 'ana', array[]::text[]),
  ('leonhard-euler', 'mythic', 'matematicos', 'ana', array[]::text[]),
  ('carl-friedrich-gauss', 'mythic', 'matematicos', 'num', array[]::text[]),
  ('bernhard-riemann', 'mythic', 'matematicos', 'ana', array[]::text[]),
  ('david-hilbert', 'mythic', 'matematicos', 'log', array[]::text[]),
  ('emmy-noether', 'mythic', 'matematicos', 'alg', array[]::text[]),
  ('srinivasa-ramanujan', 'mythic', 'matematicos', 'num', array[]::text[]),
  ('evariste-galois', 'mythic', 'matematicos', 'alg', array[]::text[]),
  ('henri-poincare', 'mythic', 'matematicos', 'top', array[]::text[]),
  ('kurt-godel', 'mythic', 'matematicos', 'log', array[]::text[]),
  ('alexander-grothendieck', 'mythic', 'matematicos', 'geo', array[]::text[]),
  ('teorema-de-pitagoras', 'mythic', 'teoremas', 'geo', array[]::text[]),
  ('ultimo-teorema-de-fermat', 'mythic', 'teoremas', 'num', array[]::text[]),
  ('teoremas-de-incompletitud-de-godel', 'mythic', 'teoremas', 'log', array[]::text[]),
  ('teorema-fundamental-del-calculo', 'mythic', 'teoremas', 'ana', array[]::text[]),
  ('identidad-de-euler', 'mythic', 'teoremas', 'ana', array[]::text[]),
  ('teorema-fundamental-del-algebra', 'mythic', 'teoremas', 'alg', array[]::text[]),
  ('teorema-de-los-numeros-primos', 'mythic', 'teoremas', 'num', array[]::text[]),
  ('clasificacion-de-los-grupos-finitos-simples', 'mythic', 'teoremas', 'alg', array[]::text[]),
  ('teorema-de-gauss-bonnet', 'mythic', 'teoremas', 'geo', array[]::text[]),
  ('teorema-del-indice-de-atiyah-singer', 'mythic', 'teoremas', 'top', array[]::text[]),
  ('teorema-de-modularidad', 'mythic', 'teoremas', 'num', array[]::text[]),
  ('numero-pi', 'mythic', 'definiciones', 'geo', array[]::text[]),
  ('numero-e', 'mythic', 'definiciones', 'ana', array[]::text[]),
  ('infinito', 'mythic', 'definiciones', 'log', array[]::text[]),
  ('cero', 'mythic', 'definiciones', 'num', array[]::text[]),
  ('derivada', 'mythic', 'definiciones', 'ana', array[]::text[]),
  ('programa-de-langlands', 'mythic', 'conjeturas', 'num', array[]::text[]),
  ('mecanismo-de-anticitera', 'mythic', 'instrumentos', 'geo', array[]::text[]),
  ('elementos-de-euclides', 'mythic', 'libros', 'geo', array[]::text[]),
  ('principia-de-newton', 'mythic', 'libros', 'ana', array[]::text[]),
  ('anem', 'mythic', 'anem', 'anem', array[]::text[]),
  ('enem', 'mythic', 'anem', 'anem', array[]::text[]),
  ('marina-benito-gascuena', 'mythic', 'anem', 'anem', array['jda-2026', 'jda-2025', 'comite-enem']::text[]),
  ('laura-lorenzo-martin', 'mythic', 'anem', 'anem', array['jda-2026', 'jda-2025']::text[]),
  ('ivan-castro-sanchez', 'mythic', 'anem', 'anem', array['jda-2026', 'comite-liga']::text[]),
  ('raquel-izquierdo-pato', 'mythic', 'anem', 'anem', array['jda-2026', 'jda-2025', 'comite-liga']::text[]),
  ('javier-polo-noche', 'mythic', 'anem', 'anem', array['jda-2025']::text[]),
  ('jose-molina-gil', 'mythic', 'anem', 'anem', array['jda-2025']::text[]),
  ('santiago-puyol-miano', 'mythic', 'anem', 'anem', array['jda-2025']::text[]),
  ('andrea-diaz-nava', 'mythic', 'anem', 'anem', array['jda-2025']::text[]),
  ('gottfried-wilhelm-leibniz', 'epic', 'matematicos', 'ana', array[]::text[]),
  ('pitagoras', 'epic', 'matematicos', 'geo', array[]::text[]),
  ('pierre-de-fermat', 'epic', 'matematicos', 'num', array[]::text[]),
  ('joseph-louis-lagrange', 'epic', 'matematicos', 'ana', array[]::text[]),
  ('augustin-louis-cauchy', 'epic', 'matematicos', 'ana', array[]::text[]),
  ('georg-cantor', 'epic', 'matematicos', 'log', array[]::text[]),
  ('john-von-neumann', 'epic', 'matematicos', 'apl', array[]::text[]),
  ('alan-turing', 'epic', 'matematicos', 'log', array[]::text[]),
  ('andrei-kolmogorov', 'epic', 'matematicos', 'pro', array[]::text[]),
  ('niels-henrik-abel', 'epic', 'matematicos', 'alg', array[]::text[]),
  ('pierre-simon-laplace', 'epic', 'matematicos', 'pro', array[]::text[]),
  ('paul-erdos', 'epic', 'matematicos', 'com', array[]::text[]),
  ('grigori-perelman', 'epic', 'matematicos', 'top', array[]::text[]),
  ('andrew-wiles', 'epic', 'matematicos', 'num', array[]::text[]),
  ('terence-tao', 'epic', 'matematicos', 'ana', array[]::text[]),
  ('maryam-mirzajani', 'epic', 'matematicos', 'geo', array[]::text[]),
  ('hipatia', 'epic', 'matematicos', 'geo', array[]::text[]),
  ('al-juarismi', 'epic', 'matematicos', 'alg', array[]::text[]),
  ('rene-descartes', 'epic', 'matematicos', 'geo', array[]::text[]),
  ('blaise-pascal', 'epic', 'matematicos', 'pro', array[]::text[]),
  ('sofia-kovalevskaya', 'epic', 'matematicos', 'ana', array[]::text[]),
  ('levent-alpoge', 'epic', 'matematicos', 'num', array[]::text[]),
  ('teorema-de-los-cuatro-colores', 'epic', 'teoremas', 'com', array[]::text[]),
  ('teorema-fundamental-de-la-aritmetica', 'epic', 'teoremas', 'num', array[]::text[]),
  ('infinitud-de-los-numeros-primos', 'epic', 'teoremas', 'num', array[]::text[]),
  ('teorema-central-del-limite', 'epic', 'teoremas', 'pro', array[]::text[]),
  ('teorema-de-cantor', 'epic', 'teoremas', 'log', array[]::text[]),
  ('teorema-de-stokes-generalizado', 'epic', 'teoremas', 'geo', array[]::text[]),
  ('teorema-egregio', 'epic', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-los-residuos', 'epic', 'teoremas', 'ana', array[]::text[]),
  ('teorema-fundamental-de-la-teoria-de-galois', 'epic', 'teoremas', 'alg', array[]::text[]),
  ('teorema-de-abel-ruffini', 'epic', 'teoremas', 'alg', array[]::text[]),
  ('teorema-de-noether', 'epic', 'teoremas', 'apl', array[]::text[]),
  ('teorema-de-green-tao', 'epic', 'teoremas', 'num', array[]::text[]),
  ('teorema-de-geometrizacion', 'epic', 'teoremas', 'top', array[]::text[]),
  ('teorema-de-riemann-roch', 'epic', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-faltings', 'epic', 'teoremas', 'num', array[]::text[]),
  ('indecidibilidad-del-problema-de-la-parada', 'epic', 'teoremas', 'log', array[]::text[]),
  ('independencia-de-la-hipotesis-del-continuo', 'epic', 'teoremas', 'log', array[]::text[]),
  ('paradoja-de-banach-tarski', 'epic', 'teoremas', 'log', array[]::text[]),
  ('conjeturas-de-weil', 'epic', 'teoremas', 'num', array[]::text[]),
  ('ley-de-reciprocidad-cuadratica', 'epic', 'teoremas', 'num', array[]::text[]),
  ('teorema-del-punto-fijo-de-lefschetz', 'epic', 'teoremas', 'top', array[]::text[]),
  ('teorema-de-hopf-rinow', 'epic', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-representacion-de-riesz', 'epic', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-wedderburn-artin', 'epic', 'teoremas', 'alg', array[]::text[]),
  ('teorema-de-mihailescu', 'epic', 'teoremas', 'num', array[]::text[]),
  ('teorema-de-uniformizacion', 'epic', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-matiyasevich', 'epic', 'teoremas', 'log', array[]::text[]),
  ('integral', 'epic', 'definiciones', 'ana', array[]::text[]),
  ('unidad-imaginaria', 'epic', 'definiciones', 'alg', array[]::text[]),
  ('numero-aureo', 'epic', 'definiciones', 'geo', array[]::text[]),
  ('funcion-zeta-de-riemann', 'epic', 'definiciones', 'num', array[]::text[]),
  ('grupo', 'epic', 'definiciones', 'alg', array[]::text[]),
  ('conjunto-de-mandelbrot', 'epic', 'definiciones', 'din', array[]::text[]),
  ('esquema', 'epic', 'definiciones', 'geo', array[]::text[]),
  ('maquina-de-turing', 'epic', 'definiciones', 'log', array[]::text[]),
  ('grupo-monstruo', 'epic', 'definiciones', 'alg', array[]::text[]),
  ('transformada-de-fourier', 'epic', 'definiciones', 'ana', array[]::text[]),
  ('variedad', 'epic', 'definiciones', 'top', array[]::text[]),
  ('espacio-de-sobolev', 'epic', 'definiciones', 'ana', array[]::text[]),
  ('cohomologia', 'epic', 'definiciones', 'top', array[]::text[]),
  ('homotopia', 'epic', 'definiciones', 'top', array[]::text[]),
  ('modulo', 'epic', 'definiciones', 'alg', array[]::text[]),
  ('haz', 'epic', 'definiciones', 'geo', array[]::text[]),
  ('superficie-de-riemann', 'epic', 'definiciones', 'ana', array[]::text[]),
  ('clase-np', 'epic', 'definiciones', 'log', array[]::text[]),
  ('integral-de-ito', 'epic', 'definiciones', 'pro', array[]::text[]),
  ('variedad-de-calabi-yau', 'epic', 'definiciones', 'geo', array[]::text[]),
  ('grupo-de-galois', 'epic', 'definiciones', 'alg', array[]::text[]),
  ('conjetura-de-goldbach', 'epic', 'conjeturas', 'num', array[]::text[]),
  ('conjetura-de-los-primos-gemelos', 'epic', 'conjeturas', 'num', array[]::text[]),
  ('conjetura-de-collatz', 'epic', 'conjeturas', 'din', array[]::text[]),
  ('conjetura-abc', 'epic', 'conjeturas', 'num', array[]::text[]),
  ('conjetura-jacobiana', 'epic', 'conjeturas', 'alg', array[]::text[]),
  ('hipotesis-de-riemann-generalizada', 'epic', 'conjeturas', 'num', array[]::text[]),
  ('conjetura-de-poincare-diferenciable-en-dimension-4', 'epic', 'conjeturas', 'top', array[]::text[]),
  ('alphaproof', 'epic', 'maquinas', 'log', array[]::text[]),
  ('rocq', 'epic', 'maquinas', 'log', array[]::text[]),
  ('mathlib', 'epic', 'maquinas', 'log', array[]::text[]),
  ('problemas-de-hilbert', 'epic', 'acertijos', 'log', array[]::text[]),
  ('tex', 'epic', 'software', 'apl', array[]::text[]),
  ('oeis', 'epic', 'software', 'com', array[]::text[]),
  ('maquina-analitica', 'epic', 'instrumentos', 'log', array[]::text[]),
  ('bombe', 'epic', 'instrumentos', 'log', array[]::text[]),
  ('eniac', 'epic', 'instrumentos', 'apl', array[]::text[]),
  ('disquisitiones-arithmeticae', 'epic', 'libros', 'num', array[]::text[]),
  ('al-jabr-de-al-juarismi', 'epic', 'libros', 'alg', array[]::text[]),
  ('los-nueve-capitulos-sobre-el-arte-matematico', 'epic', 'libros', 'alg', array[]::text[]),
  ('principia-mathematica', 'epic', 'libros', 'log', array[]::text[]),
  ('la-geometrie', 'epic', 'libros', 'geo', array[]::text[]),
  ('ars-magna', 'epic', 'libros', 'alg', array[]::text[]),
  ('sobre-los-numeros-computables', 'epic', 'articulos', 'log', array[]::text[]),
  ('sobre-proposiciones-formalmente-indecidibles', 'epic', 'articulos', 'log', array[]::text[]),
  ('una-teoria-matematica-de-la-comunicacion', 'epic', 'articulos', 'apl', array[]::text[]),
  ('sobre-el-numero-de-primos-menores-que-una-cantidad-dada', 'epic', 'articulos', 'num', array[]::text[]),
  ('topos-atipicos', 'epic', 'divulgacion', 'top', array[]::text[]),
  ('mates-mike', 'epic', 'divulgacion', 'geo', array[]::text[]),
  ('numberphile', 'epic', 'divulgacion', 'num', array[]::text[]),
  ('khan-academy', 'epic', 'divulgacion', 'ana', array[]::text[]),
  ('liga-matematica-iii-edicion', 'epic', 'anem', 'anem', array[]::text[]),
  ('liga-matematica-iv-edicion', 'epic', 'anem', 'anem', array[]::text[]),
  ('dario-fuenmayor-catalani', 'epic', 'anem', 'anem', array['jda-2026']::text[]),
  ('jorge-rico-esteban', 'epic', 'anem', 'anem', array['jda-2026', 'jda-2025', 'comite-enem']::text[]),
  ('juan-francisco-trinidad-navarro', 'epic', 'anem', 'anem', array['jda-2026']::text[]),
  ('noel-torella-romero', 'epic', 'anem', 'anem', array['jda-2026']::text[]),
  ('pelayo-herrero-antolin', 'epic', 'anem', 'anem', array['jda-2026', 'jda-2025']::text[]),
  ('lucas-senande-lopez', 'epic', 'anem', 'anem', array['jda-2026']::text[]),
  ('aniceto-campos-aragones', 'epic', 'anem', 'anem', array['jda-2026']::text[]),
  ('alejandro-pousa-alonso', 'epic', 'anem', 'anem', array['jda-2026', 'jda-2025', 'comite-liga']::text[]),
  ('adrian-montoya-pavon', 'epic', 'anem', 'anem', array['jda-2026', 'jda-2025', 'comite-liga']::text[]),
  ('alvaro-monteagudo-vicente', 'epic', 'anem', 'anem', array['jda-2026', 'comite-enem']::text[]),
  ('lucia-qin-perera-grana', 'epic', 'anem', 'anem', array['comite-liga']::text[]),
  ('diego-gonzalez-lozano', 'epic', 'anem', 'anem', array['comite-liga']::text[]),
  ('juan-perez-guerra', 'epic', 'anem', 'anem', array['comite-liga']::text[]),
  ('inacio-suarez-camina', 'epic', 'anem', 'anem', array['comite-liga']::text[]),
  ('marc-girona', 'epic', 'anem', 'anem', array['comite-enem']::text[]),
  ('xavi-gonzalez', 'epic', 'anem', 'anem', array['comite-enem']::text[]),
  ('elena-lin-moreno', 'epic', 'anem', 'anem', array['comite-enem']::text[]),
  ('vicent-anton', 'epic', 'anem', 'anem', array['comite-enem']::text[]),
  ('alicia-canuto', 'epic', 'anem', 'anem', array['comite-enem']::text[]),
  ('laia-girona', 'epic', 'anem', 'anem', array['comite-enem']::text[]),
  ('diana-gukasova', 'epic', 'anem', 'anem', array['comite-enem']::text[]),
  ('maria-gonzalez-garcia', 'epic', 'anem', 'anem', array['jda-2025']::text[]),
  ('adrian-toledo-martinez', 'epic', 'anem', 'anem', array['jda-2025']::text[]),
  ('ibai-otero-gomez', 'epic', 'anem', 'anem', array['jda-2025']::text[]),
  ('maria-ruiz-de-temino-martin', 'epic', 'anem', 'anem', array['jda-2025']::text[]),
  ('fabricio-alessandro-olivos-hernandez', 'epic', 'anem', 'anem', array['jda-2025']::text[]),
  ('tales-de-mileto', 'ultrarare', 'matematicos', 'geo', array[]::text[]),
  ('apolonio-de-perga', 'ultrarare', 'matematicos', 'geo', array[]::text[]),
  ('diofanto', 'ultrarare', 'matematicos', 'num', array[]::text[]),
  ('eratostenes', 'ultrarare', 'matematicos', 'num', array[]::text[]),
  ('brahmagupta', 'ultrarare', 'matematicos', 'num', array[]::text[]),
  ('aryabhata', 'ultrarare', 'matematicos', 'geo', array[]::text[]),
  ('madhava-de-sangamagrama', 'ultrarare', 'matematicos', 'ana', array[]::text[]),
  ('liu-hui', 'ultrarare', 'matematicos', 'geo', array[]::text[]),
  ('omar-jayam', 'ultrarare', 'matematicos', 'alg', array[]::text[]),
  ('leonardo-de-pisa-fibonacci', 'ultrarare', 'matematicos', 'num', array[]::text[]),
  ('gerolamo-cardano', 'ultrarare', 'matematicos', 'alg', array[]::text[]),
  ('francois-viete', 'ultrarare', 'matematicos', 'alg', array[]::text[]),
  ('john-napier', 'ultrarare', 'matematicos', 'ana', array[]::text[]),
  ('jakob-bernoulli', 'ultrarare', 'matematicos', 'pro', array[]::text[]),
  ('johann-bernoulli', 'ultrarare', 'matematicos', 'ana', array[]::text[]),
  ('jean-le-rond-d-alembert', 'ultrarare', 'matematicos', 'ana', array[]::text[]),
  ('joseph-fourier', 'ultrarare', 'matematicos', 'ana', array[]::text[]),
  ('adrien-marie-legendre', 'ultrarare', 'matematicos', 'num', array[]::text[]),
  ('sophie-germain', 'ultrarare', 'matematicos', 'num', array[]::text[]),
  ('carl-gustav-jacobi', 'ultrarare', 'matematicos', 'ana', array[]::text[]),
  ('peter-gustav-lejeune-dirichlet', 'ultrarare', 'matematicos', 'num', array[]::text[]),
  ('william-rowan-hamilton', 'ultrarare', 'matematicos', 'alg', array[]::text[]),
  ('nikolai-lobachevski', 'ultrarare', 'matematicos', 'geo', array[]::text[]),
  ('janos-bolyai', 'ultrarare', 'matematicos', 'geo', array[]::text[]),
  ('karl-weierstrass', 'ultrarare', 'matematicos', 'ana', array[]::text[]),
  ('arthur-cayley', 'ultrarare', 'matematicos', 'alg', array[]::text[]),
  ('george-boole', 'ultrarare', 'matematicos', 'log', array[]::text[]),
  ('ada-lovelace', 'ultrarare', 'matematicos', 'apl', array[]::text[]),
  ('richard-dedekind', 'ultrarare', 'matematicos', 'alg', array[]::text[]),
  ('felix-klein', 'ultrarare', 'matematicos', 'geo', array[]::text[]),
  ('sophus-lie', 'ultrarare', 'matematicos', 'alg', array[]::text[]),
  ('gottlob-frege', 'ultrarare', 'matematicos', 'log', array[]::text[]),
  ('giuseppe-peano', 'ultrarare', 'matematicos', 'log', array[]::text[]),
  ('jacques-hadamard', 'ultrarare', 'matematicos', 'ana', array[]::text[]),
  ('elie-cartan', 'ultrarare', 'matematicos', 'geo', array[]::text[]),
  ('henri-lebesgue', 'ultrarare', 'matematicos', 'ana', array[]::text[]),
  ('g-h-hardy', 'ultrarare', 'matematicos', 'num', array[]::text[]),
  ('bertrand-russell', 'ultrarare', 'matematicos', 'log', array[]::text[]),
  ('hermann-weyl', 'ultrarare', 'matematicos', 'geo', array[]::text[]),
  ('stefan-banach', 'ultrarare', 'matematicos', 'ana', array[]::text[]),
  ('alfred-tarski', 'ultrarare', 'matematicos', 'log', array[]::text[]),
  ('andre-weil', 'ultrarare', 'matematicos', 'num', array[]::text[]),
  ('jean-pierre-serre', 'ultrarare', 'matematicos', 'alg', array[]::text[]),
  ('claude-shannon', 'ultrarare', 'matematicos', 'apl', array[]::text[]),
  ('john-nash', 'ultrarare', 'matematicos', 'apl', array[]::text[]),
  ('paul-cohen', 'ultrarare', 'matematicos', 'log', array[]::text[]),
  ('michael-atiyah', 'ultrarare', 'matematicos', 'top', array[]::text[]),
  ('robert-langlands', 'ultrarare', 'matematicos', 'num', array[]::text[]),
  ('john-horton-conway', 'ultrarare', 'matematicos', 'com', array[]::text[]),
  ('william-thurston', 'ultrarare', 'matematicos', 'top', array[]::text[]),
  ('benoit-mandelbrot', 'ultrarare', 'matematicos', 'din', array[]::text[]),
  ('edward-witten', 'ultrarare', 'matematicos', 'apl', array[]::text[]),
  ('maryna-viazovska', 'ultrarare', 'matematicos', 'num', array[]::text[]),
  ('thomas-joannes-stieltjes', 'ultrarare', 'matematicos', 'ana', array[]::text[]),
  ('carl-runge', 'ultrarare', 'matematicos', 'apl', array[]::text[]),
  ('pierre-fatou', 'ultrarare', 'matematicos', 'ana', array[]::text[]),
  ('witold-hurewicz', 'ultrarare', 'matematicos', 'top', array[]::text[]),
  ('samuel-eilenberg', 'ultrarare', 'matematicos', 'top', array[]::text[]),
  ('saunders-mac-lane', 'ultrarare', 'matematicos', 'alg', array[]::text[]),
  ('laurent-schwartz', 'ultrarare', 'matematicos', 'ana', array[]::text[]),
  ('serguei-sobolev', 'ultrarare', 'matematicos', 'ana', array[]::text[]),
  ('jean-leray', 'ultrarare', 'matematicos', 'ana', array[]::text[]),
  ('henri-cartan', 'ultrarare', 'matematicos', 'alg', array[]::text[]),
  ('georges-de-rham', 'ultrarare', 'matematicos', 'top', array[]::text[]),
  ('hassler-whitney', 'ultrarare', 'matematicos', 'top', array[]::text[]),
  ('richard-hamilton', 'ultrarare', 'matematicos', 'geo', array[]::text[]),
  ('vaughan-jones', 'ultrarare', 'matematicos', 'top', array[]::text[]),
  ('vladimir-voevodski', 'ultrarare', 'matematicos', 'alg', array[]::text[]),
  ('alain-connes', 'ultrarare', 'matematicos', 'geo', array[]::text[]),
  ('barry-mazur', 'ultrarare', 'matematicos', 'num', array[]::text[]),
  ('saharon-shelah', 'ultrarare', 'matematicos', 'log', array[]::text[]),
  ('jean-bourgain', 'ultrarare', 'matematicos', 'ana', array[]::text[]),
  ('maxim-kontsevich', 'ultrarare', 'matematicos', 'geo', array[]::text[]),
  ('cathleen-morawetz', 'ultrarare', 'matematicos', 'ana', array[]::text[]),
  ('timothy-gowers', 'ultrarare', 'matematicos', 'com', array[]::text[]),
  ('richard-borcherds', 'ultrarare', 'matematicos', 'alg', array[]::text[]),
  ('michael-freedman', 'ultrarare', 'matematicos', 'top', array[]::text[]),
  ('avi-wigderson', 'ultrarare', 'matematicos', 'log', array[]::text[]),
  ('tony-hoare', 'ultrarare', 'matematicos', 'log', array[]::text[]),
  ('hillel-furstenberg', 'ultrarare', 'matematicos', 'din', array[]::text[]),
  ('wendelin-werner', 'ultrarare', 'matematicos', 'pro', array[]::text[]),
  ('teorema-del-valor-medio', 'ultrarare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-taylor', 'ultrarare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-bayes', 'ultrarare', 'teoremas', 'pro', array[]::text[]),
  ('ley-de-los-grandes-numeros', 'ultrarare', 'teoremas', 'pro', array[]::text[]),
  ('teorema-del-punto-fijo-de-brouwer', 'ultrarare', 'teoremas', 'top', array[]::text[]),
  ('teorema-del-punto-fijo-de-banach', 'ultrarare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-la-bola-peluda', 'ultrarare', 'teoremas', 'top', array[]::text[]),
  ('teorema-de-hahn-banach', 'ultrarare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-espectral', 'ultrarare', 'teoremas', 'alg', array[]::text[]),
  ('teorema-de-liouville', 'ultrarare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-la-aplicacion-de-riemann', 'ultrarare', 'teoremas', 'ana', array[]::text[]),
  ('formula-integral-de-cauchy', 'ultrarare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-chino-del-resto', 'ultrarare', 'teoremas', 'num', array[]::text[]),
  ('pequeno-teorema-de-fermat', 'ultrarare', 'teoremas', 'num', array[]::text[]),
  ('teorema-de-los-cuatro-cuadrados-de-lagrange', 'ultrarare', 'teoremas', 'num', array[]::text[]),
  ('teorema-de-dirichlet-sobre-progresiones', 'ultrarare', 'teoremas', 'num', array[]::text[]),
  ('problema-de-basilea', 'ultrarare', 'teoremas', 'ana', array[]::text[]),
  ('formula-de-euler-para-poliedros', 'ultrarare', 'teoremas', 'top', array[]::text[]),
  ('teorema-de-la-curva-de-jordan', 'ultrarare', 'teoremas', 'top', array[]::text[]),
  ('teorema-de-los-ceros-de-hilbert', 'ultrarare', 'teoremas', 'alg', array[]::text[]),
  ('teorema-de-la-base-de-hilbert', 'ultrarare', 'teoremas', 'alg', array[]::text[]),
  ('teoremas-de-sylow', 'ultrarare', 'teoremas', 'alg', array[]::text[]),
  ('teorema-de-feit-thompson', 'ultrarare', 'teoremas', 'alg', array[]::text[]),
  ('teorema-de-cantor-bernstein-schroder', 'ultrarare', 'teoremas', 'log', array[]::text[]),
  ('teorema-de-completitud-de-godel', 'ultrarare', 'teoremas', 'log', array[]::text[]),
  ('teorema-de-indefinibilidad-de-tarski', 'ultrarare', 'teoremas', 'log', array[]::text[]),
  ('teorema-de-ramsey', 'ultrarare', 'teoremas', 'com', array[]::text[]),
  ('teorema-de-szemeredi', 'ultrarare', 'teoremas', 'com', array[]::text[]),
  ('teorema-de-imposibilidad-de-arrow', 'ultrarare', 'teoremas', 'apl', array[]::text[]),
  ('teorema-de-nash', 'ultrarare', 'teoremas', 'apl', array[]::text[]),
  ('teorema-minimax', 'ultrarare', 'teoremas', 'apl', array[]::text[]),
  ('teorema-de-muestreo-de-nyquist-shannon', 'ultrarare', 'teoremas', 'apl', array[]::text[]),
  ('teorema-de-codificacion-de-canal-de-shannon', 'ultrarare', 'teoremas', 'apl', array[]::text[]),
  ('trascendencia-de-pi', 'ultrarare', 'teoremas', 'num', array[]::text[]),
  ('irracionalidad-de-la-raiz-de-2', 'ultrarare', 'teoremas', 'num', array[]::text[]),
  ('teorema-de-la-funcion-inversa', 'ultrarare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-gelfond-schneider', 'ultrarare', 'teoremas', 'num', array[]::text[]),
  ('teorema-del-panal', 'ultrarare', 'teoremas', 'geo', array[]::text[]),
  ('conjetura-de-kepler', 'ultrarare', 'teoremas', 'geo', array[]::text[]),
  ('empaquetamiento-de-esferas-en-dimension-8', 'ultrarare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-zhang-sobre-huecos-entre-primos', 'ultrarare', 'teoremas', 'num', array[]::text[]),
  ('lema-de-riemann-lebesgue', 'ultrarare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-la-aplicacion-abierta', 'ultrarare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-la-grafica-cerrada', 'ultrarare', 'teoremas', 'ana', array[]::text[]),
  ('principio-de-acotacion-uniforme', 'ultrarare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-banach-alaoglu', 'ultrarare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-plancherel', 'ultrarare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-carleson', 'ultrarare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-arzela-ascoli', 'ultrarare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-stone-weierstrass', 'ultrarare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-grande-de-picard', 'ultrarare', 'teoremas', 'ana', array[]::text[]),
  ('principio-del-modulo-maximo', 'ultrarare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-rouche', 'ultrarare', 'teoremas', 'ana', array[]::text[]),
  ('desigualdad-de-sobolev', 'ultrarare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-lax-milgram', 'ultrarare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-cauchy-kovalevskaya', 'ultrarare', 'teoremas', 'ana', array[]::text[]),
  ('principio-de-incertidumbre', 'ultrarare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-gauss-lucas', 'ultrarare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-la-estructura-de-los-grupos-abelianos', 'ultrarare', 'teoremas', 'alg', array[]::text[]),
  ('teorema-de-jordan-holder', 'ultrarare', 'teoremas', 'alg', array[]::text[]),
  ('teorema-de-burnside', 'ultrarare', 'teoremas', 'alg', array[]::text[]),
  ('teorema-pequeno-de-wedderburn', 'ultrarare', 'teoremas', 'alg', array[]::text[]),
  ('teorema-de-frobenius-sobre-algebras-de-division', 'ultrarare', 'teoremas', 'alg', array[]::text[]),
  ('lema-de-schur', 'ultrarare', 'teoremas', 'alg', array[]::text[]),
  ('teorema-de-maschke', 'ultrarare', 'teoremas', 'alg', array[]::text[]),
  ('teorema-de-luroth', 'ultrarare', 'teoremas', 'alg', array[]::text[]),
  ('teorema-de-mordell-weil', 'ultrarare', 'teoremas', 'num', array[]::text[]),
  ('teorema-de-mazur', 'ultrarare', 'teoremas', 'num', array[]::text[]),
  ('teorema-de-roth', 'ultrarare', 'teoremas', 'num', array[]::text[]),
  ('teorema-de-las-unidades-de-dirichlet', 'ultrarare', 'teoremas', 'num', array[]::text[]),
  ('teorema-de-kronecker-weber', 'ultrarare', 'teoremas', 'num', array[]::text[]),
  ('teorema-de-los-numeros-poligonales', 'ultrarare', 'teoremas', 'num', array[]::text[]),
  ('conjetura-debil-de-goldbach', 'ultrarare', 'teoremas', 'num', array[]::text[]),
  ('teorema-de-chen', 'ultrarare', 'teoremas', 'num', array[]::text[]),
  ('teorema-de-hurewicz', 'ultrarare', 'teoremas', 'top', array[]::text[]),
  ('dualidad-de-poincare', 'ultrarare', 'teoremas', 'top', array[]::text[]),
  ('sucesion-de-mayer-vietoris', 'ultrarare', 'teoremas', 'top', array[]::text[]),
  ('teorema-de-poincare-hopf', 'ultrarare', 'teoremas', 'top', array[]::text[]),
  ('teorema-de-inmersion-de-whitney', 'ultrarare', 'teoremas', 'top', array[]::text[]),
  ('teorema-de-tijonov', 'ultrarare', 'teoremas', 'top', array[]::text[]),
  ('eversion-de-la-esfera', 'ultrarare', 'teoremas', 'top', array[]::text[]),
  ('teorema-de-la-esfera', 'ultrarare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-bonnet-myers', 'ultrarare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-cartan-hadamard', 'ultrarare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-hilbert-sobre-superficies', 'ultrarare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-bezout', 'ultrarare', 'teoremas', 'geo', array[]::text[]),
  ('las-27-rectas-de-una-superficie-cubica', 'ultrarare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-gromov-sobre-crecimiento', 'ultrarare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-wagner', 'ultrarare', 'teoremas', 'com', array[]::text[]),
  ('teorema-de-robertson-seymour', 'ultrarare', 'teoremas', 'com', array[]::text[]),
  ('teorema-de-enumeracion-de-polya', 'ultrarare', 'teoremas', 'com', array[]::text[]),
  ('lema-local-de-lovasz', 'ultrarare', 'teoremas', 'com', array[]::text[]),
  ('teorema-de-los-grafos-perfectos', 'ultrarare', 'teoremas', 'com', array[]::text[]),
  ('lema-de-borel-cantelli', 'ultrarare', 'teoremas', 'pro', array[]::text[]),
  ('ley-cero-uno-de-kolmogorov', 'ultrarare', 'teoremas', 'pro', array[]::text[]),
  ('lema-de-ito', 'ultrarare', 'teoremas', 'pro', array[]::text[]),
  ('ley-del-logaritmo-iterado', 'ultrarare', 'teoremas', 'pro', array[]::text[]),
  ('desigualdad-de-chernoff', 'ultrarare', 'teoremas', 'pro', array[]::text[]),
  ('teorema-de-rice', 'ultrarare', 'teoremas', 'log', array[]::text[]),
  ('teorema-de-cook-levin', 'ultrarare', 'teoremas', 'log', array[]::text[]),
  ('teorema-de-goodstein', 'ultrarare', 'teoremas', 'log', array[]::text[]),
  ('teorema-de-hartman-grobman', 'ultrarare', 'teoremas', 'din', array[]::text[]),
  ('teorema-de-sharkovski', 'ultrarare', 'teoremas', 'din', array[]::text[]),
  ('teorema-de-liouville-sobre-el-espacio-de-fases', 'ultrarare', 'teoremas', 'din', array[]::text[]),
  ('teorema-de-aproximacion-universal', 'ultrarare', 'teoremas', 'apl', array[]::text[]),
  ('teorema-de-polya-del-paseo-aleatorio', 'ultrarare', 'teoremas', 'pro', array[]::text[]),
  ('teorema-de-la-sensibilidad', 'ultrarare', 'teoremas', 'com', array[]::text[]),
  ('teorema-de-paris-harrington', 'ultrarare', 'teoremas', 'log', array[]::text[]),
  ('hidra-de-kirby-paris', 'ultrarare', 'teoremas', 'log', array[]::text[]),
  ('teorema-de-marden', 'ultrarare', 'teoremas', 'geo', array[]::text[]),
  ('limite', 'ultrarare', 'definiciones', 'ana', array[]::text[]),
  ('axioma-de-eleccion', 'ultrarare', 'definiciones', 'log', array[]::text[]),
  ('axiomas-zfc', 'ultrarare', 'definiciones', 'log', array[]::text[]),
  ('espacio-de-hilbert', 'ultrarare', 'definiciones', 'ana', array[]::text[]),
  ('espacio-vectorial', 'ultrarare', 'definiciones', 'alg', array[]::text[]),
  ('categoria', 'ultrarare', 'definiciones', 'alg', array[]::text[]),
  ('curva-eliptica', 'ultrarare', 'definiciones', 'num', array[]::text[]),
  ('forma-modular', 'ultrarare', 'definiciones', 'num', array[]::text[]),
  ('numero-primo', 'ultrarare', 'definiciones', 'num', array[]::text[]),
  ('numero-complejo', 'ultrarare', 'definiciones', 'alg', array[]::text[]),
  ('cuaterniones', 'ultrarare', 'definiciones', 'alg', array[]::text[]),
  ('octoniones', 'ultrarare', 'definiciones', 'alg', array[]::text[]),
  ('cinta-de-mobius', 'ultrarare', 'definiciones', 'top', array[]::text[]),
  ('botella-de-klein', 'ultrarare', 'definiciones', 'top', array[]::text[]),
  ('homologia', 'ultrarare', 'definiciones', 'top', array[]::text[]),
  ('grupo-fundamental', 'ultrarare', 'definiciones', 'top', array[]::text[]),
  ('grupo-de-lie', 'ultrarare', 'definiciones', 'alg', array[]::text[]),
  ('tensor-de-curvatura-de-riemann', 'ultrarare', 'definiciones', 'geo', array[]::text[]),
  ('integral-de-lebesgue', 'ultrarare', 'definiciones', 'ana', array[]::text[]),
  ('distribucion-normal', 'ultrarare', 'definiciones', 'pro', array[]::text[]),
  ('atractor-de-lorenz', 'ultrarare', 'definiciones', 'din', array[]::text[]),
  ('fractal', 'ultrarare', 'definiciones', 'din', array[]::text[]),
  ('funcion-gamma', 'ultrarare', 'definiciones', 'ana', array[]::text[]),
  ('ecuacion-de-schrodinger', 'ultrarare', 'definiciones', 'apl', array[]::text[]),
  ('ecuaciones-de-maxwell', 'ultrarare', 'definiciones', 'apl', array[]::text[]),
  ('ecuaciones-de-campo-de-einstein', 'ultrarare', 'definiciones', 'apl', array[]::text[]),
  ('numeros-p-adicos', 'ultrarare', 'definiciones', 'num', array[]::text[]),
  ('numero-de-graham', 'ultrarare', 'definiciones', 'com', array[]::text[]),
  ('numero-trascendente', 'ultrarare', 'definiciones', 'num', array[]::text[]),
  ('convergencia-uniforme', 'ultrarare', 'definiciones', 'ana', array[]::text[]),
  ('espacio-dual', 'ultrarare', 'definiciones', 'ana', array[]::text[]),
  ('espacios-lp', 'ultrarare', 'definiciones', 'ana', array[]::text[]),
  ('medida-de-lebesgue', 'ultrarare', 'definiciones', 'ana', array[]::text[]),
  ('integral-de-riemann-stieltjes', 'ultrarare', 'definiciones', 'ana', array[]::text[]),
  ('distribucion-o-funcion-generalizada', 'ultrarare', 'definiciones', 'ana', array[]::text[]),
  ('funcion-de-weierstrass', 'ultrarare', 'definiciones', 'ana', array[]::text[]),
  ('algebra-de-lie', 'ultrarare', 'definiciones', 'alg', array[]::text[]),
  ('representacion-de-un-grupo', 'ultrarare', 'definiciones', 'alg', array[]::text[]),
  ('grupo-simple', 'ultrarare', 'definiciones', 'alg', array[]::text[]),
  ('grupo-e8', 'ultrarare', 'definiciones', 'alg', array[]::text[]),
  ('cuaterniones-de-hurwitz', 'ultrarare', 'definiciones', 'alg', array[]::text[]),
  ('numero-de-lefschetz', 'ultrarare', 'definiciones', 'top', array[]::text[]),
  ('cohomologia-de-de-rham', 'ultrarare', 'definiciones', 'top', array[]::text[]),
  ('espacio-recubridor', 'ultrarare', 'definiciones', 'top', array[]::text[]),
  ('grupos-de-homotopia-superiores', 'ultrarare', 'definiciones', 'top', array[]::text[]),
  ('fibrado-de-hopf', 'ultrarare', 'definiciones', 'top', array[]::text[]),
  ('fibrado-vectorial', 'ultrarare', 'definiciones', 'geo', array[]::text[]),
  ('esfera-exotica', 'ultrarare', 'definiciones', 'top', array[]::text[]),
  ('k-teoria', 'ultrarare', 'definiciones', 'top', array[]::text[]),
  ('curvatura-de-ricci', 'ultrarare', 'definiciones', 'geo', array[]::text[]),
  ('flujo-de-ricci', 'ultrarare', 'definiciones', 'geo', array[]::text[]),
  ('conexion-de-levi-civita', 'ultrarare', 'definiciones', 'geo', array[]::text[]),
  ('forma-diferencial', 'ultrarare', 'definiciones', 'geo', array[]::text[]),
  ('variedad-algebraica', 'ultrarare', 'definiciones', 'geo', array[]::text[]),
  ('variedad-simplectica', 'ultrarare', 'definiciones', 'geo', array[]::text[]),
  ('geometria-no-conmutativa', 'ultrarare', 'definiciones', 'geo', array[]::text[]),
  ('funcion-l', 'ultrarare', 'definiciones', 'num', array[]::text[]),
  ('invariante-j', 'ultrarare', 'definiciones', 'num', array[]::text[]),
  ('adeles', 'ultrarare', 'definiciones', 'num', array[]::text[]),
  ('numeros-surreales', 'ultrarare', 'definiciones', 'num', array[]::text[]),
  ('numeros-hiperreales', 'ultrarare', 'definiciones', 'log', array[]::text[]),
  ('forcing', 'ultrarare', 'definiciones', 'log', array[]::text[]),
  ('cardinal-inaccesible', 'ultrarare', 'definiciones', 'log', array[]::text[]),
  ('problema-np-completo', 'ultrarare', 'definiciones', 'log', array[]::text[]),
  ('complejidad-de-kolmogorov', 'ultrarare', 'definiciones', 'log', array[]::text[]),
  ('caos', 'ultrarare', 'definiciones', 'din', array[]::text[]),
  ('ecuacion-diferencial-estocastica', 'ultrarare', 'definiciones', 'pro', array[]::text[]),
  ('transporte-optimo', 'ultrarare', 'definiciones', 'apl', array[]::text[]),
  ('calculo-de-variaciones', 'ultrarare', 'definiciones', 'ana', array[]::text[]),
  ('red-neuronal', 'ultrarare', 'definiciones', 'apl', array[]::text[]),
  ('espacio-perfectoide', 'ultrarare', 'definiciones', 'num', array[]::text[]),
  ('motivo', 'ultrarare', 'definiciones', 'geo', array[]::text[]),
  ('atractor-de-rossler', 'ultrarare', 'definiciones', 'din', array[]::text[]),
  ('mapa-de-henon', 'ultrarare', 'definiciones', 'din', array[]::text[]),
  ('hormiga-de-langton', 'ultrarare', 'definiciones', 'din', array[]::text[]),
  ('regla-30', 'ultrarare', 'definiciones', 'din', array[]::text[]),
  ('algoritmo-de-shor', 'ultrarare', 'definiciones', 'num', array[]::text[]),
  ('curva-del-dragon', 'ultrarare', 'definiciones', 'geo', array[]::text[]),
  ('esponja-de-menger', 'ultrarare', 'definiciones', 'top', array[]::text[]),
  ('gomboc', 'ultrarare', 'definiciones', 'geo', array[]::text[]),
  ('poliedro-de-szilassi', 'ultrarare', 'definiciones', 'top', array[]::text[]),
  ('poliedros-de-kepler-poinsot', 'ultrarare', 'definiciones', 'geo', array[]::text[]),
  ('constante-de-chaitin', 'ultrarare', 'definiciones', 'log', array[]::text[]),
  ('conjetura-de-schanuel', 'ultrarare', 'conjeturas', 'num', array[]::text[]),
  ('conjetura-de-hadwiger', 'ultrarare', 'conjeturas', 'com', array[]::text[]),
  ('problema-del-subespacio-invariante', 'ultrarare', 'conjeturas', 'ana', array[]::text[]),
  ('conjetura-de-artin-sobre-raices-primitivas', 'ultrarare', 'conjeturas', 'num', array[]::text[]),
  ('problema-inverso-de-galois', 'ultrarare', 'conjeturas', 'alg', array[]::text[]),
  ('problema-16-de-hilbert', 'ultrarare', 'conjeturas', 'din', array[]::text[]),
  ('conjetura-de-erdos-sobre-progresiones-aritmeticas', 'ultrarare', 'conjeturas', 'num', array[]::text[]),
  ('conjetura-de-novikov', 'ultrarare', 'conjeturas', 'top', array[]::text[]),
  ('conjetura-de-hilbert-polya', 'ultrarare', 'conjeturas', 'num', array[]::text[]),
  ('conjetura-de-cramer', 'ultrarare', 'conjeturas', 'num', array[]::text[]),
  ('conjetura-de-caratheodory', 'ultrarare', 'conjeturas', 'geo', array[]::text[]),
  ('conjetura-de-kothe', 'ultrarare', 'conjeturas', 'alg', array[]::text[]),
  ('estructura-compleja-en-la-esfera-s6', 'ultrarare', 'conjeturas', 'geo', array[]::text[]),
  ('alphageometry', 'ultrarare', 'maquinas', 'geo', array[]::text[]),
  ('isabelle', 'ultrarare', 'maquinas', 'log', array[]::text[]),
  ('hol-light', 'ultrarare', 'maquinas', 'log', array[]::text[]),
  ('logic-theorist', 'ultrarare', 'maquinas', 'log', array[]::text[]),
  ('paradoja-de-berry', 'ultrarare', 'paradojas', 'log', array[]::text[]),
  ('paradoja-de-curry', 'ultrarare', 'paradojas', 'log', array[]::text[]),
  ('paradoja-de-burali-forti', 'ultrarare', 'paradojas', 'log', array[]::text[]),
  ('paradoja-de-skolem', 'ultrarare', 'paradojas', 'log', array[]::text[]),
  ('paradoja-de-braess', 'ultrarare', 'paradojas', 'apl', array[]::text[]),
  ('paradoja-de-newcomb', 'ultrarare', 'paradojas', 'apl', array[]::text[]),
  ('trompeta-de-gabriel', 'ultrarare', 'paradojas', 'ana', array[]::text[]),
  ('paradoja-de-la-linea-de-costa', 'ultrarare', 'paradojas', 'geo', array[]::text[]),
  ('problema-de-la-bella-durmiente', 'ultrarare', 'paradojas', 'pro', array[]::text[]),
  ('paradoja-de-olbers', 'ultrarare', 'paradojas', 'ana', array[]::text[]),
  ('decimo-problema-de-hilbert', 'ultrarare', 'acertijos', 'log', array[]::text[]),
  ('problema-de-la-aguja-de-kakeya', 'ultrarare', 'acertijos', 'geo', array[]::text[]),
  ('problema-de-plateau', 'ultrarare', 'acertijos', 'ana', array[]::text[]),
  ('problema-de-waring', 'ultrarare', 'acertijos', 'num', array[]::text[]),
  ('problema-del-numero-de-besos', 'ultrarare', 'acertijos', 'geo', array[]::text[]),
  ('problema-de-los-puntos', 'ultrarare', 'acertijos', 'pro', array[]::text[]),
  ('mathematica', 'ultrarare', 'software', 'apl', array[]::text[]),
  ('matlab', 'ultrarare', 'software', 'apl', array[]::text[]),
  ('fortran', 'ultrarare', 'software', 'apl', array[]::text[]),
  ('latex', 'ultrarare', 'software', 'apl', array[]::text[]),
  ('geogebra', 'ultrarare', 'software', 'geo', array[]::text[]),
  ('arxiv', 'ultrarare', 'software', 'apl', array[]::text[]),
  ('python', 'ultrarare', 'software', 'apl', array[]::text[]),
  ('gimps', 'ultrarare', 'software', 'num', array[]::text[]),
  ('alphago', 'ultrarare', 'software', 'apl', array[]::text[]),
  ('hueso-de-ishango', 'ultrarare', 'instrumentos', 'num', array[]::text[]),
  ('abaco', 'ultrarare', 'instrumentos', 'num', array[]::text[]),
  ('maquina-diferencial', 'ultrarare', 'instrumentos', 'ana', array[]::text[]),
  ('regla-de-calculo', 'ultrarare', 'instrumentos', 'ana', array[]::text[]),
  ('pascalina', 'ultrarare', 'instrumentos', 'num', array[]::text[]),
  ('colossus', 'ultrarare', 'instrumentos', 'log', array[]::text[]),
  ('maquina-enigma', 'ultrarare', 'instrumentos', 'com', array[]::text[]),
  ('z3-de-zuse', 'ultrarare', 'instrumentos', 'log', array[]::text[]),
  ('almagesto', 'ultrarare', 'libros', 'geo', array[]::text[]),
  ('papiro-de-rhind', 'ultrarare', 'libros', 'num', array[]::text[]),
  ('tablilla-plimpton-322', 'ultrarare', 'libros', 'num', array[]::text[]),
  ('tablilla-ybc-7289', 'ultrarare', 'libros', 'num', array[]::text[]),
  ('liber-abaci', 'ultrarare', 'libros', 'num', array[]::text[]),
  ('brahmasphutasiddhanta', 'ultrarare', 'libros', 'num', array[]::text[]),
  ('ars-conjectandi', 'ultrarare', 'libros', 'pro', array[]::text[]),
  ('fundamentos-de-la-geometria', 'ultrarare', 'libros', 'geo', array[]::text[]),
  ('begriffsschrift', 'ultrarare', 'libros', 'log', array[]::text[]),
  ('elementos-de-matematica-de-bourbaki', 'ultrarare', 'libros', 'alg', array[]::text[]),
  ('the-art-of-computer-programming', 'ultrarare', 'libros', 'com', array[]::text[]),
  ('elements-de-geometrie-algebrique', 'ultrarare', 'libros', 'geo', array[]::text[]),
  ('teoria-de-juegos-y-comportamiento-economico', 'ultrarare', 'libros', 'apl', array[]::text[]),
  ('como-plantear-y-resolver-problemas', 'ultrarare', 'libros', 'log', array[]::text[]),
  ('godel-escher-bach', 'ultrarare', 'libros', 'log', array[]::text[]),
  ('teoria-analitica-del-calor', 'ultrarare', 'libros', 'ana', array[]::text[]),
  ('nova-methodus-pro-maximis-et-minimis', 'ultrarare', 'articulos', 'ana', array[]::text[]),
  ('solutio-problematis-ad-geometriam-situs-pertinentis', 'ultrarare', 'articulos', 'com', array[]::text[]),
  ('memoria-de-galois', 'ultrarare', 'articulos', 'alg', array[]::text[]),
  ('sobre-las-hipotesis-en-que-se-funda-la-geometria', 'ultrarare', 'articulos', 'geo', array[]::text[]),
  ('programa-de-erlangen', 'ultrarare', 'articulos', 'geo', array[]::text[]),
  ('analysis-situs', 'ultrarare', 'articulos', 'top', array[]::text[]),
  ('computing-machinery-and-intelligence', 'ultrarare', 'articulos', 'log', array[]::text[]),
  ('puntos-de-equilibrio-en-juegos-de-n-personas', 'ultrarare', 'articulos', 'apl', array[]::text[]),
  ('deterministic-nonperiodic-flow', 'ultrarare', 'articulos', 'din', array[]::text[]),
  ('the-complexity-of-theorem-proving-procedures', 'ultrarare', 'articulos', 'log', array[]::text[]),
  ('new-directions-in-cryptography', 'ultrarare', 'articulos', 'num', array[]::text[]),
  ('modular-elliptic-curves-and-fermat-s-last-theorem', 'ultrarare', 'articulos', 'num', array[]::text[]),
  ('the-entropy-formula-for-the-ricci-flow', 'ultrarare', 'articulos', 'top', array[]::text[]),
  ('primes-is-in-p', 'ultrarare', 'articulos', 'num', array[]::text[]),
  ('carta-de-godel-a-von-neumann', 'ultrarare', 'articulos', 'log', array[]::text[]),
  ('nota-al-margen-de-fermat', 'ultrarare', 'articulos', 'num', array[]::text[]),
  ('cartas-de-ramanujan-a-hardy', 'ultrarare', 'articulos', 'num', array[]::text[]),
  ('mathologer', 'ultrarare', 'divulgacion', 'ana', array[]::text[]),
  ('stand-up-maths', 'ultrarare', 'divulgacion', 'com', array[]::text[]),
  ('vi-hart', 'ultrarare', 'divulgacion', 'geo', array[]::text[]),
  ('clara-grima', 'ultrarare', 'divulgacion', 'com', array[]::text[]),
  ('adrian-paenza', 'ultrarare', 'divulgacion', 'num', array[]::text[]),
  ('ian-stewart', 'ultrarare', 'divulgacion', 'din', array[]::text[]),
  ('marcus-du-sautoy', 'ultrarare', 'divulgacion', 'num', array[]::text[]),
  ('hannah-fry', 'ultrarare', 'divulgacion', 'apl', array[]::text[]),
  ('steven-strogatz', 'ultrarare', 'divulgacion', 'din', array[]::text[]),
  ('unicoos', 'ultrarare', 'divulgacion', 'ana', array[]::text[]),
  ('quanta-magazine', 'ultrarare', 'divulgacion', 'log', array[]::text[]),
  ('enem-granada-2000', 'ultrarare', 'anem', 'anem', array['enem']::text[]),
  ('enem-sevilla-2001', 'ultrarare', 'anem', 'anem', array['enem']::text[]),
  ('enem-oviedo-2002', 'ultrarare', 'anem', 'anem', array['enem']::text[]),
  ('enem-santiago-de-compostela-2003', 'ultrarare', 'anem', 'anem', array['enem']::text[]),
  ('enem-alicante-2004', 'ultrarare', 'anem', 'anem', array['enem']::text[]),
  ('enem-cadiz-2005', 'ultrarare', 'anem', 'anem', array['enem']::text[]),
  ('enem-salamanca-2006', 'ultrarare', 'anem', 'anem', array['enem']::text[]),
  ('enem-granada-2007', 'ultrarare', 'anem', 'anem', array['enem']::text[]),
  ('enem-valencia-2008', 'ultrarare', 'anem', 'anem', array['enem']::text[]),
  ('enem-madrid-2009', 'ultrarare', 'anem', 'anem', array['enem']::text[]),
  ('enem-extremadura-2010', 'ultrarare', 'anem', 'anem', array['enem']::text[]),
  ('enem-la-laguna-2011', 'ultrarare', 'anem', 'anem', array['enem']::text[]),
  ('enem-murcia-2012', 'ultrarare', 'anem', 'anem', array['enem']::text[]),
  ('enem-illes-balears-2013', 'ultrarare', 'anem', 'anem', array['enem']::text[]),
  ('enem-malaga-2014', 'ultrarare', 'anem', 'anem', array['enem']::text[]),
  ('enem-salamanca-2015', 'ultrarare', 'anem', 'anem', array['enem']::text[]),
  ('enem-barcelona-2016', 'ultrarare', 'anem', 'anem', array['enem']::text[]),
  ('enem-sevilla-2017', 'ultrarare', 'anem', 'anem', array['enem']::text[]),
  ('enem-valencia-2018', 'ultrarare', 'anem', 'anem', array['enem']::text[]),
  ('enem-granada-2019', 'ultrarare', 'anem', 'anem', array['enem']::text[]),
  ('enem-valladolid-2020', 'ultrarare', 'anem', 'anem', array['enem']::text[]),
  ('enem-murcia-2021', 'ultrarare', 'anem', 'anem', array['enem']::text[]),
  ('enem-valencia-2022', 'ultrarare', 'anem', 'anem', array['enem']::text[]),
  ('enem-extremadura-2023', 'ultrarare', 'anem', 'anem', array['enem']::text[]),
  ('enem-madrid-2024', 'ultrarare', 'anem', 'anem', array['enem']::text[]),
  ('enem-granada-2025', 'ultrarare', 'anem', 'anem', array['enem']::text[]),
  ('enem-santiago-de-compostela-2026', 'ultrarare', 'anem', 'anem', array['enem']::text[]),
  ('enem-valencia-2027', 'ultrarare', 'anem', 'anem', array['enem']::text[]),
  ('galuab', 'ultrarare', 'anem', 'anem', array['equipos']::text[]),
  ('urracas-del-ebro', 'ultrarare', 'anem', 'anem', array['equipos']::text[]),
  ('gaub', 'ultrarare', 'anem', 'anem', array['equipos']::text[]),
  ('manzanitas', 'ultrarare', 'anem', 'anem', array['equipos']::text[]),
  ('funtor-de-breogan', 'ultrarare', 'anem', 'anem', array['equipos']::text[]),
  ('ramanullan', 'ultrarare', 'anem', 'anem', array['equipos']::text[]),
  ('fibonachos', 'ultrarare', 'anem', 'anem', array['equipos']::text[]),
  ('los-atmosfericos', 'ultrarare', 'anem', 'anem', array['equipos']::text[]),
  ('los-manchematicos', 'ultrarare', 'anem', 'anem', array['equipos']::text[]),
  ('dragon-de-heighway', 'ultrarare', 'anem', 'anem', array['equipos']::text[]),
  ('factoriales', 'ultrarare', 'anem', 'anem', array['equipos']::text[]),
  ('epsiloneta', 'ultrarare', 'anem', 'anem', array['equipos']::text[]),
  ('poblema-fc', 'ultrarare', 'anem', 'anem', array['equipos']::text[]),
  ('pappus', 'ultrarare', 'anem', 'anem', array['equipos']::text[]),
  ('udgenius', 'ultrarare', 'anem', 'anem', array['equipos']::text[]),
  ('eje-real', 'ultrarare', 'anem', 'anem', array['equipos']::text[]),
  ('lugrange', 'ultrarare', 'anem', 'anem', array['equipos']::text[]),
  ('topologos-anonimos', 'ultrarare', 'anem', 'anem', array['equipos']::text[]),
  ('deruvada', 'ultrarare', 'anem', 'anem', array['equipos']::text[]),
  ('creo-que-da-cqd', 'ultrarare', 'anem', 'anem', array['equipos']::text[]),
  ('el-margen-de-fermat', 'ultrarare', 'anem', 'anem', array['equipos']::text[]),
  ('ni-si-ninot', 'ultrarare', 'anem', 'anem', array['equipos']::text[]),
  ('equipo-sigma-algebra', 'ultrarare', 'anem', 'anem', array['equipos']::text[]),
  ('dragones-de-cantoblanco', 'ultrarare', 'anem', 'anem', array['equipos']::text[]),
  ('funcion-z-de-camaron', 'ultrarare', 'anem', 'anem', array['equipos']::text[]),
  ('eulerianos', 'ultrarare', 'anem', 'anem', array['equipos']::text[]),
  ('los-incompletos-de-godel', 'ultrarare', 'anem', 'anem', array['equipos']::text[]),
  ('zenon-de-elea', 'rare', 'matematicos', 'log', array[]::text[]),
  ('eudoxo-de-cnido', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('heron-de-alejandria', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('ptolomeo', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('menelao-de-alejandria', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('papo-de-alejandria', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('zu-chongzhi', 'rare', 'matematicos', 'num', array[]::text[]),
  ('qin-jiushao', 'rare', 'matematicos', 'num', array[]::text[]),
  ('bhaskara-ii', 'rare', 'matematicos', 'alg', array[]::text[]),
  ('al-kashi', 'rare', 'matematicos', 'num', array[]::text[]),
  ('ibn-al-haytham', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('nasir-al-din-al-tusi', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('nicole-oresme', 'rare', 'matematicos', 'ana', array[]::text[]),
  ('niccolo-tartaglia', 'rare', 'matematicos', 'alg', array[]::text[]),
  ('rafael-bombelli', 'rare', 'matematicos', 'alg', array[]::text[]),
  ('simon-stevin', 'rare', 'matematicos', 'num', array[]::text[]),
  ('johannes-kepler', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('galileo-galilei', 'rare', 'matematicos', 'apl', array[]::text[]),
  ('marin-mersenne', 'rare', 'matematicos', 'num', array[]::text[]),
  ('girard-desargues', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('bonaventura-cavalieri', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('john-wallis', 'rare', 'matematicos', 'ana', array[]::text[]),
  ('christiaan-huygens', 'rare', 'matematicos', 'pro', array[]::text[]),
  ('isaac-barrow', 'rare', 'matematicos', 'ana', array[]::text[]),
  ('james-gregory', 'rare', 'matematicos', 'ana', array[]::text[]),
  ('seki-takakazu', 'rare', 'matematicos', 'alg', array[]::text[]),
  ('guillaume-de-l-hopital', 'rare', 'matematicos', 'ana', array[]::text[]),
  ('abraham-de-moivre', 'rare', 'matematicos', 'pro', array[]::text[]),
  ('brook-taylor', 'rare', 'matematicos', 'ana', array[]::text[]),
  ('colin-maclaurin', 'rare', 'matematicos', 'ana', array[]::text[]),
  ('daniel-bernoulli', 'rare', 'matematicos', 'apl', array[]::text[]),
  ('thomas-bayes', 'rare', 'matematicos', 'pro', array[]::text[]),
  ('maria-gaetana-agnesi', 'rare', 'matematicos', 'ana', array[]::text[]),
  ('emilie-du-chatelet', 'rare', 'matematicos', 'apl', array[]::text[]),
  ('gaspard-monge', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('paolo-ruffini', 'rare', 'matematicos', 'alg', array[]::text[]),
  ('simeon-denis-poisson', 'rare', 'matematicos', 'pro', array[]::text[]),
  ('bernard-bolzano', 'rare', 'matematicos', 'ana', array[]::text[]),
  ('jean-victor-poncelet', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('charles-babbage', 'rare', 'matematicos', 'apl', array[]::text[]),
  ('george-green', 'rare', 'matematicos', 'ana', array[]::text[]),
  ('gabriel-lame', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('jakob-steiner', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('august-ferdinand-mobius', 'rare', 'matematicos', 'top', array[]::text[]),
  ('hermann-grassmann', 'rare', 'matematicos', 'alg', array[]::text[]),
  ('joseph-liouville', 'rare', 'matematicos', 'num', array[]::text[]),
  ('ernst-kummer', 'rare', 'matematicos', 'num', array[]::text[]),
  ('james-joseph-sylvester', 'rare', 'matematicos', 'alg', array[]::text[]),
  ('george-gabriel-stokes', 'rare', 'matematicos', 'apl', array[]::text[]),
  ('pafnuti-chebyshov', 'rare', 'matematicos', 'num', array[]::text[]),
  ('charles-hermite', 'rare', 'matematicos', 'num', array[]::text[]),
  ('gotthold-eisenstein', 'rare', 'matematicos', 'num', array[]::text[]),
  ('leopold-kronecker', 'rare', 'matematicos', 'num', array[]::text[]),
  ('florence-nightingale', 'rare', 'matematicos', 'pro', array[]::text[]),
  ('james-clerk-maxwell', 'rare', 'matematicos', 'apl', array[]::text[]),
  ('camille-jordan', 'rare', 'matematicos', 'top', array[]::text[]),
  ('georg-frobenius', 'rare', 'matematicos', 'alg', array[]::text[]),
  ('ferdinand-von-lindemann', 'rare', 'matematicos', 'num', array[]::text[]),
  ('gregorio-ricci-curbastro', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('andrei-markov', 'rare', 'matematicos', 'pro', array[]::text[]),
  ('aleksandr-liapunov', 'rare', 'matematicos', 'din', array[]::text[]),
  ('vito-volterra', 'rare', 'matematicos', 'din', array[]::text[]),
  ('hermann-minkowski', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('felix-hausdorff', 'rare', 'matematicos', 'top', array[]::text[]),
  ('emile-borel', 'rare', 'matematicos', 'ana', array[]::text[]),
  ('ernst-zermelo', 'rare', 'matematicos', 'log', array[]::text[]),
  ('tullio-levi-civita', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('constantin-caratheodory', 'rare', 'matematicos', 'ana', array[]::text[]),
  ('edmund-landau', 'rare', 'matematicos', 'num', array[]::text[]),
  ('maurice-frechet', 'rare', 'matematicos', 'top', array[]::text[]),
  ('albert-einstein', 'rare', 'matematicos', 'apl', array[]::text[]),
  ('luitzen-brouwer', 'rare', 'matematicos', 'top', array[]::text[]),
  ('waclaw-sierpinski', 'rare', 'matematicos', 'log', array[]::text[]),
  ('george-david-birkhoff', 'rare', 'matematicos', 'din', array[]::text[]),
  ('john-edensor-littlewood', 'rare', 'matematicos', 'num', array[]::text[]),
  ('george-polya', 'rare', 'matematicos', 'com', array[]::text[]),
  ('ronald-fisher', 'rare', 'matematicos', 'pro', array[]::text[]),
  ('norbert-wiener', 'rare', 'matematicos', 'pro', array[]::text[]),
  ('emil-artin', 'rare', 'matematicos', 'alg', array[]::text[]),
  ('oscar-zariski', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('mary-cartwright', 'rare', 'matematicos', 'din', array[]::text[]),
  ('alonzo-church', 'rare', 'matematicos', 'log', array[]::text[]),
  ('frank-ramsey', 'rare', 'matematicos', 'com', array[]::text[]),
  ('stanislaw-ulam', 'rare', 'matematicos', 'pro', array[]::text[]),
  ('shiing-shen-chern', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('israel-gelfand', 'rare', 'matematicos', 'ana', array[]::text[]),
  ('kiyoshi-ito', 'rare', 'matematicos', 'pro', array[]::text[]),
  ('atle-selberg', 'rare', 'matematicos', 'num', array[]::text[]),
  ('julia-robinson', 'rare', 'matematicos', 'log', array[]::text[]),
  ('katherine-johnson', 'rare', 'matematicos', 'apl', array[]::text[]),
  ('harish-chandra', 'rare', 'matematicos', 'alg', array[]::text[]),
  ('rene-thom', 'rare', 'matematicos', 'top', array[]::text[]),
  ('yutaka-taniyama', 'rare', 'matematicos', 'num', array[]::text[]),
  ('goro-shimura', 'rare', 'matematicos', 'num', array[]::text[]),
  ('stephen-smale', 'rare', 'matematicos', 'din', array[]::text[]),
  ('john-milnor', 'rare', 'matematicos', 'top', array[]::text[]),
  ('roger-penrose', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('john-tate', 'rare', 'matematicos', 'num', array[]::text[]),
  ('yakov-sinai', 'rare', 'matematicos', 'din', array[]::text[]),
  ('vladimir-arnold', 'rare', 'matematicos', 'din', array[]::text[]),
  ('donald-knuth', 'rare', 'matematicos', 'apl', array[]::text[]),
  ('karen-uhlenbeck', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('mijail-gromov', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('pierre-deligne', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('shing-tung-yau', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('simon-donaldson', 'rare', 'matematicos', 'top', array[]::text[]),
  ('gerd-faltings', 'rare', 'matematicos', 'num', array[]::text[]),
  ('alfred-haar', 'rare', 'matematicos', 'ana', array[]::text[]),
  ('frigyes-riesz', 'rare', 'matematicos', 'ana', array[]::text[]),
  ('wilhelm-kutta', 'rare', 'matematicos', 'apl', array[]::text[]),
  ('otto-holder', 'rare', 'matematicos', 'alg', array[]::text[]),
  ('rudolf-lipschitz', 'rare', 'matematicos', 'ana', array[]::text[]),
  ('hermann-schwarz', 'rare', 'matematicos', 'ana', array[]::text[]),
  ('ulisse-dini', 'rare', 'matematicos', 'ana', array[]::text[]),
  ('erhard-schmidt', 'rare', 'matematicos', 'ana', array[]::text[]),
  ('otto-hesse', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('jean-frederic-frenet', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('elwin-bruno-christoffel', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('eugenio-beltrami', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('luigi-bianchi', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('ludwig-bieberbach', 'rare', 'matematicos', 'ana', array[]::text[]),
  ('jean-baptiste-meusnier', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('jesse-douglas', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('lars-ahlfors', 'rare', 'matematicos', 'ana', array[]::text[]),
  ('olga-ladyzhenskaya', 'rare', 'matematicos', 'ana', array[]::text[]),
  ('olga-taussky-todd', 'rare', 'matematicos', 'alg', array[]::text[]),
  ('emma-castelnuovo', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('wolfgang-doeblin', 'rare', 'matematicos', 'pro', array[]::text[]),
  ('joseph-doob', 'rare', 'matematicos', 'pro', array[]::text[]),
  ('harald-cramer', 'rare', 'matematicos', 'pro', array[]::text[]),
  ('jerzy-neyman', 'rare', 'matematicos', 'pro', array[]::text[]),
  ('william-sealy-gosset', 'rare', 'matematicos', 'pro', array[]::text[]),
  ('gertrude-cox', 'rare', 'matematicos', 'pro', array[]::text[]),
  ('andrei-tijonov', 'rare', 'matematicos', 'top', array[]::text[]),
  ('pavel-alexandrov', 'rare', 'matematicos', 'top', array[]::text[]),
  ('pavel-urysohn', 'rare', 'matematicos', 'top', array[]::text[]),
  ('kurt-reidemeister', 'rare', 'matematicos', 'top', array[]::text[]),
  ('egbert-van-kampen', 'rare', 'matematicos', 'top', array[]::text[]),
  ('marston-morse', 'rare', 'matematicos', 'top', array[]::text[]),
  ('james-waddell-alexander', 'rare', 'matematicos', 'top', array[]::text[]),
  ('serguei-novikov', 'rare', 'matematicos', 'top', array[]::text[]),
  ('daniel-quillen', 'rare', 'matematicos', 'alg', array[]::text[]),
  ('heisuke-hironaka', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('kunihiko-kodaira', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('shigefumi-mori', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('teiji-takagi', 'rare', 'matematicos', 'num', array[]::text[]),
  ('shinichi-mochizuki', 'rare', 'matematicos', 'num', array[]::text[]),
  ('wolfgang-krull', 'rare', 'matematicos', 'alg', array[]::text[]),
  ('ernst-steinitz', 'rare', 'matematicos', 'alg', array[]::text[]),
  ('joseph-wedderburn', 'rare', 'matematicos', 'alg', array[]::text[]),
  ('william-burnside', 'rare', 'matematicos', 'alg', array[]::text[]),
  ('kurt-hensel', 'rare', 'matematicos', 'num', array[]::text[]),
  ('helmut-hasse', 'rare', 'matematicos', 'num', array[]::text[]),
  ('louis-mordell', 'rare', 'matematicos', 'num', array[]::text[]),
  ('klaus-roth', 'rare', 'matematicos', 'num', array[]::text[]),
  ('chen-jingrun', 'rare', 'matematicos', 'num', array[]::text[]),
  ('harald-helfgott', 'rare', 'matematicos', 'num', array[]::text[]),
  ('roger-apery', 'rare', 'matematicos', 'num', array[]::text[]),
  ('edouard-lucas', 'rare', 'matematicos', 'num', array[]::text[]),
  ('derrick-henry-lehmer', 'rare', 'matematicos', 'num', array[]::text[]),
  ('adolf-hurwitz', 'rare', 'matematicos', 'num', array[]::text[]),
  ('rudolf-clebsch', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('julius-plucker', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('max-dehn', 'rare', 'matematicos', 'top', array[]::text[]),
  ('ernst-witt', 'rare', 'matematicos', 'alg', array[]::text[]),
  ('stephen-kleene', 'rare', 'matematicos', 'log', array[]::text[]),
  ('gerhard-gentzen', 'rare', 'matematicos', 'log', array[]::text[]),
  ('emil-post', 'rare', 'matematicos', 'log', array[]::text[]),
  ('abraham-robinson', 'rare', 'matematicos', 'log', array[]::text[]),
  ('dana-scott', 'rare', 'matematicos', 'log', array[]::text[]),
  ('stephen-cook', 'rare', 'matematicos', 'log', array[]::text[]),
  ('leonid-levin', 'rare', 'matematicos', 'log', array[]::text[]),
  ('hilary-putnam', 'rare', 'matematicos', 'log', array[]::text[]),
  ('martin-davis', 'rare', 'matematicos', 'log', array[]::text[]),
  ('william-lawvere', 'rare', 'matematicos', 'alg', array[]::text[]),
  ('aleksandr-sharkovski', 'rare', 'matematicos', 'din', array[]::text[]),
  ('mitchell-feigenbaum', 'rare', 'matematicos', 'din', array[]::text[]),
  ('balthasar-van-der-pol', 'rare', 'matematicos', 'din', array[]::text[]),
  ('alfred-lotka', 'rare', 'matematicos', 'din', array[]::text[]),
  ('jurgen-moser', 'rare', 'matematicos', 'din', array[]::text[]),
  ('richard-courant', 'rare', 'matematicos', 'apl', array[]::text[]),
  ('kurt-otto-friedrichs', 'rare', 'matematicos', 'apl', array[]::text[]),
  ('hans-lewy', 'rare', 'matematicos', 'ana', array[]::text[]),
  ('peter-lax', 'rare', 'matematicos', 'apl', array[]::text[]),
  ('james-wilkinson', 'rare', 'matematicos', 'apl', array[]::text[]),
  ('cleve-moler', 'rare', 'matematicos', 'apl', array[]::text[]),
  ('leonid-kantorovich', 'rare', 'matematicos', 'apl', array[]::text[]),
  ('george-dantzig', 'rare', 'matematicos', 'apl', array[]::text[]),
  ('richard-bellman', 'rare', 'matematicos', 'apl', array[]::text[]),
  ('lloyd-shapley', 'rare', 'matematicos', 'apl', array[]::text[]),
  ('andrew-yao', 'rare', 'matematicos', 'apl', array[]::text[]),
  ('john-wallis-tukey', 'rare', 'matematicos', 'apl', array[]::text[]),
  ('gabor-szego', 'rare', 'matematicos', 'ana', array[]::text[]),
  ('nilakantha-somayaji', 'rare', 'matematicos', 'ana', array[]::text[]),
  ('lazare-carnot', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('gaston-darboux', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('federigo-enriques', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('rene-baire', 'rare', 'matematicos', 'ana', array[]::text[]),
  ('jan-ukasiewicz', 'rare', 'matematicos', 'log', array[]::text[]),
  ('thoralf-skolem', 'rare', 'matematicos', 'log', array[]::text[]),
  ('jacques-herbrand', 'rare', 'matematicos', 'log', array[]::text[]),
  ('vladimir-drinfeld', 'rare', 'matematicos', 'alg', array[]::text[]),
  ('laurent-lafforgue', 'rare', 'matematicos', 'num', array[]::text[]),
  ('stanislav-smirnov', 'rare', 'matematicos', 'pro', array[]::text[]),
  ('elon-lindenstrauss', 'rare', 'matematicos', 'din', array[]::text[]),
  ('curtis-mcmullen', 'rare', 'matematicos', 'din', array[]::text[]),
  ('pierre-louis-lions', 'rare', 'matematicos', 'ana', array[]::text[]),
  ('jean-christophe-yoccoz', 'rare', 'matematicos', 'din', array[]::text[]),
  ('efim-zelmanov', 'rare', 'matematicos', 'alg', array[]::text[]),
  ('raoul-bott', 'rare', 'matematicos', 'top', array[]::text[]),
  ('isadore-singer', 'rare', 'matematicos', 'top', array[]::text[]),
  ('louis-nirenberg', 'rare', 'matematicos', 'ana', array[]::text[]),
  ('william-feller', 'rare', 'matematicos', 'pro', array[]::text[]),
  ('george-box', 'rare', 'matematicos', 'pro', array[]::text[]),
  ('richard-karp', 'rare', 'matematicos', 'com', array[]::text[]),
  ('michael-rabin', 'rare', 'matematicos', 'log', array[]::text[]),
  ('leslie-valiant', 'rare', 'matematicos', 'log', array[]::text[]),
  ('joan-birman', 'rare', 'matematicos', 'top', array[]::text[]),
  ('doris-schattschneider', 'rare', 'matematicos', 'geo', array[]::text[]),
  ('rudolf-kalman', 'rare', 'matematicos', 'apl', array[]::text[]),
  ('david-ruelle', 'rare', 'matematicos', 'din', array[]::text[]),
  ('floris-takens', 'rare', 'matematicos', 'din', array[]::text[]),
  ('james-yorke', 'rare', 'matematicos', 'din', array[]::text[]),
  ('douglas-hofstadter', 'rare', 'matematicos', 'log', array[]::text[]),
  ('elwyn-berlekamp', 'rare', 'matematicos', 'com', array[]::text[]),
  ('richard-guy', 'rare', 'matematicos', 'com', array[]::text[]),
  ('bill-gosper', 'rare', 'matematicos', 'com', array[]::text[]),
  ('jonathan-borwein', 'rare', 'matematicos', 'num', array[]::text[]),
  ('daniel-shanks', 'rare', 'matematicos', 'num', array[]::text[]),
  ('fan-chung', 'rare', 'matematicos', 'com', array[]::text[]),
  ('robert-aumann', 'rare', 'matematicos', 'apl', array[]::text[]),
  ('john-harsanyi', 'rare', 'matematicos', 'apl', array[]::text[]),
  ('oskar-morgenstern', 'rare', 'matematicos', 'apl', array[]::text[]),
  ('harry-markowitz', 'rare', 'matematicos', 'apl', array[]::text[]),
  ('john-kelly-jr', 'rare', 'matematicos', 'pro', array[]::text[]),
  ('edward-thorp', 'rare', 'matematicos', 'pro', array[]::text[]),
  ('stephen-wolfram', 'rare', 'matematicos', 'com', array[]::text[]),
  ('w-t-tutte', 'rare', 'matematicos', 'com', array[]::text[]),
  ('alfred-renyi', 'rare', 'matematicos', 'pro', array[]::text[]),
  ('bela-bollobas', 'rare', 'matematicos', 'com', array[]::text[]),
  ('grigori-margulis', 'rare', 'matematicos', 'alg', array[]::text[]),
  ('oded-schramm', 'rare', 'matematicos', 'pro', array[]::text[]),
  ('andrei-okunkov', 'rare', 'matematicos', 'pro', array[]::text[]),
  ('harry-kesten', 'rare', 'matematicos', 'pro', array[]::text[]),
  ('s-r-srinivasa-varadhan', 'rare', 'matematicos', 'pro', array[]::text[]),
  ('kenkichi-iwasawa', 'rare', 'matematicos', 'num', array[]::text[]),
  ('teorema-de-tales', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-del-valor-intermedio', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-bolzano', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-weierstrass', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-rolle', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('regla-de-l-hopital', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-bolzano-weierstrass', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-heine-borel', 'rare', 'teoremas', 'top', array[]::text[]),
  ('teorema-de-green', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-la-divergencia', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-fubini', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-la-convergencia-dominada', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-wilson', 'rare', 'teoremas', 'num', array[]::text[]),
  ('teorema-de-euler-sobre-congruencias', 'rare', 'teoremas', 'num', array[]::text[]),
  ('identidad-de-bezout', 'rare', 'teoremas', 'num', array[]::text[]),
  ('teorema-de-lagrange-sobre-grupos', 'rare', 'teoremas', 'alg', array[]::text[]),
  ('primer-teorema-de-isomorfia', 'rare', 'teoremas', 'alg', array[]::text[]),
  ('teorema-de-cayley', 'rare', 'teoremas', 'alg', array[]::text[]),
  ('teorema-de-cayley-hamilton', 'rare', 'teoremas', 'alg', array[]::text[]),
  ('teorema-rango-nulidad', 'rare', 'teoremas', 'alg', array[]::text[]),
  ('teorema-de-rouche-frobenius', 'rare', 'teoremas', 'alg', array[]::text[]),
  ('teorema-del-binomio', 'rare', 'teoremas', 'alg', array[]::text[]),
  ('formula-de-de-moivre', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('formula-de-euler', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('formula-de-stirling', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('desigualdad-de-cauchy-schwarz', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('desigualdad-triangular', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('desigualdad-isoperimetrica', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('desigualdad-de-jensen', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('desigualdad-de-chebyshev', 'rare', 'teoremas', 'pro', array[]::text[]),
  ('problema-de-los-siete-puentes-de-konigsberg', 'rare', 'teoremas', 'com', array[]::text[]),
  ('teorema-de-kuratowski', 'rare', 'teoremas', 'com', array[]::text[]),
  ('teorema-de-hall', 'rare', 'teoremas', 'com', array[]::text[]),
  ('teorema-de-turan', 'rare', 'teoremas', 'com', array[]::text[]),
  ('teorema-del-flujo-maximo-y-corte-minimo', 'rare', 'teoremas', 'com', array[]::text[]),
  ('teorema-de-los-numeros-pentagonales', 'rare', 'teoremas', 'num', array[]::text[]),
  ('teorema-de-borsuk-ulam', 'rare', 'teoremas', 'top', array[]::text[]),
  ('teorema-del-sandwich-de-jamon', 'rare', 'teoremas', 'top', array[]::text[]),
  ('teorema-de-seifert-van-kampen', 'rare', 'teoremas', 'top', array[]::text[]),
  ('teorema-de-clasificacion-de-superficies', 'rare', 'teoremas', 'top', array[]::text[]),
  ('teorema-de-zermelo-del-buen-orden', 'rare', 'teoremas', 'log', array[]::text[]),
  ('lema-de-zorn', 'rare', 'teoremas', 'log', array[]::text[]),
  ('teorema-de-lowenheim-skolem', 'rare', 'teoremas', 'log', array[]::text[]),
  ('teorema-de-compacidad', 'rare', 'teoremas', 'log', array[]::text[]),
  ('teorema-de-perron-frobenius', 'rare', 'teoremas', 'alg', array[]::text[]),
  ('teorema-de-picard-lindelof', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-aproximacion-de-weierstrass', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-baire', 'rare', 'teoremas', 'top', array[]::text[]),
  ('teorema-de-ptolomeo', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-morley', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-desargues', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-pascal', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('porismo-de-poncelet', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('periodo-tres-implica-caos', 'rare', 'teoremas', 'din', array[]::text[]),
  ('teorema-de-poincare-bendixson', 'rare', 'teoremas', 'din', array[]::text[]),
  ('teorema-de-recurrencia-de-poincare', 'rare', 'teoremas', 'din', array[]::text[]),
  ('teorema-ergodico-de-birkhoff', 'rare', 'teoremas', 'din', array[]::text[]),
  ('teorema-kam', 'rare', 'teoremas', 'din', array[]::text[]),
  ('lema-de-yoneda', 'rare', 'teoremas', 'alg', array[]::text[]),
  ('teorema-de-krull', 'rare', 'teoremas', 'alg', array[]::text[]),
  ('teorema-de-los-dos-cuadrados-de-fermat', 'rare', 'teoremas', 'num', array[]::text[]),
  ('teorema-de-euclides-euler', 'rare', 'teoremas', 'num', array[]::text[]),
  ('postulado-de-bertrand', 'rare', 'teoremas', 'num', array[]::text[]),
  ('teorema-de-inmersion-de-nash', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-radon-nikodym', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('lema-de-fatou', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-la-convergencia-monotona', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('criterio-m-de-weierstrass', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-dini', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-reordenacion-de-riemann', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-la-funcion-implicita', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-stokes', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-la-integral-de-cauchy', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-morera', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('lema-de-schwarz', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('principio-de-identidad', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('principio-del-argumento', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('ecuaciones-de-cauchy-riemann', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('desigualdad-de-holder', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('desigualdad-de-minkowski', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('desigualdad-de-young', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('desigualdad-de-bessel', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('identidad-de-parseval', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('identidad-del-paralelogramo', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-la-proyeccion', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-convolucion', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-fejer', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-lusin', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-egorov', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-diferenciacion-de-lebesgue', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-peano', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('desigualdad-de-gronwall', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('desigualdad-de-poincare', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('segundo-teorema-de-isomorfia', 'rare', 'teoremas', 'alg', array[]::text[]),
  ('teorema-de-cauchy-sobre-grupos', 'rare', 'teoremas', 'alg', array[]::text[]),
  ('formula-de-las-clases', 'rare', 'teoremas', 'alg', array[]::text[]),
  ('lema-de-burnside', 'rare', 'teoremas', 'alg', array[]::text[]),
  ('teorema-de-la-orbita-y-el-estabilizador', 'rare', 'teoremas', 'alg', array[]::text[]),
  ('criterio-de-eisenstein', 'rare', 'teoremas', 'alg', array[]::text[]),
  ('lema-de-gauss', 'rare', 'teoremas', 'alg', array[]::text[]),
  ('lema-de-nakayama', 'rare', 'teoremas', 'alg', array[]::text[]),
  ('teorema-del-elemento-primitivo', 'rare', 'teoremas', 'alg', array[]::text[]),
  ('proceso-de-gram-schmidt', 'rare', 'teoremas', 'alg', array[]::text[]),
  ('ley-de-inercia-de-sylvester', 'rare', 'teoremas', 'alg', array[]::text[]),
  ('teorema-de-los-circulos-de-gershgorin', 'rare', 'teoremas', 'alg', array[]::text[]),
  ('regla-de-los-signos-de-descartes', 'rare', 'teoremas', 'alg', array[]::text[]),
  ('formula-de-cardano', 'rare', 'teoremas', 'alg', array[]::text[]),
  ('producto-de-euler', 'rare', 'teoremas', 'num', array[]::text[]),
  ('formula-de-inversion-de-mobius', 'rare', 'teoremas', 'num', array[]::text[]),
  ('teorema-de-aproximacion-de-dirichlet', 'rare', 'teoremas', 'num', array[]::text[]),
  ('teorema-de-lagrange-sobre-fracciones-continuas', 'rare', 'teoremas', 'num', array[]::text[]),
  ('teorema-de-zeckendorf', 'rare', 'teoremas', 'num', array[]::text[]),
  ('teorema-de-lucas', 'rare', 'teoremas', 'num', array[]::text[]),
  ('lema-de-hensel', 'rare', 'teoremas', 'num', array[]::text[]),
  ('ley-de-benford', 'rare', 'teoremas', 'num', array[]::text[]),
  ('teorema-de-los-tres-cuadrados', 'rare', 'teoremas', 'num', array[]::text[]),
  ('lema-de-urysohn', 'rare', 'teoremas', 'top', array[]::text[]),
  ('teorema-de-extension-de-tietze', 'rare', 'teoremas', 'top', array[]::text[]),
  ('teorema-de-invariancia-del-dominio', 'rare', 'teoremas', 'top', array[]::text[]),
  ('teorema-de-la-mariposa', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-stewart', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-papo', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-brianchon', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-feuerbach', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-descartes-sobre-circulos', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-euler-del-triangulo', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-pappus-guldin', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('principio-de-cavalieri', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-poncelet-steiner', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-gauss-wantzel', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-holditch', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-fundamental-de-las-curvas', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-clairaut', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-meusnier', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-minkowski', 'rare', 'teoremas', 'num', array[]::text[]),
  ('teorema-de-helly', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-dilworth', 'rare', 'teoremas', 'com', array[]::text[]),
  ('teorema-de-sperner', 'rare', 'teoremas', 'com', array[]::text[]),
  ('lema-de-sperner', 'rare', 'teoremas', 'com', array[]::text[]),
  ('teorema-de-erdos-ko-rado', 'rare', 'teoremas', 'com', array[]::text[]),
  ('teorema-de-erdos-szekeres', 'rare', 'teoremas', 'com', array[]::text[]),
  ('teorema-de-van-der-waerden', 'rare', 'teoremas', 'com', array[]::text[]),
  ('teorema-de-konig', 'rare', 'teoremas', 'com', array[]::text[]),
  ('teorema-de-menger', 'rare', 'teoremas', 'com', array[]::text[]),
  ('teorema-de-dirac-sobre-ciclos', 'rare', 'teoremas', 'com', array[]::text[]),
  ('teorema-de-kirchhoff', 'rare', 'teoremas', 'com', array[]::text[]),
  ('teorema-de-vizing', 'rare', 'teoremas', 'com', array[]::text[]),
  ('identidad-de-vandermonde', 'rare', 'teoremas', 'com', array[]::text[]),
  ('teorema-de-los-monos-infinitos', 'rare', 'teoremas', 'pro', array[]::text[]),
  ('desigualdad-de-markov', 'rare', 'teoremas', 'pro', array[]::text[]),
  ('teorema-de-gauss-markov', 'rare', 'teoremas', 'pro', array[]::text[]),
  ('cota-de-cramer-rao', 'rare', 'teoremas', 'pro', array[]::text[]),
  ('teorema-de-glivenko-cantelli', 'rare', 'teoremas', 'pro', array[]::text[]),
  ('teorema-del-votante', 'rare', 'teoremas', 'pro', array[]::text[]),
  ('teorema-de-parada-opcional', 'rare', 'teoremas', 'pro', array[]::text[]),
  ('teorema-de-deduccion', 'rare', 'teoremas', 'log', array[]::text[]),
  ('teorema-de-la-jerarquia-temporal', 'rare', 'teoremas', 'log', array[]::text[]),
  ('teorema-del-valor-medio-de-cauchy', 'rare', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-los-cinco-colores', 'rare', 'teoremas', 'com', array[]::text[]),
  ('proceso-de-galton-watson', 'rare', 'teoremas', 'pro', array[]::text[]),
  ('urna-de-polya', 'rare', 'teoremas', 'pro', array[]::text[]),
  ('ley-del-arcoseno', 'rare', 'teoremas', 'pro', array[]::text[]),
  ('teorema-de-de-finetti', 'rare', 'teoremas', 'pro', array[]::text[]),
  ('teorema-de-routh', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-van-aubel', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-miquel', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-japones', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-erdos-mordell', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-steiner-lehmus', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('recta-de-simson', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-pitot', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-los-tres-circulos-de-monge', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-schoenflies', 'rare', 'teoremas', 'top', array[]::text[]),
  ('problema-de-dido', 'rare', 'teoremas', 'geo', array[]::text[]),
  ('continuidad', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('serie-de-taylor', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('serie-de-fourier', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('funcion-holomorfa', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('delta-de-dirac', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('transformada-de-laplace', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('gradiente', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('laplaciano', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('ecuacion-diferencial', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('ecuacion-del-calor', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('ecuacion-de-ondas', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('espacio-de-banach', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('espacio-metrico', 'rare', 'definiciones', 'top', array[]::text[]),
  ('topologia', 'rare', 'definiciones', 'top', array[]::text[]),
  ('compacidad', 'rare', 'definiciones', 'top', array[]::text[]),
  ('homeomorfismo', 'rare', 'definiciones', 'top', array[]::text[]),
  ('caracteristica-de-euler', 'rare', 'definiciones', 'top', array[]::text[]),
  ('nudo', 'rare', 'definiciones', 'top', array[]::text[]),
  ('toro', 'rare', 'definiciones', 'top', array[]::text[]),
  ('espacio-proyectivo', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('geodesica', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('geometria-hiperbolica', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('anillo', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('cuerpo', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('ideal', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('homomorfismo', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('grupo-simetrico', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('autovalores-y-autovectores', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('determinante', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('cuerpo-finito', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('producto-tensorial', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('funtor', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('funcion-phi-de-euler', 'rare', 'definiciones', 'num', array[]::text[]),
  ('funcion-de-mobius', 'rare', 'definiciones', 'num', array[]::text[]),
  ('congruencia', 'rare', 'definiciones', 'num', array[]::text[]),
  ('fraccion-continua', 'rare', 'definiciones', 'num', array[]::text[]),
  ('ecuacion-de-pell', 'rare', 'definiciones', 'num', array[]::text[]),
  ('numero-algebraico', 'rare', 'definiciones', 'num', array[]::text[]),
  ('constante-de-euler-mascheroni', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('criptografia-rsa', 'rare', 'definiciones', 'num', array[]::text[]),
  ('numero-cardinal', 'rare', 'definiciones', 'log', array[]::text[]),
  ('numero-ordinal', 'rare', 'definiciones', 'log', array[]::text[]),
  ('axiomas-de-peano', 'rare', 'definiciones', 'log', array[]::text[]),
  ('paradoja-de-russell', 'rare', 'definiciones', 'log', array[]::text[]),
  ('calculo-lambda', 'rare', 'definiciones', 'log', array[]::text[]),
  ('funcion-de-ackermann', 'rare', 'definiciones', 'log', array[]::text[]),
  ('numero-de-ramsey', 'rare', 'definiciones', 'com', array[]::text[]),
  ('grafo', 'rare', 'definiciones', 'com', array[]::text[]),
  ('funcion-generatriz', 'rare', 'definiciones', 'com', array[]::text[]),
  ('numeros-de-catalan', 'rare', 'definiciones', 'com', array[]::text[]),
  ('cadena-de-markov', 'rare', 'definiciones', 'pro', array[]::text[]),
  ('movimiento-browniano', 'rare', 'definiciones', 'pro', array[]::text[]),
  ('martingala', 'rare', 'definiciones', 'pro', array[]::text[]),
  ('distribucion-de-poisson', 'rare', 'definiciones', 'pro', array[]::text[]),
  ('espacio-de-probabilidad', 'rare', 'definiciones', 'pro', array[]::text[]),
  ('entropia-de-shannon', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('aplicacion-logistica', 'rare', 'definiciones', 'din', array[]::text[]),
  ('conjunto-de-cantor', 'rare', 'definiciones', 'din', array[]::text[]),
  ('triangulo-de-sierpinski', 'rare', 'definiciones', 'din', array[]::text[]),
  ('curva-de-koch', 'rare', 'definiciones', 'din', array[]::text[]),
  ('conjunto-de-julia', 'rare', 'definiciones', 'din', array[]::text[]),
  ('exponente-de-liapunov', 'rare', 'definiciones', 'din', array[]::text[]),
  ('metodo-de-newton', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('transformada-rapida-de-fourier', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('equilibrio-de-nash', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('multiplicadores-de-lagrange', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('teselacion-de-penrose', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('integral-de-lebesgue-stieltjes', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('integral-de-riemann', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('sucesion-de-funciones', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('serie-de-potencias', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('serie-de-laurent', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('continuidad-uniforme', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('sucesion-de-cauchy', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('funcion-lipschitziana', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('funcion-de-variacion-acotada', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('funcion-absolutamente-continua', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('limite-superior-e-inferior', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('matriz-jacobiana', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('matriz-hessiana', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('divergencia', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('rotacional', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('convolucion', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('escalera-del-diablo', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('fenomeno-de-gibbs', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('nucleo-de-dirichlet', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('sigma-algebra', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('funcion-medible', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('conjunto-de-vitali', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('conjunto-de-medida-nula', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('medida-de-haar', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('espacio-prehilbertiano', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('proyeccion-ortogonal', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('base-ortonormal', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('norma', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('operador-acotado', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('operador-compacto', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('operador-autoadjunto', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('espectro-de-un-operador', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('convergencia-debil', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('derivada-debil', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('algebra-de-banach', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('c-algebra', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('funcion-de-green', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('espacio-de-schwartz', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('funcion-meromorfa', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('singularidad-esencial', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('residuo', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('indice-de-una-curva', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('transformacion-de-mobius', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('transformacion-conforme', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('esfera-de-riemann', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('continuacion-analitica', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('funcion-armonica', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('funcion-eliptica', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('funcion-p-de-weierstrass', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('funcion-theta', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('funcion-beta', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('funciones-de-bessel', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('funcion-w-de-lambert', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('funcion-hipergeometrica', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('integral-eliptica', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('polinomios-ortogonales', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('polinomios-de-chebyshev', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('polinomios-de-legendre', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('polinomios-de-hermite', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('dimension-de-hausdorff', 'rare', 'definiciones', 'din', array[]::text[]),
  ('grupo-ciclico', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('subgrupo-normal', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('grupo-cociente', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('grupo-alternado', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('grupo-diedrico', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('grupo-libre', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('accion-de-un-grupo', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('clase-de-conjugacion', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('producto-semidirecto', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('grupo-resoluble', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('grupo-lineal-general', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('grupo-ortogonal', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('grafo-de-cayley', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('grupo-de-trenzas', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('grupo-cuaternio', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('extension-de-cuerpos', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('clausura-algebraica', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('polinomio-irreducible', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('polinomio-ciclotomico', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('anillos-zn', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('cuerpos-zp', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('dominio-de-integridad', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('dominio-de-ideales-principales', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('dominio-de-factorizacion-unica', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('ideal-primo', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('ideal-maximal', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('anillo-cociente', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('anillo-noetheriano', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('enteros-de-gauss', 'rare', 'definiciones', 'num', array[]::text[]),
  ('localizacion', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('sucesion-exacta', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('caracter-de-un-grupo', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('sistema-de-raices', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('diagrama-de-dynkin', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('algebra-de-clifford', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('funtor-adjunto', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('transformacion-natural', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('topos', 'rare', 'definiciones', 'log', array[]::text[]),
  ('base-de-grobner', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('forma-canonica-de-jordan', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('descomposicion-en-valores-singulares', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('forma-cuadratica', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('matriz-definida-positiva', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('producto-exterior', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('tensor', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('exponencial-de-una-matriz', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('cuerpo-de-numeros', 'rare', 'definiciones', 'num', array[]::text[]),
  ('grupo-de-clases-de-ideales', 'rare', 'definiciones', 'num', array[]::text[]),
  ('residuo-cuadratico', 'rare', 'definiciones', 'num', array[]::text[]),
  ('simbolo-de-legendre', 'rare', 'definiciones', 'num', array[]::text[]),
  ('raiz-primitiva', 'rare', 'definiciones', 'num', array[]::text[]),
  ('funcion-contador-de-primos', 'rare', 'definiciones', 'num', array[]::text[]),
  ('caracter-de-dirichlet', 'rare', 'definiciones', 'num', array[]::text[]),
  ('serie-de-dirichlet', 'rare', 'definiciones', 'num', array[]::text[]),
  ('funcion-de-von-mangoldt', 'rare', 'definiciones', 'num', array[]::text[]),
  ('numero-de-carmichael', 'rare', 'definiciones', 'num', array[]::text[]),
  ('numero-normal', 'rare', 'definiciones', 'num', array[]::text[]),
  ('numero-de-liouville', 'rare', 'definiciones', 'num', array[]::text[]),
  ('constante-de-apery', 'rare', 'definiciones', 'num', array[]::text[]),
  ('particion-de-un-entero', 'rare', 'definiciones', 'num', array[]::text[]),
  ('funcion-tau-de-ramanujan', 'rare', 'definiciones', 'num', array[]::text[]),
  ('espiral-de-ulam', 'rare', 'definiciones', 'num', array[]::text[]),
  ('numero-de-skewes', 'rare', 'definiciones', 'num', array[]::text[]),
  ('ecuacion-diofantica', 'rare', 'definiciones', 'num', array[]::text[]),
  ('funcion-divisor', 'rare', 'definiciones', 'num', array[]::text[]),
  ('curva-modular', 'rare', 'definiciones', 'num', array[]::text[]),
  ('numeros-constructibles', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('test-de-miller-rabin', 'rare', 'definiciones', 'num', array[]::text[]),
  ('superficie-minima', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('catenoide', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('helicoide', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('pseudoesfera', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('curvatura-de-una-curva', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('torsion-de-una-curva', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('triedro-de-frenet', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('primera-forma-fundamental', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('segunda-forma-fundamental', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('curvatura-de-gauss', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('curvatura-media', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('curvaturas-principales', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('aplicacion-de-gauss', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('superficie-reglada', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('superficie-desarrollable', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('triangulo-geodesico', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('triangulo-esferico', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('simbolos-de-christoffel', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('derivada-covariante', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('transporte-paralelo', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('curvatura-seccional', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('curvatura-escalar', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('variedad-riemanniana', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('aplicacion-exponencial', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('campo-de-jacobi', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('formula-de-la-primera-variacion', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('formula-de-la-segunda-variacion', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('holonomia', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('derivada-de-lie', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('derivada-exterior', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('espacio-tangente', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('fibrado-principal', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('clases-de-chern', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('variedad-de-kahler', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('topologia-de-zariski', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('genero-de-una-superficie', 'rare', 'definiciones', 'top', array[]::text[]),
  ('grassmanniana', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('variedad-abeliana', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('disco-de-poincare', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('razon-doble', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('inversion-geometrica', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('proyeccion-estereografica', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('teseracto', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('grupos-cristalograficos-planos', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('geometria-esferica', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('espacio-de-minkowski', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('diagrama-de-voronoi', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('triangulacion-de-delaunay', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('cuadratura-del-circulo', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('duplicacion-del-cubo', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('triseccion-del-angulo', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('geometria-proyectiva', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('triangulacion', 'rare', 'definiciones', 'top', array[]::text[]),
  ('complejo-simplicial', 'rare', 'definiciones', 'top', array[]::text[]),
  ('complejo-cw', 'rare', 'definiciones', 'top', array[]::text[]),
  ('numeros-de-betti', 'rare', 'definiciones', 'top', array[]::text[]),
  ('equivalencia-homotopica', 'rare', 'definiciones', 'top', array[]::text[]),
  ('espacio-simplemente-conexo', 'rare', 'definiciones', 'top', array[]::text[]),
  ('grado-de-una-aplicacion', 'rare', 'definiciones', 'top', array[]::text[]),
  ('espacio-de-hausdorff', 'rare', 'definiciones', 'top', array[]::text[]),
  ('topologia-producto', 'rare', 'definiciones', 'top', array[]::text[]),
  ('topologia-cociente', 'rare', 'definiciones', 'top', array[]::text[]),
  ('compactificacion-de-alexandrov', 'rare', 'definiciones', 'top', array[]::text[]),
  ('curva-seno-del-topologo', 'rare', 'definiciones', 'top', array[]::text[]),
  ('variedad-orientable', 'rare', 'definiciones', 'top', array[]::text[]),
  ('plano-proyectivo-real', 'rare', 'definiciones', 'top', array[]::text[]),
  ('suma-conexa', 'rare', 'definiciones', 'top', array[]::text[]),
  ('esfera-cornuda-de-alexander', 'rare', 'definiciones', 'top', array[]::text[]),
  ('polinomio-de-jones', 'rare', 'definiciones', 'top', array[]::text[]),
  ('polinomio-de-alexander', 'rare', 'definiciones', 'top', array[]::text[]),
  ('movimientos-de-reidemeister', 'rare', 'definiciones', 'top', array[]::text[]),
  ('numero-de-enlace', 'rare', 'definiciones', 'top', array[]::text[]),
  ('anillos-de-borromeo', 'rare', 'definiciones', 'top', array[]::text[]),
  ('funcion-de-morse', 'rare', 'definiciones', 'top', array[]::text[]),
  ('cobordismo', 'rare', 'definiciones', 'top', array[]::text[]),
  ('difeomorfismo', 'rare', 'definiciones', 'top', array[]::text[]),
  ('particion-de-la-unidad', 'rare', 'definiciones', 'top', array[]::text[]),
  ('homologia-persistente', 'rare', 'definiciones', 'top', array[]::text[]),
  ('espacio-metrico-completo', 'rare', 'definiciones', 'top', array[]::text[]),
  ('grafo-plano', 'rare', 'definiciones', 'com', array[]::text[]),
  ('coloracion-de-grafos', 'rare', 'definiciones', 'com', array[]::text[]),
  ('polinomio-cromatico', 'rare', 'definiciones', 'com', array[]::text[]),
  ('grafo-de-petersen', 'rare', 'definiciones', 'com', array[]::text[]),
  ('matriz-laplaciana', 'rare', 'definiciones', 'com', array[]::text[]),
  ('grafo-aleatorio', 'rare', 'definiciones', 'com', array[]::text[]),
  ('grafo-expansor', 'rare', 'definiciones', 'com', array[]::text[]),
  ('menor-de-un-grafo', 'rare', 'definiciones', 'com', array[]::text[]),
  ('problema-del-viajante', 'rare', 'definiciones', 'com', array[]::text[]),
  ('numeros-de-stirling', 'rare', 'definiciones', 'com', array[]::text[]),
  ('numeros-de-bell', 'rare', 'definiciones', 'com', array[]::text[]),
  ('plano-de-fano', 'rare', 'definiciones', 'com', array[]::text[]),
  ('matroide', 'rare', 'definiciones', 'com', array[]::text[]),
  ('tabla-de-young', 'rare', 'definiciones', 'com', array[]::text[]),
  ('conjunto-parcialmente-ordenado', 'rare', 'definiciones', 'log', array[]::text[]),
  ('contraste-de-hipotesis', 'rare', 'definiciones', 'pro', array[]::text[]),
  ('intervalo-de-confianza', 'rare', 'definiciones', 'pro', array[]::text[]),
  ('p-valor', 'rare', 'definiciones', 'pro', array[]::text[]),
  ('maxima-verosimilitud', 'rare', 'definiciones', 'pro', array[]::text[]),
  ('regresion-lineal', 'rare', 'definiciones', 'pro', array[]::text[]),
  ('inferencia-bayesiana', 'rare', 'definiciones', 'pro', array[]::text[]),
  ('analisis-de-componentes-principales', 'rare', 'definiciones', 'pro', array[]::text[]),
  ('funcion-caracteristica', 'rare', 'definiciones', 'pro', array[]::text[]),
  ('esperanza-condicionada', 'rare', 'definiciones', 'pro', array[]::text[]),
  ('proceso-estocastico', 'rare', 'definiciones', 'pro', array[]::text[]),
  ('paseo-aleatorio', 'rare', 'definiciones', 'pro', array[]::text[]),
  ('proceso-de-poisson', 'rare', 'definiciones', 'pro', array[]::text[]),
  ('distribucion-t-de-student', 'rare', 'definiciones', 'pro', array[]::text[]),
  ('distribucion-chi2', 'rare', 'definiciones', 'pro', array[]::text[]),
  ('distribucion-de-cauchy', 'rare', 'definiciones', 'pro', array[]::text[]),
  ('distribucion-de-pareto', 'rare', 'definiciones', 'pro', array[]::text[]),
  ('convergencia-en-probabilidad', 'rare', 'definiciones', 'pro', array[]::text[]),
  ('convergencia-casi-segura', 'rare', 'definiciones', 'pro', array[]::text[]),
  ('convergencia-en-distribucion', 'rare', 'definiciones', 'pro', array[]::text[]),
  ('percolacion', 'rare', 'definiciones', 'pro', array[]::text[]),
  ('matriz-aleatoria', 'rare', 'definiciones', 'pro', array[]::text[]),
  ('aguja-de-buffon', 'rare', 'definiciones', 'pro', array[]::text[]),
  ('paradoja-de-san-petersburgo', 'rare', 'definiciones', 'pro', array[]::text[]),
  ('paradoja-de-simpson', 'rare', 'definiciones', 'pro', array[]::text[]),
  ('paradoja-de-bertrand', 'rare', 'definiciones', 'pro', array[]::text[]),
  ('metodo-de-montecarlo', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('hipotesis-del-continuo', 'rare', 'definiciones', 'log', array[]::text[]),
  ('conjunto-numerable', 'rare', 'definiciones', 'log', array[]::text[]),
  ('argumento-diagonal-de-cantor', 'rare', 'definiciones', 'log', array[]::text[]),
  ('hotel-de-hilbert', 'rare', 'definiciones', 'log', array[]::text[]),
  ('logica-de-primer-orden', 'rare', 'definiciones', 'log', array[]::text[]),
  ('modelo', 'rare', 'definiciones', 'log', array[]::text[]),
  ('tesis-de-church-turing', 'rare', 'definiciones', 'log', array[]::text[]),
  ('conjunto-recursivamente-enumerable', 'rare', 'definiciones', 'log', array[]::text[]),
  ('funcion-recursiva', 'rare', 'definiciones', 'log', array[]::text[]),
  ('clase-p', 'rare', 'definiciones', 'log', array[]::text[]),
  ('castor-atareado', 'rare', 'definiciones', 'log', array[]::text[]),
  ('ultrafiltro', 'rare', 'definiciones', 'log', array[]::text[]),
  ('numero-de-godel', 'rare', 'definiciones', 'log', array[]::text[]),
  ('logica-intuicionista', 'rare', 'definiciones', 'log', array[]::text[]),
  ('teoria-de-tipos', 'rare', 'definiciones', 'log', array[]::text[]),
  ('asistente-de-demostracion', 'rare', 'definiciones', 'log', array[]::text[]),
  ('paradoja-del-mentiroso', 'rare', 'definiciones', 'log', array[]::text[]),
  ('paradojas-de-zenon', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('automata-finito', 'rare', 'definiciones', 'log', array[]::text[]),
  ('induccion-transfinita', 'rare', 'definiciones', 'log', array[]::text[]),
  ('diagrama-de-fases', 'rare', 'definiciones', 'din', array[]::text[]),
  ('punto-de-equilibrio', 'rare', 'definiciones', 'din', array[]::text[]),
  ('estabilidad-de-liapunov', 'rare', 'definiciones', 'din', array[]::text[]),
  ('funcion-de-liapunov', 'rare', 'definiciones', 'din', array[]::text[]),
  ('nodo-foco-y-silla', 'rare', 'definiciones', 'din', array[]::text[]),
  ('ciclo-limite', 'rare', 'definiciones', 'din', array[]::text[]),
  ('bifurcacion', 'rare', 'definiciones', 'din', array[]::text[]),
  ('bifurcacion-de-hopf', 'rare', 'definiciones', 'din', array[]::text[]),
  ('constante-de-feigenbaum', 'rare', 'definiciones', 'din', array[]::text[]),
  ('herradura-de-smale', 'rare', 'definiciones', 'din', array[]::text[]),
  ('seccion-de-poincare', 'rare', 'definiciones', 'din', array[]::text[]),
  ('ergodicidad', 'rare', 'definiciones', 'din', array[]::text[]),
  ('gato-de-arnold', 'rare', 'definiciones', 'din', array[]::text[]),
  ('oscilador-de-van-der-pol', 'rare', 'definiciones', 'din', array[]::text[]),
  ('ecuaciones-de-lotka-volterra', 'rare', 'definiciones', 'din', array[]::text[]),
  ('modelo-sir', 'rare', 'definiciones', 'din', array[]::text[]),
  ('sistema-hamiltoniano', 'rare', 'definiciones', 'din', array[]::text[]),
  ('ecuacion-de-euler-lagrange', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('braquistocrona', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('ecuacion-en-derivadas-parciales', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('ecuacion-de-laplace', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('ecuacion-de-poisson', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('ecuacion-kdv', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('soliton', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('ecuacion-de-burgers', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('solucion-debil', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('efecto-runge', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('nodos-de-chebyshev', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('metodos-de-runge-kutta', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('metodo-de-euler-implicito', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('problema-rigido', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('metodo-multipaso', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('metodo-de-crank-nicolson', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('diferencias-finitas', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('metodo-de-los-elementos-finitos', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('condicion-cfl', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('cuadratura-de-gauss', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('regla-de-simpson', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('spline-cubico', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('curva-de-bezier', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('descomposicion-lu', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('descomposicion-qr', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('descomposicion-de-cholesky', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('numero-de-condicion', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('coma-flotante', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('gradiente-conjugado', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('descenso-por-gradiente', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('programacion-lineal', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('metodo-simplex', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('condiciones-de-karush-kuhn-tucker', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('programacion-dinamica', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('ondicula', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('algoritmo-de-dijkstra', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('codigo-corrector-de-errores', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('criptografia-de-curva-eliptica', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('intercambio-de-diffie-hellman', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('dilema-del-prisionero', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('optimo-de-pareto', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('valor-de-shapley', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('modelo-de-black-scholes', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('mapa-de-la-tienda', 'rare', 'definiciones', 'din', array[]::text[]),
  ('billar-matematico', 'rare', 'definiciones', 'din', array[]::text[]),
  ('modelo-de-la-pila-de-arena', 'rare', 'definiciones', 'din', array[]::text[]),
  ('ordenamiento-rapido', 'rare', 'definiciones', 'com', array[]::text[]),
  ('busqueda-binaria', 'rare', 'definiciones', 'com', array[]::text[]),
  ('algoritmo-de-kruskal', 'rare', 'definiciones', 'com', array[]::text[]),
  ('algoritmo-de-prim', 'rare', 'definiciones', 'com', array[]::text[]),
  ('algoritmo-a', 'rare', 'definiciones', 'com', array[]::text[]),
  ('algoritmo-de-grover', 'rare', 'definiciones', 'com', array[]::text[]),
  ('algoritmo-de-karatsuba', 'rare', 'definiciones', 'num', array[]::text[]),
  ('codificacion-de-huffman', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('algoritmo-de-gale-shapley', 'rare', 'definiciones', 'com', array[]::text[]),
  ('algoritmo-de-strassen', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('deltoide', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('nefroide', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('espiral-de-teodoro', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('curva-de-peano', 'rare', 'definiciones', 'top', array[]::text[]),
  ('alfombra-de-sierpinski', 'rare', 'definiciones', 'top', array[]::text[]),
  ('arbol-de-pitagoras', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('curva-de-gosper', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('solido-de-steinmetz', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('superficie-de-boy', 'rare', 'definiciones', 'top', array[]::text[]),
  ('cuerpos-de-meissner', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('oloide', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('esfericon', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('poliedro-de-csaszar', 'rare', 'definiciones', 'top', array[]::text[]),
  ('politopo-de-120-celdas', 'rare', 'definiciones', 'geo', array[]::text[]),
  ('constante-de-kaprekar', 'rare', 'definiciones', 'num', array[]::text[]),
  ('constante-de-khinchin', 'rare', 'definiciones', 'num', array[]::text[]),
  ('constante-de-champernowne', 'rare', 'definiciones', 'num', array[]::text[]),
  ('sucesion-mirar-y-decir', 'rare', 'definiciones', 'com', array[]::text[]),
  ('sucesion-de-recaman', 'rare', 'definiciones', 'num', array[]::text[]),
  ('numeros-felices', 'rare', 'definiciones', 'num', array[]::text[]),
  ('numeros-narcisistas', 'rare', 'definiciones', 'num', array[]::text[]),
  ('numero-plastico', 'rare', 'definiciones', 'num', array[]::text[]),
  ('numero-de-plata', 'rare', 'definiciones', 'num', array[]::text[]),
  ('numeros-vampiro', 'rare', 'definiciones', 'num', array[]::text[]),
  ('numeros-de-smith', 'rare', 'definiciones', 'num', array[]::text[]),
  ('primo-de-wieferich', 'rare', 'definiciones', 'num', array[]::text[]),
  ('sucesion-de-thue-morse', 'rare', 'definiciones', 'com', array[]::text[]),
  ('sucesion-de-kolakoski', 'rare', 'definiciones', 'com', array[]::text[]),
  ('sucesion-de-golomb', 'rare', 'definiciones', 'num', array[]::text[]),
  ('sucesion-de-sylvester', 'rare', 'definiciones', 'num', array[]::text[]),
  ('sucesion-de-padovan', 'rare', 'definiciones', 'num', array[]::text[]),
  ('transformada-de-radon', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('transformada-z', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('sedeniones', 'rare', 'definiciones', 'alg', array[]::text[]),
  ('pendientes-hawaianos', 'rare', 'definiciones', 'top', array[]::text[]),
  ('recta-larga', 'rare', 'definiciones', 'top', array[]::text[]),
  ('combinador-y', 'rare', 'definiciones', 'log', array[]::text[]),
  ('problema-sat', 'rare', 'definiciones', 'log', array[]::text[]),
  ('logica-difusa', 'rare', 'definiciones', 'log', array[]::text[]),
  ('correspondencia-de-curry-howard', 'rare', 'definiciones', 'log', array[]::text[]),
  ('bootstrap', 'rare', 'definiciones', 'pro', array[]::text[]),
  ('ley-de-zipf', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('cuarteto-de-anscombe', 'rare', 'definiciones', 'pro', array[]::text[]),
  ('filtro-de-kalman', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('codigo-de-reed-solomon', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('teoria-de-colas', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('tautocrona', 'rare', 'definiciones', 'ana', array[]::text[]),
  ('problema-de-los-tres-cuerpos', 'rare', 'definiciones', 'din', array[]::text[]),
  ('puntos-de-lagrange', 'rare', 'definiciones', 'apl', array[]::text[]),
  ('conjetura-de-legendre', 'rare', 'conjeturas', 'num', array[]::text[]),
  ('existencia-de-perfectos-impares', 'rare', 'conjeturas', 'num', array[]::text[]),
  ('conjetura-de-erdos-straus', 'rare', 'conjeturas', 'num', array[]::text[]),
  ('conjetura-de-beal', 'rare', 'conjeturas', 'num', array[]::text[]),
  ('problema-del-cuadrado-inscrito', 'rare', 'conjeturas', 'top', array[]::text[]),
  ('irracionalidad-de-la-constante-de-euler', 'rare', 'conjeturas', 'num', array[]::text[]),
  ('problema-de-hadwiger-nelson', 'rare', 'conjeturas', 'com', array[]::text[]),
  ('conjetura-de-los-conjuntos-cerrados-por-uniones', 'rare', 'conjeturas', 'com', array[]::text[]),
  ('conjetura-del-corredor-solitario', 'rare', 'conjeturas', 'num', array[]::text[]),
  ('problema-del-sofa', 'rare', 'conjeturas', 'geo', array[]::text[]),
  ('problema-de-brocard', 'rare', 'conjeturas', 'num', array[]::text[]),
  ('conjetura-de-fermat-catalan', 'rare', 'conjeturas', 'num', array[]::text[]),
  ('conjetura-de-buniakovski', 'rare', 'conjeturas', 'num', array[]::text[]),
  ('conjetura-de-reconstruccion', 'rare', 'conjeturas', 'com', array[]::text[]),
  ('conjetura-de-los-arboles-elegantes', 'rare', 'conjeturas', 'com', array[]::text[]),
  ('conjetura-de-barnette', 'rare', 'conjeturas', 'com', array[]::text[]),
  ('conjetura-de-andrews-curtis', 'rare', 'conjeturas', 'top', array[]::text[]),
  ('conjetura-de-hadamard', 'rare', 'conjeturas', 'com', array[]::text[]),
  ('conjetura-de-mertens', 'rare', 'conjeturas', 'num', array[]::text[]),
  ('conjetura-de-singmaster', 'rare', 'conjeturas', 'num', array[]::text[]),
  ('conjetura-de-gilbreath', 'rare', 'conjeturas', 'num', array[]::text[]),
  ('normalidad-de-pi', 'rare', 'conjeturas', 'num', array[]::text[]),
  ('problema-del-numero-de-beso', 'rare', 'conjeturas', 'geo', array[]::text[]),
  ('hipotesis-de-lindelof', 'rare', 'conjeturas', 'num', array[]::text[]),
  ('conjetura-de-landau-sobre-n2-1', 'rare', 'conjeturas', 'num', array[]::text[]),
  ('agda', 'rare', 'maquinas', 'log', array[]::text[]),
  ('mizar', 'rare', 'maquinas', 'log', array[]::text[]),
  ('metamath', 'rare', 'maquinas', 'log', array[]::text[]),
  ('acl2', 'rare', 'maquinas', 'log', array[]::text[]),
  ('vampire', 'rare', 'maquinas', 'log', array[]::text[]),
  ('z3', 'rare', 'maquinas', 'log', array[]::text[]),
  ('eqp', 'rare', 'maquinas', 'alg', array[]::text[]),
  ('automath', 'rare', 'maquinas', 'log', array[]::text[]),
  ('paradoja-de-richard', 'rare', 'paradojas', 'log', array[]::text[]),
  ('paradoja-de-grelling-nelson', 'rare', 'paradojas', 'log', array[]::text[]),
  ('paradoja-del-examen-sorpresa', 'rare', 'paradojas', 'log', array[]::text[]),
  ('paradoja-del-barbero', 'rare', 'paradojas', 'log', array[]::text[]),
  ('paradoja-de-galileo', 'rare', 'paradojas', 'log', array[]::text[]),
  ('paradoja-de-condorcet', 'rare', 'paradojas', 'apl', array[]::text[]),
  ('paradoja-de-allais', 'rare', 'paradojas', 'apl', array[]::text[]),
  ('paradoja-de-ellsberg', 'rare', 'paradojas', 'pro', array[]::text[]),
  ('paradoja-sorites', 'rare', 'paradojas', 'log', array[]::text[]),
  ('paradoja-del-cuervo', 'rare', 'paradojas', 'log', array[]::text[]),
  ('paradoja-de-yablo', 'rare', 'paradojas', 'log', array[]::text[]),
  ('paradoja-de-ross-littlewood', 'rare', 'paradojas', 'ana', array[]::text[]),
  ('lampara-de-thomson', 'rare', 'paradojas', 'ana', array[]::text[]),
  ('paradoja-de-los-dos-sobres', 'rare', 'paradojas', 'pro', array[]::text[]),
  ('paradoja-de-parrondo', 'rare', 'paradojas', 'pro', array[]::text[]),
  ('paradoja-de-fermi', 'rare', 'paradojas', 'pro', array[]::text[]),
  ('paradoja-de-d-alembert', 'rare', 'paradojas', 'apl', array[]::text[]),
  ('paradoja-de-stein', 'rare', 'paradojas', 'pro', array[]::text[]),
  ('paradoja-de-borel-kolmogorov', 'rare', 'paradojas', 'pro', array[]::text[]),
  ('dados-no-transitivos', 'rare', 'paradojas', 'pro', array[]::text[]),
  ('juego-de-penney', 'rare', 'paradojas', 'pro', array[]::text[]),
  ('paradoja-de-alabama', 'rare', 'paradojas', 'apl', array[]::text[]),
  ('rueda-de-aristoteles', 'rare', 'paradojas', 'geo', array[]::text[]),
  ('problema-de-apolonio', 'rare', 'acertijos', 'geo', array[]::text[]),
  ('tercer-problema-de-hilbert', 'rare', 'acertijos', 'geo', array[]::text[]),
  ('problema-de-los-numeros-congruentes', 'rare', 'acertijos', 'num', array[]::text[]),
  ('problema-de-las-distancias-distintas-de-erdos', 'rare', 'acertijos', 'com', array[]::text[]),
  ('problema-de-los-36-oficiales', 'rare', 'acertijos', 'com', array[]::text[]),
  ('problema-de-thomson', 'rare', 'acertijos', 'geo', array[]::text[]),
  ('problema-de-los-100-prisioneros', 'rare', 'acertijos', 'pro', array[]::text[]),
  ('problema-de-las-colegialas-de-kirkman', 'rare', 'acertijos', 'com', array[]::text[]),
  ('problema-de-los-bloques-apilados', 'rare', 'acertijos', 'ana', array[]::text[]),
  ('problema-de-malfatti', 'rare', 'acertijos', 'geo', array[]::text[]),
  ('punto-de-fermat', 'rare', 'acertijos', 'geo', array[]::text[]),
  ('problema-del-cartero-chino', 'rare', 'acertijos', 'com', array[]::text[]),
  ('problema-de-las-tres-casas', 'rare', 'acertijos', 'com', array[]::text[]),
  ('problema-de-alhacen', 'rare', 'acertijos', 'geo', array[]::text[]),
  ('problema-de-la-doble-burbuja', 'rare', 'acertijos', 'geo', array[]::text[]),
  ('cubo-del-principe-rupert', 'rare', 'acertijos', 'geo', array[]::text[]),
  ('hormiga-en-la-goma-elastica', 'rare', 'acertijos', 'ana', array[]::text[]),
  ('puzle-del-15', 'rare', 'acertijos', 'alg', array[]::text[]),
  ('problema-de-las-doce-monedas', 'rare', 'acertijos', 'log', array[]::text[]),
  ('problema-de-los-ojos-azules', 'rare', 'acertijos', 'log', array[]::text[]),
  ('problema-de-la-secretaria', 'rare', 'acertijos', 'pro', array[]::text[]),
  ('nim', 'rare', 'acertijos', 'com', array[]::text[]),
  ('hex', 'rare', 'acertijos', 'com', array[]::text[]),
  ('problema-de-la-mochila', 'rare', 'acertijos', 'apl', array[]::text[]),
  ('problema-de-josefo', 'rare', 'acertijos', 'com', array[]::text[]),
  ('maple', 'rare', 'software', 'apl', array[]::text[]),
  ('macsyma', 'rare', 'software', 'apl', array[]::text[]),
  ('sagemath', 'rare', 'software', 'alg', array[]::text[]),
  ('gap', 'rare', 'software', 'alg', array[]::text[]),
  ('pari-gp', 'rare', 'software', 'num', array[]::text[]),
  ('r', 'rare', 'software', 'pro', array[]::text[]),
  ('numpy', 'rare', 'software', 'apl', array[]::text[]),
  ('lisp', 'rare', 'software', 'log', array[]::text[]),
  ('logo', 'rare', 'software', 'geo', array[]::text[]),
  ('visicalc', 'rare', 'software', 'apl', array[]::text[]),
  ('desmos', 'rare', 'software', 'ana', array[]::text[]),
  ('wolfram-alpha', 'rare', 'software', 'apl', array[]::text[]),
  ('mathoverflow', 'rare', 'software', 'apl', array[]::text[]),
  ('y-cruncher', 'rare', 'software', 'num', array[]::text[]),
  ('polymath', 'rare', 'software', 'com', array[]::text[]),
  ('chinook', 'rare', 'software', 'com', array[]::text[]),
  ('quipu', 'rare', 'instrumentos', 'num', array[]::text[]),
  ('astrolabio', 'rare', 'instrumentos', 'geo', array[]::text[]),
  ('huesos-de-napier', 'rare', 'instrumentos', 'num', array[]::text[]),
  ('calculadora-de-leibniz', 'rare', 'instrumentos', 'num', array[]::text[]),
  ('aritmometro', 'rare', 'instrumentos', 'num', array[]::text[]),
  ('analizador-diferencial', 'rare', 'instrumentos', 'ana', array[]::text[]),
  ('deep-blue', 'rare', 'instrumentos', 'com', array[]::text[]),
  ('planimetro', 'rare', 'instrumentos', 'ana', array[]::text[]),
  ('papiro-de-moscu', 'rare', 'libros', 'geo', array[]::text[]),
  ('sulba-sutras', 'rare', 'libros', 'geo', array[]::text[]),
  ('el-arenario', 'rare', 'libros', 'num', array[]::text[]),
  ('palimpsesto-de-arquimedes', 'rare', 'libros', 'ana', array[]::text[]),
  ('lilavati', 'rare', 'libros', 'num', array[]::text[]),
  ('analyse-des-infiniment-petits', 'rare', 'libros', 'ana', array[]::text[]),
  ('the-doctrine-of-chances', 'rare', 'libros', 'pro', array[]::text[]),
  ('mecanique-analytique', 'rare', 'libros', 'apl', array[]::text[]),
  ('cours-d-analyse', 'rare', 'libros', 'ana', array[]::text[]),
  ('las-leyes-del-pensamiento', 'rare', 'libros', 'log', array[]::text[]),
  ('was-sind-und-was-sollen-die-zahlen', 'rare', 'libros', 'log', array[]::text[]),
  ('arithmetices-principia', 'rare', 'libros', 'log', array[]::text[]),
  ('fundamentos-de-la-teoria-de-la-probabilidad', 'rare', 'libros', 'pro', array[]::text[]),
  ('apologia-de-un-matematico', 'rare', 'libros', 'num', array[]::text[]),
  ('que-son-las-matematicas', 'rare', 'libros', 'geo', array[]::text[]),
  ('matematicas-concretas', 'rare', 'libros', 'com', array[]::text[]),
  ('planilandia', 'rare', 'libros', 'geo', array[]::text[]),
  ('alicia-en-el-pais-de-las-maravillas', 'rare', 'libros', 'log', array[]::text[]),
  ('el-hombre-que-calculaba', 'rare', 'libros', 'num', array[]::text[]),
  ('el-diablo-de-los-numeros', 'rare', 'libros', 'num', array[]::text[]),
  ('summa-de-arithmetica', 'rare', 'libros', 'num', array[]::text[]),
  ('de-divina-proportione', 'rare', 'libros', 'geo', array[]::text[]),
  ('mirifici-logarithmorum-canonis-descriptio', 'rare', 'libros', 'ana', array[]::text[]),
  ('dialogos-sobre-dos-nuevas-ciencias', 'rare', 'libros', 'apl', array[]::text[]),
  ('horologium-oscillatorium', 'rare', 'libros', 'ana', array[]::text[]),
  ('tratado-del-triangulo-aritmetico', 'rare', 'libros', 'com', array[]::text[]),
  ('cartas-a-una-princesa-de-alemania', 'rare', 'libros', 'apl', array[]::text[]),
  ('teoria-analitica-de-las-probabilidades', 'rare', 'libros', 'pro', array[]::text[]),
  ('moderne-algebra', 'rare', 'libros', 'alg', array[]::text[]),
  ('cibernetica', 'rare', 'libros', 'apl', array[]::text[]),
  ('principles-of-mathematical-analysis', 'rare', 'libros', 'ana', array[]::text[]),
  ('calculus-de-spivak', 'rare', 'libros', 'ana', array[]::text[]),
  ('algebraic-topology-de-hatcher', 'rare', 'libros', 'top', array[]::text[]),
  ('algebraic-geometry-de-hartshorne', 'rare', 'libros', 'geo', array[]::text[]),
  ('categories-for-the-working-mathematician', 'rare', 'libros', 'alg', array[]::text[]),
  ('introduction-to-algorithms', 'rare', 'libros', 'com', array[]::text[]),
  ('pruebas-y-refutaciones', 'rare', 'libros', 'geo', array[]::text[]),
  ('la-geometria-fractal-de-la-naturaleza', 'rare', 'libros', 'geo', array[]::text[]),
  ('carta-de-galois-a-chevalier', 'rare', 'articulos', 'alg', array[]::text[]),
  ('invariante-variationsprobleme', 'rare', 'articulos', 'apl', array[]::text[]),
  ('sobre-grafos-aleatorios', 'rare', 'articulos', 'com', array[]::text[]),
  ('a-symbolic-analysis-of-relay-and-switching-circuits', 'rare', 'articulos', 'log', array[]::text[]),
  ('first-draft-of-a-report-on-the-edvac', 'rare', 'articulos', 'log', array[]::text[]),
  ('equation-of-state-calculations-by-fast-computing-machines', 'rare', 'articulos', 'pro', array[]::text[]),
  ('an-algorithm-for-the-machine-calculation-of-complex-fourier-series', 'rare', 'articulos', 'ana', array[]::text[]),
  ('how-long-is-the-coast-of-britain', 'rare', 'articulos', 'geo', array[]::text[]),
  ('simple-mathematical-models-with-very-complicated-dynamics', 'rare', 'articulos', 'din', array[]::text[]),
  ('reducibility-among-combinatorial-problems', 'rare', 'articulos', 'log', array[]::text[]),
  ('articulo-del-rsa', 'rare', 'articulos', 'num', array[]::text[]),
  ('articulo-de-google', 'rare', 'articulos', 'apl', array[]::text[]),
  ('articulo-de-la-retropropagacion', 'rare', 'articulos', 'apl', array[]::text[]),
  ('every-planar-map-is-four-colorable', 'rare', 'articulos', 'com', array[]::text[]),
  ('carta-de-russell-a-frege', 'rare', 'articulos', 'log', array[]::text[]),
  ('ensayo-de-bayes', 'rare', 'articulos', 'pro', array[]::text[]),
  ('diario-de-gauss', 'rare', 'articulos', 'num', array[]::text[]),
  ('carta-de-goldbach-a-euler', 'rare', 'articulos', 'num', array[]::text[]),
  ('go-to-statement-considered-harmful', 'rare', 'articulos', 'log', array[]::text[]),
  ('the-chemical-basis-of-morphogenesis', 'rare', 'articulos', 'apl', array[]::text[]),
  ('articulo-de-mcculloch-y-pitts', 'rare', 'articulos', 'log', array[]::text[]),
  ('la-irrazonable-eficacia-de-las-matematicas', 'rare', 'articulos', 'apl', array[]::text[]),
  ('articulo-de-bitcoin', 'rare', 'articulos', 'apl', array[]::text[]),
  ('attention-is-all-you-need', 'rare', 'articulos', 'apl', array[]::text[]),
  ('articulo-de-tohoku', 'rare', 'articulos', 'alg', array[]::text[]),
  ('a-proof-of-the-kepler-conjecture', 'rare', 'articulos', 'geo', array[]::text[]),
  ('formal-proof-the-four-color-theorem', 'rare', 'articulos', 'com', array[]::text[]),
  ('articulo-de-cohen-sobre-el-continuo', 'rare', 'articulos', 'log', array[]::text[]),
  ('eugenia-cheng', 'rare', 'divulgacion', 'alg', array[]::text[]),
  ('simon-singh', 'rare', 'divulgacion', 'num', array[]::text[]),
  ('julioprofe', 'rare', 'divulgacion', 'ana', array[]::text[]),
  ('gaussianos', 'rare', 'divulgacion', 'num', array[]::text[]),
  ('divulgamat', 'rare', 'divulgacion', 'num', array[]::text[]),
  ('michael-penn', 'rare', 'divulgacion', 'num', array[]::text[]),
  ('tadashi-tokieda', 'rare', 'divulgacion', 'geo', array[]::text[]),
  ('marta-macho-stadler', 'rare', 'divulgacion', 'top', array[]::text[]),
  ('pbs-infinite-series', 'rare', 'divulgacion', 'top', array[]::text[]),
  ('blackpenredpen', 'rare', 'divulgacion', 'ana', array[]::text[]),
  ('jordan-ellenberg', 'rare', 'divulgacion', 'geo', array[]::text[]),
  ('keith-devlin', 'rare', 'divulgacion', 'log', array[]::text[]),
  ('alex-bellos', 'rare', 'divulgacion', 'num', array[]::text[]),
  ('universitat-d-alacant', 'rare', 'anem', 'anem', array['socias']::text[]),
  ('universidad-de-almeria', 'rare', 'anem', 'anem', array['socias']::text[]),
  ('universitat-autonoma-de-barcelona', 'rare', 'anem', 'anem', array['socias']::text[]),
  ('universidad-autonoma-de-madrid', 'rare', 'anem', 'anem', array['socias']::text[]),
  ('universidad-de-cadiz', 'rare', 'anem', 'anem', array['socias']::text[]),
  ('universidad-de-cantabria', 'rare', 'anem', 'anem', array['socias']::text[]),
  ('universidad-carlos-iii-de-madrid', 'rare', 'anem', 'anem', array['socias']::text[]),
  ('universidad-de-castilla-la-mancha', 'rare', 'anem', 'anem', array['socias']::text[]),
  ('universidad-complutense-de-madrid', 'rare', 'anem', 'anem', array['socias']::text[]),
  ('universidad-de-extremadura', 'rare', 'anem', 'anem', array['socias']::text[]),
  ('universidad-de-granada', 'rare', 'anem', 'anem', array['socias']::text[]),
  ('universitat-jaume-i', 'rare', 'anem', 'anem', array['socias']::text[]),
  ('universidad-de-la-laguna', 'rare', 'anem', 'anem', array['socias']::text[]),
  ('universidad-de-la-rioja', 'rare', 'anem', 'anem', array['socias']::text[]),
  ('universidad-de-malaga', 'rare', 'anem', 'anem', array['socias']::text[]),
  ('universidad-nebrija', 'rare', 'anem', 'anem', array['socias']::text[]),
  ('universidad-de-oviedo', 'rare', 'anem', 'anem', array['socias']::text[]),
  ('universidad-politecnica-de-madrid', 'rare', 'anem', 'anem', array['socias']::text[]),
  ('universitat-politecnica-de-valencia', 'rare', 'anem', 'anem', array['socias']::text[]),
  ('universidad-publica-de-navarra', 'rare', 'anem', 'anem', array['socias']::text[]),
  ('universidad-rey-juan-carlos', 'rare', 'anem', 'anem', array['socias']::text[]),
  ('universidad-de-salamanca', 'rare', 'anem', 'anem', array['socias']::text[]),
  ('universidade-de-santiago-de-compostela', 'rare', 'anem', 'anem', array['socias']::text[]),
  ('universidad-de-sevilla', 'rare', 'anem', 'anem', array['socias']::text[]),
  ('universitat-de-valencia', 'rare', 'anem', 'anem', array['socias']::text[]),
  ('universidad-de-zaragoza', 'rare', 'anem', 'anem', array['socias']::text[]),
  ('universidad-ceu-san-pablo', 'rare', 'anem', 'anem', array['socias']::text[]),
  ('cunef-universidad', 'rare', 'anem', 'anem', array['socias']::text[]),
  ('universidad-de-cordoba', 'rare', 'anem', 'anem', array['socias']::text[]),
  ('aristoteles', 'common', 'matematicos', 'log', array[]::text[]),
  ('platon', 'common', 'matematicos', 'geo', array[]::text[]),
  ('democrito', 'common', 'matematicos', 'geo', array[]::text[]),
  ('hiparco-de-nicea', 'common', 'matematicos', 'geo', array[]::text[]),
  ('ahmes', 'common', 'matematicos', 'num', array[]::text[]),
  ('teano', 'common', 'matematicos', 'num', array[]::text[]),
  ('al-karaji', 'common', 'matematicos', 'alg', array[]::text[]),
  ('thabit-ibn-qurra', 'common', 'matematicos', 'num', array[]::text[]),
  ('al-biruni', 'common', 'matematicos', 'geo', array[]::text[]),
  ('yang-hui', 'common', 'matematicos', 'com', array[]::text[]),
  ('luca-pacioli', 'common', 'matematicos', 'alg', array[]::text[]),
  ('johannes-muller-regiomontano', 'common', 'matematicos', 'geo', array[]::text[]),
  ('robert-recorde', 'common', 'matematicos', 'alg', array[]::text[]),
  ('ludovico-ferrari', 'common', 'matematicos', 'alg', array[]::text[]),
  ('pedro-nunes', 'common', 'matematicos', 'geo', array[]::text[]),
  ('thomas-harriot', 'common', 'matematicos', 'alg', array[]::text[]),
  ('william-oughtred', 'common', 'matematicos', 'apl', array[]::text[]),
  ('henry-briggs', 'common', 'matematicos', 'ana', array[]::text[]),
  ('evangelista-torricelli', 'common', 'matematicos', 'geo', array[]::text[]),
  ('gilles-de-roberval', 'common', 'matematicos', 'geo', array[]::text[]),
  ('pierre-varignon', 'common', 'matematicos', 'geo', array[]::text[]),
  ('michel-rolle', 'common', 'matematicos', 'alg', array[]::text[]),
  ('giovanni-ceva', 'common', 'matematicos', 'geo', array[]::text[]),
  ('roger-cotes', 'common', 'matematicos', 'ana', array[]::text[]),
  ('james-stirling', 'common', 'matematicos', 'ana', array[]::text[]),
  ('gabriel-cramer', 'common', 'matematicos', 'alg', array[]::text[]),
  ('etienne-bezout', 'common', 'matematicos', 'alg', array[]::text[]),
  ('christian-goldbach', 'common', 'matematicos', 'num', array[]::text[]),
  ('alexis-clairaut', 'common', 'matematicos', 'ana', array[]::text[]),
  ('johann-heinrich-lambert', 'common', 'matematicos', 'num', array[]::text[]),
  ('alexandre-theophile-vandermonde', 'common', 'matematicos', 'alg', array[]::text[]),
  ('caspar-wessel', 'common', 'matematicos', 'alg', array[]::text[]),
  ('jean-robert-argand', 'common', 'matematicos', 'alg', array[]::text[]),
  ('lorenzo-mascheroni', 'common', 'matematicos', 'geo', array[]::text[]),
  ('mary-somerville', 'common', 'matematicos', 'apl', array[]::text[]),
  ('friedrich-bessel', 'common', 'matematicos', 'ana', array[]::text[]),
  ('claude-louis-navier', 'common', 'matematicos', 'apl', array[]::text[]),
  ('jacques-binet', 'common', 'matematicos', 'num', array[]::text[]),
  ('michel-chasles', 'common', 'matematicos', 'geo', array[]::text[]),
  ('charles-francois-sturm', 'common', 'matematicos', 'ana', array[]::text[]),
  ('augustus-de-morgan', 'common', 'matematicos', 'log', array[]::text[]),
  ('pierre-francois-verhulst', 'common', 'matematicos', 'din', array[]::text[]),
  ('johann-benedict-listing', 'common', 'matematicos', 'top', array[]::text[]),
  ('eugene-catalan', 'common', 'matematicos', 'com', array[]::text[]),
  ('ludwig-schlafli', 'common', 'matematicos', 'geo', array[]::text[]),
  ('francis-galton', 'common', 'matematicos', 'pro', array[]::text[]),
  ('enrico-betti', 'common', 'matematicos', 'top', array[]::text[]),
  ('lewis-carroll', 'common', 'matematicos', 'log', array[]::text[]),
  ('john-venn', 'common', 'matematicos', 'log', array[]::text[]),
  ('ludwig-sylow', 'common', 'matematicos', 'alg', array[]::text[]),
  ('ludwig-boltzmann', 'common', 'matematicos', 'pro', array[]::text[]),
  ('thorvald-thiele', 'common', 'matematicos', 'pro', array[]::text[]),
  ('gosta-mittag-leffler', 'common', 'matematicos', 'ana', array[]::text[]),
  ('christine-ladd-franklin', 'common', 'matematicos', 'log', array[]::text[]),
  ('oliver-heaviside', 'common', 'matematicos', 'apl', array[]::text[]),
  ('emile-picard', 'common', 'matematicos', 'ana', array[]::text[]),
  ('karl-pearson', 'common', 'matematicos', 'pro', array[]::text[]),
  ('charlotte-angas-scott', 'common', 'matematicos', 'geo', array[]::text[]),
  ('grace-chisholm-young', 'common', 'matematicos', 'ana', array[]::text[]),
  ('axel-thue', 'common', 'matematicos', 'num', array[]::text[]),
  ('helge-von-koch', 'common', 'matematicos', 'din', array[]::text[]),
  ('philippa-fawcett', 'common', 'matematicos', 'apl', array[]::text[]),
  ('thomas-bromwich', 'common', 'matematicos', 'ana', array[]::text[]),
  ('issai-schur', 'common', 'matematicos', 'alg', array[]::text[]),
  ('paul-levy', 'common', 'matematicos', 'pro', array[]::text[]),
  ('hugo-steinhaus', 'common', 'matematicos', 'ana', array[]::text[]),
  ('abraham-fraenkel', 'common', 'matematicos', 'log', array[]::text[]),
  ('gaston-julia', 'common', 'matematicos', 'din', array[]::text[]),
  ('solomon-lefschetz', 'common', 'matematicos', 'top', array[]::text[]),
  ('heinz-hopf', 'common', 'matematicos', 'top', array[]::text[]),
  ('raymond-smullyan', 'common', 'matematicos', 'log', array[]::text[]),
  ('kazimierz-kuratowski', 'common', 'matematicos', 'com', array[]::text[]),
  ('haskell-curry', 'common', 'matematicos', 'log', array[]::text[]),
  ('paul-dirac', 'common', 'matematicos', 'apl', array[]::text[]),
  ('grace-hopper', 'common', 'matematicos', 'apl', array[]::text[]),
  ('harold-coxeter', 'common', 'matematicos', 'geo', array[]::text[]),
  ('lothar-collatz', 'common', 'matematicos', 'apl', array[]::text[]),
  ('pal-turan', 'common', 'matematicos', 'com', array[]::text[]),
  ('edward-lorenz', 'common', 'matematicos', 'din', array[]::text[]),
  ('martin-gardner', 'common', 'matematicos', 'com', array[]::text[]),
  ('david-blackwell', 'common', 'matematicos', 'pro', array[]::text[]),
  ('richard-hamming', 'common', 'matematicos', 'apl', array[]::text[]),
  ('edsger-dijkstra', 'common', 'matematicos', 'apl', array[]::text[]),
  ('ronald-graham', 'common', 'matematicos', 'com', array[]::text[]),
  ('julio-rey-pastor', 'common', 'matematicos', 'geo', array[]::text[]),
  ('luis-santalo', 'common', 'matematicos', 'geo', array[]::text[]),
  ('miguel-de-guzman', 'common', 'matematicos', 'ana', array[]::text[]),
  ('alicia-boole-stott', 'common', 'matematicos', 'geo', array[]::text[]),
  ('joan-clarke', 'common', 'matematicos', 'com', array[]::text[]),
  ('dorothy-vaughan', 'common', 'matematicos', 'apl', array[]::text[]),
  ('manjul-bhargava', 'common', 'matematicos', 'num', array[]::text[]),
  ('cedric-villani', 'common', 'matematicos', 'ana', array[]::text[]),
  ('yitang-zhang', 'common', 'matematicos', 'num', array[]::text[]),
  ('ben-green', 'common', 'matematicos', 'num', array[]::text[]),
  ('peter-scholze', 'common', 'matematicos', 'geo', array[]::text[]),
  ('june-huh', 'common', 'matematicos', 'com', array[]::text[]),
  ('james-maynard', 'common', 'matematicos', 'num', array[]::text[]),
  ('hugo-duminil-copin', 'common', 'matematicos', 'pro', array[]::text[]),
  ('artur-avila', 'common', 'matematicos', 'din', array[]::text[]),
  ('alessio-figalli', 'common', 'matematicos', 'ana', array[]::text[]),
  ('caucher-birkar', 'common', 'matematicos', 'geo', array[]::text[]),
  ('akshay-venkatesh', 'common', 'matematicos', 'num', array[]::text[]),
  ('martin-hairer', 'common', 'matematicos', 'pro', array[]::text[]),
  ('ingrid-daubechies', 'common', 'matematicos', 'apl', array[]::text[]),
  ('yuri-matiyasevich', 'common', 'matematicos', 'log', array[]::text[]),
  ('endre-szemeredi', 'common', 'matematicos', 'com', array[]::text[]),
  ('laszlo-lovasz', 'common', 'matematicos', 'com', array[]::text[]),
  ('pedro-sanchez-ciruelo', 'common', 'matematicos', 'alg', array[]::text[]),
  ('pedro-puig-adam', 'common', 'matematicos', 'geo', array[]::text[]),
  ('maria-josepa-wonenburger', 'common', 'matematicos', 'alg', array[]::text[]),
  ('enrique-zuazua', 'common', 'matematicos', 'ana', array[]::text[]),
  ('luis-caffarelli', 'common', 'matematicos', 'ana', array[]::text[]),
  ('alberto-calderon', 'common', 'matematicos', 'ana', array[]::text[]),
  ('cora-sadosky', 'common', 'matematicos', 'ana', array[]::text[]),
  ('claire-voisin', 'common', 'matematicos', 'geo', array[]::text[]),
  ('dusa-mcduff', 'common', 'matematicos', 'geo', array[]::text[]),
  ('frances-kirwan', 'common', 'matematicos', 'geo', array[]::text[]),
  ('nalini-anantharaman', 'common', 'matematicos', 'din', array[]::text[]),
  ('sylvia-serfaty', 'common', 'matematicos', 'ana', array[]::text[]),
  ('sun-yung-alice-chang', 'common', 'matematicos', 'geo', array[]::text[]),
  ('marina-ratner', 'common', 'matematicos', 'din', array[]::text[]),
  ('nina-uraltseva', 'common', 'matematicos', 'ana', array[]::text[]),
  ('dorothy-wrinch', 'common', 'matematicos', 'apl', array[]::text[]),
  ('hedy-lamarr', 'common', 'matematicos', 'apl', array[]::text[]),
  ('mary-jackson', 'common', 'matematicos', 'apl', array[]::text[]),
  ('annie-easley', 'common', 'matematicos', 'apl', array[]::text[]),
  ('marjorie-rice', 'common', 'matematicos', 'geo', array[]::text[]),
  ('maurits-cornelis-escher', 'common', 'matematicos', 'geo', array[]::text[]),
  ('erno-rubik', 'common', 'matematicos', 'com', array[]::text[]),
  ('sam-loyd', 'common', 'matematicos', 'com', array[]::text[]),
  ('solomon-golomb', 'common', 'matematicos', 'com', array[]::text[]),
  ('neil-sloane', 'common', 'matematicos', 'com', array[]::text[]),
  ('simon-plouffe', 'common', 'matematicos', 'num', array[]::text[]),
  ('dattathreya-ramchandra-kaprekar', 'common', 'matematicos', 'num', array[]::text[]),
  ('shakuntala-devi', 'common', 'matematicos', 'num', array[]::text[]),
  ('wang-zhenyi', 'common', 'matematicos', 'geo', array[]::text[]),
  ('subbayya-sivasankaranarayana-pillai', 'common', 'matematicos', 'num', array[]::text[]),
  ('calyampudi-radhakrishna-rao', 'common', 'matematicos', 'pro', array[]::text[]),
  ('prasanta-chandra-mahalanobis', 'common', 'matematicos', 'pro', array[]::text[]),
  ('hugo-hadwiger', 'common', 'matematicos', 'geo', array[]::text[]),
  ('klaus-wagner', 'common', 'matematicos', 'com', array[]::text[]),
  ('denes-konig', 'common', 'matematicos', 'com', array[]::text[]),
  ('paul-halmos', 'common', 'matematicos', 'ana', array[]::text[]),
  ('serge-lang', 'common', 'matematicos', 'num', array[]::text[]),
  ('walter-rudin', 'common', 'matematicos', 'ana', array[]::text[]),
  ('michael-spivak', 'common', 'matematicos', 'geo', array[]::text[]),
  ('tom-apostol', 'common', 'matematicos', 'ana', array[]::text[]),
  ('gilbert-strang', 'common', 'matematicos', 'alg', array[]::text[]),
  ('grant-sanderson', 'common', 'matematicos', 'com', array[]::text[]),
  ('eduardo-saenz-de-cabezon', 'common', 'matematicos', 'alg', array[]::text[]),
  ('teorema-del-angulo-inscrito', 'common', 'teoremas', 'geo', array[]::text[]),
  ('suma-de-los-angulos-de-un-triangulo', 'common', 'teoremas', 'geo', array[]::text[]),
  ('teorema-del-seno', 'common', 'teoremas', 'geo', array[]::text[]),
  ('teorema-del-coseno', 'common', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-la-altura', 'common', 'teoremas', 'geo', array[]::text[]),
  ('teorema-del-cateto', 'common', 'teoremas', 'geo', array[]::text[]),
  ('formula-de-heron', 'common', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-pick', 'common', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-ceva', 'common', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-menelao', 'common', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-viviani', 'common', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-varignon', 'common', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-napoleon', 'common', 'teoremas', 'geo', array[]::text[]),
  ('recta-de-euler', 'common', 'teoremas', 'geo', array[]::text[]),
  ('circunferencia-de-los-nueve-puntos', 'common', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-la-bisectriz', 'common', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-las-cuerdas', 'common', 'teoremas', 'geo', array[]::text[]),
  ('teorema-del-resto', 'common', 'teoremas', 'alg', array[]::text[]),
  ('regla-de-ruffini', 'common', 'teoremas', 'alg', array[]::text[]),
  ('formula-cuadratica', 'common', 'teoremas', 'alg', array[]::text[]),
  ('formulas-de-cardano-vieta', 'common', 'teoremas', 'alg', array[]::text[]),
  ('regla-de-cramer', 'common', 'teoremas', 'alg', array[]::text[]),
  ('teorema-de-las-raices-racionales', 'common', 'teoremas', 'alg', array[]::text[]),
  ('identidades-notables', 'common', 'teoremas', 'alg', array[]::text[]),
  ('algoritmo-de-euclides', 'common', 'teoremas', 'num', array[]::text[]),
  ('lema-de-euclides', 'common', 'teoremas', 'num', array[]::text[]),
  ('criba-de-eratostenes', 'common', 'teoremas', 'num', array[]::text[]),
  ('suma-de-gauss', 'common', 'teoremas', 'num', array[]::text[]),
  ('suma-de-una-serie-geometrica', 'common', 'teoremas', 'ana', array[]::text[]),
  ('divergencia-de-la-serie-armonica', 'common', 'teoremas', 'ana', array[]::text[]),
  ('regla-de-la-cadena', 'common', 'teoremas', 'ana', array[]::text[]),
  ('regla-del-producto', 'common', 'teoremas', 'ana', array[]::text[]),
  ('integracion-por-partes', 'common', 'teoremas', 'ana', array[]::text[]),
  ('teorema-del-emparedado', 'common', 'teoremas', 'ana', array[]::text[]),
  ('principio-del-palomar', 'common', 'teoremas', 'com', array[]::text[]),
  ('principio-de-inclusion-exclusion', 'common', 'teoremas', 'com', array[]::text[]),
  ('identidad-de-pascal', 'common', 'teoremas', 'com', array[]::text[]),
  ('lema-del-apreton-de-manos', 'common', 'teoremas', 'com', array[]::text[]),
  ('formula-de-cayley-para-arboles', 'common', 'teoremas', 'com', array[]::text[]),
  ('leyes-de-de-morgan', 'common', 'teoremas', 'log', array[]::text[]),
  ('modus-ponens', 'common', 'teoremas', 'log', array[]::text[]),
  ('principio-de-induccion', 'common', 'teoremas', 'log', array[]::text[]),
  ('teorema-de-la-probabilidad-total', 'common', 'teoremas', 'pro', array[]::text[]),
  ('paradoja-del-cumpleanos', 'common', 'teoremas', 'pro', array[]::text[]),
  ('problema-de-monty-hall', 'common', 'teoremas', 'pro', array[]::text[]),
  ('desigualdad-aritmetico-geometrica', 'common', 'teoremas', 'ana', array[]::text[]),
  ('desigualdad-de-bernoulli', 'common', 'teoremas', 'ana', array[]::text[]),
  ('suma-de-los-primeros-impares', 'common', 'teoremas', 'num', array[]::text[]),
  ('teorema-de-nicomaco', 'common', 'teoremas', 'num', array[]::text[]),
  ('formula-de-binet', 'common', 'teoremas', 'num', array[]::text[]),
  ('criterio-del-cociente', 'common', 'teoremas', 'ana', array[]::text[]),
  ('criterio-de-la-raiz', 'common', 'teoremas', 'ana', array[]::text[]),
  ('criterio-integral', 'common', 'teoremas', 'ana', array[]::text[]),
  ('criterio-de-leibniz', 'common', 'teoremas', 'ana', array[]::text[]),
  ('criterio-de-comparacion', 'common', 'teoremas', 'ana', array[]::text[]),
  ('serie-de-leibniz-para-pi', 'common', 'teoremas', 'ana', array[]::text[]),
  ('producto-de-wallis', 'common', 'teoremas', 'ana', array[]::text[]),
  ('integral-de-gauss', 'common', 'teoremas', 'ana', array[]::text[]),
  ('series-de-maclaurin', 'common', 'teoremas', 'ana', array[]::text[]),
  ('regla-del-cociente', 'common', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-schwarz', 'common', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-la-convergencia-monotona-de-sucesiones', 'common', 'teoremas', 'ana', array[]::text[]),
  ('propiedad-arquimediana', 'common', 'teoremas', 'ana', array[]::text[]),
  ('teorema-de-los-intervalos-encajados', 'common', 'teoremas', 'ana', array[]::text[]),
  ('densidad-de-los-racionales', 'common', 'teoremas', 'ana', array[]::text[]),
  ('identidad-trigonometrica-fundamental', 'common', 'teoremas', 'geo', array[]::text[]),
  ('formula-del-angulo-suma', 'common', 'teoremas', 'geo', array[]::text[]),
  ('formula-del-angulo-doble', 'common', 'teoremas', 'geo', array[]::text[]),
  ('formulas-de-prostaferesis', 'common', 'teoremas', 'geo', array[]::text[]),
  ('distancia-entre-dos-puntos', 'common', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-tales-de-la-semicircunferencia', 'common', 'teoremas', 'geo', array[]::text[]),
  ('formula-de-brahmagupta', 'common', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-los-angulos-opuestos', 'common', 'teoremas', 'geo', array[]::text[]),
  ('suma-de-angulos-de-un-poligono', 'common', 'teoremas', 'geo', array[]::text[]),
  ('teorema-de-la-galeria-de-arte', 'common', 'teoremas', 'geo', array[]::text[]),
  ('diagonales-de-un-poligono', 'common', 'teoremas', 'geo', array[]::text[]),
  ('suma-de-los-primeros-cuadrados', 'common', 'teoremas', 'num', array[]::text[]),
  ('criterio-de-divisibilidad-por-3-y-9', 'common', 'teoremas', 'num', array[]::text[]),
  ('criterio-de-divisibilidad-por-11', 'common', 'teoremas', 'num', array[]::text[]),
  ('identidad-de-brahmagupta', 'common', 'teoremas', 'num', array[]::text[]),
  ('identidad-de-sophie-germain', 'common', 'teoremas', 'num', array[]::text[]),
  ('identidad-de-cassini', 'common', 'teoremas', 'num', array[]::text[]),
  ('regla-del-paralelogramo', 'common', 'teoremas', 'alg', array[]::text[]),
  ('desarrollo-de-laplace', 'common', 'teoremas', 'alg', array[]::text[]),
  ('regla-de-sarrus', 'common', 'teoremas', 'alg', array[]::text[]),
  ('determinante-de-un-producto', 'common', 'teoremas', 'alg', array[]::text[]),
  ('completar-el-cuadrado', 'common', 'teoremas', 'alg', array[]::text[]),
  ('suma-de-los-binomios', 'common', 'teoremas', 'com', array[]::text[]),
  ('principio-de-multiplicacion', 'common', 'teoremas', 'com', array[]::text[]),
  ('teorema-de-los-amigos-y-los-extranos', 'common', 'teoremas', 'com', array[]::text[]),
  ('distributividad-de-conjuntos', 'common', 'teoremas', 'log', array[]::text[]),
  ('ley-del-tercio-excluso', 'common', 'teoremas', 'log', array[]::text[]),
  ('principio-de-explosion', 'common', 'teoremas', 'log', array[]::text[]),
  ('buen-orden-de-los-naturales', 'common', 'teoremas', 'log', array[]::text[]),
  ('linealidad-de-la-esperanza', 'common', 'teoremas', 'pro', array[]::text[]),
  ('regla-empirica', 'common', 'teoremas', 'pro', array[]::text[]),
  ('problema-del-coleccionista-de-cupones', 'common', 'teoremas', 'pro', array[]::text[]),
  ('numero-natural', 'common', 'definiciones', 'num', array[]::text[]),
  ('numero-entero', 'common', 'definiciones', 'num', array[]::text[]),
  ('numero-racional', 'common', 'definiciones', 'num', array[]::text[]),
  ('numero-real', 'common', 'definiciones', 'num', array[]::text[]),
  ('numero-irracional', 'common', 'definiciones', 'num', array[]::text[]),
  ('numero-par-e-impar', 'common', 'definiciones', 'num', array[]::text[]),
  ('numero-compuesto', 'common', 'definiciones', 'num', array[]::text[]),
  ('numero-perfecto', 'common', 'definiciones', 'num', array[]::text[]),
  ('numeros-amigos', 'common', 'definiciones', 'num', array[]::text[]),
  ('numeros-triangulares', 'common', 'definiciones', 'num', array[]::text[]),
  ('sucesion-de-fibonacci', 'common', 'definiciones', 'num', array[]::text[]),
  ('primos-de-mersenne', 'common', 'definiciones', 'num', array[]::text[]),
  ('numero-de-fermat', 'common', 'definiciones', 'num', array[]::text[]),
  ('maximo-comun-divisor', 'common', 'definiciones', 'num', array[]::text[]),
  ('minimo-comun-multiplo', 'common', 'definiciones', 'num', array[]::text[]),
  ('numeros-de-bernoulli', 'common', 'definiciones', 'num', array[]::text[]),
  ('numero-de-hardy-ramanujan', 'common', 'definiciones', 'num', array[]::text[]),
  ('fraccion', 'common', 'definiciones', 'num', array[]::text[]),
  ('porcentaje', 'common', 'definiciones', 'num', array[]::text[]),
  ('valor-absoluto', 'common', 'definiciones', 'num', array[]::text[]),
  ('factorial', 'common', 'definiciones', 'com', array[]::text[]),
  ('permutacion', 'common', 'definiciones', 'com', array[]::text[]),
  ('combinacion', 'common', 'definiciones', 'com', array[]::text[]),
  ('triangulo-de-pascal', 'common', 'definiciones', 'com', array[]::text[]),
  ('arbol', 'common', 'definiciones', 'com', array[]::text[]),
  ('cuadrado-magico', 'common', 'definiciones', 'com', array[]::text[]),
  ('cuadrado-latino', 'common', 'definiciones', 'com', array[]::text[]),
  ('camino-hamiltoniano', 'common', 'definiciones', 'com', array[]::text[]),
  ('camino-euleriano', 'common', 'definiciones', 'com', array[]::text[]),
  ('punto', 'common', 'definiciones', 'geo', array[]::text[]),
  ('recta', 'common', 'definiciones', 'geo', array[]::text[]),
  ('angulo', 'common', 'definiciones', 'geo', array[]::text[]),
  ('radian', 'common', 'definiciones', 'geo', array[]::text[]),
  ('circunferencia', 'common', 'definiciones', 'geo', array[]::text[]),
  ('area-del-circulo', 'common', 'definiciones', 'geo', array[]::text[]),
  ('elipse', 'common', 'definiciones', 'geo', array[]::text[]),
  ('parabola', 'common', 'definiciones', 'geo', array[]::text[]),
  ('hiperbola', 'common', 'definiciones', 'geo', array[]::text[]),
  ('triangulo-equilatero', 'common', 'definiciones', 'geo', array[]::text[]),
  ('hexagono-regular', 'common', 'definiciones', 'geo', array[]::text[]),
  ('solidos-platonicos', 'common', 'definiciones', 'geo', array[]::text[]),
  ('cubo', 'common', 'definiciones', 'geo', array[]::text[]),
  ('esfera', 'common', 'definiciones', 'geo', array[]::text[]),
  ('cono', 'common', 'definiciones', 'geo', array[]::text[]),
  ('cilindro', 'common', 'definiciones', 'geo', array[]::text[]),
  ('piramide', 'common', 'definiciones', 'geo', array[]::text[]),
  ('teselacion', 'common', 'definiciones', 'geo', array[]::text[]),
  ('simetria', 'common', 'definiciones', 'geo', array[]::text[]),
  ('homotecia', 'common', 'definiciones', 'geo', array[]::text[]),
  ('vector', 'common', 'definiciones', 'geo', array[]::text[]),
  ('producto-escalar', 'common', 'definiciones', 'geo', array[]::text[]),
  ('producto-vectorial', 'common', 'definiciones', 'geo', array[]::text[]),
  ('coordenadas-cartesianas', 'common', 'definiciones', 'geo', array[]::text[]),
  ('coordenadas-polares', 'common', 'definiciones', 'geo', array[]::text[]),
  ('seno', 'common', 'definiciones', 'geo', array[]::text[]),
  ('coseno', 'common', 'definiciones', 'geo', array[]::text[]),
  ('tangente', 'common', 'definiciones', 'geo', array[]::text[]),
  ('espiral-de-arquimedes', 'common', 'definiciones', 'geo', array[]::text[]),
  ('espiral-logaritmica', 'common', 'definiciones', 'geo', array[]::text[]),
  ('cicloide', 'common', 'definiciones', 'geo', array[]::text[]),
  ('cardioide', 'common', 'definiciones', 'geo', array[]::text[]),
  ('catenaria', 'common', 'definiciones', 'geo', array[]::text[]),
  ('baricentro', 'common', 'definiciones', 'geo', array[]::text[]),
  ('funcion', 'common', 'definiciones', 'ana', array[]::text[]),
  ('funcion-inyectiva', 'common', 'definiciones', 'ana', array[]::text[]),
  ('funcion-sobreyectiva', 'common', 'definiciones', 'ana', array[]::text[]),
  ('funcion-exponencial', 'common', 'definiciones', 'ana', array[]::text[]),
  ('logaritmo', 'common', 'definiciones', 'ana', array[]::text[]),
  ('sucesion', 'common', 'definiciones', 'ana', array[]::text[]),
  ('progresion-aritmetica', 'common', 'definiciones', 'ana', array[]::text[]),
  ('progresion-geometrica', 'common', 'definiciones', 'ana', array[]::text[]),
  ('asintota', 'common', 'definiciones', 'ana', array[]::text[]),
  ('funcion-convexa', 'common', 'definiciones', 'ana', array[]::text[]),
  ('punto-de-inflexion', 'common', 'definiciones', 'ana', array[]::text[]),
  ('funciones-hiperbolicas', 'common', 'definiciones', 'ana', array[]::text[]),
  ('polinomio', 'common', 'definiciones', 'alg', array[]::text[]),
  ('ecuacion', 'common', 'definiciones', 'alg', array[]::text[]),
  ('matriz', 'common', 'definiciones', 'alg', array[]::text[]),
  ('matriz-identidad', 'common', 'definiciones', 'alg', array[]::text[]),
  ('matriz-inversa', 'common', 'definiciones', 'alg', array[]::text[]),
  ('traza', 'common', 'definiciones', 'alg', array[]::text[]),
  ('propiedad-conmutativa', 'common', 'definiciones', 'alg', array[]::text[]),
  ('propiedad-asociativa', 'common', 'definiciones', 'alg', array[]::text[]),
  ('propiedad-distributiva', 'common', 'definiciones', 'alg', array[]::text[]),
  ('discriminante', 'common', 'definiciones', 'alg', array[]::text[]),
  ('conjunto', 'common', 'definiciones', 'log', array[]::text[]),
  ('conjunto-vacio', 'common', 'definiciones', 'log', array[]::text[]),
  ('union-e-interseccion', 'common', 'definiciones', 'log', array[]::text[]),
  ('conjunto-potencia', 'common', 'definiciones', 'log', array[]::text[]),
  ('producto-cartesiano', 'common', 'definiciones', 'log', array[]::text[]),
  ('diagrama-de-venn', 'common', 'definiciones', 'log', array[]::text[]),
  ('tabla-de-verdad', 'common', 'definiciones', 'log', array[]::text[]),
  ('cuantificadores', 'common', 'definiciones', 'log', array[]::text[]),
  ('reduccion-al-absurdo', 'common', 'definiciones', 'log', array[]::text[]),
  ('relacion-de-equivalencia', 'common', 'definiciones', 'log', array[]::text[]),
  ('algebra-de-boole', 'common', 'definiciones', 'log', array[]::text[]),
  ('probabilidad', 'common', 'definiciones', 'pro', array[]::text[]),
  ('esperanza-matematica', 'common', 'definiciones', 'pro', array[]::text[]),
  ('varianza', 'common', 'definiciones', 'pro', array[]::text[]),
  ('desviacion-tipica', 'common', 'definiciones', 'pro', array[]::text[]),
  ('distribucion-binomial', 'common', 'definiciones', 'pro', array[]::text[]),
  ('distribucion-uniforme', 'common', 'definiciones', 'pro', array[]::text[]),
  ('independencia-de-sucesos', 'common', 'definiciones', 'pro', array[]::text[]),
  ('correlacion', 'common', 'definiciones', 'pro', array[]::text[]),
  ('media-mediana-y-moda', 'common', 'definiciones', 'pro', array[]::text[]),
  ('minimos-cuadrados', 'common', 'definiciones', 'apl', array[]::text[]),
  ('interpolacion-de-lagrange', 'common', 'definiciones', 'apl', array[]::text[]),
  ('eliminacion-de-gauss', 'common', 'definiciones', 'apl', array[]::text[]),
  ('metodo-de-biseccion', 'common', 'definiciones', 'apl', array[]::text[]),
  ('metodo-de-euler-explicito', 'common', 'definiciones', 'apl', array[]::text[]),
  ('sistema-binario', 'common', 'definiciones', 'apl', array[]::text[]),
  ('algoritmo', 'common', 'definiciones', 'apl', array[]::text[]),
  ('notacion-o-grande', 'common', 'definiciones', 'apl', array[]::text[]),
  ('interes-compuesto', 'common', 'definiciones', 'apl', array[]::text[]),
  ('automata-celular', 'common', 'definiciones', 'din', array[]::text[]),
  ('juego-de-la-vida', 'common', 'definiciones', 'din', array[]::text[]),
  ('punto-fijo', 'common', 'definiciones', 'din', array[]::text[]),
  ('pendulo-doble', 'common', 'definiciones', 'din', array[]::text[]),
  ('supremo', 'common', 'definiciones', 'ana', array[]::text[]),
  ('infimo', 'common', 'definiciones', 'ana', array[]::text[]),
  ('maximo-y-minimo', 'common', 'definiciones', 'ana', array[]::text[]),
  ('convergencia-puntual', 'common', 'definiciones', 'ana', array[]::text[]),
  ('convergencia-absoluta', 'common', 'definiciones', 'ana', array[]::text[]),
  ('radio-de-convergencia', 'common', 'definiciones', 'ana', array[]::text[]),
  ('serie-numerica', 'common', 'definiciones', 'ana', array[]::text[]),
  ('subsucesion', 'common', 'definiciones', 'ana', array[]::text[]),
  ('derivada-parcial', 'common', 'definiciones', 'ana', array[]::text[]),
  ('derivada-direccional', 'common', 'definiciones', 'ana', array[]::text[]),
  ('primitiva', 'common', 'definiciones', 'ana', array[]::text[]),
  ('integral-impropia', 'common', 'definiciones', 'ana', array[]::text[]),
  ('integral-doble', 'common', 'definiciones', 'ana', array[]::text[]),
  ('integral-de-linea', 'common', 'definiciones', 'ana', array[]::text[]),
  ('cambio-de-variable', 'common', 'definiciones', 'ana', array[]::text[]),
  ('campo-vectorial', 'common', 'definiciones', 'ana', array[]::text[]),
  ('campo-conservativo', 'common', 'definiciones', 'ana', array[]::text[]),
  ('punto-critico', 'common', 'definiciones', 'ana', array[]::text[]),
  ('punto-de-silla', 'common', 'definiciones', 'ana', array[]::text[]),
  ('funcion-de-dirichlet', 'common', 'definiciones', 'ana', array[]::text[]),
  ('funcion-de-thomae', 'common', 'definiciones', 'ana', array[]::text[]),
  ('funcion-escalon-de-heaviside', 'common', 'definiciones', 'ana', array[]::text[]),
  ('funcion-periodica', 'common', 'definiciones', 'ana', array[]::text[]),
  ('funcion-par-e-impar', 'common', 'definiciones', 'ana', array[]::text[]),
  ('funcion-biyectiva', 'common', 'definiciones', 'ana', array[]::text[]),
  ('funcion-inversa', 'common', 'definiciones', 'ana', array[]::text[]),
  ('composicion-de-funciones', 'common', 'definiciones', 'ana', array[]::text[]),
  ('parte-entera', 'common', 'definiciones', 'ana', array[]::text[]),
  ('funcion-suave', 'common', 'definiciones', 'ana', array[]::text[]),
  ('funcion-error', 'common', 'definiciones', 'ana', array[]::text[]),
  ('conjugado-complejo', 'common', 'definiciones', 'alg', array[]::text[]),
  ('modulo-de-un-numero-complejo', 'common', 'definiciones', 'alg', array[]::text[]),
  ('forma-polar', 'common', 'definiciones', 'alg', array[]::text[]),
  ('raices-de-la-unidad', 'common', 'definiciones', 'alg', array[]::text[]),
  ('acotacion-del-modulo', 'common', 'definiciones', 'ana', array[]::text[]),
  ('funcion-entera', 'common', 'definiciones', 'ana', array[]::text[]),
  ('polo', 'common', 'definiciones', 'ana', array[]::text[]),
  ('base', 'common', 'definiciones', 'alg', array[]::text[]),
  ('dimension', 'common', 'definiciones', 'alg', array[]::text[]),
  ('subespacio-vectorial', 'common', 'definiciones', 'alg', array[]::text[]),
  ('independencia-lineal', 'common', 'definiciones', 'alg', array[]::text[]),
  ('combinacion-lineal', 'common', 'definiciones', 'alg', array[]::text[]),
  ('aplicacion-lineal', 'common', 'definiciones', 'alg', array[]::text[]),
  ('nucleo-de-una-aplicacion-lineal', 'common', 'definiciones', 'alg', array[]::text[]),
  ('rango-de-una-matriz', 'common', 'definiciones', 'alg', array[]::text[]),
  ('matriz-de-cambio-de-base', 'common', 'definiciones', 'alg', array[]::text[]),
  ('matriz-traspuesta', 'common', 'definiciones', 'alg', array[]::text[]),
  ('matriz-simetrica', 'common', 'definiciones', 'alg', array[]::text[]),
  ('matriz-ortogonal', 'common', 'definiciones', 'alg', array[]::text[]),
  ('matriz-hermitica', 'common', 'definiciones', 'alg', array[]::text[]),
  ('matriz-triangular', 'common', 'definiciones', 'alg', array[]::text[]),
  ('matriz-diagonalizable', 'common', 'definiciones', 'alg', array[]::text[]),
  ('producto-de-matrices', 'common', 'definiciones', 'alg', array[]::text[]),
  ('polinomio-caracteristico', 'common', 'definiciones', 'alg', array[]::text[]),
  ('polinomio-minimo', 'common', 'definiciones', 'alg', array[]::text[]),
  ('matriz-de-vandermonde', 'common', 'definiciones', 'alg', array[]::text[]),
  ('matriz-nilpotente', 'common', 'definiciones', 'alg', array[]::text[]),
  ('sistema-de-ecuaciones-lineales', 'common', 'definiciones', 'alg', array[]::text[]),
  ('ortogonalidad', 'common', 'definiciones', 'alg', array[]::text[]),
  ('espacio-afin', 'common', 'definiciones', 'geo', array[]::text[]),
  ('espacio-cociente', 'common', 'definiciones', 'alg', array[]::text[]),
  ('suma-directa', 'common', 'definiciones', 'alg', array[]::text[]),
  ('subgrupo', 'common', 'definiciones', 'alg', array[]::text[]),
  ('grupo-abeliano', 'common', 'definiciones', 'alg', array[]::text[]),
  ('grupo-de-klein', 'common', 'definiciones', 'alg', array[]::text[]),
  ('orden-de-un-elemento', 'common', 'definiciones', 'alg', array[]::text[]),
  ('clase-lateral', 'common', 'definiciones', 'alg', array[]::text[]),
  ('centro-de-un-grupo', 'common', 'definiciones', 'alg', array[]::text[]),
  ('conmutador', 'common', 'definiciones', 'alg', array[]::text[]),
  ('isomorfismo', 'common', 'definiciones', 'alg', array[]::text[]),
  ('caracteristica-de-un-anillo', 'common', 'definiciones', 'alg', array[]::text[]),
  ('divisor-de-cero', 'common', 'definiciones', 'alg', array[]::text[]),
  ('elemento-invertible', 'common', 'definiciones', 'alg', array[]::text[]),
  ('anillo-de-polinomios', 'common', 'definiciones', 'alg', array[]::text[]),
  ('monoide', 'common', 'definiciones', 'alg', array[]::text[]),
  ('elemento-neutro', 'common', 'definiciones', 'alg', array[]::text[]),
  ('reticulo', 'common', 'definiciones', 'log', array[]::text[]),
  ('divisibilidad', 'common', 'definiciones', 'num', array[]::text[]),
  ('division-euclidea', 'common', 'definiciones', 'num', array[]::text[]),
  ('numeros-coprimos', 'common', 'definiciones', 'num', array[]::text[]),
  ('inverso-modular', 'common', 'definiciones', 'num', array[]::text[]),
  ('primos-gemelos', 'common', 'definiciones', 'num', array[]::text[]),
  ('primo-de-sophie-germain', 'common', 'definiciones', 'num', array[]::text[]),
  ('ternas-pitagoricas', 'common', 'definiciones', 'num', array[]::text[]),
  ('numeros-de-lucas', 'common', 'definiciones', 'num', array[]::text[]),
  ('numeros-poligonales', 'common', 'definiciones', 'num', array[]::text[]),
  ('cuadrado-perfecto', 'common', 'definiciones', 'num', array[]::text[]),
  ('numero-abundante', 'common', 'definiciones', 'num', array[]::text[]),
  ('numero-capicua', 'common', 'definiciones', 'num', array[]::text[]),
  ('decimal-periodico', 'common', 'definiciones', 'num', array[]::text[]),
  ('0-999', 'common', 'definiciones', 'num', array[]::text[]),
  ('raiz-cuadrada', 'common', 'definiciones', 'num', array[]::text[]),
  ('potencia', 'common', 'definiciones', 'num', array[]::text[]),
  ('proporcion', 'common', 'definiciones', 'num', array[]::text[]),
  ('notacion-cientifica', 'common', 'definiciones', 'num', array[]::text[]),
  ('gugol', 'common', 'definiciones', 'num', array[]::text[]),
  ('infinitesimo', 'common', 'definiciones', 'ana', array[]::text[]),
  ('media-aritmetica-geometrica-y-armonica', 'common', 'definiciones', 'num', array[]::text[]),
  ('triangulo-rectangulo', 'common', 'definiciones', 'geo', array[]::text[]),
  ('triangulo-isosceles', 'common', 'definiciones', 'geo', array[]::text[]),
  ('cuadrado', 'common', 'definiciones', 'geo', array[]::text[]),
  ('paralelogramo', 'common', 'definiciones', 'geo', array[]::text[]),
  ('rombo', 'common', 'definiciones', 'geo', array[]::text[]),
  ('trapecio', 'common', 'definiciones', 'geo', array[]::text[]),
  ('poligono-regular', 'common', 'definiciones', 'geo', array[]::text[]),
  ('pentagono-regular', 'common', 'definiciones', 'geo', array[]::text[]),
  ('heptadecagono', 'common', 'definiciones', 'geo', array[]::text[]),
  ('mediatriz', 'common', 'definiciones', 'geo', array[]::text[]),
  ('circuncentro', 'common', 'definiciones', 'geo', array[]::text[]),
  ('incentro', 'common', 'definiciones', 'geo', array[]::text[]),
  ('ortocentro', 'common', 'definiciones', 'geo', array[]::text[]),
  ('semejanza-de-triangulos', 'common', 'definiciones', 'geo', array[]::text[]),
  ('rectas-paralelas', 'common', 'definiciones', 'geo', array[]::text[]),
  ('quinto-postulado-de-euclides', 'common', 'definiciones', 'geo', array[]::text[]),
  ('prisma', 'common', 'definiciones', 'geo', array[]::text[]),
  ('tetraedro-regular', 'common', 'definiciones', 'geo', array[]::text[]),
  ('octaedro-regular', 'common', 'definiciones', 'geo', array[]::text[]),
  ('dodecaedro-regular', 'common', 'definiciones', 'geo', array[]::text[]),
  ('icosaedro-regular', 'common', 'definiciones', 'geo', array[]::text[]),
  ('solidos-arquimedianos', 'common', 'definiciones', 'geo', array[]::text[]),
  ('icosaedro-truncado', 'common', 'definiciones', 'geo', array[]::text[]),
  ('poligono-estrellado', 'common', 'definiciones', 'geo', array[]::text[]),
  ('conica', 'common', 'definiciones', 'geo', array[]::text[]),
  ('excentricidad', 'common', 'definiciones', 'geo', array[]::text[]),
  ('elipsoide', 'common', 'definiciones', 'geo', array[]::text[]),
  ('paraboloide', 'common', 'definiciones', 'geo', array[]::text[]),
  ('hiperboloide', 'common', 'definiciones', 'geo', array[]::text[]),
  ('lemniscata', 'common', 'definiciones', 'geo', array[]::text[]),
  ('astroide', 'common', 'definiciones', 'geo', array[]::text[]),
  ('curva-de-agnesi', 'common', 'definiciones', 'geo', array[]::text[]),
  ('folium-de-descartes', 'common', 'definiciones', 'geo', array[]::text[]),
  ('clotoide', 'common', 'definiciones', 'geo', array[]::text[]),
  ('tractriz', 'common', 'definiciones', 'geo', array[]::text[]),
  ('helice', 'common', 'definiciones', 'geo', array[]::text[]),
  ('longitud-de-arco', 'common', 'definiciones', 'geo', array[]::text[]),
  ('circunferencia-osculatriz', 'common', 'definiciones', 'geo', array[]::text[]),
  ('evoluta', 'common', 'definiciones', 'geo', array[]::text[]),
  ('isometria', 'common', 'definiciones', 'geo', array[]::text[]),
  ('rotacion', 'common', 'definiciones', 'geo', array[]::text[]),
  ('reflexion', 'common', 'definiciones', 'geo', array[]::text[]),
  ('conjunto-convexo', 'common', 'definiciones', 'geo', array[]::text[]),
  ('envolvente-convexa', 'common', 'definiciones', 'geo', array[]::text[]),
  ('triangulo-de-reuleaux', 'common', 'definiciones', 'geo', array[]::text[]),
  ('coordenadas-esfericas', 'common', 'definiciones', 'geo', array[]::text[]),
  ('coordenadas-homogeneas', 'common', 'definiciones', 'geo', array[]::text[]),
  ('coordenadas-baricentricas', 'common', 'definiciones', 'geo', array[]::text[]),
  ('loxodromica', 'common', 'definiciones', 'geo', array[]::text[]),
  ('proyeccion-de-mercator', 'common', 'definiciones', 'geo', array[]::text[]),
  ('conexion', 'common', 'definiciones', 'top', array[]::text[]),
  ('conexion-por-caminos', 'common', 'definiciones', 'top', array[]::text[]),
  ('conjunto-abierto', 'common', 'definiciones', 'top', array[]::text[]),
  ('conjunto-cerrado', 'common', 'definiciones', 'top', array[]::text[]),
  ('frontera', 'common', 'definiciones', 'top', array[]::text[]),
  ('punto-de-acumulacion', 'common', 'definiciones', 'top', array[]::text[]),
  ('topologia-discreta', 'common', 'definiciones', 'top', array[]::text[]),
  ('simplice', 'common', 'definiciones', 'top', array[]::text[]),
  ('espacio-contractil', 'common', 'definiciones', 'top', array[]::text[]),
  ('nudo-trebol', 'common', 'definiciones', 'top', array[]::text[]),
  ('enlace-de-hopf', 'common', 'definiciones', 'top', array[]::text[]),
  ('bola-y-esfera', 'common', 'definiciones', 'top', array[]::text[]),
  ('grafo-completo', 'common', 'definiciones', 'com', array[]::text[]),
  ('grafo-bipartito', 'common', 'definiciones', 'com', array[]::text[]),
  ('grafo-dirigido', 'common', 'definiciones', 'com', array[]::text[]),
  ('matriz-de-adyacencia', 'common', 'definiciones', 'com', array[]::text[]),
  ('arbol-generador', 'common', 'definiciones', 'com', array[]::text[]),
  ('grafo-dual', 'common', 'definiciones', 'com', array[]::text[]),
  ('numero-de-erdos', 'common', 'definiciones', 'com', array[]::text[]),
  ('desarreglo', 'common', 'definiciones', 'com', array[]::text[]),
  ('coeficiente-multinomial', 'common', 'definiciones', 'com', array[]::text[]),
  ('combinaciones-con-repeticion', 'common', 'definiciones', 'com', array[]::text[]),
  ('torres-de-hanoi', 'common', 'definiciones', 'com', array[]::text[]),
  ('relacion-de-recurrencia', 'common', 'definiciones', 'com', array[]::text[]),
  ('poliomino', 'common', 'definiciones', 'com', array[]::text[]),
  ('problema-de-las-ocho-reinas', 'common', 'definiciones', 'com', array[]::text[]),
  ('recorrido-del-caballo', 'common', 'definiciones', 'com', array[]::text[]),
  ('cubo-de-rubik', 'common', 'definiciones', 'com', array[]::text[]),
  ('sudoku', 'common', 'definiciones', 'com', array[]::text[]),
  ('distancia-de-hamming', 'common', 'definiciones', 'com', array[]::text[]),
  ('espacio-muestral', 'common', 'definiciones', 'pro', array[]::text[]),
  ('variable-aleatoria', 'common', 'definiciones', 'pro', array[]::text[]),
  ('funcion-de-distribucion', 'common', 'definiciones', 'pro', array[]::text[]),
  ('funcion-de-densidad', 'common', 'definiciones', 'pro', array[]::text[]),
  ('probabilidad-condicionada', 'common', 'definiciones', 'pro', array[]::text[]),
  ('covarianza', 'common', 'definiciones', 'pro', array[]::text[]),
  ('distribucion-de-bernoulli', 'common', 'definiciones', 'pro', array[]::text[]),
  ('distribucion-geometrica', 'common', 'definiciones', 'pro', array[]::text[]),
  ('distribucion-exponencial', 'common', 'definiciones', 'pro', array[]::text[]),
  ('distribucion-hipergeometrica', 'common', 'definiciones', 'pro', array[]::text[]),
  ('distribucion-gamma', 'common', 'definiciones', 'pro', array[]::text[]),
  ('distribucion-beta', 'common', 'definiciones', 'pro', array[]::text[]),
  ('estimador-insesgado', 'common', 'definiciones', 'pro', array[]::text[]),
  ('cuasivarianza-muestral', 'common', 'definiciones', 'pro', array[]::text[]),
  ('errores-de-tipo-i-y-ii', 'common', 'definiciones', 'pro', array[]::text[]),
  ('cuartiles', 'common', 'definiciones', 'pro', array[]::text[]),
  ('histograma', 'common', 'definiciones', 'pro', array[]::text[]),
  ('tipificacion', 'common', 'definiciones', 'pro', array[]::text[]),
  ('ruina-del-jugador', 'common', 'definiciones', 'pro', array[]::text[]),
  ('subconjunto', 'common', 'definiciones', 'log', array[]::text[]),
  ('complementario', 'common', 'definiciones', 'log', array[]::text[]),
  ('implicacion', 'common', 'definiciones', 'log', array[]::text[]),
  ('contrarreciproco', 'common', 'definiciones', 'log', array[]::text[]),
  ('tautologia', 'common', 'definiciones', 'log', array[]::text[]),
  ('axioma', 'common', 'definiciones', 'log', array[]::text[]),
  ('demostracion', 'common', 'definiciones', 'log', array[]::text[]),
  ('contraejemplo', 'common', 'definiciones', 'log', array[]::text[]),
  ('relacion-de-orden', 'common', 'definiciones', 'log', array[]::text[]),
  ('conjunto-cociente', 'common', 'definiciones', 'log', array[]::text[]),
  ('particion-de-un-conjunto', 'common', 'definiciones', 'log', array[]::text[]),
  ('aleph-cero', 'common', 'definiciones', 'log', array[]::text[]),
  ('problema-de-valor-inicial', 'common', 'definiciones', 'ana', array[]::text[]),
  ('ecuacion-de-variables-separables', 'common', 'definiciones', 'ana', array[]::text[]),
  ('factor-integrante', 'common', 'definiciones', 'ana', array[]::text[]),
  ('wronskiano', 'common', 'definiciones', 'ana', array[]::text[]),
  ('problema-de-contorno', 'common', 'definiciones', 'ana', array[]::text[]),
  ('oscilador-armonico', 'common', 'definiciones', 'din', array[]::text[]),
  ('pendulo-simple', 'common', 'definiciones', 'din', array[]::text[]),
  ('curva-logistica', 'common', 'definiciones', 'din', array[]::text[]),
  ('orbita', 'common', 'definiciones', 'din', array[]::text[]),
  ('atractor', 'common', 'definiciones', 'din', array[]::text[]),
  ('efecto-mariposa', 'common', 'definiciones', 'din', array[]::text[]),
  ('regla-del-trapecio', 'common', 'definiciones', 'apl', array[]::text[]),
  ('metodo-de-la-secante', 'common', 'definiciones', 'apl', array[]::text[]),
  ('iteracion-de-punto-fijo', 'common', 'definiciones', 'apl', array[]::text[]),
  ('metodo-de-jacobi', 'common', 'definiciones', 'apl', array[]::text[]),
  ('metodo-de-las-potencias', 'common', 'definiciones', 'apl', array[]::text[]),
  ('error-absoluto-y-relativo', 'common', 'definiciones', 'apl', array[]::text[]),
  ('analisis-dimensional', 'common', 'definiciones', 'apl', array[]::text[]),
  ('funcion-hash', 'common', 'definiciones', 'apl', array[]::text[]),
  ('cuboide-de-euler-perfecto', 'common', 'conjeturas', 'num', array[]::text[]),
  ('problema-de-los-numeros-de-lychrel', 'common', 'conjeturas', 'num', array[]::text[]),
  ('paradoja-del-nino-o-la-nina', 'common', 'paradojas', 'pro', array[]::text[]),
  ('falacia-del-jugador', 'common', 'paradojas', 'pro', array[]::text[]),
  ('paradoja-de-la-amistad', 'common', 'paradojas', 'com', array[]::text[]),
  ('paradoja-de-lindley', 'common', 'paradojas', 'pro', array[]::text[]),
  ('paradoja-del-cocodrilo', 'common', 'paradojas', 'log', array[]::text[]),
  ('paradoja-del-abogado', 'common', 'paradojas', 'log', array[]::text[]),
  ('paradoja-del-prefacio', 'common', 'paradojas', 'log', array[]::text[]),
  ('paradoja-de-la-loteria', 'common', 'paradojas', 'pro', array[]::text[]),
  ('fenomeno-de-will-rogers', 'common', 'paradojas', 'pro', array[]::text[]),
  ('paradoja-de-la-inspeccion', 'common', 'paradojas', 'pro', array[]::text[]),
  ('paradoja-de-hausdorff', 'common', 'paradojas', 'geo', array[]::text[]),
  ('paradoja-de-pasadena', 'common', 'paradojas', 'pro', array[]::text[]),
  ('tarea-de-seleccion-de-wason', 'common', 'paradojas', 'log', array[]::text[]),
  ('caja-de-bertrand', 'common', 'paradojas', 'pro', array[]::text[]),
  ('paradoja-de-la-tarjeta-de-jourdain', 'common', 'paradojas', 'log', array[]::text[]),
  ('paradoja-de-tristram-shandy', 'common', 'paradojas', 'log', array[]::text[]),
  ('problema-de-tammes', 'common', 'acertijos', 'geo', array[]::text[]),
  ('problema-de-znam', 'common', 'acertijos', 'num', array[]::text[]),
  ('problema-de-los-cuatro-cuatros', 'common', 'acertijos', 'num', array[]::text[]),
  ('problema-de-lucas', 'common', 'acertijos', 'com', array[]::text[]),
  ('problema-de-la-cabra-que-pasta', 'common', 'acertijos', 'geo', array[]::text[]),
  ('problema-de-langford', 'common', 'acertijos', 'com', array[]::text[]),
  ('problema-de-langley', 'common', 'acertijos', 'geo', array[]::text[]),
  ('problema-de-las-cerillas-de-banach', 'common', 'acertijos', 'pro', array[]::text[]),
  ('siete-barajadas', 'common', 'acertijos', 'pro', array[]::text[]),
  ('barajado-perfecto', 'common', 'acertijos', 'com', array[]::text[]),
  ('problema-del-lobo-la-cabra-y-la-col', 'common', 'acertijos', 'log', array[]::text[]),
  ('problema-de-los-misioneros-y-canibales', 'common', 'acertijos', 'log', array[]::text[]),
  ('problema-del-puente-y-la-linterna', 'common', 'acertijos', 'com', array[]::text[]),
  ('problema-de-las-jarras-de-agua', 'common', 'acertijos', 'num', array[]::text[]),
  ('problema-de-los-sombreros', 'common', 'acertijos', 'log', array[]::text[]),
  ('problema-de-los-piratas', 'common', 'acertijos', 'apl', array[]::text[]),
  ('problema-de-los-tres-prisioneros', 'common', 'acertijos', 'pro', array[]::text[]),
  ('granos-de-trigo-en-el-tablero', 'common', 'acertijos', 'num', array[]::text[]),
  ('cuerda-alrededor-de-la-tierra', 'common', 'acertijos', 'geo', array[]::text[]),
  ('cuadrado-magico-de-durero', 'common', 'acertijos', 'num', array[]::text[]),
  ('cuadrado-magico-de-la-sagrada-familia', 'common', 'acertijos', 'num', array[]::text[]),
  ('tangram', 'common', 'acertijos', 'geo', array[]::text[]),
  ('problema-de-la-mosca-y-los-trenes', 'common', 'acertijos', 'ana', array[]::text[]),
  ('magma', 'common', 'software', 'alg', array[]::text[]),
  ('macaulay2', 'common', 'software', 'alg', array[]::text[]),
  ('maxima', 'common', 'software', 'apl', array[]::text[]),
  ('octave', 'common', 'software', 'apl', array[]::text[]),
  ('julia', 'common', 'software', 'apl', array[]::text[]),
  ('sympy', 'common', 'software', 'alg', array[]::text[]),
  ('jupyter', 'common', 'software', 'apl', array[]::text[]),
  ('derive', 'common', 'software', 'apl', array[]::text[]),
  ('cabri-geometre', 'common', 'software', 'geo', array[]::text[]),
  ('scratch', 'common', 'software', 'log', array[]::text[]),
  ('excel', 'common', 'software', 'apl', array[]::text[]),
  ('manim', 'common', 'software', 'ana', array[]::text[]),
  ('katex', 'common', 'software', 'apl', array[]::text[]),
  ('mathjax', 'common', 'software', 'apl', array[]::text[]),
  ('overleaf', 'common', 'software', 'apl', array[]::text[]),
  ('tikz', 'common', 'software', 'geo', array[]::text[]),
  ('lmfdb', 'common', 'software', 'num', array[]::text[]),
  ('project-euler', 'common', 'software', 'num', array[]::text[]),
  ('art-of-problem-solving', 'common', 'software', 'com', array[]::text[]),
  ('mactutor', 'common', 'software', 'apl', array[]::text[]),
  ('mathematics-genealogy-project', 'common', 'software', 'apl', array[]::text[]),
  ('zbmath', 'common', 'software', 'apl', array[]::text[]),
  ('primegrid', 'common', 'software', 'num', array[]::text[]),
  ('alphazero', 'common', 'software', 'com', array[]::text[]),
  ('stockfish', 'common', 'software', 'com', array[]::text[]),
  ('compas', 'common', 'instrumentos', 'geo', array[]::text[]),
  ('calculadora-hp-35', 'common', 'instrumentos', 'apl', array[]::text[]),
  ('calculadora-grafica', 'common', 'instrumentos', 'ana', array[]::text[]),
  ('bastones-de-genaille-lucas', 'common', 'instrumentos', 'num', array[]::text[]),
  ('introduccion-a-la-teoria-de-numeros-de-hardy-y-wright', 'common', 'libros', 'num', array[]::text[]),
  ('curso-de-matematica-pura', 'common', 'libros', 'ana', array[]::text[]),
  ('caos-la-creacion-de-una-ciencia', 'common', 'libros', 'din', array[]::text[]),
  ('el-enigma-de-fermat', 'common', 'libros', 'num', array[]::text[]),
  ('los-codigos-secretos', 'common', 'libros', 'com', array[]::text[]),
  ('la-musica-de-los-numeros-primos', 'common', 'libros', 'num', array[]::text[]),
  ('el-hombre-que-solo-amaba-los-numeros', 'common', 'libros', 'com', array[]::text[]),
  ('una-mente-maravillosa', 'common', 'libros', 'apl', array[]::text[]),
  ('el-hombre-que-conocia-el-infinito', 'common', 'libros', 'num', array[]::text[]),
  ('logicomix', 'common', 'libros', 'log', array[]::text[]),
  ('humble-pi', 'common', 'libros', 'apl', array[]::text[]),
  ('uno-dos-tres-infinito', 'common', 'libros', 'num', array[]::text[]),
  ('el-tio-petros-y-la-conjetura-de-goldbach', 'common', 'libros', 'num', array[]::text[]),
  ('la-soledad-de-los-numeros-primos', 'common', 'libros', 'num', array[]::text[]),
  ('el-curioso-incidente-del-perro-a-medianoche', 'common', 'libros', 'num', array[]::text[]),
  ('la-formula-preferida-del-profesor', 'common', 'libros', 'num', array[]::text[]),
  ('el-teorema-del-loro', 'common', 'libros', 'num', array[]::text[]),
  ('crimenes-imperceptibles', 'common', 'libros', 'log', array[]::text[]),
  ('arcadia', 'common', 'libros', 'din', array[]::text[]),
  ('mathematical-recreations-and-essays', 'common', 'libros', 'com', array[]::text[]),
  ('the-canterbury-puzzles', 'common', 'libros', 'com', array[]::text[]),
  ('cyclopedia-of-puzzles', 'common', 'libros', 'com', array[]::text[]),
  ('winning-ways-for-your-mathematical-plays', 'common', 'libros', 'com', array[]::text[]),
  ('on-numbers-and-games', 'common', 'libros', 'log', array[]::text[]),
  ('indra-s-pearls', 'common', 'libros', 'geo', array[]::text[]),
  ('juegos-matematicos-de-martin-gardner', 'common', 'libros', 'com', array[]::text[]),
  ('euclides-y-sus-rivales-modernos', 'common', 'libros', 'geo', array[]::text[]),
  ('gravitation', 'common', 'libros', 'geo', array[]::text[]),
  ('structure-and-interpretation-of-computer-programs', 'common', 'libros', 'log', array[]::text[])
on conflict (id) do update set rareza = excluded.rareza, tipo = excluded.tipo, campo = excluded.campo,
  grupos = excluded.grupos, activa = true;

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
  ('m-all', 12, 'Saca todas las cartas de la colección', 'unique', 2387, 20, false),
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
  ('c-anem', 33, 'Toda la ANEM', 'tipo:anem', 122, 10, false),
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
