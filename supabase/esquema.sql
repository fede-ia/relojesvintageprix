-- Relojes Vintage Prix: base de la vitrina.
-- Pegalo entero en Supabase > SQL Editor > New query y tocá Run. Se puede correr una sola vez.

-- 1. Piezas
create table if not exists public.piezas (
  id          uuid primary key default gen_random_uuid(),
  marca       text not null,
  modelo      text not null,
  movimiento  text check (movimiento in ('Automático', 'Cuerda manual', 'Cuarzo')),  -- vacío si el posteo no lo dice
  origen      text not null check (origen in ('Suizo', 'Japonés', 'Otro')),
  caja        text,
  calibre     text,
  precio      numeric(12,2) check (precio >= 0),  -- vacío = "Precio a consultar"
  moneda      text not null default 'USD' check (moneda in ('USD', 'ARS')),
  estado      text not null default 'disponible' check (estado in ('disponible', 'reservado', 'vendido')),
  detalles    text[] not null default '{}',
  foto_url    text,
  orden       bigint not null default extract(epoch from now())::bigint,
  creado      timestamptz not null default now(),
  actualizado timestamptz not null default now()
);

create or replace function public.tocar_actualizado() returns trigger language plpgsql as $$
begin new.actualizado := now(); return new; end $$;
drop trigger if exists piezas_actualizado on public.piezas;
create trigger piezas_actualizado before update on public.piezas for each row execute function public.tocar_actualizado();

-- 2. Quién puede editar: solo los mails cargados en esta tabla
create table if not exists public.editores (
  user_id uuid primary key references auth.users(id) on delete cascade
);
alter table public.editores enable row level security;

create or replace function public.es_editor() returns boolean language sql stable security definer set search_path = public as $$
  select exists (select 1 from public.editores where user_id = auth.uid());
$$;

-- 3. Seguridad: cualquiera mira la vitrina, solo un editor la cambia
alter table public.piezas enable row level security;
drop policy if exists "vitrina publica" on public.piezas;
drop policy if exists "editor carga" on public.piezas;
drop policy if exists "editor cambia" on public.piezas;
drop policy if exists "editor borra" on public.piezas;
create policy "vitrina publica" on public.piezas for select using (true);
create policy "editor carga"    on public.piezas for insert to authenticated with check (public.es_editor());
create policy "editor cambia"   on public.piezas for update to authenticated using (public.es_editor()) with check (public.es_editor());
create policy "editor borra"    on public.piezas for delete to authenticated using (public.es_editor());

-- 4. Fotos: carpeta pública para mirar, solo un editor sube o borra
insert into storage.buckets (id, name, public) values ('piezas', 'piezas', true) on conflict (id) do nothing;
drop policy if exists "fotos editor sube" on storage.objects;
drop policy if exists "fotos editor cambia" on storage.objects;
drop policy if exists "fotos editor borra" on storage.objects;
create policy "fotos editor sube"   on storage.objects for insert to authenticated with check (bucket_id = 'piezas' and public.es_editor());
create policy "fotos editor cambia" on storage.objects for update to authenticated using (bucket_id = 'piezas' and public.es_editor());
create policy "fotos editor borra"  on storage.objects for delete to authenticated using (bucket_id = 'piezas' and public.es_editor());

-- 5. Stock de arranque (fotos servidas desde la web, carpeta img/piezas)
insert into public.piezas (marca, modelo, movimiento, origen, caja, calibre, precio, moneda, estado, detalles, foto_url, orden) values
  ('Seiko', 'Dial negro con fechador', null, 'Japonés', null, null, 290, 'USD', 'disponible', array['De colección', 'Nuevo sin uso']::text[], 'img/piezas/p01.webp', 22),
  ('Voken', 'Dial verde con fechador', null, 'Japonés', null, null, 190, 'USD', 'disponible', array['Japan Made', 'De colección']::text[], 'img/piezas/p02.webp', 21),
  ('Longines', 'Dama · bisel engastado', 'Cuerda manual', 'Suizo', null, null, null, 'USD', 'disponible', array['Reloj-pulsera integrado de fines de los 60', 'Caja cuadrada pequeña con bisel engastado en brillantes', 'Malla tejida integrada en oro amarillo, acabado tipo corteza', 'Esfera plateada con índices bastón y agujas doradas', 'Solo en Prix']::text[], 'img/piezas/p03.webp', 20),
  ('Swiss Military', 'Dial blanco 24 horas', null, 'Suizo', null, null, 290, 'USD', 'disponible', array['Sin uso']::text[], 'img/piezas/p04.webp', 19),
  ('Tressa', 'Cuadrado automático', 'Automático', 'Suizo', null, null, 290, 'USD', 'disponible', array['Swiss Made', 'Cuadrados, última tendencia', 'Enchapado en oro']::text[], 'img/piezas/p05.webp', 18),
  ('Framont', 'Automatic Incabloc · día y fecha', 'Automático', 'Suizo', null, null, 390, 'USD', 'disponible', array['Swiss Made', 'Números romanos', 'De colección']::text[], 'img/piezas/p06.webp', 17),
  ('Seiko', 'Automatic 19 Jewels · día y fecha', 'Automático', 'Japonés', null, null, 290, 'USD', 'disponible', array['Japan Made']::text[], 'img/piezas/p07.webp', 16),
  ('Orient', 'Automatic 21 Jewels · bisel giratorio', 'Automático', 'Japonés', null, null, 390, 'USD', 'disponible', array['Único en el mercado', 'De colección', 'Water resist 10 bar']::text[], 'img/piezas/p08.webp', 15),
  ('Decca', 'Cuadrado Incabloc', null, 'Suizo', null, null, 290, 'USD', 'disponible', array['Swiss Made', 'Cuadrados, última tendencia']::text[], 'img/piezas/p09.webp', 14),
  ('Seiko', 'Lord Matic', 'Automático', 'Japonés', null, null, 390, 'USD', 'disponible', array['Colección total', '23 rubíes', 'Día y fecha']::text[], 'img/piezas/p10.webp', 13),
  ('Mervos', '25 Rubis Automatic', 'Automático', 'Suizo', null, null, 290, 'USD', 'disponible', array['Swiss Made', 'Fechador']::text[], 'img/piezas/p11.webp', 12),
  ('Aetos', 'Genève 17 Rubis', null, 'Suizo', null, null, 290, 'USD', 'disponible', array['Swiss Made', 'Pieza de los años 50', 'Segundero pequeño']::text[], 'img/piezas/p12.webp', 11),
  ('Omega', 'Seamaster De Ville', 'Automático', 'Suizo', null, null, 1590, 'USD', 'disponible', array['Swiss Made']::text[], 'img/piezas/p13.webp', 10),
  ('Fisco', 'Prestige', null, 'Suizo', null, null, 290, 'USD', 'disponible', array['Swiss Made', 'Pieza de colección']::text[], 'img/piezas/p14.webp', 9),
  ('Eterna', 'Eterna-Matic 1000', 'Automático', 'Suizo', null, null, null, 'USD', 'disponible', array['Swiss Made', 'Años 60', 'Súper colección, solo en Prix']::text[], 'img/piezas/p15.webp', 8),
  ('Orient', 'Automatic · día y fecha', 'Automático', 'Japonés', null, null, 290, 'USD', 'disponible', array['Japan Made']::text[], 'img/piezas/p16.webp', 7),
  ('Camy', 'Sea Club Superautomatic', 'Automático', 'Suizo', null, null, 290, 'USD', 'disponible', array['Swiss Made', 'Día y fecha']::text[], 'img/piezas/p17.webp', 6),
  ('Seiko', 'Sportura Chronograph', null, 'Japonés', null, null, 490, 'USD', 'disponible', array['Cronógrafo', 'Año 1998', '100 m']::text[], 'img/piezas/p18.webp', 5),
  ('Omega', 'Seamaster', 'Automático', 'Suizo', null, null, 1190, 'USD', 'disponible', array['Swiss Made', 'Años 50', 'Fechador']::text[], 'img/piezas/p19.webp', 4),
  ('Timex', 'Automatic · día y fecha', 'Automático', 'Otro', null, null, 290, 'USD', 'disponible', array['American Made']::text[], 'img/piezas/p20.webp', 3),
  ('Certina', 'DS Automatic', 'Automático', 'Suizo', null, null, null, 'USD', 'disponible', array['Modelo DS', 'Fechador']::text[], 'img/piezas/p21.webp', 2),
  ('Longines', 'Esfera blanca · 1920', null, 'Suizo', null, null, 990, 'USD', 'disponible', array['Swiss Made', 'Pieza exquisita', 'Segundero pequeño']::text[], 'img/piezas/p22.webp', 1);

-- 6. Después de crear el usuario del dueño (Authentication > Users > Add user), corré esto con su mail:
-- insert into public.editores (user_id) select id from auth.users where email = 'MAIL_DEL_DUEÑO';
