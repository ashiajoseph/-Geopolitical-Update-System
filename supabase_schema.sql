-- Supabase schema for the Geopolitical Update System

create table if not exists articles (
  id text primary key,
  country_code text not null,
  country_name text not null,
  title text,
  summary text,
  url text,
  published_at text,
  source text,
  collected_at timestamp with time zone default now()
);
