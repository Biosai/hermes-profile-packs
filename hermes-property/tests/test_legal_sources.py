import importlib.util
import unittest
from pathlib import Path
from unittest.mock import patch


SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "profiles/property-lawyer/skills/primary-law-sources/scripts/legal_sources.py"
)
spec = importlib.util.spec_from_file_location("legal_sources", SCRIPT)
sources = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sources)


class FlemishLookupTests(unittest.TestCase):
    def test_search_distinguishes_empty_results_from_invalid_response(self):
        with patch.object(sources, "flemish_json", return_value={"ResultatenLijst": []}):
            self.assertEqual([], sources.search_flemish("huur")["matches"])
        with patch.object(sources, "flemish_json", return_value={}):
            with self.assertRaises(sources.SourceError):
                sources.search_flemish("huur")

    def test_fetches_the_dated_article_after_resolving_its_number(self):
        with patch.object(sources, "flemish_json", side_effect=[
            {"Id": 10, "Numac": 123, "Opschrift": "Woonbeleid"},
            sources.SourceError("HTTP 404", 404),
            [{"wetgevingDocumentId": 10, "wetgevingArtikelId": 11}],
            {
                "Tekst": "<p>Artikeltekst met <em>opmaak</em>.</p><p>Tweede lid.</p>",
                "ArtikelNummer": "3.1.",
                "StartDatum": "2021-01-01",
                "EindDatum": "2026-03-29",
            },
        ]) as api:
            answer = sources.get_flemish_article(10, "3.1", "2026-01-01")
        self.assertEqual("3.1.", api.call_args_list[2].kwargs["artikelNummer"])
        self.assertEqual("Artikeltekst met opmaak.\nTweede lid.", answer["text"])
        self.assertEqual("2026-03-29", answer["version_end"])
        self.assertTrue(answer["source_url"].endswith("/11/Versies/2026-01-01"))

    def test_ambiguous_and_placeholder_articles_do_not_become_citations(self):
        document = {"Id": 10, "Numac": 123}
        candidates = [
            {"wetgevingDocumentId": 10, "wetgevingArtikelId": 11},
            {"wetgevingDocumentId": 10, "wetgevingArtikelId": 12},
            {"wetgevingDocumentId": 99, "wetgevingArtikelId": 13},
        ]
        with patch.object(sources, "flemish_json", side_effect=[document, candidates]) as api:
            answer = sources.get_flemish_article(10, "3.1.", "2026-01-01")
        self.assertEqual("ambiguous", answer["status"])
        self.assertEqual({11, 12}, set(answer["candidates"]))
        self.assertEqual(2, api.call_count)
        with patch.object(sources, "flemish_json", side_effect=[document, candidates, {"Tekst": "<p>...</p>"}]):
            with self.assertRaisesRegex(sources.SourceError, "placeholder"):
                sources.get_flemish_article(10, "3.1.", "2026-01-01", article_id=12)


class EuLookupTests(unittest.TestCase):
    def test_consolidated_article_retains_version_and_excludes_other_sections(self):
        xhtml = b"""<html xmlns="http://www.w3.org/1999/xhtml"><body>
        <div id="art_5"><p>Article 5</p><p>Une <em>citation</em> precise.</p></div>
        <div id="art_6"><p>Article 6</p></div></body></html>"""
        with patch.object(sources, "fetch", return_value=xhtml) as fetch:
            answer = sources.get_eu_article("02016r0679-20160504", "5", "fr")
        fetch.assert_called_once_with(
            "https://publications.europa.eu/resource/celex/02016R0679-20160504",
            "application/xhtml+xml",
            "fra",
        )
        self.assertEqual("2016-05-04", answer["consolidation_date"])
        self.assertEqual("Article 5\nUne citation precise.", answer["text"])
        self.assertTrue(answer["source_url"].endswith("#art_5"))

    def test_missing_article_anchor_reports_an_incomplete_lookup(self):
        with patch.object(sources, "fetch", return_value=b"<html><body></body></html>"):
            with self.assertRaisesRegex(sources.SourceError, "article anchor"):
                sources.get_eu_article("32024L1275", "7")


if __name__ == "__main__":
    unittest.main()
