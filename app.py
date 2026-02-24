from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user
import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'

db = SQLAlchemy(app)

login_manager = LoginManager()
login_manager.init_app(app)

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(100))
    weight = db.Column(db.Float)
    date = db.Column(db.DateTime, default=datetime.datetime.utcnow)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def home():
    return render_template("index.html")

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        user = User(
            name=request.form['name'],
            email=request.form['email'],
            password=request.form['password']
        )
        db.session.add(user)
        db.session.commit()
        return redirect(url_for('login'))
    return render_template("register.html")

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(email=request.form['email']).first()
        if user and user.password == request.form['password']:
            login_user(user)
            return redirect(url_for('dashboard'))
    return render_template("login.html")

@app.route('/dashboard', methods=['GET','POST'])
@login_required
def dashboard():
    result = None

    if request.method == 'POST':
        age = int(request.form['age'])
        weight = float(request.form['weight'])
        height = float(request.form['height'])
        goal = request.form['goal']

        bmi = round(weight / ((height/100)**2), 2)
        bmr = (10 * weight) + (6.25 * height) - (5 * age) + 5

        calories = bmr - 400 if goal == "weight_loss" else                    bmr + 400 if goal == "muscle_gain" else bmr

        if goal == "weight_loss":
            plan = "HIIT + Cardio 5 days/week"
        elif goal == "muscle_gain":
            plan = "Push Pull Legs 6 days/week"
        else:
            plan = "Balanced Strength 4 days/week"

        result = {
            "bmi": bmi,
            "calories": round(calories),
            "plan": plan
        }

    return render_template("dashboard.html", result=result)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
