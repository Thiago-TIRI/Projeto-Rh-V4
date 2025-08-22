
create extension if not exists vector;

create table if not exists organizations (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  created_at timestamptz default now()
);

create table if not exists candidates (
  id uuid primary key default gen_random_uuid(),
  org_id uuid references organizations(id) on delete cascade,
  full_name text,
  email text unique,
  phone text,
  whatsapp_id text,
  linkedin_url text,
  location text,
  source text,
  created_at timestamptz default now()
);

create table if not exists jobs (
  id uuid primary key default gen_random_uuid(),
  org_id uuid references organizations(id) on delete cascade,
  title text not null,
  description text,
  requirements_json jsonb not null default '{}'::jsonb,
  seniority text,
  location_mode text,
  salary_range text,
  status text default 'aberta',
  created_at timestamptz default now()
);

create table if not exists resumes (
  id uuid primary key default gen_random_uuid(),
  org_id uuid references organizations(id) on delete cascade,
  candidate_id uuid references candidates(id) on delete cascade,
  file_url text not null,
  file_hash text,
  language text,
  text_extracted text,
  parsed_json jsonb,
  source text,
  created_at timestamptz default now()
);

create table if not exists applications (
  id uuid primary key default gen_random_uuid(),
  org_id uuid references organizations(id) on delete cascade,
  job_id uuid references jobs(id) on delete cascade,
  candidate_id uuid references candidates(id) on delete cascade,
  resume_id uuid references resumes(id) on delete set null,
  score numeric check (score >= 0 and score <= 100),
  score_breakdown jsonb,
  summary text,
  matched_skills text[],
  status text default 'novo',
  created_at timestamptz default now()
);

create table if not exists resume_embeddings (
  resume_id uuid primary key references resumes(id) on delete cascade,
  embedding vector(1536)
);

create table if not exists job_embeddings (
  job_id uuid primary key references jobs(id) on delete cascade,
  embedding vector(1536)
);
