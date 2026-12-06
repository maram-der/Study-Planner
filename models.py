from datetime import date, datetime, timezone
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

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
    heure_semaine = db.Column(db.Float, default=0)

    id_utilisateur = db.Column(
        db.Integer, db.ForeignKey("utilisateur.id"), nullable=False
    )

    chapitres = db.relationship(
        "Chapitre",
        backref="matiere",
        cascade="all, delete-orphan",
        order_by="Chapitre.id",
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

    @property
    def nbr_cours_fait(self):
        return sum(1 for c in self.chapitres if c.est_fait)

    @property
    def pourcentage_avancement(self):
        if not self.nbr_cours_total:
            return 0
        somme = sum(c.progression for c in self.chapitres)
        return round(somme / self.nbr_cours_total)


class Chapitre(db.Model):
    __tablename__ = "chapitre"

    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(150), nullable=False)
    fait = db.Column(
        db.Boolean, default=False, nullable=False
    )  # utilisé sans étapes

    id_matiere = db.Column(db.Integer, db.ForeignKey("matiere.id"), nullable=False)

    etapes = db.relationship(
        "Etape",
        backref="chapitre",
        cascade="all, delete-orphan",
        order_by="Etape.id",
    )

    @property
    def est_fait(self):
        if self.etapes:
            return all(e.fait for e in self.etapes)
        return self.fait

    @property
    def etapes_faites(self):
        return sum(1 for e in self.etapes if e.fait)

    @property
    def progression(self):
        if self.etapes:
            return round(self.etapes_faites / len(self.etapes) * 100)
        return 100 if self.fait else 0


class Etape(db.Model):
    __tablename__ = "etape"

    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(150), nullable=False)
    fait = db.Column(db.Boolean, default=False, nullable=False)

    id_chapitre = db.Column(db.Integer, db.ForeignKey("chapitre.id"), nullable=False)


class SeancePrevue(db.Model):
    __tablename__ = "seance_prevue"

    id = db.Column(db.Integer, primary_key=True)
    jour = db.Column(db.Integer, nullable=False)
    heures = db.Column(db.Float, nullable=False)
    methode = db.Column(db.String(30), nullable=False)
    note = db.Column(db.Text)

    id_matiere = db.Column(db.Integer, db.ForeignKey("matiere.id"), nullable=False)


class SeanceEtude(db.Model):
    __tablename__ = "seance_etude"

    id = db.Column(db.Integer, primary_key=True)
    date_debut = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )
    duree_secondes = db.Column(db.Integer, default=0)
    statut = db.Column(db.String(20), default="en_cours")
    debut_segment = db.Column(db.DateTime)
    manuelle = db.Column(db.Boolean, default=False)

    id_matiere = db.Column(db.Integer, db.ForeignKey("matiere.id"), nullable=False)


class Echeance(db.Model):
    __tablename__ = "echeance"

    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.String(20), nullable=False)
    titre = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    date_echeance = db.Column(db.Date, nullable=False)
    termine = db.Column(db.Boolean, default=False)
    alerte_jours = db.Column(db.Integer, default=3)

    id_matiere = db.Column(db.Integer, db.ForeignKey("matiere.id"), nullable=False)


class HistoriqueMaitrise(db.Model):
    __tablename__ = "historique_maitrise"

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False, default=date.today)
    pourcentage = db.Column(db.Integer, nullable=False)

    id_matiere = db.Column(db.Integer, db.ForeignKey("matiere.id"), nullable=False)
