from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3

app = Flask(__name__)
app.secret_key = 'chave_secreta'

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

def obter_conexao():
    conn = sqlite3.connect('banco.db')
    conn.row_factory = sqlite3.Row
    return conn

class User(UserMixin):
    def __init__(self, nome, senha):
        self.id = nome
        self.nome = nome
        self.senha = senha

    @classmethod
    def get(cls, nome):
        conexao = obter_conexao()
        resultado = conexao.execute("SELECT * FROM users WHERE nome = ?", (nome,)).fetchone()
        conexao.close()
        if resultado:
            return cls(nome=resultado['nome'], senha=resultado['senha'])
        return None

@login_manager.user_loader
def load_user(user_id):
    return User.get(user_id)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        nome = request.form['name']
        senha = request.form['password']

        user = User.get(nome)
        if user and check_password_hash(user.senha, senha):
            login_user(user)
            return redirect(url_for('dash'))

        flash('Login incorreto.', category='error')
        return redirect(url_for('login'))

    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        nome = request.form['name']
        senha = request.form['password']
        hash_senha = generate_password_hash(senha)

        conexao = obter_conexao()
        existente = conexao.execute("SELECT * FROM users WHERE nome = ?", (nome,)).fetchone()

        if not existente:
            conexao.execute("INSERT INTO users (nome, senha) VALUES (?, ?)", (nome, hash_senha))
            conexao.commit()
            conexao.close()

            user = User(nome=nome, senha=hash_senha)
            login_user(user)
            return redirect(url_for('dash'))

        conexao.close()
        flash('Usuário já existe ou houve erro no cadastro.', category='error')
        return redirect(url_for('register'))

    return render_template('register.html')

@app.route('/dashboard')
@login_required
def dash():
    return render_template('dash.html', usuario=current_user.nome)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)