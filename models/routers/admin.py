from flask import Blueprint, render_template, request, redirect, url_for
from flask_login import login_required
from models.user import User, db
from utils.decorators import admin_required
import bcrypt

admin = Blueprint('admin', __name__)

@admin.route('/users')
@login_required
@admin_required
def list_users():
    users = User.query.all()
    return render_template('admin_users.html', users=users)

@admin.route('/users/create', methods=['POST'])
@login_required
@admin_required
def create_user():
    username = request.form['username']
    password = request.form['password'].encode('utf-8')
    hashed = bcrypt.hashpw(password, bcrypt.gensalt()).decode('utf-8')
    new_user = User(username=username, password_hash=hashed,
                    role=request.form['role'], full_name=request.form['full_name'])
    db.session.add(new_user)
    db.session.commit()
    return redirect(url_for('admin.list_users'))