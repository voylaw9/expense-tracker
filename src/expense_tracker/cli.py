from __future__ import annotations

import argparse
import sys
from datetime import date
from typing import Optional

from .logic import (
    add_expense,
    delete_expense,
    format_cents,
    list_expenses,
    parse_amount_to_cents,
    total_cents,
    total_cents_for_month,
    update_expense,
)
from .storage import load_data, save_data


def _valid_date(s: str) -> str:
    try:
        date.fromisoformat(s)
        return s
    except ValueError as _err:
        # Suppress chained traceback context for cleaner CLI error
        raise argparse.ArgumentTypeError("Date must be YYYY-MM-DD") from None


def _valid_month(s: str) -> int:
    try:
        m = int(s)
    except ValueError as _err:
        raise argparse.ArgumentTypeError("Month must be an integer 1-12") from None
    if not (1 <= m <= 12):
        raise argparse.ArgumentTypeError("Month must be 1-12")
    return m


def _print_table(rows, headers):
    if rows:
        widths = [
            max(len(str(x)) for x in col)
            for col in zip(headers, *rows, strict=False)  # explicit strict= for Ruff B905
        ]
    else:
        widths = [len(h) for h in headers]

    def fmt_row(r):
        return "  ".join(str(v).ljust(w) for v, w in zip(r, widths, strict=False))  # Ruff B905

    print(fmt_row(headers))
    if rows:
        for r in rows:
            print(fmt_row(r))


def cmd_add(args: argparse.Namespace) -> int:
    try:
        amount_cents = parse_amount_to_cents(args.amount)
    except Exception as e:  # noqa: BLE001 keep broad for CLI UX
        print(f"Error: {e}", file=sys.stderr)
        return 1
    try:
        d = load_data()
        exp = add_expense(
            d,
            description=args.description,
            amount_cents=amount_cents,
            date_iso=args.date,
            category=args.category,
        )
        save_data(d)
        print(f"Added #{exp.id}: {exp.date} {exp.description} {format_cents(exp.amount_cents)}")
        return 0
    except Exception as e:  # noqa: BLE001
        print(f"Error: {e}", file=sys.stderr)
        return 1


def cmd_list(args: argparse.Namespace) -> int:
    d = load_data()
    expenses = list_expenses(d)

    def cat_eq(e_cat: Optional[str]) -> bool:
        if not args.category:
            return True
        return (e_cat or "").lower() == args.category.lower()

    rows = []
    for e in expenses:
        if not cat_eq(e.category):
            continue
        rows.append([e.id, e.date, e.description, e.category or "-", format_cents(e.amount_cents)])

    _print_table(rows, headers=["ID", "Date", "Description", "Category", "Amount"])
    if rows:
        total = sum(e.amount_cents for e in expenses if cat_eq(e.category))
        print("-" * 51)
        label = f"Total ({args.category})" if args.category else "Total"
        print(label.ljust(45) + format_cents(total).rjust(6))
    return 0


def cmd_summary(args: argparse.Namespace) -> int:
    d = load_data()
    expenses = list_expenses(d)
    if args.month is None:
        tot = total_cents(expenses)
        print(f"Total spent: {format_cents(tot)}")
    else:
        yr = date.today().year
        tot = total_cents_for_month(expenses, args.month, yr)
        print(f"Total spent in {yr}-{args.month:02d}: {format_cents(tot)}")
    return 0


def cmd_update(args: argparse.Namespace) -> int:
    d = load_data()
    kw = {}
    if args.amount is not None:
        try:
            kw["amount_cents"] = parse_amount_to_cents(args.amount)
        except Exception as e:  # noqa: BLE001
            print(f"Error: {e}", file=sys.stderr)
            return 1
    if args.date is not None:
        kw["date_iso"] = args.date
    if args.description is not None:
        kw["description"] = args.description
    if args.category is not None:
        kw["category"] = args.category
    exp = update_expense(d, args.id, **kw)
    if not exp:
        print(f"Error: ID {args.id} not found", file=sys.stderr)
        return 1
    save_data(d)
    print(f"Updated #{args.id}")
    return 0


def cmd_delete(args: argparse.Namespace) -> int:
    d = load_data()
    ok = delete_expense(d, args.id)
    if not ok:
        print(f"Error: ID {args.id} not found", file=sys.stderr)
        return 1
    save_data(d)
    print(f"Deleted #{args.id}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="expense-tracker",
        description="Track expenses in a JSON file.",
    )
    sub = p.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Add an expense")
    p_add.add_argument("-d", "--description", required=True)
    p_add.add_argument("-a", "--amount", required=True, help="Amount in pounds, e.g. 12.50")
    p_add.add_argument(
        "--date",
        type=_valid_date,
        default=date.today().isoformat(),
        help="YYYY-MM-DD (default: today)",
    )
    p_add.add_argument("-c", "--category")
    p_add.set_defaults(func=cmd_add)

    p_list = sub.add_parser("list", help="List expenses")
    p_list.add_argument("-c", "--category", help="Filter by exact category")
    p_list.set_defaults(func=cmd_list)

    p_sum = sub.add_parser("summary", help="Total summary (all or a month in current year)")
    p_sum.add_argument("--month", type=_valid_month, help="1-12 for current year")
    p_sum.set_defaults(func=cmd_summary)

    p_upd = sub.add_parser("update", help="Update an expense by ID")
    p_upd.add_argument("--id", type=int, required=True)
    p_upd.add_argument("-d", "--description")
    p_upd.add_argument("-a", "--amount", help="Amount in pounds, e.g. 12.50")
    p_upd.add_argument("--date", type=_valid_date)
    p_upd.add_argument("-c", "--category")
    p_upd.set_defaults(func=cmd_update)

    p_del = sub.add_parser("delete", help="Delete an expense by ID")
    p_del.add_argument("--id", type=int, required=True)
    p_del.set_defaults(func=cmd_delete)

    return p


def main(argv: Optional[list[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)
