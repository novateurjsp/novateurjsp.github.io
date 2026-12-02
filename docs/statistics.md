# Homepage Statistics

## Verified on December 2, 2026

- A successful live crawler run returned **1,926 citations**, **h-index 23**, **i10-index 32**, and 51 publications at 11:31:31 UTC (19:31:31 China time). `_data/scholar.json` now contains these verified metrics and the actual fetch time with `source: "google_scholar"`.
- The publicly published statistics branch still contained the September 6 snapshot (1,614 citations). The workflow page still reported `disabled_inactivity`. Re-enable **Actions -> Get Citation Data -> Enable workflow**, then run it after pushing these changes.
- The workflow refreshes on pushes to `main`, daily at 08:23 UTC (16:23 China time), or via **Run workflow**. Dependencies are cached and crawler regression checks run before fetching.
- A fresh dependency installation exposed a `bibtexparser` 2 compatibility failure in `scholarly` (`bibtexparser.bibdatabase` was missing). The requirements now constrain `bibtexparser` to version 1, and the workflow checks that `scholarly` imports successfully before crawling.
- The browser reads the newest valid snapshot on page load, every five minutes while visible, and when returning to the tab. It retains the last verified data if the network or crawler fails.
- The visitor map, its configuration, loader, and styles have been removed.

## Findings on November 26, 2026

- The public `Get Citation Data` workflow was marked `disabled_inactivity`; its recent listed runs also failed. The public annotations did not expose enough detail to determine the exact cause of those earlier failures.
- The published `google-scholar-stats/gs_data.json` snapshot was last updated on September 6, 2026: 1,614 citations, h-index 21, i10-index 29.
- On November 26, 2026, the author confirmed the current citation total as 1,909. `_data/scholar.json` records that total with `source: "author_confirmed"` and the confirmation date. Other indices and annual counts are intentionally unset because they were not reconfirmed. This is a manual update, not a successful automated scrape.
- The original browser script dereferenced a nonexistent `#total_cit` element. The visible badge separately depended on Shields.io and jsDelivr. Both badge endpoints responded during diagnosis, so their permanent unavailability was not established.
- Direct requests to the author's Google Scholar profile returned HTTP 429. ClustrMaps connections were refused from the test environment, including its `www` host. This does not establish a worldwide shutdown, and no historical visitor data could be recovered.

## Enable Updates

1. Publish the reviewed source changes to `main` using the repository's usual process.
2. Open GitHub **Actions -> Get Citation Data**. If disabled, choose **Enable workflow**, then **Run workflow**. A disabled workflow must be re-enabled in GitHub; editing local files cannot change that setting.
3. The crawler uses `GOOGLE_SCHOLAR_ID` from Actions Secrets when present, otherwise the author ID in `_data/scholar.json`. Keep it consistent with `google_scholar_id` and `author.googlescholar` in `_config.yml`.
4. For environments where Google blocks direct requests, configure **Settings -> Secrets and variables -> Actions -> New repository secret**, name `SERPAPI_KEY`, value your API key. The crawler uses the Google Scholar author engine, including pagination. Check the provider's account quota; no paid subscription or API account is created by this change.
5. Confirm the run succeeds and the `updated` timestamp changes in `google-scholar-stats/gs_data.json`. Refresh the page and check the citation badge's hover tooltip for the data date. The browser checks both raw GitHub and jsDelivr and retains the newest valid snapshot.

The job runs on every push to `main`, including page content changes, and daily at 08:23 UTC (16:23 China time). It also supports manual runs. Local edits alone do not trigger GitHub Actions; the commit must be pushed, and the workflow must be enabled. Requests are bounded by a five-minute step timeout. A fetch or validation failure makes the job fail visibly and skips publication, preserving the previous data. Successful publishing appends a commit without force-pushing the statistics branch. Commits to `google-scholar-stats` do not trigger another refresh.

GitHub can disable scheduled workflows in inactive public repositories. Check Actions after long periods without repository activity. No local frontend change can guarantee that an external scheduler or Scholar data provider is always available.

## Display and Offline Snapshot

The inline citation badge is HTML/CSS, with no Shields.io dependency. It displays only the citation count, with the data date available in the hover tooltip, and remains readable with JavaScript disabled. With JavaScript enabled, the browser also checks its saved snapshot and two remote hosts on each page load, every five minutes while visible, and on tab visibility or focus changes. Overlapping refreshes are skipped and requests bypass the browser cache. This reads the latest successful scheduled fetch; it does not query Google Scholar directly from the browser. Invalid counts, wrong author IDs, older snapshots and malformed responses cannot replace a newer valid result.

The downloadable single-file preview has remote refresh disabled so it works offline. Its citation count is an embedded snapshot, not a live value.

`_data/scholar.json` is the build-time fallback, not automatically rewritten by the statistics branch workflow. After a successful refresh, it may be replaced with verified fields from `gs_data.json` and committed alongside normal site edits. Preserve the original `updated` time. An author-confirmed total can also be recorded with its actual confirmation time and `source: "author_confirmed"`; leave unconfirmed indices null and the annual breakdown empty. Older remote data cannot overwrite a newer manual confirmation. A later successful fetch can replace it, even if the total decreases. Never substitute another provider's citation total while labeling it Google Scholar.

## Footer Choice

`homepage_footer: "none"` is the default. The page ends after Internships, without a statistics section or visitor map.

The optional `homepage_footer: "impact"` shows citations, h-index, i10-index and the latest six years of available citation history. Annual counts are copied from Scholar; they are not computed by distributing the lifetime total, and the current year is partial through the displayed date.

The visitor map integration has been removed. No visitor location requests are made by the footer or citation script.

## Verification

Run crawler regression checks from the repository root:

```sh
python3 -m unittest discover -s google_scholar_crawler -p 'test_*.py' -v
```

Use the normal `bundle exec jekyll build` environment before publishing. Browser checks should cover desktop/mobile widths, both remote hosts failing, outdated CDN data, disabled storage and JavaScript, invalid author/count data, periodic refresh, and the absence of visitor tracking requests.
