from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
jwt = JWTManager()


def init_extensions(app):
    db.init_app(app)
    jwt.init_app(app)
    # H5 / 局域网 / 微信开发者工具均允许跨域
    CORS(app, resources={r'/api/*': {'origins': '*'}}, supports_credentials=True)
    CORS(app, resources={r'/uploads/*': {'origins': '*'}}, supports_credentials=True)
    CORS(app, resources={r'/static/*': {'origins': '*'}}, supports_credentials=True)
