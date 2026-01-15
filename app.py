from flask_jwt_extended import JWTManager, create_access_token, jwt_required , get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from flask import Flask, jsonify , request
from flask_sqlalchemy import SQLAlchemy
app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'super-secret-key'
jwt = JWTManager(app)
db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer , primary_key = True)
    username = db.Column(db.String(20), unique = True, nullable = False)
    password = db.Column(db.String(60), nullable = False)

@app.route('/')
def home():
    return jsonify({
        'message': 'Flask backend is running!'
    })

@app.route('/hello', methods=['GET'])
def hello():
    return jsonify({
        'Message' : 'Hello from flask!'
    })

@app.route('/login', methods=['POST'])
def login():
  username = request.json.get('username')
  password = request.json.get('password')
  user = User.query.filter_by(username=username).first()
  if not user:
    return jsonify({'error': 'User not found'}), 401

  if not check_password_hash(user.password, password):
    return jsonify({'error': 'Invalid password'}), 401
  access_token = create_access_token(identity = user.username)
  return jsonify({
        'message': 'Login successful',
        'access_token': access_token 
    }), 200
   
@app.route('/profile')
@jwt_required()
def profile():
   current_user = get_jwt_identity()
   return jsonify({
      'message': 'Access Granted',
      'user' : current_user
   })

@app.route('/signup', methods=['POST'])
def signup():
   data = request.json
   if not data:
      return jsonify({'error': 'No input data provided'}), 400
   username = data.get('username')
   password = data.get('password')

   if not username or not password:
      return jsonify({
         'error': 'Username and password are required'
      })
   
   if User.query.filter_by(username = username).first():
      return jsonify({
         'error': 'Username already exists'
      }),400
   hashed_password = generate_password_hash(password)
   new_user = User(username = username, password = hashed_password)
   db.session.add(new_user)
   db.session.commit()

   return jsonify({
      'message': 'User created successfully'
   })


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug = True)