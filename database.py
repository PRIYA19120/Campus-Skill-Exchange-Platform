import os
from pathlib import Path
from dotenv import load_dotenv
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.engine import URL

db = SQLAlchemy()


def init_db(app):
    load_dotenv(Path(app.root_path) / '.env')
    backend = os.getenv('DB_BACKEND', 'sqlite').strip().lower()
    if backend == 'sqlite':
        Path(app.instance_path).mkdir(parents=True, exist_ok=True)
        uri = URL.create('sqlite', database=str(Path(app.instance_path) / 'campus_skills.db'))
    elif backend == 'mysql':
        keys = ('DB_HOST', 'DB_NAME', 'DB_USER', 'DB_PASSWORD')
        missing = [key for key in keys if not os.getenv(key)]
        if missing:
            raise RuntimeError('Missing MySQL settings: ' + ', '.join(missing))
        ca = os.getenv('DB_SSL_CA', '').strip()
        query = {}
        if ca:
            ca_path = Path(ca)
            if not ca_path.is_absolute():
                ca_path = Path(app.root_path) / ca_path
            if not ca_path.is_file():
                raise RuntimeError(f'MySQL CA certificate not found: {ca_path}')
            query = {'ssl_ca': str(ca_path)}
        uri = URL.create('mysql+pymysql', username=os.environ['DB_USER'],
                         password=os.environ['DB_PASSWORD'], host=os.environ['DB_HOST'],
                         port=int(os.getenv('DB_PORT', '3306')), database=os.environ['DB_NAME'],
                         query=query)
    else:
        raise RuntimeError('DB_BACKEND must be sqlite or mysql')
    app.config['SQLALCHEMY_DATABASE_URI'] = uri
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {'pool_pre_ping': True}
    db.init_app(app)
