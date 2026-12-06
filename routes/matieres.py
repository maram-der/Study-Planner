from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from models import db, Matiere, SeancePrevue, Chapitre, Etape

matieres = Blueprint("matieres", __name__)
JOURS = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]
METHODS = ["exercice", "memorisation", "relecture", "devoirs"]
MAX_ETAPES = 20


def trouver_matiere(id):
    """Retourne la matière si elle appartient à l'utilisateur connecté, sinon 404."""
    return Matiere.query.filter_by(
        id=id, id_utilisateur=current_user.id
    ).first_or_404()


def trouver_chapitre(m, id_chapitre):
    """Retourne le chapitre s'il appartient à la matière m, sinon 404."""
    return Chapitre.query.filter_by(id=id_chapitre, id_matiere=m.id).first_or_404()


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
        nbr_cours_total = request.form.get("nbr_cours_total", "0")
        heure_semaine = request.form.get("heure_semaine", "1")

        if not nom:
            flash("Le nom de la matière est obligatoire.", "danger")
            return render_template("ajouter_matiere.html")

        try:
            coefficient = int(coefficient)
        except ValueError:
            flash("Le coefficient doit être un nombre.", "danger")
            return render_template("ajouter_matiere.html")
        try:
            nbr_cours_total = int(nbr_cours_total)
        except ValueError:
            flash("Le nombre de cours total doit être un nombre.", "danger")
            return render_template("ajouter_matiere.html")
        try:
            heure_semaine = float(heure_semaine)
        except ValueError:
            flash("Les heures à faire par semaine doivent être un nombre.", "danger")
            return render_template("ajouter_matiere.html")

        if coefficient < 1:
            flash("Le coefficient doit être au moins 1.", "danger")
            return render_template("ajouter_matiere.html")
        if nbr_cours_total < 0:
            flash("Le nombre de cours ne peut pas être négatif.", "danger")
            return render_template("ajouter_matiere.html")
        if heure_semaine < 0 or heure_semaine > 100:
            flash("Les heures par semaine doivent être entre 0 et 100.", "danger")
            return render_template("ajouter_matiere.html")

        m = Matiere(
            nom=nom,
            coefficient=coefficient,
            nbr_cours_total=nbr_cours_total,
            heure_semaine=heure_semaine,
            id_utilisateur=current_user.id,
        )
        db.session.add(m)
        db.session.commit()

        flash("Matière ajoutée.", "success")
        return redirect(url_for("matieres.liste"))

    return render_template("ajouter_matiere.html")


@matieres.route("/matieres/<int:id>/modifier", methods=["GET", "POST"])
@login_required
def modifier(id):
    m = trouver_matiere(id)

    if request.method == "POST":
        nom = request.form.get("nom", "").strip()
        coefficient = request.form.get("coefficient", "1")
        nbr_cours_total = request.form.get("nbr_cours_total", "0")
        heure_semaine = request.form.get("heure_semaine", "1")

        if not nom:
            flash("Le nom de la matière est obligatoire.", "danger")
            return render_template("modifier_matiere.html", matiere=m)

        try:
            coefficient = int(coefficient)
        except ValueError:
            flash("Le coefficient doit être un nombre.", "danger")
            return render_template("modifier_matiere.html", matiere=m)
        try:
            nbr_cours_total = int(nbr_cours_total)
        except ValueError:
            flash("Le nombre de cours total doit être un nombre.", "danger")
            return render_template("modifier_matiere.html", matiere=m)
        try:
            heure_semaine = float(heure_semaine)
        except ValueError:
            flash("Les heures à faire par semaine doivent être un nombre.", "danger")
            return render_template("modifier_matiere.html", matiere=m)

        if coefficient < 1:
            flash("Le coefficient doit être au moins 1.", "danger")
            return render_template("modifier_matiere.html", matiere=m)
        if nbr_cours_total < 0:
            flash("Le nombre de cours ne peut pas être négatif.", "danger")
            return render_template("modifier_matiere.html", matiere=m)
        if nbr_cours_total < len(m.chapitres):
            flash(
                f"Le minimum est {len(m.chapitres)} : c'est le nombre de chapitres existants.",
                "danger",
            )
            return render_template("modifier_matiere.html", matiere=m)
        if heure_semaine < 0 or heure_semaine > 100:
            flash("Les heures par semaine doivent être entre 0 et 100.", "danger")
            return render_template("modifier_matiere.html", matiere=m)

        m.nom = nom
        m.coefficient = coefficient
        m.nbr_cours_total = nbr_cours_total
        m.heure_semaine = heure_semaine
        db.session.commit()

        flash("Matière modifiée.", "success")
        return redirect(url_for("matieres.liste"))

    return render_template("modifier_matiere.html", matiere=m)


@matieres.route("/matieres/<int:id>/supprimer", methods=["POST"])
@login_required
def supprimer(id):
    m = trouver_matiere(id)
    db.session.delete(m)
    db.session.commit()
    flash("Matière supprimée.", "success")
    return redirect(url_for("matieres.liste"))


@matieres.route("/matieres/<int:id>/chapitres")
@login_required
def chapitres(id):
    m = trouver_matiere(id)
    return render_template("chapitres.html", matiere=m)


@matieres.route("/matieres/<int:id>/chapitres/ajouter", methods=["POST"])
@login_required
def ajouter_chapitre(id):
    m = trouver_matiere(id)
    titre = request.form.get("titre", "").strip()

    if not titre or len(titre) > 150:
        flash("Le titre est obligatoire (150 caractères maximum).", "danger")
        return redirect(url_for("matieres.chapitres", id=id))

    db.session.add(Chapitre(titre=titre, id_matiere=m.id))

    if len(m.chapitres) + 1 > m.nbr_cours_total:
        m.nbr_cours_total = len(m.chapitres) + 1

    db.session.commit()
    flash("Chapitre ajouté.", "success")
    return redirect(url_for("matieres.chapitres", id=id))


@matieres.route(
    "/matieres/<int:id>/chapitres/<int:id_chapitre>/basculer", methods=["POST"]
)
@login_required
def basculer_chapitre(id, id_chapitre):
    m = trouver_matiere(id)
    c = trouver_chapitre(m, id_chapitre)

    if c.etapes:
        flash("Ce chapitre a des étapes : coche ses étapes à la place.", "danger")
        return redirect(url_for("matieres.chapitres", id=id))

    c.fait = not c.fait
    db.session.commit()
    return redirect(url_for("matieres.chapitres", id=id))


@matieres.route(
    "/matieres/<int:id>/chapitres/<int:id_chapitre>/supprimer", methods=["POST"]
)
@login_required
def supprimer_chapitre(id, id_chapitre):
    m = trouver_matiere(id)
    c = trouver_chapitre(m, id_chapitre)
    db.session.delete(c)
    db.session.commit()
    flash("Chapitre supprimé.", "success")
    return redirect(url_for("matieres.chapitres", id=id))


@matieres.route(
    "/matieres/<int:id>/chapitres/<int:id_chapitre>/etapes/ajouter", methods=["POST"]
)
@login_required
def ajouter_etape(id, id_chapitre):
    m = trouver_matiere(id)
    c = trouver_chapitre(m, id_chapitre)
    titre = request.form.get("titre", "").strip()

    if not titre or len(titre) > 150:
        flash(
            "Le titre de l'étape est obligatoire (150 caractères maximum).", "danger"
        )
        return redirect(url_for("matieres.chapitres", id=id))
    if len(c.etapes) >= MAX_ETAPES:
        flash(f"Maximum {MAX_ETAPES} étapes par chapitre.", "danger")
        return redirect(url_for("matieres.chapitres", id=id))

    db.session.add(Etape(titre=titre, id_chapitre=c.id))
    db.session.commit()
    flash("Étape ajoutée.", "success")
    return redirect(url_for("matieres.chapitres", id=id))


@matieres.route(
    "/matieres/<int:id>/chapitres/<int:id_chapitre>/etapes/<int:id_etape>/basculer",
    methods=["POST"],
)
@login_required
def basculer_etape(id, id_chapitre, id_etape):
    m = trouver_matiere(id)
    c = trouver_chapitre(m, id_chapitre)
    e = Etape.query.filter_by(id=id_etape, id_chapitre=c.id).first_or_404()
    e.fait = not e.fait
    db.session.commit()
    return redirect(url_for("matieres.chapitres", id=id))


@matieres.route(
    "/matieres/<int:id>/chapitres/<int:id_chapitre>/etapes/<int:id_etape>/supprimer",
    methods=["POST"],
)
@login_required
def supprimer_etape(id, id_chapitre, id_etape):
    m = trouver_matiere(id)
    c = trouver_chapitre(m, id_chapitre)
    e = Etape.query.filter_by(id=id_etape, id_chapitre=c.id).first_or_404()
    db.session.delete(e)
    db.session.commit()
    flash("Étape supprimée.", "success")
    return redirect(url_for("matieres.chapitres", id=id))


@matieres.route("/matieres/<int:id>/planning", methods=["GET"])
@login_required
def planning(id):
    m = trouver_matiere(id)
    return render_template("planning.html", matiere=m, jours=JOURS)


@matieres.route(
    "/matieres/<int:id>/planning/<int:id_seance>/supprimer", methods=["POST"]
)
@login_required
def supprimer_seance(id, id_seance):
    m = trouver_matiere(id)
    s = SeancePrevue.query.filter_by(id=id_seance, id_matiere=m.id).first_or_404()
    db.session.delete(s)
    db.session.commit()
    flash("Séance supprimée.", "success")
    return redirect(url_for("matieres.planning", id=id))


@matieres.route("/matieres/<int:id>/planning/ajouter", methods=["POST"])
@login_required
def ajouter_seance(id):
    m = trouver_matiere(id)

    jour = request.form.get("jour", "")
    heures = request.form.get("heures", "")
    methode = request.form.get("methode", "")
    note = request.form.get("note", "").strip()

    try:
        jour = int(jour)
        heures = float(heures)
    except ValueError:
        flash("Valeurs invalides.", "danger")
        return redirect(url_for("matieres.planning", id=id))

    if jour < 0 or jour > 6:
        flash("Jour invalide.", "danger")
        return redirect(url_for("matieres.planning", id=id))
    if not (0 < heures <= 4):
        flash("Les heures doivent être entre 0 et 4.", "danger")
        return redirect(url_for("matieres.planning", id=id))
    if methode not in METHODS:
        flash("Méthode invalide.", "danger")
        return redirect(url_for("matieres.planning", id=id))

    s = SeancePrevue(
        jour=jour, heures=heures, methode=methode, note=note or None, id_matiere=m.id
    )
    db.session.add(s)
    db.session.commit()

    flash("Séance ajoutée.", "success")
    return redirect(url_for("matieres.planning", id=id))
