from flask import Flask, render_template, redirect, url_for, flash, request, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_mail import Mail, Message
from config import Config
from models import db, User, MenuItem, Order, OrderItem
import os

app = Flask(__name__)
app.config.from_object(Config)

# Initialize Extensions
db.init_app(app)
mail = Mail(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Context Processor to inject cart count
@app.context_processor
def inject_cart_count():
    cart = session.get('cart', {})
    count = sum(cart.values())
    return dict(cart_count=count)

# --- Routes ---

@app.route('/')
def index():
    featured_items = MenuItem.query.limit(3).all()
    return render_template('index.html', featured_items=featured_items)

@app.route('/menu', methods=['GET', 'POST'])
def menu():
    # Handle Add to Cart logic if it's a POST request (from the menu page form)
    if request.method == 'POST':
        item_id = request.form.get('item_id')
        quantity = int(request.form.get('quantity', 1))
        
        if item_id:
            cart = session.get('cart', {})
            cart[item_id] = cart.get(item_id, 0) + quantity
            session['cart'] = cart
            flash('Item added to cart!', 'success')
        return redirect(url_for('menu'))

    category = request.args.get('category')
    if category:
        items = MenuItem.query.filter_by(category=category).all()
    else:
        items = MenuItem.query.all()
    
    categories = db.session.query(MenuItem.category).distinct().all()
    categories = [c[0] for c in categories]
    return render_template('menu.html', items=items, categories=categories)

@app.route('/add_to_cart/<int:item_id>')
def add_to_cart(item_id):
    cart = session.get('cart', {})
    cart[str(item_id)] = cart.get(str(item_id), 0) + 1
    session['cart'] = cart
    flash('Item added to cart!', 'success')
    return redirect(request.referrer or url_for('menu'))

@app.route('/cart', methods=['GET', 'POST'])
def cart():
    cart_session = session.get('cart', {})
    cart_items = []
    total_price = 0
    
    if request.method == 'POST':
        # Update quantities or remove
        pass # To be implemented if needed, for now we rely on re-adding or separate delete route

    for item_id, quantity in cart_session.items():
        item = MenuItem.query.get(int(item_id))
        if item:
            item.quantity = quantity # Inject quantity attribute for template
            cart_items.append(item)
            total_price += item.price * quantity
    
    return render_template('cart.html', cart_items=cart_items, total_price=total_price)

@app.route('/remove_from_cart/<int:item_id>')
def remove_from_cart(item_id):
    cart = session.get('cart', {})
    if str(item_id) in cart:
        del cart[str(item_id)]
        session['cart'] = cart
        flash('Item removed from cart.', 'info')
    return redirect(url_for('cart'))

@app.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    cart_session = session.get('cart', {})
    if not cart_session:
        flash('Your cart is empty.', 'warning')
        return redirect(url_for('menu'))

    if request.method == 'POST': # Simulate payment/confirm
        total_price = 0
        order_items = []
        
        # Calculate total first to verify
        for item_id, quantity in cart_session.items():
            item = MenuItem.query.get(int(item_id))
            if item:
                total_price += item.price * quantity
                # Create OrderItem objects (not saved yet)
                order_items.append((item, quantity))

        # Create Order
        new_order = Order(user_id=current_user.id, total_price=total_price, status='Completed')
        db.session.add(new_order)
        db.session.commit() # Commit order to get ID

        # Create OrderItems
        for item, quantity in order_items:
            order_item = OrderItem(order_id=new_order.id, menu_item_id=item.id, quantity=quantity, price=item.price)
            db.session.add(order_item)
        
        db.session.commit()
        
        # Send Confirmation Email
        try:
            msg = Message(f'Order Confirmation #{new_order.id}',
                          recipients=[current_user.email])
            msg.body = f"""Hello {current_user.username},

Thank you for your order at Texas Dine!

Order ID: {new_order.id}
Total Amount: ${total_price:.2f}

Items:
"""
            for item, quantity in order_items:
                msg.body += f"- {item.name} x{quantity} (${item.price * quantity:.2f})\n"
            
            msg.body += "\nWe will notify you when your food is ready!\n\nBest,\nTexas Dine Team"
            
            mail.send(msg)
            flash('Order placed successfully! Confirmation email sent.', 'success')
        except Exception as e:
            print(f"Error sending email: {e}")
            flash('Order placed successfully! (Email notification failed)', 'warning')

        session['cart'] = {} # Clear cart
        return redirect(url_for('dashboard'))

    # If GET, show confirmation (simplifying to just process on click for now, or could show review page)
    # reusing cart page logic or a simple confirm page. 
    # For now, let's assume the cart page "Proceed to Checkout" makes a POST or leads here.
    # Let's make this route just process the order for simplicity and redirect.
    return render_template('checkout_confirm.html', cart_session=cart_session) # TODO: Create simple confirm page or just process

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            login_user(user)
            flash('Logged in successfully.', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password.', 'danger')
            
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'warning')
            return redirect(url_for('register'))
            
        new_user = User(username=username, email=email)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        
        login_user(new_user)
        flash('Account created successfully!', 'success')
        return redirect(url_for('dashboard'))
        
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    user_orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.date_ordered.desc()).all()
    return render_template('dashboard_user.html', orders=user_orders)

@app.route('/admin')
@login_required
def admin_dashboard():
    if not current_user.is_admin:
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    items = MenuItem.query.all()
    return render_template('dashboard_admin.html', items=items)

@app.route('/admin/add', methods=['POST'])
@login_required
def admin_add_item():
    if not current_user.is_admin:
        return redirect(url_for('index'))
    
    name = request.form.get('name')
    category = request.form.get('category')
    description = request.form.get('description')
    price = float(request.form.get('price'))
    image_url = request.form.get('image_url')

    new_item = MenuItem(name=name, category=category, description=description, price=price, image_url=image_url)
    db.session.add(new_item)
    db.session.commit()
    flash('Item added successfully.', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/delete/<int:item_id>', methods=['POST'])
@login_required
def admin_delete_item(item_id):
    if not current_user.is_admin:
        return redirect(url_for('index'))
    
    item = MenuItem.query.get_or_404(item_id)
    db.session.delete(item)
    db.session.commit()
    flash('Item deleted.', 'success')
    return redirect(url_for('admin_dashboard'))

# Setup Database
with app.app_context():
    db.create_all()
    
    # Create Admin User if not exists
    admin = User.query.filter_by(email='admin@texasdine.com').first()
    if not admin:
        admin = User(username='Admin', email='admin@texasdine.com', is_admin=True)
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        print("Admin user created (admin@texasdine.com / admin123)")

    if not MenuItem.query.first():
        sample_items = [
            MenuItem(name='BBQ Ribs', description='Slow-cooked pork ribs with our signature BBQ sauce', price=18.99, category='Main', image_url='https://images.unsplash.com/photo-1544025162-d76694265947?ixlib=rb-1.2.1&auto=format&fit=crop&w=1349&q=80'),
            MenuItem(name='Texas Burger', description='Juicy beef patty with bacon, cheese, and onion rings', price=14.50, category='Main', image_url='https://images.unsplash.com/photo-1568901346375-23c9450c58cd?ixlib=rb-1.2.1&auto=format&fit=crop&w=1502&q=80'),
            MenuItem(name='Buffalo Wings', description='Spicy chicken wings served with ranch dressing', price=10.99, category='Starters', image_url='https://images.unsplash.com/photo-1567620832903-9fc6debc209f?ixlib=rb-1.2.1&auto=format&fit=crop&w=800&q=60'),
            MenuItem(name='Pecan Pie', description='Classic southern pecan pie', price=6.50, category='Dessert', image_url='https://images.unsplash.com/photo-1565538421876-0f4f91d5778b?ixlib=rb-1.2.1&auto=format&fit=crop&w=800&q=60')
        ]
        db.session.add_all(sample_items)
        db.session.commit()
        print("Database seeded!")

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')
