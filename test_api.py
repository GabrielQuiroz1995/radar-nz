import unittest
from api import compass, search, group_jobs

class Sample(unittest.TestCase):
    def test_counts(self):
        data = compass()
        self.assertEqual(data["total"], 2)
        self.assertEqual(dict(data["skills"])["Java"], 1)

    def test_search(self):
        self.assertEqual(search("react")[0]["sources"], ["seek", "linkedin"])
        self.assertEqual(search("unknown"), [])

    def test_confidential(self):
        rows = [dict(title="Dev", company="Anonymous", location="NZ", id=i, source=str(i)) for i in range(2)]
        self.assertEqual(len(list(group_jobs(rows))), 2)
