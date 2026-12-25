# Make.com blueprints

Thirty Make.com scenarios that run `deepmine/*` Actors on Apify. They call Apify with Make's standard HTTP module, so you only need your Apify API token, not an Apify app connection in Make. $0 start fee, no login or cookies for the sites, and a spend cap on every Apify call.

Want the shortest path from the Actor you use today? The [drop-in starters](../drop-in/README.md) have one small blueprint for each of nine jobs, 5x to 34x cheaper than the most used Actor.

## Ten scenarios with a setup guide

Each guide has the import steps, the input to edit, the cost per run and fixes for common errors.

| Blueprint | Actor | What it does | Setup guide | Spend cap per run |
|---|---|---|---|---:|
| [Google Maps B2B leads to Sheets](make_google_maps_b2b_leads_to_sheets.json) | [deepmine/google-maps-scraper](https://apify.com/deepmine/google-maps-scraper) | Searches Google Maps for your terms in one location and adds one Google Sheets row per business that has a website and shows an email or a phone. | [Setup](SETUP_google_maps_b2b_leads_to_sheets.md) | $0.50 |
| [Meta Ads competitor spy to Slack](make_meta_ads_competitor_spy_to_slack.json) | [deepmine/meta-ad-library](https://apify.com/deepmine/meta-ad-library) | Once a day, posts one Slack digest of new ads from the competitors you list. After the first run, only new ads are delivered and charged. | [Setup](SETUP_meta_ads_competitor_spy_to_slack.md) | $0.25 |
| [Daily remote jobs feed to Airtable](make_daily_remote_jobs_feed_to_airtable.json) | [deepmine/linkedin-jobs-search](https://apify.com/deepmine/linkedin-jobs-search) and [deepmine/indeed-jobs](https://apify.com/deepmine/indeed-jobs) | Every morning, adds remote jobs posted in the last 24 hours on LinkedIn and Indeed for your job title, one Airtable record per job. No LinkedIn or Indeed login. | [Setup](SETUP_daily_remote_jobs_feed_to_airtable.md) | $0.25 per Actor call |
| [Reddit buying-intent leads to Slack](make_reddit_buying_intent_leads_to_slack.json) | [deepmine/reddit-scraper](https://apify.com/deepmine/reddit-scraper) | Every hour, posts one Slack digest of new Reddit posts that ask for a product like yours (high or medium lead intent). Each post arrives once. | [Setup](SETUP_reddit_buying_intent_leads_to_slack.md) | $0.25 |
| [YouTube videos with transcripts to Sheets](make_youtube_transcripts_to_sheets.json) | [deepmine/youtube-scraper](https://apify.com/deepmine/youtube-scraper) | Once a week, adds this week's most viewed videos for your topic, one row per video with its full plain-text transcript for AI research. | [Setup](SETUP_youtube_transcripts_to_sheets.md) | $0.25 |
| [TikTok creator discovery to Sheets](make_tiktok_creator_discovery_to_sheets.json) | [deepmine/tiktok-search-api](https://apify.com/deepmine/tiktok-search-api) | Adds one row per creator with a high-view video for your keyword: followers, public business email, bio link and best video. | [Setup](SETUP_tiktok_creator_discovery_to_sheets.md) | $0.25 |
| [Instagram Reels viral tracker to Slack](make_instagram_reels_viral_tracker_to_slack.json) | [deepmine/instagram-reels-search](https://apify.com/deepmine/instagram-reels-search) | Once a day, posts one Slack digest of new reels from the last 7 days with at least 50,000 plays for your keyword. | [Setup](SETUP_instagram_reels_viral_tracker_to_slack.md) | $0.25 |
| [Instagram profile enrichment to Sheets](make_instagram_profile_enrichment_to_sheets.json) | [deepmine/instagram-profile-scraper](https://apify.com/deepmine/instagram-profile-scraper) | Adds one row per profile you list with followers, engagement rate, reel views, posting rate, category and public contacts. | [Setup](SETUP_instagram_profile_enrichment_to_sheets.md) | $0.25 |
| [LinkedIn profile enrichment to Sheets](make_linkedin_profile_enrichment_to_sheets.json) | [deepmine/linkedin-profile-scraper](https://apify.com/deepmine/linkedin-profile-scraper) | Adds one row per LinkedIn profile link with name, headline, job title, company, seniority and location. No LinkedIn login or cookies. | [Setup](SETUP_linkedin_profile_enrichment_to_sheets.md) | $0.50 |
| [Google rank tracker to Sheets](make_google_serp_rank_tracker_to_sheets.json) | [deepmine/google-search-scraper](https://apify.com/deepmine/google-search-scraper) | Once a day, adds one row for each organic result on your domain for your keywords: your rank history. | [Setup](SETUP_google_serp_rank_tracker_to_sheets.md) | $0.25 |

## Twenty more scenarios

Their spend caps and inputs sit in the first module, so you edit one place. Where a scenario calls an Actor for each result it finds, the cap applies to each call.

| Blueprint | Actor | Spend cap per Apify call |
|---|---|---:|
| [Email a weekly summary of Airbnb guest reviews](make-airbnb-competitor-review-insights.json) | [deepmine/airbnb-reviews-scraper](https://apify.com/deepmine/airbnb-reviews-scraper) | $0.20 |
| [Alert Slack when an Amazon product gains rank](make-amazon-best-sellers-movers-radar.json) | [deepmine/amazon-best-sellers-rank-tracker](https://apify.com/deepmine/amazon-best-sellers-rank-tracker) | $0.05 |
| [Verify Google Maps business emails across cities](make-google-maps-multi-city-verified-leads-hubspot.json) | [deepmine/google-maps-scraper](https://apify.com/deepmine/google-maps-scraper) and [deepmine/email-verifier](https://apify.com/deepmine/email-verifier) | $0.02 and $0.06 |
| [Draft introductions for businesses without websites](make-google-maps-no-website-leads-ai-pitch.json) | [deepmine/google-maps-no-website-leads](https://apify.com/deepmine/google-maps-no-website-leads) | $0.15 |
| [Compare Instagram engagement and reach in Google Sheets](make-instagram-influencer-vetting-scorecard.json) | [deepmine/instagram-profile-scraper](https://apify.com/deepmine/instagram-profile-scraper) | $0.04 |
| [Save related Instagram profiles to Google Sheets](make-instagram-lookalike-audience-builder.json) | [deepmine/instagram-related-profiles](https://apify.com/deepmine/instagram-related-profiles) | $0.20 |
| [Log Instagram Reels metrics and flag high share rates in Slack](make-instagram-reels-shares-growth-tracker.json) | [deepmine/instagram-reels-search](https://apify.com/deepmine/instagram-reels-search) | $0.02 |
| [Check company funding for LinkedIn hiring leads](make-linkedin-hiring-signal-account-scoring.json) | [deepmine/linkedin-hiring-leads](https://apify.com/deepmine/linkedin-hiring-leads) and [deepmine/linkedin-company-scraper](https://apify.com/deepmine/linkedin-company-scraper) | $0.08 and $0.01 |
| [Draft introductions for LinkedIn prospects in Google Sheets](make-linkedin-people-outbound-pipeline-openai.json) | [deepmine/linkedin-people-search](https://apify.com/deepmine/linkedin-people-search) | $0.05 |
| [Send recent Meta ads by advertiser to Google Sheets and Slack](make-meta-ad-library-new-advertiser-launch-radar.json) | [deepmine/meta-ad-library](https://apify.com/deepmine/meta-ad-library) | $0.04 |
| [Score Reddit requests for recommendations and alert Slack](make-reddit-buying-intent-lead-alerts.json) | [deepmine/reddit-lead-gen-scraper](https://apify.com/deepmine/reddit-lead-gen-scraper) | $0.05 |
| [Track TikTok brand mentions in Google Sheets](make-tiktok-brand-ugc-rights-inbox.json) | [deepmine/tiktok-search-api](https://apify.com/deepmine/tiktok-search-api) | $0.03 |
| [Save TikTok creators with public emails to Google Sheets](make-tiktok-micro-influencer-outreach-hubspot.json) | [deepmine/tiktok-influencer-search](https://apify.com/deepmine/tiktok-influencer-search) | $0.04 |
| [Compare TikTok Shop creator sales in Google Sheets](make-tiktok-shop-affiliate-creator-discovery.json) | [deepmine/tiktok-search-api](https://apify.com/deepmine/tiktok-search-api) and [deepmine/tiktok-shop-creators-rust](https://apify.com/deepmine/tiktok-shop-creators-rust) | $0.02 and $0.01 |
| [Log TikTok Shop rankings and send the top ten to Slack](make-tiktok-shop-winning-products-radar.json) | [deepmine/tiktok-shop-winning-products](https://apify.com/deepmine/tiktok-shop-winning-products) | $0.20 |
| [Summarize YouTube comments by video with OpenAI](make-youtube-comment-sentiment-monitor.json) | [deepmine/youtube-channel-scraper](https://apify.com/deepmine/youtube-channel-scraper) and [deepmine/youtube-comments-scraper](https://apify.com/deepmine/youtube-comments-scraper) | $0.01 and $0.01 |
| [Draft YouTube title ideas by keyword and email the results](make-youtube-keyword-title-gap-planner.json) | [deepmine/youtube-search-scraper](https://apify.com/deepmine/youtube-search-scraper) | $0.02 |
| [Save YouTube sponsorship prospects to Google Sheets and Slack](make-youtube-sponsorship-prospect-finder.json) | [deepmine/youtube-channel-search-scraper](https://apify.com/deepmine/youtube-channel-search-scraper) | $0.02 |
| [Index YouTube captions in Pinecone](make-youtube-transcripts-rag-pinecone.json) | [deepmine/youtube-transcript-scraper](https://apify.com/deepmine/youtube-transcript-scraper) | $0.01 |
| [Compare Zillow asking prices and estimated rental yields](make-zillow-rental-yield-market-scout.json) | [deepmine/zillow-scraper](https://apify.com/deepmine/zillow-scraper) and [deepmine/zillow-rentals-scraper](https://apify.com/deepmine/zillow-rentals-scraper) | $0.09 and $0.10 |

## Import in 5 minutes

1. In Make, open **Scenarios**, then **Create a new scenario**.
2. Open the **...** menu at the bottom of the editor, choose **Import Blueprint** and pick a file from this folder.
3. In each HTTP module, replace `REPLACE_WITH_YOUR_APIFY_API_TOKEN` in the `Authorization` header with your Apify API token (Apify Console, Settings, API and Integrations). Keep `Bearer ` in front.
4. Add your Google Sheets, Slack or Airtable connection and pick the sheet, channel or table.
5. Click **Run once** to test, then set the schedule.

## Built the same way

- Each Actor call uses Apify's `run-sync-get-dataset-items` endpoint and waits up to 300 seconds for the results.
- Runs use 512 MB, or 256 MB where that is the Actor's own default, and every Apify call sets `maxTotalChargeUsd`, the most one run can cost.
- The files hold no tokens, spreadsheet IDs, channel IDs or connection IDs. Every value you fill in starts with `REPLACE_WITH_`.
- Input names match each Actor's input form, and every field a scenario reads appears in the Actor's output rows.

## Status

The tests in this repository check each blueprint offline: valid JSON, unique module IDs, references only to modules that exist, no stored connections, and a spend cap on every Apify call. The blueprints have not been import-tested in a Make account yet. If a module shows as unknown after import, re-add it from the module table in its setup guide. Found a problem? Open an issue in this repository.
