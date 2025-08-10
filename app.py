from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import chatbot1  # Your chatbot1.py file with chat_with_cohere function

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'  # Change this in production!
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# User model
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

chat_history = []

@app.route('/')
def home():
    return redirect(url_for('login'))

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        confirm = request.form.get('confirm', '').strip()

        if not username or not password or not confirm:
            flash('Please fill all fields', 'error')
            return render_template('signup.html')

        if password != confirm:
            flash('Passwords do not match', 'error')
            return render_template('signup.html')

        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'error')
            return render_template('signup.html')

        new_user = User(username=username)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()

        flash('Signup successful! Please log in.', 'success')
        return redirect(url_for('login'))

    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('chatpage'))
        else:
            flash('Invalid username or password', 'error')

    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'success')
    return redirect(url_for('login'))

@app.route('/chatpage')
@login_required
def chatpage():
    return render_template('index.html', history=chat_history, username=current_user.username)

@app.route('/chat', methods=['POST'])
@login_required
def chat():
    user_message = request.form.get("message", "").strip()
    if not user_message:
        return jsonify({"error": "Empty message"}), 400

    bot_reply = chatbot1.chat_with_cohere(user_message)
    formatted_reply = format_response(bot_reply)

    chat_history.append({"user": user_message, "bot": formatted_reply})

    return jsonify({"reply": formatted_reply})

def format_response(text):
    lines = text.split("\n")
    html_output = ""

    if lines:
        html_output += f"<h2>{lines[0]}</h2>"
    if len(lines) > 1:
        html_output += f"<h3>{lines[1]}</h3>"
    if len(lines) > 2:
        html_output += "<ul>"
        for line in lines[2:]:
            if line.strip():
                html_output += f"<li>{line.strip()}</li>"
        html_output += "</ul>"

    return html_output

if __name__ == "__main__":
    with app.app_context():
        db.create_all()  # Creates tables fresh on startup
    app.run(debug=True)
