from flask import Flask, render_template, redirect, url_for
from models import db, Devlog, User, Log
from forms import LoginForm, RegisterForm, DevlogForm, LogForm
import os
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import LoginManager, login_user, logout_user, current_user, login_required

from uuid import uuid4

app = Flask(__name__)

app.config['SECRET_KEY'] = 'sigma kluc'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///products.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.path.join("static", "uploads")

db.init_app(app)

with app.app_context():
    db.create_all()

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route("/")
def home_page():
    games = Devlog.query.all()
    return render_template("index.html", games=games)

@app.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    error = None

    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()

        if not user:
            error = "Používateľ s týmto emailom neexistuje."

        elif not check_password_hash(user.password_hash, form.password.data):
            error = "Nesprávne heslo."

        else:
            login_user(user)
            return redirect(url_for("home_page"))

    return render_template("auth/login.html", form=form, error=error)

@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()

    if form.validate_on_submit():
        existing_user = User.query.filter_by(email=form.email.data).first()

        if existing_user:
            form.email.errors.append("Už existuje účet s týmto emailom.")
        else:
            new_user = User( username=form.username.data, email=form.email.data)
            new_user.set_password(form.password.data)

            db.session.add(new_user)
            db.session.commit()

            return redirect(url_for('login'))

    return render_template('auth/register.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home_page'))

@app.route('/pridaj_hru', methods=['GET', 'POST'])
def pridaj_hru():
    form = DevlogForm()

    if form.validate_on_submit():
        if form.obrazok.data:
            subor = form.obrazok.data
            # Pôvodná prípona súboru (.jpg, .png, ...)
            povodna_pripona = os.path.splitext(subor.filename)[1].lower()
            # Vygenerujeme úplne nové meno
            filename = f"{uuid4().hex}{povodna_pripona}"
            cesta = os.path.join("static/img/uploads", filename)
            subor.save(cesta)
        else:
            filename = "default.jpg"

        auth = current_user.username

        new_devlog = Devlog(
            name=form.name.data,
            description=form.description.data,
            obrazok=filename,
            auth=auth
        )

        db.session.add(new_devlog)
        db.session.commit()
        return redirect(url_for("home_page"))

    return render_template("pridaj_hru.html", form=form)

@app.route('/pridaj_log/<int:hra_id>', methods=['GET', 'POST'])
def pridaj_log(hra_id):
    form = LogForm()

    if form.validate_on_submit():
        if form.obrazok.data:
            subor = form.obrazok.data
            # Pôvodná prípona súboru (.jpg, .png, ...)
            povodna_pripona = os.path.splitext(subor.filename)[1].lower()
            # Vygenerujeme úplne nové meno
            filename = f"{uuid4().hex}{povodna_pripona}"
            cesta = os.path.join("static/img/uploads", filename)
            subor.save(cesta)
        else:
            filename = "default.jpg"

        new_log = Log(
            secondary_key = hra_id,
            log_name = form.log_name.data,
            log_text = form.log_text.data,
            obrazok = filename
        )

        db.session.add(new_log)
        db.session.commit()
        return redirect(url_for('zobraz_hru', hra_id=hra_id))

    return render_template("pridaj_log.html", form=form)
    

@app.route('/games')
def games():
    games = Devlog.query.all()
    return render_template("games.html", games=games)

@app.route('/zobraz_hru/<int:hra_id>')
def zobraz_hru(hra_id):
    hra = Devlog.query.get_or_404(hra_id)
    logs = Log.query.filter_by(secondary_key=hra_id)
    return render_template('zobraz_hru.html', hra = hra, logs=logs)


@app.route('/delete_game/<int:hra_id>', methods=['GET','POST'])
def delete_game(hra_id):
    hra = Devlog.query.get_or_404(hra_id)

    # delete any logs linked to this devlog first
    Log.query.filter_by(secondary_key=hra_id).delete(synchronize_session=False)

    # delete the image from server if it is not a default placeholder
    if hra.obrazok and hra.obrazok not in ["default.jpg", "default_product.jpg", "default.png"]:
        cesta = os.path.join(app.config['UPLOAD_FOLDER'], hra.obrazok)
        if os.path.exists(cesta):
            os.remove(cesta)

    db.session.delete(hra)
    db.session.commit()

    return redirect(url_for('games'))

@app.route('/delete_log/<int:log_id>', methods=['GET','POST'])
def delete_log(log_id):
    log = Log.query.get_or_404(log_id)
    hra_id = log.secondary_key

    # delete the image from server if it is not a default placeholder
    if log.obrazok and log.obrazok not in ["default.jpg", "default_product.jpg", "default.png"]:
        cesta = os.path.join(app.config['UPLOAD_FOLDER'], log.obrazok)
        if os.path.exists(cesta):
            os.remove(cesta)

    db.session.delete(log)
    db.session.commit()

    return redirect(url_for('zobraz_hru', hra_id=hra_id))