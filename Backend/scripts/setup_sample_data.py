from pathlib import Path
import sqlite3

ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"
POLICY_DIR = DATA_DIR / "policy_documents"
DB_PATH = DATA_DIR / "meridian_wealth.db"

CLIENTS = [
    ("CLT-001", "Aarav Shah", "Moderate", 175000000, "Married, 45, focused on steady capital appreciation."),
    ("CLT-002", "Neha Kapoor", "Conservative", 120000000, "Family investor seeking income and capital preservation."),
    ("CLT-003", "Rahul Mehta", "Growth", 240000000, "Young professional targeting aggressive long-term wealth creation."),
]

HOLDINGS = [
    ("CLT-001", "INFY", "Infosys Ltd", 1800, 1120.50, 18.1, "Information Technology", "2022-05-12"),
    ("CLT-001", "TCS", "Tata Consultancy Services", 900, 3300.75, 12.3, "Information Technology", "2021-11-03"),
    ("CLT-001", "HDFC", "HDFC Bank Ltd", 2400, 1562.20, 5.8, "Financials", "2023-02-20"),
    ("CLT-002", "RELIANCE", "Reliance Industries Ltd", 310, 2460.30, 14.9, "Energy", "2020-08-18"),
    ("CLT-002", "HINDUNILVR", "Hindustan Unilever Ltd", 520, 2630.40, 10.4, "Consumer Staples", "2022-07-15"),
    ("CLT-003", "ICICIBANK", "ICICI Bank Ltd", 1900, 1014.50, 23.2, "Financials", "2021-12-09"),
    ("CLT-003", "KOTAKBANK", "Kotak Mahindra Bank Ltd", 760, 2215.75, 8.1, "Financials", "2022-01-25"),
]

MARKET_DATA = [
    ("INFY", "Infosys Ltd", "Information Technology", 22.4, 29.3, "Buy", 1475.00, 1045.00),
    ("TCS", "Tata Consultancy Services", "Information Technology", 18.7, 27.8, "Buy", 3795.00, 2930.00),
    ("HDFC", "HDFC Bank Ltd", "Financials", 12.1, 18.5, "Hold", 1610.00, 985.00),
    ("RELIANCE", "Reliance Industries Ltd", "Energy", 16.2, 22.9, "Buy", 2690.00, 1785.00),
    ("HINDUNILVR", "Hindustan Unilever Ltd", "Consumer Staples", 8.4, 24.1, "Hold", 2750.00, 2190.00),
    ("ICICIBANK", "ICICI Bank Ltd", "Financials", 31.5, 12.7, "Buy", 1115.00, 590.00),
    ("KOTAKBANK", "Kotak Mahindra Bank Ltd", "Financials", 27.8, 15.4, "Buy", 2365.00, 1345.00),
]

POLICY_FILES = {
    "investment_policy.txt": """Meridian Wealth Partners Investment Policy\n\n1. Asset Allocation:\n- Maintain a diversified portfolio across equities, fixed income, and alternatives.\n- Do not exceed 25% exposure to any single sector unless client risk profile permits.\n\n2. Risk Management:\n- Conservative clients should maintain at least 40% in low-volatility instruments.\n- For moderate clients, limit concentrated equity exposure to 20% of total AUM.\n\n3. Compliance Checks:\n- All recommendations must cite the relevant policy document and client risk profile.\n- Verify that each holding complies with SEBI and internal suitability guidelines.\n""",
    "compliance_guidelines.txt": """Compliance Guidelines\n\n1. Fiduciary Duty:\n- Always act in the best financial interest of the client.\n- Disclose material conflicts of interest before making recommendations.\n\n2. Policy Retrieval:\n- Use the policy_retriever tool for all compliance and regulatory questions.\n- If a query involves client suitability, cite policy sections explicitly.\n\n3. Reporting:\n- Document any recommendation that changes portfolio allocation by more than 5%.\n- Audit the source data before delivering final guidance to the client.\n""",
}


def create_database():
    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        "CREATE TABLE clients (client_id TEXT PRIMARY KEY, name TEXT, risk_profile TEXT, aum_inr INTEGER, notes TEXT)"
    )
    cursor.execute(
        "CREATE TABLE holdings (client_id TEXT, ticker TEXT, company_name TEXT, shares INTEGER, avg_cost_basis REAL, current_price REAL, sector TEXT, purchase_date TEXT, FOREIGN KEY(client_id) REFERENCES clients(client_id))"
    )
    cursor.execute(
        "CREATE TABLE market_data (ticker TEXT PRIMARY KEY, company_name TEXT, sector TEXT, ytd_return_pct REAL, pe_ratio REAL, analyst_rating TEXT, high_52w REAL, low_52w REAL)"
    )

    cursor.executemany("INSERT INTO clients VALUES (?, ?, ?, ?, ?)", CLIENTS)
    cursor.executemany("INSERT INTO holdings VALUES (?, ?, ?, ?, ?, ?, ?, ?)", HOLDINGS)
    cursor.executemany("INSERT INTO market_data VALUES (?, ?, ?, ?, ?, ?, ?, ?)", MARKET_DATA)

    conn.commit()
    conn.close()
    print(f"Created database at {DB_PATH}")


def create_policy_documents():
    for filename, content in POLICY_FILES.items():
        path = POLICY_DIR / filename
        path.write_text(content, encoding="utf-8")
        print(f"Created policy document {path}")


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    POLICY_DIR.mkdir(parents=True, exist_ok=True)
    create_database()
    create_policy_documents()
    print("Sample data setup complete.")


if __name__ == "__main__":
    main()
