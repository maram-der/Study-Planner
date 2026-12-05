from flask import Flask
from flask_login import LoginManager, login_required, current_user
from models import db, Utilisateur
from routes.auth import auth
from routes.matieres import matieres


app = Flask(__name__)
app.config["SECRET_KEY"] = "change moi plus tard"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///studyplanner.db"

db.init_app(app)
app.register_blueprint(auth)  ##blue prints
app.register_blueprint(matieres)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = (
    "auth.connexion"  # where to send people who aren't logged in
)
login_manager.login_message = "Connecte-toi pour accéder à cette page."


@login_manager.user_loader
def charger_utilisateur(user_id):
    # Flask-Login keeps only the user's id in the session cookie.
    # On every request it calls this function to get the full object back.
    return db.session.get(Utilisateur, int(user_id))


with app.app_context():
    db.create_all()


@app.route("/")
@login_required
def accueil():
    return f"Bonjour {current_user.nom}!!"


if __name__ == "__main__":
    app.run(debug=True)
