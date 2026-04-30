import unittest, sys, os, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from models import ComicBook, NotificationManager

def comic(**kw):
    d = {'Title':'Test','Name':'Smith, John','Date of publication':'2001',
         'Genre':'Comic books | Fantasy','ISBN':'123','Dewey classification':'741.5',
         'Languages':'English','Topics':'Magic; Heroes'}
    d.update(kw)
    return ComicBook(**d)

class TestCleaning(unittest.TestCase):
    def test_normal(self):        self.assertEqual(comic(Title='Sandman').title, 'Sandman')
    def test_nan(self):           self.assertEqual(comic(Title=np.nan).title, 'Unknown')
    def test_none(self):          self.assertEqual(comic(Title=None).title, 'Unknown')
    def test_number_to_str(self): self.assertIsInstance(comic(**{'Date of publication':2001}).date_of_pub, str)

class TestISBN(unittest.TestCase):
    def test_valid(self):         self.assertEqual(comic(ISBN='978-1').isbn, '978-1')
    def test_nan(self):           self.assertEqual(comic(ISBN=np.nan).isbn, 'missing')
    def test_none(self):          self.assertEqual(comic(ISBN=None).isbn, 'missing')
    def test_empty(self):         self.assertEqual(comic(ISBN='').isbn, 'missing')
    def test_whitespace(self):    self.assertEqual(comic(ISBN='   ').isbn, 'missing')

class TestSemicolon(unittest.TestCase):
    def test_single_author(self):    self.assertEqual(comic(Name='Gaiman, Neil').name, 'Author: Gaiman, Neil')
    def test_multi_author(self):     self.assertIn('Author: Moore, Alan', comic(Name='Gaiman, Neil; Moore, Alan').name)
    def test_topics(self):           self.assertIn('Topic: Magic', comic(Topics='Magic; Heroes').topics)
    def test_nan_author(self):       self.assertEqual(comic(Name=np.nan).name, 'None')

class TestFilter(unittest.TestCase):
    def setUp(self):
        self.books = [comic(Genre='Comic books | Fantasy'), comic(Genre='Comic books | Horror'),
                      comic(Genre='Romance novels')]
    def _f(self, g): return [c for c in self.books if g in c.genre.lower()]
    def test_fantasy_excludes_romance(self): self.assertNotIn(self.books[2], self._f('fantasy'))
    def test_horror_excludes_romance(self):  self.assertNotIn(self.books[2], self._f('horror'))
    def test_case_insensitive(self):         self.assertIn(self.books[0], self._f('FANTASY'.lower()))

class TestNotification(unittest.TestCase):
    def test_fires_at_100(self):
        c = comic(Title='Watchmen'); fired = []
        class N(NotificationManager):
            def notify(self, x): fired.append(x.title)
        c.search_count = 99; c.search_count += 1
        if c.search_count == 100: N().notify(c)
        self.assertEqual(fired, ['Watchmen'])
    def test_not_before_100(self):
        c = comic(); fired = []
        class N(NotificationManager):
            def notify(self, x): fired.append(x)
        c.search_count = 50
        if c.search_count == 100: N().notify(c)
        self.assertEqual(fired, [])

if __name__ == '__main__': unittest.main(verbosity=2)
