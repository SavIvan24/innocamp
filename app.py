from flask import Flask, render_template, request, redirect, url_for, session, flash
import os

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # В реальном проекте используйте переменные окружения

# коммент
# Товары (имитация базы данных)
products = [
    {
        'id': 1,
        'name': 'Смартфон X',
        'description': 'Мощный смартфон с отличной камерой и большим экраном.',
        'price': 499.99,
        'image_url': 'https://picsum.photos/seed/phone/300/300'
    },
    {
        'id': 2,
        'name': 'Ноутбук Pro',
        'description': 'Лёгкий и производительный ноутбук для работы и игр.',
        'price': 899.99,
        'image_url': 'https://picsum.photos/seed/laptop/300/300'
    },
    {
        'id': 3,
        'name': 'Наушники Bluetooth',
        'description': 'Беспроводные наушники с активным шумоподавлением.',
        'price': 149.99,
        'image_url': 'https://picsum.photos/seed/headphones/300/300'
    },
    {
        'id': 4,
        'name': 'Умные часы',
        'description': 'Стильные умные часы с мониторингом здоровья.',
        'price': 249.99,
        'image_url': 'https://picsum.photos/seed/watch/300/300'
    }
]

def get_product(product_id):
    """Возвращает товар по id или None."""
    return next((p for p in products if p['id'] == product_id), None)

def get_cart():
    """Возвращает корзину из сессии (словарь {product_id: quantity})."""
    return session.get('cart', {})

def update_cart(cart):
    """Сохраняет корзину в сессию."""
    session['cart'] = cart

def cart_total(cart):
    """Считает общую стоимость корзины."""
    total = 0.0
    for product_id, quantity in cart.items():
        product = get_product(int(product_id))
        if product:
            total += product['price'] * quantity
    return round(total, 2)

@app.route('/')
def index():
    """Главная страница – перенаправляем на каталог."""
    return redirect(url_for('catalog'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Страница авторизации."""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        # Простейшая проверка: логин и пароль не пустые
        if username and password:
            session['user'] = username
            flash('Вы успешно вошли в систему!', 'success')
            return redirect(url_for('catalog'))
        else:
            flash('Пожалуйста, заполните все поля.', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    """Выход из системы."""
    session.pop('user', None)
    flash('Вы вышли из системы.', 'info')
    return redirect(url_for('login'))

@app.route('/catalog')
def catalog():
    """Страница каталога товаров."""
    if 'user' not in session:
        flash('Пожалуйста, авторизуйтесь.', 'warning')
        return redirect(url_for('login'))
    return render_template('catalog.html', products=products)

@app.route('/product/<int:product_id>')
def product(product_id):
    """Страница описания товара."""
    if 'user' not in session:
        flash('Пожалуйста, авторизуйтесь.', 'warning')
        return redirect(url_for('login'))
    item = get_product(product_id)
    if not item:
        flash('Товар не найден.', 'danger')
        return redirect(url_for('catalog'))
    return render_template('product.html', product=item)

@app.route('/add_to_cart/<int:product_id>')
def add_to_cart(product_id):
    """Добавляет товар в корзину (увеличивает количество)."""
    if 'user' not in session:
        flash('Пожалуйста, авторизуйтесь.', 'warning')
        return redirect(url_for('login'))
    cart = get_cart()
    cart[str(product_id)] = cart.get(str(product_id), 0) + 1
    update_cart(cart)
    flash('Товар добавлен в корзину!', 'success')
    return redirect(url_for('catalog'))

@app.route('/remove_from_cart/<int:product_id>')
def remove_from_cart(product_id):
    """Удаляет товар из корзины полностью."""
    if 'user' not in session:
        flash('Пожалуйста, авторизуйтесь.', 'warning')
        return redirect(url_for('login'))
    cart = get_cart()
    cart.pop(str(product_id), None)
    update_cart(cart)
    flash('Товар удалён из корзины.', 'info')
    return redirect(url_for('cart'))

@app.route('/cart')
def cart():
    """Страница корзины."""
    if 'user' not in session:
        flash('Пожалуйста, авторизуйтесь.', 'warning')
        return redirect(url_for('login'))
    cart_items = []
    cart_data = get_cart()
    for product_id, quantity in cart_data.items():
        product = get_product(int(product_id))
        if product:
            cart_items.append({
                'product': product,
                'quantity': quantity,
                'subtotal': product['price'] * quantity
            })
    total = cart_total(cart_data)
    return render_template('cart.html', cart_items=cart_items, total=total)

@app.route('/about')
def about():
    """Дополнительная страница (опционально)."""
    if 'user' not in session:
        flash('Пожалуйста, авторизуйтесь.', 'warning')
        return redirect(url_for('login'))
    return render_template('about.html')

if __name__ == '__main__':
    app.run(debug=True)