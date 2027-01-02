"""v1085 chạy THẬT trên ERPNext: người bếp (chỉ có vai Manufacturing User, không có
quyền kho) bấm Chốt phiếu Đếm hôm nay thì tồn kho và sổ cái đổi ngay.

Chính sách tự động anh Việt duyệt 26/12/2026 (cổng kế toán H10.5). Đối chiếu tới số
tiền, chiều Nợ/Có và đúng tài khoản. Kho, mã, người đều là bản ghi thử của ca.
"""
import contextlib
import time
from unittest.mock import patch

import frappe
from frappe.utils import flt, nowdate

from vagabond import kiem_ke
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.gia_von_kiem_ke_547 import _kho
from vagabond.khung.kiem_that.gram_bom_252 import _kho_rieng
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, khong_nem, la
from vagabond.khung.kiem_that.tat_lo_545 import _kiem_ke, _phieu, _ton
from vagabond.khung.kiem_that.thu_kho_dich_512 import _mon
from vagabond.khung.kiem_that.thu_quy_tien_mat_628 import _tk


def _nguoi_bep():
	email = "bep-dem-1085@vi-du.vn"
	if not frappe.db.exists("User", email):
		u = frappe.get_doc({"doctype": "User", "email": email, "first_name": "Bếp Mẫu", "send_welcome_email": 0,
			"roles": [{"role": "Manufacturing User"}]})
		u.flags.ignore_permissions = True
		u.insert(ignore_permissions=True)
		nen._DA_TAO.append(("User", u.name))
	return email


def _phieu_dem(kho, dong, ghi_chu=None, may_chia=1):
	d = frappe.get_doc({"doctype": "Phieu Kiem Ke", "kho": kho, "ngay_kiem": nowdate(), "pham_vi": "Tất cả", "trang_thai": "Đang kiểm",
		"ghi_chu": ghi_chu or kiem_ke.GHI_CHU_LICH % nowdate(),
		"items": [{"item_code": m, "item_name": m, "dvt": "Gram", "so_luong": sl, "da_dem": da} for m, sl, da in dong]})
	d.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Phieu Kiem Ke", d.name))
	if may_chia:
		d.db_set("vgb_may_chia", 1, update_modified=False)
	return d


@contextlib.contextmanager
def _soi_loi():
	"""Máy bếp chỉ thấy câu gọn; ca phải in được lỗi thật nằm trong Error Log."""
	goc = frappe.log_error

	def ghi(title=None, message=None, *a, **k):
		if "tu ghi so" in "%s %s" % (title, message):
			nen._LOI.append("lỗi thật khi ghi sổ:\n%s" % str(title)[-2500:] + "\n%s" % message)
			return None
		return goc(title, message, *a, **k)
	with patch.object(frappe, "log_error", ghi):
		yield


def _hai_tk():
	"""(hàng thiếu, hàng thừa)."""
	return _tk(cong_ty(), "1381", "Asset"), _tk(cong_ty(), "3381", "Liability")


def _rong(phieu):
	"""{tài khoản: Nợ trừ Có} của một phiếu điều chỉnh."""
	ra = {}
	for g in frappe.get_all("GL Entry", filters={"voucher_type": "Stock Reconciliation", "voucher_no": phieu, "is_cancelled": 0},
			fields=["account", "debit", "credit"], limit_page_length=0):
		ra[g.account] = round(ra.get(g.account, 0) + flt(g.debit) - flt(g.credit), 2)
	return ra


def _chot(ten, hai=None, co_tk=True, **k):
	"""Người bếp bấm Chốt phiếu, quyền thật của vai. Kho thử mang tên của ca nên
	khai là kho bếp trong lúc chạy. `hai`: (1381, 3381) thử của ca;
	`co_tk`: hệ thống tài khoản có hai tài khoản đó."""
	truoc = frappe.session.user
	hai = dict(zip(("1381", "3381"), hai or _hai_tk())) if co_tk else {}
	with patch.object(kiem_ke, "la_kho_bep_dem", lambda t: True), \
			patch("vagabond.but_toan._tim_tk", lambda so, cty=None: {"name": hai[so]} if so in hai else None), _soi_loi():
		frappe.set_user(_nguoi_bep())
		try:
			kq = kiem_ke.chot_dem_hang_ngay(ten, **k)
		finally:
			frappe.set_user(truoc)
	if (kq or {}).get("name"):
		nen._DA_TAO.append(("Stock Reconciliation", kq["name"]))
	return kq


@ca("v1085 thật: bếp không có quyền kho chốt phiếu Đếm hôm nay thì tồn đổi ngay, sổ cái đúng tiền, đúng chiều, đúng tài khoản")
def _vao_so_ngay():
	cty = cong_ty()
	kho = _kho(cty)
	thieu, thua, het, chua = [_mon("NVLT-KT1085" + x) for x in "ABCD"]
	for m, gia in ((thieu, 400), (thua, 200), (het, 100), (chua, 50)):
		if not khong_nem("nhập " + m, lambda m=m, gia=gia: _phieu(cty, kho, m, 100, "Material Receipt", gia)):
			return
	time.sleep(1.2)
	dung("người bếp không có quyền lập phiếu điều chỉnh", not frappe.has_permission("Stock Reconciliation", "create", user=_nguoi_bep()))
	p = _phieu_dem(kho, [(thieu, 90, 1), (thua, 130, 1), (het, 0, 1), (chua, 0, 0)])
	# v1146: còn món chưa nhập số thì chưa chốt được, vì chốt phiếu là được Ra ca.
	try:
		_chot(p.name)
		dung("thiếu một món phải bị chặn", False)
	except frappe.ValidationError as e:
		frappe.clear_messages()
		dung("nói số món còn thiếu: %s" % e, "Còn 1 món chưa nhập số" in str(e))
	p.reload()
	la("chưa chốt, tồn chưa đổi", (p.trang_thai, _ton(thieu, kho)), ("Đang kiểm", 100))
	p.items[3].so_luong, p.items[3].da_dem = 100, 1
	with patch.object(kiem_ke, "la_kho_bep_dem", lambda t: True):
		p.save(ignore_permissions=True)
	thieu_tk, thua_tk = hai = _hai_tk()
	kq = khong_nem("chốt phiếu", lambda: _chot(p.name, hai))
	if not kq or not kq.get("name"):
		dung("vào sổ được: %s" % kq, False)
		return
	la("chủ phiếu điều chỉnh là người đếm, phiên trả lại đúng người", (frappe.db.get_value("Stock Reconciliation", kq["name"], "owner"),
		frappe.session.user != _nguoi_bep()), (_nguoi_bep(), True))
	la("vào sổ luôn", (kq.get("da_ghi"), kq.get("ly_do")), (1, None))
	p.reload()
	la("phiếu đã ghi sổ, nối phiếu điều chỉnh", (p.trang_thai, p.stock_reconciliation), ("Đã ghi sổ", kq.get("name")))
	la("tồn theo số đếm, món khớp sổ giữ nguyên", [_ton(m, kho) for m in (thieu, thua, het, chua)], [90, 130, 0, 100])
	la("đơn giá không bị kéo lệch", [flt(frappe.db.get_value("Bin", {"item_code": m, "warehouse": kho}, "valuation_rate")) for m in (thieu, thua)], [400, 200])
	# Thiếu 10 x 400 + hết 100 x 100 = Nợ 1381 14.000 đ. Thừa 30 x 200 = Có 3381 6.000 đ. Không bù trừ vào nhau.

	def soi(ten):
		so = _rong(kq["name"])
		la(ten + ": Nợ hàng thiếu 14.000, Có hàng thừa 6.000", (so.pop(thieu_tk, 0), so.pop(thua_tk, 0)), (14000, -6000))
		la(ten + ": Có đúng một tài khoản kho 8.000", list(so.values()), [-8000])
		dung(ten + ": đối ứng là tài khoản kho", all(frappe.db.get_value("Account", a, "account_type") == "Stock" for a in so))
	soi("chốt")
	# Tính lại bút toán như lúc lõi chạy repost giá vốn: vẫn chia đúng hai tài khoản.
	from erpnext.accounts.utils import _delete_accounting_ledger_entries
	sr = frappe.get_doc("Stock Reconciliation", kq["name"])
	_delete_accounting_ledger_entries("Stock Reconciliation", sr.name)
	sr.make_gl_entries(gl_entries=sr.get_gl_entries(), from_repost=True)
	soi("tính lại giá vốn")
	lai = _chot(p.name, hai)
	la("bấm lại không sinh phiếu thứ hai", (lai.get("name"), frappe.db.count("Stock Reconciliation Item", {"item_code": thieu, "docstatus": 1})), (kq["name"], 1))


@ca("v1085 thật: Kho tổng 307, người bếp không chốt được và lưu phiếu thì mất dấu; người được gắn giữ kho mở phiếu, chốt là vào sổ")
def _kho_tong():
	from vagabond import kho_san_xuat, viec_can_lam

	cty = cong_ty()
	kho = _kho_rieng(cty, "1085T")[0]
	m = _mon("NVLT-KT1085G")
	khong_nem("nhập", lambda: _phieu(cty, kho, m, 100, "Material Receipt", 300))
	time.sleep(1.2)
	hai = dict(zip(("1381", "3381"), _hai_tk()))
	nguoi, truoc = _nguoi_bep(), frappe.session.user
	# Ô "kho phụ trách" là Custom Field tạo trên site thật, bench cài mới chưa có:
	# có ô thì ghi và đọc ô thật, chưa có thì thay đúng hàm đọc ô đó.
	co_o, giu = frappe.db.has_column("User", "custom_kho_phu_trach"), []

	def gan_giu(ds):
		giu[:] = ds
		if co_o:
			frappe.db.set_value("User", nguoi, "custom_kho_phu_trach", ", ".join(ds), update_modified=False)
	doc_giu = viec_can_lam._kho_cua if co_o else (lambda *a: list(giu))

	def lam(viec):
		"""Kho thử đóng vai Kho tổng; quyền đọc thật từ hồ sơ người dùng thử."""
		with patch.object(kho_san_xuat, "KHO_GOC", kho), patch("vagabond.but_toan._tim_tk", lambda so, cty=None: {"name": hai[so]}), \
				patch.object(viec_can_lam, "_kho_cua", doc_giu), _soi_loi():
			frappe.set_user(nguoi)
			try:
				return viec()
			except frappe.ValidationError as e:
				return str(e)
			finally:
				frappe.set_user(truoc)

	def the():
		return kho in [x["kho"] for x in kiem_ke.ds_dem_hom_nay()["kho"]]
	gan_giu([])
	p = _phieu_dem(kho, [(m, 60, 1)])
	la("bếp không thấy thẻ Kho tổng", lam(the), False)
	dung("bếp không mở được phiếu", "bộ phận Kho" in str(lam(lambda: kiem_ke.mo_phieu_hom_nay(kho))))
	dung("bếp không chốt được", "bộ phận Kho" in str(lam(lambda: kiem_ke.chot_dem_hang_ngay(p.name))))

	def tu_luu():
		d = frappe.get_doc("Phieu Kiem Ke", p.name)
		d.trang_thai = "Chờ duyệt"
		d.save(ignore_permissions=True)
	lam(tu_luu)
	la("bếp tự lưu thì mất dấu, tồn giữ nguyên", (int(frappe.db.get_value("Phieu Kiem Ke", p.name, "vgb_may_chia") or 0), _ton(m, kho)), (0, 100))
	frappe.db.set_value("Phieu Kiem Ke", p.name, "trang_thai", "Đã huỷ", update_modified=False)

	gan_giu([kho])
	la("người giữ kho thấy thẻ", lam(the), True)
	r = lam(lambda: kiem_ke.mo_phieu_hom_nay(kho))
	if not isinstance(r, dict) or not r.get("name"):
		dung("mở được phiếu: %s" % r, False)
		return
	nen._DA_TAO.append(("Phieu Kiem Ke", r["name"]))

	def dem_chot():
		d = frappe.get_doc("Phieu Kiem Ke", r["name"])
		d.items[0].so_luong, d.items[0].da_dem = 70, 1
		d.save(ignore_permissions=True)
		return kiem_ke.chot_dem_hang_ngay(r["name"])
	kq = lam(dem_chot)
	if isinstance(kq, dict) and kq.get("name"):
		nen._DA_TAO.append(("Stock Reconciliation", kq["name"]))
	la("vào sổ, tồn theo số đếm", (isinstance(kq, dict) and kq.get("da_ghi") or str(kq), _ton(m, kho)), (1, 70))


@ca("v1085 thật: bản vá tích tin kiểm kê Kho tổng cho nhóm đang nhận tồn âm, chạy lại không đổi, nhóm thật không bị đụng")
def _ban_va():
	from vagabond.patches import v1085_tin_dem_kho as vt

	loc = {"parenttype": "Vagabond Settings", "parentfield": "zalo_nhom"}
	goc = frappe.get_all
	that = {r.name: r.tin_nhan for r in goc("Vagabond Kenh Zalo", filters=loc, fields=["name", "tin_nhan"], limit_page_length=0)}
	ten = []
	for i, tn in enumerate(("kho_ton_am", "bh_dat_ban", "")):
		d = frappe.get_doc(dict(doctype="Vagabond Kenh Zalo", parent="Vagabond Settings", parenttype="Vagabond Settings",
			parentfield="zalo_nhom", idx=900 + i, ten_nhom="Nhóm kiểm 1085 số %d" % i, tin_nhan=tn, bat=0))
		d.name = "KIEM1085-" + frappe.generate_hash(length=8)
		d.db_insert()
		ten.append(d.name)

	def chi_nhom_ca(dt, *a, **k):
		if dt == "Vagabond Kenh Zalo":
			k = dict(k, filters=dict(k.get("filters") or {}, name=["in", ten]))
		return goc(dt, *a, **k)
	with patch.object(frappe, "get_all", side_effect=chi_nhom_ca):
		vt.execute()
		la("chạy lại không đổi", vt.execute(), 0)
	la("đúng nhóm", ["kho_kiem_ke_sang" in (frappe.db.get_value("Vagabond Kenh Zalo", n, "tin_nhan") or "") for n in ten], [True, False, False])
	la("nhóm thật giữ nguyên", {r.name: r.tin_nhan for r in goc("Vagabond Kenh Zalo", filters=dict(loc, name=["not in", ten]),
		fields=["name", "tin_nhan"], limit_page_length=0)}, that)


@ca("v1085 thật: món chưa có giá vốn thì không ghi nửa chừng, phiếu giữ số đếm; phiếu lập tay không vào sổ bằng cửa này")
def _khong_ghi_duoc():
	cty = cong_ty()
	kho = _kho_rieng(cty, "1085G")[0]
	co, moi = _mon("NVLT-KT1085E"), _mon("NVLT-KT1085F")
	khong_nem("nhập", lambda: _phieu(cty, kho, co, 100, "Material Receipt", 400))
	time.sleep(1.2)
	p = _phieu_dem(kho, [(co, 80, 1), (moi, 5, 1)])
	kq = khong_nem("chốt", lambda: _chot(p.name))
	p.reload()
	la("chưa vào sổ, có lý do", ((kq or {}).get("da_ghi"), "giá vốn" in str((kq or {}).get("ly_do"))), (0, True))
	la("số đếm còn, không đổi tồn", (p.trang_thai, flt(p.items[0].so_luong), _ton(co, kho)), ("Chờ duyệt", 80, 100))
	# Món vừa đếm thì chưa đến hạn lại; huỷ phiếu trên để lịch chia lại món đó.
	frappe.db.set_value("Phieu Kiem Ke", p.name, "trang_thai", "Đã huỷ", update_modified=False)
	# Phiếu máy lập từ nút Đếm hôm nay mang dấu, người bếp lưu số vẫn còn dấu; gọi
	# thẳng cửa tạo phiếu theo lịch (không qua nút) thì không có dấu.
	for may_chia in (True, False):
		tao = khong_nem("máy lập phiếu", lambda: kiem_ke._tao_phieu_lich(kho, 10, may_chia=may_chia)) or {}
		if not tao.get("name"):
			dung("máy lập được phiếu: %s" % tao, False)
			return
		nen._DA_TAO.append(("Phieu Kiem Ke", tao["name"]))
		m = frappe.get_doc("Phieu Kiem Ke", tao.get("name"))
		m.items[0].so_luong = 80
		m.save(ignore_permissions=True)
		la("dấu máy chia còn sau khi lưu", int(frappe.db.get_value("Phieu Kiem Ke", m.name, "vgb_may_chia") or 0), int(may_chia))
	p = _phieu_dem(kho, [(co, 80, 1)])
	kq = khong_nem("chốt khi chưa có tài khoản 1381", lambda: _chot(p.name, co_tk=False))
	la("chờ kế toán", ((kq or {}).get("da_ghi"), "tài khoản 1381" in str((kq or {}).get("ly_do")), _ton(co, kho)), (0, True, 100))
	# Lập tay, gõ ghi chú giống phiếu máy chia và gửi kèm dấu: máy chủ xoá dấu.
	gia = _phieu_dem(kho, [(co, 80, 1)], may_chia=0)
	gia.reload()
	gia.vgb_may_chia = 1
	gia.save(ignore_permissions=True)
	gia.reload()
	la("dấu gửi kèm bị xoá", int(gia.vgb_may_chia or 0), 0)
	for ten in (gia.name, _phieu_dem(kho, [(co, 80, 1)], ghi_chu="Kiểm kê cuối tháng mẫu").name):
		try:
			_chot(ten)
			chan = False
		except frappe.ValidationError:
			chan = True
		la("phiếu lập tay bị từ chối, tồn giữ nguyên", (chan, _ton(co, kho)), (True, 100))


@ca("v1185 thật: thủ kho có vai quản lý mở phiếu đang đếm không thấy tồn; chốt thiếu 30 thì vào sổ 120, chuông giám đốc nêu đúng món; quản lý thấy lại hai cột")
def _thu_kho_dem_mu():
	from vagabond import bao_cham_cong, thong_bao

	cty = cong_ty()
	kho = _kho_rieng(cty, "1185T")[0]
	m = _mon("NVLT-KT1185K")
	if not khong_nem("nhập", lambda: _phieu(cty, kho, m, 150, "Material Receipt", 300)):
		return
	time.sleep(1.2)
	p, truoc, gui = _phieu_dem(kho, [(m, 0, 0)]), frappe.session.user, []

	def mo():
		with patch.object(kiem_ke, "la_kho_bep_dem", lambda t: True), patch.object(kiem_ke, "_la_quan_ly", lambda: True):
			r = kiem_ke.mo_phieu(p.name)
		return r["dem_mu"], r["items"][0]["ton_he_thong"]
	la("đang đếm thì che", mo(), (1, None))
	p.reload()
	p.items[0].so_luong, p.items[0].da_dem = 120, 1
	with patch.object(kiem_ke, "la_kho_bep_dem", lambda t: True):
		p.save(ignore_permissions=True)
	la("đã nhập số vẫn che", mo(), (1, None))
	# Lưu thẳng trạng thái Đã ghi sổ: chặn ở máy chủ, tồn và phiếu giữ nguyên.
	p.reload()
	p.trang_thai = "Đã ghi sổ"
	try:
		with patch.object(kiem_ke, "la_kho_bep_dem", lambda t: True):
			p.save(ignore_permissions=True)
		dung("lưu thẳng Đã ghi sổ phải bị chặn", False)
	except frappe.ValidationError:
		frappe.clear_messages()
	la("chưa đổi gì", (frappe.db.get_value("Phieu Kiem Ke", p.name, "trang_thai"), _ton(m, kho)), ("Đang kiểm", 150))
	# Bench không commit thật: chốt xong tự chạy đúng việc phiếu này vừa xếp sau commit, không đụng việc của ca khác.
	cu = list(frappe.db.after_commit._functions)
	with patch.object(bao_cham_cong, "_giam_doc", lambda: {"gd-1185@vi-du.vn"}), patch.object(thong_bao, "gui", lambda *a, **k: gui.append(a)):
		kq = khong_nem("chốt", lambda: _chot(p.name))
		la("chưa commit thì chưa kêu", gui, [])
		for f in [f for f in list(frappe.db.after_commit._functions) if f not in cu and f.__module__ == kiem_ke.__name__]:
			frappe.db.after_commit._functions.remove(f)
			f()
	la("vào sổ theo số đếm", ((kq or {}).get("da_ghi"), _ton(m, kho), frappe.session.user), (1, 120, truoc))
	la("một chuông", [x[:2] for x in gui], [("gd-1185@vi-du.vn", "Đếm lệch 1 món")])
	dung("nêu số lệch: %s" % gui, bool(gui) and "máy 150, đếm 120, lệch -30" in gui[0][2])
	la("chốt xong thấy hai cột", mo(), (0, 150))


@ca("v1284 thật: sổ kho ERPNext, món tồn sổ cao hơn lượng nhận 30 ngày đứng đầu phiếu Đếm hôm nay; chỉ đọc, không đổi tồn")
def _so_vo_ly_len_truoc():
	cty = cong_ty()
	kho = _kho_rieng(cty, "1279")[0]
	dat, vo_ly = [_mon("NVLT-KT1279" + x) for x in "AB"]
	for m, gia in ((dat, 9000), (vo_ly, 10)):
		if not khong_nem("nhập " + m, lambda m=m, gia=gia: _phieu(cty, kho, m, 100, "Material Receipt", gia)):
			return
	with patch.object(kiem_ke, "la_kho_bep_dem", lambda t: t == kho):
		la("tồn khớp lượng nhận: món đắt trước", [d["ma_hang"] for d in kiem_ke.lich_kho(kho, 10)["dong"]], [dat, vo_ly])
		time.sleep(1.2)
		if not khong_nem("sổ bị đẩy cao", lambda: _kiem_ke(cty, kho, vo_ly, 500, 10)):
			return
		la("phiếu kiểm kê không tính là hàng nhận", kiem_ke._da_nhan(kho, [dat, vo_ly], nowdate()), {dat: 100, vo_ly: 100})
		la("tồn 500, nhận 100: lên đầu dù rẻ", [d["ma_hang"] for d in kiem_ke.lich_kho(kho, 10)["dong"]], [vo_ly, dat])
	la("kho không phải kho bếp giữ cách cũ", [d["ma_hang"] for d in kiem_ke.lich_kho(kho, 10)["dong"]], [dat, vo_ly])
	la("tồn giữ nguyên", [_ton(m, kho) for m in (dat, vo_ly)], [100, 500])
