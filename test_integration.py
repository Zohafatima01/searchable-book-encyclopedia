import unittest, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from models import ComicBook, ComicInventory, NotificationManager

def mk(title, genre, isbn='X', author='Author: A', lang='English', year='2000'):
    c = ComicBook.__new__(ComicBook)
    c.title=title; c.genre=genre; c.isbn=isbn; c.name=author
    c.language=lang; c.date_of_pub=year; c.classification='741.5'
    c.topics='Topic: General'; c.search_count=0; c.details={}
    return c

def inv():
    ComicInventory._instance = None
    ComicInventory._load_data = lambda self: None
    i = ComicInventory()
    i.notification_manager = NotificationManager(); i.search_list = []
    i.all_comics = [
        mk('The Sandman','Comic books | Fantasy',    'I1','Author: Gaiman, Neil', year='1989'),
        mk('Saga',       'Graphic novel | Sci-fi',   'I2','Author: Vaughan',     year='2012'),
        mk('Hellboy',    'Comic books | Horror',      'I3','Author: Mignola',    year='1994'),
        mk('Watchmen',   'Comic books | Science fiction','I4','Author: Moore, Alan',year='1986'),
        mk('Akira',      'Graphic novel | Sci-fi',   'I5','Author: Otomo',  lang='Japanese'),
    ]
    i.reset_state(); return i

class TestSearch(unittest.TestCase):
    def setUp(self): self.i = inv()
    def test_title(self):       self.i.search('sandman','title'); self.assertEqual(self.i.current_view[0].title,'The Sandman')
    def test_author(self):      self.i.search('moore','name');    self.assertEqual(self.i.current_view[0].title,'Watchmen')
    def test_empty(self):       self.i.search('','title');        self.assertEqual(len(self.i.current_view),5)
    def test_no_match(self):    self.i.search('zzz','title');     self.assertEqual(self.i.current_view,[])
    def test_increments(self):
        self.i.search('sandman','title')
        self.assertEqual(next(c for c in self.i.all_comics if c.title=='The Sandman').search_count,1)

class TestFilter(unittest.TestCase):
    def setUp(self): self.i = inv()
    def test_horror_no_fantasy(self):
        self.i.filter_by_genre('horror')
        self.assertTrue(all('horror' in c.genre.lower() for c in self.i.current_view))
    def test_invalid_genre_unchanged(self):
        n = len(self.i.current_view); self.i.filter_by_genre('romance')
        self.assertEqual(len(self.i.current_view), n)

class TestAdvanced(unittest.TestCase):
    def setUp(self): self.i = inv()
    def test_by_author(self):
        self.i.advanced_search({'name':'moore','year':'','genre':'','language':''})
        self.assertEqual(self.i.current_view[0].title,'Watchmen')
    def test_by_language(self):
        self.i.advanced_search({'name':'','year':'','genre':'','language':'japanese'})
        self.assertEqual(self.i.current_view[0].title,'Akira')
    def test_impossible(self):
        self.i.advanced_search({'name':'','year':'1800','genre':'horror','language':''})
        self.assertEqual(self.i.current_view,[])

class TestReset(unittest.TestCase):
    def setUp(self): self.i = inv()
    def test_restores_full_view(self):
        self.i.search('sandman','title'); self.i.reset_state()
        self.assertEqual(len(self.i.current_view),5)
    def test_clears_group_flag(self):
        self.i.group_by('author'); self.i.reset_state()
        self.assertFalse(self.i.is_grouped)

class TestSaveList(unittest.TestCase):
    def setUp(self): self.i = inv()
    def test_add(self):       self.i.add_to_search_list('I1'); self.assertEqual(self.i.search_list[0].title,'The Sandman')
    def test_no_duplicate(self): self.i.add_to_search_list('I1'); self.i.add_to_search_list('I1'); self.assertEqual(len(self.i.search_list),1)
    def test_bad_isbn(self):  self.i.add_to_search_list('NONE'); self.assertEqual(len(self.i.search_list),0)

class TestSort(unittest.TestCase):
    def setUp(self): self.i = inv()
    def test_az(self): self.i.sort_alphabetically(); t=[c.title for c in self.i.current_view]; self.assertEqual(t,sorted(t))
    def test_za(self): self.i.sort_alphabetically(True); t=[c.title for c in self.i.current_view]; self.assertEqual(t,sorted(t,reverse=True))

class TestNotification(unittest.TestCase):
    def setUp(self):
        self.i = inv(); self.fired=[]
        outer=self
        class N(NotificationManager):
            def notify(self,c): outer.fired.append(c.title)
        self.i.notification_manager=N()
    def test_fires_at_100(self):
        s=next(c for c in self.i.all_comics if c.title=='The Sandman')
        s.search_count=99; self.i.search('sandman','title')
        self.assertIn('The Sandman',self.fired)
    def test_not_before_100(self):
        s=next(c for c in self.i.all_comics if c.title=='The Sandman')
        s.search_count=50; self.i.search('sandman','title')
        self.assertNotIn('The Sandman',self.fired)
    def test_only_once(self):
        s=next(c for c in self.i.all_comics if c.title=='The Sandman')
        s.search_count=99
        for _ in range(3): self.i.search('sandman','title')
        self.assertEqual(self.fired.count('The Sandman'),1)

if __name__ == '__main__': unittest.main(verbosity=2)
