from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import os

app = Flask(__name__)

# Configuracion de CORS - permite que Angular se comunique con Flask
CORS(app, origins=["*"])

# Configuracion de la base de datos PostgreSQL
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
    'DATABASE_URL',
    'postgresql://postgres:011124@localhost:5432/ExamenParcial-Pregunta1DB'
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


# ========================
#  MODELOS (tablas de BD)
# ========================

class Usuario(db.Model):
    __tablename__ = 'usuarios'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)


class Producto(db.Model):
    __tablename__ = 'productos'
    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(20), unique=True, nullable=False)
    nombre = db.Column(db.String(100), nullable=False)
    descripcion = db.Column(db.String(200))
    precio = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, default=0)

    def to_dict(self):
        return {
            'id': self.id,
            'codigo': self.codigo,
            'nombre': self.nombre,
            'descripcion': self.descripcion,
            'precio': self.precio,
            'stock': self.stock
        }


# ========================
#  RUTAS DE LA API
# ========================

@app.route('/')
def index():
    return jsonify({'mensaje': 'API de Tienda funcionando correctamente'})


@app.route('/api/login', methods=['POST'])
def login():
    datos = request.get_json()
    username = datos.get('username')
    password = datos.get('password')

    if not username or not password:
        return jsonify({'error': 'Usuario y contrasena son requeridos'}), 400

    usuario = Usuario.query.filter_by(username=username).first()

    if usuario and usuario.password == password:
        return jsonify({
            'mensaje': 'Login exitoso',
            'usuario': usuario.username
        }), 200
    else:
        return jsonify({'error': 'Credenciales incorrectas'}), 401


@app.route('/api/producto/<codigo>', methods=['GET'])
def buscar_producto(codigo):
    producto = Producto.query.filter_by(codigo=codigo).first()

    if producto:
        return jsonify(producto.to_dict()), 200
    else:
        return jsonify({'error': f'Producto con codigo {codigo} no encontrado'}), 404


@app.route('/api/productos', methods=['GET'])
def listar_productos():
    productos = Producto.query.all()
    return jsonify([p.to_dict() for p in productos]), 200

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)