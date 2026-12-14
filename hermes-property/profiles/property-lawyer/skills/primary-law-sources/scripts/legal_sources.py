#!/usr/bin/env python3
"""Read public legislation from publisher APIs and return citable references."""

import argparse
import json
import re
import sys
from datetime import date, datetime, timezone
from html.parser import HTMLParser
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from xml.etree import ElementTree


FL_API = "https://codex.opendata.api.vlaanderen.be"
FL_BROWSER = "https://codex.vlaanderen.be/Zoeken/Document.aspx"
CELLAR = "https://publications.europa.eu/resource/celex"
EU_LANGUAGES = {"en": "eng", "fr": "fra", "nl": "nld"}
MAX_RESPONSE_BYTES = 8 * 1024 * 1024
BLOCK_TAGS = {"br", "div", "h1", "h2", "h3", "h4", "li", "p", "table", "td", "th", "tr"}


class SourceError(Exception):
    def __init__(self, message, http_status=None):
        super().__init__(message)
        self.http_status = http_status


class PublisherRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urlsplit(newurl)
        if (
            target.scheme not in {"http", "https"}
            or target.netloc != urlsplit(req.full_url).netloc
        ):
            raise SourceError("The publisher redirected the request to an unexpected host.")
        # Cellar can return an HTTP Location even when the publication is available on HTTPS.
        return super().redirect_request(
            req, fp, code, msg, headers, target._replace(scheme="https").geturl()
        )


def fetch(url, media_type, language=None):
    headers = {"Accept": media_type, "User-Agent": "HermesProfilePacks-LegalSources/1"}
    if language:
        headers["Accept-Language"] = language
    try:
        with build_opener(PublisherRedirects()).open(Request(url, headers=headers), timeout=10) as response:
            if response.status != 200 or response.headers.get_content_type() != media_type:
                raise SourceError("The publisher did not return the requested document format.")
            content = response.read(MAX_RESPONSE_BYTES + 1)
            if len(content) > MAX_RESPONSE_BYTES:
                raise SourceError("The publisher response exceeds the lookup size limit.")
            return content
    except HTTPError as exc:
        exc.close()
        raise SourceError(f"The publisher returned HTTP {exc.code}.", exc.code) from exc
    except (URLError, OSError) as exc:
        raise SourceError("Could not read the publisher response.") from exc


def flemish_json(path, **params):
    url = f"{FL_API}{path}"
    if params:
        url += "?" + urlencode(params)
    try:
        return json.loads(fetch(url, "application/json"))
    except (UnicodeError, ValueError) as exc:
        raise SourceError("Vlaamse Codex returned invalid JSON.") from exc


class PublicationText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag.rsplit(":", 1)[-1] in BLOCK_TAGS:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag.rsplit(":", 1)[-1] in BLOCK_TAGS:
            self.parts.append("\n")

    def handle_data(self, data):
        self.parts.append(re.sub(r"\s+", " ", data))


def publication_text(markup):
    parser = PublicationText()
    parser.feed(markup)
    parser.close()
    return "\n".join(line.strip() for line in "".join(parser.parts).splitlines() if line.strip())


def retrieved_on():
    return datetime.now(timezone.utc).date().isoformat()


def search_flemish(query: str, limit: int = 5) -> dict[str, Any]:
    """Find candidate documents in the Vlaamse Codex."""
    query = query.strip()
    if not 2 <= len(query) <= 120 or not 1 <= limit <= 20:
        raise ValueError("Supply 2 to 120 search characters and a limit from 1 to 20.")
    response = flemish_json("/api/WetgevingDocument/Zoeken", zoekTerm=query, skip=0, take=limit)
    if not isinstance(response, dict) or not isinstance(response.get("ResultatenLijst"), list):
        raise SourceError("Vlaamse Codex did not return a document list.")
    matches = [
        {
            "document_id": row["Id"],
            "title": row["Opschrift"],
            "document_date": row.get("Datum"),
            "source_url": f"{FL_BROWSER}?DID={row['Id']}&param=inhoud",
        }
        for row in response["ResultatenLijst"][:limit]
        if isinstance(row, dict) and type(row.get("Id")) is int and isinstance(row.get("Opschrift"), str)
    ]
    if response["ResultatenLijst"] and not matches:
        raise SourceError("Vlaamse Codex returned results without usable references.")
    return {
        "source": "Vlaamse Codex",
        "language": "nl",
        "publisher_document_count": response.get("GevondenDocumenten"),
        "matches": matches,
    }


def get_flemish_article(
    document_id: int, article: str, as_of: str, article_id: int | None = None,
) -> dict[str, Any]:
    """Retrieve an article version for the requested date in a Vlaamse Codex document."""
    if document_id < 1:
        raise ValueError("Document ID must be positive.")
    if not re.fullmatch(r"[0-9][0-9A-Za-z./ -]{0,29}", article, re.ASCII):
        raise ValueError("Supply the article number as shown in the Vlaamse Codex.")
    if date.fromisoformat(as_of).isoformat() != as_of:
        raise ValueError("Use YYYY-MM-DD for the requested date.")

    document = flemish_json(f"/api/v2/WetgevingDocument/{document_id}")
    if not isinstance(document, dict) or document.get("Id") != document_id or not document.get("Numac"):
        raise SourceError("Vlaamse Codex did not return a NUMAC for this document.")
    params = {"numac": document["Numac"], "artikelNummer": article, "datum": as_of}
    path = "/api/v2/WetgevingArtikel/artikelIdEnDocumentId"
    try:
        candidates = flemish_json(path, **params)
    except SourceError as exc:
        if exc.http_status != 404 or article.endswith("."):
            raise
        params["artikelNummer"] += "."
        candidates = flemish_json(path, **params)
    if not isinstance(candidates, list):
        raise SourceError("Vlaamse Codex did not return an article list.")
    choices = {
        row["wetgevingArtikelId"]: row.get("breadcrumbs", [])
        for row in candidates
        if isinstance(row, dict)
        and type(row.get("wetgevingArtikelId")) is int
        and row.get("wetgevingDocumentId") == document_id
    }
    if article_id is None and len(choices) > 1:
        return {"source": "Vlaamse Codex", "status": "ambiguous", "candidates": choices}
    if not choices or (article_id is not None and article_id not in choices):
        raise SourceError("The requested article could not be matched to this document and date.")
    selected_id = article_id if article_id is not None else next(iter(choices))
    version_path = f"/api/WetgevingArtikel/{selected_id}/Versies/{as_of}"
    version = flemish_json(version_path)
    if not isinstance(version, dict) or not isinstance(version.get("Tekst"), str):
        raise SourceError("Vlaamse Codex did not return article text for this date.")
    text = publication_text(version["Tekst"])
    if not text or text in {"...", "…", "[...]", "[…]"}:
        raise SourceError("Vlaamse Codex returned a placeholder in place of article text.")
    return {
        "source": "Vlaamse Codex",
        "language": "nl",
        "version_kind": "consolidated",
        "document_id": document_id,
        "numac": document["Numac"],
        "title": document.get("Opschrift"),
        "article_id": selected_id,
        "article": version.get("ArtikelNummer"),
        "as_of": as_of,
        "version_start": version.get("StartDatum"),
        "version_end": version.get("EindDatum"),
        "source_url": FL_API + version_path,
        "browser_url": f"{FL_BROWSER}?DID={document_id}&AID={selected_id}&param=inhoud",
        "retrieved_on": retrieved_on(),
        "text": text,
    }


def get_eu_article(celex: str, article: str, language: str = "en") -> dict[str, Any]:
    """Retrieve an article from a specific original or dated consolidated EU act."""
    celex = celex.upper()
    original = re.fullmatch(r"3[0-9]{4}[RLD][0-9]{4,}", celex)
    consolidated = re.fullmatch(r"0[0-9]{4}[RLD][0-9]{4,}-([0-9]{8})", celex)
    if not (original or consolidated):
        raise ValueError("Supply a CELEX number for an EU regulation, directive or decision.")
    version_date = (
        datetime.strptime(consolidated[1], "%Y%m%d").date().isoformat() if consolidated else None
    )
    if not re.fullmatch(r"[1-9][0-9]{0,3}[a-z]?", article) or language not in EU_LANGUAGES:
        raise ValueError("Supply an article such as 5 or 5a and choose en, fr or nl.")

    resource_url = f"{CELLAR}/{celex}"
    content = fetch(resource_url, "application/xhtml+xml", EU_LANGUAGES[language])
    try:
        root = ElementTree.fromstring(content)
    except ElementTree.ParseError as exc:
        raise SourceError("Cellar returned unreadable XHTML. Open the act in EUR-Lex.") from exc
    anchor = f"art_{article}"
    section = root.find(f".//*[@id='{anchor}']")
    if section is None:
        raise SourceError("Cellar did not expose this article anchor. Open the act in EUR-Lex.")
    section.tail = None
    text = publication_text(ElementTree.tostring(section, encoding="unicode"))
    if not text:
        raise SourceError("Cellar returned an empty article. Open the act in EUR-Lex.")
    return {
        "source": "EUR-Lex, Publications Office of the European Union",
        "language": language,
        "celex": celex,
        "article": article,
        "version_kind": "consolidated" if consolidated else "original",
        "consolidation_date": version_date,
        "source_url": f"https://eur-lex.europa.eu/legal-content/{language.upper()}/TXT/HTML/"
                      f"?{urlencode({'uri': 'CELEX:' + celex})}#{anchor}",
        "resource_url": resource_url,
        "retrieved_on": retrieved_on(),
        "text": text,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    search = commands.add_parser("fl-search", help="Find Vlaamse Codex documents")
    search.add_argument("query")
    search.add_argument("--limit", type=int, default=5)
    flemish = commands.add_parser("fl-article", help="Read a Vlaamse Codex article at a date")
    flemish.add_argument("document_id", type=int)
    flemish.add_argument("article")
    flemish.add_argument("--as-of", required=True)
    flemish.add_argument("--article-id", type=int)
    eu = commands.add_parser("eu-article", help="Read one article from a CELEX act")
    eu.add_argument("celex")
    eu.add_argument("article")
    eu.add_argument("--language", choices=EU_LANGUAGES, default="en")

    args = vars(parser.parse_args(argv))
    lookup = {
        "fl-search": search_flemish,
        "fl-article": get_flemish_article,
        "eu-article": get_eu_article,
    }[args.pop("command")]
    try:
        result = lookup(**args)
    except (SourceError, ValueError) as exc:
        print(f"Lookup incomplete: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
