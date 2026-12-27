"""English social footer must link to the English Instagram profile."""
import unittest
from pathlib import Path

from tools.build_english import english_js

ROOT = Path(__file__).resolve().parents[1]
DE_INSTAGRAM = "https://www.instagram.com/ausmalwiese/"
EN_INSTAGRAM = "https://www.instagram.com/ausmalwiese.en/"
FACEBOOK = "https://www.facebook.com/share/1F6tVwJ7QK/"


class EnglishInstagramFooterTests(unittest.TestCase):
    def test_english_social_footer_uses_english_instagram(self):
        source = (ROOT / "js/social-footer.js").read_text(encoding="utf-8")
        # The German source of truth keeps the German profile.
        self.assertIn(f"instagram: \"{DE_INSTAGRAM}\"", source)
        en = english_js("social-footer.js", source)
        self.assertIn(f"instagram: \"{EN_INSTAGRAM}\"", en)
        self.assertNotIn(f"instagram: \"{DE_INSTAGRAM}\"", en)
        # Facebook stays shared between both languages.
        self.assertIn(f"facebook: \"{FACEBOOK}\"", en)


if __name__ == "__main__":
    unittest.main()
