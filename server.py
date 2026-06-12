"""
Business Analytics MCP Server
-----------------------------
Connects a CSV / tabular business dataset to any MCP-compatible AI agent
(Claude Desktop, Claude Code, Cursor, etc.) so users can analyse their data
in natural language. Built with the FastMCP framework.

Tools exposed:
  - dataset_overview()                  : shape, columns, date range, totals
  - revenue_by(dimension)               : revenue aggregated by a column
  - top_n(dimension, n, metric)         : ranked leaders
  - monthly_trend(metric)               : metric over time (by month)

Run:  python server.py   (serves over stdio for an MCP client)
"""
import pandas as pd
from pathlib import Path
from mcp.server.fastmcp import FastMCP

DATA = Path(__file__).with_name("sample_sales.csv")
df = pd.read_csv(DATA, parse_dates=["date"])
mcp = FastMCP("business-analytics")

def _overview() -> dict:
    return {
        "rows": int(len(df)),
        "columns": list(df.columns),
        "date_range": [str(df.date.min().date()), str(df.date.max().date())],
        "total_revenue": float(df.revenue.sum()),
        "total_units": int(df.units.sum()),
    }

def _revenue_by(dimension: str) -> dict:
    if dimension not in df.columns:
        return {"error": f"unknown dimension '{dimension}'. valid: {list(df.columns)}"}
    s = df.groupby(dimension)["revenue"].sum().sort_values(ascending=False)
    return {k: float(v) for k, v in s.items()}

def _top_n(dimension: str, n: int = 3, metric: str = "revenue") -> list:
    s = df.groupby(dimension)[metric].sum().sort_values(ascending=False).head(n)
    return [{dimension: k, metric: float(v)} for k, v in s.items()]

def _monthly_trend(metric: str = "revenue") -> dict:
    s = df.set_index("date").resample("ME")[metric].sum()
    return {str(k.date())[:7]: float(v) for k, v in s.items()}

@mcp.tool()
def dataset_overview() -> dict:
    """Return dataset shape, columns, date range and grand totals."""
    return _overview()

@mcp.tool()
def revenue_by(dimension: str) -> dict:
    """Total revenue grouped by a column (region, product, rep)."""
    return _revenue_by(dimension)

@mcp.tool()
def top_n(dimension: str, n: int = 3, metric: str = "revenue") -> list:
    """Top N values of `dimension` ranked by `metric` (revenue/units)."""
    return _top_n(dimension, n, metric)

@mcp.tool()
def monthly_trend(metric: str = "revenue") -> dict:
    """`metric` totalled per calendar month."""
    return _monthly_trend(metric)

if __name__ == "__main__":
    mcp.run()
