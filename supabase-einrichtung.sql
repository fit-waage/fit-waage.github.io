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

-- 4) Premium (Foto vom Essen, Barcode-Scan): wer bis wann freigeschaltet ist
create table if not exists public.fit_premium (
  user_id   uuid        primary key references auth.users(id) on delete cascade,
  bis       timestamptz not null,
  quelle    text        not null default 'admin',
  geaendert timestamptz not null default now()
);
alter table public.fit_premium enable row level security;
drop policy if exists fit_premium_lesen on public.fit_premium;
create policy fit_premium_lesen on public.fit_premium for select to authenticated using (user_id = (select auth.uid()));
revoke all on public.fit_premium from anon;
grant select on public.fit_premium to authenticated;

create or replace function public.fit_ist_premium(p_user uuid)
returns boolean language sql stable security definer set search_path = public as $$
  select exists (select 1 from public.fit_premium where user_id = p_user and bis > now());
$$;
revoke all on function public.fit_ist_premium(uuid) from public, anon, authenticated;
grant execute on function public.fit_ist_premium(uuid) to service_role;

create or replace function public.fit_admin_premium_liste()
returns table (user_id uuid, bis timestamptz, quelle text)
language plpgsql security definer set search_path = public as $$
begin
  if not coalesce(public.is_app_admin(), false) then raise exception 'not_app_admin'; end if;
  return query select p.user_id, p.bis, p.quelle from public.fit_premium p;
end $$;
revoke all on function public.fit_admin_premium_liste() from public, anon;
grant execute on function public.fit_admin_premium_liste() to authenticated;

create or replace function public.fit_admin_set_premium(uid uuid, p_bis timestamptz)
returns void language plpgsql security definer set search_path = public as $$
begin
  if not coalesce(public.is_app_admin(), false) then raise exception 'not_app_admin'; end if;
  if p_bis is null then
    delete from public.fit_premium where user_id = uid;
  else
    insert into public.fit_premium (user_id, bis, quelle) values (uid, p_bis, 'admin')
    on conflict (user_id) do update set bis = excluded.bis, quelle = 'admin', geaendert = now();
  end if;
end $$;
revoke all on function public.fit_admin_set_premium(uuid, timestamptz) from public, anon;
grant execute on function public.fit_admin_set_premium(uuid, timestamptz) to authenticated;

-- 5) Verbesserungsvorschläge von Nutzern, Admin sieht alle
create table if not exists public.fit_feedback (
  id       uuid        primary key default gen_random_uuid(),
  user_id  uuid        not null default auth.uid() references auth.users(id) on delete cascade,
  art      text        not null check (art in ('idee','fehler','lob')),
  bereich  text        check (char_length(bereich) <= 40),
  text     text        not null check (char_length(text) between 3 and 2000),
  status   text        not null default 'neu' check (status in ('neu','geplant','erledigt','abgelehnt')),
  antwort  text        check (char_length(antwort) <= 1000),
  erstellt timestamptz not null default now()
);
alter table public.fit_feedback enable row level security;
drop policy if exists fit_feedback_lesen on public.fit_feedback;
drop policy if exists fit_feedback_senden on public.fit_feedback;
create policy fit_feedback_lesen on public.fit_feedback for select to authenticated using (user_id = (select auth.uid()));
create policy fit_feedback_senden on public.fit_feedback for insert to authenticated with check (
  user_id = (select auth.uid()) and status = 'neu' and antwort is null
  and (select count(*) from public.fit_feedback f where f.user_id = (select auth.uid()) and f.erstellt > now() - interval '1 day') < 20
);
revoke all on public.fit_feedback from anon;
grant select, insert on public.fit_feedback to authenticated;

create or replace function public.fit_admin_feedback()
returns table (id uuid, email text, art text, bereich text, text text, status text, antwort text, erstellt timestamptz)
language plpgsql security definer set search_path = public, auth as $$
begin
  if not coalesce(public.is_app_admin(), false) then raise exception 'not_app_admin'; end if;
  return query select f.id, u.email::text, f.art, f.bereich, f.text, f.status, f.antwort, f.erstellt
    from public.fit_feedback f left join auth.users u on u.id = f.user_id order by f.erstellt desc limit 500;
end $$;
revoke all on function public.fit_admin_feedback() from public, anon;
grant execute on function public.fit_admin_feedback() to authenticated;

create or replace function public.fit_admin_feedback_setzen(p_id uuid, p_status text, p_antwort text)
returns void language plpgsql security definer set search_path = public as $$
begin
  if not coalesce(public.is_app_admin(), false) then raise exception 'not_app_admin'; end if;
  update public.fit_feedback set status = p_status, antwort = nullif(trim(p_antwort), '') where id = p_id;
end $$;
revoke all on function public.fit_admin_feedback_setzen(uuid, text, text) from public, anon;
grant execute on function public.fit_admin_feedback_setzen(uuid, text, text) to authenticated;

create or replace function public.fit_admin_feedback_loeschen(p_id uuid)
returns void language plpgsql security definer set search_path = public as $$
begin
  if not coalesce(public.is_app_admin(), false) then raise exception 'not_app_admin'; end if;
  delete from public.fit_feedback where id = p_id;
end $$;
revoke all on function public.fit_admin_feedback_loeschen(uuid) from public, anon;
grant execute on function public.fit_admin_feedback_loeschen(uuid) to authenticated;

-- 6) 7 Tage Premium zum Testen für neue Nutzer (einmalig, beim ersten Anmelden in der Fit-Waage)
--    Neu ist, wer noch keine Fit-Waage-Daten hat oder dessen Zugang jünger als 7 Tage ist.
--    Der Eintrag bleibt nach Ablauf stehen, damit der Test nicht ein zweites Mal startet.
create or replace function public.fit_test_start()
returns boolean language plpgsql security definer set search_path = public, auth as $$
declare uid uuid := auth.uid(); erstellt timestamptz; hat_daten boolean; ende timestamptz;
begin
  if uid is null then return false; end if;
  if exists (select 1 from public.fit_premium where user_id = uid) then return false; end if;
  select created_at into erstellt from auth.users where id = uid;
  hat_daten := exists (select 1 from public.fit_docs where user_id = uid);
  ende := case when not hat_daten then now() + interval '7 days' else erstellt + interval '7 days' end;
  if ende <= now() then return false; end if;
  insert into public.fit_premium (user_id, bis, quelle) values (uid, ende, 'test') on conflict (user_id) do nothing;
  return found;
end $$;
revoke all on function public.fit_test_start() from public, anon;
grant execute on function public.fit_test_start() to authenticated;
