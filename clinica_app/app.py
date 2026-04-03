from flask import Flask, render_template, request, redirect, session
import pandas as pd
import os

app = Flask(__name__)
app.secret_key = "clave_secreta_123"

archivo = "reservas.xlsx"

horas_base = ["10:00", "11:00", "12:00", "13:00", "14:00"]

if not os.path.exists(archivo):
    df = pd.DataFrame(columns=["Nombre", "Fecha", "Hora", "Servicio"])
    df.to_excel(archivo, index=False)

@app.route("/", methods=["GET", "POST"])
def index():
    mensaje = ""
    df = pd.read_excel(archivo)

    fecha = request.form.get("fecha")
    servicio = request.form.get("servicio")

    horas_disponibles = horas_base.copy()

    if fecha and servicio:
        ocupadas = df[(df["Fecha"] == fecha) & (df["Servicio"] == servicio)]["Hora"].tolist()
        horas_disponibles = [h for h in horas_base if h not in ocupadas]
    else:
        ocupadas = []

    if request.method == "POST" and request.form.get("hora"):
        nombre = request.form["nombre"]
        hora = request.form["hora"]

        if hora in ocupadas:
            mensaje = "❌ Hora ocupada"
        else:
            nueva = pd.DataFrame([[nombre, fecha, hora, servicio]],
                                 columns=["Nombre", "Fecha", "Hora", "Servicio"])
            df = pd.concat([df, nueva], ignore_index=True)
            df.to_excel(archivo, index=False)

            mensaje = f"✅ Reserva lista 👉 https://wa.me/569XXXXXXXX?text=Confirmo%20{servicio}%20el%20{fecha}%20a%20las%20{hora}"

    return render_template("index.html",
                           horas=horas_disponibles,
                           mensaje=mensaje,
                           fecha=fecha,
                           servicio=servicio)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form["user"] == "admin" and request.form["password"] == "1234":
            session["admin"] = True
            return redirect("/admin")
    return render_template("login.html")

@app.route("/admin")
def admin():
    if not session.get("admin"):
        return redirect("/login")

    df = pd.read_excel(archivo)
    reservas = df.to_dict(orient="records")
    return render_template("admin.html", reservas=reservas)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)