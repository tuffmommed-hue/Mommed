# PLAN — "DeckDrop": off-plan project decks for UAE brokers

Status: **draft, waiting for approval.** Nothing gets built until this is signed off.

---

## 0. Partner verdict before the plan

1. **The brief's wedge choice: one vertical, end to end.** Off-plan real estate brokers in the UAE (selling to UAE + India buyers). It's the only wedge where you have an unfair edge: you are the customer, you have the brochures, you have the WhatsApp leads, and you know what a buyer needs to see.
2. **Biggest risk is you, not the code.** Every hour on SaaS is an hour not closing Yas Island units. So the rule is: **build it for BHP first, sell it second.** If tracked decks don't cut your own ghosted chats within 30 days, kill it. No other broker will pay for something that didn't work for you.
3. **$49/mo is 2–5x Gamma's price.** It only works because Gamma can't do two things: (a) turn a developer PDF into a payment-plan-correct, mobile deck in 60 seconds, and (b) tell you *which lead opened it and for how long*. If those two don't land, the price doesn't either.
4. **Brief bug:** section 10 (SEO keywords) is missing. I've proposed keywords in Phase 5; replace them with real search data before writing pages.

---

## 1. Product

**One promise:** "Send a project deck on WhatsApp. Know who opened it."

**Core object — `Deck`:** a mobile-first, link-shared presentation of ONE off-plan or ready project: hero, location, unit types + sizes, starting price (AED with INR toggle), payment plan (e.g. 60/40, post-handover), handover date, amenities, broker contact card with a WhatsApp CTA.

**The loop the wedge wins on:**
1. Upload developer brochure PDF (or paste project details).
2. AI pulls it into a structured deck (editable, every field checked by the broker).
3. Broker gets a per-lead link (`/d/[slug]?l=[leadCode]`) and sends it on WhatsApp.
4. Lead opens it — no login, fast on 4G.
5. Broker sees: opened / not opened, time spent, which section (payment plan = hot), and a "Message on WhatsApp" tap.
6. Broker follows up hot leads first.

**What we are NOT building at launch:** general presentations, websites, teams, templates marketplace, custom domains, CRM, PDF export, translations, multiple themes.

---

## 2. Architecture (non-negotiable, as briefed)

- Next.js latest stable, App Router, RSC by default, **Server Actions for every write**. Route handlers only: `/api/webhooks/stripe`, `/api/cron/*`, `/api/auth/[...all]` (Better Auth mount), and `/api/track` (see note).
- TypeScript strict, `src/` layout, `@/*` alias.
- Tailwind v4 CSS-first, tokens in `src/app/globals.css` via `@theme`. No tailwind.config, no shadcn.
- Prisma 7, `prisma-client` generator → `src/generated/prisma`, Neon via `@prisma/adapter-neon`, singleton in `src/lib/db.ts`, `prisma migrate` only.
- Better Auth: email+password + Google; models scaffolded with Better Auth CLI; session read server-side.
- Stripe Checkout + one webhook `/api/webhooks/stripe`, raw-body signature verification.
- Resend for verify-email, reset-password, and "your lead just opened the deck" alerts.
- `src/lib/env.ts` zod env, fails fast; capability flags: `hasStripe`, `hasResend`, `hasGoogle`, `hasAI`, `hasBlob`.
- Vercel: `vercel.json` buildCommand `prisma generate && next build`, `postinstall: prisma generate`, crons → `/api/cron/*` with `CRON_SECRET` bearer, fails closed in prod.
- AI (genuinely needed for PDF → deck): Vercel AI SDK via AI Gateway, `generateObject` with a zod `DeckContent` schema, plain model string from env (e.g. `anthropic/claude-sonnet-5-5`).
- File storage for brochure PDFs and images: Vercel Blob (`hasBlob` flag; without it, paste-text mode only).

**Note — `/api/track`:** deck views come from anonymous leads via `navigator.sendBeacon` on page hide. That's a write from a non-user, fired on unload, which Server Actions can't reliably do. I'm flagging this as the one route-handler exception. It's rate-limited, validates slug + leadCode, and writes only `DeckView`. If you want strict compliance, the fallback is a Server Action on a 15s interval (loses the final dwell time). **Your call.**

---

## 3. Data model (Better Auth's 4 + 4 app models = within limit)

Tenancy: **direct user ownership.** No workspaces at launch — solo brokers are the buyer.

```
User (Better Auth) + fields:
  premiumUntil  DateTime?
  stripeCustomerId String? @unique
  brokerName, phone (WhatsApp, E.164), agency, reraBrn String?

Deck
  id, userId → User, slug @unique
  title, status (DRAFT | LIVE | ARCHIVED)
  content Json        // zod-validated DeckContent: project, developer, location,
                      // units[], priceFromAED, paymentPlan[], handover, amenities[], images[]
  sourcePdfUrl String?
  createdAt, updatedAt

DeckView
  id, deckId → Deck, leadCode String   // short code per recipient, e.g. "ravi-mumbai"
  leadLabel String?
  firstSeenAt, lastSeenAt, totalSeconds Int, openCount Int
  maxSection String?                   // furthest section reached
  waClicked Boolean
  @@unique([deckId, leadCode])

UsageMeter
  userId, period ("2026-12"), aiGenerations Int, decksCreated Int
  @@unique([userId, period])

Subscription          // Stripe mirror
  id (stripe sub id), userId, status, priceId,
  currentPeriodEnd, cancelAtPeriodEnd, updatedAt
```

`premiumUntil = currentPeriodEnd + 3 days grace`. The whole app checks one helper: `isPremium(user)`.

---

## 4. Free vs premium

| | Free | Premium ($49/mo) |
|---|---|---|
| Viewing a deck (leads) | Always free, no login | — |
| Decks | 1 live deck, "Made with DeckDrop" footer | Unlimited, no footer |
| AI brochure import | 1 lifetime | 40 / month (UsageMeter) |
| Per-lead tracking links | ✗ (one public link only) | ✓ |
| Opened/dwell/section analytics | ✗ | ✓ |
| "Lead opened" email alerts | ✗ | ✓ |

Tracking is the instrument → it's what's gated. The deck itself is the top of funnel: every lead who opens a free deck sees the footer.

**Price check before marrying $49:** ask 10 broker contacts "would you pay AED 179/month for this?" after showing them a live deck with your own tracking data. Fewer than 3 yeses = rethink price or product.

---

## 5. Pages

| Route | What |
|---|---|
| `/` | Landing: one promise, one CTA "Make your first deck free", real screenshot of a live deck. No testimonials or user counts until real. |
| `/sign-up`, `/sign-in`, `/forgot-password`, `/reset-password` | Better Auth |
| `/onboarding` | 1 screen: name, WhatsApp number, agency → straight to `/decks/new`. Target: deck live in < 2 minutes. |
| `/decks/new` | Upload PDF or paste text → AI extract → lands in editor |
| `/decks/[id]` | Editor (form fields per section + live mobile preview), "Go live", create lead links |
| `/decks/[id]/leads` | Per-lead table: opened?, time, furthest section, WA clicked. Sorted hot-first. |
| `/dashboard` | Your decks + **one number: "Leads who opened this week"** |
| `/d/[slug]` | Public deck. Static-fast, no client fetching, tracking beacon only. |
| `/premium` | Single plan, Checkout button, or "Manage billing" → Stripe portal |
| `/premium/success` | Eager sync of checkout session, then redirect |
| SEO pages | Phase 5 |

---

## 6. Build phases (each ends with the verify gate)

**Verify gate (every phase):** `npx tsc --noEmit && npx eslint . --quiet` clean + manual run through the core loop. Not done until both pass.

### Phase 1 — Scaffold
- Move existing `index.html` + `templates/` to `legacy/` (or delete — see question below).
- `create-next-app` latest, TS strict, src/, `@/*`, Tailwind v4.
- `globals.css` dark tokens via `@theme`; fonts: display serif (Instrument Serif), sans (Inter Tight), mono (JetBrains Mono, tabular-nums).
- `src/lib/env.ts` with zod + capability flags; boot crashes on missing `DATABASE_URL` / `BETTER_AUTH_SECRET`.
- Prisma 7 + Neon adapter, `src/lib/db.ts`, first migration.
- `vercel.json` + postinstall.

### Phase 2 — Auth
- Better Auth CLI scaffold, email+password, verify + reset via Resend (console log when `!hasResend`).
- Google OAuth behind `hasGoogle`.
- `getSession()` server helper; `(app)` route group layout redirects unauthenticated users.

### Phase 3 — Core loop, ugly
- `DeckContent` zod schema (single source of truth for AI output, editor, renderer).
- Paste-text → AI `generateObject` → Deck draft. Then PDF upload (Blob) → text extraction → same path.
- Editor: plain forms per section, Server Action `saveDeck` with auth + ownership check inside.
- Public `/d/[slug]` renderer, mobile-first.
- Lead links + `DeckView` tracking + `/decks/[id]/leads`.
- **Exit test:** you sign up, import a real Yas Island brochure, send yourself a lead link on WhatsApp, open it on your phone, see the view appear. If that doesn't work end to end, nothing else starts.

### Phase 4 — Billing
- `createCheckout` Server Action (reuse/create customer, `userId` in subscription metadata).
- `/api/webhooks/stripe`: raw body, verify signature, handle `checkout.session.completed`, `customer.subscription.created|updated|deleted` → upsert `Subscription`, set `premiumUntil`.
- `/premium/success` eager sync.
- `createPortalSession` Server Action.
- Gate: lead links, analytics, extra decks, AI quota — all checked inside the Server Actions, not just hidden buttons.
- Cron `/api/cron/usage-reset` not needed (period key handles it); cron `/api/cron/digest`: daily email "3 leads opened yesterday".

### Phase 5 — Landing + SEO
- Landing page.
- Proposed beachhead pages (verify with real keyword data first — the brief's list was missing):
  - `/real-estate-presentation-maker`
  - `/off-plan-project-presentation`
  - `/whatsapp-property-brochure`
  - `/payment-plan-presentation-dubai`
  - `/gamma-alternative-for-real-estate`
- Metadata, OG images, sitemap, robots.

### Phase 6 — Polish + deploy
- Empty states with instructions ("No leads yet. Copy a lead link and send it on WhatsApp — opens show up here within seconds.").
- Loading states (`loading.tsx`), focus-visible, disabled, `motion-safe:` only.
- Hand-rolled SVG dwell-time bars on the leads page.
- Deploy to Vercel, Stripe live keys, smoke test the loop on production.

---

## 7. Guardrails
- No fake testimonials, user counts, or revenue claims.
- Secrets only via `env.ts`.
- Every write = Server Action with auth + ownership check inside.
- Phase 3 ships before anything in 4–6 is touched.
- Lead privacy: we store a broker-chosen label and view stats only, no lead PII scraping.

---

## 8. Open decisions for you
1. Existing `index.html` + `templates/` (Kinetic motion gallery): **archive to `legacy/` or delete?** My recommendation: archive — it costs nothing.
2. `/api/track` beacon exception: approve, or force Server-Action polling?
3. Product name "DeckDrop" is a placeholder.
