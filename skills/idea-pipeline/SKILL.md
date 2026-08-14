---
name: idea-pipeline
description: Three-stage pipeline for finding App Store ideas for the US market with Facebook traffic. Runs from an autonomous scan of sources to a mini-spec ready to hand to development.
---

# App publishing pipeline

Runs a three-stage funnel for finding App Store ideas (US market, Facebook ads
traffic) with two approval gates.

## Session start

1. Read the project context; it must contain `market-intelligence.md` with the
   history of markets already assessed.
2. Ask the user: "Any markets or ideas you want added to the scan? Or do we
   start the autonomous search right away?"
3. Record the user's ideas (if any) and move to Stage 1.

---

## Stage 1: market shortlist → Gate A

### What to scan (web search):

- **Reddit**: r/entrepreneur, r/SideProject, r/apps, r/productivity — search for
  "I wish there was an app", "why is there no app for", complaints about
  existing solutions
- **ProductHunt**: apps with high upvotes but weak App Store ratings — demand
  exists, the product is bad
- **App Store top charts**: Health, Finance, Productivity, Business — what is on
  top and at what price
- **Google Trends (US)**: growing queries in everyday-task categories
- **Hacker News**: "Ask HN: what do you use for X" threads, pain point discussions

### Exclusions:

- Markets already marked 🔴 in `market-intelligence.md`
- Markets where the user already has a product in the portfolio

### Green-market criteria (apply to every candidate):

- 🟢 Frequency: the task comes up at least weekly
- 🟢 Price: users already pay $20–50 in the category
- 🟢 Competition: demand > supply, the market is not saturated
- 🟢 Trend: Google Trends and the App Store both show growth

### Stage 1 output:

A table of 5–8 candidates:

| Market | Frequency | Price | Competition | Trend | Verdict |
|--------|-----------|-------|-------------|-------|---------|
| ...    | 🟢/🟡/🔴 | 🟢/🟡/🔴 | 🟢/🟡/🔴 | 🟢/🟡/🔴 | 🟢/🟡/🔴 |

Below the table, one line of reasoning for every 🔴.

### Gate A:

Ask: "Which markets go to deep research? Give me numbers or names."
Wait for the user's answer before moving to Stage 2.

---

## Stage 2: idea cards → Gate B

Make a separate card for every approved market. Use web search for each block.

### Card structure:

~~~
=== [MARKET NAME] ===

SEGMENT:
Who specifically pays, what hurts, how often it comes up.

COMPETITORS (top 3 in the App Store):
- [Name]: rating X.X/5, $X/mo, main complaint in reviews
- [Name]: ...
- [Name]: ...

COMPETITOR PROBLEMS (from App Store reviews and Reddit):
- ...
- ...

DEMAND SIGNAL:
- Google Trends (US): [growing / flat / declining]
- Key queries: [examples]
- Facebook Ads Library: [yes/no — active ads in the category]

PRICE:
- Current prices in the category: $X–$Y/mo
- Fits a $20–50 annual price: yes/no

APPLE 4.3 RISK (design spam):
- Rejection precedents in the category: [search Reddit, forums.developer.apple.com]
- How the top apps differentiate: [UX mechanic, segment, positioning]
- Safe angle for our product: [a specific one]

VERDICT: 🟢/🟡/🔴
Reason: [one sentence]
~~~

### Gate B:

Show every card, then ask: "Which ideas go to a mini-spec?"

**HARD RULE:** an idea with 🔴 on "APPLE 4.3 RISK" does not pass without:
1. The user saying explicitly "I'll take the risk"
2. A concrete differentiation plan, written down now

---

## Stage 3: mini-spec

Fill in the template for every selected idea:

~~~
=== MINI-SPEC: [WORKING NAME] ===

PRODUCT:
Segment: [who]
Pain: [what hurts, how often]
User outcome: [what they get after using it]

DONOR COMPETITOR: [a specific app — the base we build on]

WHAT WE COPY:
- [key mechanic 1]
- [key mechanic 2]
- [key mechanic 3]

HOW WE COMPETE:
- Better at: [what specifically]
- Simpler: [what we drop / who we narrow to]
- Cheaper: [if applicable]

DIFFERENTIATION FROM APPLE 4.3:
- UX mechanic: [what our product does differently at the interaction level]
- Positioning: [how a reviewer sees a standalone product, not a clone]
- Segment defense: [which audience it targets that the donor does not]

MONETIZATION:
- Model: [subscription / one-time / freemium]
- Price: [$X/mo or $X/yr]
- Trial: [X days / none]

FIRST OFFER (for Facebook ads):
[One sentence — what we promise the user in the ad]

RISKS:
1. [Main risk]
2. [Second risk]
~~~

---

## End of session

After all stages, remind the user:

"Update `market-intelligence.md` in the Claude Project:
1. Add the assessed markets to the table with the decision and the reason
2. Move the selected ideas to 'Active idea pipeline'
3. Record this session's insights under 'Patterns and insights'"
