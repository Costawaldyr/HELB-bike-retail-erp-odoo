from odoo.tests import TransactionCase, tagged

from ..demo_stores import ensure_demo_stores, find_central_warehouse


@tagged("post_install", "-at_install")
class TestDemoStores(TransactionCase):
    def _network(self, name):
        company = self.env["res.company"].create({"name": name})
        warehouse_model = self.env["stock.warehouse"].with_company(company)
        central = warehouse_model.search([("company_id", "=", company.id)], limit=1)
        if not central:
            central = warehouse_model.create({"name": "Central", "code": "CEN", "company_id": company.id})
        first = warehouse_model.create({
            "name": "Magasin Bruxelles - Démo", "code": "BDEMO", "company_id": company.id,
        })
        return company, central, first

    def test_create_and_repeat_without_duplicates(self):
        company, central, first = self._network("Demo store test A")
        self.assertEqual(find_central_warehouse(self.env, company, first), central)
        stores, created = ensure_demo_stores(self.env, company, first, central, "demo_stores_test_a")
        self.assertEqual(created, 9)
        self.assertEqual(len(stores), 10)
        repeated, created = ensure_demo_stores(self.env, company, first, central, "demo_stores_test_a")
        self.assertEqual(created, 0)
        self.assertEqual(stores, repeated)
        self.assertTrue(all(central in store.resupply_wh_ids for store in stores))

    def test_reuses_old_codes_and_rejects_duplicate_networks(self):
        company, central, first = self._network("Demo store test B")
        legacy = self.env["stock.warehouse"].with_company(company).create({
            "name": "Magasin 02 - Démo", "code": "BDS02", "company_id": company.id,
        })
        stores, created = ensure_demo_stores(self.env, company, first, central, "demo_stores_test_b")
        self.assertEqual(created, 8)
        self.assertIn(legacy, stores)
        self.assertEqual(self.env.ref("demo_stores_test_b.store_02"), legacy)
        self.env["stock.warehouse"].with_company(company).create({
            "name": "Magasin Anvers - Démo", "code": "BD02", "company_id": company.id,
        })
        with self.assertRaises(RuntimeError), self.env.cr.savepoint():
            ensure_demo_stores(self.env, company, first, central, "demo_stores_test_b")
