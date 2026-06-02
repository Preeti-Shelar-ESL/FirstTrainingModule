import sqlite3
from pathlib import Path
from typing import Any

from .config import Settings


def query_db(settings: Settings, sql: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
    conn = sqlite3.connect(settings.db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute(sql, params)
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows


def get_client_portfolio(settings: Settings, client_id: str) -> dict[str, Any] | None:
    client = query_db(settings, "SELECT * FROM clients WHERE client_id = ?", (client_id.upper(),))
    if not client:
        return None

    holdings = query_db(
        settings,
        """
        SELECT h.ticker,
               h.company_name,
               h.shares,
               h.avg_cost_basis,
               h.current_price,
               h.sector,
               h.purchase_date,
               m.ytd_return_pct,
               m.pe_ratio,
               m.analyst_rating,
               m.high_52w,
               m.low_52w
        FROM holdings h
        LEFT JOIN market_data m ON h.ticker = m.ticker
        WHERE h.client_id = ?
        ORDER BY h.shares * h.current_price DESC
        """,
        (client_id.upper(),),
    )

    return {"client": client[0], "holdings": holdings}


def search_market_data(settings: Settings, query: str) -> list[dict[str, Any]]:
    normalized = query.strip().upper()
    results = query_db(settings, "SELECT * FROM market_data WHERE ticker = ?", (normalized,))
    if results:
        return results

    fuzzy = f"%{normalized}%"
    return query_db(
        settings,
        "SELECT * FROM market_data WHERE UPPER(sector) LIKE ? OR UPPER(company_name) LIKE ? OR UPPER(ticker) LIKE ?",
        (fuzzy, fuzzy, fuzzy),
    )
 