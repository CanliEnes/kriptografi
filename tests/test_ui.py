"""
[GRUP 3] Problem 4 (Arayüz) test iskeleti.

Grup 3 implementasyonu tamamlandığında `@unittest.skip` satırını kaldırıp
`python -m unittest tests/test_ui.py` ile doğrulayın.
"""

import unittest

from src.ui import UygulamaArayuzu


@unittest.skip("Grup 3 implementasyonu tamamlandığında bu satırı kaldırın.")
class TestUI(unittest.TestCase):
    def test_ui_sinifi_mevcut(self) -> None:
        self.assertTrue(callable(UygulamaArayuzu))


if __name__ == "__main__":
    unittest.main()
