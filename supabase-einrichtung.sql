-- Fit-Waage: einmal im Supabase-Projekt des Familienplaners ausführen
-- (Dashboard → SQL Editor → New query → alles einfügen → Run).
-- Das Skript kann gefahrlos mehrmals laufen.

-- 1) Daten je Nutzer: jede Zeile ist ein Eintrag (Messung, Mahlzeit, Training, Einstellung …)
create table if not exists public.fit_docs (
  user_id    uuid        not null default auth.uid() references auth.users(id) on delete cascade,
  col        text        not null check (col in ('entries','profile','settings','meals','activities','analysis','meta')),
  id         text        not null check (char_length(id) between 1 and 80),
  data       jsonb       not null,
  updated_at timestamptz not null default now(),
  primary key (user_id, col, id)
);
alter table public.fit_docs enable row level security;

-- Jeder sieht und ändert nur seine eigenen Daten
drop policy if exists fit_docs_lesen    on public.fit_docs;
drop policy if exists fit_docs_anlegen  on public.fit_docs;
drop policy if exists fit_docs_aendern  on public.fit_docs;
drop policy if exists fit_docs_loeschen on public.fit_docs;
create policy fit_docs_lesen    on public.fit_docs for select to authenticated using (user_id = (select auth.uid()));
create policy fit_docs_anlegen  on public.fit_docs for insert to authenticated with check (user_id = (select auth.uid()));
create policy fit_docs_aendern  on public.fit_docs for update to authenticated using (user_id = (select auth.uid())) with check (user_id = (select auth.uid()));
create policy fit_docs_loeschen on public.fit_docs for delete to authenticated using (user_id = (select auth.uid()));
revoke all on public.fit_docs from anon;
grant select, insert, update, delete on public.fit_docs to authenticated;

-- 2) Admin-Liste: nur für den App-Admin des Familienplaners (is_app_admin),
--    zeigt keine Gesundheitsdaten, nur die Anzahl der Einträge
create or replace function public.fit_admin_nutzer()
returns table (email text, registriert timestamptz, zuletzt_angemeldet timestamptz,
               messungen int, mahlzeiten int, einheiten int, zuletzt_aktiv timestamptz)
language plpgsql security definer set search_path = public, auth as $$
begin
  if not coalesce(public.is_app_admin(), false) then
    raise exception 'not_app_admin';
  end if;
  return query
    select u.email::text, u.created_at, u.last_sign_in_at,
           (count(*) filter (where d.col = 'entries'))::int,
           (count(*) filter (where d.col = 'meals'))::int,
           (count(*) filter (where d.col = 'activities'))::int,
           max(d.updated_at)
    from auth.users u
    join public.fit_docs d on d.user_id = u.id
    group by u.id, u.email, u.created_at, u.last_sign_in_at
    order by max(d.updated_at) desc nulls last;
end $$;
revoke all on function public.fit_admin_nutzer() from public, anon;
grant execute on function public.fit_admin_nutzer() to authenticated;

-- 3) Zähler für die Claude-Auswertung (nur nötig, wenn du die Funktion fit-ki einrichtest)
create table if not exists public.fit_ki_nutzung (
  user_id uuid not null references auth.users(id) on delete cascade,
  tag     date not null default current_date,
  anzahl  int  not null default 0,
  primary key (user_id, tag)
);
alter table public.fit_ki_nutzung enable row level security;   -- keine Regeln: nur der Server darf

create or replace function public.fit_ki_zaehlen(p_user uuid)
returns int language sql security definer set search_path = public as $$
  insert into public.fit_ki_nutzung (user_id, tag, anzahl) values (p_user, current_date, 1)
  on conflict (user_id, tag) do update set anzahl = public.fit_ki_nutzung.anzahl + 1
  returning anzahl;
$$;
revoke all on function public.fit_ki_zaehlen(uuid) from public, anon, authenticated;
grant execute on function public.fit_ki_zaehlen(uuid) to service_role;
