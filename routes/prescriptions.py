from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from models.prescription import Prescription

prescriptions_bp = Blueprint('prescriptions', __name__)


@prescriptions_bp.route('/view/<int:prescription_id>')
@login_required
def view(prescription_id):
    rx = Prescription.query.get_or_404(prescription_id)
    if current_user.id not in (rx.patient_id, rx.doctor_id) and current_user.role != 'admin':
        flash('Access denied.', 'danger')
        return redirect(url_for('main.index'))
    return render_template('prescriptions/view.html', prescription=rx)
