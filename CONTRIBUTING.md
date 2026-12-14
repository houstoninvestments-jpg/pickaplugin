# Contributing to PickAPlugin

## Correct a listing

[Open an issue](https://github.com/houstoninvestments-jpg/pickaplugin/issues/new) with the listing slug, the field to correct, the expected value and a first-party source. Include the date for an availability report. For a new listing, use the [free submission page](https://pickaplugin.com/submit). Do not post credentials, private correspondence, order details or personal contact information.

Check redirects and the project's own documentation before reporting a missing source. Flag uncertainty about a license or compatibility. Never run an unfamiliar plugin to verify an entry.

## Propose a code change

1. Fork the repository and branch from main. Use Python 3.10 or later. The CLI has no external dependencies.
2. Keep the change focused. Add a regression test with a small, invented fixture. Preserve existing slugs, public response fields and clear paid-placement labels.
3. From the repository root, run the offline checks below.
4. In the pull request, describe the behavior, how to reproduce it and what you tested. Include a before-and-after example for a feed change. Keep generated site files, credentials and incidental data changes out of the diff.

```sh
python3 catalog/test_catalog.py
python3 catalog/catalog.py stats
python3 scripts/test_listing_overrides.py
```

For a site or feed change, also run the following in a disposable checkout. The build rewrites local sitemap tracking files. Review the diff before staging.

```sh
python3 scripts/build.py
python3 scripts/test_collections.py
python3 scripts/test_indexability.py
python3 catalog/catalog.py stats --file dist/catalog.json
python3 catalog/test_catalog.py
```

## Maintain the feed

- Use `python3 scripts/refresh.py` only for an intentional refresh. It fetches upstream content and rewrites the source snapshot. Optional GitHub metadata enrichment uses the maintainer's local credentials. Run the offline checks again and investigate large changes or unexplained deletions.
- Review sampled availability results against first-party evidence. Recheck a 404 before changing a link. Record rate limits and timeouts as inconclusive.
- Review code and test results before merging. Record user-visible changes in [the changelog](CHANGELOG.md). Verify a deployed feed independently of a successful local build.
- Keep the service and open-source components distinct. By contributing to an MIT-covered path, you agree to share that contribution under the [same license](LICENSE.md). Only submit material you have permission to contribute.
