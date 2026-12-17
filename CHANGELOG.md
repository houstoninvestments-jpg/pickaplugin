# Release history

## Sharing cards · 2026-12-17

- Render a dedicated 1200 × 630 link preview with the current catalog and category counts. Use the exact listing count in the directory title, description and MCP page.

## Catalog CLI 1.0.0 · 2026-12-14

- Search and validate both the source snapshot and the hosted JSON feed offline.
- Export a deterministic, versioned index and check a rotating sample of GitHub repositories.
- Add automated tests for malformed records, status handling, deduplication, search and round trips.
- Clarify the MIT license scope for reusable software.
- Merge [#1](https://github.com/houstoninvestments-jpg/pickaplugin/pull/1) by [zealous1](https://github.com/zealous1). The full text catalog now distinguishes unidentified repository licenses from a claim that no license exists. The validation build covered 892 entries, including 175 with no identified license.

## MCP server 1.0.0 · 2026-11-15

The [MCP Registry](https://registry.modelcontextprotocol.io/v0.1/servers/com.pickaplugin%2Fpickaplugin/versions/1.0.0) published the remote server manifest. Clients can search the catalog, inspect a listing, enumerate categories and request ranked results.
