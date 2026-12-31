"""v822 bench: sổ chi phí AI trên doctype thật và quyền của màn Hôm nay của giám đốc, với vai thật.

Tầng khung đã kiểm phép tính tiền, trần và dựng thẻ. Tầng này hỏi điều tầng khung không trả lời được:
doctype Vagabond Chi Phi AI có thật, việc nền nhận đúng tham số ghi() xếp hàng, cột usd cộng bằng SQL
thật, người không chặn được ghi tay, và vai thật của Frappe bị từ chối đúng chỗ.

Dữ liệu giả, riêng của ca: các dòng chi phí đặt ngày 2099-01-02 (không bản ghi thật nào có ngày này),
commit bị chặn trong ca; không gọi tong_hop dưới vai giám đốc vì hàm đó đọc số thật của site; không
ghi Vagabond Settings thật."""
from unittest.mock import patch

import frappe

from vagabond import chi_phi_ai as C
from vagabond import hom_nay_gd as G
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la

NGAY = "2099-01-02"


def _nguoi(email, vai):
	if not frappe.db.exists("User", email):
		u = frappe.get_doc({"doctype": "User", "email": email, "first_name": "Kiểm thử 822",
			"send_welcome_email": 0, "user_type": "System User", "roles": [{"role": r} for r in vai if frappe.db.exists("Role", r)]})
		u.flags.ignore_permissions = True
		u.insert(ignore_permissions=True)
		nen._DA_TAO.append(("User", u.name))
	return email


def _ghi_qua_hang_doi(viec, mo_hinh, usage):
	"""Đi đúng đường thật: ghi() xếp hàng, ca bắt tham số rồi chạy việc nền bằng chính các tham số đó."""
	xep, cong = [], []
	# Bộ đếm tức thời dùng khoá của HÔM NAY: chặn để ca không cộng tiền giả vào bộ đếm thật của site.
	with patch.object(frappe, "enqueue", lambda ham, **k: xep.append((ham, k))), \
			patch.object(C, "cong_nhanh", lambda usd, ngay=None: cong.append(usd)):
		C.ghi(viec, mo_hinh, usage)
	la("xếp đúng một việc nền", [x[0] for x in xep], ["vagabond.chi_phi_ai.ghi_dong"])
	la("cộng bộ đếm tức thời đúng một lần", len(cong), 1)
	k = dict(xep[0][1])
	for bo in ("queue", "enqueue_after_commit"):
		k.pop(bo, None)
	k["luc"] = NGAY + " 10:00:00"
	with patch.object(frappe.db, "commit", lambda *a, **kw: None):
		ten = C.ghi_dong(**k)
	nen._DA_TAO.append((C.DT, ten))
	return ten


@ca("v822 sổ chi phí AI: việc nền ghi dòng thật, tổng ngày cộng bằng SQL, mô hình chưa có giá để trống tiền")
def _so():
	a = _ghi_qua_hang_doi("soan_bai", "claude-sonnet-5-5", {"input_tokens": 1000000, "output_tokens": 100000})
	b = _ghi_qua_hang_doi("tra_loi_khach", "claude-haiku-5-5", {"input_tokens": 2000000, "output_tokens": 0})
	c = _ghi_qua_hang_doi("bo_de", "muse-ember-1.1", {"input_tokens": 10, "output_tokens": 10})
	r = frappe.db.get_value(C.DT, a, ["viec", "mo_hinh", "token_vao", "token_ra", "usd", "ngay"], as_dict=True)
	la("dòng soạn bài", (r.viec, r.mo_hinh, r.token_vao, r.token_ra, round(r.usd, 6), str(r.ngay)),
		("soan_bai", "claude-sonnet-5-5", 1000000, 100000, 3.0, NGAY))
	la("trả lời khách", round(frappe.db.get_value(C.DT, b, "usd"), 6), 0.2)
	# Frappe lưu ô Float trống thành 0 (bench 15/12 bắt): lượt chưa có giá phân biệt bằng ô Có giá.
	la("chưa có giá: USD 0 và Có giá bỏ trống", (frappe.db.get_value(C.DT, c, "usd"), frappe.db.get_value(C.DT, c, "co_gia")), (0, 0))
	la("có giá thì đánh dấu", frappe.db.get_value(C.DT, a, "co_gia"), 1)
	la("tổng ngày (dòng trống tiền không cộng)", round(C.da_chi(NGAY), 6), 3.2)
	la("đọc dòng của ngày, lượt chưa giá trả None cho tóm tắt", sorted((x["viec"], x["usd"] is None) for x in C.dong_ngay(NGAY)),
		[("bo_de", True), ("soan_bai", False), ("tra_loi_khach", False)])
	la("tóm tắt đếm lượt chưa giá", C.T.tom_tat(C.dong_ngay(NGAY), None)["chua_gia"], 1)


@ca("v822 Codex #789: bộ đếm tức thời trên Redis thật cộng số thực, giữ có hạn, lần kiểm sau đọc được trước khi việc nền ghi bảng")
def _dem_redis():
	c = frappe.cache()
	k = c.make_key(C._khoa_dem(NGAY))
	c.delete(k)
	try:
		la("chưa có khoá", C.dem_nhanh(NGAY), 0.0)
		# Bảng không có dòng ngày 2099-01-02 nên lượt dựng lại khoá đặt 0 rồi cộng (set nx, ex trên Redis thật).
		C.cong_nhanh(0.75, NGAY)
		C.cong_nhanh(0.5, NGAY)
		la("cộng số thực", round(C.dem_nhanh(NGAY), 6), 1.25)
		dung("khoá có hạn tối đa 2 ngày", 0 < c.ttl(k) <= C.GIAY_GIU_DEM)
		la("bảng chưa có dòng ngày này nhưng số dùng để chặn đã tăng", round(C.da_chi_tam(NGAY), 6), 1.25)
	finally:
		c.delete(k)


@ca("v822 Codex #789: cổng quyền trỏ đúng tên thật trong các mô-đun đếm trang chủ")
def _cong_that():
	from vagabond import co_hoi, dat_ban, hop_thu_khach, tuyen_dung
	for mod, ten in ((hop_thu_khach, "_co"), (hop_thu_khach, "VAI_XEM"), (hop_thu_khach, "cd"), (dat_ban, "QUYEN_DAT_BAN"),
			(tuyen_dung, "co_quyen"), (co_hoi, "_co"), (co_hoi, "XEM")):
		dung("%s.%s có thật" % (mod.__name__, ten), hasattr(mod, ten))
	la("Administrator qua cổng đặt bàn", G._cong_dat_ban(dat_ban), True)
	# Không đọc Cài đặt hộp thư thật của site (Codex #789 vòng 2): cấu hình riêng của ca, cả bật lẫn tắt.
	for bat, mong in ((1, True), (0, False)):
		with patch.object(hop_thu_khach, "cd", lambda bat=bat: frappe._dict(bat=bat)):
			la("cổng chat khi Chat tư vấn %s" % ("bật" if bat else "tắt"), G._cong_chat(hop_thu_khach), mong)


@ca("v822 không ghi tay dòng chi phí AI, kể cả quản trị")
def _ghi_tay():
	d = frappe.get_doc({"doctype": C.DT, "luc": NGAY + " 09:00:00", "ngay": NGAY, "viec": "khac", "mo_hinh": "x", "usd": 1})
	try:
		d.insert(ignore_permissions=True)
		nen._DA_TAO.append((C.DT, d.name))
		dung("phải bị chặn", False)
	except frappe.PermissionError:
		dung("bị chặn", True)


@ca("v822 quyền với vai thật: Sales không mở màn, không xem chi phí; chỉ System Manager thì không đặt trần")
def _quyen():
	cu = frappe.session.user
	sales = _nguoi("kiem-822-sales@example.test", ["Sales User"])
	sm = _nguoi("kiem-822-sm@example.test", ["System Manager"])
	ghi = []
	try:
		frappe.set_user(sales)
		for nhan, ham in (("màn tổng hợp", G.tong_hop), ("chi phí hôm nay", C.hom_nay)):
			try:
				ham()
				dung("Sales bị từ chối " + nhan, False)
			except frappe.PermissionError:
				dung("Sales bị từ chối " + nhan, True)
		frappe.set_user(sm)
		with patch.object(frappe.db, "set_single_value", lambda *a, **k: ghi.append(a)):
			try:
				C.luu_tran(1, 5)
				dung("System Manager bị từ chối đặt trần", False)
			except frappe.PermissionError:
				dung("System Manager bị từ chối đặt trần", True)
	finally:
		frappe.set_user(cu)
	la("không ghi Cài đặt", ghi, [])


@ca("v1310 thật: hồ sơ thanh toán và phiếu nộp quỹ trên doctype thật ghi đúng bên đang chờ; hồ sơ chờ giám đốc rà bằng ra_app thật thì có đề xuất")
def _ben_cho_that():
	from vagabond import hom_nay_gd_thuan as T
	from vagabond import ho_so_tt as hs
	from vagabond import nop_quy as nq
	from vagabond import ra_app
	from vagabond import viec_can_lam as vcl

	tag, cu = "KT1306-" + frappe.generate_hash(length=8), frappe.session.user
	gd = _nguoi("kiem-1306-gd@example.test", ["AP Giám đốc"])

	def tao(dt, ten, **o):
		frappe.get_doc(dict(doctype=dt, name="%s-%s" % (tag, ten), **o)).db_insert()
		nen._DA_TAO.append((dt, "%s-%s" % (tag, ten)))

	for ten, tt, nguoi in (("NHAP", hs.TT_NHAP, "Administrator"), ("NHAPGD", hs.TT_NHAP, gd), ("FIN", hs.TT_CHO_FIN, ""), ("GD", hs.TT_CHO_GD, ""), ("CHI", hs.TT_DA_DUYET, "")):
		tao("Vagabond Ho So TT", ten, loai="NCC", ngay=NGAY, trang_thai=tt, nguoi_tao=nguoi, ten_ncc="Nhà cung cấp thử", tong_tien=1000, con_lai=1000)
	for ten, nguoi in (("QGD", gd), ("QKHAC", "Administrator"), ("QTRONG", None)):
		tao("Vagabond Nop Quy", ten, ngay=NGAY, trang_thai=nq.TT_CHO_KY, nguoi_nhan_du_kien=nguoi, tong_thuc_nhan=1000)
	try:
		frappe.set_user(gd)
		vai = vcl.vai_cua(gd)
		# Codex #1363: khoá nguồn đọc vào bản ghi của ca TRƯỚC khi truy vấn, không đọc hồ sơ thật rồi mới lọc.
		cua_ca, that, khoa = [t for _d, t in nen._DA_TAO if str(t).startswith(tag)], frappe.get_all, []

		def chi_cua_ca(dt, *a, **k):
			if dt in ("Vagabond Ho So TT", "Vagabond Nop Quy"):
				khoa.append(dt)
				k["filters"] = dict(k.get("filters") or {}, name=["in", cua_ca])
			return that(dt, *a, **k)

		with patch.object(frappe, "get_all", chi_cua_ca), patch.object(vcl, "_viec_tra_truoc", lambda vai: []):
			dong = vcl._viec_ho_so_tt(vai) + vcl._viec_nop_quy(vai)
		la("đã khoá nguồn đọc cả hai bảng", khoa, ["Vagabond Ho So TT", "Vagabond Nop Quy"])
		la("từng dòng chờ ai", {x["ma"][len(tag) + 1:]: x["ben_cho"] for x in dong}, {"NHAP": "Thu mua", "NHAPGD": "", "FIN": "Kế toán", "GD": "", "CHI": "Kế toán",
			"QGD": "", "QKHAC": "Người nhận tiền", "QTRONG": "Kế toán"})
		# Phép rà trên sao kê thật do ca v976 giữ; ở đây không đọc sao kê.
		with patch.object(ra_app, "_sepay", lambda *a: {}), patch.object(ra_app, "_goi_y", lambda *a: []):
			r = ra_app.mot(tag + "-GD")["row"]
		c = T.cho_anh(dong, [r], {})
		la("khối chỉ còn ba việc của giám đốc", (sorted(x["ma"][len(tag) + 1:] for x in c["ds"]), c["khac"]), (["GD", "NHAPGD", "QGD"], 5))
		dung("việc nào cũng có đề xuất", all(x["de_xuat"] for x in c["ds"]))
		dung("hồ sơ chờ giám đốc mang kết quả rà", [x["muc"] for x in c["ds"] if x["ma"] == tag + "-GD"] == [r["muc"]])
	finally:
		frappe.set_user(cu)
