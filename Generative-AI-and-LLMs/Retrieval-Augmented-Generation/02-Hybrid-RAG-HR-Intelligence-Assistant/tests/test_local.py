import unittest
from src.database import execute_sql
from src.rag import chunk_pages,embed
from types import SimpleNamespace

class LocalTests(unittest.TestCase):
    def test_counts(self):
        self.assertEqual(execute_sql("SELECT COUNT(*) FROM employees")["rows"],[[100]])
        self.assertEqual(execute_sql("SELECT COUNT(*) FROM employees JOIN departments USING(department_id) WHERE department_name='IT'")["rows"],[[20]])
    def test_hybrid_screening(self):
        result=execute_sql("""SELECT name,COUNT(*) FROM employees JOIN leave_records USING(employee_id)
        WHERE employment_type='Permanent' AND probation_status='Completed' AND leave_type='Sick'
        AND status='Taken' AND leave_date > date('2027-12-31','-12 months') AND leave_date <= '2027-12-31'
        GROUP BY employee_id HAVING COUNT(*)>10 ORDER BY name""")
        self.assertEqual(result["rows"],[["Employee 001",12],["Employee 003",12]])
    def test_reject_unsafe(self):
        for sql in ["DELETE FROM employees","SELECT 1; DROP TABLE employees","SELECT * FROM sqlite_master",
                    "WITH a AS (SELECT 1) DELETE FROM employees","SELECT load_extension('x')",
                    "ATTACH DATABASE 'other.db' AS x","PRAGMA table_info(employees)"]:
            with self.subTest(sql=sql),self.assertRaises(Exception): execute_sql(sql)
    def test_pagination(self):
        self.assertTrue(execute_sql("SELECT * FROM leave_records")["truncated"])
    def test_chunk_pages(self):
        result=chunk_pages([(1,"[POL-001] First\nSee [POL-002]."),(2,"[POL-002] Next")])
        self.assertEqual([(x["policy_id"],x["page"]) for x in result],[("POL-001","1"),("POL-002","2")])
    def test_embedding_order(self):
        response=SimpleNamespace(data=[SimpleNamespace(index=1,embedding=[2]),SimpleNamespace(index=0,embedding=[1])])
        fake=SimpleNamespace(embeddings=SimpleNamespace(create=lambda **kw:response))
        self.assertEqual(embed(fake,["a","b"]),[[1],[2]])

if __name__=="__main__": unittest.main()
