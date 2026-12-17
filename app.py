from flask import Flask, abort, request, redirect, render_template
from psycopg.errors import UniqueViolation
from repository import connect, InventoryRepository

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16384
categories = ['Electronics', 'Stationery', 'Lab supplies', 'Furniture', 'Other']


@app.get('/')
def index():
    with connect() as db:
        repo = InventoryRepository(db)
        items = repo.items()
        history = repo.history() if request.args.get('history') else None
    return render_template('index.html', items=items, history=history,
                           categories=categories,
                           low=sum(i['quantity'] <= i['minimum'] for i in items))


def number(field, minimum=0):
    value = request.form.get(field, '')
    if not value.isascii() or not value.isdecimal() or len(value) > 6 or int(value) < minimum:
        raise ValueError('Enter a whole number from %d to 999999.' % minimum)
    return int(value)


def apply_change(repo, action):
    if action == 'create' or action == 'edit':
        name = ' '.join(request.form.get('name', '').split())
        category = request.form.get('category')
        if not 1 <= len(name) <= 70 or category not in categories:
            raise ValueError('Check the item name and category.')
        details = (name, category, number('minimum'))
        if action == 'create':
            repo.create(*details, number('quantity'))
        elif not repo.update(number('id', 1), *details):
            raise ValueError('This item no longer exists.')
    elif action in ('receive', 'issue'):
        units = number('units', 1)
        delta = units if action == 'receive' else -units
        if not repo.adjust(number('id', 1), delta):
            raise ValueError('Check the item and available stock. Balance must be 0–999999.')
    elif action == 'delete':
        if not repo.delete(number('id', 1)):
            raise ValueError('Only an existing item with zero stock can be deleted.')
    else:
        abort(404)


@app.post('/<action>')
def change(action):
    if request.headers.get('Sec-Fetch-Site') in ('cross-site', 'same-site'):
        abort(403)
    try:
        with connect() as db:
            apply_change(InventoryRepository(db), action)
    except (ValueError, UniqueViolation) as exc:
        message = 'This item already exists.' if isinstance(exc, UniqueViolation) else str(exc)
        return render_template('error.html', message=message), 400
    return redirect('/', code=303)
