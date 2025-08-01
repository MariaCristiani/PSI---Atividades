from flask import Flask, render_template, request, redirect, url_for, make_response
from datetime import datetime, timedelta

app = Flask(__name__)
filmes_por_genero = {
    "acao": ["The Batman", "O Espetacular Homem-Aranha", "+ Velozes + Furiosos"],
    "comedia": ["As Branquelas", "Os farrofeiros", "Minha mãe é uma peça"],
    "drama": ["Como eu era antes de você", "A culpa é das estrelas", "As Vantagens de Ser Invisível"],
    "ficcao": ["Avatar", "Matrix", "Atlas"],
    "terror": ["Mama", "Um Lugar Silencioso", "It: A Coisa"]
}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/cadastrar', methods=['GET', 'POST'])
def cadastrar():
    if request.method == 'POST':
        nome = request.form['nome']
        genero = request.form['genero']
        notificar = 'notificar' in request.form
        resp = make_response(redirect(url_for('ver')))
        resp.set_cookie('nome', nome, expires=datetime.now() + timedelta(days=7))
        resp.set_cookie('genero', genero, expires=datetime.now() + timedelta(days=7))
        resp.set_cookie('notificar', str(notificar), expires=datetime.now() + timedelta(days=7))
        return resp
    return render_template('cadastrar.html')

@app.route('/ver', methods=['GET'])
def ver():
    nome = request.cookies.get('nome')
    genero = request.cookies.get('genero')
    notificar = request.cookies.get('notificar')

    if nome and genero and notificar:
        return render_template('ver.html', nome=nome, genero=genero, notificar=notificar)
    else:
        return render_template('ver.html', mensagem="Você ainda não cadastrou suas preferências.", cadastro_url=url_for('cadastar'))

@app.route('/recomendar')
def recomendar():
    genero = request.args.get('genero', '').lower()
    filmes = filmes_por_genero.get(genero)
    return render_template('recomendar.html', genero=genero, filmes=filmes)

if __name__ == '__main__':
    app.run(debug=True)
