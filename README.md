# Taxi App

# 1. Clone or extract the project
git clone <your-repo-url> mytaxi
cd mytaxi

# 2. Create & activate a virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# 3. Install dependencies
pip install -r requirements.txt

# 4. (Optional) copy your taxinew.db into the project folder if you want the same data
#    Put taxinew.db next to your app file (same folder where app.py lives).

# 5. Run the app
# Option A: with flask CLI
$env:FLASK_APP = "app.py"    # or the filename that contains app
$env:FLASK_ENV = "development"
flask run

# Option B: run directly
python app.py

# phno validation
edit_driver and booknow and edit_trip

# alternate phno
edit_driver

# age validation
edit_driver and booknow and edit_trip

# export trip
pip install openpyxl