# Google Custom Search JSON API shutdown (1 January 2027): find your calls and migrate

Google's **Custom Search JSON API is closed to new customers, and existing customers "have until January 1, 2027 to transition to an alternative solution"** ([Google for Developers](https://developers.google.com/custom-search/v1/overview)). Programmable Search Element engines set to "Search the entire web" or more than 50 domains have the same deadline ([Programmable Search Engine blog, 20 Jan 2026](https://programmablesearchengine.googleblog.com/2026/01/updates-to-our-web-search-products.html)).

This repo has:

1. **`find_cse_calls.py`**: a free, read-only scanner that lists every place your code calls the API (REST URL, `googleapiclient` `build("customsearch")`, Node `google.customsearch()`, `cx` config variables, image search). Exit code 1 when something is found, so it can fail a CI job. **The scanner never prints values**: only file, line number, the kind of match and (for config variables) the variable name, so keys and `cx` ids are never echoed into logs.
2. **The migration options**, with what each one changes.

## 1. Find every call

```bash
curl -sO https://raw.githubusercontent.com/nilsatisnisioptomum/custom-search-json-api-shutdown/main/find_cse_calls.py
python3 find_cse_calls.py path/to/your/code
```

## 2. Pick a replacement

| You search… | Option | What changes |
|---|---|---|
| Your own site(s), up to 50 domains | **Google Vertex AI Search / Agent Search** (Google's suggestion) | Cloud project, billing, a website data store, and a different request and response format ([migration guide](https://docs.cloud.google.com/generative-ai-app-builder/docs/migrate-from-cse)) |
| Your own site(s) | **[CSE Bridge](https://cse.gptshopltd.com/)** (hosted, drop-in) | Change the hostname, the key and the `cx`, then build your index (a free dashboard crawls your sitemap in your browser). Same `customsearch/v1` JSON shape for site search; works with Google's own Python and Node client libraries via one option. It does not support `searchType=image`, `exactTerms`, `excludeTerms`, `orTerms`, `fileType`, `dateRestrict` or `sort` (these return HTTP 400), quoted phrases and `-term` do not work, and there is no typo tolerance. Free plan; Pro is US$29 plus any applicable tax for 12 months (full refund within 14 days, no questions asked; consumer statutory rights unaffected). Disclosure: CSE Bridge is made by the owner of this repo (GPT Shop Ltd). |
| Your own site, and you can run your own search | Self-hosted engines (Meilisearch, Typesense, Pagefind for static sites) | You build and host the index and rewrite the response handling |
| The whole web | Google says to contact it about full-web search; third-party web search APIs (for example Brave Search API) | New API, new response format, a paid plan |

## CSE Bridge: the steps (site search)

The URL swap is one line, but you also need an index: create a free key, register your hostnames, build your index in the dashboard, then use the new `key` and `cx`.

```text
Before:  https://www.googleapis.com/customsearch/v1?key=GOOGLE_KEY&cx=GOOGLE_CX&q=returns
After:   https://cse.gptshopltd.com/customsearch/v1?key=csb_YOURKEY&cx=YOURCX&q=returns
```

```python
# google-api-python-client
svc = build("customsearch", "v1", developerKey=KEY,
            client_options={"api_endpoint": "https://cse.gptshopltd.com"})
svc.cse().list(q="returns", cx=CX, num=10).execute()
```

```js
// Node googleapis
const cs = google.customsearch({ version: 'v1', auth: KEY, rootUrl: 'https://cse.gptshopltd.com/' });
await cs.cse.list({ cx: CX, q: 'returns', num: 10 });
```

CSE Bridge searches only the sites you register (it is not Google search and its ranking differs). It doesn't do whole-web or image search.

---
CSE Bridge is a product of GPT Shop Ltd, registered in England and Wales (company no. 15766335); registered office: Goodison Middleton, Winterslow, Salisbury, England, SP5 1QR. Google and Custom Search are trademarks of Google LLC; this repo and CSE Bridge are not affiliated with Google. The scanner is MIT licensed. Facts checked 10 December 2026.
