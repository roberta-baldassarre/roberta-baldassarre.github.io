-- Staging migration. No publication capability is introduced.
begin;
create table public.itinerary_screening_results (
 submission_id uuid primary key references public.itinerary_submissions(id) on delete cascade,
 payload_snapshot jsonb not null,
 safety_pass boolean not null default false,
 privacy_pass boolean not null default false,
 quality_pass boolean not null default false,
 duplicate_review_pass boolean not null default false,
 screened_at timestamptz not null default now(),
 check (jsonb_typeof(payload_snapshot)='object' and octet_length(payload_snapshot::text)<=30000)
);
alter table public.itinerary_screening_results enable row level security;
revoke all on public.itinerary_screening_results from public,anon,authenticated;
grant select,insert,update on public.itinerary_screening_results to service_role;
create or replace function public.guard_itinerary_approval() returns trigger language plpgsql security invoker set search_path='' as $$
begin
 if new.status in ('pending_editor','approved') then
  if not exists(select 1 from public.itinerary_screening_results s where s.submission_id=new.id and s.payload_snapshot=new.payload and s.safety_pass and s.privacy_pass and s.quality_pass and s.duplicate_review_pass) then
   raise exception 'Required screening missing or stale';
  end if;
 end if;
 if new.status='approved' then raise exception 'Approval disabled until secure editorial workflow is deployed'; end if;
 return new;
end $$;
revoke all on function public.guard_itinerary_approval() from public,anon,authenticated;
create trigger itinerary_approval_guard before insert or update on public.itinerary_submissions for each row execute function public.guard_itinerary_approval();
commit;
