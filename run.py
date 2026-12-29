from app import create_app, db
from app.models import Application, Job, User  # noqa: F401
import os

app = create_app()

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    print("SmartHire database initialized!")
    app.run(debug=os.getenv("FLASK_DEBUG", "").lower() == "true")
