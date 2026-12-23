# -*- coding: utf-8 -*-
"""v839: Việc cần làm của một người mới chỉ tới đúng người đề xuất onboard (Thu mua báo 16/12/2026).

Thu mua mở màn Việc cần làm thấy "Người mới chưa gửi hồ sơ" của một bạn Sales: dòng này
trước đây tới MỌI quản lý có quyền tuyển dụng (vai Thu mua, Kho, Bếp, Kế toán...). Từ v839
dòng nhắc người mới và dòng "Onboard bị trả lại" chỉ tới người đã đề xuất phiếu onboard đó;
phiếu không ghi người đề xuất thì tới người duyệt onboard (Kế toán, giám đốc), không tới
Phòng Nhân sự (anh Việt chốt 16/12/2026 bỏ hẳn Phòng Nhân sự).

Hồ sơ của chính người xem còn thiếu thì thẻ ghi "Hồ sơ của bạn còn thiếu", câu phụ không lặp
tên phần ("tài khoản nhận lương: tài khoản nhận lương").

Dữ liệu trong ca là dữ liệu giả.
"""

from types import SimpleNamespace as NS
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import onboard as ob
from vagabond import ho_so_nhan_su as hs

QL_SALES = "ql.sales@example.com"
THU_MUA = "thu.mua@example.com"
KE_TOAN = "ke.toan@example.com"
VAI_THU_MUA = {"Purchase Manager", "Thu mua", "AP Officer"}
VAI_QL_SALES = {"VGB - Quản lý cửa hàng", "Sales Manager"}
VAI_KE_TOAN = {"Accounts Manager"}


class _R(dict):
	__getattr__ = dict.get


def _vtd():
	"""viec_tu_dong giả chỉ có dong_viec (bản thật nạp kenh_zalo, cần frappe.utils đầy đủ)."""
	import sys
	import types
	import vagabond
	m = types.ModuleType("vagabond.viec_tu_dong")
	m.dong_viec = lambda loai, ma, nhom, phu, ngay, qh: {"loai": loai, "ma": ma, "nhom": nhom, "phu": phu,
		"ngay": str(ngay or ""), "tt": "qua_han" if qh else "cho_lam"}
	return patch.dict(sys.modules, {"vagabond.viec_tu_dong": m}), patch.object(vagabond, "viec_tu_dong", m, create=True)


def _khop(r, loc):
	for k, v in (loc or {}).items():
		if isinstance(v, list) and v and v[0] == "in":
			if r.get(k) not in v[1]:
				return False
		elif r.get(k) != v:
			return False
	return True


def _frappe_gia(ho_so, phieu_ob):
	def get_all(dt, filters=None, fields=None, **k):
		ds = ho_so if dt == hs.DT else phieu_ob if dt == ob.DT else []
		return [_R(r) for r in ds if _khop(r, filters)]
	return NS(get_all=get_all, session=NS(user=THU_MUA), get_doc=lambda *a, **k: None)


# Ba người mới (dữ liệu giả): HS-1 do quản lý Sales đề xuất; HS-2 phiếu onboard không ghi người
# đề xuất (phiếu cũ); HS-3 của chính Thu mua đã duyệt.
HO_SO = [
	{"name": "HS-1", "ho_ten": "Người Mới Một", "ten_bo_phan": "Sales", "ngay_bat_dau": "2026-12-10",
		"trang_thai": hs.CHUA_GUI, "nguoi_dung": "moi1@example.com", "onboard": "OB-1", "nguon": ""},
	{"name": "HS-2", "ho_ten": "Người Mới Hai", "ten_bo_phan": "Bếp", "ngay_bat_dau": "2026-12-10",
		"trang_thai": hs.CHUA_GUI, "nguoi_dung": "moi2@example.com", "onboard": "OB-2", "nguon": ""},
]
PHIEU_OB = [
	{"name": "OB-1", "nguoi_de_xuat": QL_SALES, "trang_thai": ob.TRA_LAI, "da_an_danh": 0, "ho_ten": "Người Mới Một"},
	{"name": "OB-2", "nguoi_de_xuat": "", "trang_thai": ob.TRA_LAI, "da_an_danh": 0, "ho_ten": "Người Mới Hai"},
]


def _hs_viec(nguoi, vai, co_tuyen_dung=True):
	fr = _frappe_gia(HO_SO, PHIEU_OB)
	cd = {"nhac_truoc_ngay": 3, "nhac_het_han_ngay": 0}
	a, b = _vtd()
	# v943: dòng nhân viên quá hạn có ca riêng (thu_ho_so_30_ngay_943, bench).
	from vagabond import ho_so_qua_han
	with a, b, patch.object(ho_so_qua_han, "danh_sach", lambda *x: []), patch.object(hs, "frappe", fr), patch.object(hs, "_cd", lambda: cd), \
			patch.object(hs, "_hom_nay", lambda: hs._ngay("2026-12-16")), \
			patch.object(hs, "_co_tuyen_dung", lambda: co_tuyen_dung), patch.object(hs, "_co_tk_pns", lambda: False):
		return [(d["ma"], d["nhom"]) for d in hs.viec(nguoi, vai, chi_ma=["HS-1", "HS-2"])]


def _ob_viec(nguoi, vai, co_tuyen_dung=True):
	fr = _frappe_gia([], PHIEU_OB)
	a, b = _vtd()
	with a, b, patch.object(ob, "frappe", fr), patch.object(ob, "pns_lam_tren_app", lambda: False), \
			patch.object(ob, "_co_tuyen_dung", lambda: co_tuyen_dung):
		return sorted(d["ma"] for d in ob.viec(vai, chi_ma=["OB-1", "OB-2"], nguoi=nguoi) if d["tt"] == "tra_lai")


@ca("v839 người nhận việc của một phiếu onboard: đúng người đề xuất; phiếu không ghi người đề xuất thì người duyệt onboard (THUẦN)")
def _nhan_viec():
	f = ob.nhan_viec_cua_phieu
	dung("người đề xuất nhận", f(QL_SALES, QL_SALES, VAI_QL_SALES))
	dung("Thu mua không nhận phiếu của Sales", not f(QL_SALES, THU_MUA, VAI_THU_MUA))
	dung("Kế toán không nhận phiếu đã có người đề xuất", not f(QL_SALES, KE_TOAN, VAI_KE_TOAN))
	dung("phiếu không người đề xuất: Kế toán nhận", f("", KE_TOAN, VAI_KE_TOAN))
	dung("phiếu không người đề xuất: Thu mua không nhận", not f(None, THU_MUA, VAI_THU_MUA))
	dung("phiếu không người đề xuất: Phòng Nhân sự không nhận", not f("", "pns@example.com", {ob.VAI_PNS}))


@ca("v839 Người mới chưa gửi hồ sơ: Thu mua không còn thấy người mới của Sales; người đề xuất thấy; phiếu cũ không người đề xuất tới Kế toán")
def _nguoi_moi():
	la("Thu mua (quyền tuyển dụng) không thấy", _hs_viec(THU_MUA, VAI_THU_MUA), [])
	la("quản lý Sales đề xuất thấy đúng người của mình", _hs_viec(QL_SALES, VAI_QL_SALES), [("HS-1", "Người mới chưa gửi hồ sơ")])
	la("Kế toán thấy phiếu không người đề xuất", _hs_viec(KE_TOAN, VAI_KE_TOAN), [("HS-2", "Người mới chưa gửi hồ sơ")])


@ca("v839 Onboard bị trả lại chỉ tới người đề xuất phiếu, không tới mọi quản lý tuyển dụng")
def _ob_tra_lai():
	la("Thu mua không thấy", _ob_viec(THU_MUA, VAI_THU_MUA), [])
	la("quản lý Sales thấy phiếu mình đề xuất", _ob_viec(QL_SALES, VAI_QL_SALES), ["OB-1"])
	la("Kế toán thấy phiếu không người đề xuất", _ob_viec(KE_TOAN, VAI_KE_TOAN), ["OB-2"])


@ca("v839 câu phụ Hồ sơ của bạn còn thiếu: không lặp tên phần, tối đa 3 mục rồi 'và N mục khác' (THUẦN)")
def _cau_thieu():
	la("không lặp", hs.cau_con_thieu(["Tài khoản nhận lương: tài khoản nhận lương",
		"Học vấn và giấy tờ: trình độ và bằng tốt nghiệp thpt"]),
		"Còn thiếu: Tài khoản nhận lương; Học vấn và giấy tờ (trình độ và bằng tốt nghiệp thpt)")
	la("mục không có tên phần giữ nguyên", hs.cau_con_thieu(["Đồng ý cho dùng thông tin hồ sơ"]),
		"Còn thiếu: Đồng ý cho dùng thông tin hồ sơ")
	la("quá 3 mục", hs.cau_con_thieu(["A: a1", "B: b", "C: c1", "D: d1", "E: e1"]),
		"Còn thiếu: A (a1); B; C (c1) và 2 mục khác")
	la("rỗng", hs.cau_con_thieu([]), "")
	la("mục trùng chỉ ghi một lần", hs.cau_con_thieu(["A: a1", "A: a1", "B: b"]), "Còn thiếu: A (a1); B")


# ------------------------------------------------------------------ thư hoá đơn nhà cung cấp

from datetime import date, timedelta  # noqa: E402

from vagabond import hoa_don_thu as hdt  # noqa: E402

HOM_NAY = date(2026, 12, 16)


def _ngay(n):
	return HOM_NAY - timedelta(days=n)


@ca("v839 thẻ thư hoá đơn ghi tên nhà cung cấp và số hoá đơn đọc từ tiêu đề thư, không bao giờ hiện mã dòng (THUẦN)")
def _tieu_de():
	la("kiểu gửi hoá đơn", hdt.tach_tieu_de("CÔNG TY TNHH MẪU AN GỬI HÓA ĐƠN ĐIỆN TỬ SỐ 00001234 CHO CÔNG TY TNHH NGƯỜI MUA"),
		("CÔNG TY TNHH MẪU AN", "00001234"))
	la("kiểu hệ thống: NCC thông báo phát hành", hdt.tach_tieu_de(
		"MAUHD E-INVOICE: CÔNG TY TNHH MẪU BÌNH THÔNG BÁO PHÁT HÀNH HÓA ĐƠN ĐIỆN TỬ SỐ 555001 (NOTIFICATION ON ISSUING E-INVOICES NO. 555001)"),
		("CÔNG TY TNHH MẪU BÌNH", "555001"))
	la("chữ thường, hoá đơn không chữ điện tử", hdt.tach_tieu_de("Cửa hàng Mẫu gửi hoá đơn số 77 cho quý khách"), ("Cửa hàng Mẫu", "77"))
	la("tiêu đề lạ", hdt.tach_tieu_de("Thông tin đơn hàng tuần này"), ("", ""))
	la("ưu tiên tên, số từ XML", hdt.tieu_dong("Công ty Mẫu XML", "42", "X GỬI HÓA ĐƠN ĐIỆN TỬ SỐ 9 CHO Y"), "Công ty Mẫu XML · HĐ 42")
	la("chỉ đường dẫn: đọc từ tiêu đề", hdt.tieu_dong("", "", "CÔNG TY MẪU C GỬI HÓA ĐƠN ĐIỆN TỬ SỐ 0099 CHO Y"), "CÔNG TY MẪU C · HĐ 0099")
	la("không đọc được: dùng tiêu đề", hdt.tieu_dong("", "", "Thông tin đơn hàng tuần này"), "Thông tin đơn hàng tuần này")
	la("thư không tiêu đề", hdt.tieu_dong("", None, ""), "Thư hoá đơn không tiêu đề")


@ca("v839 cửa sổ việc thư hoá đơn: chỉ đường dẫn, chỉ PDF trong 14 ngày; chờ khớp từ ngày 4 tới ngày 30; đã xử lý tay không còn là việc (THUẦN)")
def _cua_so():
	f = hdt.con_la_viec
	la("đường dẫn: 0, 14 có; 15 không", [f(hdt.TT_LINK, _ngay(n), HOM_NAY) for n in (0, 14, 15)], [True, True, False])
	la("chỉ PDF như đường dẫn", [f(hdt.TT_LOI, _ngay(n), HOM_NAY) for n in (14, 15)], [True, False])
	la("chờ khớp: 3 không, 4 có, 30 có, 31 không", [f(hdt.TT_CHO, _ngay(n), HOM_NAY) for n in (3, 4, 30, 31)], [False, True, True, False])
	la("thiếu tệp như chờ khớp", [f(hdt.TT_THIEU, _ngay(n), HOM_NAY) for n in (3, 4)], [False, True])
	dung("đã xử lý tay không còn việc", not f(hdt.TT_DONG, _ngay(1), HOM_NAY))
	dung("đã đính không còn việc", not f(hdt.TT_DINH, _ngay(1), HOM_NAY))
	dung("thư cũ tháng 8 không còn việc", not f(hdt.TT_LINK, date(2026, 8, 13), HOM_NAY))
	dung("không ngày thì không việc", not f(hdt.TT_LINK, None, HOM_NAY))


def _fr_thu(dong_thu, vai=("Purchase Manager",)):
	goi = {}

	def get_all(dt, filters=None, fields=None, order_by=None, limit_page_length=None, **k):
		goi.update(filters=filters, order_by=order_by, limit=limit_page_length)
		tu = str((filters or {}).get("creation", [None, "0000"])[1])
		tt = (filters or {}).get("trang_thai", ["in", []])[1]
		ds = [_R(r) for r in dong_thu if str(r["creation"]) >= tu and r["trang_thai"] in tt]
		ds.sort(key=lambda r: str(r["creation"]), reverse=(order_by or "").endswith("desc"))
		return ds[:limit_page_length] if limit_page_length else ds

	ut = NS(getdate=lambda v=None: date.fromisoformat(str(v)[:10]) if v else HOM_NAY, nowdate=lambda: HOM_NAY.isoformat(),
		add_days=lambda d, n: d + timedelta(days=n))
	return NS(get_all=get_all, utils=ut, get_roles=lambda *a: list(vai)), goi


@ca("v839 Việc cần làm thư hoá đơn: đọc đủ hơn 50 dòng trong cửa sổ (trước lấy 50 dòng CŨ NHẤT), mới nhất trước, thư tháng 8 không hiện, thẻ có tên NCC")
def _viec_thu():
	dong = [{"name": "T-CU-%d" % i, "tieu_de": "CÔNG TY MẪU CŨ GỬI HÓA ĐƠN ĐIỆN TỬ SỐ %d CHO Y" % i, "trang_thai": hdt.TT_LINK,
		"so_hd": "", "ten_ban": "", "gui_luc": "2026-08-13 08:00:00", "creation": "2026-08-13 08:00:00", "ghi_chu": ""} for i in range(60)]
	dong += [{"name": "T-MOI-%02d" % i, "tieu_de": "CÔNG TY MẪU MỚI GỬI HÓA ĐƠN ĐIỆN TỬ SỐ %d CHO Y" % i, "trang_thai": hdt.TT_LINK,
		"so_hd": "", "ten_ban": "", "gui_luc": None, "creation": "%s 09:%02d:00" % (_ngay(i % 10).isoformat(), i), "ghi_chu": ""} for i in range(55)]
	dong.append({"name": "T-DONG", "tieu_de": "X GỬI HÓA ĐƠN SỐ 1 CHO Y", "trang_thai": hdt.TT_DONG, "so_hd": "", "ten_ban": "",
		"gui_luc": None, "creation": _ngay(1).isoformat() + " 10:00:00", "ghi_chu": ""})
	fr, goi = _fr_thu(dong)
	a, b = _vtd()
	with a, b, patch.object(hdt, "frappe", fr):
		ra = hdt.viec({"Purchase Manager"})
	la("đủ 55 thư mới, không cắt 50", len(ra), 55)
	dung("không còn thư tháng 8", not any(r["ma"].startswith("T-CU") for r in ra))
	dung("không còn dòng đã xử lý tay", not any(r["ma"] == "T-DONG" for r in ra))
	dung("mới nhất trước", str(ra[0]["ngay"]) >= str(ra[-1]["ngay"]))
	dung("thẻ có tên NCC, số HĐ", all(r["tieu"].startswith("CÔNG TY MẪU MỚI · HĐ ") for r in ra))
	la("không giới hạn số dòng", goi["limit"], 0)
	la("nhóm theo loại việc, không theo tiêu đề thư", {r["nhom"] for r in ra}, {hdt.NHOM_VIEC[hdt.TT_LINK]})
	with patch.object(hdt, "frappe", fr):
		la("vai bếp không có việc", hdt.viec({"Manufacturing User"}), [])


class _Chan(Exception):
	pass


def _fr_dong(tt):
	ghi = []
	db = NS(sql=lambda q, *a, **k: [_R(trang_thai=tt[0])] if "for update" in q else [],
		set_value=lambda dt, ten, v, **k: (ghi.append(v), tt.__setitem__(0, v["trang_thai"])))

	def throw(m, *a):
		raise _Chan(m)
	fr = NS(db=db, throw=throw, get_roles=lambda *a: ["Purchase Manager"], session=NS(user=THU_MUA), PermissionError=_Chan)
	return fr, ghi


@ca("v839 nút đóng thư: khoá dòng rồi đọc trạng thái; bấm hai lần chỉ ghi một lần; Không cần phải có lý do; vai bếp bị chặn")
def _dong_thu():
	import sys
	import types as ty
	fu = ty.ModuleType("frappe.utils")
	fu.get_fullname = lambda u: "Người Thu Mua"
	fu.now_datetime = lambda: __import__("datetime").datetime(2026, 12, 16, 11, 0)
	tt = [hdt.TT_LINK]
	fr, ghi = _fr_dong(tt)
	with patch.object(hdt, "frappe", fr), patch.dict(sys.modules, {"frappe.utils": fu}):
		kq = hdt.dong("T-1", "da_dinh")
		la("đóng lần đầu", (kq.get("trang_thai"), len(ghi)), (hdt.TT_DONG, 1))
		dung("ghi chú có cách đóng và người bấm", ghi[0]["ghi_chu"].startswith("Đã tải về đính tay · Người Thu Mua · 16/12/2026 11:00"))
		kq = hdt.dong("T-1", "khong_can", "bấm lại")
		la("bấm lần hai: báo đã xử lý, không ghi đè", (kq.get("da_xu_ly"), len(ghi)), (1, 1))
	tt = [hdt.TT_LINK]
	fr, ghi = _fr_dong(tt)
	with patch.object(hdt, "frappe", fr), patch.dict(sys.modules, {"frappe.utils": fu}):
		try:
			hdt.dong("T-2", "khong_can", "  ")
			loi = ""
		except _Chan as e:
			loi = str(e)
		dung("Không cần mà trống lý do thì chặn", "vì sao" in loi and not ghi)
		hdt.dong("T-2", "khong_can", "Hồ sơ đã thanh toán")
		dung("Không cần ghi lý do", ghi[-1]["ghi_chu"].endswith("Hồ sơ đã thanh toán"))
	fr, ghi = _fr_dong([hdt.TT_LINK])
	fr.get_roles = lambda *a: ["Manufacturing User"]
	with patch.object(hdt, "frappe", fr):
		try:
			hdt.dong("T-3", "da_dinh")
			bi_chan = False
		except _Chan:
			bi_chan = True
	dung("vai bếp bị chặn", bi_chan and not ghi)


@ca("v839 Codex #809: Thu mua bấm đóng ĐÚNG LÚC nhịp khớp tự động đang chạy: khớp khoá dòng trước khi đọc, thấy thư đã đóng thì dừng; không ghi Thiếu tệp đè, ghi chú người đóng giữ nguyên")
def _khop_sau_dong():
	import sys
	import types as ty
	nhat_ky = []
	dong = {"name": "T-9", "trang_thai": hdt.TT_THIEU, "ghi_chu": "", "mst_ban": "0100000839", "so_hd": "839", "ky_hieu": "1C26TAA",
		"pdf_trong_thu": 1}
	# Ảnh chụp giao dịch của nhịp khớp mở TRƯỚC khi Thu mua đóng (get_all của _khop_lai): SELECT thường
	# trả ảnh này (MariaDB REPEATABLE READ), chỉ đọc khoá (for update) mới thấy bản đã lưu mới nhất.
	anh_chup = dict(dong)
	# Thu mua bấm Không cần đúng lúc nhịp khớp vừa vào: nút đóng chạy xong ngay khi khop xin khoá.
	chen = {"cho": False}

	def thu_mua_dong():
		chen["cho"] = False
		hdt.dong("T-9", "khong_can", "Hồ sơ đã thanh toán")

	def sql(q, *a, **k):
		if "for update" in q:
			# Khoá của nút đóng ghi riêng, chỉ so thao tác của khop.
			nhat_ky.append("khoa" if chen["cho"] else "khoa_dong")
			if chen["cho"]:
				thu_mua_dong()
			return [_R(trang_thai=dong["trang_thai"])]
		return []

	def get_doc(dt, ten, for_update=False):
		if for_update:
			nhat_ky.append("doc_khoa")
			if chen["cho"]:
				thu_mua_dong()
			d = _R(dong)
		else:
			nhat_ky.append("doc")
			d = _R(anh_chup)
		d.db_set = lambda v, **k: (nhat_ky.append("ghi"), dong.update(v))
		return d

	def set_value(dt, ten, v, **k):
		dong.update(v)

	fr = NS(db=NS(sql=sql, set_value=set_value, get_value=lambda *a, **k: None), get_doc=get_doc,
		get_all=lambda *a, **k: [], throw=lambda m, *a: (_ for _ in ()).throw(_Chan(m)), get_roles=lambda *a: ["Purchase Manager"],
		session=NS(user=THU_MUA), PermissionError=_Chan)
	fu = ty.ModuleType("frappe.utils")
	fu.get_fullname = lambda u: "Người Thu Mua"
	fu.now_datetime = lambda: __import__("datetime").datetime(2026, 12, 16, 11, 0)
	mt = ty.ModuleType("vagabond.minvoice_tep")
	mt.ten_tep_pdf = lambda kh, so: "HDDT-%s-%s.pdf" % (kh, so)
	import vagabond
	with patch.object(hdt, "_frappe", lambda: fr), patch.object(hdt, "frappe", fr), \
			patch.dict(sys.modules, {"frappe.utils": fu, "vagabond.minvoice_tep": mt}), patch.object(vagabond, "minvoice_tep", mt, create=True), \
			patch.object(hdt, "_ung_vien", lambda hd: [{"name": "MI-1"}]), patch.object(hdt, "chon_hd", lambda hd, uv: {"name": "MI-1"}):
		chen["cho"] = True
		kq = hdt.khop("T-9")
	dung("ghi chú người đóng có trước", dong["ghi_chu"].startswith("Không cần · Người Thu Mua"))
	la("khớp gặp thư vừa đóng: không ghi gì", (kq, "ghi" in nhat_ky), (0, False))
	la("trạng thái giữ Đã xử lý tay", dong["trang_thai"], hdt.TT_DONG)
	la("đọc trạng thái bằng phép khoá, không đọc ảnh chụp cũ", [x for x in nhat_ky if x != "khoa_dong"], ["doc_khoa"])
