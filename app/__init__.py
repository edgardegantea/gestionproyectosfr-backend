from flask import Flask
from .config import Config
from .extensions import db, migrate, jwt, cors


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Inicializar extensiones
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    # cors.init_app(app, resources={r"/api/*": {"origins": "*"}})
    cors.init_app(app, resources={r"/api/*": {"origins": "https://gestionproyectos.maewalliscorp.org"}})

    # Registro de Blueprints
    from app.routes.auth_routes import auth_bp
    app.register_blueprint(auth_bp)

    from app.routes.project_routes import project_bp
    app.register_blueprint(project_bp)

    from app.routes.task_routes import task_bp
    app.register_blueprint(task_bp)



    # Endpoint de prueba
    @app.route('/health')
    def health_check():
        return {"status": "ok", "message": "API conectada y funcionando"}
    

    @app.route('/favicon.ico')
    def favicon():
        return '', 204

    return app