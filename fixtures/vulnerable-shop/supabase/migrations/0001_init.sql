-- Initial schema
create table users (
  id uuid primary key default gen_random_uuid(),
  email text,
  phone text,
  password_hash text not null,
  role text default 'user',
  is_blocked boolean default false,
  is_deleted boolean default false,
  is_active boolean default true,
  admin_note text,
  credits integer default 0,
  created_at timestamp default now()
);

create table profiles (
  "userId" uuid references users(id),
  email text,
  full_name text,
  avatar_url text
);

create table customers (
  id serial primary key,
  user_id uuid references users(id),
  email text,
  stripe_customer_id text
);

create table products (
  id serial primary key,
  name text not null,
  description text,
  price double precision not null,
  credits integer not null default 0
);

create table orders (
  id uuid primary key default gen_random_uuid(),
  user_id uuid references users(id),
  product_id integer references products(id),
  amount double precision,
  status text,          -- 'pending', 'paid', 'Paid', 'expired', '3'
  created_at timestamp default now()
);

create table payments (
  id serial primary key,
  order_id uuid references orders(id),
  user_id uuid references users(id) on delete cascade,
  stripe_payment_intent_id text,
  amount double precision,
  created_at timestamp default now()
);

create table reviews (
  id serial primary key,
  product_id integer references products(id),
  author text,
  body text
);

create table audit_logs (
  actor uuid,
  action text,
  data jsonb,
  created_at timestamp default now()
);

alter table products enable row level security;
-- Public catalog: anyone may read products (intended)
create policy "products are publicly readable" on products for select using (true);

alter table orders enable row level security;
create policy "orders access" on orders for all using (true);
