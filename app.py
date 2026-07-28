from flask import Flask

from config import Config
from routes.guardian_routes import guardian_routes



def create_app():
    Config.validate()

    app = Flask(__name__)
    app.config.from_object(Config)

    app.register_blueprint(
        guardian_routes,
        url_prefix="/api",
    )

    return app


app = create_app()


if __name__ == "__main__":
    app.run(
        host=app.config["FLASK_HOST"],
        port=app.config["FLASK_PORT"],
        debug=app.config["FLASK_DEBUG"],
    )