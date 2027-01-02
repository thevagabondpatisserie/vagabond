"""#284: DELETE/ROW_COUNT/rollback thật trên bench GitHub dùng một lần.

Không đăng ký vào bộ savepoint: hàm sản phẩm có commit thật. Khóa ba điều
kiện môi trường trước khi tạo dữ liệu, không dùng script này trên production.
"""
import os
from types import SimpleNamespace
from unittest.mock import patch

import frappe
from frappe.utils import add_days, nowdate
from vagabond import don_dep_db as dd


def chay():
	if (os.environ.get('GITHUB_ACTIONS') != 'true' or frappe.local.site != 'bench-ci.localhost'
		or not frappe.conf.get('vagabond_bench_thu')):
		raise RuntimeError('Chỉ kiểm dọn dữ liệu trên bench GitHub dùng một lần.')
	frappe.set_user('Administrator')
	from frappe.handler import is_valid_http_method
	with patch.object(frappe.local, 'request', SimpleNamespace(method='GET'), create=True):
		try:
			is_valid_http_method(dd.don_dep_ngay_bay_gio)
		except frappe.PermissionError:
			pass
		else:
			raise AssertionError('GET vẫn mở cửa xóa dữ liệu')
	with patch.object(frappe.local, 'request', SimpleNamespace(method='POST'), create=True):
		is_valid_http_method(dd.don_dep_ngay_bay_gio)
	ma = 'KT284-' + frappe.generate_hash(length=12)
	ten, ten_da_xoa = [], []
	if frappe.db.count('Version', {'creation': ['<', dd._moc(180)]}):
		raise AssertionError('Bench đã có Version cũ ngoài mẫu; cần nền sạch trước ca xóa.')
	try:
		for i in range(4):
			d = frappe.get_doc(dict(doctype='Version', ref_doctype='ToDo', docname=ma, data='{}'))
			d.insert(ignore_permissions=True)
			ten.append(d.name)
			frappe.db.set_value('Version', d.name, 'creation', add_days(nowdate(), -181 if i < 3 else -1), update_modified=False)
		for loai in ['Sales Invoice', '']:
			d = frappe.get_doc(dict(doctype='Version', ref_doctype=loai or 'ToDo', docname=ma, data='{}'))
			d.insert(ignore_permissions=True)
			ten.append(d.name)
			frappe.db.set_value('Version', d.name, {'creation': add_days(nowdate(), -181), 'ref_doctype': loai}, update_modified=False)
		if frappe.db.count('Deleted Document', {'creation': ['<', dd._moc(180)]}):
			raise AssertionError('Bench đã có Deleted Document cũ ngoài mẫu.')
		for loai, ngay in [('ToDo', -181), ('Sales Invoice', -181), ('', -181), ('ToDo', -1)]:
			d = frappe.get_doc(dict(doctype='Deleted Document', deleted_doctype=loai, deleted_name=ma, data='{}'))
			d.insert(ignore_permissions=True)
			ten_da_xoa.append(d.name)
			frappe.db.set_value('Deleted Document', d.name, 'creation', add_days(nowdate(), ngay), update_modified=False)
		frappe.db.commit()
		sql_goc = frappe.db.sql
		def hong(cau, *a, **kw):
			if str(cau).lower().startswith('select row_count'):
				raise RuntimeError('KT284 lỗi đọc số sau DELETE')
			return sql_goc(cau, *a, **kw)
		with patch.object(frappe.db, 'sql', hong):
			try:
				dd.don_mot_bang('Version', lo=2)
			except RuntimeError as e:
				if 'KT284' not in str(e):
					raise
			else:
				raise AssertionError('Lỗi số đếm bị nuốt thành thành công')
		if frappe.db.count('Version', {'name':['in',ten]}) != 6:
			raise AssertionError('DELETE chưa được rollback khi đọc số lỗi')
		if dd.don_mot_bang('Version', lo=2) != 3:
			raise AssertionError('ROW_COUNT/commit thật không đếm đúng ba dòng cũ')
		if not frappe.db.exists('Version', ten[3]):
			raise AssertionError('Dòng mới bị xóa nhầm')
		if dd.don_mot_bang('Version', lo=2) != 0:
			raise AssertionError('Lượt hai không rỗng')
		if not all(frappe.db.exists('Version', n) for n in ten[4:]):
			raise AssertionError('Mất lịch sử chứng từ bảo vệ hoặc loại chưa xác định')
		if dd.don_mot_bang('Deleted Document', lo=2) != 1:
			raise AssertionError('Không giới hạn xóa payload đúng phạm vi')
		if not all(frappe.db.exists('Deleted Document', n) for n in ten_da_xoa[1:]):
			raise AssertionError('Mất payload bảo vệ/chưa xác định/mới')
		if dd.gon_tep('KT284_khong_co_bang'):
			raise AssertionError('OPTIMIZE bảng không có bị nhận nhầm là thành công')
		if not dd.gon_tep('tabVersion'):
			raise AssertionError('OPTIMIZE bảng thật không xác nhận thành công')
		if not frappe.db.exists('Version', ten[3]):
			raise AssertionError('Dòng mới mất sau OPTIMIZE')
		print('PASS #284: GET/POST; rollback/ROW_COUNT; giữ lịch sử và payload chứng từ; OPTIMIZE OK/lỗi trên MariaDB thật.', flush=True)
	finally:
		frappe.db.rollback()
		if ten:
			frappe.db.delete('Version', {'name':['in',ten]})
		if ten_da_xoa:
			frappe.db.delete('Deleted Document', {'name':['in',ten_da_xoa]})
		frappe.db.commit()


def chay_gon():
	"""v619: gọn lịch sử máy ghi và xoá lịch sử ngắn, ba câu lệnh trên MariaDB thật."""
	import json
	if (os.environ.get('GITHUB_ACTIONS') != 'true' or frappe.local.site != 'bench-ci.localhost'
		or not frappe.conf.get('vagabond_bench_thu')):
		raise RuntimeError('Chỉ kiểm dọn dữ liệu trên bench GitHub dùng một lần.')
	frappe.set_user('Administrator')
	for dt in ('Sales Invoice', 'Web Page'):
		if frappe.db.count('Version', {'ref_doctype': dt, 'creation': ['<', dd._moc(30)]}):
			raise AssertionError('Bench đã có lịch sử %s cũ ngoài mẫu; cần nền sạch.' % dt)
	ma = 'KT618-' + frappe.generate_hash(length=10)
	dong = {'item_code': 'KT618', 'qty': 1, 'rate': 1000, 'description': 'Bánh kiểm ' * 300}
	du_lieu = json.dumps({'changed': [['status', 'Draft', 'Unpaid']], 'row_changed': [],
		'added': [['items', dong]], 'removed': [['items', dong]]}, indent=1)
	# Codex 4400115947: lịch sử máy đổi món thật thì giữ dòng thêm/bớt.
	doi_that = json.dumps({'changed': [], 'row_changed': [],
		'added': [['items', dict(dong, item_code='KT619-B', name='n1')]],
		'removed': [['items', dict(dong, item_code='KT619-A', name='o1')]]}, indent=1)
	mau = [('may-cu', 'Sales Invoice', None, -31), ('nguoi-cu', 'Sales Invoice', 'kt618@example.com', -31),
		('may-moi', 'Sales Invoice', None, -1), ('web-cu', 'Web Page', None, -31), ('web-moi', 'Web Page', None, -1),
		('may-doi-that', 'Sales Invoice', None, -32)]
	khoa_con_tro = dd.CON_TRO % 'Sales Invoice'
	frappe.db.set_global(khoa_con_tro, None)
	ten = {}
	try:
		for k, dt, owner, ngay in mau:
			d = frappe.get_doc(dict(doctype='Version', ref_doctype=dt, docname=ma, data=doi_that if k == 'may-doi-that' else du_lieu))
			d.insert(ignore_permissions=True)
			ten[k] = d.name
			# v1403: hook before_insert đã gọn lúc ghi; đặt lại dữ liệu thô để giả lần lưu có trước bản này.
			luc_ghi = json.loads(frappe.db.get_value('Version', d.name, 'data'))
			nen_gon = dt == 'Sales Invoice' and k != 'may-doi-that'
			if bool(luc_ghi.get(dd.DAU_GON)) != nen_gon or (nen_gon and (luc_ghi['added'] or luc_ghi['removed'])):
				raise AssertionError('Hook gọn lúc ghi sai ở %s: %r' % (k, luc_ghi))
			gia = {'creation': add_days(nowdate(), ngay), 'data': doi_that if k == 'may-doi-that' else du_lieu}
			if owner:
				gia['owner'] = owner
			frappe.db.set_value('Version', d.name, gia, update_modified=False)
		frappe.db.commit()
		kq = dd.gon_lich_su_lap('Sales Invoice', lo=2)
		if kq['so_dong'] != 2 or kq['byte'] <= 0:
			raise AssertionError('Gọn sai số dòng trên MariaDB thật: %r' % kq)
		d = json.loads(frappe.db.get_value('Version', ten['may-cu'], 'data'))
		if d['added'] or d['removed'] or d['changed'] != [['status', 'Draft', 'Unpaid']] or dd.DAU_GON not in d:
			raise AssertionError('Lịch sử máy cũ gọn sai: %r' % d)
		n = frappe.db.get_value('Version', ten['nguoi-cu'], ['data', 'owner'], as_dict=True)
		if n.owner != 'kt618@example.com' or json.loads(n.data)['changed'] != [['status', 'Draft', 'Unpaid']] or json.loads(n.data)['added']:
			raise AssertionError('Lịch sử người sửa gọn sai: %r' % n)
		if frappe.db.get_value('Version', ten['may-moi'], 'data') != du_lieu:
			raise AssertionError('Đụng nhầm lịch sử mới')
		if frappe.db.get_value('Version', ten['may-doi-that'], 'data') != doi_that:
			raise AssertionError('Mất dấu vết đổi món thật')
		if not frappe.db.get_global(khoa_con_tro):
			raise AssertionError('Không lưu con trỏ gọn')
		if dd.gon_lich_su_lap('Sales Invoice', lo=2)['so_dong'] != 0:
			raise AssertionError('Lượt hai vẫn gọn lại dòng đã gọn')
		if dd.don_version_ngan('Web Page', lo=1) != 1:
			raise AssertionError('Không xoá đúng một lịch sử trang web cũ')
		if frappe.db.exists('Version', ten['web-cu']) or not frappe.db.exists('Version', ten['web-moi']):
			raise AssertionError('Xoá sai lịch sử trang web')
		if not all(frappe.db.exists('Version', ten[k]) for k in ('may-cu', 'nguoi-cu', 'may-moi')):
			raise AssertionError('Mất lịch sử hoá đơn bán')
		print('PASS v619: gọn lúc ghi và gọn lịch sử cũ, giữ đổi món thật, người lưu và lịch sử mới, lưu con trỏ, xoá lịch sử web cũ trên MariaDB thật.', flush=True)
	finally:
		frappe.db.rollback()
		frappe.db.delete('Version', {'docname': ma})
		frappe.db.set_global(khoa_con_tro, None)
		frappe.db.commit()


def chay_thu_va_tep():
	"""v1403: bỏ ruột tệp kèm của thư đã gửi, gọn tệp bảng trên MariaDB thật."""
	from email import message_from_string
	from email.mime.application import MIMEApplication
	from email.mime.multipart import MIMEMultipart
	from email.mime.text import MIMEText
	if (os.environ.get('GITHUB_ACTIONS') != 'true' or frappe.local.site != 'bench-ci.localhost'
		or not frappe.conf.get('vagabond_bench_thu')):
		raise RuntimeError('Chỉ kiểm dọn dữ liệu trên bench GitHub dùng một lần.')
	frappe.set_user('Administrator')
	m = MIMEMultipart()
	m['Subject'], m['Message-Id'] = 'KT1403', '<kt1403@example.com>'
	m.attach(MIMEText('Nội dung thư', 'plain', 'utf-8'))
	t = MIMEApplication(b'x' * 200000)
	t.add_header('Content-Disposition', 'attachment', filename='unc-gia.pdf')
	m.attach(t)
	thu, ten = m.as_string(), {}
	frappe.db.set_global(dd.CON_TRO_THU, None)
	try:
		for k, tt, ngay in (('cu', 'Sent', -8), ('moi', 'Sent', -2), ('cho', 'Not Sent', -8)):
			d = frappe.get_doc(dict(doctype='Email Queue', sender='kt1403@example.com', message=thu, status='Sent',
				recipients=[dict(recipient='kt1403@example.com', status='Sent')]))
			d.insert(ignore_permissions=True)
			ten[k] = d.name
			frappe.db.set_value('Email Queue', d.name, {'creation': add_days(nowdate(), ngay), 'status': tt, 'message': thu}, update_modified=False)
		frappe.db.commit()
		if dd.bo_tep_thu_da_gui() != 1 or dd.bo_tep_thu_da_gui() != 0:
			raise AssertionError('Bỏ tệp sai số thư')
		for k in ('moi', 'cho'):
			if frappe.db.get_value('Email Queue', ten[k], 'message') != thu:
				raise AssertionError('Đụng nhầm thư ' + k)
		sau = message_from_string(frappe.db.get_value('Email Queue', ten['cu'], 'message'))
		if [p.get_filename() for p in sau.walk() if p.get_filename()] != ['unc-gia.pdf'] or sau['Message-Id'] != '<kt1403@example.com>':
			raise AssertionError('Mất tên tệp hay mã thư')
		truoc = frappe.db.count('Version')
		cu = frappe.db.sql('select @@session.lock_wait_timeout')[0][0]
		with patch.object(dd, 'bang_can_thu', lambda ds: [t for t, *_ in ds if t in ('tabVersion', 'tabError Log')]):
			if sorted(dd.thu_cho_trong()) != ['tabError Log', 'tabVersion']:
				raise AssertionError('OPTIMIZE không xác nhận OK trên MariaDB thật')
		if frappe.db.count('Version') != truoc or frappe.db.sql('select @@session.lock_wait_timeout')[0][0] != cu:
			raise AssertionError('Gọn tệp làm đổi dữ liệu hoặc không trả lại giờ chờ khoá')
		print('PASS v1403: bỏ ruột tệp thư đã gửi, giữ tên tệp; gọn tệp bảng trên MariaDB thật.', flush=True)
	finally:
		frappe.db.rollback()
		for n in ten.values():
			frappe.db.delete('Email Queue Recipient', {'parent': n})
			frappe.db.delete('Email Queue', {'name': n})
		frappe.db.set_global(dd.CON_TRO_THU, None)
		frappe.db.commit()


if __name__ == '__main__':
	if os.environ.get('GITHUB_ACTIONS') != 'true':
		raise RuntimeError('Không chạy ngoài GitHub Actions.')
	frappe.init(site='bench-ci.localhost', sites_path='.')
	frappe.connect()
	try:
		chay()
		chay_gon()
		chay_thu_va_tep()
	finally:
		frappe.db.rollback()
		frappe.destroy()
