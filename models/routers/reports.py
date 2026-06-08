from flask import Blueprint, render_template, request
from flask_login import login_required
from models.attendance import Attendance, db
from models.user import User
from utils.decorators import admin_required
from datetime import datetime, timedelta
import calendar

reports = Blueprint('reports', __name__)

@reports.route('/monthly', methods=['GET', 'POST'])
@login_required
@admin_required
def monthly():
    if request.method == 'POST':
        year = int(request.form['year'])
        month = int(request.form['month'])
        # Calcular días laborables (simplificado: lunes a viernes)
        num_days = calendar.monthrange(year, month)[1]
        working_days = sum(1 for day in range(1, num_days+1)
                           if datetime(year, month, day).weekday() < 5)
        # Por cada empleado
        employees = User.query.filter_by(role='employee').all()
        report_data = []
        for emp in employees:
            records = Attendance.query.filter(
                Attendance.user_id == emp.id,
                db.extract('year', Attendance.entry_time) == year,
                db.extract('month', Attendance.entry_time) == month,
                Attendance.status == 'closed'
            ).all()
            total_hours = 0.0
            tardies = 0
            for r in records:
                if r.entry_time.time() > datetime.strptime('08:00', '%H:%M').time():
                    tardies += 1
                delta = r.exit_time - r.entry_time
                total_hours += delta.total_seconds() / 3600
            attended_days = len(records)
            absences = working_days - attended_days
            report_data.append({
                'employee': emp.full_name,
                'total_hours': round(total_hours, 2),
                'tardies': tardies,
                'absences': absences if absences > 0 else 0
            })
        return render_template('report.html', data=report_data, year=year, month=month)
    return render_template('report_form.html')