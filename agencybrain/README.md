# AgencyBrain

Self-serve work AI for digital agencies of 10 to 80 people. It answers "what did we promise this client, and where are the assets?" from one client's own notes and files, with a source on every line.

**Stack:** Next.js (App Router, Server Components, Server Actions), TypeScript strict, Tailwind v4 (CSS tokens in `src/app/globals.css`), Prisma 7 on Neon, Better Auth, Stripe, Resend, Vercel AI SDK through the AI Gateway.

## What works today
Client workspaces, pasted notes and uploaded text files, Google Drive folder sync, full-text search (free), cited AI answers (free allowance per month, unlimited on premium), Stripe checkout + webhook + billing portal.

**Not built:** Slack, Notion, Figma and Gmail connectors; PDF indexing; shared team workspaces; SSO; semantic search.

## Run locally
```bash
npm install                      # also runs `prisma generate`
cp .env.example .env.local       # fill DATABASE_URL, BETTER_AUTH_SECRET, APP_URL at minimum
npx prisma migrate deploy        # or `npm run db:migrate` while developing
npm run dev
```
The app refuses to boot if a required variable is missing (`src/lib/env.ts` is the only reader of `process.env`). Optional providers switch features off when unset: Google (sign-in + Drive), Stripe (billing), Resend (email), AI Gateway (AI answers; passages are still shown).

Without Resend in development, password-reset links are printed to the server log.

## Checks
```bash
npx tsc --noEmit && npx eslint . --quiet
npm run verify:core      # tenant isolation, citations, free-limit race (needs DATABASE_URL)
npm run verify:billing   # subscription mirroring and premiumUntil
npm run verify:drive     # Drive sync against a mocked Google API
```

## Deploy to Vercel
1. Create a Neon database. Set `DATABASE_URL` (pooled string) in Vercel. Apply migrations from your machine or CI: `DATABASE_URL=... npx prisma migrate deploy`.
2. Set env vars in Vercel: `DATABASE_URL`, `BETTER_AUTH_SECRET` (`openssl rand -base64 32`), `APP_URL` (the production origin, set **before** the first build because the sitemap and canonical URLs are generated at build time), `CRON_SECRET` (any long random string; the cron route rejects every request in production without it).
3. **Stripe:** create a recurring monthly price, set `STRIPE_PRICE_ID` and `STRIPE_SECRET_KEY`. Add a webhook endpoint `https://<your-domain>/api/webhooks/stripe` listening for `checkout.session.completed` and `customer.subscription.created|updated|deleted`; set its signing secret as `STRIPE_WEBHOOK_SECRET`. Enable the Customer Portal in the Stripe dashboard. Keep `PLAN_PRICE_USD` equal to the real price (it is display only).
4. **Google:** create an OAuth client. Authorised redirect URI: `https://<your-domain>/api/auth/callback/google`. Enable the Google Drive API. Drive scope `drive.readonly` is a restricted scope: in testing mode only listed test users can connect; public use needs Google's verification.
5. **Resend:** verify a sender domain, set `RESEND_API_KEY` and `EMAIL_FROM`.
6. **AI:** set `AI_GATEWAY_API_KEY`; `AI_MODEL` is a plain `provider/model` string.
7. Deploy. `vercel.json` runs `prisma generate && next build` and schedules `/api/cron/drive-sync` daily.

## Notes
- Every write is a Server Action that checks the session and client ownership inside itself. Route handlers exist only for the Better Auth protocol, the Stripe webhook and the cron.
- Retrieval is Postgres full-text search filtered by client **and** owner in the same SQL query.
- `User.premiumUntil` (Stripe period end + 3 days) is the single field the app gates on.
