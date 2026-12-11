"""Routes d'authentification : inscription, connexion et déconnexion (RF1–RF3).

Les mots de passe sont hachés (voir Utilisateur.set_password) et la connexion
renvoie le même message que l'e-mail ou le mot de passe soit faux, pour ne pas
révéler quels e-mails sont inscrits.
"""

from datetime import date
from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_user, logout_user, login_required
from email_validator import validate_email, EmailNotValidError
from models import db, Utilisateur

auth = Blueprint("auth", __name__)


@auth.route("/inscription", methods=["GET", "POST"])
def inscription():
    """Crée un compte après validation du formulaire, puis renvoie vers la connexion."""
    if request.method == "POST":
        nom = request.form.get("nom", "").strip()
        email = request.form.get("email", "").strip()
        naissance = request.form.get("date_naissance", "")
        niveau = request.form.get("niveau_etude", "").strip()
        mdp = request.form.get("mdp", "")
        mdp2 = request.form.get("mdp2", "")

        # 1. champs obligatoires remplis
        if not nom or not email or not naissance or not mdp:
            flash("Tous les champs obligatoires doivent être remplis.", "danger")
            return render_template("inscription.html")

        # 2. format de l'e-mail (sans vérifier que le domaine existe)
        try:
            email = validate_email(email, check_deliverability=False).normalized
        except EmailNotValidError:
            flash("Adresse e-mail invalide.", "danger")
            return render_template("inscription.html")

        # 3. date : le formulaire envoie un texte "2000-01-01", le modèle attend une date
        try:
            date_naissance = date.fromisoformat(naissance)
        except ValueError:
            flash("Date de naissance invalide.", "danger")
            return render_template("inscription.html")
        if date_naissance >= date.today():
            flash("La date de naissance doit être dans le passé.", "danger")
            return render_template("inscription.html")

        # 4. règles du mot de passe : 8 caractères minimum et confirmation identique
        if len(mdp) < 8:
            flash("Le mot de passe doit contenir au moins 8 caractères.", "danger")
            return render_template("inscription.html")
        if mdp != mdp2:
            flash("Les deux mots de passe sont différents.", "danger")
            return render_template("inscription.html")

        # 5. e-mail pas encore utilisé
        if Utilisateur.query.filter_by(email=email).first():
            flash("Cet e-mail est déjà utilisé.", "danger")
            return render_template("inscription.html")

        # 6. création du compte avec le mot de passe haché
        user = Utilisateur(
            nom=nom, email=email, date_naissance=date_naissance, niveau_etude=niveau
        )
        user.set_password(mdp)
        db.session.add(user)
        db.session.commit()

        flash("Compte créé, tu peux te connecter.", "success")
        return redirect(url_for("auth.connexion"))

    return render_template("inscription.html")


@auth.route("/connexion", methods=["GET", "POST"])
def connexion():
    """Connecte l'étudiant (session Flask-Login) et l'envoie vers le tableau de bord."""
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        mdp = request.form.get("mdp", "")

        # normaliser l'e-mail comme à l'inscription
        try:
            email = validate_email(email, check_deliverability=False).normalized
        except EmailNotValidError:
            flash("Email ou mot de passe incorrect.", "danger")
            return render_template("connexion.html")

        # chercher l'utilisateur qui a cet e-mail
        user = Utilisateur.query.filter_by(email=email).first()

        # même message que l'e-mail ou le mot de passe soit faux
        if user is None or not user.check_password(mdp):
            flash("Email ou mot de passe incorrect.", "danger")
            return render_template("connexion.html")

        login_user(user)
        return redirect(url_for("accueil"))

    return render_template("connexion.html")


@auth.route("/deconnexion")
@login_required
def deconnexion():
    """Ferme la session et renvoie vers la page de connexion."""
    logout_user()
    return redirect(url_for("auth.connexion"))
