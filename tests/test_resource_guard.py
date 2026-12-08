import unittest
from unittest.mock import patch

from resource_guard import check_resource_budget


class ResourceGuardTests(unittest.TestCase):
    @patch("resource_guard.available_nvidia_vram_gb", return_value=4.5)
    @patch("resource_guard.available_system_ram_gb", return_value=8.0)
    def test_allows_generation_when_free_memory_is_above_floor(self, _ram, _vram):
        result = check_resource_budget(min_free_ram_gb=3.0, min_free_vram_gb=1.25)
        self.assertEqual(result["available_ram_gb"], 8.0)
        self.assertEqual(result["available_vram_gb"], 4.5)

    @patch("resource_guard.available_nvidia_vram_gb", return_value=4.5)
    @patch("resource_guard.available_system_ram_gb", return_value=2.4)
    def test_blocks_when_system_ram_is_too_low(self, _ram, _vram):
        with self.assertRaisesRegex(RuntimeError, "system RAM"):
            check_resource_budget(min_free_ram_gb=3.0, min_free_vram_gb=1.25)

    @patch("resource_guard.available_nvidia_vram_gb", return_value=0.8)
    @patch("resource_guard.available_system_ram_gb", return_value=8.0)
    def test_blocks_when_vram_is_too_low(self, _ram, _vram):
        with self.assertRaisesRegex(RuntimeError, "NVIDIA VRAM"):
            check_resource_budget(min_free_ram_gb=3.0, min_free_vram_gb=1.25)


if __name__ == "__main__":
    unittest.main()
