from flask import Flask, render_template, request, redirect, session
import mysql.connector
from cryptography.fernet import Fernet
import uuid

app = Flask(__name__)
app.secret_key = 'mi_llave_secreta_muy_segura'

llave = Fernet.generate_key()
cifrador = Fernet(llave)

# Conexión a la base de datos de XAMPP
def conectar_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="tarea_cifrado"
    )

@app.route('/')
def index():
    if 'usuario_id' not in session:
        return "Primero debes <a href='/login'>iniciar sesión</a>"
    
    # Consultar el historial del usuario logueado
    db = conectar_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM historial WHERE usuario_id = %s", (session['usuario_id'],))
    historial = cursor.fetchall()
    db.close()
    
    return render_template('index.html', historial=historial)

@app.route('/cifrar', methods=['POST'])
def cifrar():
    texto = request.form['texto']
    # Cifra el texto
    texto_cifrado = cifrador.encrypt(texto.encode()).decode()
    # Gener un token único 
    token = str(uuid.uuid4())[:8]
    
    # Guarda en la base de datos
    db = conectar_db()
    cursor = db.cursor()
    sql = "INSERT INTO historial (usuario_id, texto_original, texto_cifrado, token) VALUES (%s, %s, %s, %s)"
    cursor.execute(sql, (session['usuario_id'], texto, texto_cifrado, token))
    db.commit()
    db.close()
    
    return redirect('/')

# Ruta simple para "simular" un login rápido
@app.route('/login')
def login():
    session['usuario_id'] = 1 # Simula que el usuario 1 inició sesión
    return "Sesión iniciada como Usuario 1. <a href='/'>Ir al inicio</a>"

if __name__ == '__main__':
    app.run(debug=True)