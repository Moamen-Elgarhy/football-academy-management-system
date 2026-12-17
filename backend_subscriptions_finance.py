import database


def check_fee(fee):
    fee = str(fee).strip()
    if fee.count(".") > 1 or not fee.replace(".", "").isdigit():
        return None
    return round(float(fee), 2)


def player_exists(player_id):
    players, _ = database.select_all_players()
    return any(p[0] == int(player_id) for p in players)


def create_player_subscription(player_id, month, fee, status="Unpaid", discount_percent=0):
    if not player_exists(player_id):
        return False, "Player not found"
    month = str(month).strip()
    if month == "":
        return False, "Subscription Month is required"
    if status not in ("Paid", "Unpaid"):
        return False, "Invalid subscription status"
    fee = check_fee(fee)
    if fee is None:
        return False, "Monthly Fee must be a valid number"
    discount = max(0.0, min(100.0, float(discount_percent)))
    amount = round(fee - fee * discount / 100, 2)
    database.insert_subscription(player_id, month, amount, status)
    return True, "Subscription created"


def mark_paid(player_id, month=None):
    rows, _ = database.update_subscription_status(player_id, "Paid", month)
    return rows > 0


def mark_unpaid(player_id, month=None):
    rows, _ = database.update_subscription_status(player_id, "Unpaid", month)
    return rows > 0


def get_player_subscriptions(player_id):
    records, _ = database.select_subscriptions_by_player(player_id)
    return records


def get_unpaid_subscriptions():
    records, _ = database.select_all_subscriptions()
    return [r for r in records if r[4] == "Unpaid"]


def get_financial_report():
    records, _ = database.select_all_subscriptions()
    paid_amount = sum(r[3] for r in records if r[4] == "Paid")
    unpaid_amount = sum(r[3] for r in records if r[4] != "Paid")
    paid_count = sum(1 for r in records if r[4] == "Paid")
    unpaid_count = len(records) - paid_count
    total = len(records)
    rate = round(paid_count / total * 100, 1) if total else 0
    return {
        "total_records": total,
        "paid_count": paid_count,
        "unpaid_count": unpaid_count,
        "collected_amount": round(paid_amount, 2),
        "pending_amount": round(unpaid_amount, 2),
        "collection_rate": rate,
    }


def get_paid_players():
    records, _ = database.select_paid_players()
    return records
