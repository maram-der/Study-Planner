"""Modèle de données de StudyPlanner (couche « Modèle » de l'architecture MVC).

Chaque classe correspond à une table SQLite gérée par SQLAlchemy : aucune requête
SQL n'est écrite à la main, ce qui protège aussi contre les injections SQL.

Organisation :
    Utilisateur 1 ── 0..* Matiere 1 ── 0..* Chapitre 1 ── 0..* Etape
                            Matiere 1 ── 0..* SeancePrevue / SeanceEtude / Echeance / HistoriqueMaitrise

Toutes les relations utilisent ``cascade="all, delete-orphan"`` : supprimer une
matière supprime aussi ses chapitres, étapes, séances, échéances et historique.

SeanceEtude, Echeance et HistoriqueMaitrise sont déjà créées en base pour les
prochains incréments (chronomètre, échéances, maîtrise) mais n'ont pas encore d'écran.
"""

from datetime import date, datetime, timezone
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

# Objet unique de connexion à la base, initialisé dans app.py avec db.init_app(app)
db = SQLAlchemy()


class Utilisateur(UserMixin, db.Model):
    """Étudiant inscrit. UserMixin apporte ce dont Flask-Login a besoin (is_authenticated, get_id…)."""

    __tablename__ = "utilisateur"
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False, unique=True)  # sert d'identifiant de connexion
    mdp_hache = db.Column(db.String(255), nullable=False)  # jamais le mot de passe en clair
    date_naissance = db.Column(db.Date, nullable=False)
    niveau_etude = db.Column(db.String(100))

    matieres = db.relationship(
        "Matiere", backref="utilisateur", cascade="all, delete-orphan"
    )

    def set_password(self, password):
        """Enregistre le hachage du mot de passe (algorithme fourni par Werkzeug)."""
        self.mdp_hache = generate_password_hash(password)

    def check_password(self, password):
        """Retourne True si le mot de passe saisi correspond au hachage enregistré."""
        return check_password_hash(self.mdp_hache, password)


class Matiere(db.Model):
    """Matière suivie par un étudiant, avec son objectif d'heures par semaine."""

    __tablename__ = "matiere"

    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    coefficient = db.Column(db.Integer, default=1)  # au moins 1 (vérifié dans les routes)
    difficulte = db.Column(db.String(20))  # prévu par le cahier des charges, pas encore saisi
    nbr_cours_total = db.Column(db.Integer, default=0)  # nombre de chapitres attendus
    heure_semaine = db.Column(db.Float, default=0)  # objectif d'heures d'étude par semaine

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
        """Nombre de chapitres entièrement terminés."""
        return sum(1 for c in self.chapitres if c.est_fait)

    @property
    def pourcentage_avancement(self):
        """Avancement de la matière en % (0 à 100).

        Chaque chapitre compte pour sa progression (un chapitre à moitié fait
        compte pour 50 %), le tout divisé par le nombre de cours attendus.
        """
        if not self.nbr_cours_total:
            return 0
        somme = sum(c.progression for c in self.chapitres)
        return round(somme / self.nbr_cours_total)


class Chapitre(db.Model):
    """Chapitre (cours) d'une matière, éventuellement découpé en étapes."""

    __tablename__ = "chapitre"

    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(150), nullable=False)
    fait = db.Column(
        db.Boolean, default=False, nullable=False
    )  # utilisé seulement si le chapitre n'a pas d'étapes

    id_matiere = db.Column(db.Integer, db.ForeignKey("matiere.id"), nullable=False)

    etapes = db.relationship(
        "Etape",
        backref="chapitre",
        cascade="all, delete-orphan",
        order_by="Etape.id",
    )

    @property
    def est_fait(self):
        """Un chapitre est terminé quand toutes ses étapes le sont (ou s'il est coché, sans étapes)."""
        if self.etapes:
            return all(e.fait for e in self.etapes)
        return self.fait

    @property
    def etapes_faites(self):
        """Nombre d'étapes cochées."""
        return sum(1 for e in self.etapes if e.fait)

    @property
    def progression(self):
        """Progression du chapitre en % : part des étapes faites, ou 0/100 sans étapes."""
        if self.etapes:
            return round(self.etapes_faites / len(self.etapes) * 100)
        return 100 if self.fait else 0


class Etape(db.Model):
    """Étape d'un chapitre (ex. « Cours », « Exercices TD1 »), cochée quand elle est faite."""

    __tablename__ = "etape"

    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(150), nullable=False)
    fait = db.Column(db.Boolean, default=False, nullable=False)

    id_chapitre = db.Column(db.Integer, db.ForeignKey("chapitre.id"), nullable=False)


class SeancePrevue(db.Model):
    """Séance d'étude planifiée chaque semaine pour une matière."""

    __tablename__ = "seance_prevue"

    id = db.Column(db.Integer, primary_key=True)
    jour = db.Column(db.Integer, nullable=False)  # 0 = lundi … 6 = dimanche
    heures = db.Column(db.Float, nullable=False)  # durée : plus de 0 et au plus 4 h (vérifié dans les routes)
    methode = db.Column(db.String(30), nullable=False)  # exercice, memorisation, relecture ou devoirs
    note = db.Column(db.Text)

    id_matiere = db.Column(db.Integer, db.ForeignKey("matiere.id"), nullable=False)


class SeanceEtude(db.Model):
    """Séance réellement travaillée, mesurée par le futur chronomètre (RF19–RF23)."""

    __tablename__ = "seance_etude"

    id = db.Column(db.Integer, primary_key=True)
    date_debut = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )
    duree_secondes = db.Column(db.Integer, default=0)  # temps cumulé, pauses exclues
    statut = db.Column(db.String(20), default="en_cours")  # "en_cours" à la création
    debut_segment = db.Column(db.DateTime)  # début du segment chronométré en cours
    manuelle = db.Column(db.Boolean, default=False)  # True si saisie à la main

    id_matiere = db.Column(db.Integer, db.ForeignKey("matiere.id"), nullable=False)


class Echeance(db.Model):
    """Échéance d'une matière : DS, examen, rendu de projet… (RF14–RF18, à venir)."""

    __tablename__ = "echeance"

    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.String(20), nullable=False)
    titre = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    date_echeance = db.Column(db.Date, nullable=False)
    termine = db.Column(db.Boolean, default=False)
    alerte_jours = db.Column(db.Integer, default=3)  # alerter N jours avant la date

    id_matiere = db.Column(db.Integer, db.ForeignKey("matiere.id"), nullable=False)


class HistoriqueMaitrise(db.Model):
    """Niveau de maîtrise d'une matière à une date donnée (RF12–RF13, à venir)."""

    __tablename__ = "historique_maitrise"

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False, default=date.today)
    pourcentage = db.Column(db.Integer, nullable=False)  # 0 à 100

    id_matiere = db.Column(db.Integer, db.ForeignKey("matiere.id"), nullable=False)
