# Natyalaya — Mysuru Shaili Bharatanatyam Academy (Davanagere, Karnataka)

**Artistic Directors & Gurus**: Vidhushi Keerthana Purshotham & Vidhushi Bhumika K

A responsive, classical Indian dance academy website dedicated to the royal Mysuru Shaili (Mysore Style) of Bharatanatyam in Davanagere, Karnataka, with backend API, Supabase cloud synchronization, and Vercel serverless deployment support.

---

## 🌟 Features

- **Classical Aesthetic**: Deep Maroon (`#5C1A21`), Sacred Temple Gold (`#C9A227`), Ivory Parchment (`#F6EEE0`), and Deep Teal (`#1F4E4E`) with elegant serif typography (`Cinzel`, `Marcellus`, `Lora`).
- **3 Core Curriculum Cards**: Adavus & Basics, Abhinaya (Navarasas), Margam Training (Arangetram Repertoire).
- **Interactive Schedule Table**: Filterable by Beginner, Intermediate, and Advanced levels.
- **Functional Enrollment Form**: Client-side validation + backend submission with reference ID generation and confirmation modal.
- **Supabase Cloud Sync & Local Persistence**: Real-time database sync with fallback storage.
- **Live Student Registry Drawer**: Slide-out panel to view, manage, and configure cloud connections.
- **Vercel Serverless Ready**: `vercel.json` and `api/index.py` configured for one-click deployment.

---

## 🚀 Running Locally

```bash
# Start the Python server
py server.py
```
Open **[http://localhost:8000](http://localhost:8000)** in your browser.

---

## 🗄 Supabase Database Setup

1. Open your [Supabase Dashboard](https://supabase.com/dashboard) and create a new project.
2. Go to the **SQL Editor** tab.
3. Copy and paste the contents of [`schema.sql`](schema.sql) and click **Run**.
4. In your website, click **⚙ Records & Cloud** at the top right, enter your `Supabase URL` and `Anon Key`, and click **Save & Connect**!

---

## 🌐 Deploy to Vercel

1. Go to **[vercel.com/new](https://vercel.com/new)**.
2. Import this project repository (or run `vercel` via CLI).
3. Under **Environment Variables**, add:
   - `SUPABASE_URL` = your Supabase URL
   - `SUPABASE_KEY` = your Supabase Anon Public Key
4. Click **Deploy** to get your live Vercel URL!
