from flask import Blueprint, render_template, request, redirect, url_for, flash
from models.rumour import Rumour
from models.report import Report
from models.user import User

rumour_bp = Blueprint('rumour', __name__)


# หน้ารวมข่าวลือ
@rumour_bp.route('/')
def index():
	sort_by = request.args.get('sort', 'report_count')
	rumours = Rumour.get_all(sort_by=sort_by)
	return render_template('rumour_list.html', rumours=rumours, sort_by=sort_by)


# หน้ารายละเอียด
@rumour_bp.route('/rumour/<int:rumour_id>')
def detail(rumour_id):
	rumour = Rumour.get_by_id(rumour_id)
	if not rumour:
		flash('ไม่พบข่าวลือนี้', 'error')
		return redirect(url_for('rumour.index'))
	reports = Report.get_by_rumour(rumour_id)
	users = User.get_all()
	return render_template('rumour_detail.html', rumour=rumour, reports=reports, users=users)


# หน้าสรุปผล
@rumour_bp.route('/summary')
def summary():
	panic_rumours = Rumour.get_panic_rumours()
	verified_rumours = Rumour.get_verified_rumours()
	return render_template('summary.html', panic_rumours=panic_rumours, verified_rumours=verified_rumours)


# รายงานข่าวลือ
@rumour_bp.route('/rumour/<int:rumour_id>/report', methods=['POST'])
def report_rumour(rumour_id):
	rumour = Rumour.get_by_id(rumour_id)
	if not rumour:
		flash('ไม่พบข่าวลือนี้', 'error')
		return redirect(url_for('rumour.index'))

	# verified แล้วรายงานเพิ่มไม่ได้
	if rumour['verification'] is not None:
		flash('ข่าวลือนี้ถูกตรวจสอบแล้ว ไม่สามารถรายงานเพิ่มได้', 'warning')
		return redirect(url_for('rumour.detail', rumour_id=rumour_id))

	reporter_id = request.form.get('reporter_id', type=int)
	report_type = request.form.get('report_type')

	if not reporter_id or not report_type:
		flash('กรุณากรอกข้อมูลให้ครบ', 'error')
		return redirect(url_for('rumour.detail', rumour_id=rumour_id))

	# เช็คซ้ำ user เดิมรายงานข่าวเดิมไม่ได้
	if Report.has_reported(reporter_id, rumour_id):
		flash('คุณได้รายงานข่าวลือนี้ไปแล้ว', 'warning')
		return redirect(url_for('rumour.detail', rumour_id=rumour_id))

	Report.create(reporter_id, rumour_id, report_type)
	Rumour.update_status(rumour_id)  # เช็คว่าถึง threshold panic หรือยัง

	flash('รายงานสำเร็จ', 'success')
	return redirect(url_for('rumour.detail', rumour_id=rumour_id))


# verify ข่าวลือ
@rumour_bp.route('/rumour/<int:rumour_id>/verify', methods=['POST'])
def verify_rumour(rumour_id):
	rumour = Rumour.get_by_id(rumour_id)
	if not rumour:
		flash('ไม่พบข่าวลือนี้', 'error')
		return redirect(url_for('rumour.index'))

	verification = request.form.get('verification')
	if verification not in ('true', 'false'):
		flash('ค่าการตรวจสอบไม่ถูกต้อง', 'error')
		return redirect(url_for('rumour.detail', rumour_id=rumour_id))

	Rumour.verify(rumour_id, verification)
	flash('ตรวจสอบข่าวลือสำเร็จ', 'success')
	return redirect(url_for('rumour.detail', rumour_id=rumour_id))
