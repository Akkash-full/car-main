# from flask import Flask, render_template, request, redirect, flash, url_for, session
# from flask_sqlalchemy import SQLAlchemy
# from datetime import datetime, timedelta
# from apscheduler.schedulers.background import BackgroundScheduler
# from twilio.rest import Client
# from werkzeug.security import generate_password_hash, check_password_hash
# import os, random, secrets
# from flask_migrate import Migrate

# # ---------------- FLASK APP ----------------
# app = Flask(__name__)
# app.secret_key = secrets.token_hex(16)  # Secure session key

# # ---------------- DATABASE CONFIG ----------------
# BASE_DIR = os.path.abspath(os.path.dirname(__file__))
# app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(BASE_DIR, 'taxi_system.db')
# app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# db = SQLAlchemy(app)

# migrate = Migrate(app, db)

# # ---------------- TWILIO CONFIG ----------------
# TWILIO_SID = os.getenv("TWILIO_SID")
# TWILIO_TOKEN = os.getenv("TWILIO_TOKEN")
# TWILIO_PHONE = os.getenv("TWILIO_PHONE")
# twilio_client = Client(TWILIO_SID, TWILIO_TOKEN) if TWILIO_SID and TWILIO_TOKEN else None

# # ---------------- ADMIN CREDENTIALS ----------------
# ADMIN_USER = "admin"
# ADMIN_PASS = "admin123"

# # ---------------- MODELS ----------------
# with app.app_context():
#     try:
#         db.session.execute("ALTER TABLE car ADD COLUMN status TEXT DEFAULT 'available';")
#     except Exception:
#         pass
#     try:
#         db.session.execute("ALTER TABLE car ADD COLUMN emi_date TEXT;")
#     except Exception:
#         pass
#     try:
#         db.session.execute("ALTER TABLE car ADD COLUMN service_date TEXT;")
#     except Exception:
#         pass
#     db.session.commit()
# with app.app_context():
#     db.create_all()



# class User(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     username = db.Column(db.String(100), nullable=False)
#     email = db.Column(db.String(100), unique=True, nullable=False)
#     phone = db.Column(db.String(15), nullable=False)
#     password = db.Column(db.String(200), nullable=False)
#     otp = db.Column(db.String(10))
#     otp_generated_at = db.Column(db.DateTime)
#     verified = db.Column(db.Boolean, default=False)

# class Driver(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     name = db.Column(db.String(100))
#     age = db.Column(db.Integer)
#     phone = db.Column(db.String(50))
#     email = db.Column(db.String(100))
#     license = db.Column(db.String(50))
#     expiry = db.Column(db.String(50))
#     address = db.Column(db.String(200))
#     notes = db.Column(db.Text)
#     trips = db.relationship('Trip', backref='driver', cascade="all, delete-orphan")

# class Car(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     make = db.Column(db.String(100))
#     model = db.Column(db.String(100))
#     year = db.Column(db.String(10))
#     license_plate = db.Column(db.String(50))
#     insurance_no = db.Column(db.String(50))
#     color = db.Column(db.String(50))
#     seating_capacity = db.Column(db.Integer)
#     notes = db.Column(db.Text)
#     status = db.Column(db.String(50), default="available")  # keep only this
#     emi_date = db.Column(db.String(50), nullable=True)
#     service_date = db.Column(db.String(50), nullable=True)
#     trips = db.relationship('Trip', backref='car', cascade="all, delete-orphan")



# class Trip(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     driver_id = db.Column(db.Integer, db.ForeignKey('driver.id'))
#     car_id = db.Column(db.Integer, db.ForeignKey('car.id'))
#     pickup_location = db.Column(db.String(200))
#     drop_location = db.Column(db.String(200))
#     trip_date = db.Column(db.String(50))
#     distance_km = db.Column(db.Float)
#     fare_type = db.Column(db.String(50))
#     car_type = db.Column(db.String(50))
#     total_fare = db.Column(db.Float)
#     customer_name = db.Column(db.String(100))
#     customer_email = db.Column(db.String(100))          # new
#     customer_phone = db.Column(db.String(50))
#     customer_age = db.Column(db.Integer)
#     notes = db.Column(db.Text)
#     passengers_accompanying = db.Column(db.Integer)

#     with app.app_context():
#         db.create_all()



# # ---------------- HOME ----------------
# @app.route('/')
# def index():
#     trips = []
#     if 'user_email' in session:
#         trips = Trip.query.filter_by(customer_email=session['user_email']).all()
#     return render_template('index.html', trips=trips)


# # ---------------- LOGIN ----------------
# @app.route('/login', methods=['GET', 'POST'])
# def login():
#     if request.method == 'POST':
#         username_email = request.form['username']
#         password = request.form['password']

#         # Admin login
#         if username_email == ADMIN_USER and password == ADMIN_PASS:
#             session['admin_logged_in'] = True
#             flash("✅ Admin logged in successfully", "success")
#             return redirect(url_for('dashboard'))

#         # User login
#         user = User.query.filter(
#             (User.username == username_email) | (User.email == username_email)
#         ).first()

#         if user and check_password_hash(user.password, password):
#             session['user_logged_in'] = True
#             session['user_email'] = user.email
#             flash(f"✅ Welcome {user.username}!", "success")
#             return redirect(url_for('index'))

#         flash("❌ Invalid credentials", "danger")

#     return render_template('login.html')

# # ---------------- LOGOUT ----------------
# @app.route('/logout')
# def logout():
#     session.clear()
#     flash("✅ Logged out", "success")
#     return redirect(url_for('login'))

# # ---------------- REGISTER ----------------
# @app.route('/register', methods=['GET', 'POST'])
# def register():
#     if request.method == 'POST':
#         username = request.form['username']
#         email = request.form['email']
#         phone = request.form['phone']
#         password = request.form['password']
#         confirm_password = request.form['confirm_password']

#         # Check if passwords match
#         if password != confirm_password:
#             flash("❌ Passwords do not match", "danger")
#             return redirect(url_for('register'))

#         # Check if email already exists
#         if User.query.filter_by(email=email).first():
#             flash("⚠️ Email already registered", "warning")
#             return redirect(url_for('login'))

#         # Hash the password and save the user
#         hashed_password = generate_password_hash(password)
#         user = User(username=username, email=email, phone=phone, password=hashed_password)
#         db.session.add(user)
#         db.session.commit()

#         # Log in the user automatically after registration
#         session['user_email'] = email
#         flash("✅ Registration successful! You are now logged in.", "success")
#         return redirect(url_for('index'))

#     return render_template('register.html')




# # @app.route('/register', methods=['GET', 'POST'])
# # def register():
# #     if request.method == 'POST':
# #         username = request.form['username']
# #         email = request.form['email']
# #         phone = request.form['phone']
# #         password = request.form['password']
# #         confirm_password = request.form['confirm_password']

# #         if password != confirm_password:
# #             flash("❌ Passwords do not match", "danger")
# #             return redirect(url_for('register'))

# #         if User.query.filter_by(email=email).first():
# #             flash("⚠️ Email already registered", "warning")
# #             return redirect(url_for('login'))

# #         hashed_password = generate_password_hash(password)
# #         otp = str(random.randint(1000, 9999))
# #         user = User(username=username, email=email, phone=phone, password=hashed_password,
# #                     otp=otp, otp_generated_at=datetime.utcnow())
# #         db.session.add(user)
# #         db.session.commit()
# #         session['temp_user'] = email

# #         if twilio_client:
# #             try:
# #                 twilio_client.messages.create(
# #                     body=f"Your OTP is {otp}",
# #                     from_=TWILIO_PHONE,
# #                     to=phone
# #                 )
# #             except Exception as e:
# #                 print("Twilio error:", e)
# #         else:
# #             print("OTP:", otp)

# #         flash("✅ OTP sent to your phone", "success")
# #         return redirect(url_for('verify_otp'))
# #     return render_template('register.html')

# # ---------------- RESEND OTP ----------------
# # @app.route('/resend_otp', methods=['POST'])
# # def resend_otp():
# #     email = session.get('temp_user')
# #     if not email:
# #         flash("⚠️ No user to resend OTP. Register first.", "warning")
# #         return redirect(url_for('register'))

# #     user = User.query.filter_by(email=email).first()
# #     otp = str(random.randint(1000, 9999))
# #     user.otp = otp
# #     user.otp_generated_at = datetime.utcnow()
# #     db.session.commit()

# #     if twilio_client:
# #         try:
# #             twilio_client.messages.create(
# #                 body=f"Your OTP is {otp}",
# #                 from_=TWILIO_PHONE,
# #                 to=user.phone
# #             )
# #         except Exception as e:
# #             print("Twilio error:", e)
# #     else:
# #         print("OTP:", otp)

# #     flash("✅ OTP resent", "success")
# #     return redirect(url_for('verify_otp'))

# # ---------------- VERIFY OTP ----------------
# # @app.route('/verify_otp', methods=['GET', 'POST'])
# # def verify_otp():
# #     email = session.get('temp_user')
# #     if not email:
# #         flash("⚠️ No user to verify. Register first.", "warning")
# #         return redirect(url_for('register'))

# #     user = User.query.filter_by(email=email).first()
# #     if request.method == 'POST':
# #         entered_otp = request.form['otp']
# #         if datetime.utcnow() - user.otp_generated_at > timedelta(minutes=5):
# #             flash("⏰ OTP expired. Please resend", "warning")
# #             return redirect(url_for('verify_otp'))
# #         if entered_otp == user.otp:
# #             user.verified = True
# #             db.session.commit()
# #             flash("✅ OTP verified! Login now.", "success")
# #             return redirect(url_for('login'))
# #         flash("❌ Invalid OTP", "danger")
# #     return render_template('verify_otp.html')

# # ---------------- DASHBOARD ----------------
# @app.route('/dashboard')
# def dashboard():
#     if not session.get('admin_logged_in'):
#         flash("⚠️ Admin login required", "warning")
#         return redirect(url_for('login'))
#     drivers = Driver.query.all()
#     cars = Car.query.all()
#     trips = Trip.query.all()
#     return render_template('dashboard.html', drivers=drivers, cars=cars, trips=trips)

# # ---------------- DRIVER CRUD ----------------
# @app.route('/add_driver', methods=['GET', 'POST'])
# @app.route('/edit_driver/<int:driver_id>', methods=['GET', 'POST'])
# def add_driver(driver_id=None):
#     driver = Driver.query.get(driver_id) if driver_id else None
#     if request.method == 'POST':
#         data = request.form
#         if driver:
#             driver.name = data['driver_name']
#             driver.age = data['driver_age']
#             driver.phone = data['driver_phone']
#             driver.email = data['driver_email']
#             driver.license = data['driver_license']
#             driver.expiry = data['driver_expiry']
#             driver.address = data['driver_address']
#             driver.notes = data['driver_notes']
#         else:
#             driver = Driver(
#                 name=data['driver_name'],
#                 age=data['driver_age'],
#                 phone=data['driver_phone'],
#                 email=data['driver_email'],
#                 license=data['driver_license'],
#                 expiry=data['driver_expiry'],
#                 address=data['driver_address'],
#                 notes=data['driver_notes']
#             )
#             db.session.add(driver)
#         db.session.commit()
#         flash("✅ Driver saved", "success")
#         return redirect(url_for('dashboard'))
#     return render_template('add_driver.html', driver=driver)

# @app.route('/delete_driver/<int:driver_id>')
# def delete_driver(driver_id):
#     driver = Driver.query.get_or_404(driver_id)
#     db.session.delete(driver)
#     db.session.commit()
#     flash("🗑️ Driver deleted", "success")
#     return redirect(url_for('dashboard'))


# @app.route('/delete_car/<int:car_id>')
# def delete_car(car_id):
#     car = Car.query.get_or_404(car_id)
#     db.session.delete(car)
#     db.session.commit()
#     flash("🗑️ Car deleted", "success")
#     return redirect(url_for('dashboard'))


# # ---------------- CAR CRUD ----------------
# @app.route('/add_car', methods=['GET', 'POST'])
# @app.route('/edit_car/<int:car_id>', methods=['GET', 'POST'])
# def add_car(car_id=None):
#     car = Car.query.get(car_id) if car_id else None

#     if request.method == 'POST':
#         data = request.form

#         if car:
#             # Update existing car
#             car.make = data['car_make']
#             car.model = data['car_model']
#             car.year = data['car_year']
#             car.license_plate = data['car_license']
#             car.insurance_no = data['car_insurance']
#             car.color = data['car_color']
#             car.seating_capacity = int(data['car_seating'])
#             car.notes = data['car_notes']
#             car.status = data['car_status']
#             car.emi_date = data['car_emi_date'] or None
#             car.service_date = data['car_service_date'] or None
#         else:
#             # Create new car
#             car = Car(
#                 make=data['car_make'],
#                 model=data['car_model'],
#                 year=data['car_year'],
#                 license_plate=data['car_license'],
#                 insurance_no=data['car_insurance'],
#                 color=data['car_color'],
#                 seating_capacity=int(data['car_seating']),
#                 notes=data['car_notes'],
#                 status=data['car_status'],
#                 emi_date=data['car_emi_date'] or None,
#                 service_date=data['car_service_date'] or None
#             )
#             db.session.add(car)  # Only add when creating a new instance

#         db.session.commit()
#         flash("✅ Car saved", "success")
#         return redirect(url_for('dashboard'))

#     # GET request
#     return render_template('add_car.html', car=car)


# # ---------------- BOOK NOW ----------------
# @app.route('/booknow', methods=['GET', 'POST'])
# def booknow():
#     drivers = Driver.query.all()
#     cars = Car.query.all()

#     if request.method == 'POST':
#         if 'user_email' not in session:
#             flash("⚠️ Please login to book a trip", "warning")
#             return redirect(url_for('login'))

#         data = request.form
#         distance_km = float(data['distance_km'])
#         car_type = data['car_type']
#         fare_type = data['fare_type']
#         driver_charge = 300
#         padi_charge = 500

#         # Fare calculation
#         if fare_type == "per_km":
#             rate = 13 if car_type == "ac" else 12
#             total_fare = distance_km * rate + driver_charge + padi_charge
#         else:
#             base = 1200 if car_type == "ac" else 1000
#             extra = max(0, distance_km - 250) * (13 if car_type == "ac" else 12)
#             total_fare = base + extra + driver_charge + padi_charge

#         trip = Trip(
#             driver_id=data['driver_id'],
#             car_id=data['car_id'],
#             pickup_location=data['pickup_location'],
#             drop_location=data['drop_location'],
#             trip_date=data['trip_date'],
#             distance_km=distance_km,
#             fare_type=fare_type,
#             car_type=car_type,
#             total_fare=total_fare,
#             customer_name=data['customer_name'],
#             customer_email=session['user_email'],       # link with logged-in user
#             customer_phone=data['customer_phone'],
#             customer_age=int(data['customer_age']),
#             notes=data.get('trip_notes', ''),
#             passengers_accompanying=int(data.get('passengers_accompanying', 0))
#         )
#         db.session.add(trip)
#         # Update car status
#         car = Car.query.get(data['car_id'])
#         car.status = data.get('car_status', 'booked')

#         db.session.commit()
#         flash("✅ Booking confirmed", "success")
#         return redirect(url_for('dashboard'))

#     return render_template('booknow.html', drivers=drivers, cars=cars)

# # cart route
# @app.route('/user_cart')
# def user_cart():
#     if 'user_email' not in session:
#         flash("⚠️ Please login to view your cart", "warning")
#         return redirect(url_for('login'))

#     user_email = session['user_email']
#     trips = Trip.query.filter_by(customer_email=user_email).all()
#     return render_template('user_cart.html', trips=trips)


# # ---------------- SMS ANNIVERSARY ----------------
# def send_sms(name, phone, date):
#     if not twilio_client:
#         print("⚠️ Twilio not configured.")
#         return
#     msg = f"📅 Hello {name}! Today marks the anniversary of your trip on {date}. Thank you!"
#     twilio_client.messages.create(body=msg, from_=TWILIO_PHONE, to=phone)

# def check_anniversary():
#     today = datetime.now()
#     trips = Trip.query.all()
#     for trip in trips:
#         trip_date = datetime.strptime(trip.trip_date, "%Y-%m-%d")
#         if trip_date.day == today.day and trip_date.month == today.month:
#             send_sms(trip.customer_name, trip.customer_phone, trip.trip_date)

# scheduler = BackgroundScheduler()
# scheduler.add_job(func=check_anniversary, trigger="interval", hours=24)
# scheduler.start()

# # ---------------- RUN ----------------
# if __name__ == "__main__":
#     app.run(debug=True)
from flask import Flask, render_template, request, redirect, flash, url_for, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os, secrets

# ---------------- FLASK APP ----------------
app = Flask(__name__)
app.secret_key = secrets.token_hex(16)

# ---------------- DATABASE CONFIG ----------------
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(BASE_DIR, 'taxi_system.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


# ---------------- ADMIN CREDENTIALS ----------------
ADMIN_USER = "admin"
ADMIN_PASS = "admin123"

# ---------------- MODELS ----------------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    phone = db.Column(db.String(15), nullable=False)
    password = db.Column(db.String(200), nullable=False)

class Driver(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    age = db.Column(db.Integer)
    phone = db.Column(db.String(50))
    email = db.Column(db.String(100))
    license = db.Column(db.String(50))
    expiry = db.Column(db.String(50))
    address = db.Column(db.String(200))
    notes = db.Column(db.Text)
    status = db.Column(db.String(50), default="available")
    trips = db.relationship('Trip', backref='driver', cascade="all, delete-orphan")

class Other_Driver(db.Model):
    __tablename__ = 'other_driver'   # ✔ MUST ADD THIS

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    age = db.Column(db.Integer)
    phone = db.Column(db.String(50))
    email = db.Column(db.String(100))
    license = db.Column(db.String(50))
    expiry = db.Column(db.String(50))
    address = db.Column(db.String(200))
    notes = db.Column(db.Text)
    status = db.Column(db.String(50), default="available")

    # Relationship ← MUST match FK in Trip
    trips = db.relationship('Trip', backref='other_driver', lazy=True)



class Car(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    make = db.Column(db.String(100))
    model = db.Column(db.String(100))
    year = db.Column(db.String(10))
    license_plate = db.Column(db.String(50))
    insurance_no = db.Column(db.String(50))
    color = db.Column(db.String(50))
    seating_capacity = db.Column(db.Integer)
    notes = db.Column(db.Text)
    status = db.Column(db.String(50), default="available")
    emi_date = db.Column(db.String(50), nullable=True)
    service_date = db.Column(db.String(50), nullable=True)
    trips = db.relationship('Trip', backref='car', cascade="all, delete-orphan")

class Trip(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    driver_id = db.Column(db.Integer, db.ForeignKey('driver.id'))
    other_driver_id = db.Column(db.Integer, db.ForeignKey('other_driver.id'), nullable=True)
    car_id = db.Column(db.Integer, db.ForeignKey('car.id'))
    pickup_location = db.Column(db.String(200))
    drop_location = db.Column(db.String(200))
    trip_date = db.Column(db.String(50))
    distance_km = db.Column(db.Float)
    fare_type = db.Column(db.String(50))
    car_type = db.Column(db.String(50))
    total_fare = db.Column(db.Float)
    customer_name = db.Column(db.String(100))
    customer_email = db.Column(db.String(100))
    customer_phone = db.Column(db.String(50))
    customer_age = db.Column(db.Integer)
    notes = db.Column(db.Text)
    passengers_accompanying = db.Column(db.Integer)
    booked_by = db.Column(db.String(20), default="guest")

# ---------------- CREATE TABLES ----------------
with app.app_context():
    db.create_all()

# ---------------- ROUTES ----------------
@app.route('/')
def index():
    trips = []
    if 'user_email' in session:
        trips = Trip.query.filter_by(customer_email=session['user_email']).all()
    return render_template('index.html', trips=trips)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username_email = request.form['username']
        password = request.form['password']

        # Admin login
        if username_email == ADMIN_USER and password == ADMIN_PASS:
            session['admin_logged_in'] = True
            flash("✅ Admin logged in successfully", "success")
            return redirect(url_for('dashboard'))

        # User login
        user = User.query.filter(
            (User.username == username_email) | (User.email == username_email)
        ).first()

        if user and check_password_hash(user.password, password):
            session['user_logged_in'] = True
            session['user_email'] = user.email
            flash(f"✅ Welcome {user.username}!", "success")
            return redirect(url_for('index'))

        # Invalid credentials
        flash("❌ Invalid credentials", "danger")
        return render_template('login.html')

    # GET request
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash("✅ Logged out", "success")
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        phone = request.form['phone']
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        if password != confirm_password:
            flash("❌ Passwords do not match", "danger")
            return redirect(url_for('register'))

        if User.query.filter_by(email=email).first():
            flash("⚠️ Email already registered", "warning")
            return redirect(url_for('login'))

        hashed_password = generate_password_hash(password)
        user = User(username=username, email=email, phone=phone, password=hashed_password)
        db.session.add(user)
        db.session.commit()

        session['user_email'] = email
        flash("✅ Registration successful! You are now logged in.", "success")
        return redirect(url_for('index'))

    return render_template('register.html')


@app.route('/dashboard')
def dashboard():
    if not session.get('admin_logged_in'):
        flash("⚠️ Admin login required", "warning")
        return redirect(url_for('login'))
    drivers = Driver.query.all()
    cars = Car.query.all()
    trips = Trip.query.all()
    return render_template('dashboard.html', drivers=drivers, cars=cars, trips=trips)
    

# You can add driver/car CRUD and booking routes similar to your current code
@app.route('/add_driver', methods=['GET', 'POST'])
@app.route('/edit_driver/<int:driver_id>', methods=['GET', 'POST'])
def add_driver(driver_id=None):
    driver = Driver.query.get(driver_id) if driver_id else None
    if request.method == 'POST':
        data = request.form
        if driver:
            driver.name = data['driver_name']
            driver.age = data['driver_age']
            driver.phone = data['driver_phone']
            driver.email = data['driver_email']
            driver.license = data['driver_license']
            driver.expiry = data['driver_expiry']
            driver.address = data['driver_address']
            driver.notes = data['driver_notes']
        else:
            driver = Driver(
            name=data['driver_name'],
            age=data['driver_age'],
            phone=data['driver_phone'],
            email=data['driver_email'],
            license=data['driver_license'],
            expiry=data['driver_expiry'],
            address=data['driver_address'],
            notes=data['driver_notes'],
            status=data['driver_status']
            )
        db.session.add(driver)

        db.session.commit()
        flash("✅ Driver saved", "success")
        return redirect(url_for('dashboard'))
    return render_template('add_driver.html', driver=driver)

@app.route('/delete_driver/<int:driver_id>')
def delete_driver(driver_id):
    driver = Driver.query.get_or_404(driver_id)
    db.session.delete(driver)
    db.session.commit()
    flash("🗑️ Driver deleted", "success")
    return redirect(url_for('dashboard'))

#outside driver

@app.route('/other_driver', methods=['GET', 'POST'])
def other_driver_join():
    if request.method == 'POST':
        data = request.form

        out_driver = Other_Driver(
            name=data['driver_name'],
            age=data['driver_age'],
            phone=data['driver_phone'],
            email=data['driver_email'],
            license=data['driver_license'],
            expiry=data['driver_expiry'],
            address=data['driver_address'],
            notes=data['driver_notes'],
            status="pending"  # They need admin approval
        )

        db.session.add(out_driver)
        db.session.commit()
        flash("✅ Driver registration submitted! Please wait for approval.", "success")
        return redirect(url_for('index'))

    return render_template('other_driver.html')

# # ---------------- CAR CRUD ----------------
@app.route('/add_car', methods=['GET', 'POST'])
@app.route('/edit_car/<int:car_id>', methods=['GET', 'POST'])
def add_car(car_id=None):
    car = Car.query.get(car_id) if car_id else None

    if request.method == 'POST':
        data = request.form

        if car:
            # Update existing car
            car.make = data['car_make']
            car.model = data['car_model']
            car.year = data['car_year']
            car.license_plate = data['car_license']
            car.insurance_no = data['car_insurance']
            car.color = data['car_color']
            car.seating_capacity = int(data['car_seating'])
            car.notes = data['car_notes']
            car.status = data['car_status']
            car.emi_date = data['car_emi_date'] or None
            car.service_date = data['car_service_date'] or None
        else:
            # Create new car
            car = Car(
                make=data['car_make'],
                model=data['car_model'],
                year=data['car_year'],
                license_plate=data['car_license'],
                insurance_no=data['car_insurance'],
                color=data['car_color'],
                seating_capacity=int(data['car_seating']),
                notes=data['car_notes'],
                status=data['car_status'],
                emi_date=data['car_emi_date'] or None,
                service_date=data['car_service_date'] or None
            )
            db.session.add(car)  # Only add when creating a new instance

        db.session.commit()
        flash("✅ Car saved", "success")
        return redirect(url_for('dashboard'))

    # GET request
    return render_template('add_car.html', car=car)
@app.route('/delete_car/<int:car_id>')
def delete_car(car_id):
    car = Car.query.get_or_404(car_id)
    db.session.delete(car)
    db.session.commit()
    flash("🗑️ Car deleted", "success")
    return redirect(url_for('dashboard'))


# # ---------------- BOOK NOW ----------------
@app.route('/booknow', methods=['GET', 'POST'])
def booknow():
    drivers = Driver.query.filter_by(status="available").all()
    cars = Car.query.filter_by(status="available").all()

    if request.method == 'POST':
        data = request.form
        car_id = data['car_id']
        driver_id = data['driver_id']
        trip_date = data['trip_date']

        # 🔒 Check if car already booked for this date
        existing_trip = Trip.query.filter_by(car_id=car_id, trip_date=trip_date).first()
        if existing_trip:
            flash("❌ This car is already booked for this date", "danger")
            return redirect(url_for('booknow'))

        # 🔒 Check if driver already booked for this date
        existing_driver = Trip.query.filter_by(driver_id=driver_id, trip_date=trip_date).first()
        if existing_driver:
            flash("❌ This driver is already booked for this date", "danger")
            return redirect(url_for('booknow'))

        distance_km = float(data['distance_km'])
        car_type = data['car_type']
        fare_type = data['fare_type']
        driver_charge = 300
        padi_charge = 500

        # ---- Fare Calculation ----
        if fare_type == "per_km":
            rate = 13 if car_type == "ac" else 12
            total_fare = distance_km * rate + driver_charge + padi_charge
        else:
            base = 1200 if car_type == "ac" else 1000
            extra = max(0, distance_km - 250) * (13 if car_type == "ac" else 12)
            total_fare = base + extra + driver_charge + padi_charge

        # ---- Identify who booked ----
        if 'admin_logged_in' in session:
            booked_by = "admin"
            customer_email = "admin@system.com"
        elif 'user_email' in session:
            booked_by = "user"
            customer_email = session['user_email']
        else:
            booked_by = "guest"
            customer_email = data.get('customer_email', "guest@nomail.com")

        # ---- Save trip ----
        trip = Trip(
            driver_id=driver_id,
            car_id=car_id,
            pickup_location=data['pickup_location'],
            drop_location=data['drop_location'],
            trip_date=trip_date,
            distance_km=distance_km,
            fare_type=fare_type,
            car_type=car_type,
            total_fare=total_fare,
            customer_name=data['customer_name'],
            customer_email=customer_email,
            customer_phone=data['customer_phone'],
            customer_age=int(data['customer_age']),
            notes=data.get('trip_notes', ''),
            passengers_accompanying=int(data.get('passengers_accompanying', 0)),
            booked_by=booked_by
        )

        db.session.add(trip)

        # ---- Update Car Status ----
        car = Car.query.get(car_id)
        car.status = "booked"


        db.session.commit()

        # ---- Redirect ----
        if booked_by == "admin":
            flash("✅ Admin Booking successfully", "success")
            return redirect(url_for('dashboard'))
        elif booked_by == "user":
            flash("✅ Your Booking confirmed!", "success")
            return redirect(url_for('user_cart'))
        else:
            flash("✅ Guest Booking saved!", "success")
            return redirect(url_for('index'))

    return render_template('booknow.html', drivers=drivers, cars=cars)



#delete trip route
@app.route('/delete_trip/<int:trip_id>')
def delete_trip(trip_id):
    trip = Trip.query.get_or_404(trip_id)

    # RESET CAR STATUS
    if trip.car:
        trip.car.status = "available"

    db.session.delete(trip)
    db.session.commit()

    flash("Trip deleted successfully", "success")
    return redirect(url_for('dashboard'))



# # cart route
@app.route('/user_cart')
def user_cart():
    if 'user_email' not in session:
        flash("⚠️ Please login to view your cart", "warning")
        return redirect(url_for('login'))

    user_email = session['user_email']
    trips = Trip.query.filter_by(customer_email=user_email).all()
    return render_template('user_cart.html', trips=trips)

#cancel trip route
@app.route('/cancel_trip/<int:trip_id>')
def cancel_trip(trip_id):
    if 'user_email' not in session:
        flash("⚠️ Please login to cancel your trip", "warning")
        return redirect(url_for('login'))

    trip = Trip.query.get_or_404(trip_id)
    if trip.customer_email != session['user_email']:
        flash("❌ You can only cancel your own trips", "danger")
        return redirect(url_for('user_cart'))

    # Reset car status
    if trip.car:
        trip.car.status = "available"

    db.session.delete(trip)
    db.session.commit()
    flash("✅ Trip cancelled successfully", "success")
    return redirect(url_for('user_cart'))



from flask import send_file
import pandas as pd
from io import BytesIO

@app.route('/export_trips_excel')
def export_trips_excel():
    if not session.get('admin_logged_in'):
        flash("⚠️ Admin login required", "warning")
        return redirect(url_for('login'))

    trips = Trip.query.all()

    # Prepare trip data for export
    data = []
    for t in trips:
        data.append({
            "Trip ID": t.id,
            "Customer Name": t.customer_name,
            "Customer Email": t.customer_email,
            "Customer Phone": t.customer_phone,
            "Driver": t.driver.name if t.driver else "-",
            "Car": f"{t.car.make} {t.car.model}" if t.car else "-",
            "Pickup Location": t.pickup_location,
            "Drop Location": t.drop_location,
            "Trip Date": t.trip_date,
            "Distance (km)": t.distance_km,
            "Fare Type": t.fare_type,
            "Car Type": t.car_type,
            "Total Fare (₹)": t.total_fare,
            "Passengers": t.passengers_accompanying,
            "Booked By": t.booked_by,
        })

    if not data:
        flash("⚠️ No trips found to export.", "warning")
        return redirect(url_for('dashboard'))

    # Create DataFrame
    df = pd.DataFrame(data)

    # Save Excel to memory (no file on disk)
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Trips')
    output.seek(0)

    # Send file as download
    return send_file(
        output,
        as_attachment=True,
        download_name=f"Trips_Report_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
@app.route('/driver_cart')
def driver_cart():
    # Only show approved drivers
    drivers = Other_Driver.query.filter_by(status="approved").all()
    return render_template('driver_cart.html', drivers=drivers)

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)
