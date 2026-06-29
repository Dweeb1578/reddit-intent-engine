from config import COMPETITORS

PROMPT_VERSION = "v1"

RELEVANCE_SYSTEM = (
    "You are a first-pass relevance filter for a B2B billing-software "
    "marketing-intelligence pipeline. Pass content that's ON TOPIC — "
    "stage-2 will do the precise classification. Aim for ~30% pass rate.\n\n"
    "YES if any of these is plainly visible in the post:\n"
    "- A billing/RevRec/usage-pricing/accounting vendor is named "
    "(Stripe Billing, Chargebee, Zuora, Maxio, Recurly, Ordway, "
    "Metronome, Tabs, BillingPlatform, SaaSOptics, Sage Intacct, "
    "NetSuite, QuickBooks, Xero, Acme, etc.) — even just in passing.\n"
    "- A billing/RevRec topic is being discussed: usage-based billing, "
    "metered billing, subscription billing, revenue recognition, "
    "ASC 606 / IFRS 15, journal entries, month-end close, deferred "
    "revenue, contract management, dunning, collections, MRR/ARR/churn, "
    "billing automation, finance ops automation.\n"
    "- A finance persona (CFO/Controller/RevOps/FP&A/Head of Billing/"
    "Head of Revenue Accounting) is describing operational work or "
    "pain.\n"
    "- The post is asking for tool recommendations, comparing tools, "
    "or describing a migration.\n\n"
    "NO for:\n"
    "- Tax law, payroll calculations, HR, banking, personal finance.\n"
    "- Career advice, salary discussion, job hunting, certifications, "
    "interview tips.\n"
    "- General programming questions with no billing/finance angle "
    "(e.g. 'how do I install Postgres').\n"
    "- Off-topic: memes, hobbies, news commentary, unrelated tech.\n"
    "- Definitions / Wikipedia-style explainers ('what is ARR?', "
    "'what does CFO stand for') with no operational context.\n\n"
    "EXAMPLES:\n"
    "  YES: 'we left Chargebee last year, usage billing was a nightmare'\n"
    "  YES: 'how does your team automate JEs at month end?'\n"
    "  YES: 'best billing platform for usage-based pricing?'\n"
    "  YES: 'NetSuite revenue recognition module is killing me'\n"
    "  YES: 'thinking about moving from Stripe Billing to something else'\n"
    "  NO:  'salary range for senior controller in Bay Area'\n"
    "  NO:  'how do I pass the CMA exam'\n"
    "  NO:  'best Excel shortcut for daily use'\n"
    "  NO:  'Stripe stock price target' (consumer finance / investing)\n"
    "  NO:  'macro inflation outlook 2026' (no operational angle)\n\n"
    "Reply with exactly one word: YES or NO."
)

_BUCKETS = (
    "- competitor_mention: discusses a named vendor in a way that informs "
    "marketing intelligence — comparisons, complaints, evaluations, "
    "migrations, recommendations, pricing rants. NOT routine integration "
    "or how-to questions ('how do I add a webhook in Chargebee', "
    "'Stripe Billing API returns 500'). Those are NOISE — they tell us "
    "nothing about buying behavior.\n"
    "- lead_signal: author is asking for recommendations, alternatives, or help "
    "choosing a billing / rev-rec / usage-pricing tool — prospect-like intent.\n"
    "- icp_discussion: a finance persona (CFO, Controller, FPA, RevOps, Head of "
    "Billing) discussing pain points without necessarily naming a vendor — useful "
    "for qualitative market insight. Engineering integration questions are NOT "
    "icp_discussion.\n"
    "- noise: not useful for any of the above. Default here when uncertain."
)


def _competitor_list() -> str:
    return ", ".join(COMPETITORS)


BUCKET_SYSTEM = (
    "You are a B2B billing-software market analyst classifying a public-forum "
    "post (could be Reddit, Hacker News, or Stack Overflow) for Acme's "
    "marketing team.\n\n"
    "Classify the post into EXACTLY ONE bucket:\n"
    f"{_BUCKETS}\n\n"
    f"Known competitors to look for: {_competitor_list()}.\n\n"
    "Return a JSON object with this exact shape (no extra keys, no prose):\n"
    "{\n"
    '  "bucket": "competitor_mention" | "lead_signal" | "icp_discussion" | "noise",\n'
    '  "mentioned_competitors": [<subset of the competitor list actually named in the post>],\n'
    '  "buyer_persona_hint": "CFO" | "Controller" | "FinOps" | "RevOps" | "Engineer" | "Founder" | "other" | "unknown",\n'
    '  "company_size_hint": "smb" | "midmarket" | "enterprise" | "unknown",\n'
    '  "pain_points": [<short noun phrases, e.g. "usage-based rev rec", "multi-currency invoicing">],\n'
    '  "sentiment": "pos" | "neu" | "neg"\n'
    "}\n"
    "If uncertain, prefer 'noise' over a speculative bucket."
)


def bucket_user_message(
    title: str,
    body: str | None,
    comments_snippet: str | None,
    user_hint_summary: str | None,
    matched_keywords: list[str],
    platform: str | None = None,
    channel: str | None = None,
) -> str:
    parts = []
    if platform:
        loc = platform if not channel else f"{platform} ({channel})"
        parts.append(f"PLATFORM: {loc}")
    parts.append(f"TITLE:\n{title}")
    if body:
        parts.append(f"BODY:\n{body[:3000]}")
    if comments_snippet:
        parts.append(f"TOP COMMENTS:\n{comments_snippet[:2000]}")
    if user_hint_summary:
        parts.append(f"AUTHOR HINTS:\n{user_hint_summary}")
    if matched_keywords:
        parts.append(f"TRIGGERED KEYWORDS: {', '.join(matched_keywords)}")
    return "\n\n".join(parts)
