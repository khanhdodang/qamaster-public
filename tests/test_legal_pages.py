"""Offline regression checks for App Store / Play legal and help pages."""
from html.parser import HTMLParser
from pathlib import Path
import sys
import unittest
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from render_legal_pages import PAGES, render  # noqa: E402


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.text = []
        self.headings = 0
        self.main = 0
        self.lang = None
        self.stack = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "html":
            self.lang = attrs.get("lang")
        elif tag == "h1":
            self.headings += 1
        elif tag == "main":
            self.main += 1
        if tag in ("a", "link"):
            self.links.append(attrs.get("href", ""))
        if tag not in {"meta", "link", "br", "img", "hr", "input"}:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if not self.stack or self.stack.pop() != tag:
            raise AssertionError(f"Unbalanced HTML: {tag}")

    def handle_data(self, data):
        self.text.append(data)


class LegalPages(unittest.TestCase):
    def source(self, page):
        return (ROOT / "md" / f"{page}.md").read_text(encoding="utf-8")

    def test_all_canonical_pages_and_public_mirrors_are_identical(self):
        for page in PAGES:
            with self.subTest(page=page):
                expected = render(page, self.source(page))
                self.assertEqual((ROOT / f"{page}.html").read_text(encoding="utf-8"), expected)
                self.assertEqual((ROOT / "html" / f"{page}.html").read_text(encoding="utf-8"), expected)

    def test_html_structure_and_relative_links_resolve(self):
        for folder in (ROOT, ROOT / "html"):
            for page in PAGES:
                path = folder / f"{page}.html"
                with self.subTest(path=path.relative_to(ROOT)):
                    parser = PageParser()
                    parser.feed(path.read_text(encoding="utf-8"))
                    parser.close()
                    self.assertEqual(parser.stack, [])
                    self.assertEqual(parser.headings, 1)
                    self.assertEqual(parser.main, 1)
                    self.assertEqual(parser.lang, "en")
                    for href in parser.links:
                        self.assertTrue(href)
                        url = urlsplit(href)
                        if not url.scheme and not url.netloc:
                            self.assertTrue((folder / unquote(url.path)).exists(), href)

    def test_privacy_explains_actual_store_data_and_choices(self):
        policy = self.source("privacy")
        for required in (
            "Android and iOS", "store.qamaster", "Apple App Store In-App Purchase (StoreKit)",
            "Google Play Billing", "https://www.apple.com/legal/privacy/data/en/app-store/",
            "https://policies.google.com/privacy", "off by default", "does not automatically upload",
            "does not retain raw signed transactions", "no QA Masterclass account-based cloud sync",
            "password-based encryption", "GitHub Pages", "Retention and security",
            "withdrawal of consent", "data-deletion.md", "mailto:khanhdo.pmp@gmail.com",
        ):
            self.assertIn(required, policy)
        self.assertNotIn("QA Masterclass Android app (store.qamaster)", policy)

    def test_advertising_disclosure_is_conditional_and_preserves_free_learning(self):
        policy = self.source("privacy")
        for required in ("Google Mobile Ads (AdMob)", "User Messaging Platform",
                         "non-personalized ads", "this does not mean",
                         "IP addresses", "device or app identifiers",
                         "Ad Privacy Options", "excluded from portable learning backups",
                         "https://developers.google.com/admob/android/privacy/play-data-disclosure"):
            self.assertIn(required, policy)
        for page in ("privacy", "terms", "faq"):
            self.assertIn("legacy", self.source(page))
            self.assertIn("free", self.source(page).lower())
        self.assertIn("no cash value", self.source("terms"))
        self.assertIn("does not itself delete records held by Google", self.source("data-deletion"))

    def test_terms_cover_both_stores_and_preserve_eula(self):
        terms = self.source("terms")
        for required in (
            "Monthly and yearly", "Auto-renewing subscriptions", "before that deadline",
            "https://apps.apple.com/account/subscriptions",
            "https://play.google.com/store/account/subscriptions",
            "does not automatically cancel", "Restore Purchases", "at most 72 hours",
            "cannot be moved between Apple and Google Play", "https://reportaproblem.apple.com/",
            "https://support.google.com/googleplay/answer/2479637",
            "https://www.apple.com/legal/internet-services/itunes/dev/stdeula/",
            "supplement, not replace", "applicable consumer protection law",
        ):
            self.assertIn(required, terms)

    def test_deletion_does_not_claim_uninstall_cancels_billing_or_wipes_secure_storage(self):
        data = self.source("data-deletion")
        for required in (
            "Delete App", "Offloading the app keeps", "secure storage may persist",
            "Clear data", "Delete Statistics", "system-managed copies",
            "does not cancel a subscription", "https://apps.apple.com/account/subscriptions",
            "https://play.google.com/store/account/subscriptions", "older connected",
        ):
            self.assertIn(required, data)

    def test_support_and_faq_offer_platform_specific_help(self):
        for page in ("support", "faq"):
            content = self.source(page)
            for required in ("Restore Purchases", "Apple", "Google Play", "subscriptions",
                             "https://apps.apple.com/account/subscriptions",
                             "https://play.google.com/store/account/subscriptions"):
                self.assertIn(required, content, page)
        self.assertIn("No trial", self.source("terms"))
        self.assertIn("no trial or discount is guaranteed", self.source("faq"))


if __name__ == "__main__":
    unittest.main()
