"""Bench v1168: bộ lọc đã lưu và bộ lọc mới của Chat tư vấn khách, chạy THẬT trên Frappe và MariaDB.

Người dùng, bộ lọc, hội thoại, tin đều do ca tạo, tìm bằng tên riêng của ca. Không đọc nội dung bản ghi thật, không gửi ra ngoài."""

import json
from unittest.mock import patch

import frappe
from frappe.utils import add_to_date, now_datetime

from vagabond import bo_loc_luu as B, diem_ban, hop_thu_khach as H, hop_thu_thuan as t
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_chat_rieng_1144 import _nguoi


def _thu(ham):
	try:
		ham()
		return "qua"
	except frappe.PermissionError:
		return "khong quyen"
	except frappe.ValidationError:
		return "bao loi"


@ca("1168 bộ lọc đã lưu: riêng chỉ mình thấy, dùng chung mọi người thấy; chỉ quản lý lưu và sửa bộ chung; lưu trùng tên thì thay; xoá là ẩn")
def _luu():
	nv, nv2, ql = _nguoi("Sales Giả Một", "Sales User"), _nguoi("Sales Giả Hai", "Sales User"), _nguoi("Quản Lý Giả", "Sales Manager")
	man, cu, loc = "/kt1168-" + frappe.generate_hash(length=8), frappe.session.user, {"Kênh": ["kenh=a|b"]}

	def la_ai(u, ham):
		frappe.set_user(u)
		try:
			return ham()
		finally:
			frappe.set_user(cu)

	def luu(u, **k):
		r = la_ai(u, lambda: B.luu(**dict({"man": man, "ten": "Bộ thử", "loc": json.dumps(loc)}, **k)))
		_DA_TAO.append((B.DT, r["name"]))
		return r["name"]

	def thay(u):
		return [(x["ten"], x["chung"], x["sua"]) for x in la_ai(u, lambda: B.ds(man))["ds"]]

	r1, c1 = khong_nem("nhân viên lưu bộ riêng", lambda: luu(nv)), khong_nem("quản lý lưu bộ chung", lambda: luu(ql, ten="Bộ chung", chung=1))
	la("chủ thấy cả hai, chỉ sửa bộ mình", thay(nv), [("Bộ chung", 1, 0), ("Bộ thử", 0, 1)])
	la("người khác chỉ thấy bộ chung", thay(nv2), [("Bộ chung", 1, 0)])
	la("quản lý không thấy bộ riêng của nhân viên", thay(ql), [("Bộ chung", 1, 1)])
	la("nhân viên: lưu chung, sửa chung, xoá chung, sửa của người khác", [
		_thu(lambda: la_ai(nv, lambda: B.luu(man, "X", json.dumps(loc), 1))),
		_thu(lambda: la_ai(nv, lambda: B.luu(man, "X", json.dumps(loc), 0, c1))),
		_thu(lambda: la_ai(nv, lambda: B.an(c1))), _thu(lambda: la_ai(nv2, lambda: B.an(r1)))], ["khong quyen"] * 4)
	la("khách ngoài", _thu(lambda: la_ai("Guest", lambda: B.ds(man))), "khong quyen")
	la("dữ liệu lạ có câu báo", [_thu(lambda: la_ai(nv, lambda: B.luu(man, "X", "{}"))), _thu(lambda: la_ai(nv, lambda: B.luu("x y", "X", json.dumps(loc)))),
		_thu(lambda: la_ai(nv, lambda: B.luu(man, "  ", json.dumps(loc)))), _thu(lambda: la_ai(nv, lambda: B.luu(man + "k", "X", json.dumps(loc), 0, r1)))], ["bao loi"] * 4)
	la("trùng tên thì thay, không thêm dòng", luu(nv, loc=json.dumps({"Kênh": ["kenh=c"]})), r1)
	la("nội dung mới", la_ai(nv, lambda: B.ds(man))["ds"][1]["loc"], {"Kênh": ["kenh=c"]})
	khong_nem("xoá bộ mình", lambda: la_ai(nv, lambda: B.an(r1)))
	la("đã rời danh sách, bản ghi còn", [thay(nv), frappe.db.get_value(B.DT, r1, "an")], [[("Bộ chung", 1, 0)], 1])
	la("chung không có quyền Desk cho Sales", la_ai(nv, lambda: frappe.has_permission(B.DT, "read")), False)


@ca("1168 bản vá gieo bộ lọc dùng chung cho Đơn hàng: chạy thật, chạy lại không sinh thêm, bộ quản lý đã xoá không mọc lại")
def _va():
	from vagabond.patches import v1168_bo_loc_dung_chung as V

	truoc = {x[0] for x in frappe.db.sql("select name from `tab%s`" % B.DT)}
	khong_nem("chạy bản vá", V.execute)
	diem = [d for d in diem_ban.ds() if d.get("bat") and d.get("quay")]
	co = lambda: frappe.db.count(B.DT, {"man": "cc-sdd", "chung": 1})  # noqa: E731
	n = co()
	dung("mỗi điểm ba bộ", n >= 3 * len(diem))
	khong_nem("chạy lại", V.execute)
	la("không sinh thêm", co(), n)
	moi = [x[0] for x in frappe.db.sql("select name from `tab%s`" % B.DT) if x[0] not in truoc]
	_DA_TAO.extend((B.DT, x) for x in moi)
	dau = "KT" + frappe.generate_hash(length=6)
	la("điểm thử", B.gieo_don_hang([(dau, dau)]), 3)
	bo = frappe.get_all(B.DT, filters={"ten": ["like", dau + "%"]}, pluck="name")
	_DA_TAO.extend((B.DT, x) for x in bo)
	frappe.db.set_value(B.DT, bo[0], "an", 1)
	la("đã xoá thì không mọc lại", B.gieo_don_hang([(dau, dau)]), 0)


@ca("1168 Chat trên MariaDB thật: nhiều kênh, loại trừ, có hay chưa có số, nhân viên, số đếm khớp danh sách; Đợi lâu nhất theo tin chưa trả lời")
def _chat():
	ten, sales, gio = "KiemLoc" + frappe.generate_hash(length=8), _nguoi("Sales Giả Ba", "Sales User"), now_datetime()

	def ht(kenh, phut, cho, **k):
		d = frappe.get_doc(dict({"doctype": H.DT_HT, "kenh": kenh, "khoa": "kt1168-" + frappe.generate_hash(length=10), "ten_hien": ten,
			"giai_doan": "Mới hỏi", "tin_cuoi": "Tin giả", "cho_tra_loi": cho, "so_chua_doc": cho, "tin_cuoi_luc": add_to_date(gio, minutes=-phut),
			"khach_nhan_cuoi": add_to_date(gio, minutes=-phut), "han_nhan": add_to_date(gio, days=2)}, **k)).insert(ignore_permissions=True)
		_DA_TAO.append((d.doctype, d.name))
		return d.name

	k = [x for x in t.KENH if x != "zalo_rieng"][:3]
	a = ht(k[0], 1, 1, sdt="0900001168")
	b = ht(k[1], 5, 1, sales=sales)
	c = ht(k[2], 9, 0)
	d = ht(k[0], 60, 1, han_nhan=add_to_date(gio, hours=-1))
	# a nhắn lần đầu cách đây 40 phút, chưa ai trả lời: đợi lâu hơn b dù tin cuối mới hơn.
	for p in (40, 1):
		m = frappe.get_doc({"doctype": H.DT_TIN, "hoi_thoai": a, "chieu": "Vào", "kenh": k[0], "loai": "Chữ", "noi_dung": "Tin giả",
			"luc": add_to_date(gio, minutes=-p), "ma_tin": "kt1168-" + frappe.generate_hash(length=10)}).insert(ignore_permissions=True)
		_DA_TAO.append((m.doctype, m.name))

	def xem(**kw):
		r = khong_nem("danh sách %s" % kw, lambda: H.danh_sach(so_ngay=0, tim=ten, **kw)) or {"ds": []}
		return [x["name"] for x in r["ds"]], r

	la("mặc định tin mới nhất", xem()[0], [a, b, c, d])
	la("đợi lâu nhất; hết giờ nhắn không đứng đầu", xem(xep="doi")[0], [a, b, c, d])
	la("ghép với chip Chưa trả lời", xem(xep="doi", tt="chua_tra_loi")[0], [a, b])
	frappe.db.sql("update `tab%s` set luc = %%s where hoi_thoai = %%s" % H.DT_TIN, (add_to_date(gio, minutes=-2), a))
	la("a mới đợi 2 phút: b lên đầu", xem(xep="doi")[0][:2], [b, a])
	la("hai kênh", xem(kenh="%s|%s" % (k[1], k[2]))[0], [b, c])
	la("trừ một kênh", xem(kenh="!" + k[0])[0], [b, c])
	la("kênh lạ bị bỏ", xem(kenh="la")[0], [a, b, c, d])
	la("có số, chưa có số", [xem(sdt="co")[0], xem(sdt="khong")[0]], [[a], [b, c, d]])
	la("một người, chưa có người, trừ người đó", [xem(sales=sales)[0], xem(sales=t.CHUA_CO_NGUOI)[0], xem(sales="!" + sales)[0]], [[b], [a, c, d], [a, c, d]])
	r = xem()[1]
	la("số đếm", [r["dem_sdt"], r["dem_sales"].get(""), r["dem_sales"].get(sales), r["dem_sales"].get(t.CHUA_CO_NGUOI)], [{"": 4, "co": 1, "khong": 3}, 4, 1, 3])
	la("tên nhân viên trên chip", [x["ten"] for x in r["sales_ds"]], ["Sales Giả Ba", "Chưa có người"])


def _du_cot(ham):
	"""Site bench cài mới thiếu vài ô chỉ có trên site thật (chặng của công thức, mã iPOS của nhà cung cấp).
	Bỏ đúng ô thiếu khỏi câu đọc; hai màn này lọc sau khi đọc nên phần chọn nhiều vẫn chạy thật."""
	that = frappe.get_all

	def doc(dt, *a, **k):
		if dt in ("BOM", "Supplier") and k.get("fields"):
			k["fields"] = [o for o in k["fields"] if frappe.db.has_column(dt, o)]
		return that(dt, *a, **k)

	with patch.object(frappe, "get_all", doc):
		return ham()


def _dung(dt, **k):
	"""Bản ghi giả ghi thẳng bảng: chỉ kiểm phép lọc, không chạy luồng duyệt của phân hệ."""
	d = frappe.get_doc(dict(k, doctype=dt))
	d.name = "KT1168-" + frappe.generate_hash(length=10)
	d.db_insert()
	_DA_TAO.append((dt, d.name))
	return d.name


@ca("1168 máy chủ trên MariaDB thật: chọn nhiều, loại trừ ở Kế hoạch marketing, Brief, Giảm giá, Đề xuất món, Câu mẫu; dòng thiếu hạn, thiếu nhóm không rơi mất khi loại trừ")
def _nhieu_man():
	from vagabond import brief_thiet_ke as BR, de_xuat_mon as DX, giam_gia_app as GG, ke_hoach_marketing as KH, tro_ly_hoc as TL

	tim, ngay = "KiemNhieu" + frappe.generate_hash(length=8), now_datetime().date()
	mai, qua = add_to_date(ngay, days=3), add_to_date(ngay, days=-3)

	def xem(ham, o="ds", **k):
		r = khong_nem("%s %s" % (ham.__module__, k), lambda: ham(tim=tim, **k)) or {o: []}
		return sorted(x["name"] for x in r[o])

	a, b, c = (_dung(KH.DT, ten=tim, trang_thai=tt, mau=m, ngay=mai, nguoi_lap="Administrator") for tt, m in
		((KH.TT_CHAY, list(KH.MAU)[0]), (KH.TT_XONG, list(KH.MAU)[1]), (KH.TT_HUY, None)))
	la("kế hoạch: hai trạng thái, trừ một, trừ nhóm Đang mở, trừ mẫu", [
		xem(KH.danh_sach, trang_thai="%s|%s" % (KH.TT_XONG, KH.TT_HUY)), xem(KH.danh_sach, trang_thai="!" + KH.TT_HUY),
		xem(KH.danh_sach, trang_thai="!mo"), xem(KH.danh_sach, mau="!" + list(KH.MAU)[0]), xem(KH.danh_sach, trang_thai="la")],
		[sorted([b, c]), sorted([a, b]), sorted([b, c]), sorted([b, c]), sorted([a, b, c])])

	a, b, c = (_dung(BR.DT, ten=tim, trang_thai=tt, loai=BR.LOAI[0], han=han, nguoi_lam="Administrator") for tt, han in
		((BR.TT_LAM, qua), (BR.TT_LAM, None), (BR.TT_XONG, mai)))
	la("brief: Trễ hạn, trừ Trễ hạn giữ brief chưa có hạn, trễ hoặc đã duyệt", [
		xem(BR.danh_sach, trang_thai="qua_han"), xem(BR.danh_sach, trang_thai="!qua_han"), xem(BR.danh_sach, trang_thai="qua_han|" + BR.TT_XONG),
		xem(BR.danh_sach, loai="!" + BR.LOAI[0])], [[a], sorted([b, c]), sorted([a, c]), []])

	a, b = (_dung(GG.DT, ten_mon=tim, kenh="GrabFood", trang_thai=tt, tu_ngay=qua, den_ngay=mai, muc=10) for tt in (GG.T.TT_CHO, GG.T.TT_DA))
	la("giảm giá: trừ, chọn hai", [xem(GG.danh_sach, trang_thai="!" + GG.T.TT_CHO), xem(GG.danh_sach, trang_thai="%s|%s" % (GG.T.TT_CHO, GG.T.TT_DA))],
		[[b], sorted([a, b])])

	a, b = (_dung(DX.DT, ten_mon=tim, trang_thai=tt, nguoi_de_xuat="Administrator", ngay_gui=now_datetime()) for tt in (DX.TT_CHO, DX.TT_HUY))
	la("đề xuất món: trừ trạng thái, trừ một nhóm giữ phiếu chưa chọn nhóm", [
		xem(DX.danh_sach, trang_thai="!" + DX.TT_HUY), xem(DX.danh_sach, nhom="!Nhóm giả")], [[a], sorted([a, b])])

	from vagabond import de_nghi_chi as DNC

	a, b = (_dung(DNC.DT, ten_khoan_chi=tim, trang_thai=tt, nguoi_tao="Administrator") for tt in (DNC.TT_CHO_DUYET, DNC.TT_DA_CHI))
	het = "|".join(k for k, _t, nhom in DNC.CHIP_TRANG_THAI if nhom)
	la("đề nghị chi: trừ một chip, chọn hai chip, loại trừ hết mọi trạng thái thì không phiếu nào", [
		xem(DNC.ds_man, chip=x) for x in ("!cho_duyet", "cho_duyet|da_chi", "!" + het, "tat_ca")], [[b], sorted([a, b]), [], sorted([a, b])])

	a, b, c = (_dung(TL.DT, cau=tim, trang_thai=tt, chu_de=cd) for tt, cd in (("Chờ duyệt", "gia"), ("Đã duyệt", None), ("Bỏ", "giao")))
	la("câu mẫu: hai trạng thái, trừ chủ đề giữ câu chưa có chủ đề", [
		xem(TL.ds_cau_mau, trang_thai="Chờ duyệt|Bỏ"), xem(TL.ds_cau_mau, trang_thai="!Bỏ", chu_de="!gia")], [sorted([a, c]), [b]])


@ca("1168 máy chủ trên MariaDB thật: mọi danh sách còn lại chạy được với chọn nhiều và loại trừ, chữ lạ không chen được vào câu SQL")
def _chay_duoc():
	"""Ô tìm là chuỗi không bản ghi nào có, nên không đọc nội dung bản ghi thật."""
	from vagabond import bao_gia, cong_no, cong_thuc, crm, danh_gia_google, de_xuat_cong_thuc, doi_soat_vendor, don_huy, ky_hieu_bep, ncc, nop_quy, tang_qua, zalo_kich_ban

	la_ = "khongcogica" + frappe.generate_hash(length=8)
	for gt in ("%s|%s", "!%s|%s", "!%s"):
		def loc(*ds):
			return gt % ds[:gt.count("%s")]
		for ten, ham in (
			("Sổ đồng ý", lambda: crm.so_dong_y(kenh=loc(*crm.KENH[:2]), trang_thai=loc("Đồng ý", "Từ chối"), noi_ghi=loc(*crm.NOI_GHI[:2]), tim=la_)),
			("Tin Zalo", lambda: zalo_kich_ban.ds_tin(la_, loc(*zalo_kich_ban.TT_TIN[:2]), tim=la_)),
			("Đánh giá Google", lambda: danh_gia_google.danh_sach(loc(*danh_gia_google.T.TRANG_THAI[:2]), loc("5", "4"), loc("A", "B"), tim=la_)),
			("Đối soát nhà cung cấp", lambda: doi_soat_vendor.ds("Tiền bán", loc("Cần xử lý", "Chưa nối đủ"), loc("A", "B"), la_, duong=loc("thu", "cu"))),
			("Đề xuất công thức", lambda: de_xuat_cong_thuc.danh_sach(loc("Nháp", "Đã huỷ"), la_)),
			("Ký hiệu viết tắt", lambda: ky_hieu_bep.danh_sach(loc("Bếp thêm", "tat"), la_)),
			("Tiền đã về", lambda: cong_no.ds_tien_da_ve(loc(*list(dict(cong_no.NGUON_VE))[:2]), "7_ngay", tim=la_)),
			("Đơn huỷ", lambda: don_huy.ds(loc("Nháp", "Đã huỷ"), la_)),
			("Phiếu hoàn tiền", lambda: don_huy.ds_phieu(loc("D1", "D3"), loc("A", "B"), loc("Nháp", "Đã huỷ"), la_)),
			("Báo giá", lambda: bao_gia.danh_sach(loc("Nháp", "Đã huỷ"), tim=la_)),
			("Công thức", lambda: _du_cot(lambda: cong_thuc.danh_sach(trang_thai=loc("Nháp", "Đang dùng"), tim=la_, huong_dan=loc("lech", "chua")))),
			("Nhà cung cấp", lambda: _du_cot(lambda: ncc.danh_sach(la_, loc("A", "B")))),
			("Nộp quỹ", lambda: nop_quy.danh_sach(loc("Nháp", "Đã huỷ"), tim=la_)),
			("Khách có hạng", lambda: tang_qua.khach_co_hang(la_, loc("A", "B"))),
		):
			khong_nem("%s %s" % (ten, gt), ham)
	khong_nem("dấu nháy trong chuỗi lọc", lambda: crm.so_dong_y(kenh="!x' or '1'='1", noi_ghi="a\"|b'", tim=la_))
	kh = frappe.get_doc({"doctype": "Customer", "customer_name": "Khách Giả " + la_, "customer_type": "Individual"})
	kh.insert(ignore_permissions=True)
	_DA_TAO.append(("Customer", kh.name))
	la("khách chưa có hạng không lọt vào danh sách khách có hạng khi loại trừ", [x.get("ma") for x in (tang_qua.khach_co_hang(la_, "!Vàng").get("ds") or [])], [])
