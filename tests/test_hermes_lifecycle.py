import json
import unittest

from scripts.hermes_lifecycle import PLUGIN, installed_status, plugin_inventory


class InventoryTests(unittest.TestCase):
    managed = {'name': 'managed-example', 'status': 'enabled', 'source': 'catalog:official@deadbeef'}

    def setUp(self):
        self.baseline = plugin_inventory(json.dumps([self.managed]))

    def target(self, status):
        return {'name': PLUGIN, 'status': status, 'source': 'git'}

    def test_lifecycle_preserves_unrelated_entries(self):
        for status in ('not enabled', 'enabled', 'disabled'):
            installed_status(json.dumps([self.target(status), self.managed]), self.baseline, status)
        installed_status(json.dumps([self.managed]), self.baseline, None)

    def test_unexpected_target_or_baseline_changes_fail(self):
        for rows, expected in (
            ([self.managed, self.target('enabled')], None),
            ([self.managed], 'enabled'),
            ([self.managed, self.target('not enabled')], 'enabled'),
            ([self.target('enabled')], 'enabled'),
            ([{**self.managed, 'status': 'disabled'}, self.target('enabled')], 'enabled'),
            ([self.managed, {'name': 'new-plugin'}, self.target('enabled')], 'enabled'),
        ):
            with self.subTest(rows=rows, expected=expected), self.assertRaises(RuntimeError):
                installed_status(json.dumps(rows), self.baseline, expected)

    def test_duplicate_and_malformed_list_fail_closed(self):
        for value in ({}, [None], [{}], [{'name': 1}], [self.managed, self.managed]):
            with self.subTest(value=value), self.assertRaises(ValueError):
                plugin_inventory(json.dumps(value))
