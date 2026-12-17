-- Run once in the Supabase SQL editor (or with scripts/create_tables.py).
create table if not exists reports (
    id text primary key,
    payload jsonb not null,
    created_at timestamptz not null default now()
);

create table if not exists requests (
    visitor text not null,
    at timestamptz not null default now()
);
create index if not exists requests_visitor on requests (visitor, at);

create table if not exists pep8_cache (
    anchor text primary key,
    body text not null,
    fetched_at timestamptz not null default now()
);

-- No policies: the public Supabase API cannot read or write these tables.
-- Only the server's database connection can.
alter table reports enable row level security;
alter table requests enable row level security;
alter table pep8_cache enable row level security;
