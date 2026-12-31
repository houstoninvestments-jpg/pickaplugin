# PickAPlugin

Search ChatGPT and Codex plugins, Claude integrations and MCP servers from a terminal or an AI client. The [catalog tools](catalog/) work offline with Python 3.10+ and the standard library. The [hosted MCP server](https://pickaplugin.com/mcp-server) provides read-only access without an API key.

[Browse the directory](https://pickaplugin.com/) · [Download JSON](https://pickaplugin.com/catalog.json) · [Release notes](CHANGELOG.md) · [Contribute](CONTRIBUTING.md)

Translation support for the open-source documentation: [![Translated with Transglot](https://api.transglot.ai/badge/pickaplugin/pickaplugin-open-source-documentation.svg)](https://transglot.ai)

## Try a search

Run these commands from a checkout of this repository.

```sh
python3 catalog/catalog.py search postgres
python3 catalog/catalog.py stats
python3 catalog/catalog.py export > index.json
```

Search matches all terms across each entry's name, slug, category and summary. Results are ordered by slug. The export leaves out installation commands and internal fields. For a fresh copy without the site build, download the hosted feed and pass its path with `--file`.

```sh
curl -fsS https://pickaplugin.com/catalog.json -o latest.json
python3 catalog/catalog.py search "code review" --file latest.json
```

## Connect Codex

```sh
codex mcp add pickaplugin --url https://pickaplugin.com/mcp
```

Ask Codex to search for PostgreSQL tools and compare their source repositories. The service offers `search_plugins`, `get_plugin`, `list_categories` and `top_plugins`. The hosted ranking may put paid placements first. These carry a featured flag. See the [plugin manifests and setup](plugin/) and [MCP Registry entry](https://registry.modelcontextprotocol.io/v0.1/servers/com.pickaplugin%2Fpickaplugin/versions/latest).

## Check source availability

```sh
python3 catalog/catalog.py check --size 10
```

This checks a rotating sample of public GitHub repositories. It never installs or runs plugins. The [command reference](catalog/README.md) explains coverage, exit codes and how to investigate a missing source. A reachable project can still be unsafe or incompatible. Review its code, requested permissions and license before installing.

## Project activity

On December 14, 2026 the hosted catalog and the repository snapshot both contained **892 listings across 12 categories**. The listings point to 799 distinct GitHub repositories, with another 86 listings pointing elsewhere. Several entries can share one repository.

The project had [one public fork](https://github.com/houstoninvestments-jpg/pickaplugin/forks), [one merged outside contribution](https://github.com/houstoninvestments-jpg/pickaplugin/pull/1) and [zero stars](https://github.com/houstoninvestments-jpg/pickaplugin/stargazers) at that check. [Developer listing requests](https://github.com/houstoninvestments-jpg/pickaplugin/commit/afcf4da76559450aaabd693edb90622f7f1f877f) also inform catalog updates. These figures measure coverage and participation. We have no verified counts for active users or installations.

## For maintainers

The [refresh script](scripts/refresh.py) imports the [upstream plugin list](https://github.com/hashgraph-online/awesome-codex-plugins), keeps editor-added entries and applies [listing overrides](scripts/listing_overrides.py). It optionally checks GitHub metadata. The [site builder](scripts/build.py) generates the hosted JSON and static pages. See [the maintenance guide](CONTRIBUTING.md) for tests and publication checks.

## License

The [MIT License](catalog/LICENSE) covers the catalog CLI, plugin integration and specified discovery scripts. See [license scope](LICENSE.md) for the exact paths. Catalog content, third-party projects, artwork and the commercial site have separate rights.
