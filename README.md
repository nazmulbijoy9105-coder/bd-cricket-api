# Bangladesh Cricket Stats API 🇧🇩

**Private API for Bangladesh national cricket team statistics.**
Tests, ODIs, T20Is — from debut (2000) to present (2026+).
Auto-updated nightly. All access gated — API key required.

---

## What this covers

| Format | From | Matches | Auto-update |
|---|---|---|---|
| Test | 2000 | 144+ | Nightly cron |
| ODI | 2006 | 420+ | Nightly cron |
| T20I | 2007 | 164+ | Nightly cron |

Player stats: Shakib, Tamim, Mushfiqur, Mahmudullah, Mashrafe, Mustafizur, Taskin, Mehidy, Liton, Shanto + 10 more.

---

## Access model (private, gated)

Nothing is public. Every endpoint requires an approved API key.

```
1. POST /apply           → submit application (name, company, use case)
2. Admin reviews         → approved or rejected within 48 hours
3. POST /payment/subscribe → pay via Bcash or Nagad
4. API key issued        → use as Bearer token
```

### Plans

| Plan | Price | Calls/day | Endpoints |
|---|---|---|---|
| Starter | ৳2,000/month | 10,000 | Players, matches, records, H2H |
| Pro | ৳8,000/month | 100,000 | + Rankings history, venue stats |
| Enterprise | ৳50,000+/month | Unlimited | + AI predictions, raw export |
| Trial | Free 14 days | 1,000 | Starter endpoints only |

---

## Quick start (local)

```bash
git clone https://github.com/YOUR_USERNAME/bd-cricket-api
cd bd-cricket-api
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python -m database.migrate
uvicorn api.main:app --reload
```

Open: **http://localhost:8000/docs**

---

## Structure

```
bd-cricket-api/
├── api/
│   ├── main.py                  # FastAPI app, all routers
│   ├── auth.py                  # bcrypt + JWT + API key
│   ├── database.py              # SQLite helpers
│   ├── dependencies.py          # 4-tier access control
│   ├── payment.py               # Bcash + Nagad
│   ├── admin.py                 # Admin management
│   ├── applications.py          # API key application workflow
│   └── endpoints/
│       └── national.py          # All BD cricket endpoints
├── database/
│   ├── bd_schema.sql            # 17-table schema
│   └── migrate.py               # Init + seed all players
├── scraper/
│   ├── scrape_national.py       # Main scraper (all formats)
│   └── utils.py
├── ai/
│   └── bd_predictions.py        # Match prediction engine
├── render.yaml                  # Deploy + nightly cron
└── requirements.txt
```

---

## Database schema (17 tables)

| Table | Purpose |
|---|---|
| `users` | API clients with plan, approval status, rate limits |
| `formats` | TEST, ODI, T20I, FC, LA, T20 |
| `countries` | All 20 opponents |
| `venues` | 16 grounds (7 Bangladesh + 9 overseas) |
| `players` | 20 Bangladesh players — full stats in all 3 formats |
| `matches` | All matches with full numeric scorecards |
| `performances` | Per-match per-innings numeric stats |
| `series` | Series records with win/loss summary |
| `team_format_stats` | Pre-computed aggregate stats by format |
| `records` | Top numeric achievements (19 records seeded) |
| `head_to_head` | Win/loss vs every opponent — auto-updated trigger |
| `rankings_history` | ICC ranking points over time |
| `tournament_results` | WC, Asia Cup — all tournament results |
| `match_predictions` | AI predictions (Enterprise) |
| `subscriptions` | Bcash/Nagad payment tracking |
| `api_applications` | Approval workflow |
| `api_request_log` | Full audit trail |

5 views: batting leaders (Test/ODI/T20I), bowling leaders, win/loss by opponent.
2 triggers: auto-milestone flags on performance insert, auto-update H2H after match.

---

## Key endpoints

### Starter
```
GET /bd/overview                              # all-time summary
GET /bd/stats/{TEST|ODI|T20I}                 # format stats
GET /bd/players                               # all players
GET /bd/players/{id}                          # full career stats
GET /bd/players/{id}/performances             # per-match stats
GET /bd/players/{id}/vs/{OPPONENT}            # stats vs one country
GET /bd/matches?format=ODI&vs=IND&year=2023   # match results
GET /bd/matches/{id}                          # full scorecard
GET /bd/records?format=ODI                    # top records
GET /bd/leaderboard/batting?format=ODI        # career leaders
GET /bd/leaderboard/bowling?format=TEST       # wicket leaders
GET /bd/h2h?vs=IND&format=TEST               # head-to-head
GET /bd/tournaments                           # WC/Asia Cup results
```

### Pro (+ above)
```
GET /bd/rankings?format=ODI&type=batting      # ICC rankings history
GET /bd/venue-stats/{venue_id}                # venue numeric stats
```

### Enterprise (+ above)
```
GET /bd/predictions/{match_id}                # AI win prediction
```

---

## Auto-update

`render.yaml` includes a nightly cron job at 2am:

```bash
# Runs automatically every night
python -m scraper.scrape_national --format TEST --latest
python -m scraper.scrape_national --format ODI  --latest
python -m scraper.scrape_national --format T20I --latest
# + player stats update for all 3 formats
```

When a new BPL or BCB series is announced, add the ESPNcricinfo series ID to `SERIES_REGISTRY` in `scraper/scrape_national.py` and it tracks automatically.

---

## Load full history

```bash
# One-time: load all matches since 2000
python -m scraper.scrape_national --format TEST --all
python -m scraper.scrape_national --format ODI  --all
python -m scraper.scrape_national --format T20I --all

# Update all player career stats
python -m scraper.scrape_national --format TEST --players
python -m scraper.scrape_national --format ODI  --players
python -m scraper.scrape_national --format T20I --players
```

---

## Deploy to Render

```bash
git init && git add . && git commit -m "BD Cricket API v1.0"
gh repo create bd-cricket-api --public --push
# Render reads render.yaml → deploys API + sets up nightly cron
```

---

## Default credentials (CHANGE AFTER DEPLOY)

| Username | Password | Plan |
|---|---|---|
| superadmin | admin123 | Enterprise (unlimited) |
| api_admin | admin456 | Pro |
| demo_user | demo123 | Trial |

---

## Related products

→ BPL Stats API — `github.com/YOUR_USERNAME/bpl-cricket-api`
→ BijoyFantasyCricketBD — `github.com/YOUR_USERNAME/bijoy-fantasy-cricket`

---

## Contact

admin@bdcricapi.com | Apply for access: `POST /apply`

---

*MIT License · Numeric stats only · Governance compliant · BCB data is factual — not copyrightable*
