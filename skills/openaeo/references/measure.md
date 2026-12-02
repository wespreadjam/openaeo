# Measuring business impact

Visibility without signups is a chart, not a channel. Set up these, roughly in order of effort.

## 1. AI referral traffic

Visits that come from AI assistants carry a referrer from their sites. Track these domains: `chatgpt.com`, `chat.openai.com`, `perplexity.ai`, `gemini.google.com`, `copilot.microsoft.com`, `claude.ai`.

- **GA4:** Admin → Data display → Channel groups → create a new channel group, add a channel "AI assistants" with the condition "Source matches regex" `chatgpt\.com|chat\.openai\.com|perplexity\.ai|gemini\.google\.com|copilot\.microsoft\.com|claude\.ai`, and move it above "Referral". Reports then show AI visits separately.
- **PostHog:** filter or break down `$referring_domain` by the same list, save it as an insight, and add it to a dashboard.
- **Plausible, Fathom, Vercel Analytics:** filter the referrer or source by the same domains.

Ask the user which tool they use, and give the exact steps for that one. If you can't check the current menus in their tool, say the menu names may have moved.

ChatGPT also tags many of the links it shows: `utm_source=chatgpt.com` or `utm_source=openai`, depending on where in the answer the link appears (cited sources often carry `utm_source=openai`). Count visits with either value as AI traffic too: in GA4 add "Session source matches regex `chatgpt\.com|openai`" to the same channel, and in PostHog break down by `utm_source`. A visit can carry the tag with no referrer, or the referrer with no tag.

Note for the user: many AI visits arrive with no referrer and no tag (copied links, app traffic), so this undercounts. Google AI Mode and AI Overview clicks arrive as ordinary Google organic search, so analytics can't tell them apart from a normal search click. Search Console can: see the next section.

## Google AI Overviews and AI Mode in Search Console

Search Console reports Google's AI features separately. Clicks and CTR were added on 1 December 2026, with earlier months filled in, and query groups are rolling out gradually. If the user has access to the site's property:

- **Generative AI performance report (Search):** clicks, impressions and CTR from AI Overviews and AI Mode, by page, country, device and date. The two features are counted together. The report may not appear for a property with few AI impressions.
- **Insights report, "Queries leading to your site", Generative AI features card:** similar queries grouped into topics (top, trending up, trending down), with impression share: the percentage of AI responses for that group that linked to the site, shown as a range (0–20% up to 80–100%). Share only shows for groups with more than 100 impressions, and single queries are never shown.

As of December 2026 these are in the Search Console UI only; the API docs don't list them. If the user can't find a report, it may not have reached their property yet: say so, and don't estimate the numbers.

You can't open Search Console yourself. Ask the user to export the Generative AI performance report and to copy the query groups from the Insights report. Save both in `aeo/search-console.md` with the property and the exact start and end date of each number, as the baseline for the rerun. If a report isn't there yet, write "not available on <date>" in place of numbers, so a later export isn't read as growth from zero. AI clicks are already inside the main Performance report's organic totals, so never add the two together. These numbers come from the user's export, not from a check you ran: label them "from Search Console" in the Measurement section (see "Write it down" below), keep them out of the verdict and the scoreboard, and report impression share as the range Google shows, never as a single figure.

On the rerun, ask for a new export of the same property over a window of the same length, and save it as `aeo/search-console-<date>.md` (the baseline file isn't touched). In the rerun report, compare it with `aeo/search-console.md`: AI clicks, impressions and CTR, and any change in a query group's impression-share range, labelled "from Search Console". Like branded search, a change in AI clicks is supporting evidence, not proof that a fix worked: seasonality and Google's own changes move it too.

Query groups also check the prompt set. A group the site gets impressions for, with no matching prompt in `aeo/prompts.md`, may be a question buyers ask that this audit didn't. Check each one against `references/prompts.md` like any other candidate, and list the ones that qualify in `aeo/search-console.md`. Leave `aeo/prompts.md` as it is, so the rerun still compares. After the like-for-like rerun, add them with new ids as a new cohort (`knowledge/method/tracking-over-time.md`).

Source: https://developers.google.com/search/blog/2026/12/search-generative-ai-insights

## AI crawler hits in server logs

Referrals show people; server logs show the AI engines fetching pages, which comes first. If the user can export access logs (or use Vercel, Netlify or Cloudflare log views), count hits by bot and page:

```bash
grep -Eio "OAI-SearchBot|ChatGPT-User|GPTBot|PerplexityBot|Perplexity-User|Claude-SearchBot|Claude-User|ClaudeBot|bingbot|Googlebot|DuckAssistBot|MistralAI-User" access.log | sort | uniq -c | sort -rn
grep -Ei "ChatGPT-User|Perplexity-User|Claude-User|MistralAI-User" access.log | awk '{print $7}' | sort | uniq -c | sort -rn | head -30
```

The first counts hits per bot. The second lists the pages that user-triggered fetchers (a person asked an AI something and it opened your page) read most: these are the pages AI is answering from right now. User agents can be faked; for a firm number, check the IP against each vendor's published ranges. Record the last 30 days as a baseline with the rest.

## 2. "How did you hear about us"

Add "ChatGPT / AI assistant" as an option to the signup, demo or onboarding form's "how did you hear about us" field, plus a free-text box. Self-reported source catches the visits the referrer misses.

## 3. Signups and demos from AI

Tie the AI referral channel to the conversion event they already track (signup, demo booked, trial started). In GA4, mark that event as a key event and compare it by channel. In PostHog, build a funnel from `$pageview` with an AI referring domain to the signup event.

## 4. The softer signals

Branded search impressions in Google Search Console, and direct traffic. Both tend to rise when AI names a brand more often, but both have other causes too. Use them as supporting evidence, never as proof on their own.

## Write it down

Add a "Measurement" section to `aeo/report.md`, just before "Limits": what's tracked now, where, and the baseline numbers for the last 30 days (for Search Console, the exact dates of the export), so the rerun can compare.
