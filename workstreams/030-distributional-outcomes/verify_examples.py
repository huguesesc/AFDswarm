"""Check the methods card's synthetic example. No project data; stdlib only."""
from fractions import Fraction as F

base = [10, 20, 30, 40]
early, late = [8, 12, 0, 0], [0, 0, 8, 12]

def gini(xs):
    return F(sum(abs(i-j) for i in xs for j in xs), 2*len(xs)*sum(xs))

def concentration(xs):
    # Equal-weight persons already ordered by distinct baseline incomes.
    return 2*sum(F(2*i+1, 2*len(xs))*x for i, x in enumerate(xs))/sum(xs)-1

assert gini(base) == F(1,4)
for pay, expected_share, expected_ci, expected_gini in (
    (early, 1, F(-9,20), F(17,120)), (late, 0, F(11,20), F(3,10)),
):
    assert sum(pay) == 20
    assert sorted(x for x in pay if x) == [8,12]
    assert F(sum(pay[:2]), sum(pay)) == expected_share
    assert concentration(pay) == expected_ci
    assert gini([x+y for x,y in zip(base,pay)]) == expected_gini
assert (F(25,100), F(25+35,100)) == (F(1,4),F(3,5))
print("Synthetic-only example and linkage-share bounds verified.")
