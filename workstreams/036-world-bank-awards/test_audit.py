"""Offline tests. From this directory: python3 -m unittest -v test_audit"""
import json
from pathlib import Path
import unittest

from audit import report


class AwardAudit(unittest.TestCase):
    def setUp(self):
        self.pid = "P500625"
        self.row = {
            "project_id": self.pid, "borrower_contract_reference_number": "Lot X",
            "wb_contract_number":"12", "supplier_id":"A",
            "supplier_contract_amount_usd":50, "contract_signing_date":"01-Jun-2025",
            "as_of_date":"21-Dec-2026", "fiscal_year":2025, "review_type":"Post",
        }

    def test_one_contract_two_supplier_allocations_not_two_contracts(self):
        x = report(self.pid, {"count":2, "data":[self.row,dict(self.row, supplier_id="B")]})
        self.assertEqual((x["rows"], x["unique_bank_contracts_nonmissing"],
            x["repeated_contracts_equal_nonmissing_amounts"], x["excess_identical_full_rows"]), (2,1,1,0))

    def test_multiple_awards_one_ref_not_a_dedup_key(self):
        x = report(self.pid, {"count":2,"data":[self.row,dict(self.row, wb_contract_number="13",
            borrower_contract_reference_number="  lot   x  ")]})
        self.assertEqual((x["borrower_refs_linking_multiple_bank_contracts"],x["unique_bank_contracts_nonmissing"]), (1,2))

    def test_partial_count_rejected(self):
        with self.assertRaises(AssertionError): report(self.pid, {"count":2, "data":[self.row]})

    def test_mixed_projects_rejected(self):
        with self.assertRaises(AssertionError): report("P156505", {"count":1, "data":[self.row]})

    def test_missing_required_field_rejected(self):
        bad = dict(self.row)
        del bad["supplier_id"]
        with self.assertRaises(AssertionError): report(self.pid, {"count":1,"data":[bad]})

    def test_missing_data_preserved(self):
        x = report(self.pid, {"count":1, "data":[dict(self.row,wb_contract_number="",supplier_id=None,
            supplier_contract_amount_usd=None,contract_signing_date=None)]})
        self.assertEqual((x["missing_bank_id"],x["missing_supplier_id"],x["missing_usd_amount"],x["missing_signing_date"]), (1,1,1,1))

    def test_archived_snapshot(self):
        obj=json.loads(Path(__file__).with_name("snapshot.json").read_text())
        self.assertEqual((obj["unfiltered_count"],obj["negative_count"]), (303259,0))
        self.assertEqual(set(obj["projects"]),{"P156505","P500625"})
        for project in obj["projects"]:
            control=obj["bare_param_controls"][project]
            self.assertTrue(control["count_matches_unfiltered"] and control["first_rows_match_unfiltered"])
            self.assertFalse(control["all_rows_match_requested_id"])
        x,y=obj["projects"]["P500625"],obj["projects"]["P156505"]
        self.assertEqual((x["rows"],x["unique_bank_contracts_nonmissing"],x["unique_borrower_refs_nonmissing"]),(35,34,27))
        self.assertEqual((y["rows"],y["unique_bank_contracts_nonmissing"],y["unique_borrower_refs_nonmissing"]),(38,38,38))
        self.assertTrue(y["public_plan_spotcheck"]["all_award_dates_equal_plan"])
