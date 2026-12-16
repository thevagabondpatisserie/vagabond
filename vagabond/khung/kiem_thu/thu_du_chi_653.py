# -*- coding: utf-8 -*-
"""v653 Dự chi công nợ (issue #555, anh Việt duyệt bốn ảnh 12/11/2026).

Ca chốt:
  - THUẦN: ngày đợt 10 và 20 (qua tháng, qua năm, tháng Hai), ngày soạn 7 và 17,
    mã đợt, số ngày được nợ gợi từ lịch sử (dưới ba lần thì chưa gợi), hạn dự
    tính, số máy điền sẵn, ca 100/60/40 của bảng tay, hai người duyệt khác nhau;
  - lưu: khoá hoá đơn TRƯỚC khi đọc dư nợ và phần APP khác giữ (H8 loại 1),
    số vượt thì báo đúng hoá đơn, đợt đã gửi thì không sửa được;
  - duyệt: người lập không tự duyệt, hai cấp là hai người, trả lại phải có lý do;
  - chốt: giám đốc bấm duyệt thì APP vẫn lập đứng tên Uyên và phiên trả về
    giám đốc; một nhà cung cấp lỗi không chặn nhà khác, chốt lại không lập
    trùng APP (nhận lại APP đã lập theo ghi chú đợt);
  - nhịp ngày 7 và 17: chưa tới ngày thì không soạn, tới ngày thì soạn và nhắn
    nhóm Thu mua một lần;
  - Việc cần làm đúng bước của từng vai;
  - màn app: chạy THẬT 71-du-chi.js trong node (hanh_vi/du_chi_653.js).
"""

import datetime as dt
import os
import subprocess
import types
import unittest.mock as um
from decimal import Decimal

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

fr = gia_lap()
# Chạy riêng tệp này (không qua chay.py) thì bản giả chưa có get_url mà kenh_zalo cần.
if not hasattr(fr.utils, "get_url"):
	fr.utils.get_url = lambda *a, **k: "https://vagabond.test"

from vagabond import du_chi as dc  # noqa: E402

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D = dt.date


# ------------------------------------------------------------------ THUẦN

@ca("v653 ngày đợt 10 và 20: đúng ngày đợt vẫn là đợt đó, qua 20 sang 10 tháng sau, qua năm")
def _ngay_dot():
	la("12/11 tới đợt 20/11", dc.ngay_dot_ke_tiep(D(2026, 11, 12)), D(2026, 11, 20))
	la("đúng 10/11 là đợt 10/11", dc.ngay_dot_ke_tiep(D(2026, 11, 10)), D(2026, 11, 10))
	la("21/11 sang 10/12", dc.ngay_dot_ke_tiep(D(2026, 11, 21)), D(2026, 12, 10))
	la("31/12 sang 10/01 năm sau", dc.ngay_dot_ke_tiep(D(2026, 12, 31)), D(2027, 1, 10))
	la("28/02 sang 10/03", dc.ngay_dot_ke_tiep(D(2027, 2, 28)), D(2027, 3, 10))
	la("soạn đợt 10 ngày 7", dc.ngay_soan(D(2026, 12, 10)), D(2026, 12, 7))
	la("soạn đợt 20 ngày 17", dc.ngay_soan("2026-11-20"), D(2026, 11, 17))
	la("mã đợt", dc.ma_dot(D(2026, 12, 10)), "DC-26-12-10")


@ca("v653 số ngày được nợ: Uyên khai thì theo khai, chưa thì gợi theo lịch sử (từ ba lần), chưa có thì 30")
def _so_ngay_no():
	la("dưới ba lần trả thì chưa gợi", dc.goi_y_so_ngay_no([("2026-09-01", "2026-09-15"), ("2026-09-05", "2026-09-30")]), None)
	cap = [("2026-09-01", "2026-09-15"), ("2026-09-05", "2026-10-05"), ("2026-09-10", "2026-10-30"), ("2026-10-01", "2026-09-20")]
	la("trung vị 14, 30, 50 là 30; trả trước ngày hoá đơn không tính", dc.goi_y_so_ngay_no(cap), 30)
	la("đã khai 45", dc.so_ngay_dung(45, 30), (45, "khai"))
	la("khai 0 là theo gợi ý", dc.so_ngay_dung(0, 30), (30, "goi_y"))
	la("ô khai gõ hỏng không làm vỡ", dc.so_ngay_dung("abc", None), (30, "mac_dinh"))
	la("hạn dự tính = ngày hoá đơn + số ngày", dc.han_du_tinh("2026-10-20", 30), D(2026, 11, 19))
	la("không ngày hoá đơn thì không hạn", dc.han_du_tinh(None, 30), None)


@ca("v653 số máy điền sẵn và ca 100/60/40 của bảng tay anh Việt")
def _goi_y_tra():
	la("tới hạn trước ngày đợt thì đề nghị trả hết", dc.goi_y_tra(100, "2026-11-19", "2026-11-20"), Decimal(100))
	la("hạn đúng ngày đợt cũng trả hết", dc.goi_y_tra(100, "2026-11-20", "2026-11-20"), Decimal(100))
	la("chưa tới hạn để 0", dc.goi_y_tra(100, "2026-11-21", "2026-11-20"), Decimal(0))
	la("còn 100 triệu, trả 60 thì gia hạn 40", dc.kiem_so_tra(60000000, 100000000), (Decimal(60000000), Decimal(40000000)))
	la("trả 0 thì gia hạn cả", dc.kiem_so_tra("", 50), (Decimal(0), Decimal(50)))
	try:
		dc.kiem_so_tra(120, 100)
		loi = ""
	except ValueError as e:
		loi = str(e)
	dung("vượt thì câu lỗi nói việc làm tiếp", "giảm số trả" in loi and "120" in loi)
	nem("số âm bị chặn", lambda: dc.kiem_so_tra(-1, 100), ValueError)
	nem("chữ bị chặn", lambda: dc.kiem_so_tra("sáu mươi", 100), ValueError)
	dong = [{"nha_cung_cap": "A", "so_tra": 10}, {"nha_cung_cap": "B", "so_tra": 0},
		{"nha_cung_cap": "A", "so_tra": 5, "ho_so_app": "APP.1"}, {"nha_cung_cap": "C", "so_tra": 1}, {"nha_cung_cap": "A", "so_tra": 2}]
	la("gom theo nhà cung cấp: bỏ dòng trả 0 và dòng đã có APP", [(k, len(v)) for k, v in dc.gop_theo_ncc(dong)], [("A", 2), ("C", 1)])
	la("ba tổng", dc.tong([{"co_the_tra": 100, "so_tra": 60, "gia_han": 40}, {"co_the_tra": 30, "so_tra": 0, "gia_han": 30}]),
		(Decimal(130), Decimal(60), Decimal(70)))


@ca("v653 hai cấp duyệt là hai người, người lập không tự duyệt; kế toán gửi thì qua thẳng giám đốc")
def _nguoi_duyet():
	dung("người lập tự soát bị chặn", dc.kiem_nguoi_duyet("fin", "u", "u", None, False))
	dung("giám đốc trùng người soát bị chặn", dc.kiem_nguoi_duyet("gd", "k", "u", "k", False))
	la("hai người khác nhau thì được", dc.kiem_nguoi_duyet("gd", "g", "u", "k", False), None)
	la("quản trị hệ thống được", dc.kiem_nguoi_duyet("fin", "u", "u", None, True), None)
	la("thu mua gửi thì chờ kế toán", dc.buoc_gui({"Purchase User"}, {"Accounts User"}), dc.TT_CHO_FIN)
	la("kế toán gửi thì chờ giám đốc", dc.buoc_gui({"Accounts User"}, {"Accounts User"}), dc.TT_CHO_GD)


@ca("v653 soạn lại đợt: giữ số Uyên đã sửa, kẹp theo phần còn đề nghị được mới; dòng chưa sửa theo số máy mới")
def _giu():
	cu = {"PI-1": {"so_tra": 60, "ghi_chu": "chị Lan đồng ý", "hen_dot": "2026-12-10", "da_sua": 1},
		"PI-2": {"so_tra": 30, "da_sua": 0}}
	moi = [{"hoa_don": "PI-1", "co_the_tra": 50, "so_tra": 50}, {"hoa_don": "PI-2", "co_the_tra": 30, "so_tra": 0},
		{"hoa_don": "PI-3", "co_the_tra": 10, "so_tra": 10}]
	r = {x["hoa_don"]: x for x in dc.giu_lua_chon(cu, moi)}
	la("đã sửa 60 mà nay chỉ còn 50: kẹp về 50", (r["PI-1"]["so_tra"], r["PI-1"]["gia_han"]), (Decimal(50), Decimal(0)))
	la("giữ ghi chú, hẹn", (r["PI-1"]["ghi_chu"], r["PI-1"]["hen_dot"]), ("chị Lan đồng ý", "2026-12-10"))
	la("dòng chưa sửa theo số máy mới", (r["PI-2"]["so_tra"], r["PI-2"]["gia_han"]), (0, Decimal(30)))
	la("dòng mới vào đợt", r["PI-3"]["gia_han"], Decimal(0))


# ------------------------------------------------------------- CHẠM HỆ (giả)

class Dong(types.SimpleNamespace):
	def as_dict(self):
		return dict(self.__dict__)

	def get(self, k, d=None):
		return getattr(self, k, d)


class Dot(types.SimpleNamespace):
	def __init__(self, **k):
		super().__init__(flags=types.SimpleNamespace(), **k)
		self.luu = 0

	def save(self, **k):
		self.luu += 1

	def get(self, k, d=None):
		return getattr(self, k, d)

	def db_set(self, a, b=None):
		for x, y in (a.items() if isinstance(a, dict) else [(a, b)]):
			setattr(self, x, y)


def _dot(tt="Nhap", nguoi_lap="uyen", fin_boi=None):
	return Dot(name="DC-26-11-20", ngay_dot=D(2026, 11, 20), trang_thai=tt, nguoi_lap=nguoi_lap, fin_boi=fin_boi, fin_luc=None,
		gd_boi=None, gd_luc=None, ly_do_tra_lai="", tong_tra=0, tong_gia_han=0, tong_de_nghi=0, so_du_mb=None, dong=[
			Dong(name="r1", idx=1, nha_cung_cap="NCC-P", ten_ncc="Printeco", nhom_ncc="", hoa_don="PI-1", so_hd_ncc="0001234",
				ngay_hd=D(2026, 10, 20), han_du_tinh=D(2026, 11, 19), con_no=100, dang_giu=0, co_the_tra=100, so_tra=100, gia_han=0,
				ghi_chu="", hen_dot=None, ho_so_app="", ket_qua=""),
			Dong(name="r2", idx=2, nha_cung_cap="NCC-H", ten_ncc="Phương Hoàng Phát", nhom_ncc="", hoa_don="PI-3", so_hd_ncc="0000777",
				ngay_hd=D(2026, 10, 1), han_du_tinh=D(2026, 10, 31), con_no=50, dang_giu=0, co_the_tra=50, so_tra=50, gia_han=0,
				ghi_chu="", hen_dot=None, ho_so_app="", ket_qua="")])


def KHOA(q, *a, **k):
	"""SQL giả: khoá có tên luôn lấy được, còn lại rỗng."""
	return [(1,)] if "get_lock" in q else []


def _vai(*v):
	return lambda nguoi=None: set(v)


@ca("v653 lưu: khoá hoá đơn TRƯỚC khi đọc dư nợ và phần APP khác giữ; số vượt báo đúng hoá đơn; đợt đã gửi không sửa")
def _luu():
	doc, thu_tu = _dot(), []

	def sql(q, *a, **k):
		if "for update" in q:
			thu_tu.append("khoa")
		return []

	def get_all(dt_, **k):
		thu_tu.append("doc_du_no")
		return [fr._dict(name="PI-1", outstanding_amount=80)]

	def giu(ds, khoa=False):
		thu_tu.append("doc_giu:%s" % int(khoa))
		return {}

	with um.patch.object(dc, "_vai", _vai("Purchase User")), um.patch.object(fr, "get_doc", lambda *a, **k: doc), \
			um.patch.object(fr.db, "sql", sql), um.patch.object(fr, "get_all", get_all), um.patch.object(dc, "_dang_giu", giu), \
			um.patch.object(dc, "_cho_man", lambda d: {"ok": 1}):
		nem("trả 90 khi chỉ còn 80 bị chặn", lambda: dc.luu("DC-26-11-20", [{"hoa_don": "PI-1", "so_tra": 90}]))
		la("khoá trước, đọc sau, phần giữ đọc dưới khoá", thu_tu[:3], ["khoa", "doc_du_no", "doc_giu:1"])
		try:
			dc.luu("DC-26-11-20", [{"hoa_don": "PI-1", "so_tra": 90}])
		except Exception as e:
			cau = str(e)
		dung("câu lỗi nêu số hoá đơn và nhà cung cấp", "0001234" in cau and "Printeco" in cau)
		dc.luu("DC-26-11-20", [{"hoa_don": "PI-1", "so_tra": 60, "hen_dot": "2026-12-10"}])
		r = doc.dong[0]
		la("ghi số mới đọc dưới khoá", (r.con_no, r.co_the_tra, r.so_tra, r.gia_han, r.hen_dot), (80, 80, 60, 20, "2026-12-10"))
		la("dòng không gửi lên giữ nguyên", doc.dong[1].so_tra, 50)
		la("tổng đợt tính lại", (doc.tong_tra, doc.tong_gia_han), (110, 20))
		doc.trang_thai = "Cho ke toan"
		nem("đợt đã gửi duyệt thì không sửa được", lambda: dc.luu("DC-26-11-20", [{"hoa_don": "PI-1", "so_tra": 1}]))


@ca("v653 Codex #560: lưu chỉ ghi chú hay ngày hẹn giữ số trả đang lưu; số 0 gửi rõ vẫn là 0")
def _luu_giu_so():
	doc = _dot()
	with um.patch.object(dc, "_vai", _vai("Purchase User")), um.patch.object(fr, "get_doc", lambda *a, **k: doc), \
			um.patch.object(fr.db, "sql", lambda *a, **k: []), \
			um.patch.object(fr, "get_all", lambda dt_, **k: [fr._dict(name="PI-1", outstanding_amount=100)]), \
			um.patch.object(dc, "_dang_giu", lambda ds, khoa=False: {}), um.patch.object(dc, "_cho_man", lambda d: {"ok": 1}):
		dc.luu("DC-26-11-20", [{"hoa_don": "PI-1", "ghi_chu": "chị Lan hẹn tuần sau"}])
		r = doc.dong[0]
		la("chỉ ghi chú: số trả giữ 100", (r.so_tra, r.gia_han, r.ghi_chu), (100, 0, "chị Lan hẹn tuần sau"))
		dc.luu("DC-26-11-20", [{"hoa_don": "PI-1", "hen_dot": "2026-12-10"}])
		la("chỉ ngày hẹn: số trả giữ 100", (r.so_tra, r.hen_dot), (100, "2026-12-10"))
		dc.luu("DC-26-11-20", [{"hoa_don": "PI-1", "so_tra": None, "ghi_chu": "x"}])
		la("so_tra rỗng như không gửi", r.so_tra, 100)
		dc.luu("DC-26-11-20", [{"hoa_don": "PI-1", "so_tra": 0}])
		la("số 0 gửi rõ là 0, hoãn cả", (r.so_tra, r.gia_han), (0, 100))
	dung("du_chi.py lưu đợt có dấu được phép", doc.flags.vgb_du_chi is True)


@ca("v653 Codex #560: sửa đợt thẳng trên Desk hay API bị chặn; chốt đợt Đã duyệt mà thiếu dấu giám đốc thì không lập APP")
def _chan_desk():
	from vagabond.vagabond.doctype.vagabond_dot_chi.vagabond_dot_chi import VagabondDotChi

	class LoiQuyen(Exception):
		pass

	def throw(m, exc=None, *a, **k):
		raise (exc or fr.ValidationError)(m)

	x = VagabondDotChi.__new__(VagabondDotChi)
	x.flags = fr._dict()
	with um.patch.object(fr, "PermissionError", LoiQuyen, create=True), um.patch.object(fr, "throw", throw):
		nem("lưu không qua du_chi.py (Desk, API, frappe.client.set_value) bị chặn bằng lỗi quyền", x.validate, LoiQuyen)
		x.flags = fr._dict(vgb_du_chi=True)
		x.validate()
	doc = _dot("Da duyet")
	ho = types.SimpleNamespace(tao=lambda **k: (_ for _ in ()).throw(AssertionError("không được lập APP")),
		VAI_LAP={"Purchase User"}, VAI_GD={"AP Giám đốc"})
	with um.patch.object(dc, "_ho_so", lambda: ho), um.patch.object(dc, "_vai", _vai("Purchase User")), \
			um.patch.object(fr, "get_doc", lambda *a, **k: doc), um.patch.object(fr.db, "sql", KHOA):
		nem("Thu mua tự đặt Đã duyệt trên Desk rồi bấm chốt: chặn", lambda: dc.chot("DC-26-11-20"))
	la("không lập APP nào", [d.ho_so_app for d in doc.dong], ["", ""])


@ca("v653 duyệt: người lập không tự soát, hai cấp hai người, trả lại phải có lý do và xoá dấu duyệt cũ")
def _duyet():
	doc = _dot("Cho ke toan")
	with um.patch.object(dc, "_vai", _vai("Accounts User", "Purchase User")), um.patch.object(fr, "get_doc", lambda *a, **k: doc), \
			um.patch.object(dc, "_cho_man", lambda d: {"tt": d.trang_thai}), um.patch.object(fr.session, "user", "uyen"):
		nem("Uyên lập rồi tự soát bị chặn", lambda: dc.duyet("DC-26-11-20", "fin"))
	with um.patch.object(dc, "_vai", _vai("Accounts User")), um.patch.object(fr, "get_doc", lambda *a, **k: doc), \
			um.patch.object(dc, "_cho_man", lambda d: {"tt": d.trang_thai}), um.patch.object(fr.session, "user", "dung"):
		la("kế toán Dung soát", dc.duyet("DC-26-11-20", "fin"), {"tt": "Cho giam doc"})
		la("ghi người soát", doc.fin_boi, "dung")
	with um.patch.object(dc, "_vai", _vai("AP Giám đốc", "Accounts User")), um.patch.object(fr, "get_doc", lambda *a, **k: doc), \
			um.patch.object(dc, "_cho_man", lambda d: {"tt": d.trang_thai}), um.patch.object(fr.session, "user", "dung"):
		nem("cùng người soát rồi duyệt cấp giám đốc bị chặn", lambda: dc.duyet("DC-26-11-20", "gd"))
	with um.patch.object(dc, "_vai", _vai("AP Giám đốc")), um.patch.object(fr, "get_doc", lambda *a, **k: doc), \
			um.patch.object(dc, "_cho_man", lambda d: {"tt": d.trang_thai}), um.patch.object(fr.session, "user", "viet"):
		nem("trả lại không lý do bị chặn", lambda: dc.duyet("DC-26-11-20", "tra_lai", "  "))
		dc.duyet("DC-26-11-20", "tra_lai", "Printeco trả 60 thôi")
		la("về Uyên, xoá dấu soát cũ", (doc.trang_thai, doc.fin_boi, doc.ly_do_tra_lai), ("Nhap", None, "Printeco trả 60 thôi"))
		nem("đợt nháp thì không duyệt cấp giám đốc", lambda: dc.duyet("DC-26-11-20", "gd"))


@ca("v653 chốt: giám đốc bấm duyệt thì APP đứng tên Uyên, phiên trả về giám đốc; nhà lỗi không chặn nhà khác; chốt lại không trùng")
def _chot():
	doc = _dot("Da duyet")
	doc.gd_boi, doc.gd_luc = "viet", "2026-11-13 08:00:00"
	luu_dong = {d.name: d for d in doc.dong}
	da_lap, ghi = {}, []

	def tao(ncc=None, hoa_don=None, ghi_chu="", gui_luon=0, **k):
		ghi.append((ncc, fr.session.user, ghi_chu, gui_luon, [x["so_tien"] for x in hoa_don]))
		if ncc == "NCC-H" and not da_lap.get("cho_qua"):
			raise fr.ValidationError("Nhà cung cấp chưa có tài khoản nhận")
		ma = "APP.%s" % ncc
		da_lap[ncc] = ma
		return {"ma": ma}

	def set_value(dt_, ten, a, b=None):
		if dt_ == dc.DT_DONG:
			for x, y in (a.items() if isinstance(a, dict) else [(a, b)]):
				setattr(luu_dong[ten], x, y)

	vet, dat_app = [], []
	ho = types.SimpleNamespace(tao=tao, VAI_LAP={"Purchase User"}, VAI_GD={"AP Giám đốc"},
		_ghi_vet=lambda ten, cau: vet.append((ten, cau)))
	set_value_goc = set_value

	def set_value(dt_, ten, a, b=None):  # noqa: F811
		if dt_ == "Vagabond Ho So TT":
			dat_app.append((ten, a))
		return set_value_goc(dt_, ten, a, b)

	def set_user(u):
		fr.session.user = u

	with um.patch.object(dc, "_ho_so", lambda: ho), um.patch.object(dc, "_vai", _vai("AP Giám đốc")), \
			um.patch.object(fr, "get_doc", lambda *a, **k: doc), um.patch.object(fr.db, "set_value", set_value), \
			um.patch.object(fr.db, "sql", KHOA), \
			um.patch.object(fr, "set_user", set_user, create=True), um.patch.object(fr.session, "user", "viet"), \
			um.patch.object(dc, "_app_da_lap", lambda ma, ds: None):
		k = dc.chot("DC-26-11-20")
		# v711 (anh Việt chốt 03/12/2026): duyệt dự chi chưa phải duyệt lệnh tiền.
		la("v711 APP sinh từ đợt KHÔNG bị đặt trạng thái hay chữ ký duyệt", dat_app, [])
		dung("v711 APP có vết lập từ đợt, đứng ở bước Nháp", vet and vet[0][0] == "APP.NCC-P" and "bước Nháp" in vet[0][1] and "DC-26-11-20" in vet[0][1])
		la("Printeco lập được, Hoàng Phát lỗi", (k["lap"], [x["ncc"] for x in k["loi"]]), (["APP.NCC-P"], ["NCC-H"]))
		la("APP lập đứng tên Uyên, đúng số trả, chưa tự gửi, có dấu đợt", ghi[0][:4] + (ghi[0][4],),
			("NCC-P", "uyen", "Theo đợt dự chi DC-26-11-20", 0, [100]))
		la("phiên trả về giám đốc kể cả khi nhà sau lỗi", fr.session.user, "viet")
		dung("dòng lỗi ghi lý do", "tài khoản nhận" in doc.dong[1].ket_qua)
		la("còn dòng chưa có APP thì chưa Đã chốt", doc.trang_thai, "Da duyet")
		da_lap["cho_qua"] = 1
		ghi.clear()
		k = dc.chot("DC-26-11-20")
		la("chốt lại chỉ lập phần còn lỗi", [x[0] for x in ghi], ["NCC-H"])
		la("đủ APP thì Đã chốt", doc.trang_thai, "Da chot")


@ca("v653 chốt: lượt khác đang lập APP của cùng đợt thì lượt sau dừng, không lập trùng")
def _chot_khoa():
	ho = types.SimpleNamespace(tao=lambda **k: (_ for _ in ()).throw(AssertionError("không được lập")), VAI_LAP={"Purchase User"},
		VAI_GD={"AP Giám đốc"})
	with um.patch.object(dc, "_ho_so", lambda: ho), um.patch.object(dc, "_vai", _vai("Purchase User")), \
			um.patch.object(fr.db, "sql", lambda q, *a, **k: [(0,)] if "get_lock" in q else []):
		nem("khoá đang bận thì báo chờ", lambda: dc.chot("DC-26-11-20"))


@ca("v653 chốt lại sau khi APP đã lập mà bước sau hỏng: nhận lại APP cũ, không lập lần hai")
def _chot_lai():
	doc = _dot("Da duyet")
	doc.gd_boi, doc.gd_luc = "viet", "2026-11-13 08:00:00"
	doc.dong = doc.dong[:1]
	ghi = []
	ho = types.SimpleNamespace(tao=lambda **k: ghi.append(1) or {"ma": "APP.MOI"}, VAI_LAP={"Purchase User"}, VAI_GD={"AP Giám đốc"},
		_ghi_vet=lambda ten, cau: None)

	def set_value(dt_, ten, a, b=None):
		if dt_ == dc.DT_DONG:
			for x, y in (a.items() if isinstance(a, dict) else [(a, b)]):
				setattr(doc.dong[0], x, y)

	with um.patch.object(dc, "_ho_so", lambda: ho), um.patch.object(dc, "_vai", _vai("Purchase User")), \
			um.patch.object(fr, "get_doc", lambda *a, **k: doc), um.patch.object(fr.db, "set_value", set_value), \
			um.patch.object(fr.db, "sql", KHOA), \
			um.patch.object(dc, "_app_da_lap", lambda ma, ds: "APP.CU"):
		dc.chot("DC-26-11-20")
	la("không gọi lập APP", ghi, [])
	la("dòng nhận APP cũ", doc.dong[0].ho_so_app, "APP.CU")


@ca("v653 nhịp ngày 7 và 17: chưa tới ngày không soạn; tới ngày, qua giờ thì soạn và nhắn nhóm Thu mua một lần")
def _nhip():
	from vagabond import kenh_zalo, viec_tu_dong as vtd

	soan, tin, bao = [], [], set()
	doc = types.SimpleNamespace(name="DC-26-11-20", tong_tra=110, tong_gia_han=40)

	def chay(ngay_nay, gio_qua=True):
		with um.patch.object(dc, "nowdate", lambda: ngay_nay), um.patch.object(dc, "soan", lambda nd, nguoi=None: soan.append(str(nd)) or doc), \
				um.patch.object(vtd, "da_qua", lambda g, b: gio_qua), um.patch.object(vtd, "_chua_bao", lambda k: k not in bao), \
				um.patch.object(vtd, "_da_bao", lambda k: bao.add(k)), um.patch.object(vtd, "_url", lambda p: p), \
				um.patch.object(kenh_zalo, "bao_hoac_ghi_loi", lambda *a, **k: tin.append(k.get("ma_tin"))):
			dc.lam_soan_tu_dong({"gio": "09:00", "han": "17:00"}, None)

	chay("2026-11-16")
	la("16/11 chưa soạn", soan, [])
	chay("2026-11-17", gio_qua=False)
	la("17/11 chưa tới giờ chưa soạn", soan, [])
	chay("2026-11-17")
	la("17/11 qua giờ soạn đợt 20/11", soan, ["2026-11-20"])
	la("nhắn nhóm Thu mua đúng mã tin", tin, ["tm_du_chi"])
	chay("2026-11-17")
	la("nhịp sau không soạn, không nhắn lại", (len(soan), len(tin)), (1, 1))
	chay("2026-11-18")
	la("lỡ ngày 17 (máy chủ tắt) thì ngày 18 vẫn soạn bù một lần", len(soan), 1)


@ca("v653 Việc cần làm: Uyên thấy đợt nháp, kế toán thấy đợt chờ soát, giám đốc thấy đợt chờ duyệt")
def _viec():
	ho = types.SimpleNamespace(VAI_LAP={"Purchase User"}, VAI_FIN={"Accounts User"}, VAI_GD={"AP Giám đốc"})
	loc = []

	def get_all(dt_, filters=None, **k):
		loc.append(filters["trang_thai"][1])
		return [fr._dict(name="DC-26-11-20", ngay_dot="2026-11-20", trang_thai=filters["trang_thai"][1][0], tong_tra=110, tong_gia_han=40)]

	with um.patch.object(dc, "_ho_so", lambda: ho), um.patch.object(fr, "get_all", get_all):
		la("thu mua", (dc.viec({"Purchase User"})[0]["loai"], loc[-1]), ("du_chi", ["Nhap"]))
		dc.viec({"Accounts User"})
		la("kế toán", loc[-1], ["Cho ke toan"])
		dc.viec({"AP Giám đốc"})
		la("giám đốc", loc[-1], ["Cho giam doc"])
		la("vai khác không thấy", dc.viec({"Sales User"}), [])


@ca("v653 màn Công nợ phải trả dùng chung hạn dự tính với Dự chi (một nguồn)")
def _mot_nguon():
	with um.patch.object(dc, "so_ngay_no_cua", lambda ds: {"NCC-P": (30, "mac_dinh", None)}):
		r = dc.gan_han_du_tinh([{"supplier": "NCC-P", "bill_date": "2026-10-01", "posting_date": "2026-10-03"}])
	la("hạn theo ngày hoá đơn NCC + 30", r[0]["han_du_tinh"], "2026-10-31")
	from vagabond import cong_no_ncc as cn

	hd = {"name": "PI-1", "supplier": "NCC-P", "supplier_name": "Printeco", "supplier_group": "", "posting_date": "2026-10-03",
		"bill_date": "2026-10-01", "bill_no": "1", "due_date": "2026-10-01", "grand_total": 100, "rounded_total": 100,
		"outstanding_amount": 100, "currency": "VND", "account_currency": "VND"}
	cu = cn.tong_hop([dict(hd)], "2026-10-20", "tat_ca")
	moi = cn.tong_hop([dict(hd, han_du_tinh="2026-10-31")], "2026-10-20", "tat_ca")
	la("hạn ghi sổ bằng ngày hoá đơn: trước đây báo Quá hạn, nay theo hạn dự tính thì chưa", (cu["dem"]["qua_han"], moi["dem"]["qua_han"]), (1, 0))
	ma = open(os.path.join(GOC, "cong_no_ncc.py"), encoding="utf-8").read()
	dung("màn Công nợ phải trả gọi đúng hàm của du_chi", "from vagabond.du_chi import gan_han_du_tinh" in ma and "gan_han_du_tinh([r for r in ds" in ma)
	dung("chip Quá hạn ưu tiên hạn dự tính", 'r.get("han_du_tinh") or r.get("due_date")' in ma)


@ca("v653 màn Dự chi công nợ chạy thật trong node: 100/60/40, tải lại trang, số vượt, trả hết, kế toán soát, tìm nhanh, chuẩn chạm")
def _man():
	r = subprocess.run(["node", os.path.join(GOC, "khung", "kiem_thu", "hanh_vi", "du_chi_653.js")], capture_output=True, text=True, timeout=120)
	la("du_chi_653.js chạy xanh", (r.returncode, (r.stderr or "")[-400:]), (0, ""))


# ------------------------------------------------------------------ v711 (#646)

@ca("v711 soạn đợt theo ngày tự chọn: ngày tới được; ngày đã qua, quá xa, trống, gõ hỏng bị chặn; đợt đã có thì không xét ngày; mốc cuối tháng, qua năm")
def _ngay_dot_tu_chon():
	hom = D(2026, 12, 3)
	la("đợt lẻ 14/12", dc.kiem_ngay_dot("2026-12-14", hom), D(2026, 12, 14))
	la("hôm nay cũng được", dc.kiem_ngay_dot(hom, hom), hom)
	la("31/12 được", dc.kiem_ngay_dot("2026-12-31", hom), D(2026, 12, 31))
	la("qua năm 10/01 được", dc.kiem_ngay_dot("2027-01-10", hom), D(2027, 1, 10))
	la("28/02 được khi hôm nay là 01/02", dc.kiem_ngay_dot("2027-02-28", D(2027, 2, 1)), D(2027, 2, 28))
	la("đúng mốc xa nhất còn được", dc.kiem_ngay_dot(hom + dt.timedelta(days=dc.SO_NGAY_DOT_XA_NHAT), hom), hom + dt.timedelta(days=dc.SO_NGAY_DOT_XA_NHAT))
	for ten, v in (("hôm qua", "2026-12-02"), ("quá mốc xa nhất một ngày", hom + dt.timedelta(days=dc.SO_NGAY_DOT_XA_NHAT + 1)),
			("trống", ""), ("None", None), ("chữ", "ngay mai"), ("ngày 30/02", "2027-02-30")):
		try:
			dc.kiem_ngay_dot(v, hom)
			la("ngày %s phải bị chặn" % ten, "không ném", "ném")
		except ValueError as e:
			dung("ngày %s: câu chặn nói việc làm tiếp" % ten, "Chọn" in str(e))
	la("đợt đã có (soạn lại đợt nháp quá ngày) thì không xét ngày", dc.kiem_ngay_dot("2026-11-20", hom, da_co=True), D(2026, 11, 20))
	la("mã đợt lẻ theo đúng ngày chọn", dc.ma_dot(dc.kiem_ngay_dot("2026-12-14", hom)), "DC-26-12-14")


@ca("v711 một hoá đơn một đợt: chỉ dòng ĐANG CHỌN TRẢ mới giữ hoá đơn; dòng trả 0 và dòng đã lập APP không tính; câu chặn nêu hoá đơn và đợt, hơn 8 thì đếm")
def _trung_dot():
	dong = [{"hoa_don": "PI-1", "so_tra": 60, "so_hd_ncc": "0001", "ten_ncc": "Nhà A"}, {"hoa_don": "PI-2", "so_tra": 0, "ten_ncc": "Nhà A"},
		{"hoa_don": "PI-3", "so_tra": 10, "ho_so_app": "APP.X", "ten_ncc": "Nhà B"}, {"hoa_don": "PI-4", "so_tra": 5, "ten_ncc": "Nhà B"}]
	khac = {"PI-1": "DC-26-12-10", "PI-2": "DC-26-12-10", "PI-3": "DC-26-12-10"}
	tr = dc.trung_dot_khac(dong, khac)
	la("chỉ PI-1 trùng: PI-2 trả 0, PI-3 đã lập APP, PI-4 không nằm đợt khác", [(r["hoa_don"], k) for r, k in tr], [("PI-1", "DC-26-12-10")])
	la("không đợt khác thì không trùng", dc.trung_dot_khac(dong, {}), [])
	la("đợt rỗng không vỡ", dc.trung_dot_khac(None, khac), [])
	cau = dc.cau_trung_dot(tr)
	dung("câu chặn nêu số hoá đơn, nhà cung cấp, mã đợt và việc làm tiếp", "0001" in cau and "Nhà A" in cau and "DC-26-12-10" in cau and "Bỏ chọn" in cau)
	nhieu = [({"hoa_don": "PI-%d" % i, "ten_ncc": "N"}, "DC-X") for i in range(11)]
	dung("hơn 8 hoá đơn: nêu 8, đếm phần còn lại", "và 3 hoá đơn nữa" in dc.cau_trung_dot(nhieu) and "PI-8" not in dc.cau_trung_dot(nhieu))


@ca("v711 lưu và gửi: hoá đơn đang chọn trả ở đợt khác thì chặn, đọc đợt khác SAU khi khoá hoá đơn; để 0 thì lưu được")
def _luu_gui_trung_dot():
	doc, thu_tu, loc = _dot(), [], []

	def sql(q, *a, **k):
		if "for update" in q:
			thu_tu.append("khoa")
		return []

	def dot_khac(tru, hoa_don=None):
		thu_tu.append("doc_dot_khac")
		loc.append(sorted(hoa_don or []))
		return {"PI-1": "DC-26-12-10"}

	with um.patch.object(dc, "_vai", _vai("Purchase User")), um.patch.object(fr, "get_doc", lambda *a, **k: doc), \
			um.patch.object(fr.db, "sql", sql), \
			um.patch.object(fr, "get_all", lambda dt_, **k: [fr._dict(name="PI-1", outstanding_amount=100), fr._dict(name="PI-3", outstanding_amount=50)]), \
			um.patch.object(dc, "_dang_giu", lambda ds, khoa=False: {}), um.patch.object(dc, "_hd_trong_dot_khac", dot_khac), \
			um.patch.object(dc, "_cho_man", lambda d: {"ok": 1}):
		try:
			dc.luu("DC-26-11-20", [{"hoa_don": "PI-1", "so_tra": 60}])
			la("lưu số trả > 0 cho hoá đơn đang ở đợt khác phải bị chặn", "không ném", "ném")
		except Exception as e:
			dung("câu chặn nêu đợt đang giữ", "DC-26-12-10" in str(e) and "0001234" in str(e))
		la("đọc đợt khác sau khi khoá hoá đơn", thu_tu[:2], ["khoa", "doc_dot_khac"])
		la("chỉ đọc đợt khác cho đúng hoá đơn đang lưu", loc[0], ["PI-1"])
		dc.luu("DC-26-11-20", [{"hoa_don": "PI-1", "so_tra": 0}])
		la("để 0 thì lưu được", doc.dong[0].so_tra, 0)
		dc.luu("DC-26-11-20", [{"hoa_don": "PI-3", "so_tra": 20}])
		la("hoá đơn không nằm đợt khác lưu bình thường", doc.dong[1].so_tra, 20)
	doc2, thu_tu2 = _dot(), []
	doc2.tong_tra = 150
	ho = types.SimpleNamespace(VAI_LAP={"Purchase User"}, VAI_FIN={"Accounts User"}, VAI_GD={"AP Giám đốc"})

	def sql2(q, *a, **k):
		if "for update" in q:
			thu_tu2.append("khoa")
		return []

	def dot_khac2(tru, hoa_don=None):
		thu_tu2.append("doc_dot_khac")
		return {"PI-3": "DC-26-12-14"}

	with um.patch.object(dc, "_ho_so", lambda: ho), um.patch.object(dc, "_vai", _vai("Purchase User")), \
			um.patch.object(fr, "get_doc", lambda *a, **k: doc2), um.patch.object(fr.db, "sql", sql2), \
			um.patch.object(dc, "_hd_trong_dot_khac", dot_khac2), um.patch.object(dc, "_cho_man", lambda d: {"tt": d.trang_thai}):
		nem("gửi duyệt khi một hoá đơn đang chọn trả ở đợt khác bị chặn", lambda: dc.gui("DC-26-11-20"))
		la("gửi: khoá hoá đơn rồi mới đọc đợt khác", thu_tu2[:2], ["khoa", "doc_dot_khac"])
		la("bị chặn thì đợt vẫn là nháp", doc2.trang_thai, "Nhap")


@ca("v711 nút Soạn đợt dự chi: ngày đã qua bị chặn trước khi soạn; ngày hợp lệ soạn đúng ngày; đợt đã có thì soạn lại không xét ngày")
def _soan_lai_ngay():
	ho = types.SimpleNamespace(VAI_LAP={"Purchase User"})
	goi = []
	doc = types.SimpleNamespace(name="DC-X", trang_thai="Nhap")

	def chay(ngay_dot, da_co):
		with um.patch.object(dc, "_ho_so", lambda: ho), um.patch.object(dc, "_vai", _vai("Purchase User")), \
				um.patch.object(dc, "nowdate", lambda: "2026-12-03"), um.patch.object(dc, "getdate", lambda x: D.fromisoformat(str(x)[:10])), \
				um.patch.object(fr.db, "exists", lambda dt_, ten: da_co), um.patch.object(dc, "soan", lambda nd=None, nguoi=None: goi.append(nd) or doc), \
				um.patch.object(dc, "_cho_man", lambda d: {"ma": d.name}):
			return dc.soan_lai(ngay_dot)

	nem("ngày 01/12 đã qua bị chặn", lambda: chay("2026-12-01", False))
	la("bị chặn thì chưa soạn gì", goi, [])
	chay("2026-12-14", False)
	la("đợt lẻ soạn đúng ngày chọn", goi, [D(2026, 12, 14)])
	chay("2026-11-20", True)
	la("đợt nháp quá ngày vẫn soạn lại được", goi[-1], D(2026, 11, 20))
	nem("ngày gõ hỏng bị chặn", lambda: chay("khong-phai-ngay", False))


@ca("v711 soạn lại cùng ngày sau khi huỷ: mã đợt mới có số thứ tự; đợt nháp của ngày được dùng lại; danh sách luôn có đợt còn hiệu lực dù quá 8 đợt")
def _ma_trong_va_ds():
	la("ngày chưa có đợt: mã gốc", dc.ma_dot_trong("2026-12-14", []), "DC-26-12-14")
	la("đã có đợt huỷ: thêm -2", dc.ma_dot_trong("2026-12-14", ["DC-26-12-14"]), "DC-26-12-14-2")
	la("đã có hai đợt: -3", dc.ma_dot_trong("2026-12-14", ["DC-26-12-14", "DC-26-12-14-2"]), "DC-26-12-14-3")
	la("mã của ngày khác không ảnh hưởng", dc.ma_dot_trong("2026-12-14", ["DC-26-12-10"]), "DC-26-12-14")
	moi = [{"name": "DC-%02d" % i, "ngay_dot": "2026-12-%02d" % i, "trang_thai": "Da chot"} for i in range(20, 8, -1)]
	song = [{"name": "DC-CU", "ngay_dot": "2026-09-10", "trang_thai": "Nhap"}]
	r = dc.gop_ds_dot(song, moi[:8], 8)
	dung("đợt nháp cũ từ tháng 9 vẫn có mặt dù đã qua hơn 8 đợt", "DC-CU" in [x["name"] for x in r])
	la("tổng vẫn 8 đợt, mới nhất trước", (len(r), r[0]["name"], r[-1]["name"]), (8, "DC-20", "DC-CU"))
	la("đợt vừa sống vừa mới không lặp", [x["name"] for x in dc.gop_ds_dot(moi[:1], moi[:3], 8)], ["DC-20", "DC-19", "DC-18"])
	nhieu = [{"name": "S-%d" % i, "ngay_dot": "2026-11-%02d" % (i + 1), "trang_thai": "Nhap"} for i in range(9)]
	la("9 đợt còn hiệu lực: hiện đủ 9 và thêm 3 đợt cũ gần nhất", len(dc.gop_ds_dot(nhieu, moi[:8], 8)), 12)
	la("không có đợt nào không vỡ", dc.gop_ds_dot(None, None, 8), [])
	# soan(): ngày có đợt Huỷ thì đợt mới mang mã -2; ngày có đợt Nháp thì dùng lại đúng đợt đó.
	tao = []

	class DocMoi(types.SimpleNamespace):
		def is_new(self):
			return True

		def insert(self, **k):
			tao.append(self.ma)

		def set(self, k, v):
			setattr(self, k, v)

		def append(self, k, v):
			getattr(self, k).append(types.SimpleNamespace(**v))

	def chay(cua_ngay):
		with um.patch.object(fr, "get_all", lambda dt_, **k: [fr._dict(x) for x in cua_ngay] if dt_ == dc.DT else [], create=True), \
				um.patch.object(fr, "new_doc", lambda dt_: DocMoi(dong=[], flags=types.SimpleNamespace()), create=True), \
				um.patch.object(dc, "dung_dong", lambda nd, tru_ma=None: []), um.patch.object(dc, "_ghi_chu_dot_truoc", lambda ds, ma: {}), \
				um.patch.object(dc, "_so_du_tk_chi", lambda: None), um.patch.object(fr.session, "user", "uyen"):
			return dc.soan("2026-12-14")

	chay([{"name": "DC-26-12-14", "trang_thai": "Huy"}])
	la("đợt cũ đã huỷ: soạn lại ra đợt mới mã -2", tao, ["DC-26-12-14-2"])
	tao.clear()
	chay([])
	la("ngày chưa có đợt: mã gốc", tao, ["DC-26-12-14"])
	nhap = _dot()
	nhap.is_new, nhap.save, nhap.flags = (lambda: False), (lambda **k: tao.append("luu")), types.SimpleNamespace()
	with um.patch.object(fr, "get_all", lambda dt_, **k: [fr._dict(name="DC-26-12-14", trang_thai="Huy"), fr._dict(name="DC-26-12-14-2", trang_thai="Nhap")] if dt_ == dc.DT else [], create=True), \
			um.patch.object(fr, "get_doc", lambda dt_, ten, **k: tao.append("mo:" + ten) or nhap), \
			um.patch.object(dc, "_ghi_dong", lambda d, x: None), um.patch.object(dc, "_dat_tong", lambda d: None), \
			um.patch.object(dc, "dung_dong", lambda nd, tru_ma=None: []), um.patch.object(dc, "_ghi_chu_dot_truoc", lambda ds, ma: {}), \
			um.patch.object(dc, "_so_du_tk_chi", lambda: None):
		tao.clear()
		dc.soan("2026-12-14")
	la("ngày có đợt nháp: mở đúng đợt nháp đó rồi lưu, không tạo đợt mới", tao, ["mo:DC-26-12-14-2", "luu"])


# Bảy dòng máy chủ trả về cho phép đọc dòng đợt (đã nối trạng thái APP): tên dòng nói ca.
DONG_GIU_THU = [
	{"dot": "DC-A", "ngay_dot": D(2026, 12, 10), "trang_thai": "Nhap", "hoa_don": "PI-NHAP-CHON", "so_tra": 50, "co_the_tra": 100, "hen_dot": None, "ho_so_app": "", "tt_app": None},
	{"dot": "DC-A", "ngay_dot": D(2026, 12, 10), "trang_thai": "Nhap", "hoa_don": "PI-NHAP-0", "so_tra": 0, "co_the_tra": 100, "hen_dot": None, "ho_so_app": "", "tt_app": None},
	{"dot": "DC-B", "ngay_dot": D(2026, 12, 10), "trang_thai": "Da chot", "hoa_don": "PI-APP-NHAP", "so_tra": 50, "co_the_tra": 100, "hen_dot": None, "ho_so_app": "APP.1", "tt_app": "Nhap"},
	{"dot": "DC-B", "ngay_dot": D(2026, 12, 10), "trang_thai": "Da chot", "hoa_don": "PI-APP-GUI", "so_tra": 50, "co_the_tra": 100, "hen_dot": None, "ho_so_app": "APP.2", "tt_app": "Cho ke toan"},
	{"dot": "DC-B", "ngay_dot": D(2026, 12, 10), "trang_thai": "Da chot", "hoa_don": "PI-APP-HUY", "so_tra": 50, "co_the_tra": 100, "hen_dot": None, "ho_so_app": "APP.3", "tt_app": "Huy"},
	{"dot": "DC-C", "ngay_dot": D(2026, 12, 20), "trang_thai": "Cho giam doc", "hoa_don": "PI-CHO-GD", "so_tra": 30, "co_the_tra": 30, "hen_dot": None, "ho_so_app": "", "tt_app": None},
	{"dot": "DC-D", "ngay_dot": D(2026, 12, 20), "trang_thai": "Da duyet", "hoa_don": "PI-DANG-LAP", "so_tra": 30, "co_the_tra": 30, "hen_dot": None, "ho_so_app": "APP.4", "tt_app": "Nhap"},
]


@ca("v711 Codex #647: dòng đợt còn giữ kế hoạch khi APP sinh từ đợt còn ở Nháp; APP đã gửi duyệt, huỷ hay đợt huỷ thì thôi giữ; một nguồn cho dự chi và Lịch dự chi")
def _dong_con_giu():
	bang = [
		("đợt nháp, chưa APP", "Nhap", "", None, True), ("đợt chờ kế toán, chưa APP", "Cho ke toan", "", None, True),
		("đợt chờ giám đốc, chưa APP", "Cho giam doc", "", None, True), ("đợt đã duyệt đang lập APP, chưa APP", "Da duyet", "", None, True),
		("đợt đã chốt, dòng không APP (số trả 0)", "Da chot", "", None, False), ("đợt huỷ, chưa APP", "Huy", "", None, False),
		("đợt đã chốt, APP nháp", "Da chot", "APP.1", "Nhap", True), ("đợt đã duyệt lập dở, APP nháp", "Da duyet", "APP.1", "Nhap", True),
		("APP chờ kế toán (phan_bo_app giữ)", "Da chot", "APP.1", "Cho ke toan", False), ("APP chờ giám đốc", "Da chot", "APP.1", "Cho giam doc", False),
		("APP đã duyệt lệnh tiền", "Da chot", "APP.1", "Da duyet", False), ("APP đã thanh toán", "Da chot", "APP.1", "Da thanh toan", False),
		("APP huỷ", "Da chot", "APP.1", "Huy", False), ("APP bị từ chối", "Da chot", "APP.1", "Tu choi", False),
		("APP không còn (mất bản ghi)", "Da chot", "APP.1", None, False), ("đợt huỷ, APP nháp", "Huy", "APP.1", "Nhap", False),
	]
	for ten, tt, app, tt_app, mong in bang:
		la(ten, dc.dong_con_giu(tt, app, tt_app), mong)
	ghi = []

	def sql(q, *a, **k):
		ghi.append((q, a))
		return [fr._dict(r) for r in DONG_GIU_THU]

	from vagabond import lich_du_chi as ldc
	with um.patch.object(fr.db, "sql", sql):
		giu = dc.dong_dot_giu()
		la("giữ: nháp đang chọn, nháp số 0, APP nháp của đợt đã chốt, chờ giám đốc, đang lập dở", [r["hoa_don"] for r in giu],
			["PI-NHAP-CHON", "PI-NHAP-0", "PI-APP-NHAP", "PI-CHO-GD", "PI-DANG-LAP"])
		la("một hoá đơn một đợt: chỉ dòng số trả > 0, gồm cả dòng APP nháp", dc._hd_trong_dot_khac("DC-X"),
			{"PI-NHAP-CHON": "DC-A", "PI-APP-NHAP": "DC-B", "PI-CHO-GD": "DC-C", "PI-DANG-LAP": "DC-D"})
		la("Lịch dự chi đọc đúng cùng nguồn", [r["hoa_don"] for r in ldc._dot_dong()], [r["hoa_don"] for r in giu])
	q, a = ghi[0]
	dung("câu đọc nối trạng thái APP và lấy cả đợt Đã chốt", "tabVagabond Ho So TT" in q and dc.TT_DA_CHOT in a[0][0] and a[0][2] == dc.APP_NHAP)
	la("truyền mã đợt cần bỏ qua", ghi[1][1][0][1], "DC-X")
	ghi.clear()
	with um.patch.object(fr.db, "sql", sql):
		dc.dong_dot_giu("DC-X", ["PI-B", "PI-A", "PI-A", ""])
		la("lọc theo hoá đơn: danh sách rỗng thì không đọc gì", (dc.dong_dot_giu("DC-X", []), len(ghi)), ([], 1))
	dung("lọc theo hoá đơn: thêm điều kiện và truyền đúng danh sách, bỏ trùng, bỏ rỗng", "d.hoa_don in %s" in ghi[0][0] and ghi[0][1][0][3] == ("PI-A", "PI-B"))


@ca("v711 Codex #647 (đúng ca Codex nêu): hoá đơn 100, chọn trả 50 đợt 10/12; giám đốc duyệt, APP ở Nháp thì lịch VẪN 50 ngày 10/12 và 50 ngày 20/12, không quay về 100 hôm nay")
def _lich_giu_ke_hoach_khi_app_nhap():
	from vagabond import lich_du_chi as ldc
	hd_no = [{"hoa_don": "PI-1", "ncc": "NCC-A", "ten_ncc": "Nhà A", "co_the_tra": 100, "han": D(2026, 12, 1)}]

	def lich(dot_dong):
		muc = ldc.ghep_muc(D(2026, 12, 3), D(2027, 1, 7), hd_no, dot_dong, [], [], [], set())
		return sorted((str(x["ngay"]), x["nguon"], int(x["so_tien"])) for x in muc)

	truoc = [{"dot": "DC-26-12-10", "ngay_dot": D(2026, 12, 10), "trang_thai": "Cho giam doc", "hoa_don": "PI-1", "so_tra": 50, "co_the_tra": 100, "hen_dot": None}]
	mong = [("2026-12-10", "dot", 50), ("2026-12-20", "may", 50)]
	la("trước duyệt: 50 ngày 10/12, 50 dời đợt 20/12", lich(truoc), mong)
	# Sau duyệt: đợt Đã chốt, dòng đã gắn APP, APP còn Nháp. dong_dot_giu vẫn trả dòng này.
	sau = [dict(r, trang_thai="Da chot", ho_so_app="APP.1", tt_app="Nhap") for r in truoc]
	with um.patch.object(fr.db, "sql", lambda q, *a, **k: [fr._dict(r) for r in sau]):
		doc = ldc._dot_dong()
	la("sau duyệt, APP nháp: lịch giữ nguyên kế hoạch đã duyệt", lich(doc), mong)
	# APP đã gửi duyệt: dòng đợt thôi giữ, phần 50 nằm trong APP (app_song) và hd_no đã trừ 50.
	gui = [dict(r, trang_thai="Da chot", ho_so_app="APP.1", tt_app="Cho ke toan") for r in truoc]
	with um.patch.object(fr.db, "sql", lambda q, *a, **k: [fr._dict(r) for r in gui]):
		la("APP đã gửi duyệt: dòng đợt thôi giữ, không đếm hai lần", ldc._dot_dong(), [])
	# Không có dòng giữ (hành vi lỗi Codex chỉ ra): cả 100 bị đề xuất lại theo hạn, quá hạn nên xếp hôm nay.
	la("đối chứng: mất dòng giữ thì lịch quay về 100 hôm nay", lich([]), [("2026-12-03", "may", 100)])


@ca("#793 Gỡ cấn: Dự chi báo tiền đã chi còn cấn được theo nhà cung cấp, đọc từ bộ đối chiếu lõi (Codex #821: cả cọc neo đơn mua)")
def _tra_truoc_chua_noi():
	loc, goi = [], []

	def get_all(dt_, filters=None, **k):
		loc.append((dt_, filters, k.get("distinct")))
		return [fr._dict(company="CTY-GIA", party="NCC-A", paid_to="331-GIA"), fr._dict(company="CTY-GIA", party="NCC-A", paid_to="331-GIA"),
			fr._dict(company="CTY-GIA", party="NCC-B", paid_to="331-GIA"), fr._dict(company="CTY-GIA", party="NCC-B", paid_to=None)]

	def con(cty, ncc, tk):
		goi.append((cty, ncc, tk))
		return {"NCC-A": [("APP-GIA-2", 100000.4), ("APP-GIA-3", 50000.2)], "NCC-B": [("APP-GIA-9", 7000.0)]}[ncc]
	with um.patch.object(fr, "get_all", get_all), um.patch.object(dc, "phieu_con_can_duoc", con):
		ra = dc.tra_truoc_chua_noi({"NCC-A", "NCC-B", "", None})
		rong = dc.tra_truoc_chua_noi(set())
	la("gộp theo nhà", ra, {"NCC-A": {"tien": 150000.6, "phieu": ["APP-GIA-2", "APP-GIA-3"]},
		"NCC-B": {"tien": 7000.0, "phieu": ["APP-GIA-9"]}})
	la("mỗi nhóm công ty, nhà, tài khoản đối chiếu một lần", goi, [("CTY-GIA", "NCC-A", "331-GIA"), ("CTY-GIA", "NCC-B", "331-GIA")])
	la("rỗng không đọc", (rong, len(loc)), ({}, 1))
	f = loc[0][1]
	la("không lọc theo ô chưa phân bổ của phiếu (cọc neo đơn mua có ô này bằng 0)",
		(loc[0][0], f["docstatus"], f["payment_type"], f["party_type"], f["party"], "unallocated_amount" in f, loc[0][2]),
		("Payment Entry", 1, "Pay", "Supplier", ["in", ["NCC-A", "NCC-B"]], False, True))


@ca("#793 phieu_con_can_duoc: chỉ dòng Payment Entry còn tiền của bộ đối chiếu lõi, không giới hạn 50 dòng")
def _phieu_con_can_duoc():
	class _Rec(dict):
		def get_unreconciled_entries(self):
			self.payments = [fr._dict(reference_type="Payment Entry", reference_name="APP-GIA-2", amount=3000000),
				fr._dict(reference_type="Payment Entry", reference_name="APP-GIA-2", amount=1000),
				fr._dict(reference_type="Journal Entry", reference_name="JV-GIA", amount=5000),
				fr._dict(reference_type="Payment Entry", reference_name="APP-GIA-1", amount=0)]
	r = _Rec()
	with um.patch.object(fr, "new_doc", lambda dt_: r, create=True):
		ra = dc.phieu_con_can_duoc("CTY-GIA", "NCC-A", "331-GIA")
	la("đúng phiếu, cộng dòng", ra, [("APP-GIA-2", 3001000.0)])
	la("bỏ giới hạn và đúng tài khoản", (r.invoice_limit, r.payment_limit, r.receivable_payable_account, r.party_type), (0, 0, "331-GIA", "Supplier"))
