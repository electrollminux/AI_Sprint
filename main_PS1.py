from collections import defaultdict
from dataclasses import dataclass
import heapq


@dataclass
class Expense:
    payer: str
    amount: float                       # Amount in rupees (e.g., 250.0 or 100)
    shares: dict[str, float]            # participant -> weight (for "weight") or exact rupees (for "exact")
    split_type: str = "weight"          # "weight" (covers equal & unequal ratios) or "exact"


def rupees2paise(amount: float) -> int:
    return int(round(amount * 100))


def format_rupees(paise: int) -> str:
    if paise % 100 == 0:
        return str(paise // 100)
    return f"{paise / 100:.2f}"


def calculate_balances(expenses: list[Expense]) -> dict[str, int]:
    """Return net balance per person in paise (+ve = owed, -ve = owes)."""
    balances: dict[str, int] = defaultdict(int)

    for exp in expenses:
        total_paise = rupees2paise(exp.amount)
        balances[exp.payer] += total_paise

        if exp.split_type == "exact":
            exact_shares = {p: rupees2paise(v) for p, v in exp.shares.items()}
            if sum(exact_shares.values()) != total_paise:
                raise ValueError(f"Exact shares do not sum to {exp.amount} for payer {exp.payer}")
            for person, share_paise in exact_shares.items():
                balances[person] -= share_paise

        elif exp.split_type == "weight":
            total_weight = sum(exp.shares.values())
            if total_weight <= 0:
                raise ValueError("Total weight must be positive")

            allocated = 0
            # Sort participants for deterministic remainder distribution
            participants = sorted(exp.shares.keys())
            raw_shares = {}
            for person in participants:
                share = int(total_paise * exp.shares[person] // total_weight)
                raw_shares[person] = share
                allocated += share

            remainder = total_paise - allocated
            for i in range(remainder):
                raw_shares[participants[i]] += 1

            for person, share_paise in raw_shares.items():
                balances[person] -= share_paise

        else:
            raise ValueError(f"Unsupported split_type: {exp.split_type}")

    return dict(balances)


def settle_greedy(expenses: list[Expense]) -> list[str]:
    """Settle expenses using a greedy max-heap baseline."""
    balances = calculate_balances(expenses)

    debtors = []    # (negative_balance, person) -> largest debt pops first
    creditors = []  # (-positive_balance, person) -> largest credit pops first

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


# --- Example Usage ---
if __name__ == "__main__":
    expenses = [
        # Uneven division: Rs. 100 split equally among A, B, C
        Expense(payer="A", amount=1000, shares={"A": 1, "B": 1, "C": 1}, split_type="weight"),
        # Payer not in shares + unequal weights: B pays Rs. 300 for A (2 parts) and C (1 part)
        Expense(payer="B", amount=300, shares={"A": 2, "C": 1}, split_type="weight"),
        # Exact shares: C pays Rs. 250 for A (150) and B (100)
        Expense(payer="C", amount=250, shares={"A": 150, "B": 100}, split_type="exact"),
    ]

    for line in settle_greedy(expenses):
        print(line)