"""CactusLab: inventario de cactus y suculentas (app base para las pruebas Selenium)."""
import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session, flash, g

USUARIO, CLAVE = "botanico", "Cactus2026!"


def validar(form):
    """Devuelve (datos, errores). Reglas de negocio usadas en los criterios de aceptacion."""
    errores = []
    nombre = form.get("nombre", "").strip()
    especie = form.get("especie", "").strip()
    if not 3 <= len(nombre) <= 50:
        errores.append("El nombre debe tener entre 3 y 50 caracteres.")
    if not 3 <= len(especie) <= 60:
        errores.append("La especie debe tener entre 3 y 60 caracteres.")
    try:
        altura = float(form.get("altura_cm", ""))
        if not 0.1 <= altura <= 500:
            raise ValueError
    except ValueError:
        errores.append("La altura debe ser un numero entre 0.1 y 500 cm.")
        altura = None
    try:
        cantidad = int(form.get("cantidad", ""))
        if not 1 <= cantidad <= 999:
            raise ValueError
    except ValueError:
        errores.append("La cantidad debe ser un entero entre 1 y 999.")
        cantidad = None
    return {"nombre": nombre, "especie": especie, "altura_cm": altura, "cantidad": cantidad}, errores


def init_db(path):
    con = sqlite3.connect(path)
    con.execute("""CREATE TABLE IF NOT EXISTS plantas(
        id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT, especie TEXT,
        altura_cm REAL, cantidad INTEGER)""")
    con.commit()
    con.close()


def create_app(db_path=None):
    app = Flask(__name__)
    app.secret_key = "cactuslab-dev"
    app.config["DB"] = db_path or os.environ.get("CACTUSLAB_DB", "cactuslab.db")
    init_db(app.config["DB"])

    def db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DB"])
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def cerrar(_):
        con = g.pop("db", None)
        if con:
            con.close()

    def protegido(fn):
        def wrapper(*a, **k):
            if not session.get("user"):
                return redirect(url_for("login"))
            return fn(*a, **k)
        wrapper.__name__ = fn.__name__
        return wrapper

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            if request.form.get("usuario") == USUARIO and request.form.get("clave") == CLAVE:
                session["user"] = USUARIO
                return redirect(url_for("inicio"))
            flash("Credenciales invalidas.", "error")
        return render_template("login.html")

    @app.route("/logout")
    def logout():
        session.clear()
        return redirect(url_for("login"))

    @app.route("/")
    @protegido
    def inicio():
        q = request.args.get("q", "").strip()
        filas = db().execute(
            "SELECT * FROM plantas WHERE nombre LIKE ? OR especie LIKE ? ORDER BY id",
            (f"%{q}%", f"%{q}%")).fetchall()
        return render_template("lista.html", plantas=filas, q=q)

    @app.route("/plantas/nueva", methods=["GET", "POST"])
    @protegido
    def crear():
        datos = {"nombre": "", "especie": "", "altura_cm": "", "cantidad": ""}
        if request.method == "POST":
            datos, errores = validar(request.form)
            if not errores:
                db().execute("INSERT INTO plantas(nombre,especie,altura_cm,cantidad) VALUES(?,?,?,?)",
                             tuple(datos.values()))
                db().commit()
                flash("Planta creada correctamente.", "ok")
                return redirect(url_for("inicio"))
            for e in errores:
                flash(e, "error")
            datos = request.form
        return render_template("form.html", titulo="Nueva planta", p=datos)

    @app.route("/plantas/<int:pid>/editar", methods=["GET", "POST"])
    @protegido
    def editar(pid):
        planta = db().execute("SELECT * FROM plantas WHERE id=?", (pid,)).fetchone()
        if not planta:
            return redirect(url_for("inicio"))
        if request.method == "POST":
            datos, errores = validar(request.form)
            if not errores:
                db().execute("UPDATE plantas SET nombre=?,especie=?,altura_cm=?,cantidad=? WHERE id=?",
                             (*datos.values(), pid))
                db().commit()
                flash("Planta actualizada correctamente.", "ok")
                return redirect(url_for("inicio"))
            for e in errores:
                flash(e, "error")
            planta = request.form
        return render_template("form.html", titulo="Editar planta", p=planta)

    @app.route("/plantas/<int:pid>/eliminar", methods=["POST"])
    @protegido
    def eliminar(pid):
        db().execute("DELETE FROM plantas WHERE id=?", (pid,))
        db().commit()
        flash("Planta eliminada correctamente.", "ok")
        return redirect(url_for("inicio"))

    return app


if __name__ == "__main__":
    create_app().run(port=5055, debug=True)
