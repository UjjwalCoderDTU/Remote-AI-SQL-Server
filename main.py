from fastmcp import FastMCP

from db import Base , engine , SessionLocal
from models import Expense
from datetime import date


mcp = FastMCP("Expense Tracker")

def init_db():
    try:
        print("Creating tables...")
        Base.metadata.create_all(bind=engine)
        print("Done!")
    except Exception as e:
        print(f"Warning: could not initialize DB tables right now: {e}")


init_db()

@mcp.tool()
def add_expense(expense_date: str,amount: float,category: str,note: str = ""):
    db = SessionLocal()

    expense = Expense(
        date=date.fromisoformat(expense_date),
        amount=amount,
        category=category,
        note=note,
    )

    db.add(expense)
    db.commit()
    db.refresh(expense)

    db.close()

    return {
        "id": expense.id,
        "message": "Expense added successfully."
    }


@mcp.tool()
def list_expenses():
    db = SessionLocal()

    expenses = db.query(Expense).all()

    db.close()

    return [
        {
            "id": e.id,
            "date": str(e.date),
            "amount": float(e.amount),
            "category": e.category,
            "note": e.note,
        }
        for e in expenses
    ]


@mcp.tool()
def update_expense(expense_id: int,amount: float,category: str,note: str):
    db = SessionLocal()

    expense = db.get(Expense, expense_id)

    if expense is None:
        db.close()
        return "Expense not found."

    expense.amount = amount
    expense.category = category
    expense.note = note

    db.commit()
    db.close()

    return "Expense updated successfully."


@mcp.tool()
def delete_expense(expense_id: int):
    db = SessionLocal()

    expense = db.get(Expense, expense_id)

    if expense is None:
        db.close()
        return "Expense not found."

    db.delete(expense)
    db.commit()
    db.close()

    return "Expense deleted successfully."


if __name__ == "__main__":
    mcp.run(transport="http" , host = "0.0.0.0" , port = 8000)