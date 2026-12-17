from datetime import date
import database
from backend_subscriptions_finance import get_financial_report


def check_date(date_text):
    parts = str(date_text).strip().split("-")
    if len(parts) != 3 or len(parts[0]) != 4 or len(parts[1]) != 2 or len(parts[2]) != 2:
        return False
    return all(part.isdigit() for part in parts)


def player_exists(player_id):
    players, _ = database.select_all_players()
    return any(p[0] == int(player_id) for p in players)


def age_group(age):
    if age <= 8:
        return "U-8 (Kids)"
    if age <= 12:
        return "U-12 (Juniors)"
    if age <= 16:
        return "U-16 (Youth)"
    if age <= 20:
        return "U-20 (Olympic)"
    return "First Team (21+)"


def record_attendance(player_id, attendance_date, status, overwrite_existing=False):
    if not player_exists(player_id) or status not in ("Present", "Absent") or not check_date(attendance_date):
        return False
    record, _ = database.get_attendance_by_player_and_date(player_id, attendance_date)
    if record is not None:
        if overwrite_existing:
            rows, _ = database.update_attendance_status(record[0], status)
            return rows > 0
        return False
    database.insert_attendance(player_id, attendance_date, status)
    return True


def record_bulk_attendance(attendance_records, attendance_date=None, overwrite_existing=False):
    if attendance_date is None:
        attendance_date = date.today().isoformat()
    if not check_date(attendance_date):
        return False, "Date must follow YYYY-MM-DD format"
    saved = sum(1 for pid, st in attendance_records if record_attendance(pid, attendance_date, st, overwrite_existing))
    return True, f"Saved {saved} attendance records"


def get_player_attendance_summary(player_id):
    records, _ = database.select_attendance_by_player(player_id)
    present = sum(1 for r in records if r[3] == "Present")
    absent = len(records) - present
    total = len(records)
    rate = round(present / total * 100, 1) if total else 0
    return {
        "player_id": player_id,
        "present": present,
        "absent": absent,
        "total_sessions": total,
        "attendance_rate": rate,
    }


def get_players_by_age_group():
    players, _ = database.select_all_players()
    groups = {}
    for player in players:
        grp = age_group(player[2])
        groups[grp] = groups.get(grp, 0) + 1
    return groups


def get_academy_dashboard_stats():
    players, _ = database.select_all_players()
    total = len(players)
    avg_age = round(sum(p[2] for p in players) / total, 1) if total else 0
    return {
        "total_players": total,
        "average_age": avg_age,
        "age_groups": get_players_by_age_group(),
        "finance": get_financial_report(),
    }
