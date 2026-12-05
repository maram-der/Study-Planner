from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from models import db, Matiere

matieres = Blueprint("matieres", __name__)


@matieres.route("/matieres")
@login_required
def liste():
    mes_matieres = Matiere.query.filter_by(id_utilisateur=current_user.id).all()
    return render_template("matieres.html", matieres=mes_matieres)


@matieres.route("/matieres/ajouter", methods=["GET", "POST"])
@login_required
def ajouter():
    if request.method == "POST":
        nom = request.form.get("nom", "").strip()
        coefficient = request.form.get("coefficient", "1")

        if not nom:
            flash("Le nom de la matière est obligatoire.", "danger")
            return render_template("ajouter_matiere.html")

        try:
            coefficient = int(coefficient)
        except ValueError:
            flash("Le coefficient doit être un nombre.", "danger")
            return render_template("ajouter_matiere.html")

        if coefficient < 1:
            flash("Le coefficient doit être au moins 1.", "danger")
            return render_template("ajouter_matiere.html")

        m = Matiere(nom=nom, coefficient=coefficient, id_utilisateur=current_user.id)
        db.session.add(m)
        db.session.commit()

        flash("Matière ajoutée.", "success")
        return redirect(url_for("matieres.liste"))

    return render_template("ajouter_matiere.html")
