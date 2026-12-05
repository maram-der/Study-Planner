from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import date, datetime, timezone

db = SQLAlchemy()


class Utilisateur(UserMixin, db.Model):
    __tablename__ = "utilisateur"
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False, unique=True)
    mdp_hache = db.Column(db.String(255), nullable=False)
    date_naissance = db.Column(db.Date, nullable=False)
    niveau_etude = db.Column(db.String(100))

    matieres = db.relationship(
        "Matiere", backref="utilisateur", cascade="all, delete-orphan"
    )

    def set_password(self, password):
        self.mdp_hache = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.mdp_hache, password)


class Matiere(db.Model):
    __tablename__ = "matiere"

    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    coefficient = db.Column(db.Integer, default=1)
    difficulte = db.Column(db.String(20))
    nbr_cours_total = db.Column(db.Integer, default=0)
    nbr_cours_fait = db.Column(db.Integer, default=0)
    pourcentage_maitrise = db.Column(db.Integer, default=0)
    heure_semaine = db.Column(db.Float, default=0)

    id_utilisateur = db.Column(
        db.Integer, db.ForeignKey("utilisateur.id"), nullable=False
    )

    seances_prevues = db.relationship(
        "SeancePrevue", backref="matiere", cascade="all, delete-orphan"
    )
    seances_etude = db.relationship(
        "SeanceEtude", backref="matiere", cascade="all, delete-orphan"
    )
    echeances = db.relationship(
        "Echeance", backref="matiere", cascade="all, delete-orphan"
    )
    historique_maitrise = db.relationship(
        "HistoriqueMaitrise", backref="matiere", cascade="all, delete-orphan"
    )


class SeancePrevue(db.Model):
    __tablename__ = "seance_prevue"

    id = db.Column(db.Integer, primary_key=True)
    jour = db.Column(db.Integer, nullable=False)  # 0 = lundi ... 6 = dimanche
    heures = db.Column(db.Float, nullable=False)
    methode = db.Column(
        db.String(30), nullable=False
    )  # exercices / memorisation / relecture
    note = db.Column(db.Text)

    id_matiere = db.Column(db.Integer, db.ForeignKey("matiere.id"), nullable=False)


class SeanceEtude(db.Model):
    __tablename__ = "seance_etude"

    id = db.Column(db.Integer, primary_key=True)
    date_debut = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )
    duree_secondes = db.Column(db.Integer, default=0)  # temps déjà cumulé

    # État du chronomètre (voir explication plus bas)
    statut = db.Column(
        db.String(20), default="en_cours"
    )  # en_cours / en_pause / terminee
    debut_segment = db.Column(db.DateTime)  # heure du dernier démarrage/reprise
    manuelle = db.Column(db.Boolean, default=False)  # RF22

    id_matiere = db.Column(db.Integer, db.ForeignKey("matiere.id"), nullable=False)


class Echeance(db.Model):
    __tablename__ = "echeance"

    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.String(20), nullable=False)  # DS / examen / projet
    titre = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    date_echeance = db.Column(db.Date, nullable=False)
    termine = db.Column(db.Boolean, default=False)
    alerte_jours = db.Column(db.Integer, default=3)  # RF18 : 3, 2 ou 1

    id_matiere = db.Column(db.Integer, db.ForeignKey("matiere.id"), nullable=False)


class HistoriqueMaitrise(db.Model):
    __tablename__ = "historique_maitrise"

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False, default=date.today)
    pourcentage = db.Column(db.Integer, nullable=False)

    id_matiere = db.Column(db.Integer, db.ForeignKey("matiere.id"), nullable=False)
