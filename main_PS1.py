from dataclasses import dataclass
from decimal import Decimal
import heapq

@dataclass
class Expense:
    payer: str
    amount: Decimal          # e.g., Decimal("250.00")
    shares: dict[str, int]   # participant -> weight or exact paise
    split_type: str = "weight"  # "equal", "exact", or "weight"

def format_rupees(paise: int) -> str:
    """Format integer paise as a clean rupee string (e.g., 25000 -> '250', 25050 -> '250.50')."""
    if paise % 100 == 0:
        return str(paise // 100)
    return f"{paise / 100:.2f}"

def settle_greedy(balances: dict[str, int]) -> list[str]:
    """
    Settle net balances (in paise) using a greedy max-heap approach.
    Positive balance = owed money (creditor).
    Negative balance = owes money (debtor).
    """
    debtors = []    # min-heap of (negative_balance, person) -> largest debt first
    creditors = []  # min-heap of (-positive_balance, person) -> largest credit first

    for person, balance in balances.items():
        if balance < 0:
            heapq.heappush(debtors, (balance, person))
        elif balance > 0:
            heapq.heappush(creditors, (-balance, person))

    transactions = []

    while debtors and creditors:
        neg_debt, debtor = heapq.heappop(debtors)
        neg_credit, creditor = heapq.heappop(creditors)

        debt = -neg_debt
        credit = -neg_credit
        settled = min(debt, credit)

        transactions.append(f"{debtor} pays {creditor} Rs. {format_rupees(settled)}")

        if debt > settled:
            heapq.heappush(debtors, (-(debt - settled), debtor))
        if credit > settled:
            heapq.heappush(creditors, (-(credit - settled), creditor))

    return transactions

# Example: A owes Rs. 250, B is owed Rs. 150, C is owed Rs. 100
sample_balances = {"A": -25000, "B": 15000, "C": 10000}
print(settle_greedy(sample_balances))
# Output: ['A pays B Rs. 150', 'A pays C Rs. 100']