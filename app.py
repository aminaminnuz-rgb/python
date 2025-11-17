from flask import Flask, render_template, redirect, request, url_for
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config['SECRET_KEY'] = 'yoursecretkey'

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# ----- In-memory "database" -----
users = {}  # username -> {password_hash, User object}
tasks = {}  # username -> list of tasks

# ----- User class -----
class User(UserMixin):
    def __init__(self, username):
        self.id = username

@login_manager.user_loader
def load_user(user_id):
    if user_id in users:
        return users[user_id]['user']
    return None

# ----- Routes -----
@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username in users:
            return "Username already exists!"

        password_hash = generate_password_hash(password)
        user = User(username)
        users[username] = {'password': password_hash, 'user': user}
        tasks[username] = []
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username in users and check_password_hash(users[username]['password'], password):
            login_user(users[username]['user'])
            return redirect(url_for('dashboard'))
        else:
            return "Invalid credentials!"

    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    user_tasks = tasks.get(current_user.id, [])
    return render_template('dashboard.html', tasks=user_tasks)

@app.route('/add', methods=['GET','POST'])
@login_required
def add_task():
    if request.method == 'POST':
        title = request.form['title']
        tasks[current_user.id].append({'title': title, 'completed': False})
        return redirect(url_for('dashboard'))
    return render_template('add_task.html')

@app.route('/complete/<int:task_index>')
@login_required
def complete_task(task_index):
    try:
        tasks[current_user.id][task_index]['completed'] = True
    except IndexError:
        pass
    return redirect(url_for('dashboard'))

@app.route('/delete/<int:task_index>')
@login_required
def delete_task(task_index):
    try:
        tasks[current_user.id].pop(task_index)
    except IndexError:
        pass
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    app.run(debug=True)
