from flask import Flask, render_template, request, redirect, flash, url_for, session
from flask_sqlalchemy import SQLAlchemy
import os
import sqlite3


app = Flask(__name__)
app.secret_key = "123"

# ---------------- Admin Credentials ----------------
ADMIN_USER = "admin"
ADMIN_PASS = "admin123"

# ---------------- SQLite Configuration ----------------
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
db_path = os.path.join(BASE_DIR, 'taxinew.db')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + db_path
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
# ------------------ Fix missing column ------------------
# def add_missing_column():
#     conn = sqlite3.connect(db_path)
#     cursor = conn.cursor()
#     try:
#         cursor.execute(
#             "ALTER TABLE trip ADD COLUMN passengers_accompanying INTEGER DEFAULT 0;"
#         )
#         print("Column 'passengers_accompanying' added successfully!")
#     except sqlite3.OperationalError:
#         # This happens if the column already exists
#         print("Column 'passengers_accompanying' already exists.")
#     conn.commit()
#     conn.close()

# Call this function once when starting the app
# add_missing_column()
# --------------------------------------------------------

# ---------------- Models ----------------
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
    trips = db.relationship('Trip', backref='driver', cascade="all, delete-orphan")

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
    trips = db.relationship('Trip', backref='car', cascade="all, delete-orphan")

class Trip(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    driver_id = db.Column(db.Integer, db.ForeignKey('driver.id'))
    car_id = db.Column(db.Integer, db.ForeignKey('car.id'))
    pickup_location = db.Column(db.String(200))
    drop_location = db.Column(db.String(200))
    trip_date = db.Column(db.String(50))
    distance_km = db.Column(db.Float)
    fare_type = db.Column(db.String(50))
    car_type = db.Column(db.String(50))
    total_fare = db.Column(db.Float)
    customer_name = db.Column(db.String(100))
    customer_phone = db.Column(db.String(50))
    customer_age = db.Column(db.Integer)
    notes = db.Column(db.Text)
    passengers_accompanying = db.Column(db.Integer)


# Create tables
with app.app_context():
    db.create_all()

# ---------------- Login ----------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username == ADMIN_USER and password == ADMIN_PASS:
            session['admin_logged_in'] = True
            flash("✅ Login successful", "success")
            return redirect(url_for('dashboard'))
        else:
            flash("❌ Invalid credentials", "danger")
            return redirect(url_for('login'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('admin_logged_in', None)
    flash("🚪 Logged out successfully", "info")
    return redirect(url_for('login'))

@app.route('/')
def index():
    return render_template('index.html')
# @app.route('/home')
# def index():
#     return render_template('index.html')

# ---------------- Dashboard ----------------
@app.route('/dashboard')
def dashboard():
    if not session.get('admin_logged_in'):
        flash("⚠️ Please login as admin", "warning")
        return redirect(url_for('login'))

    drivers = Driver.query.order_by(Driver.id.desc()).all()
    cars = Car.query.order_by(Car.id.desc()).all()
    trips = Trip.query.order_by(Trip.id.desc()).all()
    return render_template('dashhhhhh.html', drivers=drivers, cars=cars, trips=trips)
@app.route('/confirmation/<int:booking_id>')
def booking_confirmation(booking_id):
    booking = Trip.query.get_or_404(booking_id)

    # Default charges
    driver_charge = 300
    padi_charge = 500

    # Fare calculation
    if booking.fare_type == "per_km":
        rate = 13 if booking.car_type == "ac" else 12
        distance_fare = booking.distance_km * rate
    else:  # per_day
        rate = None
        if booking.distance_km <= 250:
            distance_fare = 0
        else:
            extra_km = booking.distance_km - 250
            distance_fare = extra_km * (13 if booking.car_type == "ac" else 12)

    return render_template(
        'confirmation.html',
        booking=booking,
        rate=rate,
        distance_fare=distance_fare,
        driver_charge=driver_charge,
        padi_charge=padi_charge
    )


# ---------------- Add / Edit Driver ----------------
@app.route('/add_driver', methods=['GET', 'POST'])
def add_driver():
    if request.method == 'POST':
        driver = Driver(
            name=request.form['driver_name'],
            age=request.form['driver_age'],
            phone=request.form['driver_phone'],
            email=request.form['driver_email'],
            license=request.form['driver_license'],
            expiry=request.form['driver_expiry'],
            address=request.form['driver_address'],
            notes=request.form['driver_notes']
        )
        db.session.add(driver)
        db.session.commit()
        flash("✅ Driver added successfully!", "success")
        return redirect(url_for('dashboard'))

    empty_driver = {
        'name':'', 'age':'', 'phone':'', 'email':'', 
        'license':'', 'expiry':'', 'address':'', 'notes':''
    }
    return render_template('edit_driver.html', driver=empty_driver, is_new=True)
@app.route('/edit_driver/<int:driver_id>', methods=['GET', 'POST'])
def edit_driver(driver_id):
    driver = Driver.query.get_or_404(driver_id)

    if request.method == 'POST':
        driver.name = request.form['driver_name']
        driver.age = request.form['driver_age']
        driver.phone = request.form['driver_phone']
        driver.email = request.form['driver_email']
        driver.license = request.form['driver_license']
        driver.expiry = request.form['driver_expiry']
        driver.address = request.form['driver_address']
        driver.notes = request.form['driver_notes']
        db.session.commit()
        flash("✅ Driver updated successfully!", "success")
        return redirect(url_for('dashboard'))

    return render_template('edit_driver.html', driver=driver)


@app.route('/delete_driver/<int:driver_id>')
def delete_driver(driver_id):
    driver = Driver.query.get_or_404(driver_id)
    db.session.delete(driver)
    db.session.commit()
    flash("Driver deleted successfully!", "danger")
    return redirect(url_for('dashboard'))


# ---------------- Add / Edit Car ----------------
@app.route('/add_car', methods=['GET', 'POST'])
def add_car():
    if request.method == 'POST':
        car = Car(
            make=request.form['car_make'],
            model=request.form['car_model'],
            year=request.form['car_year'],
            license_plate=request.form['car_license'],
            insurance_no=request.form['car_insurance'],
            color=request.form['car_color'],
            seating_capacity=request.form['car_seating'],
            notes=request.form['car_notes']
        )
        db.session.add(car)
        db.session.commit()
        flash("✅ Car added successfully!", "success")
        return redirect(url_for('dashboard'))

    empty_car = {
        'make':'', 'model':'', 'year':'', 'license_plate':'', 
        'insurance_no':'', 'color':'', 'seating_capacity':'', 'notes':''
    }
    return render_template('edit_car.html', car=empty_car, is_new=True)

@app.route('/edit_car/<int:car_id>', methods=['GET', 'POST'])
def edit_car(car_id):
    car = Car.query.get_or_404(car_id)

    if request.method == 'POST':
        car.make = request.form['car_make']
        car.model = request.form['car_model']
        car.year = request.form['car_year']
        car.license_plate = request.form['car_license']
        car.insurance_no = request.form['car_insurance']
        car.color = request.form['car_color']
        car.seating_capacity = request.form['car_seating']
        car.notes = request.form['car_notes']
        db.session.commit()
        flash("✅ Car updated successfully!", "success")
        return redirect(url_for('dashboard'))

    return render_template('edit_car.html', car=car)


@app.route('/delete_car/<int:car_id>')
def delete_car(car_id):
    car = Car.query.get_or_404(car_id)
    db.session.delete(car)
    db.session.commit()
    flash("Car deleted successfully!", "danger")
    return redirect(url_for('dashboard'))


# ---------------- Book Trip ----------------
@app.route('/booknow', methods=['GET', 'POST'])
def booknow():
    drivers = Driver.query.order_by(Driver.name).all()
    cars = Car.query.order_by(Car.make).all()

    if request.method == "POST":
        # Get form data
        distance_km = float(request.form['distance_km'])
        car_type = request.form['car_type']
        fare_type = request.form['fare_type']

        # Default charges
        driver_charge = 300
        padi_charge = 500

        # Fare calculation
        if fare_type == "per_km":
            rate = 13 if car_type == "ac" else 12
            distance_fare = distance_km * rate
            total_fare = distance_fare + driver_charge + padi_charge
        else:  # per_day
            rate = None
            if distance_km <= 250:
                distance_fare = 0
                total_fare = (1200 if car_type == "ac" else 1000) + driver_charge + padi_charge
            else:
                extra_km = distance_km - 250
                distance_fare = extra_km * (13 if car_type == "ac" else 12)
                total_fare = (1000 + distance_fare + driver_charge + padi_charge)

        # Create trip
        trip = Trip(
            driver_id=request.form['driver_id'],
            car_id=request.form['car_id'],
            pickup_location=request.form['pickup_location'],
            drop_location=request.form['drop_location'],
            trip_date=request.form['trip_date'],
            distance_km=distance_km,
            fare_type=fare_type,
            car_type=car_type,
            total_fare=total_fare,
            customer_name=request.form['customer_name'],
            customer_phone=request.form['customer_phone'],
            customer_age=request.form['customer_age'],
            notes=request.form['trip_notes'],
            passengers_accompanying=request.form.get('passengers_accompanying', 0)
        )

        db.session.add(trip)
        db.session.commit()

        # Redirect to confirmation with calculated fare details
        return redirect(url_for('booking_confirmation', booking_id=trip.id))

    return render_template('booknow.html', drivers=drivers, cars=cars)



# ---------------- Edit / Delete Trip ----------------
@app.route("/edit_trip/<int:trip_id>", methods=["GET", "POST"])
def edit_trip(trip_id):
    trip = Trip.query.get_or_404(trip_id)
    drivers = Driver.query.order_by(Driver.name).all()
    cars = Car.query.order_by(Car.make).all()

    if request.method == "POST":
        trip.customer_name = request.form["customer_name"]
        trip.customer_phone = request.form["customer_phone"]
        trip.customer_age = request.form["customer_age"]
        trip.driver_id = request.form["driver_id"]
        trip.car_id = request.form["car_id"]
        trip.pickup_location = request.form["pickup_location"]
        trip.drop_location = request.form["droploc"]
        trip.trip_date = request.form["trip_date"]
        trip.distance_km = float(request.form["distance_km"])
        trip.fare_type = request.form["fare_type"]
        trip.car_type = request.form["car_type"]
        # trip.notes = request.form.get["notes", ""]

        # Recalculate fare
        driver_charge = 300
        padi_charge = 500
        if trip.fare_type == "per_km":
            trip.total_fare = trip.distance_km * (13 if trip.car_type=="ac" else 12) + driver_charge + padi_charge
        else:
            if trip.distance_km <= 250:
                trip.total_fare = 1200 if trip.car_type == "ac" else 1000
            else:
                extra_km = trip.distance_km - 250
                trip.total_fare = 1000 + extra_km * (13 if trip.car_type=="ac" else 12) + driver_charge + padi_charge

        db.session.commit()
        flash("Trip updated successfully!", "success")
        return redirect(url_for("dashboard"))

    return render_template("edit_trip.html", trip=trip, drivers=drivers, cars=cars)


@app.route("/delete_trip/<int:trip_id>")
def delete_trip(trip_id):
    trip = Trip.query.get_or_404(trip_id)
    db.session.delete(trip)
    db.session.commit()
    flash("Trip deleted successfully!", "danger")
    return redirect(url_for("dashboard"))


# ---------------- Run App ----------------
if __name__ == '__main__':
    app.run(debug=True)
