from app import create_app, db
from app.models import User

app = create_app()

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        print("Registered tables:", db.metadata.tables.keys())

    print("SmartHire database initialized!")

    app.run(debug=True)