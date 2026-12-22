"""Workstream 028. Synthetic amounts in whole currency units, not project data.
Run: python3 accounting_fixture.py. No third-party packages or network.
"""
from dataclasses import dataclass, replace
import unittest


@dataclass(frozen=True)
class Unit:
    name: str
    output_basic: int
    imported: int                 # imports at matched border/service valuation
    resident_inputs: tuple       # (supplier, basic value allocated to project)
    product_taxes_inputs: int    # net taxes at this tier only
    wages: int
    employer_contributions: int
    gross_surplus: int
    gross_mixed_income: int
    other_net_production_taxes: int

    def gva(self):
        return (self.output_basic - self.imported - self.product_taxes_inputs
                - sum(v for _, v in self.resident_inputs))

    def income(self):
        return (self.wages + self.employer_contributions + self.gross_surplus
                + self.gross_mixed_income + self.other_net_production_taxes)


def reconcile(units, final_basic, final_net_product_taxes):
    """Known allocated producers only. An untraced purchased input stays unresolved.
    Final_basic maps seller to unique final basic-price demand. Toy has no direct
    final imports. Shared supplier output must equal all project-specific uses.
    """
    by_id = {u.name: u for u in units}
    if len(by_id) != len(units):
        raise ValueError("duplicate producer")
    uses = dict(final_basic)
    for unit in units:
        if unit.gva() != unit.income():
            raise ValueError("unreconciled income account: " + unit.name)
        for supplier, amount in unit.resident_inputs:
            uses[supplier] = uses.get(supplier, 0) + amount
    for name, unit in by_id.items():
        if unit.output_basic != uses.get(name, 0):
            raise ValueError("output not matched to project uses: " + name)
    known_va = sum(u.gva() for u in units)
    imports = sum(u.imported for u in units)
    tax = sum(u.product_taxes_inputs for u in units) + final_net_product_taxes
    unresolved = sum(amt for name, amt in uses.items() if name not in by_id)
    purchaser = sum(final_basic.values()) + final_net_product_taxes
    if purchaser != known_va + imports + tax + unresolved:
        raise ValueError("unreconciled final use")
    return purchaser, known_va, imports, tax, unresolved


def origin(known_va, imports, returned, external_taxes, unresolved):
    """Complete import decomposition in this fixture only; None = unavailable."""
    if unresolved or returned is None or external_taxes is None:
        return None
    return known_va + returned, imports - returned - external_taxes


PRIME = Unit("prime",112,40,(("sub",30),("distributor",8)),4,18,3,8,0,1)
SUB = Unit("sub",30,20,(),0,4,1,0,5,0)
DIST = Unit("distributor",8,2,(),0,3,1,2,0,0)
ALL = [PRIME, SUB, DIST]


class ContractAccounts(unittest.TestCase):
    def test_original_006(self):
        prime = replace(PRIME,output_basic=100,resident_inputs=(("sub",30),),
                        product_taxes_inputs=0)
        self.assertEqual(reconcile([prime,SUB],{"prime":100},0),(100,40,60,0,0))

    def test_tax_margin_and_cash(self):
        cost,va,imports,tax,unknown = reconcile(ALL,{"prime":112},4)
        self.assertEqual((cost,va,imports,tax,unknown),(116,46,62,8,0))
        self.assertEqual(cost + 9,125)     # gross invoiced, incl. deductible VAT
        self.assertEqual(cost + 9 - 5,120) # cash now, 5 unpaid retention
        self.assertEqual(tuple(sum(getattr(x,k) for x in ALL) for k in
                         ("wages","employer_contributions","gross_surplus",
                          "gross_mixed_income","other_net_production_taxes")),
                         (25,5,10,5,1))

    def test_import_content(self):
        self.assertEqual(origin(46,62,5,0,0),(51,57))
        self.assertEqual(origin(46,62,5,2,0),(51,55))
        self.assertIsNone(origin(46,62,None,0,0))

    def test_missing_tier_is_not_domestic_income_or_zero(self):
        self.assertEqual(reconcile([PRIME,DIST],{"prime":112},4),(116,36,42,8,30))
        self.assertIsNone(origin(36,42,5,0,30))

    def test_no_double_shock(self):
        with self.assertRaisesRegex(ValueError,"project uses"):
            reconcile(ALL,{"prime":112,"sub":30},4)

    def test_signed_deficit_allowed(self):
        loss = replace(SUB,imported=32,gross_mixed_income=-7)
        self.assertEqual(loss.gva(),-2)
        self.assertEqual(reconcile([PRIME,loss,DIST],{"prime":112},4),(116,34,74,8,0))

    def test_income_mismatch_fails(self):
        with self.assertRaisesRegex(ValueError,"income account"):
            reconcile([replace(PRIME,wages=27),SUB,DIST],{"prime":112},4)


if __name__ == "__main__":
    unittest.main(verbosity=2)
