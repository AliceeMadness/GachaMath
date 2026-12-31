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
-- Chat global. Los mensajes de más de {{CHAT_KEEP_DAYS}} días se borran.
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
{{RAREZAS}}
on conflict (id) do update set orden = excluded.orden, puntos = excluded.puntos, prob = excluded.prob;

update juego.cartas set activa = false;
insert into juego.cartas(id, rareza, tipo, campo, grupos, nombre, anio) values
{{CARTAS}}
on conflict (id) do update set rareza = excluded.rareza, tipo = excluded.tipo, campo = excluded.campo,
  grupos = excluded.grupos, nombre = excluded.nombre, anio = excluded.anio, activa = true;

-- Cartas que han cambiado de nombre: quien las tenía las conserva.
update juego.owned x set carta = r.ahora from (values
{{RENOMBRADAS}}) r(antes, ahora) where x.carta = r.antes;
update juego.pulled x set carta = r.ahora from (values
{{RENOMBRADAS}}) r(antes, ahora) where x.carta = r.antes;
update juego.trade_items x set carta = r.ahora from (values
{{RENOMBRADAS}}) r(antes, ahora) where x.carta = r.antes;

delete from juego.misiones;
insert into juego.misiones(id, orden, texto, clave, meta, premio, diaria) values
{{MISIONES}};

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
  select case when extract(isodow from to_timestamp(p_t) at time zone '{{WEEKEND_ZONE}}') >= 6
              then {{PACK_SECONDS_WEEKEND}} else {{PACK_SECONDS}} end
$$;

-- Sobres acumulados hasta ahora. Los de premio pueden pasar del máximo; mientras tanto el contador se detiene.
-- Cada sobre tarda lo que marque el momento en que empieza a contar; como mucho son {{PACK_MAX}} vueltas.
create or replace function juego.acumula(inout packs int, inout tick bigint, p_ahora bigint)
language plpgsql stable set search_path = '' as $$
declare v_paso int;
begin
  loop
    if packs >= {{PACK_MAX}} then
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
  select jsonb_build_object('packs', p_packs, 'max', {{PACK_MAX}}, 'every', juego.intervalo(p_tick),
    'next', case when p_packs >= {{PACK_MAX}} then null else p_tick + juego.intervalo(p_tick) - p_ahora end)
$$;

-- Estado de la racha: días seguidos (0 si se ha roto), si hoy ya se ha recogido y cuántos sobres
-- da la próxima recogida (hoy si aún no se ha hecho; si no, mañana).
create or replace function juego.racha(p juego.jugadores, p_ahora bigint) returns jsonb
language sql stable set search_path = '' as $$
  select jsonb_build_object('day', d, 'claimed', hoy, 'reward', least(d + 1, {{STREAK_MAX}}))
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
    cross join lateral (select sum(case when k <= o.h then {{HOLO_MULT}} else 1 end / k::numeric) as suma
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
  holo := juego.azar() < {{HOLO_ODDS}};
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
    'pity', greatest(1, {{PITY_PACKS}} + 1 - v.sequia),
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
declare v_busca text := lower(left(coalesce(p_q, ''), {{NAME_MAX}})); v_total int; v_pages int; v_page int;
begin
  select count(*) into v_total from juego.jugadores where strpos(lower(nombre), v_busca) > 0 or v_busca = '';
  v_pages := greatest(1, ceil(v_total / {{PAGE_SIZE}}.0));
  v_page := least(greatest(1, coalesce(p_page, 1)), v_pages);
  return jsonb_build_object('page', v_page, 'pages', v_pages, 'total', v_total,
    'players', (select count(*) from juego.jugadores),
    'rows', (select coalesce(jsonb_agg(jsonb_build_object('rank', t.rank, 'name', t.nombre, 'score', t.score,
                                                          'unique', t.uniq, 'holos', t.holos) order by t.rank), '[]')
             from (select * from (select nombre, score, uniq, holos, row_number() over (order by score desc, creado, id) as rank
                                  from juego.jugadores) x
                   where strpos(lower(x.nombre), v_busca) > 0 or v_busca = ''
                   order by x.rank limit {{PAGE_SIZE}} offset (v_page - 1) * {{PAGE_SIZE}}) t));
end $$;

-- Sugerencias para el buscador: primero los nombres que empiezan por el texto, luego los que lo contienen.
create or replace function public.gm_names(p_q text) returns jsonb
language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_agg(x.nombre order by x.pos > 1, x.score desc, lower(x.nombre)), '[]')
  from (select nombre, score, strpos(lower(nombre), b) as pos
        from juego.jugadores, (select lower(left(btrim(coalesce(p_q, '')), {{NAME_MAX}})) as b) q
        where b <> '' and strpos(lower(nombre), b) > 0 and id is distinct from auth.uid()
        order by strpos(lower(nombre), b) > 1, score desc, lower(nombre) limit {{NAMES_MAX}}) x
$$;

create or replace function public.gm_open() returns jsonb language plpgsql security definer set search_path = '' as $$
declare
  v juego.jugadores := juego.yo(true); v_ahora bigint := juego.ahora(); v_packs int; v_tick bigint;
  v_s record; v_orden int; v_rareza text; v_nueva boolean; v_out jsonb := '[]'; v_nuevas int := 0; v_ultras int := 0; v_holos int := 0;
  -- Sistema de pena: tras {{PITY_PACKS}} sobres sin Mythic ni Legendary, la última carta es una de ellas.
  v_pena boolean := v.sequia >= {{PITY_PACKS}}; v_alta boolean := false;
  -- Ultralegendaria: solo para quien ya tiene todas las demás, en la última carta.
  v_ultra boolean := juego.completa(v.id) and juego.azar() < {{ULTRA_ODDS}};
begin
  select a.packs, a.tick into v_packs, v_tick from juego.acumula(v.packs, v.tick, v_ahora) a;
  if v_packs < 1 then perform juego.fallo(409, 'No te quedan sobres. Espera al siguiente.'); end if;
  for i in 1..{{PACK_SIZE}} loop
    -- La última carta es siempre Rare o mejor.
    if i = {{PACK_SIZE}} and v_ultra then
      select c.id as carta, juego.azar() < {{HOLO_ODDS}} as holo into v_s from juego.cartas c where c.rareza = 'ultralegendary' and c.activa
        order by c.id limit 1;
      if v_s.carta is null then
        select * into v_s from juego.sortea(1);
      end if;
    elsif i = {{PACK_SIZE}} and v_pena then
      select * into v_s from juego.sortea(0, case when juego.azar() < {{PITY_LEGENDARY}} then 'legendary' else 'mythic' end);
    else
      select * into v_s from juego.sortea(case when i = {{PACK_SIZE}} then 1 else 0 end);
    end if;
    select r.orden, r.id into v_orden, v_rareza from juego.cartas c join juego.rarezas r on r.id = c.rareza where c.id = v_s.carta;
    v_alta := v_alta or v_rareza in ('mythic', 'legendary', 'ultralegendary');
    v_nueva := not exists(select 1 from juego.owned where jugador = v.id and carta = v_s.carta);
    perform juego.da_carta(v.id, v_s.carta, v_s.holo, v_ahora);
    perform juego.cumple(v.id, v_s.carta, v_s.holo);
    insert into juego.pulled values (v.id, v_s.carta) on conflict do nothing;
    -- Entre paréntesis: sin ellos, el {} se añadiría a la lista como otra carta.
    v_out := v_out || (jsonb_build_object('id', v_s.carta, 'holo', v_s.holo, 'new', v_nueva, 'o', v_orden)
      || case when i = {{PACK_SIZE}} and v_pena and not v_ultra then '{"pity": true}'::jsonb else '{}' end);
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
    'pity', case when v_alta then {{PITY_PACKS}} + 1 else greatest(1, {{PITY_PACKS}} - v.sequia) end);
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

-- Mejora a holo: {{UPGRADE_COST}} copias normales repetidas de una carta se cambian por una holo de esa carta.
-- Siempre queda al menos una normal.
create or replace function public.gm_upgrade(p_id text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare v juego.jugadores := juego.yo(true); v_o juego.owned;
begin
  select o.* into v_o from juego.owned o join juego.cartas c on c.id = o.carta and c.activa
    where o.jugador = v.id and o.carta = p_id for update of o;
  if v_o.carta is null then perform juego.fallo(404, 'No tienes esa carta.'); end if;
  if v_o.n < {{UPGRADE_COST}} + 1 then
    perform juego.fallo(409, 'Hacen falta {{UPGRADE_COST}} copias normales repetidas, además de la tuya.');
  end if;
  update juego.owned set n = n - {{UPGRADE_COST}}, h = h + 1, last = juego.ahora() where jugador = v.id and carta = p_id;
  perform juego.cumple(v.id, p_id, true);
  perform juego.recalcula(v.id);
  return jsonb_build_object('id', p_id, 'n', v_o.n - {{UPGRADE_COST}}, 'h', v_o.h + 1);
end $$;

-- Mejora a holo todas las cartas que se pueda de una vez: de cada una, tantas holo como
-- grupos de {{UPGRADE_COST}} repetidas haya, y siempre queda al menos una normal.
create or replace function public.gm_upgrade_all() returns jsonb language plpgsql security definer set search_path = '' as $$
declare v juego.jugadores := juego.yo(true); v_cartas int; v_holos int;
begin
  with m as (
    update juego.owned o set n = o.n - {{UPGRADE_COST}} * x.k, h = o.h + x.k, last = juego.ahora()
    from (select w.carta, (w.n - 1) / {{UPGRADE_COST}} as k from juego.owned w
          join juego.cartas c on c.id = w.carta and c.activa
          where w.jugador = v.id and w.n > {{UPGRADE_COST}}) x
    where o.jugador = v.id and o.carta = x.carta
    returning o.carta, x.k),
  -- Una holo cumple las peticiones del mercado de esa carta, la normal y la holo.
  d as (delete from juego.pedidos p using m where p.jugador = v.id and p.carta = m.carta)
  select count(*), coalesce(sum(k), 0) into v_cartas, v_holos from m;
  if v_cartas = 0 then perform juego.fallo(409, 'No tienes ninguna carta con {{UPGRADE_COST}} copias normales repetidas.'); end if;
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
  v_premio := least(v_racha, {{STREAK_MAX}});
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
                     where p.jugador <> v.id order by p.creado desc, p.id desc limit {{MARKET_LIST}}) t));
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
  if (select count(*) from juego.pedidos where jugador = v.id) >= {{MARKET_MAX}} then
    perform juego.fallo(409, 'Puedes tener como máximo {{MARKET_MAX}} peticiones. Retira alguna.');
  end if;
  if juego.hoy(v.id, v_ahora, 'request') >= {{MARKET_DAILY}} then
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

-- Mensajes del chat posteriores a p_after (los últimos {{CHAT_LIST}} como mucho), del más viejo al más nuevo.
create or replace function public.gm_chat(p_after bigint default 0) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v juego.jugadores := juego.yo();
begin
  return (select coalesce(jsonb_agg(jsonb_build_object('id', t.id, 'name', t.nombre, 'text', t.texto, 'created', t.creado,
                                                      'mine', t.jugador = v.id) order by t.id), '[]')
          from (select c.*, j.nombre from juego.chat c join juego.jugadores j on j.id = c.jugador
                where c.id > coalesce(p_after, 0) order by c.id desc limit {{CHAT_LIST}}) t);
end $$;

create or replace function public.gm_say(p_text text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v juego.jugadores := juego.yo(true); v_ahora bigint := juego.ahora(); v_texto text := juego.texto(p_text, {{CHAT_MAX}} + 1);
begin
  if v_texto is null then perform juego.fallo(400, 'Escribe algo antes de enviar.'); end if;
  if length(v_texto) > {{CHAT_MAX}} then perform juego.fallo(400, 'El mensaje puede tener como máximo {{CHAT_MAX}} letras.'); end if;
  if exists(select 1 from juego.chat where jugador = v.id and creado > v_ahora - {{CHAT_GAP}}) then
    perform juego.fallo(429, 'Espera un momento antes de enviar otro mensaje.');
  end if;
  if juego.hoy(v.id, v_ahora, 'chat') >= {{CHAT_DAILY}} then
    perform juego.fallo(429, 'Has enviado demasiados mensajes hoy. Vuelve mañana.');
  end if;
  perform juego.suma(v.id, v_ahora, 'chat');
  delete from juego.chat where creado < v_ahora - {{CHAT_KEEP_DAYS}} * 86400;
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
  if jsonb_array_length(p) > {{TRADE_MAX_CARDS}} then
    perform juego.fallo(400, 'Puedes poner como máximo {{TRADE_MAX_CARDS}} cartas por lado.');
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
  select sum(r.puntos * case when (e->>'holo')::boolean then {{HOLO_MULT}} else 1 end)
  from jsonb_array_elements(p_cartas) e join juego.cartas c on c.id = e->>'id' join juego.rarezas r on r.id = c.rareza
$$;

-- Frenan las granjas de cuentas: crear muchas, abrir sus sobres y pasar lo bueno a una sola.
create or replace function juego.revisa_cambio(p_a uuid, p_b uuid, p_da jsonb, p_pide jsonb, p_ahora bigint) returns void
language plpgsql stable set search_path = '' as $$
declare v_da bigint := juego.valor(p_da); v_pide bigint := juego.valor(p_pide); v juego.jugadores; v_ultimo bigint;
begin
  -- Con la misma persona, un intercambio cada {{TRADE_PAIR_DAYS}} días.
  select max(t.cerrado) into v_ultimo from juego.trades t
    where t.status = 'accepted' and ((t.src, t.dst) = (p_a, p_b) or (t.src, t.dst) = (p_b, p_a));
  if v_ultimo > p_ahora - {{TRADE_PAIR_GAP}} then
    perform juego.fallo(409, 'Con la misma persona solo se puede intercambiar una vez cada {{TRADE_PAIR_DAYS}} días. Podréis volver a hacerlo dentro de '
      || ceil((v_ultimo + {{TRADE_PAIR_GAP}} - p_ahora) / 3600.0)::int || ' horas.');
  end if;
  if greatest(v_da, v_pide) > least(v_da, v_pide) * {{TRADE_MAX_RATIO}} then
    perform juego.fallo(400, 'El cambio está muy descompensado: un lado no puede valer más de {{TRADE_MAX_RATIO}} veces lo que el otro.');
  end if;
  for v in select * from juego.jugadores where id in (p_a, p_b) loop
    if p_ahora - v.creado < {{TRADE_MIN_AGE}} or v.opened < {{TRADE_MIN_OPENED}} then
      perform juego.fallo(403, v.nombre || ' aún no puede intercambiar. Hacen falta {{TRADE_MIN_HOURS}} horas de antigüedad y {{TRADE_MIN_OPENED}} sobres abiertos.');
    end if;
    if juego.hoy(v.id, p_ahora, 'trade') >= {{TRADE_MAX_DAILY}} then
      perform juego.fallo(409, v.nombre || ' ya ha hecho {{TRADE_MAX_DAILY}} intercambios hoy.');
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
  if (select count(*) from juego.trades where src = v.id and status = 'pending') >= {{TRADE_MAX_PENDING}} then
    perform juego.fallo(409, 'Tienes demasiadas propuestas pendientes. Cancela alguna.');
  end if;
  if juego.hoy(v.id, v_ahora, 'propose') >= {{TRADE_MAX_PROPOSALS}} then
    perform juego.fallo(429, 'Has enviado demasiadas propuestas hoy. Vuelve mañana.');
  end if;
  if not juego.tiene(v.id, v_da) then perform juego.fallo(409, 'Ya no tienes alguna de las cartas que ofreces.'); end if;
  if not juego.tiene(v_otro.id, v_pide) then
    perform juego.fallo(409, 'El otro jugador ya no tiene alguna de esas cartas.');
  end if;
  perform juego.suma(v.id, v_ahora, 'propose');
  delete from juego.trades where src = v.id and status <> 'pending' and cerrado < v_ahora - 30 * 86400;
  if length(juego.texto(p_note, {{NOTE_MAX}} + 1)) > {{NOTE_MAX}} then
    perform juego.fallo(400, 'El mensaje puede tener como máximo {{NOTE_MAX}} letras.');
  end if;
  insert into juego.trades(src, dst, creado, mensaje) values (v.id, v_otro.id, v_ahora, juego.texto(p_note, {{NOTE_MAX}}))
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
-- usuario@{{EMAIL_DOMAIN}}, así que nadie puede registrarse con correos sueltos.
create or replace function juego.alta() returns trigger language plpgsql security definer set search_path = '' as $$
declare v_local text := split_part(new.email, '@', 1); v_nombre text; v_ahora bigint := juego.ahora();
begin
  if new.email is null or new.email !~ '^[a-z0-9_]{3,{{NAME_MAX}}}@{{EMAIL_DOMAIN_RE}}$' then
    raise exception 'GachaMath: correo no permitido';
  end if;
  v_nombre := coalesce(new.raw_user_meta_data->>'username', new.raw_app_meta_data->>'username', v_local);
  if lower(v_nombre) <> v_local then v_nombre := v_local; end if;
  insert into juego.jugadores(id, nombre, creado, packs, tick) values (new.id, v_nombre, v_ahora, {{PACK_START}}, v_ahora)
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
         juego.ahora(), {{PACK_START}}, juego.ahora()
  from auth.users u where u.email ~ '^[a-z0-9_]{3,{{NAME_MAX}}}@{{EMAIL_DOMAIN_RE}}$'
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

-- Una carta al azar con año, separada {{GAME_GAP}} años o más de los de p_anios.
-- p_rarezas: solo de esas rarezas (null, de cualquiera).
drop function if exists juego.carta_con_anio(int[]);
create or replace function juego.carta_con_anio(p_anios int[], p_rarezas text[] default null) returns juego.cartas
language sql volatile set search_path = '' as $$
  select c.* from juego.cartas c where c.activa and c.anio is not null and c.rareza <> 'ultralegendary'
    and (p_rarezas is null or c.rareza = any (p_rarezas))
    and not exists (select 1 from unnest(p_anios) a where abs(a - c.anio) < {{GAME_GAP}})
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

-- Cronología: ordenar {{CHRONO_CARDS}} cartas de la más antigua a la más moderna en {{CHRONO_SECONDS}} s.
-- Una ronda nueva sigue la racha solo si la anterior se acertó; si se deja a medias, la racha vuelve a 0.
create or replace function public.gm_chrono_round() returns jsonb language plpgsql security definer set search_path = '' as $$
declare v juego.jugadores := juego.yo(true); v_ahora bigint := juego.ahora(); v_p juego.partidas := juego.partida(v.id, 'crono');
  v_racha int := 0; v_ids text[] := '{}'; v_anios int[] := '{}'; v_c juego.cartas;
begin
  if (v_p.datos->>'espera')::boolean then v_racha := (v_p.datos->>'racha')::int; end if;
  for i in 1..{{CHRONO_CARDS}} loop
    v_c := juego.carta_con_anio(v_anios, array[{{CHRONO_RARITIES}}]);
    v_ids := v_ids || v_c.id;
    v_anios := v_anios || v_c.anio;
  end loop;
  perform juego.guarda_partida(v.id, 'crono', jsonb_build_object('cartas', v_ids, 'racha', v_racha), v_ahora);
  return jsonb_build_object('cards', to_jsonb(v_ids), 'streak', v_racha, 'seconds', {{CHRONO_SECONDS}});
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
  v_tarde := v_ahora - v_p.empezada > {{CHRONO_SECONDS}} + 2;
  v_ok := not v_tarde and v_orden = v_bien;
  v_racha := (v_p.datos->>'racha')::int + v_ok::int;
  -- Sin límite: cada {{CHRONO_GOAL}} rondas seguidas, sus sobres.
  if v_ok and v_racha % {{CHRONO_GOAL}} = 0 then v_premio := juego.da_premio(v.id, 'premio:crono', {{CHRONO_REWARD}}, v_ahora); end if;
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
  return jsonb_build_object('a', v_a.id, 'year', v_a.anio, 'b', v_b.id, 'streak', v_racha, 'seconds', {{HILO_SECONDS}});
end $$;

create or replace function public.gm_hilo_answer(p_newer boolean) returns jsonb language plpgsql security definer set search_path = '' as $$
declare v juego.jugadores := juego.yo(true); v_ahora bigint := juego.ahora(); v_p juego.partidas := juego.partida(v.id, 'hilo');
  v_a juego.cartas; v_b juego.cartas; v_tarde boolean; v_ok boolean; v_racha int; v_premio int := 0;
begin
  if v_p.jugador is null or (v_p.datos->>'espera')::boolean then perform juego.fallo(409, 'Empieza una ronda primero.'); end if;
  if p_newer is null then perform juego.fallo(400, 'Elige si es más antigua o más moderna.'); end if;
  select * into v_a from juego.cartas where id = v_p.datos->>'a';
  select * into v_b from juego.cartas where id = v_p.datos->>'b';
  v_tarde := v_ahora - v_p.empezada > {{HILO_SECONDS}} + 2;
  v_ok := not v_tarde and (v_b.anio > v_a.anio) = p_newer;
  v_racha := (v_p.datos->>'racha')::int + v_ok::int;
  if v_ok and v_racha % {{HILO_GOAL}} = 0 then v_premio := juego.da_premio(v.id, 'premio:hilo', {{HILO_REWARD}}, v_ahora); end if;
  if v_ok then
    perform juego.guarda_partida(v.id, 'hilo', jsonb_build_object('a', v_b.id, 'racha', v_racha, 'espera', true), v_ahora);
  else
    delete from juego.partidas where jugador = v.id and juego = 'hilo';
  end if;
  return jsonb_build_object('ok', v_ok, 'late', v_tarde, 'year', v_b.anio, 'streak', v_racha,
    'best', juego.marca(v.id, 'marca:hilo', v_racha), 'reward', v_premio);
end $$;

-- Puzle: una foto en {{PUZZLE_SIDE}} x {{PUZZLE_SIDE}} piezas desordenadas. La foto tiene un nombre de archivo al
-- azar (juego.puzles); de quién es solo se sabe al final. El servidor repite los cambios de piezas
-- para comprobar que el puzle queda montado.
create or replace function public.gm_puzzle_start() returns jsonb language plpgsql security definer set search_path = '' as $$
declare v juego.jugadores := juego.yo(true); v_ahora bigint := juego.ahora(); v_t text; v_perm int[];
  v_n int := {{PUZZLE_SIDE}} * {{PUZZLE_SIDE}};
begin
  select z.token into v_t from juego.puzles z join juego.cartas c on c.id = z.carta and c.activa order by juego.azar() limit 1;
  if v_t is null then perform juego.fallo(503, 'Los puzles todavía no están preparados.'); end if;
  loop
    select array_agg(i order by juego.azar()) into v_perm from generate_series(0, v_n - 1) i;
    -- Que no salga casi montado: como mucho una de cada seis piezas en su sitio.
    exit when (select count(*) from generate_subscripts(v_perm, 1) k where v_perm[k] = k - 1) <= v_n / 6;
  end loop;
  perform juego.guarda_partida(v.id, 'puzle', jsonb_build_object('token', v_t, 'piezas', v_perm, 'fase', 'puzle'), v_ahora);
  return jsonb_build_object('image', v_t, 'pieces', to_jsonb(v_perm), 'side', {{PUZZLE_SIDE}});
end $$;

-- p_swaps: lista de pares [i, j] de posiciones que se han intercambiado, en orden.
create or replace function public.gm_puzzle_solve(p_swaps jsonb) returns jsonb language plpgsql security definer set search_path = '' as $$
declare v juego.jugadores := juego.yo(true); v_ahora bigint := juego.ahora(); v_p juego.partidas := juego.partida(v.id, 'puzle');
  v_n int := {{PUZZLE_SIDE}} * {{PUZZLE_SIDE}}; v_perm int[]; v_e jsonb; v_i int; v_j int; v_x int; v_premio int; v_c juego.cartas; v_opciones jsonb;
begin
  if v_p.jugador is null or v_p.datos->>'fase' <> 'puzle' then perform juego.fallo(409, 'Empieza un puzle primero.'); end if;
  if jsonb_typeof(p_swaps) is distinct from 'array' or jsonb_array_length(p_swaps) > {{PUZZLE_MAX_SWAPS}} then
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
  if v_ahora - v_p.empezada < {{PUZZLE_MIN_SECONDS}} then perform juego.fallo(409, 'Demasiado rápido para ser de verdad.'); end if;
  -- Tres nombres para elegir: el bueno y dos más del mismo tipo (matemáticos o gente de la ANEM), barajados.
  select c.* into v_c from juego.puzles z join juego.cartas c on c.id = z.carta where z.token = v_p.datos->>'token';
  select jsonb_agg(t.id order by juego.azar()) into v_opciones from (
    select v_c.id
    union all
    (select x.id from (select distinct c.id from juego.puzles z join juego.cartas c on c.id = z.carta and c.activa
       where c.id <> v_c.id and c.tipo = v_c.tipo) x order by juego.azar() limit 2)) t(id);
  perform juego.guarda_partida(v.id, 'puzle', v_p.datos || jsonb_build_object('fase', 'nombre', 'opciones', v_opciones), v_ahora);
  v_premio := juego.da_premio(v.id, 'premio:puzle', {{PUZZLE_REWARD}}, v_ahora);  -- el puzle, sin límite
  return jsonb_build_object('reward', v_premio, 'seconds', v_ahora - v_p.empezada, 'options', v_opciones,
    'guessSeconds', {{PUZZLE_GUESS_SECONDS}});
end $$;

-- Un solo intento, en {{PUZZLE_GUESS_SECONDS}} s desde que se monta: p_pick es una de las tres cartas.
-- Sin elegir (null), el jugador se rinde.
drop function if exists public.gm_puzzle_guess(text);
create function public.gm_puzzle_guess(p_pick text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare v juego.jugadores := juego.yo(true); v_ahora bigint := juego.ahora(); v_p juego.partidas := juego.partida(v.id, 'puzle');
  v_c juego.cartas; v_ok boolean; v_premio int := 0;
begin
  if v_p.jugador is null or v_p.datos->>'fase' <> 'nombre' then perform juego.fallo(409, 'Monta el puzle primero.'); end if;
  if p_pick is not null and not (v_p.datos->'opciones') ? p_pick then perform juego.fallo(400, 'Elige uno de los tres nombres.'); end if;
  select c.* into v_c from juego.puzles z join juego.cartas c on c.id = z.carta where z.token = v_p.datos->>'token';
  v_ok := v_ahora - v_p.empezada <= {{PUZZLE_GUESS_SECONDS}} + 2 and p_pick is not distinct from v_c.id;
  delete from juego.partidas where jugador = v.id and juego = 'puzle';
  if v_ok then v_premio := juego.da_premio(v.id, 'premio:nombre', {{PUZZLE_NAME_REWARD}}, v_ahora); end if;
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
