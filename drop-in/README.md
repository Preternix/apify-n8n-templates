# Drop-in templates for n8n, Make, Claude and Cursor

**4x to 34x cheaper than the most used Actor for the same job. $0 start fee. No login or cookies.** Change one Actor ID and keep your input.

```diff
- https://api.apify.com/v2/acts/compass~crawler-google-places/runs
+ https://api.apify.com/v2/acts/deepmine~google-maps-scraper/runs
```

## Pick your job

USD per 1,000 results, Apify Store list prices checked December 22, 2026. "Cheaper" is the smallest gap over the Free, Starter, Scale and Business plans, rounded down.

| Job | You use today | Change to | Starter | Business | Cheaper | Files |
|---|---|---|---:|---:|---:|---|
| Google Maps places | `compass/crawler-google-places` | [`deepmine/google-maps-scraper`](https://apify.com/deepmine/google-maps-scraper) | $3.00 to **$0.07** | $1.50 to **$0.05** | **30x** | [n8n](n8n/google-maps.json), [Make](make/google-maps.json), [MCP](mcp/google-maps.json) |
| Instagram posts | `apify/instagram-scraper` | [`deepmine/instagram-scraper`](https://apify.com/deepmine/instagram-scraper) | $2.30 to **$0.08** | $1.50 to **$0.08** | **18x** | [n8n](n8n/instagram.json), [Make](make/instagram.json), [MCP](mcp/instagram.json) |
| TikTok videos | `clockworks/tiktok-scraper` | [`deepmine/tiktok-scraper`](https://apify.com/deepmine/tiktok-scraper) | $3.00 to **$0.17** | $1.70 to **$0.15** | **11x** | [n8n](n8n/tiktok.json), [Make](make/tiktok.json), [MCP](mcp/tiktok.json) |
| YouTube videos | `streamers/youtube-scraper` | [`deepmine/youtube-scraper`](https://apify.com/deepmine/youtube-scraper) | $3.00 to **$0.25** | $2.40 to **$0.19** | **11x** | [n8n](n8n/youtube.json), [Make](make/youtube.json), [MCP](mcp/youtube.json) |
| LinkedIn jobs | `curious_coder/linkedin-jobs-scraper` | [`deepmine/linkedin-jobs-search`](https://apify.com/deepmine/linkedin-jobs-search) | $1.00 to **$0.055** | $1.00 to **$0.049** | **18x** | [n8n](n8n/linkedin-jobs.json), [Make](make/linkedin-jobs.json), [MCP](mcp/linkedin-jobs.json) |
| Facebook posts | `apify/facebook-posts-scraper` | [`deepmine/facebook-posts-scraper`](https://apify.com/deepmine/facebook-posts-scraper) | $4.00 to **$0.69** | $2.00 to **$0.49** | **4x** | [n8n](n8n/facebook-posts.json), [Make](make/facebook-posts.json), [MCP](mcp/facebook-posts.json) |
| Meta Ad Library ads | `apify/facebook-ads-scraper` | [`deepmine/meta-ad-library`](https://apify.com/deepmine/meta-ad-library) | $5.00 to **$0.13** | $3.40 to **$0.10** | **34x** | [n8n](n8n/meta-ads.json), [Make](make/meta-ads.json), [MCP](mcp/meta-ads.json) |
| Reddit posts | `automation-lab/reddit-scraper` | [`deepmine/reddit-scraper`](https://apify.com/deepmine/reddit-scraper) | $1.00 to **$0.07** | $0.60 to **$0.05** | **12x** | [n8n](n8n/reddit.json), [Make](make/reddit.json), [MCP](mcp/reddit.json) |
| Amazon products | `junglee/Amazon-crawler` | [`deepmine/amazon-scraper`](https://apify.com/deepmine/amazon-scraper) | $4.00 to **$0.25** | $3.00 to **$0.19** | **15x** | [n8n](n8n/amazon.json), [Make](make/amazon.json), [MCP](mcp/amazon.json) |

Start fees and optional charges of the other Actors are left out, so their real bill can be higher. Some smaller Actors on Apify Store list lower prices for a single job.

## n8n: import and run, no other account needed

1. In n8n, open **Workflows**, choose **Import from File** and pick a file from [`n8n/`](n8n/). You can also open the file, copy all of it and paste it on the canvas.
2. Create an **HTTP Bearer Auth** credential with your Apify API token. Select it on the three HTTP nodes.
3. Click **Execute workflow**. **Save as CSV** holds the file.

Each workflow imports inactive, stops the run at $0.10 and holds no tokens. Edit **Settings** to paste your own input or raise the cap.

## Make: import a blueprint

1. Open **Scenarios**, **Create a new scenario**, then **...** and **Import Blueprint**. Pick a file from [`make/`](make/).
2. In the HTTP module, replace `REPLACE_WITH_YOUR_APIFY_API_TOKEN` and keep `Bearer ` in front.
3. Connect Google Sheets, pick your spreadsheet and give the sheet the header row listed for your job below.

The scenario waits up to 5 minutes for the rows. The tests check the blueprints offline. They have not been import-tested in a Make account yet, so open an issue if one does not load.

## Claude and Cursor: add one MCP address

| Client | Where | What to paste |
|---|---|---|
| Claude (web and desktop) | Settings, Connectors, Add custom connector | The address below. Sign in to Apify when asked. |
| Claude Code | `.mcp.json` in your project, then `/mcp` | Any file from [`mcp/`](mcp/) |
| Cursor | `~/.cursor/mcp.json` or `.cursor/mcp.json` | Any file from [`mcp/`](mcp/) |
| Claude Desktop config file | Settings, Developer, Edit Config | [`mcp/claude-desktop.json`](mcp/claude-desktop.json), needs Node.js |

All 9 jobs in one address:

```text
https://mcp.apify.com/?tools=call-actor,deepmine/google-maps-scraper,deepmine/instagram-scraper,deepmine/tiktok-scraper,deepmine/youtube-scraper,deepmine/linkedin-jobs-search,deepmine/facebook-posts-scraper,deepmine/meta-ad-library,deepmine/reddit-scraper,deepmine/amazon-scraper
```

`call-actor` is the tool that accepts a spend cap, so keep it. For one job, leave out the other Actors: fewer tools leave more room in the context window. Each file in [`mcp/`](mcp/) does that for you.

## The jobs

### Google Maps places: 30x cheaper than Compass Google Maps Scraper

```diff
- compass/crawler-google-places
+ deepmine/google-maps-scraper
```

- **Permanent Actor ID:** `tCSAxbHnQ5BBxJOFK`
- **Price per 1,000:** Free $4.00 to **$0.07**, Starter $3.00 to **$0.07**, Scale $2.00 to **$0.06**, Business $1.50 to **$0.05**.
- **Your input stays:** Search terms, location, place limit, language, filters, `startUrls` and `placeIds` keep their names.
- **Included in the price:** Website emails, phones, social links, place details and every filter.
- **Know before you switch:** Named employee leads and AI competitor analysis are not offered.
- **Ask your assistant:** "Find 50 dentists in Austin, TX. Return name, phone, website, email and rating. Cap the run at $0.10."
- **Header row for Make:** `placeId, title, categoryName, phone, website, primaryEmail, address, city, state, countryCode, totalScore, reviewsCount, facebookUrl, instagramUrl, linkedinUrl, url`
- **Files:** [n8n](n8n/google-maps.json), [Make](make/google-maps.json), [MCP](mcp/google-maps.json). [Switch guide](https://preternix.com/switch/google-maps/)

### Instagram posts: 18x cheaper than Apify's Instagram Scraper

```diff
- apify/instagram-scraper
+ deepmine/instagram-scraper
```

- **Permanent Actor ID:** `wUmOKV5HV0IaQ4r4d`
- **Price per 1,000:** Free $2.70 to **$0.08**, Starter $2.30 to **$0.08**, Scale $1.90 to **$0.08**, Business $1.50 to **$0.08**.
- **Your input stays:** `directUrls`, `resultsType`, `resultsLimit`, `onlyPostsNewerThan`, `search` and `searchType` keep their names.
- **Included in the price:** Posts, reels, comments and profile details at one price, date filter included.
- **Know before you switch:** An input with `extendOutputFunction` stops before anything is charged.
- **Ask your assistant:** "Get the last 25 posts of nasa and natgeo on Instagram with likes, comments and link. Cap the run at $0.10."
- **Header row for Make:** `url, ownerUsername, type, caption, likesCount, commentsCount, videoPlayCount, timestamp, displayUrl`
- **Files:** [n8n](n8n/instagram.json), [Make](make/instagram.json), [MCP](mcp/instagram.json). [Switch guide](https://preternix.com/switch/instagram/)

### TikTok videos: 11x cheaper than Clockworks TikTok Scraper

```diff
- clockworks/tiktok-scraper
+ deepmine/tiktok-scraper
```

- **Permanent Actor ID:** `vWLDh80tLmggRWba3`
- **Price per 1,000:** Free $3.70 to **$0.17**, Starter $3.00 to **$0.17**, Scale $2.30 to **$0.16**, Business $1.70 to **$0.15**.
- **Your input stays:** `hashtags`, `profiles`, `searchQueries`, `postURLs`, `resultsPerPage` and the date and like filters are read as they are.
- **Included in the price:** Date and popularity filters, sorting, and the captions TikTok already has.
- **Know before you switch:** Speech-to-text for videos without captions and AI summaries are not offered.
- **Ask your assistant:** "Get 50 TikTok videos for the hashtag booktok from the last 30 days, sorted by plays. Cap the run at $0.10."
- **Header row for Make:** `url, creator, caption, plays, likes, comments, shares, saves, followers, postedAt`
- **Files:** [n8n](n8n/tiktok.json), [Make](make/tiktok.json), [MCP](mcp/tiktok.json). [Switch guide](https://preternix.com/switch/tiktok/)

### YouTube videos: 11x cheaper than Streamers YouTube Scraper

```diff
- streamers/youtube-scraper
+ deepmine/youtube-scraper
```

- **Permanent Actor ID:** `5VwXmeTWZgeo0fxXf`
- **Price per 1,000:** Free $4.00 to **$0.25**, Starter $3.00 to **$0.25**, Scale $2.60 to **$0.22**, Business $2.40 to **$0.19**.
- **Your input stays:** `searchQueries`, `startUrls`, `maxResults`, `maxResultsShorts`, `maxResultStreams`, sorting, date and length filters keep their names.
- **Included in the price:** The channel date filter, and subtitles when YouTube has them.
- **Know before you switch:** Speech-to-text and AI summaries are not offered.
- **Ask your assistant:** "Find 50 YouTube videos about sourdough starters with views, likes and publish date. Cap the run at $0.10."
- **Header row for Make:** `url, title, channelName, viewCount, likes, commentsCount, duration, date, numberOfSubscribers`
- **Files:** [n8n](n8n/youtube.json), [Make](make/youtube.json), [MCP](mcp/youtube.json). [Switch guide](https://preternix.com/switch/youtube/)

### LinkedIn jobs: 18x cheaper than Curious Coder LinkedIn Jobs Scraper

```diff
- curious_coder/linkedin-jobs-scraper
+ deepmine/linkedin-jobs-search
```

- **Permanent Actor ID:** `0IXbIKrdAJaQ1rQVM`
- **Price per 1,000:** Free $2.00 to **$0.055**, Starter $1.00 to **$0.055**, Scale $1.00 to **$0.052**, Business $1.00 to **$0.049**.
- **Your input stays:** `urls`, `limitPerSource`, `scrapeCompany`, `keywords`, `location` and `datePosted` are read as they are.
- **Included in the price:** Full job details and company website, industry, size and headquarters.
- **Know before you switch:** LinkedIn can show a different top 10 on each run, so compare more than one page of jobs.
- **Ask your assistant:** "Find 50 data engineer jobs in the United States posted this week, with salary and company website. Cap the run at $0.10."
- **Header row for Make:** `jobId, title, company, location, workplaceType, employmentType, seniority, salary, postedAt, applicantsText, jobUrl, companyUrl, companyWebsite`
- **Files:** [n8n](n8n/linkedin-jobs.json), [Make](make/linkedin-jobs.json), [MCP](mcp/linkedin-jobs.json). [Switch guide](https://preternix.com/switch/linkedin/)

### Facebook posts: 4x cheaper than Apify's Facebook Posts Scraper

```diff
- apify/facebook-posts-scraper
+ deepmine/facebook-posts-scraper
```

- **Permanent Actor ID:** `XGivOUAkUfVQgA5h9`
- **Price per 1,000:** Free $5.00 to **$0.69**, Starter $4.00 to **$0.69**, Scale $2.50 to **$0.59**, Business $2.00 to **$0.49**.
- **Your input stays:** `startUrls`, `resultsLimit`, `captionText`, `onlyPostsNewerThan` and `onlyPostsOlderThan` keep their names.
- **Included in the price:** The date filter and video transcripts.
- **Know before you switch:** In a small test of 2 posts the other Actor was faster, so pick this one for price.
- **Ask your assistant:** "Get the last 25 posts of the NASA Facebook page with likes, comments and shares. Cap the run at $0.10."
- **Header row for Make:** `url, pageName, text, time, likes, comments, shares, viewsCount, postType`
- **Files:** [n8n](n8n/facebook-posts.json), [Make](make/facebook-posts.json), [MCP](mcp/facebook-posts.json). [Switch guide](https://preternix.com/switch/facebook-meta/)

### Meta Ad Library ads: 34x cheaper than Apify's Facebook Ads Library Scraper

```diff
- apify/facebook-ads-scraper
+ deepmine/meta-ad-library
```

- **Permanent Actor ID:** `wzZZyjZ3cBiGxpCix`
- **Price per 1,000:** Free $5.80 to **$0.13**, Starter $5.00 to **$0.13**, Scale $4.20 to **$0.11**, Business $3.40 to **$0.10**.
- **Your input stays:** `startUrls`, `resultsLimit`, `isDetailsPerAd`, `activeStatus`, `sorting` and the date filters are read as they are.
- **Included in the price:** Ad details with EU reach, targeting and payer data where Meta shows them.
- **Know before you switch:** Product prices from the advertiser's store are not read.
- **Ask your assistant:** "Find 50 active US ads about protein powder with advertiser, copy, landing page and days running. Cap the run at $0.10."
- **Header row for Make:** `adLibraryUrl, pageName, headline, adText, landingUrl, ctaText, format, platforms, isActive, startedAt, daysActive`
- **Files:** [n8n](n8n/meta-ads.json), [Make](make/meta-ads.json), [MCP](mcp/meta-ads.json). [Switch guide](https://preternix.com/switch/facebook-meta/)

### Reddit posts: 12x cheaper than Automation Lab Reddit Scraper

```diff
- automation-lab/reddit-scraper
+ deepmine/reddit-scraper
```

- **Permanent Actor ID:** `avf0RUdxmNzcfNrQL`
- **Price per 1,000:** Free $1.15 to **$0.07**, Starter $1.00 to **$0.07**, Scale $0.78 to **$0.06**, Business $0.60 to **$0.05**.
- **Your input stays:** `urls`, `searchQueries`, `sort`, `timeFilter`, `maxPostsPerSource` and `includeComments` are read as they are.
- **Included in the price:** No start fee. The other Actor adds $0.003 per run.
- **Know before you switch:** Leave out the `mcpDestination` fields. Send rows on with n8n or Make instead.
- **Ask your assistant:** "Get the 50 hottest posts in r/technology with score, comment count and link. Cap the run at $0.10."
- **Header row for Make:** `url, communityName, username, title, body, upVotes, commentsCount, createdAt`
- **Files:** [n8n](n8n/reddit.json), [Make](make/reddit.json), [MCP](mcp/reddit.json). [Switch guide](https://preternix.com/switch/reddit/)

### Amazon products: 15x cheaper than Junglee Amazon Product Scraper

```diff
- junglee/Amazon-crawler
+ deepmine/amazon-scraper
```

- **Permanent Actor ID:** `GsN8igy4o34xIpKM8`
- **Price per 1,000:** Free $5.00 to **$0.25**, Starter $4.00 to **$0.25**, Scale $3.50 to **$0.22**, Business $3.00 to **$0.19**.
- **Your input stays:** All 14 input fields of the Junglee Actor have the same names here.
- **Included in the price:** A delivery ZIP, seller offers and seller details at no extra charge.
- **Know before you switch:** Full review lists are not included, and detailed runs took longer in our only test.
- **Ask your assistant:** "Find 50 wireless earbuds on amazon.com with price, rating, review count and seller. Cap the run at $0.10."
- **Header row for Make:** `asin, title, brand, price, listPrice, stars, reviewsCount, inStock, sellerName, bestsellerRank, url`
- **Files:** [n8n](n8n/amazon.json), [Make](make/amazon.json), [MCP](mcp/amazon.json). [Switch guide](https://preternix.com/switch/amazon/)

## Check them yourself

```bash
python3 -m unittest discover -s tests
python3 scripts/build_drop_in.py --check
python3 scripts/check_live_prices.py
```

The first two work offline. The last one reads the public Apify Store API, needs no token, starts no runs and tells you if a price or an Actor ID has moved. `node scripts/smoke_n8n.mjs` imports and runs every n8n file in a local n8n against a stand-in for Apify.

Running more than 100,000 rows a month? Write to enterprise@preternix.com.
