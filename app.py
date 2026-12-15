import os
from datetime import date
from flask import Flask, render_template
from flask_login import LoginManager, login_required, current_user
from models import db, Utilisateur, Matiere
from routes.auth import auth
from routes.matieres import matieres, JOURS


app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "cle-de-developpement-locale")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///studyplanner.db"

db.init_app(app)
app.register_blueprint(auth)
app.register_blueprint(matieres)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "auth.connexion"
login_manager.login_message = "Connecte-toi pour accéder à cette page."


@login_manager.user_loader
def charger_utilisateur(user_id):
    return db.session.get(Utilisateur, int(user_id))


with app.app_context():
    db.create_all()


MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet",
        "août", "septembre", "octobre", "novembre", "décembre"]
METHODES = {"exercice": "Exercice", "memorisation": "Mémorisation",
            "relecture": "Relecture", "devoirs": "Devoirs"}


@app.route("/")
@login_required
def accueil():
    mes_matieres = Matiere.query.filter_by(id_utilisateur=current_user.id).all()
    aujourd_hui = date.today()
    jour = aujourd_hui.weekday()

    seances = [s for m in mes_matieres for s in m.seances_prevues]
    semaine = []
    for i, nom in enumerate(JOURS):
        du_jour = [s for s in seances if s.jour == i]
        semaine.append({"nom": nom, "seances": du_jour, "heures": sum(s.heures for s in du_jour)})
    max_heures = max((j["heures"] for j in semaine), default=0)
    for j in semaine:
        j["hauteur"] = round(j["heures"] / max_heures * 100) if max_heures else 0

    prochain = None
    if not semaine[jour]["seances"]:
        for k in range(1, 7):
            if semaine[(jour + k) % 7]["seances"]:
                prochain = semaine[(jour + k) % 7]
                break

    total_cours = sum(m.nbr_cours_total or 0 for m in mes_matieres)
    avancement = (
        round(sum(m.pourcentage_avancement * (m.nbr_cours_total or 0) for m in mes_matieres) / total_cours)
        if total_cours else 0
    )

    return render_template(
        "accueil.html",
        date_du_jour=f"{JOURS[jour]} {aujourd_hui.day} {MOIS[aujourd_hui.month - 1]}",
        matieres=sorted(mes_matieres, key=lambda m: m.pourcentage_avancement),
        semaine=semaine,
        jour=jour,
        prochain=prochain,
        heures_prevues=sum(s.heures for s in seances),
        objectif=sum(m.heure_semaine or 0 for m in mes_matieres),
        cours_faits=sum(m.nbr_cours_fait for m in mes_matieres),
        total_cours=total_cours,
        avancement=min(avancement, 100),
        methodes=METHODES,
    )


if __name__ == "__main__":
    app.run(debug=True)
