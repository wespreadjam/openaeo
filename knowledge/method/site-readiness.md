# Site readiness

Before content can win answers, engines have to be able to reach, read and correctly describe the site. These checks are cheap and the failures are common.

## Robots, per host

Read `robots.txt` on **every host** that matters: `www`, the apex domain, `docs.`, `blog.`, `help.`, any subdomain the answers cite. They often differ.

The user agents to check:

| Agent                                    | What it does                           | If blocked                                 |
| ---------------------------------------- | -------------------------------------- | ------------------------------------------ |
| OAI-SearchBot                            | Crawls for ChatGPT Search              | Excludes pages from search answers. Navigational links can still appear. |
| ChatGPT-User                             | Fetches pages at a user's request in ChatGPT or a Custom GPT | Robots.txt rules may not apply. OAI-SearchBot controls Search eligibility. |
| GPTBot                                   | Crawls for OpenAI model training       | Opts out of training. Search eligibility is independent. |
| PerplexityBot, Perplexity-User           | Perplexity index and live fetch        | Perplexity can't cite it                   |
| Claude-SearchBot, Claude-User, ClaudeBot | Claude search, live fetch, training    | the first two affect answers               |
| Googlebot                                | Crawls for Google Search               | Googlebot cannot crawl the disallowed paths. |
| Google-Extended                          | Gemini training and grounding          | see below                                  |
| Bingbot                                  | Bing index, which Copilot answers from | Copilot can't cite it                      |
| Applebot-Extended                        | Apple training                         | a choice                                   |

### Google-Extended can hide a host from Gemini

`Google-Extended` controls training and grounding in certain Google generative products, including grounding in Gemini apps and Vertex AI. Blocking it has no effect on Google Search inclusion or ranking. [Google-Extended documentation](https://developers.google.com/crawling/docs/google-extended)

In one audit of about 760 answers, the marketing site disallowed Google-Extended and the docs subdomain did not. Gemini cited the docs 7 times and the marketing site 0 times. Every other engine cited the marketing site (ChatGPT 40 times, Perplexity 13, Claude 7). That's one audit, so treat it as a strong pattern, not proof. But before explaining a Gemini zero with content, tabulate cited hosts by engine and read robots per host.

## CDN and firewall

`robots.txt` can allow a crawler while the CDN blocks it. Fetch the key pages with a browser user agent and with each AI crawler's user agent, and compare status codes and whether the body is a challenge page ("just a moment", captcha). A 403, 429 or challenge for crawlers only points at bot settings in the CDN.

Two cautions from doing this many times:

- **Your test is not the crawler.** Real crawlers come from published IP ranges that bot management often allowlists. A user agent string from your laptop can be blocked when the real crawler is not. Report it as "verify in your bot management that verified AI crawlers get this page", not as a proven block.
- **Counter-evidence wins.** If answers on several engines already cite pages on that host, engines can reach it. Don't put a crawler fix at the top of the plan.

## Is the content in the HTML?

Most AI crawlers don't run JavaScript. Fetch the raw HTML (`curl -s <url>`) and check that the product copy, prices and plan limits are in it as text. A page that renders only in the browser is empty to them. Fix with server-side rendering or static generation for marketing, pricing and docs pages.

Prices inside images, sliders or JS-only widgets can't be quoted, so engines quote old prices from third-party pages instead.

## Find the pages the sitemap forgets

- **Single-page apps**: the router table in the main JavaScript bundle (search it for `path:"/`) lists pages the sitemap leaves out. In one audit that was 9 of the site's most distinctive pages.
- **Cited subdomains**: list every host of yours that answers cite. In one audit, a learning-center subdomain that appeared in no sitemap was cited on every answer about one feature. Make sure it's crawlable, canonical and linked from the main site.
- **Dead URLs still cited**: take every cited URL on your domains and check its status. Engines keep citing retired blog posts. Redirect each 404 to the closest live page.

## Site identity

The homepage title, meta description, Organization and SoftwareApplication (or Product) structured data, the pricing page's meta, and `llms.txt` are where engines learn what you are. In our own audit, one engine quoted the homepage meta description word for word, and it still described an older positioning. If these say one thing and the product says another, fix these first; they're small edits with wide reach.

Check that third-party profiles (review sites, directories, the package registry for devtools, GitHub, LinkedIn) give the same one-line description. Different descriptions make engines blend you with another company or describe you vaguely.

## Duplicates

- Locale copies of a page need `hreflang` plus a canonical.
- `.md` or other non-HTML copies of pages (common with docs tooling) need an HTTP `Link: <...>; rel="canonical"` header.
- The same own page cited under several URLs (with and without trailing slash, with tracking parameters) splits citations. Canonicalise.

## Docs link back

If engines cite your docs but not your marketing pages, check whether the docs link to the product, pricing and comparison pages at all. In audits we often find docs pages that never link to the marketing host.

## llms.txt and freshness

- `llms.txt` is cheap. It helps coding agents more than chat answers. Don't expect it to move rankings alone, and make sure it describes the current product.
- Sitemap `lastmod` dates should be real. "Updated today" on every page makes freshness meaningless.
- Spot-check visible "last updated" dates against content. A fresh date on last year's prices costs trust.

## Indexes behind the engines

- **Google.** Check indexing for key pages in Search Console. Then open **Settings > Search generative AI** for the property. This controls whether AI Overviews, AI Mode and generative AI features in Discover can link to the site or use its content for grounding. An indexed site that allows Google-Extended can still opt out here. A public audit cannot read this setting from the site or its robots.txt. [Search Console Help](https://support.google.com/webmasters/answer/16908024)
- On individual pages, check `nosnippet` and `max-snippet` in the robots meta tag or `X-Robots-Tag` header. They can prevent or limit the use of page text in AI Overviews and AI Mode. [Google's generative AI controls](https://developers.google.com/search/docs/fundamentals/gen-ai-controls)
- Bing: verify the site in Bing Webmaster Tools, submit the sitemap, and consider IndexNow so new pages are picked up quickly. Copilot answers from this index.

## Checklist

- [ ] robots.txt read on every host, with the agents above
- [ ] crawler vs browser fetch compared on the 5 key pages
- [ ] product copy, prices, limits present in raw HTML
- [ ] cited hosts compared with crawled hosts; uncrawled ones fixed
- [ ] SPA routes compared with the sitemap
- [ ] every cited own URL returns 200
- [ ] title, meta, structured data, llms.txt describe the current product
- [ ] third-party descriptions match
- [ ] canonicals and hreflang on duplicates
- [ ] Search Console and Bing Webmaster Tools checked

The openaeo skill's `site_check.py` does most of the automatic ones with only the Python standard library.
