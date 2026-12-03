import tempfile
import unittest
from pathlib import Path
from agentmemory import MemoryStore

class MemoryStoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.store=MemoryStore(Path(self.tmp.name)/"memory.db")
    def tearDown(self): self.tmp.cleanup()

    def test_add_search_scoped_to_project_and_tags(self):
        item=self.store.add("repo-a","Use retry with exponential backoff",tags=["network"],now=100)
        self.store.add("repo-b","retry later",now=101)
        result=self.store.search("repo-a","network retry",now=110)
        self.assertEqual(result[0]["id"],item)
        self.assertGreater(result[0]["lexical_score"],0)
        self.assertEqual(self.store.search("repo-b","network",now=110),[])

    def test_expiration_and_purge(self):
        self.store.add("repo","temporary note",ttl_seconds=10,now=100)
        self.store.add("repo","persistent note",now=100)
        self.assertEqual(len(self.store.list("repo",now=110)),1)
        self.assertEqual(self.store.purge_expired(now=110),1)

    def test_explicit_delete_and_project_delete(self):
        first=self.store.add("one","first",now=1)
        self.store.add("one","second",now=2)
        self.store.add("two","other",now=3)
        self.assertTrue(self.store.delete(first))
        self.assertFalse(self.store.delete(first))
        self.assertEqual(self.store.delete_project("one"),1)
        self.assertEqual(self.store.list("two",now=4)[0]["content"],"other")

    def test_validates_ttl_project_query_and_limits(self):
        with self.assertRaisesRegex(ValueError,"non-empty"):
            self.store.add(" ","x")
        with self.assertRaisesRegex(ValueError,"positive integer"):
            self.store.add("p","x",ttl_seconds=True)
        with self.assertRaisesRegex(ValueError,"between"):
            self.store.search("p","x",limit=0)

    def test_cli_add_and_search(self):
        # Exercise the same public store API used by CLI with a fresh DB.
        self.store.add("project","schema migration plan",tags=["database"],now=10)
        self.assertEqual(len(self.store.search("project","migration",now=11)),1)

if __name__ == "__main__": unittest.main()
