import unittest, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from models import ComicBook, ComicInventory, NotificationManager

# Patch before importing app so module-level ComicInventory() is safe
ComicInventory._instance = None
ComicInventory._load_data = lambda self: None
import app as flask_app

def mk(title, genre, isbn, lang='English', year='2000', author='Author: A'):
    c = ComicBook.__new__(ComicBook)
    c.title=title; c.genre=genre; c.isbn=isbn; c.name=author
    c.language=lang; c.date_of_pub=year; c.classification='741.5'
    c.topics='Topic: General'; c.search_count=0; c.details={'Title':title,'Genre':genre}
    return c

COMICS = [
    mk('The Sandman','Comic books | Fantasy',      'I1', author='Author: Gaiman, Neil', year='1989'),
    mk('Saga',       'Graphic novel | Science fiction','I2', author='Author: Vaughan',  year='2012'),
    mk('Hellboy',    'Comic books | Horror',        'I3', author='Author: Mignola',     year='1994'),
    mk('Akira',      'Graphic novel | Science fiction','I4', lang='Japanese',           year='1982'),
    mk('Watchmen',   'Comic books | Science fiction','I5', author='Author: Moore, Alan',year='1986'),
]

def fresh_inv():
    ComicInventory._instance = None
    ComicInventory._load_data = lambda self: None
    i = ComicInventory()
    i.notification_manager = NotificationManager()
    i.search_list = []; i.all_comics = list(COMICS); i.reset_state()
    return i

class Base(unittest.TestCase):
    def setUp(self):
        self.inv = fresh_inv()
        flask_app.inventory = self.inv
        flask_app.app.config['TESTING'] = True
        self.c = flask_app.app.test_client()
    def act(self, **kw): return self.c.post('/action', data=kw, follow_redirects=True)
    def home(self):      return self.c.get('/', follow_redirects=True)

class TestHome(Base):
    def test_200(self):         self.assertEqual(self.home().status_code, 200)
    def test_has_title(self):   self.assertIn(b'The Sandman', self.home().data)
    def test_multi_comics(self):self.assertIn(b'Hellboy', self.home().data)

class TestSearch(Base):
    def test_finds_sandman(self):  self.assertIn(b'The Sandman', self.act(action_type='search', search_query='sandman', search_type='title').data)
    def test_hides_others(self):
        self.act(action_type='search', search_query='sandman', search_type='title')
        self.assertNotIn(b'Saga', self.home().data)
    def test_empty_shows_all(self):
        r = self.act(action_type='search', search_query='', search_type='title')
        self.assertIn(b'Saga', r.data)
    def test_no_match_empty(self):
        self.act(action_type='search', search_query='zzz', search_type='title')
        self.assertEqual(self.inv.current_view, [])

class TestFilterE2E(Base):
    def test_fantasy_shows_sandman(self): self.assertIn(b'The Sandman', self.act(action_type='filter', genre_filter='fantasy').data)
    def test_horror_shows_hellboy(self):  self.assertIn(b'Hellboy',     self.act(action_type='filter', genre_filter='horror').data)
    def test_scifi_shows_saga(self):      self.assertIn(b'Saga',        self.act(action_type='filter', genre_filter='science fiction').data)

class TestSortE2E(Base):
    def test_az(self): self.act(action_type='sort',sort_order='A-Z'); t=[c.title for c in self.inv.current_view]; self.assertEqual(t,sorted(t))
    def test_za(self): self.act(action_type='sort',sort_order='Z-A'); t=[c.title for c in self.inv.current_view]; self.assertEqual(t,sorted(t,reverse=True))

class TestSaveListE2E(Base):
    def test_add(self):          self.act(action_type='add_to_list',isbn='I1'); self.assertEqual(self.inv.search_list[0].title,'The Sandman')
    def test_no_duplicate(self): self.act(action_type='add_to_list',isbn='I1'); self.act(action_type='add_to_list',isbn='I1'); self.assertEqual(len(self.inv.search_list),1)
    def test_view(self):         self.act(action_type='add_to_list',isbn='I2'); self.assertIn(b'Saga',self.act(action_type='view_list').data)

class TestAdvancedE2E(Base):
    def test_by_author(self):
        self.act(action_type='advanced_search', adv_name='moore', adv_year='', adv_genre='', adv_language='')
        self.assertIn('Watchmen', [c.title for c in self.inv.current_view])
    def test_by_language(self):
        self.act(action_type='advanced_search', adv_name='', adv_year='', adv_genre='', adv_language='japanese')
        self.assertEqual([c.title for c in self.inv.current_view], ['Akira'])
    def test_impossible(self):
        self.act(action_type='advanced_search', adv_name='', adv_year='1800', adv_genre='horror', adv_language='')
        self.assertEqual(self.inv.current_view, [])

class TestResetE2E(Base):
    def test_restores_all(self):
        self.act(action_type='search', search_query='hellboy', search_type='title')
        self.act(action_type='reset')
        self.assertEqual(len(self.inv.current_view), len(COMICS))
    def test_clears_group(self):
        self.act(action_type='group', group_category='author')
        self.act(action_type='reset')
        self.assertFalse(self.inv.is_grouped)
    def test_list_survives_reset(self):
        self.act(action_type='add_to_list', isbn='I1')
        self.act(action_type='reset')
        self.assertEqual(len(self.inv.search_list), 1)
    def test_home_shows_all_after_reset(self):
        self.act(action_type='search', search_query='sandman', search_type='title')
        self.act(action_type='reset')
        r = self.home()
        self.assertIn(b'Saga', r.data); self.assertIn(b'Hellboy', r.data)

if __name__ == '__main__': unittest.main(verbosity=2)
