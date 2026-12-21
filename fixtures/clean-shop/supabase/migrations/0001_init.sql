-- Initial schema (money in integer minor units, timestamps with time zone, RLS on every table)
create table users (
  id uuid primary key default gen_random_uuid(),
  email text not null,
  password_hash text not null,
  role text not null default 'user' check (role in ('user', 'admin')),
  status text not null default 'active' check (status in ('active', 'blocked', 'deleted')),
  credits integer not null default 0 check (credits >= 0),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create unique index users_email_key on users (lower(email));

create table profiles (
  user_id uuid primary key references users(id) on delete cascade,
  full_name text check (char_length(full_name) <= 120),
  avatar_url text check (char_length(avatar_url) <= 500),
  updated_at timestamptz not null default now()
);

create table products (
  id integer generated always as identity primary key,
  name text not null,
  description text,
  price_cents integer not null check (price_cents > 0),
  currency char(3) not null default 'usd',
  credits integer not null default 0 check (credits >= 0),
  active boolean not null default true
);

create table orders (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references users(id) on delete restrict,
  product_id integer not null references products(id) on delete restrict,
  amount_cents integer not null check (amount_cents > 0),
  currency char(3) not null,
  status text not null check (status in ('pending', 'paid', 'expired', 'refunded')),
  stripe_session_id text unique,
  stripe_session_url text,
  stripe_payment_intent_id text unique,
  paid_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index orders_user_id_idx on orders (user_id, created_at desc);
create index orders_product_id_idx on orders (product_id);
create unique index orders_one_pending_per_product on orders (user_id, product_id) where status = 'pending';

create table payments (
  id bigint generated always as identity primary key,
  order_id uuid not null references orders(id) on delete restrict,
  stripe_payment_intent_id text not null unique,
  amount_cents integer not null check (amount_cents > 0),
  currency char(3) not null,
  created_at timestamptz not null default now()
);
create index payments_order_id_idx on payments (order_id);

create table processed_events (
  event_id text primary key,
  type text not null,
  processed_at timestamptz not null default now()
);

create table reviews (
  id bigint generated always as identity primary key,
  product_id integer not null references products(id) on delete cascade,
  user_id uuid not null references users(id) on delete cascade,
  author_name text not null check (char_length(author_name) <= 80),
  body text not null check (char_length(body) <= 4000),
  created_at timestamptz not null default now()
);
create index reviews_product_id_idx on reviews (product_id);
create index reviews_user_id_idx on reviews (user_id);

create table audit_logs (
  id bigint generated always as identity primary key,
  actor_id uuid references users(id) on delete set null,
  action text not null,
  details jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now()
);
create index audit_logs_actor_id_idx on audit_logs (actor_id, created_at desc);

create table rate_limits (
  key text not null,
  window_start timestamptz not null,
  hits integer not null default 0,
  primary key (key, window_start)
);

create table outbox (
  id bigint generated always as identity primary key,
  kind text not null,
  payload jsonb not null,
  sent_at timestamptz,
  created_at timestamptz not null default now()
);

-- Row Level Security: enabled everywhere. Server code uses a server-side connection; browser clients
-- (anon/authenticated) only get the policies below. Tables without policies deny all client access.
alter table users enable row level security;
alter table profiles enable row level security;
alter table products enable row level security;
alter table orders enable row level security;
alter table payments enable row level security;
alter table processed_events enable row level security;
alter table reviews enable row level security;
alter table audit_logs enable row level security;
alter table rate_limits enable row level security;
alter table outbox enable row level security;

create policy "public catalogue" on products for select using (active);
create policy "own orders" on orders for select to authenticated using (user_id = (select auth.uid()));
create policy "own profile read" on profiles for select to authenticated using (user_id = (select auth.uid()));
create policy "own profile update" on profiles for update to authenticated
  using (user_id = (select auth.uid())) with check (user_id = (select auth.uid()));
create policy "reviews are public" on reviews for select using (true);
create policy "write own reviews" on reviews for insert to authenticated with check (user_id = (select auth.uid()));
