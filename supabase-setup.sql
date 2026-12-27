-- Recall cloud sync: setup of one Supabase project.
--
-- Run this once in the project's SQL editor (Dashboard > SQL Editor > paste > Run).
-- It can be run again at any time: it changes nothing that is already in place
-- and deletes no data.
--
-- What it creates, and nothing else:
--   1. the table public.recall_rows, where the app keeps answers, edits, flags and settings;
--   2. the function public.recall_stats(), which the app asks for counts and the server's time;
--   3. the private file folder (storage bucket) "recall", for pictures and the bank file.
-- Every signed-in user sees and changes only their own rows and their own files.
-- Nothing is readable without signing in.

-- 1. The table -----------------------------------------------------------------

-- every row the server receives gets the next number; a device asks for "everything after number N"
create sequence if not exists public.recall_rows_ver;

create table if not exists public.recall_rows (
  user_id uuid   not null default auth.uid() references auth.users (id) on delete cascade,
  kind    text   not null,                       -- ev, ed, fl, rs, kv, im, bk
  id      text   not null,
  t       bigint not null default 0,             -- time of the record on the device, in milliseconds
  data    jsonb  not null default '{}'::jsonb,
  ver     bigint not null default 0,             -- set by the server on every write
  at      bigint not null default 0,             -- server time of the write, in milliseconds
  primary key (user_id, kind, id)
);

create index if not exists recall_rows_user_ver on public.recall_rows (user_id, ver);

create or replace function public.recall_rows_stamp()
returns trigger
language plpgsql
set search_path = ''
as $$
begin
  new.ver := nextval('public.recall_rows_ver');
  new.at  := (extract(epoch from clock_timestamp()) * 1000)::bigint;
  return new;
end
$$;

drop trigger if exists recall_rows_stamp on public.recall_rows;
create trigger recall_rows_stamp
  before insert or update on public.recall_rows
  for each row execute function public.recall_rows_stamp();

-- access: signed-in users, their own rows only
alter table public.recall_rows enable row level security;

drop policy if exists "recall rows: own rows only" on public.recall_rows;
create policy "recall rows: own rows only" on public.recall_rows
  for all to authenticated
  using ((select auth.uid()) = user_id)
  with check ((select auth.uid()) = user_id);

revoke all on public.recall_rows from anon;
grant select, insert, update, delete on public.recall_rows to authenticated;
grant usage, select on sequence public.recall_rows_ver to authenticated;

-- 2. The status question ---------------------------------------------------------

create or replace function public.recall_stats()
returns json
language sql
set search_path = ''
as $$
  select json_build_object(
    'now', (extract(epoch from clock_timestamp()) * 1000)::bigint,
    'n',   (select count(*) from public.recall_rows where user_id = (select auth.uid())),
    'ev',  (select count(*) from public.recall_rows where user_id = (select auth.uid()) and kind = 'ev')
  );
$$;

revoke all on function public.recall_stats() from public, anon;
grant execute on function public.recall_stats() to authenticated;

-- 3. The file folder ---------------------------------------------------------------

insert into storage.buckets (id, name, public)
values ('recall', 'recall', false)
on conflict (id) do update set public = false;

-- files live under recall/<user id>/...: each user reaches their own folder only
drop policy if exists "recall files: read own" on storage.objects;
create policy "recall files: read own" on storage.objects
  for select to authenticated
  using (bucket_id = 'recall' and (storage.foldername(name))[1] = (select auth.uid())::text);

drop policy if exists "recall files: add own" on storage.objects;
create policy "recall files: add own" on storage.objects
  for insert to authenticated
  with check (bucket_id = 'recall' and (storage.foldername(name))[1] = (select auth.uid())::text);

drop policy if exists "recall files: replace own" on storage.objects;
create policy "recall files: replace own" on storage.objects
  for update to authenticated
  using (bucket_id = 'recall' and (storage.foldername(name))[1] = (select auth.uid())::text)
  with check (bucket_id = 'recall' and (storage.foldername(name))[1] = (select auth.uid())::text);

drop policy if exists "recall files: delete own" on storage.objects;
create policy "recall files: delete own" on storage.objects
  for delete to authenticated
  using (bucket_id = 'recall' and (storage.foldername(name))[1] = (select auth.uid())::text);
