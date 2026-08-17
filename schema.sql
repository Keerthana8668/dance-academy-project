-- ==============================================================================
-- ACHARYA'S NATYALAYA - SUPABASE DATABASE SCHEMA
-- Classical Indian Bharatanatyam Dance Academy
-- ==============================================================================

-- 1. Create Enrollments Table
create table if not exists public.enrollments (
    id uuid primary key default gen_random_uuid(),
    created_at timestamp with time zone default timezone('utc'::text, now()) not null,
    full_name text not null,
    email text not null,
    phone text,
    level text not null check (level in ('Beginner', 'Intermediate', 'Advanced')),
    preferred_batch text not null,
    message text,
    reference_id text not null,
    status text default 'Confirmed' check (status in ('Confirmed', 'Pending', 'Waitlisted', 'Completed'))
);

-- 2. Create Contact Inquiries Table
create table if not exists public.contact_inquiries (
    id uuid primary key default gen_random_uuid(),
    created_at timestamp with time zone default timezone('utc'::text, now()) not null,
    name text not null,
    email text not null,
    phone text,
    subject text,
    message text not null
);

-- 3. Enable Row Level Security (RLS)
alter table public.enrollments enable row level security;
alter table public.contact_inquiries enable row level security;

-- 4. Create Policies for Public Access (Insert & Read for demo academy website)
create policy "Allow public anonymous insert to enrollments" 
on public.enrollments for insert 
with check (true);

create policy "Allow public anonymous read of enrollments" 
on public.enrollments for select 
using (true);

create policy "Allow public anonymous delete to enrollments" 
on public.enrollments for delete 
using (true);

create policy "Allow public anonymous insert to contact_inquiries" 
on public.contact_inquiries for insert 
with check (true);

create policy "Allow public anonymous read of contact_inquiries" 
on public.contact_inquiries for select 
using (true);

-- 5. Seed Initial Demo Registrations
insert into public.enrollments (full_name, email, phone, level, preferred_batch, message, reference_id, status)
values 
('Ananya Sundaram', 'ananya.sundaram@example.com', '+91 98450 12345', 'Beginner', 'Weekend Morning (Sat-Sun 09:00 AM)', 'Excited to begin my classical dance journey from foundational Adavus!', 'NATYA-2026-0811', 'Confirmed'),
('Meera Raghavan', 'meera.raghavan@example.com', '+91 98840 56789', 'Intermediate', 'Weekday Evening (Tue-Thu 05:30 PM)', 'Learned till Jatiswaram earlier, looking forward to Varnam & Abhinaya.', 'NATYA-2026-0812', 'Confirmed'),
('Priya Venkatesh', 'priya.venkat@example.com', '+91 94440 98765', 'Advanced', 'Saturday Margam Intensive (04:00 PM)', 'Preparing for Arangetram recital under guru guidance.', 'NATYA-2026-0813', 'Confirmed')
on conflict do nothing;
