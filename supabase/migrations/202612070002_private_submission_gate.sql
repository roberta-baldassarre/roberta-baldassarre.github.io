-- Staging-only migration; apply after the private submissions schema.
begin;
create table public.itinerary_submission_limits (
 author_id uuid primary key references auth.users(id) on delete cascade,
 window_start timestamptz not null,
 attempts integer not null check(attempts>=0)
);
alter table public.itinerary_submission_limits enable row level security;
revoke all on public.itinerary_submission_limits from public,anon,authenticated;
create or replace function public.enqueue_screened_itinerary(p_author uuid,p_payload jsonb)
returns uuid language plpgsql security invoker set search_path='' as $$
declare n integer; submission uuid;
begin
 if p_author is null or p_payload is null or jsonb_typeof(p_payload)<>'object' or octet_length(p_payload::text)>30000 then raise exception 'Invalid submission'; end if;
 if jsonb_typeof(p_payload->'destination') is distinct from 'string' or length(btrim(p_payload->>'destination')) not between 2 and 200 then raise exception 'Invalid destination'; end if;
 if jsonb_typeof(p_payload->'days') is distinct from 'array' then raise exception 'Invalid days'; end if;
 if jsonb_array_length(p_payload->'days') not between 1 and 30 then raise exception 'Invalid days'; end if;
 insert into public.itinerary_submission_limits as l(author_id,window_start,attempts) values(p_author,now(),1)
 on conflict(author_id) do update set attempts=case when l.window_start<now()-interval '1 day' then 1 else l.attempts+1 end,window_start=case when l.window_start<now()-interval '1 day' then now() else l.window_start end returning attempts into n;
 if n>5 then return null; end if;
 insert into public.itinerary_submissions(author_id,payload,status) values(p_author,p_payload,'pending_screening') returning id into submission;
 insert into public.itinerary_review_log(submission_id,action) values(submission,'queued_for_screening');
 return submission;
end $$;
revoke all on function public.enqueue_screened_itinerary(uuid,jsonb) from public,anon,authenticated;
grant execute on function public.enqueue_screened_itinerary(uuid,jsonb) to service_role;
grant select,insert,update on public.itinerary_submission_limits to service_role;
grant select,insert on public.itinerary_submissions to service_role;
grant insert on public.itinerary_review_log to service_role;
grant usage,select on sequence public.itinerary_review_log_id_seq to service_role;
commit;
