from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models.attendance import Attendance, db
from datetime import datetime

attendance = Blueprint('attendance', __name__)

@attendance.route('/')
@login_required
def dashboard():
    # Mostrar estado actual
    open_record = Attendance.query.filter_by(user_id=current_user.id, status='open').first()
    return render_template('dashboard.html', open_record=open_record)

@attendance.route('/entry', methods=['POST'])
@login_required
def entry():
    # Verificar que no haya registro abierto hoy
    today_open = Attendance.query.filter(
        Attendance.user_id == current_user.id,
        Attendance.status == 'open',
        db.func.date(Attendance.entry_time) == datetime.utcnow().date()
    ).first()
    if today_open:
        flash('Ya tiene una entrada sin salida registrada hoy. Registre la salida primero.')
        return redirect(url_for('attendance.dashboard'))
    new_att = Attendance(user_id=current_user.id, entry_time=datetime.utcnow())
    db.session.add(new_att)
    db.session.commit()
    flash('Entrada registrada exitosamente.')
    return redirect(url_for('attendance.dashboard'))

@attendance.route('/exit', methods=['POST'])
@login_required
def exit():
    open_record = Attendance.query.filter_by(user_id=current_user.id, status='open').first()
    if not open_record:
        flash('No hay entrada pendiente de salida.')
        return redirect(url_for('attendance.dashboard'))
    open_record.exit_time = datetime.utcnow()
    open_record.status = 'closed'
    db.session.commit()
    flash('Salida registrada.')
    return redirect(url_for('attendance.dashboard'))