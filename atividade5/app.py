from flask import Flask, render_template, request, session, redirect, url_for
from flask_login import LoginManager, UserMixin, login_required, login_user, logout_user

app = Flask(__name__)
app.secret_key = 'chave_secreta'

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

class User(UserMixin):
    def __init__(self, nome, senha, id=None):
        self.nome = nome
        self.senha = senha
        self.id = str(id) if id is not None else None

    @classmethod
    def get(cls, user_id):
        if 'usuarios' not in session:
            return None
        usuarios = session.get('usuarios', {})
        info = usuarios.get(user_id)
        if info:
            return cls(nome=info['nome'], senha=info['senha'], id=user_id)
        return None

@login_manager.user_loader
def load_user(user_id):
    return User.get(user_id)

@app.route('/')
def index():
    if 'usuarios' not in session:
        session['usuarios'] = {}
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        nome = request.form['name']
        senha = request.form['password']
        usuarios = session.get('usuarios', {})

        for uid, info in usuarios.items():
            if info['nome'] == nome and info['senha'] == senha:
                user = User(nome=nome, senha=senha, id=uid)
                login_user(user)
                return redirect(url_for('dash'))
        return redirect(url_for('login'))

    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        nome = request.form['name']
        senha = request.form['password']
        usuarios = session.get('usuarios', {})

        for info in usuarios.values():
            if info['nome'] == nome:
                return redirect(url_for('register'))

        new_id = str(len(usuarios) + 1)
        user = User(nome=nome, senha=senha, id=new_id)
        usuarios[new_id] = {'nome': nome, 'senha': senha}
        session['usuarios'] = usuarios

        login_user(user)
        return redirect(url_for('dash'))

    return render_template('register.html')

@app.route('/dashboard')
@login_required
def dash():
    return render_template('dash.html')

@app.route('/logout', methods=['POST'])
def logout():
    logout_user()
    return redirect(url_for('index'))

if __name__ == '__main__':
    print("🚀 Servidor Flask está iniciando em http://127.0.0.1:5000")
    app.run(debug=True)