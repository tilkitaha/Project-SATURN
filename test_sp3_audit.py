import unittest
from pathlib import Path

from sp3_audit import audit


class Sp3AuditChecks(unittest.TestCase):
    def setUp(self):
        self.here = Path(__file__).parent

    def test_pinned_sources_are_explicitly_excerpts(self):
        code = audit(self.here / "source/COD0MGXFIN_20211180000_01D_05M_ORB.SP3")
        grgs = audit(self.here / "source/grg21553.sp3")
        self.assertEqual((code["header_epochs"], code["body_epochs"]), (289, 73))
        self.assertEqual((grgs["header_epochs"], grgs["body_epochs"]), (288, 55))
        self.assertFalse(code["complete_daily"])
        self.assertFalse(grgs["complete_daily"])
        self.assertTrue(code["contiguous"])
        self.assertTrue(grgs["contiguous"])

    def test_selected_satellites_and_metadata(self):
        result = audit(self.here / "source/COD0MGXFIN_20211180000_01D_05M_ORB.SP3")
        self.assertEqual(result["interval_s"], 300.)
        self.assertEqual(result["first_utc"], "2021-04-28T18:00:00")
        self.assertEqual(result["last_utc"], "2021-04-29T00:00:00")
        self.assertEqual(result["selected"], ["G01", "G02", "G03", "G05"])

    def test_rejects_bad_eof(self):
        source = self.here / "source/COD0MGXFIN_20211180000_01D_05M_ORB.SP3"
        broken = self.here / "_sp3_audit_bad.sp3"
        try:
            broken.write_text(source.read_text().replace("EOF\n", ""))
            with self.assertRaises(ValueError):
                audit(broken)
        finally:
            broken.unlink(missing_ok=True)
