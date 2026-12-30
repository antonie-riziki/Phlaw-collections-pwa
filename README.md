# Phlaw Collections

Mobile-first online department store for Kenya: household goods, clothing, footwear, baby and school essentials.
**This is a prototype.** Products, customers, orders and reviews are mock data, and payments are simulated.

**Live demo:** https://phlaw-collections.vercel.app

## Run it locally

Needs Python 3.11+ and Node 20.19+ (or 22.12+).

```bash
./run.sh            # then open http://localhost:8000
```

| What | Where |
|---|---|
| Shop | `/` |
| Store dashboard | `/admin` (sign in at `/account` first) |
| API docs | `/api/docs/` |

The first run prints a random owner password for `admin@phlaw.example`. To choose your own, set `ADMIN_PASSWORD`
before the first run. To start over: `cd backend && DJANGO_DEBUG=1 python manage.py seed --reset`.

Discount codes to try: `KARIBU10`, `SAVE200`, `FREEDEL`.

For hot reload, run `python manage.py runserver` in `backend/` and `npm run dev` in `frontend/`.

## Stack

- **Frontend:** React, TypeScript, Tailwind CSS, Radix dialog, React Router, TanStack Query, Vite PWA
- **Backend:** Django, Django REST Framework, OpenAPI. SQLite by default, PostgreSQL through `DATABASE_URL`
- **Layout:** `backend/apps/<domain>` (catalog, inventory, cart, orders, payments, delivery, promotions, ...), `frontend/src`

## Tests

```bash
cd backend && DJANGO_DEBUG=1 python manage.py test
```

13 tests cover search, restricted goods, stock reservation and overselling, payment callbacks, server-side pricing,
order privacy, CSRF, admin roles and the assistant. There are no automated frontend tests yet.

## What is simulated or placeholder

| Area | Current state | To go live |
|---|---|---|
| M-Pesa and card | Simulated, labelled in the UI | Add providers in `apps/payments/providers.py` (Daraja, card gateway) |
| Shopping assistant | Rule-based, answers from the live catalogue | Implement the Gemini adapter described in `apps/assistant/engine.py` |
| SMS | Recorded, not sent | Implement `send_sms` in `apps/notifications/services.py` |
| Email | Printed to the server log | Set `EMAIL_BACKEND` and SMTP settings |
| Push notifications | Service worker handler only | Add subscriptions and a push sender |
| Product images | Generated SVG illustrations | Upload real photographs in the dashboard |
| Image storage | Local disk | Cloud object storage or a CDN |
| Support number | `+254700000000` | Set `SUPPORT_PHONE` and `SUPPORT_WHATSAPP` |

## Vercel deployment

Pushing to `main` redeploys. `vercel.json` and `scripts/vercel-build.sh` publish the React build to the CDN and run
Django as a serverless function in Frankfurt, next to the Supabase Postgres database (`phlaw-collections`).

- Project environment variables: `DATABASE_URL` (transaction pooler, port 6543), `DJANGO_SECRET_KEY`,
  `PAYMENT_WEBHOOK_SECRET`, `ADMIN_PASSWORD` (used only when the first owner account is created).
- Tables live in a private `phlaw` schema, so Supabase's public API does not expose them.
- Production builds run `migrate` and `seed`. Remove the `seed` line before holding real business data.
- Image uploads are turned off because the filesystem is read-only; connect cloud storage to enable them.

## Production checklist

1. Copy the variables in `backend/.env.example` into your host's environment. Keep `DJANGO_DEBUG=0`.
2. Use PostgreSQL, run `migrate` and `collectstatic`, build the frontend, serve with `gunicorn config.wsgi`
   (from `backend/`) behind HTTPS. Restart after each frontend build.
3. Schedule `python manage.py expire_reservations` every few minutes to release unpaid stock.
4. Do not seed mock data into the live database.
5. Request rate limits use Django's per-process cache. Configure a shared cache when running several workers.
6. Review delivery fees, prices, return policy and the restricted-goods list with the business.
