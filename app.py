from flask import Flask, render_template, request, redirect, url_for, flash, make_response
import sqlite3, csv, io
from pathlib import Path
from datetime import date

app = Flask(__name__)
app.secret_key = "change-this-before-deploying"
DB = Path(__file__).with_name("impactdesk.db")

def connect():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c

def init_db():
    with connect() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS volunteers(
          id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
          email TEXT, joined_on TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS activities(
          id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL,
          activity_date TEXT NOT NULL, category TEXT NOT NULL,
          volunteers_count INTEGER NOT NULL DEFAULT 0,
          beneficiaries INTEGER NOT NULL DEFAULT 0,
          volunteer_hours REAL NOT NULL DEFAULT 0, notes TEXT);
        """)
init_db()

@app.route("/")
def dashboard():
    with connect() as c:
        stats = c.execute("""SELECT COUNT(*) events,
          COALESCE(SUM(beneficiaries),0) beneficiaries,
          COALESCE(SUM(volunteer_hours),0) hours
          FROM activities""").fetchone()
        recent = c.execute("SELECT * FROM activities ORDER BY activity_date DESC,id DESC LIMIT 6").fetchall()
        categories = c.execute("SELECT category,SUM(beneficiaries) beneficiaries FROM activities GROUP BY category ORDER BY beneficiaries DESC").fetchall()
        volunteers = c.execute("SELECT COUNT(*) FROM volunteers").fetchone()[0]
    return render_template("dashboard.html", stats=stats, recent=recent, categories=categories, volunteer_count=volunteers)

@app.route("/activities", methods=["GET","POST"])
def activities():
    if request.method == "POST":
        title=request.form.get("title","").strip()
        day=request.form.get("activity_date","").strip()
        category=request.form.get("category","").strip()
        if not title or not day or not category:
            flash("Please complete the activity title, date and category.","error")
            return redirect(url_for("activities"))
        try:
            vc=max(0,int(request.form.get("volunteers_count",0)))
            ben=max(0,int(request.form.get("beneficiaries",0)))
            hours=max(0,float(request.form.get("volunteer_hours",0)))
        except ValueError:
            flash("Counts and hours must be valid numbers.","error")
            return redirect(url_for("activities"))
        with connect() as c:
            c.execute("""INSERT INTO activities(title,activity_date,category,volunteers_count,beneficiaries,volunteer_hours,notes)
              VALUES(?,?,?,?,?,?,?)""",(title,day,category,vc,ben,hours,request.form.get("notes","").strip()))
        flash("Activity saved.","success")
        return redirect(url_for("activities"))
    with connect() as c:
        rows=c.execute("SELECT * FROM activities ORDER BY activity_date DESC,id DESC").fetchall()
    return render_template("activities.html", activities=rows, today=date.today().isoformat())

@app.post("/activities/<int:item_id>/delete")
def delete_activity(item_id):
    with connect() as c: c.execute("DELETE FROM activities WHERE id=?",(item_id,))
    flash("Activity deleted.","success")
    return redirect(url_for("activities"))

@app.route("/volunteers", methods=["GET","POST"])
def volunteers():
    if request.method=="POST":
        name=request.form.get("name","").strip()
        if not name:
            flash("Please enter a name.","error")
            return redirect(url_for("volunteers"))
        with connect() as c:
            c.execute("INSERT INTO volunteers(name,email,joined_on) VALUES(?,?,?)",
              (name,request.form.get("email","").strip(),request.form.get("joined_on","") or date.today().isoformat()))
        flash("Volunteer added.","success")
        return redirect(url_for("volunteers"))
    with connect() as c:
        rows=c.execute("SELECT * FROM volunteers ORDER BY joined_on DESC,id DESC").fetchall()
    return render_template("volunteers.html", volunteers=rows, today=date.today().isoformat())

@app.post("/volunteers/<int:person_id>/delete")
def delete_volunteer(person_id):
    with connect() as c: c.execute("DELETE FROM volunteers WHERE id=?",(person_id,))
    flash("Volunteer deleted.","success")
    return redirect(url_for("volunteers"))

@app.route("/report.csv")
def report_csv():
    out=io.StringIO()
    writer=csv.writer(out)
    writer.writerow(["Activity","Date","Category","Volunteer participations","Beneficiaries reached","Volunteer hours","Notes"])
    with connect() as c: rows=c.execute("SELECT * FROM activities ORDER BY activity_date DESC").fetchall()
    for r in rows:
        writer.writerow([r["title"],r["activity_date"],r["category"],r["volunteers_count"],r["beneficiaries"],r["volunteer_hours"],r["notes"]])
    response=make_response(out.getvalue())
    response.headers["Content-Disposition"]="attachment; filename=impactdesk-report.csv"
    response.headers["Content-Type"]="text/csv; charset=utf-8"
    return response

if __name__=="__main__":
    app.run(debug=True)
