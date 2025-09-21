# tests/test_scraper.py
import unittest
from scraper.profile_scraper import scrape_public_profile
import playwright

class TestProfileScraper(unittest.TestCase):
    def test_valid_linkedin(self):
        result = scrape_public_profile("https://www.linkedin.com/in/ivanhzhao")
        self.assertIn("name", result)
        self.assertIn("linkedin", result)
        self.assertTrue(result["linkedin"].startswith("https://"))

    def test_fake_linkedin(self):
        result = scrape_public_profile("https://www.linkedin.com/in/nonexistent-profile-xyz")
        self.assertEqual(result["name"], "Unknown")

if __name__ == '__main__':
    unittest.main()
