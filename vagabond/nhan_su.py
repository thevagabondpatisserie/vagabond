"""Thu moi nhan vien vao app dien thoai.

Anh Viet 03/08/2026: thu moi mac dinh cua Frappe dan nguoi ta vao ban quan tri
tren may tinh, shipper bam vao lac duong. Tu nay thu moi CHI noi ve app dien
thoai: dat mat khau, mo app, gan ra man hinh chinh. Khong nhac gi toi desk.

Cach hoat dong: doctype User duoc thay bang lop NguoiDung ben duoi (khai o
hooks.override_doctype_class), chi ghi de dung ham gui thu chao mung.
"""

import inspect
import json

import frappe
from frappe.core.doctype.user.user import User
from frappe.utils import get_url

from vagabond.lib import cfg
# Xâu phông cho thư điện tử, khai một nơi. Thư hiện trên máy NGƯỜI NHẬN nên
# phông của nó khác phông bản in. Xem vagabond/mau_chuan.py.
from vagabond.mau_chuan import PHONG_THU

# Bo mau va khuon thu nay lay tu MOT cho: vagabond/thu_khung.py (03/09/2026).
# Cac ten duoi day giu lai de cac tep khac dang import khong vo; viet moi thi
# goi thang thu_khung.
from vagabond import thu_khung as _tk

XANH = _tk.XANH
XANH_NHAT = _tk.KEM
XANH_DAM = _tk.XANH_DAM
CHU = _tk.MUC
VIEN = _tk.KE
LIEN_KET = _tk.LIEN_KET


def link_app():
	"""Dia chi app cho nhan vien. Uu tien o cai dat (de doi sang ten mien
	rieng khi DNS xong) roi moi den dia chi cua site."""
	try:
		c = cfg()
		if (c.get("link_app") or "").strip():
			return c.get("link_app").strip().rstrip("/")
	except Exception:
		pass
	return get_url().rstrip("/")


def _doi_ve_app(lien_ket):
	"""Frappe dung ten mien goc cua site cho lien ket dat mat khau. Doi sang
	ten mien app de nhan vien luon o lai trong app dien thoai."""
	try:
		from urllib.parse import urlsplit

		p = urlsplit(lien_ket or "")
		if not p.path:
			return lien_ket
		return link_app() + p.path + (("?" + p.query) if p.query else "")
	except Exception:
		return lien_ket


def _lien_ket_dat_mat_khau(doc):
	"""Sinh lien ket dat mat khau roi doi ve ten mien app.

	Frappe v16 doi ten ham nay thanh `_reset_password`; ban cu ten
	`reset_password`. Do ca hai de khong vo khi nang cap.
	"""
	ham = getattr(doc, "_reset_password", None) or getattr(doc, "reset_password", None)
	if not ham:
		frappe.throw("Không sinh được liên kết đặt mật khẩu.")
	return _doi_ve_app(ham())


def _nut_xanh(dia_chi, chu):
	"""Nut chinh. Giu ten cu cho cac cho dang goi."""
	return _tk.nut(dia_chi, chu, goc_anh=_tk.goc_anh())


def _nut_vien(dia_chi, chu):
	"""Nut phu."""
	return _tk.nut(dia_chi, chu, phu=True, goc_anh=_tk.goc_anh())


def _buoc(so, tieu_de, noi_dung):
	"""Mot buoc danh so trong vong tron robin egg."""
	goc = _tk.goc_anh()
	return (
		'<tr><td style="padding:0 0 16px">'
		'<table role="presentation" cellpadding="0" cellspacing="0" border="0" width="100%%">'
		'<tr><td width="36" valign="top">'
		'<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>'
		'<td width="26" height="26" align="center" background="%s" bgcolor="%s" '
		'style="border-radius:13px;font-family:' + PHONG_THU + ';font-size:13px;'
		'font-weight:bold;color:%s">%s</td></tr></table></td>'
		'<td style="font-family:' + PHONG_THU + ';font-size:14px;line-height:1.65;color:%s">'
		'<b>%s</b><br>%s</td></tr></table></td></tr>'
	) % (_tk._anh(goc, _tk.ANH_LOT_XANH), XANH, XANH_DAM, so, CHU, tieu_de, noi_dung)


def thu_moi_html(ten, link_dat_mat_khau, dia_chi_app):
	"""Dung noi dung thu moi. Tach rieng de xem truoc duoc ma khong phai gui."""
	than = (
		_tk.doan("Chào <b>%s</b>," % _tk.h(ten or ""))
		+ _tk.doan(
			"Bạn đã có tài khoản trên <b>app quản lý nội bộ của công ty</b>. "
			"App chạy thẳng trên <b>điện thoại</b>, không cần cài đặt gì, chỉ cần làm ba bước dưới đây.",
			cach=18,
		)
		+ '<table role="presentation" cellpadding="0" cellspacing="0" border="0" width="100%">'
		+ _buoc(1, "Đặt mật khẩu",
			"Bấm nút bên dưới, gõ mật khẩu mới hai lần rồi lưu lại. Nhớ mật khẩu này để đăng nhập app.")
		+ '<tr><td style="padding:0 0 22px">%s</td></tr>' % _nut_vien(link_dat_mat_khau, "Đặt mật khẩu")
		+ _buoc(2, "Mở app trên điện thoại",
			"Bấm nút Mở app bên dưới, đăng nhập bằng email và mật khẩu vừa đặt.")
		+ '<tr><td style="padding:0 0 22px">%s</td></tr>' % _nut_xanh(dia_chi_app, "Mở app")
		+ _buoc(3, "Gắn app ra màn hình chính",
			"iPhone: bấm nút Chia sẻ ở thanh dưới rồi chọn Thêm vào MH chính. "
			"Android: bấm dấu ba chấm góc trên rồi chọn Thêm vào màn hình chính. "
			"Từ lần sau chỉ cần bấm biểu tượng như một app bình thường.")
		+ "</table>"
		+ _tk.o_kem(
			"Đăng nhập bằng chính <b>địa chỉ email này</b> và mật khẩu bạn vừa đặt. "
			"App dùng trên điện thoại là đủ, không cần mở trên máy tính.",
			goc_anh=_tk.goc_anh(),
		)
	)
	return _tk.khung("Tài khoản app của bạn đã sẵn sàng", than, chan="nhan_vien", nhan="Chào mừng", banner="tai_khoan_san_sang")


def thu_dat_lai_mk_html(ten, lien_ket, phut=0):
	"""Thư đặt lại mật khẩu, thay mẫu tiếng Anh mặc định của Frappe (v952)."""
	goc = _tk.goc_anh()
	han = " Link dùng được trong %d phút." % int(phut) if phut else ""
	than = (
		_tk.doan("Chào <b>%s</b>," % _tk.h(ten or "bạn"))
		+ _tk.doan("Có yêu cầu đặt lại mật khẩu cho tài khoản của bạn. Bấm nút dưới đây để đặt mật khẩu mới.%s" % han)
		+ _tk.nut(lien_ket, "Đặt mật khẩu mới", goc_anh=goc)
		+ _tk.o_kem("Không phải bạn yêu cầu thì bỏ qua email này, mật khẩu cũ vẫn dùng được.", goc_anh=goc)
	)
	return _tk.khung("Đặt lại mật khẩu", than, chan="nhan_vien", nhan="Tài khoản", banner="dat_lai_mat_khau")


O_BO_PHAN = ("custom_phong_ban", "custom_bo_phan", "custom_kho_phu_trach")


def doi_bo_phan(cu, moi):
	"""THUẦN: các ô bộ phận, kho phụ trách khác nhau giữa hai bản tài khoản. Trống và None là một."""
	return [o for o in O_BO_PHAN if str(cu.get(o) or "").strip() != str(moi.get(o) or "").strip()]


class NguoiDung(User):
	"""Thư tài khoản và chốt trải bộ vai mẫu của User v16."""

	def validate(self):
		self._giu_bo_phan()
		super().validate()

	def _giu_bo_phan(self):
		"""v1332: không ai tự đổi bộ phận, kho phụ trách của chính mình (việc phải làm trước Ra ca và phạm
		vi xem việc đọc các ô này). Màn Quản lý người dùng, Nhân sự ghi bằng db.set_value nên không qua đây."""
		if self.is_new() or self.name != frappe.session.user or self.flags.ignore_permissions or "System Manager" in frappe.get_roles():
			return
		cu = self.get_doc_before_save() or frappe.db.get_value("User", self.name, "*", as_dict=True) or {}
		if doi_bo_phan(cu, self):
			frappe.throw("Bộ phận và kho phụ trách của tài khoản do quản lý đổi ở Quản lý người dùng. Lập phiếu cho bộ phận khác thì chọn ngay trên phiếu.",
				frappe.PermissionError)

	def populate_role_profile_roles(self):
		from vagabond.quyen_cap_ban_dau import TRUONG
		from vagabond.quyen_hieu_luc import da_ngung_cap_bu
		dung = da_ngung_cap_bu()
		if self.name in frappe.STANDARD_USERS:
			return super().populate_role_profile_roles()
		if self.is_new():
			self.set(TRUONG, int(dung))
			return super().populate_role_profile_roles()
		if not dung:
			self.set(TRUONG, 0)
			return super().populate_role_profile_roles()
		cu = self.get_doc_before_save() or frappe.get_doc('User', self.name)
		# Core đã chuyển tên profile cũ sang bảng con trước hàm này.
		profiles = lambda d: {r.role_profile for r in (d.get('role_profiles') or [])}
		doi = profiles(cu) != profiles(self)
		vai = lambda d: {r.role for r in (d.get('roles') or [])}
		self.set(TRUONG, 0 if doi or vai(cu) != vai(self) else int(cu.get(TRUONG) or 0))
		if doi:
			return super().populate_role_profile_roles()

	def send_welcome_mail_to_user(self):
		try:
			lien_ket = _lien_ket_dat_mat_khau(self)
			frappe.sendmail(
				recipients=self.email,
				subject="Tài khoản app The Vagabond Pâtisserie",
				message=thu_moi_html(self.full_name or self.first_name or "", lien_ket, link_app()),
				delayed=False,
				retry=3,
			)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "vagabond: gui thu moi loi")
			super().send_welcome_mail_to_user()

	def password_reset_mail(self, link):
		"""Frappe gọi khi có người bấm Quên mật khẩu. Hỏng thì lùi về thư mặc
		định, vì người ta đang đứng ngoài app chờ lá thư này."""
		if not self.enabled:
			return
		try:
			phut = frappe.utils.cint(frappe.get_system_settings("reset_password_link_expiry_duration")) // 60
			html = thu_dat_lai_mk_html(self.full_name or self.first_name or "", link, phut)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "vagabond: dung thu dat lai mat khau loi")
			return super().password_reset_mail(link)
		tham_so = dict(
			recipients=self.email,
			subject="Đặt lại mật khẩu - The Vagabond Pâtisserie",
			message=html,
			delayed=False,
			retry=3,
		)
		# Link đặt mật khẩu không nên nằm lại trong hàng đợi thư. Frappe 16.27
		# chưa có tham số này, truyền vào là lỗi và người ta không nhận được thư.
		if "redact_message_after_send" in inspect.signature(frappe.sendmail).parameters:
			tham_so["redact_message_after_send"] = True
		frappe.sendmail(**tham_so)


@frappe.whitelist()
def xem_truoc_thu_moi():
	"""Tra ve HTML thu moi voi du lieu gia de duyet mau, khong gui cho ai."""
	if "System Manager" not in frappe.get_roles():
		frappe.throw("Chỉ quản trị xem trước được.")
	return thu_moi_html("Trương Minh Lâm", link_app() + "/update-password?key=xem-truoc", link_app())


@frappe.whitelist()
def moi_nhan_su(users, that_su=0):
	"""Gui lai thu moi cho cac tai khoan da tao.

	that_su = 0: chi thu thu, khong gui - tra ve danh sach se gui cho ai.
	that_su = 1: gui that.
	"""
	if "System Manager" not in frappe.get_roles():
		frappe.throw("Chỉ quản trị gửi lời mời được.")
	if isinstance(users, str):
		users = json.loads(users)
	ra = []
	for u in users or []:
		d = frappe.db.get_value("User", u, ["name", "full_name", "enabled"], as_dict=True)
		if not d:
			ra.append({"user": u, "ket_qua": "không thấy tài khoản"})
			continue
		if not d.enabled:
			ra.append({"user": u, "ket_qua": "tài khoản đang tắt, bỏ qua"})
			continue
		if not frappe.utils.cint(that_su):
			ra.append({"user": u, "ten": d.full_name, "ket_qua": "sẽ gửi"})
			continue
		try:
			doc = frappe.get_doc("User", u)
			lien_ket = _lien_ket_dat_mat_khau(doc)
			frappe.sendmail(
				recipients=doc.email,
				subject="Tài khoản app The Vagabond Pâtisserie",
				message=thu_moi_html(doc.full_name or "", lien_ket, link_app()),
				delayed=False,
				retry=3,
			)
			ra.append({"user": u, "ten": d.full_name, "ket_qua": "đã gửi"})
		except Exception:
			frappe.log_error(frappe.get_traceback(), "vagabond: gui lai thu moi loi")
			ra.append({"user": u, "ten": d.full_name, "ket_qua": "lỗi, xem Error Log"})
	return ra


@frappe.whitelist()
def ds_nhan_su_theo_vai(vai="Shipper"):
	"""Danh sach tai khoan dang bat theo vai tro, kem ten day du."""
	if "System Manager" not in frappe.get_roles():
		frappe.throw("Chỉ quản trị xem được.")
	rows = frappe.get_all("Has Role", filters={"role": vai, "parenttype": "User"}, fields=["parent"])
	ra = []
	for r in rows:
		if r.parent in ("Administrator", "Guest"):
			continue
		d = frappe.db.get_value("User", r.parent, ["full_name", "enabled"], as_dict=True)
		if d and d.enabled:
			ra.append({"user": r.parent, "ten": d.full_name})
	return sorted(ra, key=lambda x: x["ten"] or "")


def _khung_thu(tieu_de, than, nut="", chan="nhan_vien", nhan="", banner="thong_bao_noi_bo"):
	"""Khung thu dung chung. Giu ten cu; than thu la vagabond/thu_khung.py.

	Mac dinh chan thu NHAN VIEN vi cac cho goi cu deu la thu cho nguoi trong
	cong ty. Thu cho khach hay nha cung cap phai truyen chan= cho dung.
	"""
	return _tk.khung(tieu_de, than, nut_html=nut, chan=chan, nhan=nhan, banner=banner)


def _o_nhat(noi_dung):
	return _tk.o_kem(noi_dung, goc_anh=_tk.goc_anh())


def _tien(v):
	try:
		return "{:,.0f}".format(float(v or 0)).replace(",", ".")
	except Exception:
		return "0"


CONG_TY = "CÔNG TY TNHH PATISSERIE VAGABOND"


@frappe.whitelist()
def khoi_dong():
	"""Du lieu nen app nhan vien can luc mo: vai tro, kho, nhom hang.

	Truoc day app tu doc ba bang nay bang quyen cua chinh nguoi dung. Vai
	Shipper khong co quyen doc Warehouse, Item Group va User nen ca ba loi
	quyen mot luc, man hinh chinh treo mai o dong ho cat. Gom lai mot loi
	goi chay bang quyen he thong, chi tra ve ten - khong co so lieu nhay cam.
	"""
	if frappe.session.user in ("Guest", "", None):
		frappe.throw("Chưa đăng nhập.")
	kho = frappe.get_all(
		"Warehouse",
		filters={"is_group": 0, "disabled": 0, "company": CONG_TY},
		pluck="name",
		order_by="name",
		limit_page_length=200,
	)
	nhom = frappe.get_all(
		"Item Group",
		fields=["name", "parent_item_group", "is_group", "custom_bep_phu_trach"],
		order_by="name",
		limit_page_length=0,
	)
	vai = set(frappe.get_roles())
	kq = _quyen_trang_chu(vai)
	kq.update(vai=sorted(vai), kho=kho, nhom=nhom)

	return kq


@frappe.whitelist()
def o_duoc_vao():
	"""Thử lại quyền cho phiên đang đăng nhập; không nhận người hay vai từ trình duyệt."""
	if frappe.session.user in ("Guest", "", None):
		frappe.throw("Chưa đăng nhập.")
	return _quyen_trang_chu(set(frappe.get_roles()))['o_trang_chu']


def _quyen_trang_chu(vai):
	# Dùng đúng bộ vai của cửa máy chủ, không tạo thêm quy tắc quyền trên JS.
	# #398 vòng 4: cờ này mở các lời gọi sang cổng bán hàng, nên dùng đúng bộ vai
	# của cổng đó (Sales thật và kế toán), không dùng cổng chung.
	from vagabond.ban_hang import QUYEN_BAN_HANG, QUYEN_BAN_VA_KE_TOAN
	from vagabond.bao_cao import QUYEN_XEM
	from vagabond.phan_tich import QUYEN_BANG_SANG
	kq = {
		"quyen_nen": {"ban_hang": bool(vai & QUYEN_BAN_VA_KE_TOAN),
			"cong_chung": bool(vai & QUYEN_BAN_HANG),
			"bao_cao": bool(vai & QUYEN_XEM),
			"bang_sang": bool(vai & QUYEN_BANG_SANG),
			# v626: phân hệ Tài chính, Giám đốc và người Giám đốc chọn đích danh.
			"tai_chinh": _co_tai_chinh(vai)},
		# v701: hồ sơ nhân sự của chính người này (ô Hồ sơ nhân sự của tôi trên trang chủ).
		"ho_so_nv": _ho_so_nv(),
		# v703: chấm công: có hồ sơ nhân viên (thấy Chấm công, Lịch làm việc), là quản lý
		# (thấy Duyệt, Xếp lịch, Bảng chấm công), số yêu cầu chờ mình duyệt.
		"cham_cong": _cham_cong(),
		# v949: ô Brief thiết kế trên trang chủ: người soạn, hoặc người đang được giao brief.
		"brief": _co_brief(),
		# v954: ô Kế hoạch marketing: người lập kế hoạch, hoặc người có việc được giao.
		"ke_hoach_mkt": _co_ke_hoach_mkt(),
		# v956: ô Tìm khách sỉ: Marketing, Sales, quản lý, giám đốc.
		"tim_si": _co_tim_si()}

	from vagabond.khung.ds import danh_ba
	kq['atelier_tao'] = _co_atelier()
	kq['danh_muc'] = {o['ma']: o['ten'] for o in danh_ba()}
	kq['quyen_nen']['doc'] = {dt: bool(frappe.db.exists("DocType", dt) and frappe.has_permission(dt, "read")) for dt in (
		"Department", "Material Request", "Payment Entry", "Work Order",
		"Purchase Receipt", "RnD Purchase Request", "Phieu Kiem Ke", "Sales Invoice",
	)}
	kq['o_trang_chu'] = {'user': frappe.session.user, 'vai': sorted(vai), 'ma': tinh_o_hien_nay(vai, kq),
		'quyen_nen': kq['quyen_nen'], 'brief': kq['brief'],
		'ke_hoach_mkt': kq['ke_hoach_mkt'], 'tim_si': kq['tim_si'],
		'danh_muc': kq['danh_muc'], 'cham_cong': kq['cham_cong'], 'ho_so_nv': kq['ho_so_nv'],
		# None ở đây là lỗi đọc chấm công; nhân viên chưa có hồ sơ vẫn nhận dict.
		# Không để lỗi một phần giả làm danh sách quyền thành công rồi mất Chấm công.
		'loi': kq['cham_cong'] is None}
	from vagabond.quyen_vao import ghep_boot
	ghep_boot(kq)
	return kq


def tinh_o_hien_nay(vai, ngu_canh):
	"""Cùng cửa tính ô cho boot và bản xem trước B1, không có luật thứ hai."""
	from vagabond.danh_ba_o import tinh_o
	return tinh_o(vai, ngu_canh)


def _co_atelier():
	try:
		from vagabond import atelier
		return bool(atelier.duoc_tao())
	except Exception:
		frappe.log_error(frappe.get_traceback(), "nhan_su: o app ca nhan")
		return False


def _co_tim_si():
	try:
		from vagabond import tim_khach_si
		return 1 if tim_khach_si.duoc_dung() else 0
	except Exception:
		frappe.log_error(frappe.get_traceback(), "nhan_su: o tim khach si")
		return 0


def _co_ke_hoach_mkt():
	# Giữ mã 0/1/2 từ cửa gốc, không ép thành bool.
	try:
		from vagabond import ke_hoach_marketing
		return int(ke_hoach_marketing.co_ke_hoach() or 0)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "nhan_su: o ke hoach marketing")
		return 0


def _co_brief():
	# 2 là được giao theo người, khác 1 chỉ có vai người soạn.
	try:
		from vagabond import brief_thiet_ke
		return int(brief_thiet_ke.co_brief() or 0)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "nhan_su: o brief thiet ke")
		return 0


def _cham_cong():
	try:
		from vagabond import cham_cong
		return cham_cong.tom_tat_trang_chu()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "nhan_su: cham cong trang chu")
		return None


def _ho_so_nv():
	try:
		from vagabond import ho_so_nhan_su
		return ho_so_nhan_su.tom_tat_cua(frappe.session.user)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "nhan_su: ho so nhan su cua toi")
		return None


def _co_tai_chinh(vai):
	try:
		from vagabond import tai_chinh
		return bool(tai_chinh.co_quyen(frappe.session.user, vai))
	except Exception:
		frappe.log_error(frappe.get_traceback(), "nhan_su: co quyen tai chinh")
		return False
