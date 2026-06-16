from flask import Flask
from product import product_bp
from auth import auth_bp
from database import init_db
from order import order_bp
# from seed import seed
from seedbase import seed_base

def create_app() -> Flask:
  app = Flask(__name__)
  init_db()
  # seed()
  seed_base()

  app.secret_key = "secret_key"
  app.config["UPLOAD_FOLDER"] = "static/images/products"

  app.register_blueprint(product_bp)
  app.register_blueprint(auth_bp)
  app.register_blueprint(order_bp)

  return app

if __name__ == "__main__":
  app = create_app()
  app.run()