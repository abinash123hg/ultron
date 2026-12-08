import unittest
from media_pipeline import extract_hindi_voiceover, build_srt
from voice_commands import resolve_command


class MediaPipelineTests(unittest.TestCase):
    def test_extracts_hindi_voiceover_section(self):
        script = """HOOK
A new AI tool arrived.
HINDI VOICEOVER:
यह नया एआई टूल काम को आसान बनाता है। इसे आज़माकर देखें।
FACTS TO VERIFY:
Check the official source."""
        self.assertEqual(
            extract_hindi_voiceover(script),
            "यह नया एआई टूल काम को आसान बनाता है। इसे आज़माकर देखें."
        )

    def test_missing_hindi_voiceover_is_rejected(self):
        with self.assertRaises(ValueError):
            extract_hindi_voiceover("Only English script.")

    def test_srt_contains_title_and_hindi_captions(self):
        srt = build_srt("AI News", "पहला वाक्य। दूसरा वाक्य।", 12.0)
        self.assertIn("AI News", srt)
        self.assertIn("पहला वाक्य", srt)
        self.assertIn("-->", srt)

    def test_voice_command_allowlist(self):
        self.assertEqual(resolve_command("open studio"), "studio")
        self.assertEqual(resolve_command("research topics"), "research")
        self.assertIsNone(resolve_command("delete all files"))


if __name__ == "__main__":
    unittest.main()
