from flask import Flask, render_template, request, redirect, url_for, session
from flask_mysqldb import MySQL

app = Flask(__name__)

# =========================
# Secret Key
# =========================

app.secret_key = "foodie_secret"

# =========================
# MySQL Configuration
# =========================

app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'root123'
app.config['MYSQL_DB'] = 'food_app'
app.config['MYSQL_PORT'] = 3307

mysql = MySQL(app)

# =========================
# Food Items
# =========================

food_items = [

    {
        "id": 1,
        "name": "Burger",
        "price": 120,
        "image": "https://images.unsplash.com/photo-1568901346375-23c9450c58cd",
        "description": "Loaded burger with cheese",
        "rating": "4.5 ⭐"
    },

    {
        "id": 2,
        "name": "Pizza",
        "price": 250,
        "image": "https://images.unsplash.com/photo-1604382355076-af4b0eb60143",
        "description": "Cheesy pizza",
        "rating": "4.8 ⭐"
    },

    {
        "id": 3,
        "name": "Chicken Biryani",
        "price": 180,
        "image": "https://images.unsplash.com/photo-1631515243349-e0cb75fb8d3a",
        "description": "Spicy dum biryani",
        "rating": "4.7 ⭐"
    },

    {
        "id": 4,
        "name": "Cold Coffee",
        "price": 90,
        "image": "https://images.unsplash.com/photo-1517701604599-bb29b565090c",
        "description": "Refreshing cold coffee",
        "rating": "4.4 ⭐"
    },

    {
        "id": 5,
        "name": "French Fries",
        "price": 110,
        "image": "https://images.unsplash.com/photo-1573080496219-bb080dd4f877",
        "description": "Crispy fries",
        "rating": "4.3 ⭐"
    },

    {
        "id": 6,
        "name": "Chocolate Brownie",
        "price": 150,
        "image": "https://images.unsplash.com/photo-1606313564200-e75d5e30476c",
        "description": "Hot chocolate brownie",
        "rating": "4.9 ⭐"
    },

    {
        "id": 7,
        "name": "White Sauce Pasta",
        "price": 220,
        "image": "https://images.unsplash.com/photo-1621996346565-e3dbc646d9a9",
        "description": "Creamy white sauce pasta",
        "rating": "4.6 ⭐"
    },

    {
        "id": 8,
        "name": "Mojito",
        "price": 130,
        "image": "https://images.pexels.com/photos/616836/pexels-photo-616836.jpeg",
        "description": "Fresh mint mojito",
        "rating": "4.5 ⭐"
    }

]

# =========================
# Home Page
# =========================

@app.route('/')
def home():

    search = request.args.get('search')

    filtered_foods = food_items

    if search:

        filtered_foods = []

        for item in food_items:

            if search.lower() in item['name'].lower():

                filtered_foods.append(item)

    cart = session.get('cart', [])

    return render_template(
        'menu.html',
        foods=filtered_foods,
        cart_count=len(cart)
    )

# =========================
# Add To Cart
# =========================

@app.route('/add-to-cart/<int:item_id>')
def add_to_cart(item_id):

    cart = session.get('cart', [])

    item_exists = False

    for item in cart:

        if item['id'] == item_id:
            item['quantity'] += 1
            item_exists = True

    if not item_exists:

        for food in food_items:

            if food['id'] == item_id:

                food_copy = food.copy()

                food_copy['quantity'] = 1

                cart.append(food_copy)

    session['cart'] = cart

    return redirect(url_for('home'))

# =========================
# Increase Quantity
# =========================

@app.route('/increase/<int:item_id>')
def increase(item_id):

    cart = session.get('cart', [])

    for item in cart:

        if item['id'] == item_id:
            item['quantity'] += 1

    session['cart'] = cart

    return redirect(url_for('cart'))

# =========================
# Decrease Quantity
# =========================

@app.route('/decrease/<int:item_id>')
def decrease(item_id):

    cart = session.get('cart', [])

    for item in cart:

        if item['id'] == item_id:

            item['quantity'] -= 1

            if item['quantity'] <= 0:
                cart.remove(item)

            break

    session['cart'] = cart

    return redirect(url_for('cart'))

# =========================
# Cart Page
# =========================

@app.route('/cart')
def cart():

    cart = session.get('cart', [])

    total = sum(item['price'] * item['quantity'] for item in cart)

    return render_template(
        'cart.html',
        cart_items=cart,
        total=total
    )

# =========================
# Place Order
# =========================

@app.route('/place-order', methods=['POST'])
def place_order():

    fullname = request.form['fullname']
    phone = request.form['phone']
    address = request.form['address']
    city = request.form['city']
    pincode = request.form['pincode']

    session['order_data'] = {
        "fullname": fullname,
        "phone": phone,
        "address": address,
        "city": city,
        "pincode": pincode
    }

    session['cart'] = []

    return render_template(
        'success.html',
        order=session['order_data']
    )

# =========================
# Wishlist
# =========================

@app.route('/wishlist/<int:item_id>')
def wishlist(item_id):

    wishlist = session.get('wishlist', [])

    item_exists = False

    for item in wishlist:

        if item['id'] == item_id:
            item_exists = True

    if not item_exists:

        for food in food_items:

            if food['id'] == item_id:
                wishlist.append(food)

    session['wishlist'] = wishlist

    return redirect(url_for('home'))

# =========================
# Wishlist Page
# =========================

@app.route('/favorites')
def favorites():

    wishlist = session.get('wishlist', [])

    return render_template(
        'favorites.html',
        wishlist=wishlist
    )

# =========================
# Register Page
# =========================

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        cur = mysql.connection.cursor()

        cur.execute(
            "INSERT INTO users(username, password) VALUES(%s, %s)",
            (username, password)
        )

        mysql.connection.commit()

        cur.close()

        return redirect(url_for('login'))

    return render_template('register.html')

# =========================
# Login Page
# =========================

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        cur = mysql.connection.cursor()

        cur.execute(
            "SELECT * FROM users WHERE username=%s AND password=%s",
            (username, password)
        )

        user = cur.fetchone()

        cur.close()

        if user:

            session['user'] = username

            return redirect(url_for('home'))

    return render_template('login.html')

# =========================
# Logout
# =========================

@app.route('/logout')
def logout():

    session.pop('user', None)
    session.pop('cart', None)

    return redirect(url_for('login'))

# =========================
# Run Flask App
# =========================

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000, debug=True)