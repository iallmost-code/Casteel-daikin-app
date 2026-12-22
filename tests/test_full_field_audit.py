"""Regression tests for field faults and reference routes."""
from pathlib import Path
import unittest
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]

class FullFieldAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = sync_playwright().start()
        cls.b = cls.p.chromium.launch()

    @classmethod
    def tearDownClass(cls):
        cls.b.close()
        cls.p.stop()

    def setUp(self):
        self.g = self.b.new_page(viewport={"width": 390, "height": 844})
        self.errors = []
        self.g.on("pageerror", lambda e: self.errors.append(str(e)))
        self.g.goto((ROOT / "index.html").as_uri())
        self.g.set_default_timeout(4500)

    def tearDown(self):
        self.g.close()
        self.assertEqual(self.errors, [])

    def test_numeric_thermostat_code_opens_exact_row(self):
        g = self.g
        g.locator("#global-search").fill("54")
        hit = g.locator("#inline .open").first
        self.assertTrue(hit.is_visible())
        hit.click()
        self.assertTrue(g.locator("tr.codehit").is_visible())
        self.assertIn("54", g.locator("tr.codehit").inner_text())

    def test_underscored_dfve_code_and_corrective_action(self):
        g = self.g
        g.locator("#global-search").fill("E77")
        hit = g.locator("#inline .open").filter(has_text="DFVE").first
        self.assertTrue(hit.is_visible())
        hit.click()
        self.assertTrue(g.locator("tr.codehit").is_visible())
        row = g.locator("tr.codehit").inner_text()
        self.assertRegex(row, r"E_?77|77\*")

    def test_reference_modal_uses_its_own_query(self):
        g = self.g
        g.set_viewport_size({"width":1440,"height":1000})
        g.locator('#view [data-mode="Reference library"]').click()
        g.locator("#query").fill("AMST36CU1300")
        g.locator("#list [data-model]").click()
        self.assertEqual(g.locator("#eu-query").input_value(), "AMST36CU1300")
        self.assertTrue(g.locator("#eu-workspace").is_visible())

    def test_reference_modal_fault_opens_exact_row(self):
        g = self.g
        g.set_viewport_size({"width":1440,"height":1000})
        g.locator('#view [data-mode="Reference library"]').click()
        g.locator("#query").fill("EA1")
        g.locator("#list .open").filter(has_text="DR80TC").first.click()
        self.assertTrue(g.locator("tr.codehit").is_visible())
        self.assertIn("EA1", g.locator("tr.codehit").inner_text())

    def test_verified_bulletins_present(self):
        for id in ("0077", "0078", "0092", "0094"):
            with self.subTest(bulletin=id):
                card = self.g.locator("#tsb-c-gn-ot-"+id)
                self.assertEqual(card.count(), 1)
                self.assertEqual(card.locator('a[href^="https://"]').count(), 1)

    def test_every_primary_tool_reachable_on_phone(self):
        g = self.g
        for width in (360, 390):
            g.set_viewport_size({"width": width, "height": 844})
            for name in ("fault", "air", "charge", "compressor", "zoning",
                         "models", "dip", "wiring", "catalog", "sources"):
                with self.subTest(width=width, tool=name):
                    g.locator(f'aside [data-page="{name}"]').click()
                    if name == "wiring":
                        self.assertIn("Wiring", g.locator("#view h1").inner_text())
                    else:
                        self.assertTrue(g.locator("#page-" + name).is_checked())
                        self.assertGreater(g.locator("main .section-block:visible").count(), 0)

    def test_no_duplicate_ids_or_bookmark_identities(self):
        g = self.g
        ids = g.locator("[id]").evaluate_all("es=>es.map(e=>e.id)")
        self.assertEqual(len(ids), len(set(ids)))
        cards = g.locator(".ref-card").evaluate_all("""es=>es.map(e=>e.closest('.section-block')?.id+'|'+e.querySelector('.fault-platform-label,summary span,.card-header-static span,summary,.card-header-static')?.textContent.trim())""")
        self.assertEqual(len(cards), len(set(cards)))

    def test_furnace_fault_rows_include_updated_diagnostic_checks(self):
        for code, bulletin in (("EEE", "0078"), ("EAF", "0077")):
            rows = self.g.locator("#sec-fault-codes tr").evaluate_all(
                """(rs,code)=>rs.filter(r=>r.cells[1]?.textContent.trim()===code).map(r=>r.textContent)""", code)
            self.assertGreater(len(rows), 0)
            for row in rows:
                self.assertIn(bulletin, row)

    def test_numeric_and_letter_aliases_find_same_outdoor_fault(self):
        g = self.g
        for code in ("30", "E30", "54", "E_E5", "EEE", "EAF"):
            with self.subTest(code=code):
                g.locator('aside [data-page="start"]').click()
                g.locator("#global-search").fill(code)
                hit = g.locator("#inline .open[data-row]").first
                self.assertTrue(hit.is_visible())
                self.assertGreater(hit.locator(".fault-preview").count(), 0)
                hit.click()
                self.assertTrue(g.locator("tr.codehit").is_visible())

    def test_non_fault_menu_labels_are_not_indexed_as_faults(self):
        g = self.g
        for query in ("NONE", "OFF"):
            g.locator("#global-search").fill(query)
            self.assertFalse(g.locator("#inline").is_visible())

    def test_offline_worker_is_stamped_for_actual_public_assets(self):
        # Cloudflare serves checked-in files directly (no build command).
        import hashlib
        import re
        worker = (ROOT / "sw.js").read_text()
        digest = hashlib.sha256()
        digest.update(re.sub(r"const CACHE='[^']+';", "const CACHE='RELEASE';", worker).encode())
        for name in ("index.html", "manifest.webmanifest", "icons/guide-192.png", "icons/guide-512.png"):
            digest.update(name.encode())
            digest.update((ROOT / name).read_bytes())
        self.assertIn("daikin-guide-" + digest.hexdigest()[:16], worker)
