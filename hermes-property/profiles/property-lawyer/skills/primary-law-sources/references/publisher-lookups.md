# Publisher lookups

The bundled tools read public government endpoints. They require no account,
API key or paid data service. Send public citations and general search terms.
Use the portal when a document, article or version falls outside the supported
lookup or an upstream response fails.

| Lookup | Input | Result |
| --- | --- | --- |
| `fl-search` | Dutch search terms | Candidate Vlaamse Codex documents with publisher IDs and links |
| `fl-article` | Document ID, article number and date | Dutch consolidated article, version dates supplied by the publisher and its source |
| `eu-article` | Original or dated consolidated CELEX, article number and language | Article from Cellar in English, French or Dutch with a direct EUR-Lex citation |

Use the directory for the installed skill reported by `skill_view` when
resolving `scripts/legal_sources.py`. The same commands work from this skill's
directory in a checkout:

```bash
python3 scripts/legal_sources.py fl-search 'huurwaarborg' --limit 5
python3 scripts/legal_sources.py fl-article 1033810 3.1. --as-of 2026-01-01
python3 scripts/legal_sources.py eu-article 32024L1275 7 --language fr
python3 scripts/legal_sources.py eu-article 02016R0679-20160504 5 --language fr
```

In the Flemish search results, choose the title and jurisdiction relevant to
the question. If several articles share a number, inspect the candidate
chapter titles and pass the selected `--article-id` on a second lookup. The
Flemish `source_url` opens the publisher's dated API result. The browser link
opens the article, where the historical version can be selected. Vlaamse
Codex publishes a consolidation. Use the Belgian Official Gazette for the
official publication. [Vlaamse Codex overview](https://codex.vlaanderen.be/Algemeen.aspx)
· [Open Data API](https://codex.opendata.api.vlaanderen.be/docs/)

For EU law, search the EUR-Lex portal for the CELEX first if it is unknown.
An original CELEX identifies the publication and a dated consolidated CELEX
identifies that consolidation. Verify the relevant date and any amendments
before applying either version. For an older act without an article anchor,
open the act in EUR-Lex and read the article there. Cite the publisher and
consult the content's reuse terms if redistributing text. [Cellar publication API](https://op.europa.eu/en/web/cellar/cellar-data/publications)
· [EUR-Lex reuse terms](https://eur-lex.europa.eu/content/legal-notice/legal-notice.html?locale=en)

The lookup text is extracted from publisher markup. Use the official display
to check quotations where formatting, notes or tables affect the meaning.
Report a failed call, blocked page or unread version as `TO VERIFY`. A search
result with zero matches describes the query and source coverage.

For federal Belgian legislation and texts from Wallonia, Brussels and France,
start from the [official source directory](official-sources.md). Obtain each
Belgian ELI from the publisher. A gazette publication and its corresponding
consolidated text can have different identifiers. In Légifrance, use the
article's version history to select the date. DILA offers a separate API
through PISTE. [Belgian ELI register](https://eur-lex.europa.eu/eli-register/belgium.html?locale=fr)
· [Légifrance open data and API](https://www.legifrance.gouv.fr/contenu/pied-de-page/open-data-et-api)

## Local MCP

Use the same lookups from another agent by launching
`scripts/legal_sources_mcp.py` over standard input and output. Use a Python
environment that has the official Python MCP SDK v1, such as the Hermes
environment already running an MCP client. The CLI above uses only Python's
standard library. [Python MCP SDK](https://github.com/modelcontextprotocol/python-sdk)

In Hermes, register the local server with the Python executable and the script
path for the active installation:

```bash
hermes mcp add official-legal-sources --command /path/to/venv/bin/python \
  --args /path/to/primary-law-sources/scripts/legal_sources_mcp.py
```

The three MCP tools are `search_flemish`, `get_flemish_article` and
`get_eu_article`. Pass the document ID, date and article as above. If your
host requires an outbound proxy, give the MCP process the proxy environment
settings before `--args`. [Hermes MCP documentation](https://hermesagent.com/docs/user-guide/features/mcp)
