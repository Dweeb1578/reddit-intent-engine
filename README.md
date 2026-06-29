# Reddit Intent Engine

A buyer-intent monitor for B2B SaaS. It watches public discussion across Reddit,
Hacker News, and Stack Overflow for people researching billing / revenue tools,
classifies each hit with an LLM, and posts the high-signal ones to Slack so a
go-to-market team can read them in one place.

The pipeline does four things and stops:

```
discover  ->  filter  ->  classify  ->  alert
```

It never writes anything back to any platform — output is read-only Slack alerts.

## How it works

**Discover.** Five independent sources are merged by post ID, with higher-signal
sources taking priority when per-run budgets bite (`config.py: SOURCE_PRIORITY`):

| Source | What it pulls |
|---|---|
| Reddit RSS (subs + search) | New posts in target subreddits matching competitor / intent terms |
| Reddit comment RSS | In-thread mentions, keyword pre-filtered, ICP subs only |
| Hacker News (Algolia) | Recent HN stories/comments matching high-precision terms |
| Stack Overflow (Stack Exchange API) | Tag-restricted questions about billing tooling |
| Google-indexed Reddit (serper.dev) | SERP snippets with exact-match buyer language |

**Filter (stage 1).** A cheap LLM relevance gate (`classify/relevance.py`) drops
the obvious noise with a single YES/NO call before spending budget on the
expensive model.

**Classify (stage 2).** A larger model sorts each survivor into a bucket and
extracts structured fields (`models.py: Classification`):

- `bucket` — `competitor_mention` · `lead_signal` · `icp_discussion` · `noise`
- mentioned competitors, buyer-persona hint, company-size hint, pain points,
  sentiment.

**Alert.** Non-noise hits are formatted and posted to a Slack webhook
(`outputs/slack.py`), with a daily digest and a health summary. Dedupe state,
classifications, and the alert log live in Supabase so the same post is never
alerted twice.

Both LLM stages run under per-run call budgets and a token-quota tracker
(`classify/groq_quota.py`) so a single cron tick stays within free-tier limits.

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env   # fill in GROQ_API_KEY, SUPABASE_URL/KEY, optional SERPER + Slack
python -m pytest       # 51 tests, no network required
python main.py --dry-run   # discover + filter, write nothing
python main.py             # full run: classify + alert
python main.py --probe-quota  # just report LLM token headroom
```

Create the Supabase tables from `supabase_schema.sql` in the SQL editor.

## Configuration

`config.py` holds the entire targeting surface — subreddits, competitor names,
intent phrases, ICP pain phrases, and the per-run budget caps. Edit those lists
to point the engine at a different market; the canonical competitor name
`Acme` is a placeholder for your own product.

## Tech

Python · Groq (Llama) for two-stage classification · Supabase (REST) for state ·
feedparser / Stack Exchange / HN Algolia / serper.dev for discovery · Slack
incoming webhooks for output. No contact lists, databases, or secrets are
committed — bring your own via `.env`.
