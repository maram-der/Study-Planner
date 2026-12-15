from datetime import date
from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_user, logout_user, login_required
from email_validator import validate_email, EmailNotValidError
from models import db, Utilisateur

auth = Blueprint("auth", __name__)


@auth.route("/inscription", methods=["GET", "POST"])
def inscription():
    if request.method == "POST":
        nom = request.form.get("nom", "").strip()
        email = request.form.get("email", "").strip()
        naissance = request.form.get("date_naissance", "")
        niveau = request.form.get("niveau_etude", "").strip()
        mdp = request.form.get("mdp", "")
        mdp2 = request.form.get("mdp2", "")

        if not nom or not email or not naissance or not mdp:
            flash("Tous les champs obligatoires doivent être remplis.", "danger")
            return render_template("inscription.html")

        try:
            email = validate_email(email, check_deliverability=False).normalized
        except EmailNotValidError:
            flash("Adresse e-mail invalide.", "danger")
            return render_template("inscription.html")

        try:
            date_naissance = date.fromisoformat(naissance)
        except ValueError:
            flash("Date de naissance invalide.", "danger")
            return render_template("inscription.html")
        if date_naissance >= date.today():
            flash("La date de naissance doit être dans le passé.", "danger")
            return render_template("inscription.html")

        if len(mdp) < 8:
            flash("Le mot de passe doit contenir au moins 8 caractères.", "danger")
            return render_template("inscription.html")
        if mdp != mdp2:
            flash("Les deux mots de passe sont différents.", "danger")
            return render_template("inscription.html")

        if Utilisateur.query.filter_by(email=email).first():
            flash("Cet e-mail est déjà utilisé.", "danger")
            return render_template("inscription.html")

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
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        mdp = request.form.get("mdp", "")

        try:
            email = validate_email(email, check_deliverability=False).normalized
        except EmailNotValidError:
            flash("Email ou mot de passe incorrect.", "danger")
            return render_template("connexion.html")

        user = Utilisateur.query.filter_by(email=email).first()

        if user is None or not user.check_password(mdp):
            flash("Email ou mot de passe incorrect.", "danger")
            return render_template("connexion.html")

        login_user(user)
        return redirect(url_for("accueil"))

    return render_template("connexion.html")


@auth.route("/deconnexion")
@login_required
def deconnexion():
    logout_user()
    return redirect(url_for("auth.connexion"))
