-- Draft migration: review and test in a staging Supabase project before applying.
begin;
create table public.itinerary_submissions (
 id uuid primary key default gen_random_uuid(),
 author_id uuid not null references auth.users(id) on delete cascade,
 payload jsonb not null check (jsonb_typeof(payload)='object' and octet_length(payload::text)<=30000),
 status text not null default 'pending_screening' check(status in ('pending_screening','needs_changes','pending_editor','rejected','approved')),
 created_at timestamptz not null default now()
);
alter table public.itinerary_submissions enable row level security;
revoke all on public.itinerary_submissions from anon, authenticated;
grant select (id,author_id,payload,status,created_at) on public.itinerary_submissions to authenticated;
create policy own_submission_read on public.itinerary_submissions for select to authenticated using (auth.uid()=author_id);
-- No browser insert/update/delete policy. Only a trusted server may accept submissions.
create table public.itinerary_review_log (
 id bigint generated always as identity primary key,
 submission_id uuid not null references public.itinerary_submissions(id) on delete cascade,
 action text not null,
 details jsonb not null default '{}'::jsonb,
 created_at timestamptz not null default now()
);
alter table public.itinerary_review_log enable row level security;
revoke all on public.itinerary_review_log from anon,authenticated;
-- No public content table or publishing endpoint in this migration.
commit;
