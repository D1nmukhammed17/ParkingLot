import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash
from models import Car
from config import HOUR_PRICE

app = Flask(__name__)
app.secret_key = "parking-lot-secret-key"

DATABASE = "parking.db"


def get_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    connection = get_db()
    connection.execute("""
        CREATE TABLE IF NOT EXISTS cars (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            plate TEXT NOT NULL,
            owner TEXT NOT NULL,
            hours INTEGER NOT NULL
        )
    """)
    connection.commit()
    connection.close()


@app.route("/")
def index():
    connection = get_db()
    cars = connection.execute(
        "SELECT * FROM cars ORDER BY id DESC"
    ).fetchall()
    connection.close()

    total_cars = len(cars)
    total_income = sum(
        Car(car["plate"], car["owner"], car["hours"]).fee()
        for car in cars
    )

    return render_template(
        "index.html",
        cars=cars,
        total_cars=total_cars,
        total_income=total_income,
        hour_price=HOUR_PRICE
    )


@app.route("/add", methods=["POST"])
def add_car():
    plate = request.form.get("plate", "").strip().upper()
    owner = request.form.get("owner", "").strip()
    hours_text = request.form.get("hours", "").strip()

    if not plate or not owner or not hours_text:
        flash("Барлық өрістерді толтырыңыз!", "error")
        return redirect(url_for("index"))

    try:
        hours = int(hours_text)
        if hours <= 0:
            raise ValueError
    except ValueError:
        flash("Тұрақ уақыты оң бүтін сан болуы керек!", "error")
        return redirect(url_for("index"))

    connection = get_db()
    connection.execute(
        "INSERT INTO cars (plate, owner, hours) VALUES (?, ?, ?)",
        (plate, owner, hours)
    )
    connection.commit()
    connection.close()

    flash("Автокөлік тұраққа сәтті қосылды!", "success")
    return redirect(url_for("index"))


@app.route("/delete/<int:car_id>", methods=["POST"])
def delete_car(car_id):
    connection = get_db()
    connection.execute("DELETE FROM cars WHERE id = ?", (car_id,))
    connection.commit()
    connection.close()

    flash("Автокөлік тұрақтан шығарылды!", "success")
    return redirect(url_for("index"))


init_db()

if __name__ == "__main__":
    app.run(debug=True)
