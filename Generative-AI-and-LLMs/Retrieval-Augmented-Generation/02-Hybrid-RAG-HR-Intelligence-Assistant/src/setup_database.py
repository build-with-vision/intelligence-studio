"""Generate reproducible fictional records and a SQLite database without external services."""
import csv
import random
import sqlite3
from datetime import date, timedelta
from .config import ROOT, DB

def build_database(target=DB, export_csv=True):
    target = target.resolve()
    if target.exists():
        raise FileExistsError(f"{target} already exists. Keep it, or explicitly move it before rebuilding.")
    target.parent.mkdir(parents=True, exist_ok=True)
    rng = random.Random(42)
    departments = [(1,"IT"),(2,"HR"),(3,"Finance"),(4,"Data Engineering"),(5,"Operations")]
    employees = [
        (i, f"Employee {i:03}", ((i-1)%5)+1,
         "2027-11-01" if i%10==0 else "2026-06-01",
         "Fixed-term" if i%7==0 else "Permanent",
         "In probation" if i%10==0 else "Completed",
         rng.randint(5,100))
        for i in range(1,101)
    ]
    leaves = []
    for i in range(1,101):
        sick = 12 if i in (1,3) else 14 if i==10 else rng.randint(0,9)
        for j in range(sick):
            leaves.append((len(leaves)+1,i,(date(2027,11,1)+timedelta(days=j)).isoformat(),"Sick","Taken"))
        if i%10!=0:
            for j in range(rng.randint(2,12)):
                leaves.append((len(leaves)+1,i,(date(2027,6,1)+timedelta(days=j)).isoformat(),"Annual","Taken"))
        leaves.append((len(leaves)+1,i,"2027-12-20","Sick","Cancelled"))
    expenses = [(i,i,"2027-12-01",rng.choice(["Hotel","Meals","Travel"]),
                 rng.choice(["London","Manchester","Bristol"]),rng.randint(1000,25000),
                 rng.choice(["Approved","Pending","Rejected"])) for i in range(1,101)]
    training = [(i,i,"2027-12-05","Cloud Certification",rng.randint(10000,80000),1,
                 rng.choice(["Pass","Fail","Pending"])) for i in range(1,101)]
    tables = {"departments":departments, "employees":employees,"leave_records":leaves,
              "expenses":expenses,"training_records":training}
    connection = sqlite3.connect(target)
    try:
        with connection:
            connection.executescript((ROOT/"database/schema.sql").read_text())
            for table, records in tables.items():
                placeholders = ",".join("?" for _ in records[0])
                connection.executemany(f"INSERT INTO {table} VALUES ({placeholders})", records)
            assert connection.execute("PRAGMA foreign_key_check").fetchall() == []
    except Exception:
        connection.close()
        target.unlink(missing_ok=True)
        raise
    finally:
        connection.close()
    if export_csv:
        with sqlite3.connect(target) as c:
            for table in tables:
                result=c.execute(f"SELECT * FROM {table}")
                with (ROOT/"data"/f"{table}.csv").open("w", newline="", encoding="utf-8") as out:
                    writer=csv.writer(out)
                    writer.writerow([d[0] for d in result.description])
                    writer.writerows(result)
    return {name:len(rows) for name,rows in tables.items()}

if __name__=="__main__":
    print(build_database())
