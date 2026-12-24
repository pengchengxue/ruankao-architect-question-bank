-- 软考架构师刷题题库 · 跨设备学习记录同步
-- 在 Supabase Dashboard -> SQL Editor 中执行（或 supabase db push）
-- 说明：每个登录用户仅存一条整包学习状态记录（state jsonb），按 user_id 隔离，
-- updated_at 由数据库触发器维护，客户端按 updated_at / 每题时间戳做字段级合并。

create table if not exists public.study_records (
  user_id uuid primary key references auth.users(id) on delete cascade,
  state jsonb not null default '{}'::jsonb,
  rev bigint not null default 1,
  updated_at timestamptz not null default now()
);

comment on table public.study_records is '按用户存储的学习记录（答题状态、主观题作答历史、收藏、模考记录等）';
comment on column public.study_records.state is '前端 ST 状态对象；字段级合并依据各记录内嵌时间戳与 updated_at';
comment on column public.study_records.rev is '客户端每次 upsert 递增，用于排查同步冲突';

create or replace function public.set_study_records_updated_at()
returns trigger language plpgsql as $$
begin
  new.updated_at := now();
  return new;
end;
$$;

drop trigger if exists trg_study_records_updated_at on public.study_records;
create trigger trg_study_records_updated_at
before insert or update on public.study_records
for each row execute function public.set_study_records_updated_at();

alter table public.study_records enable row level security;

drop policy if exists "study_records_select_own" on public.study_records;
create policy "study_records_select_own" on public.study_records
  for select to authenticated using (auth.uid() = user_id);

drop policy if exists "study_records_insert_own" on public.study_records;
create policy "study_records_insert_own" on public.study_records
  for insert to authenticated with check (auth.uid() = user_id);

drop policy if exists "study_records_update_own" on public.study_records;
create policy "study_records_update_own" on public.study_records
  for update to authenticated using (auth.uid() = user_id) with check (auth.uid() = user_id);

drop policy if exists "study_records_delete_own" on public.study_records;
create policy "study_records_delete_own" on public.study_records
  for delete to authenticated using (auth.uid() = user_id);

-- 若开启邮箱注册，建议在 Supabase Auth 设置中开启「确认邮箱」；
-- 本表不需要额外授权 anon 角色，所有读写均要求 authenticated。
