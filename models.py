import pandas as pd

class ComicBook:
    def __init__(self, **kwargs):
        self.title = self._clean_text(kwargs.get('Title'))
        self.name = self._format_semicolons(kwargs.get('Name'), "Author")
        self.date_of_pub = self._clean_text(kwargs.get('Date of publication'))
        self.genre = self._clean_text(kwargs.get('Genre'))
        isbn = kwargs.get('ISBN')
        self.isbn = 'missing' if pd.isna(isbn) or str(isbn).strip() == '' else str(isbn)
        self.classification = self._clean_text(kwargs.get('Dewey classification'))
        self.language = self._clean_text(kwargs.get('Languages'))
        self.topics = self._format_semicolons(kwargs.get('Topics'), "Topic")
        self.search_count = 0 # Track number of searches
        
        # Store all other fields for the popup
        self.details = {k: self._clean_text(v) for k, v in kwargs.items()}

    def _clean_text(self, text):
        if pd.isna(text): return "Unknown"
        return str(text).encode('utf-8', 'ignore').decode('utf-8')

    def _format_semicolons(self, text, description):
        if pd.isna(text): return "None"
        items = str(text).split(';')
        return ", ".join([f"{description}: {item.strip()}" for item in items])

class NotificationManager:
    def notify(self, comic):
        print(f"ALERT: Comic '{comic.title}' has reached 100 searches!")


# Singleton Pattern for the Inventory
class ComicInventory:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ComicInventory, cls).__new__(cls)
            cls._instance._load_data()
        return cls._instance

    def _load_data(self):
        import os
        if os.path.exists('filtered_names.csv'):
            # Load the pre-filtered dataset (Faster)
            df_filtered = pd.read_csv('filtered_names.csv', low_memory=False)
            self.total_library_count = len(df_filtered) # Ideally we'd know the real total, but this is a fallback
        else:
            # Fallback: Load full dataset and filter in-memory (Slower)
            df = pd.read_csv('names.csv', low_memory=False)
            
            # 1. Filter for comic books
            mask_comic = df['Genre'].str.lower().str.contains('comic|graphic novel', na=False)
            df_comic = df[mask_comic]
            
            # 2. Filter for specific genres
            mask_genres = df_comic['Genre'].str.lower().str.contains('fantasy|horror|science fiction', na=False)
            df_filtered = df_comic[mask_genres].copy()
            
            self.total_library_count = len(df_filtered)

        self.all_comics = []
        self.current_view = [] # This will hold the results of searches/filters
        self.search_list = [] # List to store saved searches
        self.notification_manager = NotificationManager() # Observer

        for _, row in df_filtered.iterrows():
            comic = ComicBook(**row.to_dict())
            self.all_comics.append(comic)

        self.reset_state()
    
    def _increment_search_count(self, comics):
        for comic in comics:
            comic.search_count += 1
            if comic.search_count == 100:
                self.notification_manager.notify(comic)

    def reset_state(self):
        self.current_view = self.all_comics.copy()
        self.is_grouped = False
        self.grouped_view = {}

    def add_to_search_list(self, isbn):
        # Find the comic by ISBN and add to search_list if not already present
        for comic in self.all_comics:
            if comic.isbn == str(isbn):
                if comic not in self.search_list:
                    self.search_list.append(comic)
                break

    def get_search_list(self):
        return self.search_list

    def search(self, query, search_type='title'):
        if query:
            query = query.lower()
            if search_type == 'name':
                self.current_view = [c for c in self.all_comics if query in c.name.lower()]
            elif search_type == 'topic':
                self.current_view = [c for c in self.all_comics if query in c.topics.lower()]
            elif search_type == 'classification':
                self.current_view = [c for c in self.all_comics if query in c.classification.lower()]
            else: # title
                self.current_view = [c for c in self.all_comics if query in c.title.lower()]
        
        self._increment_search_count(self.current_view)
        self.is_grouped = False

    def advanced_search(self, params):
        # params is a dict: {'name': '...', 'year': '...', 'genre': '...', 'language': '...'}
        # Filter logic is AND
        
        filtered = self.all_comics
        
        if params.get('name'):
            q = params['name'].lower()
            filtered = [c for c in filtered if q in c.name.lower()]
            
        if params.get('year'):
             q = params['year'].lower()
             filtered = [c for c in filtered if q in c.date_of_pub.lower()]
             
        if params.get('genre'):
             q = params['genre'].lower()
             filtered = [c for c in filtered if q in c.genre.lower()]
             
        if params.get('language'):
             q = params['language'].lower()
             filtered = [c for c in filtered if q in c.language.lower()]
             
        self.current_view = filtered
        self._increment_search_count(self.current_view)
        self.is_grouped = False
    
    def sort_alphabetically(self, descending=False):
        if self.is_grouped:
            for group in self.grouped_view.values():
                group.sort(key=lambda x: x.title, reverse=descending)
        else:
            self.current_view.sort(key=lambda x: x.title, reverse=descending)

    def filter_by_genre(self, genre):
        if genre in ['fantasy', 'horror', 'science fiction']:
            self.current_view = [c for c in self.all_comics if genre.lower() in c.genre.lower()]
        self.is_grouped = False

    def group_by(self, category):
        self.grouped_view = {}
        for comic in self.current_view:
            key = comic.name if category == 'author' else comic.date_of_pub
            if key not in self.grouped_view:
                self.grouped_view[key] = []
            self.grouped_view[key].append(comic)
        self.is_grouped = True

