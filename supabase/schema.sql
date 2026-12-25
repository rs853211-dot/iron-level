-- Iron Level: cloud sync schema. Run once in Supabase: SQL Editor -> New query -> paste -> Run.
-- Safe to run again (idempotent). Every row belongs to one user; Row Level Security makes
-- sure a signed-in user can read and write only their own rows, even though the publishable key is public.

create table if not exists public.profiles (
  user_id    uuid primary key references auth.users (id) on delete cascade,
  data       jsonb not null,
  updated_at timestamptz not null default now(),
  constraint profiles_data_is_object check (jsonb_typeof(data) = 'object'),
  constraint profiles_data_size check (pg_column_size(data) < 200000)
);

create table if not exists public.workouts (
  user_id    uuid not null references auth.users (id) on delete cascade,
  id         text not null,
  data       jsonb not null,
  deleted    boolean not null default false,   -- tombstone, so a deletion reaches the other devices
  updated_at timestamptz not null default now(),
  primary key (user_id, id),
  constraint workouts_id_format check (id ~ '^[A-Za-z0-9_-]{1,64}$'),
  constraint workouts_data_is_object check (jsonb_typeof(data) = 'object'),
  constraint workouts_data_size check (pg_column_size(data) < 100000)
);

create index if not exists workouts_user_updated_idx on public.workouts (user_id, updated_at);

-- The server clock decides updated_at, never the phone's clock.
create or replace function public.touch_updated_at() returns trigger
language plpgsql set search_path = public as $$
begin
  new.updated_at := now();
  return new;
end $$;

drop trigger if exists profiles_touch on public.profiles;
create trigger profiles_touch before insert or update on public.profiles
  for each row execute function public.touch_updated_at();

drop trigger if exists workouts_touch on public.workouts;
create trigger workouts_touch before insert or update on public.workouts
  for each row execute function public.touch_updated_at();

alter table public.profiles enable row level security;
alter table public.workouts enable row level security;

drop policy if exists "own profile" on public.profiles;
create policy "own profile" on public.profiles
  for all to authenticated
  using ((select auth.uid()) = user_id)
  with check ((select auth.uid()) = user_id);

drop policy if exists "own workouts" on public.workouts;
create policy "own workouts" on public.workouts
  for all to authenticated
  using ((select auth.uid()) = user_id)
  with check ((select auth.uid()) = user_id);

-- Nobody without a login (the anon role) gets anything.
revoke all on public.profiles from anon;
revoke all on public.workouts from anon;
grant select, insert, update, delete on public.profiles to authenticated;
grant select, insert, update, delete on public.workouts to authenticated;

-- "Delete account" in the app: removes the signed-in user, and with it (on delete cascade) their profile and workouts.
-- It runs with the owner's rights, so it takes no argument: nobody can name another user.
create or replace function public.delete_my_account() returns void
language sql security definer set search_path = '' as $$
  delete from auth.users where id = (select auth.uid());
$$;
revoke all on function public.delete_my_account() from public, anon;
grant execute on function public.delete_my_account() to authenticated;

-- Groups: people who agreed to show each other how they train. One group per person, at most 30 people.
-- The two tables are closed to everybody; the app only gets what the functions below hand out.
create table if not exists public.groups (
  id         uuid primary key default gen_random_uuid(),
  name       text not null,
  code       text not null unique,
  owner      uuid not null references auth.users (id) on delete cascade,
  created_at timestamptz not null default now(),
  constraint groups_name_size check (char_length(name) between 1 and 40)
);
create table if not exists public.group_members (
  user_id   uuid primary key references auth.users (id) on delete cascade,
  group_id  uuid not null references public.groups (id) on delete cascade,
  joined_at timestamptz not null default now()
);
create index if not exists group_members_group_idx on public.group_members (group_id);
alter table public.groups enable row level security;
alter table public.group_members enable row level security;
revoke all on public.groups, public.group_members from public, anon, authenticated;

-- 8 random characters without I, O, 0 and 1: about a trillion codes. Bytes 6 to 9 of a uuid are not fully random.
create or replace function public.new_group_code() returns text
language sql volatile set search_path = '' as $$
  select string_agg(substr('ABCDEFGHJKLMNPQRSTUVWXYZ23456789', get_byte(b.v, i) % 32 + 1, 1), '')
  from (select decode(replace(gen_random_uuid()::text, '-', ''), 'hex') as v) b, unnest(array[0, 1, 2, 3, 4, 5, 10, 11]) as i;
$$;

create or replace function public.create_group(group_name text) returns void
language plpgsql security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); g uuid;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  if exists (select 1 from public.group_members where user_id = me) then raise exception 'already_in_group'; end if;
  insert into public.groups (name, code, owner)
    values (coalesce(nullif(btrim(left(group_name, 40)), ''), 'Iron Level'), public.new_group_code(), me) returning id into g;
  insert into public.group_members (user_id, group_id) values (me, g);
end $$;

create or replace function public.join_group(group_code text) returns void
language plpgsql security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); g uuid;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  if exists (select 1 from public.group_members where user_id = me) then raise exception 'already_in_group'; end if;
  select id into g from public.groups where code = upper(group_code) for update;   -- the lock keeps the limit true when two join at once
  if g is null then raise exception 'group_not_found'; end if;
  if (select count(*) from public.group_members where group_id = g) >= 30 then raise exception 'group_full'; end if;
  insert into public.group_members (user_id, group_id) values (me, g);
end $$;

-- The owner leaving ends the group for everybody.
create or replace function public.leave_group() returns void
language sql security definer set search_path = '' as $$
  delete from public.groups where owner = (select auth.uid());
  delete from public.group_members where user_id = (select auth.uid());
$$;

-- Only the owner removes others; the code changes, so the removed person cannot come back with the old one.
create or replace function public.remove_member(member uuid) returns void
language plpgsql security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); g uuid;
begin
  select id into g from public.groups where owner = me;
  if g is null or member = me then raise exception 'not_allowed'; end if;
  delete from public.group_members where user_id = member and group_id = g;
  if found then update public.groups set code = public.new_group_code() where id = g; end if;
end $$;

-- What members see of each other: name, program, own machines, workouts of the last 8 weeks. Never body weight, height, age or e-mail.
-- The code is shown to the owner only.
create or replace function public.my_group() returns jsonb
language sql stable security definer set search_path = '' as $$
  select jsonb_build_object(
    'name', g.name, 'owner', g.owner = m.user_id, 'code', case when g.owner = m.user_id then g.code end,
    'members', (
      select coalesce(jsonb_agg(jsonb_build_object(
        'id', x.user_id, 'owner', x.user_id = g.owner,
        'name', p.data -> 'name', 'program', p.data -> 'program', 'custom', p.data -> 'custom',
        'workouts', (
          select coalesce(jsonb_agg(jsonb_build_object('id', w.id, 'date', w.data -> 'date', 'exercises', w.data -> 'exercises')), '[]'::jsonb)
          from public.workouts w
          where w.user_id = x.user_id and not w.deleted and w.data ->> 'date' >= to_char(current_date - 56, 'YYYY-MM-DD'))
      ) order by x.joined_at), '[]'::jsonb)
      from public.group_members x left join public.profiles p on p.user_id = x.user_id
      where x.group_id = g.id and x.user_id <> m.user_id))
  from public.group_members m join public.groups g on g.id = m.group_id
  where m.user_id = (select auth.uid());
$$;

revoke all on function public.new_group_code() from public, anon, authenticated;
revoke all on function public.create_group(text), public.join_group(text), public.leave_group(), public.remove_member(uuid), public.my_group() from public, anon;
grant execute on function public.create_group(text), public.join_group(text), public.leave_group(), public.remove_member(uuid), public.my_group() to authenticated;
