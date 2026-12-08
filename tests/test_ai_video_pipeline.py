import unittest
from ai_video_pipeline import build_visual_prompt


class AIVideoPromptTests(unittest.TestCase):
    def test_prompt_requests_vertical_video_and_no_text(self):
        prompt = build_visual_prompt("AI assistants", "A new assistant can automate routine tasks.")
        self.assertIn("vertical 9:16", prompt)
        self.assertIn("No captions", prompt)
        self.assertIn("AI assistants", prompt)

    def test_prompt_removes_source_urls(self):
        prompt = build_visual_prompt("AI news", "Read more at https://example.com/story")
        self.assertNotIn("https://example.com/story", prompt)


if __name__ == "__main__":
    unittest.main()
