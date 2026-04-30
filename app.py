from flask import Flask, render_template, request, redirect, url_for
from models import ComicInventory

app = Flask(__name__)
inventory = ComicInventory()

@app.route('/')
def index():
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    # Handle Grouped View vs Flat View
    if inventory.is_grouped:
        # Pagination for grouped view is tricky. 
        # For simplicity, let's paginate the KEYS (Authors/Years)
        all_keys = list(inventory.grouped_view.keys())
        total_items = len(all_keys)
        start = (page - 1) * per_page
        end = start + per_page
        
        sliced_keys = all_keys[start:end]
        sliced_grouped_comics = {k: inventory.grouped_view[k] for k in sliced_keys}
        
        comics_to_show = [] # Not used in grouped view template logic directly but good to keep consistent
    else:
        total_items = len(inventory.current_view)
        start = (page - 1) * per_page
        end = start + per_page
        comics_to_show = inventory.current_view[start:end]
        sliced_grouped_comics = {}

    import math
    total_pages = math.ceil(total_items / per_page)

    return render_template('index.html',
                           comics=comics_to_show,
                           is_grouped=inventory.is_grouped,
                           grouped_comics=sliced_grouped_comics,
                           total_count=117873,
                           filtered_count=len(inventory.current_view),
                           current_page=page,
                           total_pages=total_pages)


@app.route('/action', methods=['POST'])
def action():
    action_type = request.form.get('action_type')

    if action_type == 'search':
        query = request.form.get('search_query')
        search_type = request.form.get('search_type')
        inventory.search(query, search_type)

    elif action_type == 'sort':
        sort_order = request.form.get('sort_order')
        inventory.sort_alphabetically(descending=(sort_order == 'Z-A'))

    elif action_type == 'filter':
        genre = request.form.get('genre_filter')
        inventory.filter_by_genre(genre)

    elif action_type == 'group':
        group_category = request.form.get('group_category')
        inventory.group_by(group_category)

    elif action_type == 'reset':
        inventory.reset_state()

    elif action_type == 'add_to_list':
        isbn = request.form.get('isbn')
        inventory.add_to_search_list(isbn)
        # Stay on the current view for continuity
    
    elif action_type == 'view_list':
        inventory.current_view = inventory.get_search_list()
        inventory.is_grouped = False # Ensure we are not in grouped view when viewing list

    elif action_type == 'advanced_search':
        params = {
            'name': request.form.get('adv_name'),
            'year': request.form.get('adv_year'),
            'genre': request.form.get('adv_genre'),
            'language': request.form.get('adv_language')
        }
        inventory.advanced_search(params)

    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)