# 5. The review loop: how the agent improves the strategy

The pipeline only gets better if every format decision traces back to the channel's own numbers. The agent runs this review at least once a day, and always before changing the playbook.

## 1. Pull the numbers

Run `studio/list_views.js` (Playwright MCP, `browser_run_code` by filename). It returns every Short with its date, views, comments and likes.

For any Short that stands out (up or down), open **Studio → that video → Analytics** and record:
- **Traffic source share:** Shorts feed vs search vs channel pages. A Short the feed pushes shows 90%+ Shorts feed.
- **Viewed vs swiped away** ("stayed to watch"). Under 50% means the opening is broken. Commonly cited targets are 70%+.
- **Average view duration** vs length.
- **Views in the last 60 minutes:** is it still climbing?

## 2. Compare like with like

Ask what the winners have in common that the losers lack. Compare Shorts:
- **posted the same day**, which removes channel-wide reach changes,
- **of the same beat by different streamers** (e.g. the same gun scene: Kai 4,705 vs Speed 4),
- **with the same format and a different opening** (e.g. danger opening vs calm opening).

## 3. Write it down

Add a dated section to [strategy/STRATEGY.md](../strategy/STRATEGY.md) with:
- the raw numbers (views, feed share, stayed-to-watch) for the top and bottom Shorts,
- what the winners did differently, in concrete terms ("frame 0 shows the gun aimed + the streamer's scared face", not "better hook"),
- the hypothesis as a rule,
- **the test**: which next Shorts apply the rule, and when they'll be compared ("K07 at the same age as K04").

## 4. Only then change the playbook

Update [strategy/PLAYBOOK.md](../strategy/PLAYBOOK.md) when:
- a rule has held for at least two Shorts, or
- a rule has clearly failed. Then **say so and replace it**; don't keep a rule because it was written down.

Real example of a rule failing: on 21 Nov "danger in frame 0" was the rule after one hit. Three days later the next two danger-open Shorts got 59 and 16 views, while the top two story Shorts were both **choices the streamer froze on**. The playbook was corrected to that.

## Guard against fooling yourself

- **One hit is an anecdote.** 1 of 30 Shorts made 78% of the views. The Shorts feed is partly a lottery, so keep volume up while testing.
- **Paid promotion pollutes the data.** Exclude promoted Shorts from organic comparisons.
- **Small numbers:** below a few hundred views, differences of 10–20 views mean nothing.
- **Don't change two things at once** if you want to know which one mattered.
- **Not posting is the worst result:** the feed can only test what gets uploaded. Three idle days cost more than any format mistake.

## What to check besides views

- Subscribers gained per Short (Analytics → Subscribers).
- Comment questions you can answer before posting the next Short (cheap engagement).
- Campaign dashboards: submitted clips, approved views, payouts.
- Trends: `pipeline/trend_scout.py` writes this week's top GTA 6 Shorts plus YouTube autocomplete to `research/TOPICS.md`, so topics follow real demand.
