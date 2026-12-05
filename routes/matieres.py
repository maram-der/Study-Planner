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


@matieres.route("/matieres/<int:id>/modifier", methods=["GET", "POST"])
@login_required
def modifier(id):
    m = Matiere.query.filter_by(id=id, id_utilisateur=current_user.id).first_or_404()

    if request.method == "POST":
        nom = request.form.get("nom", "").strip()
        coefficient = request.form.get("coefficient", "1")

        if not nom:
            flash("Le nom de la matière est obligatoire.", "danger")
            return render_template("modifier_matiere.html", matiere=m)

        try:
            coefficient = int(coefficient)
        except ValueError:
            flash("Le coefficient doit être un nombre.", "danger")
            return render_template("modifier_matiere.html", matiere=m)

        if coefficient < 1:
            flash("Le coefficient doit être au moins 1.", "danger")
            return render_template("modifier_matiere.html", matiere=m)

        m.nom = nom
        m.coefficient = coefficient
        db.session.commit()

        flash("Matière modifiée.", "success")
        return redirect(url_for("matieres.liste"))

    return render_template("modifier_matiere.html", matiere=m)


@matieres.route("/matieres/<int:id>/supprimer", methods=["POST"])
@login_required
def supprimer(id):
    m = Matiere.query.filter_by(id=id, id_utilisateur=current_user.id).first_or_404()
    db.session.delete(m)
    db.session.commit()
    flash("Matière supprimée.", "success")
    return redirect(url_for("matieres.liste"))
