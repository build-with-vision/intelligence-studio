import re
import sqlite3
import time
from contextlib import closing
from .config import DB, AS_OF

TABLES = frozenset({"departments","employees","leave_records","expenses","training_records"})
FUNCTIONS = frozenset({"count","sum","avg","min","max","round","total","coalesce","ifnull",
                       "nullif","lower","upper","length","substr","abs","date","strftime",
                       "julianday","trim","replace","like","glob","group_concat","typeof"})
MAX_ROWS=200

def connect_readonly(path=DB):
    if not path.is_file():
        raise FileNotFoundError(f"Database not found: {path}. Run setup first.")
    c=sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True)
    c.row_factory=sqlite3.Row
    c.execute("PRAGMA query_only=ON")
    return c

def get_schema():
    with closing(connect_readonly()) as c:
        placeholders=",".join("?" for _ in TABLES)
        rows=c.execute(f"SELECT sql FROM sqlite_master WHERE type='table' AND name IN ({placeholders}) ORDER BY name",tuple(TABLES))
        return "\n".join(row[0] for row in rows)

def _authorizer(action, a, b, db, source):
    if action == sqlite3.SQLITE_SELECT:
        return sqlite3.SQLITE_OK
    if action == sqlite3.SQLITE_READ and db in ("main", None) and a in TABLES:
        return sqlite3.SQLITE_OK
    if action == sqlite3.SQLITE_FUNCTION and (b or "").lower() in FUNCTIONS:
        return sqlite3.SQLITE_OK
    return sqlite3.SQLITE_DENY

def execute_sql(sql, parameters=(), path=DB):
    """Read-only, one statement, restricted tables/functions and bounded work/results."""
    if not isinstance(sql,str) or len(sql)>12000 or not re.match(r"^\s*(SELECT|WITH)\b",sql,re.I):
        raise ValueError("Only a single SELECT or SELECT-producing WITH statement is allowed.")
    with closing(connect_readonly(path)) as c:
        deadline=time.monotonic()+2
        c.set_authorizer(_authorizer)
        c.set_progress_handler(lambda: int(time.monotonic()>deadline),1000)
        cur=c.execute(sql,parameters)
        if cur.description is None:
            raise ValueError("No result set.")
        columns=[d[0] for d in cur.description]
        rows=cur.fetchmany(MAX_ROWS+1)
        return {"columns":columns,"rows":[list(row) for row in rows[:MAX_ROWS]],
                "truncated":len(rows)>MAX_ROWS}

def reporting_rules():
    return (f"Demo as-of date: {AS_OF}. Use this date, not today's date, for relative periods. "
            "Dates are ISO YYYY-MM-DD. Each leave row represents one day; count only status='Taken' "
            "for actual leave. Amounts are GBP pence; divide by 100.0 for pounds. "
            "Employees are fictional. Current probation_status does not establish historic eligibility; "
            "do not claim exact payroll entitlement based only on current status.")
