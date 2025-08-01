from flask import Flask, render_template, url_for, request, session, redirect, make_response
from werkzeug.security import generate_password_hash, check_password_hash
import json
import os

app = Flask(__name__)
app.secret_key = 'chave-secreta'

# Definir caminho absoluto para produtos.json e compras.json
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
arquivo_mercadorias = os.path.join(BASE_DIR, 'mercadorias.json')
ARQUIVO_COMPRAS = os.path.join(BASE_DIR, 'compras.json')

# Carregar produtos do JSON
try:
    with open(arquivo_mercadorias, 'r', encoding='utf-8') as f:
        produtos = json.load(f)
    if not produtos:
        print("⚠️ Nenhum produto carregado!")
    else:
        print(f"Produtos carregados ({len(produtos)}):", produtos)

except Exception as e:
    print("❌ Erro ao carregar produtos:", e)
    produtos = []

usuarios = {}

def hash_senha(senha):
    return generate_password_hash(senha)

def verificar_senha(hash_armazenado, senha_digitada):
    return check_password_hash(hash_armazenado, senha_digitada)

@app.route('/')
def index():
    nome_usuario = request.cookies.get('username')
    if nome_usuario:
        mensagem = f'Bem-vindo(a) de volta, {nome_usuario}!'
    else:
        mensagem = 'Bem-vindo(a)! Por favor, faça login ou cadastro.'
    return render_template('index.html', mensagem=mensagem)

@app.route('/cadastro', methods=['GET', 'POST'])
def cadastro():
    if request.method == 'POST':
        nome = request.form.get('nome')
        senha = request.form.get('senha')
        if not nome or not senha:
            return 'O nome e a senha são obrigatórios para o cadastro!', 400
        if nome in usuarios:
            return 'Usuário já registrado!', 400
        senha_hash = hash_senha(senha)
        usuarios[nome] = senha_hash
        session['user'] = nome
        session['carrinho'] = []
        return redirect(url_for('base'))
    return render_template('cadastro.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        nome = request.form.get('nome')
        senha = request.form.get('senha')
        if not nome or not senha:
            return 'Nome e senha são obrigatórios!', 400
        if nome not in usuarios:
            return 'Usuário não encontrado!', 404
        if verificar_senha(usuarios[nome], senha):
            session['user'] = nome
            if 'carrinho' not in session:
                session['carrinho'] = []
            resp = make_response(redirect(url_for('base')))
            resp.set_cookie('username', nome, max_age=7*24*60*60)
            return resp
        else:
            return 'Senha incorreta!', 401
    return render_template('login.html')

@app.route('/base')
def base():
    if 'user' in session:
        nome = session['user']
        return render_template('base.html', nome=nome)
    else:
        return redirect(url_for('login'))

@app.route('/produtos')
def listar_produtos():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template('produtos.html', produtos=produtos)

@app.route('/add_carrinho/<int:produto_id>')
def add_carrinho(produto_id):
    if 'user' not in session:
        return redirect(url_for('login'))

    produto = next((p for p in produtos if p['id'] == produto_id), None)
    if produto:
        carrinho = session.get('carrinho', [])
        carrinho.append(produto)
        session['carrinho'] = carrinho
    return redirect(url_for('listar_produtos'))

@app.route('/limpar_carrinho')
def limpar_carrinho():
    if 'user' not in session:
        return redirect(url_for('login'))
    session['carrinho'] = []
    return redirect(url_for('ver_carrinho'))

@app.route('/carrinho')
def ver_carrinho():
    if 'user' not in session:
        return redirect(url_for('login'))
    carrinho = session.get('carrinho', [])
    return render_template('carrinho.html', carrinho=carrinho)

@app.route('/finalizar_compra')
def finalizar_compra():
    if 'user' not in session:
        return redirect(url_for('login'))

    usuario = session['user']
    carrinho = session.get('carrinho', [])

    if not carrinho:
        return 'Carrinho vazio!', 400

    compra = {
        'usuario': usuario,
        'itens': carrinho
    }

    compras = []
    if os.path.exists(ARQUIVO_COMPRAS):
        with open(ARQUIVO_COMPRAS, 'r', encoding='utf-8') as f:
            try:
                compras = json.load(f)
            except json.JSONDecodeError:
                compras = []

    compras.append(compra)

    with open(ARQUIVO_COMPRAS, 'w', encoding='utf-8') as f:
        json.dump(compras, f, ensure_ascii=False, indent=4)

    session['carrinho'] = []

    return redirect(url_for('ver_carrinho'))

@app.route('/logout')
def logout():
    session.pop('user', None)
    session.pop('carrinho', None)
    resp = make_response(redirect(url_for('index')))
    resp.set_cookie('username', '', expires=0)
    return resp

if __name__ == '__main__':
    app.run(debug=True)
