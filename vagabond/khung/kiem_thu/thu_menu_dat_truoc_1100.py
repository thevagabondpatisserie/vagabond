# -*- coding: utf-8 -*-
"""v1100 (anh Việt chọn 27/12/2026): menu đặt trước theo tháng. Máy soạn từ bánh bán đều, quản lý
duyệt ở màn Kiểm bánh, web nhận ngày xa đúng theo menu đã duyệt, không xét vỏ trong tủ hôm nay.

Chạy hàm THẬT (menu_dat_truoc, dat_xa_web, ton_don_web.kiem, giu_ton_web.kiem_va_giu), chỉ thay tầng
Frappe bằng máy giả của ca 1096. Màn duyệt: hanh_vi/menu_dat_truoc_1100.js. Trang khách: ca 1c trong
hanh_vi/dat_xa_web_1096.mjs. Cơ sở dữ liệu thật: kiem_that/thu_menu_dat_truoc_1100.py.
"""
import json
from datetime import date, timedelta
from types import SimpleNamespace
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

gia_lap()
import frappe  # noqa: E402

if not hasattr(frappe.utils, "get_url"):
	frappe.utils.get_url = lambda *a, **k: "https://vagabond.test"

from vagabond import dat_xa_web as x  # noqa: E402
from vagabond import giu_ton_web as g  # noqa: E402
from vagabond import in_san_web as s  # noqa: E402
from vagabond import kenh_zalo as kz  # noqa: E402
from vagabond import menu_dat_truoc as m  # noqa: E402
from vagabond import nguoi_giu, tin_gop  # noqa: E402
from vagabond import ton_don_web as ton  # noqa: E402
from vagabond.khung.kiem_thu.thu_dat_xa_web_1096 import BTP, NAY, _don, _hang, _May, _node  # noqa: E402


def _cd(menu, **k):
	return json.dumps(dict({"den": "2027-01-31", "tran": 5, "menu": menu}, **k))


# Menu tháng 1: C12 (bánh cả hai cỡ hết vỏ) 2 cái, K12 3 cái; K16 còn vỏ nhưng không chọn.
MENU = {"2027-01": {"ma": {"C12": 2, "K12": 3}, "nguoi": "Người Thử", "luc": "2026-12-27 15:00:00", "lan": 1}}


# ------------------------------------------------------------ phần thuần

@ca("v1334 kỳ duyệt được: nửa tháng này khi còn từ 3 ngày nhận xa, và nửa tháng kế tiếp; ngày 15, 16, cuối tháng, tháng 2, sang năm")
def _ky():
	for nay, can in (((2026, 12, 31), ["2027-01-01"]), ((2027, 1, 1), ["2027-01-01", "2027-01-16"]), ((2027, 1, 9), ["2027-01-01", "2027-01-16"]),
			((2027, 1, 10), ["2027-01-16"]), ((2027, 1, 15), ["2027-01-16"]), ((2027, 1, 16), ["2027-01-16", "2027-02-01"]),
			((2027, 1, 25), ["2027-01-16", "2027-02-01"]), ((2027, 1, 26), ["2027-02-01"]), ((2027, 2, 22), ["2027-02-16", "2027-03-01"]), ((2027, 2, 23), ["2027-03-01"]), ((2026, 12, 16), ["2026-12-16", "2027-01-01"])):
		la("%s" % (nay,), m.ky_can(date(*nay)), can)
	la("ngày cuối kỳ", [m.ngay_dau_cuoi(k)[1].isoformat() for k in ("2027-01-01", "2027-01-16", "2027-02-16", "2028-02-16")], ["2027-01-15", "2027-01-31", "2027-02-28", "2028-02-29"])
	la("tên", [m.ten_ky("2027-01-01"), m.ten_ky("2027-02-16")], ["nửa đầu tháng 1/2027", "nửa sau tháng 2/2027"])


@ca("v1334 kỳ đã duyệt: menu duyệt trước bản này tính là nửa đầu; nửa sau chỉ khi có người duyệt nửa sau, không suy từ ngày cuối")
def _da_duyet():
	def d(ky, menu=MENU, **k):
		return m.da_duyet(x.chuan(_cd(menu, **dict({"den": "2027-01-15"}, **k))), ky)
	la("menu cũ, ngày cuối 15/01", (d("2027-01-01"), d("2027-01-16"), d("2027-02-01")), (True, False, False))
	la("ngày cuối kéo ngắn hơn nửa đầu thì nửa đầu vẫn là đã duyệt", d("2027-01-01", den="2027-01-07"), True)
	# Codex, PR 1350: bản cũ duyệt là tự dời ngày cuối tới 31/01 và không ghi `toi`.
	la("menu bản cũ tự mở tới 31/01: nửa sau vẫn chờ duyệt", d("2027-01-16", den="2027-01-31"), False)
	la("và 09/01 vẫn nhắc", m.can_nhac(x.chuan(_cd(MENU)), date(2027, 1, 9)), "2027-01-16")
	toi = {"2027-01": dict(MENU["2027-01"], toi="2027-01-31")}
	la("đã duyệt nửa sau rồi kéo ngắn lại thì không nhắc lại", d("2027-01-16", toi, den="2027-01-20"), True)
	la("ngày cuối xa mà tháng chưa có menu", d("2027-01-16", {}, den="2027-01-31"), False)
	ch = x.chuan(_cd(MENU, den="2027-01-15"))
	la("link cũ chỉ có tháng mở nửa chưa duyệt", [m.tim_ky(k, ch, date(2027, 1, 5)) for k in ("2027-01", "2027-01-01", "2027-02", None)], ["2027-01-16", "2027-01-01", None, None])
	la("link cũ khi đã duyệt cả hai nửa", m.tim_ky("2027-01", x.chuan(_cd(toi)), date(2027, 1, 5)), "2027-01-01")


@ca("v1100 số gợi ý: ngày bán nhiều quyết định, ít nhất 2, không quá trần chung; chưa bán thì 0")
def _so():
	la("chưa bán", m.goi_y_so([], 5), 0)
	la("mỗi ngày 1 cái", m.goi_y_so([1] * 9, 5), 2)
	la("một ngày đột biến 30 không kéo số lên", m.goi_y_so([1, 2, 2, 2, 2, 3, 3, 3, 3, 3, 3, 30], 9), 3)
	la("bán nhiều thì theo trần", m.goi_y_so([9] * 20, 5), 5)
	la("trần chung 1", m.goi_y_so([9] * 20, 1), 1)


def _ngay(so_ngay, moi_ngay=1, cach=1, lui=1):
	return {(NAY - timedelta(days=lui + i * cach)).isoformat(): moi_ngay for i in range(so_ngay)}


@ca("v1100 soạn menu: bánh bán đều được chọn sẵn dù hết vỏ, bánh ngưng bán hay bán ít thì để tắt, cỡ bán ít để 0, mã cũ trùng cỡ không hiện")
def _soan():
	mon = [("K12", "Bánh Kem, size 12cm", "/k.jpg"), ("K16", "Bánh Kem, size 16cm", ""), ("K16CU", "Bánh Kem, size 16cm", ""), ("K20", "Bánh Kem, size 20cm", ""),
		("C12", "Bánh Cũ, size 12cm", ""), ("I12", "Bánh Ít, size 12cm", "")]
	ban = {"K12": _ngay(20, 3), "K16": _ngay(3), "K20": _ngay(2), "C12": _ngay(20, 4, lui=22), "I12": _ngay(7)}
	ds = m.soan(mon, ban, None, 5, NAY)
	la("thứ tự và chọn sẵn", [(b["ten"], b["deu"], b["chon"]) for b in ds], [("Bánh Kem", 1, 1), ("Bánh Cũ", 0, 0), ("Bánh Ít", 0, 0)])
	la("bánh Kem: từng cỡ", [(z["ma"], z["so"], z["ban"]) for z in ds[0]["sizes"]], [("K12", 3, 60), ("K16", 2, 3), ("K20", 0, 2)])
	la("ảnh", ds[0]["anh"], "/k.jpg")
	la("bánh tắt vẫn có số gợi ý để bật lại", ds[1]["sizes"][0]["goi_y"], 4)
	ds = m.soan(mon, ban, {"C12": 7, "K16CU": 1}, 5, NAY)
	la("đã duyệt thì theo số đã duyệt, không theo máy", {z["ma"]: z["so"] for b in ds for z in b["sizes"]}, {"K12": 0, "K16": 0, "K16CU": 1, "K20": 0, "C12": 7, "I12": 0})
	la("lần bán cuối đúng 21 ngày trước vẫn là bán đều", m.soan([mon[4]], {"C12": _ngay(8, lui=21)}, None, 5, NAY)[0]["deu"], 1)
	# Bán đều mà cỡ nào cũng dưới 3 ngày: giữ cỡ bán nhiều ngày nhất, không ra bánh trống.
	nhieu = [("N%d" % i, "Bánh Nhiều, size %dcm" % i, "") for i in (12, 14, 16, 18, 20)]
	la("không ra bánh trống", m.soan(nhieu, {n[0]: _ngay(2, lui=1 + 2 * i) for i, n in enumerate(nhieu)}, None, 5, NAY)[0]["chon"], 1)


@ca("v1100 trần từng tháng: tháng đã duyệt theo menu, tháng chưa duyệt theo trần chung cho bánh còn vỏ; trần 0 hay trống ngày cuối thì menu cũng đóng")
def _tran():
	tat = {"C12": "Cũ", "K12": "Kem", "K16": "Kem"}
	co = {"K12": "Kem", "K16": "Kem"}
	ch = x.chuan(_cd(MENU, den="2027-02-10"))
	nhan = x.tran_theo_thang(tat, co, ch, NAY)
	la("bảng tháng", {k: v["thang"] for k, v in nhan.items()}, {"C12": {"2027-01": 2}, "K12": {"2026-12": 5, "2027-01": 3, "2027-02": 5}, "K16": {"2026-12": 5, "2027-02": 5}})
	la("trần một ngày", [x.tran_ngay(nhan, a, date(2027, *b)) for a, b in (("C12", (1, 5)), ("C12", (2, 5)), ("K16", (1, 5)), ("LA", (1, 5)))], [2, 0, 0, 0])
	la("số còn lấy trần của đúng tháng", x.bang_ngay(nhan, {"2026-12-31": {"K12": 1}, "2027-01-05": {"K12": 1}, "2027-02-02": {"K12": 9}})["K12"],
		{"2026-12-31": 4, "2027-01-05": 2, "2027-02-02": 0})
	for k in ({"tran": 0}, {"den": ""}):
		la("đóng %s" % k, x.tran_theo_thang(tat, co, x.chuan(_cd(MENU, **k)), NAY), {})
	xa = {"den": "2027-01-02", "so_ngay": 3, "ma": {"A": {"2027-01-01": 0}, "B": {"2027-01-01": 0, "2027-01-02": 0}}, "thang": {"A": {"2027-01": 2}, "B": {"2027-01": 2}}}
	la("số cao nhất: tháng 12 không nhận nên không tính là còn", [x.con_cao_nhat(xa, k) for k in ("A", "B", "LA")], [2, 0, 0])


@ca("v1100 kiểm menu trước khi ghi: mã lạ, số sai, menu trống thì từ chối; số 0 không lưu")
def _kiem():
	la("sạch", m.kiem_menu({"A": "3", "B": 0}, {"A", "B"}), {"A": 3})
	for so in ({"LA": 1}, {"A": "-1"}, {"A": 51}, {"A": "2.5"}, {"A": ""}, {"A": None}, {"A": 0}, {}, [], None):
		nem("từ chối %r" % (so,), lambda so=so: m.kiem_menu(so, {"A", "B"}), x.LoiDatXa)


@ca("v1334 lịch nhắc: từ 7 ngày trước nửa tháng mới, ba ngày một lần, duyệt rồi thì thôi; web đang đóng ngày xa thì không nhắc")
def _nhac():
	def n(nay, **k):
		return m.can_nhac(x.chuan(_cd(k.pop("menu", {}), **dict({"den": "2027-01-15"}, **k))), date(*nay))
	t12 = {"2026-12": dict(MENU["2027-01"], toi="2026-12-31")}
	la("nửa tháng đang chạy mà chưa duyệt thì nhắc luôn", n((2026, 12, 24)), "2026-12-16")
	la("8 ngày trước", n((2026, 12, 24), menu=t12), None)
	la("7 ngày trước", n((2026, 12, 25), menu=t12), "2027-01-01")
	la("đã nhắc hôm trước", n((2026, 12, 26), menu=t12, nhac={"2027-01-01": "2026-12-25"}), None)
	la("đủ ba ngày", n((2026, 12, 28), nhac={"2027-01-01": "2026-12-25"}), "2027-01-01")
	la("đã duyệt nửa đầu: 08/01 chưa nhắc nửa sau", n((2027, 1, 8), menu=MENU), None)
	la("09/01 nhắc nửa sau", n((2027, 1, 9), menu=MENU), "2027-01-16")
	la("ngày cuối đã qua vẫn nhắc để mở tiếp", n((2027, 1, 17), menu=MENU), "2027-01-16")
	la("đã duyệt nửa sau", n((2027, 1, 12), menu={"2027-01": dict(MENU["2027-01"], toi="2027-01-31")}), None)
	la("sang nửa mới mà chưa duyệt vẫn nhắc", n((2027, 1, 2)), "2027-01-01")
	la("web đóng", [n((2026, 12, 28), tran=0), n((2026, 12, 28), den="")], [None, None])


@ca("v1334 lời nhắc nói vì sao phải duyệt: ngày khách bị chặn, hoặc bánh hết BTP không đặt được")
def _loi():
	sau = m.loi_nhac(x.chuan(_cd(MENU, den="2027-01-15")), "2027-01-16")
	dung("dùng lại menu nửa đầu: %s" % sau, "giữ sẵn" in sau[0] and "tới hết ngày 15/01" in sau[1])
	mo = m.loi_nhac(x.chuan(_cd(MENU)), "2027-01-16")
	dung("ngày cuối đã tới 31/01: nói web đang theo menu nửa đầu: %s" % mo, "tới hết ngày 31/01 theo menu nửa đầu" in mo[1] and "BTP" not in mo[1])
	dau = m.loi_nhac(x.chuan(_cd({}, den="2027-01-31")), "2027-01-01")
	dung("máy soạn: %s" % dau, "bán đều" in dau[0] and "hết BTP" in dau[1])


# ------------------------------------------------------------ cửa nhận đơn, cửa giữ hàng

@ca("v1100 khách đặt theo menu: bánh hết vỏ nhưng có trong menu thì nhận đúng số, bánh còn vỏ mà không chọn thì không nhận; ba ngày tới không đổi")
def _cua():
	may = _May(cd=_cd(MENU), don=[_don("2027-01-05", 1, ma="C12")])
	la("C12 còn 1: nhận và giữ", may.chay(g.kiem_va_giu, _hang("C12", 1), "2027-01-05"), ([], {"dong": {"C12": 1}, "da_dem": False}))
	dung("C12 đặt 2: còn 1", "còn 1 cái" in may.chay(g.kiem_va_giu, _hang("C12", 2), "2027-01-05")[0][0])
	dung("K16 không trong menu", "còn 0 cái" in may.chay(g.kiem_va_giu, _hang("K16", 1), "2027-01-05")[0][0])
	dung("31/12 chưa có menu: C12 hết vỏ không nhận, K16 nhận", "còn 0 cái" in may.chay(g.kiem_va_giu, _hang("C12", 1), "2026-12-31")[0][0]
		and not may.chay(g.kiem_va_giu, _hang("K16", 5), "2026-12-31")[0])
	la("cửa ngoài cùng số", (may.chay(ton.kiem, _hang("C12", 1), "2027-01-05"), "còn 1 cái" in may.chay(ton.kiem, _hang("C12", 2), "2027-01-05")[0]), ([], True))
	la("cửa ngoài: bánh không trong menu tháng 1", may.chay(ton.kiem, _hang("K16", 1), "2027-01-05"),
		["Bánh Kem, size 16cm chưa nhận đặt trước cho ngày 05/01/2027. Quý khách vui lòng chọn ngày nhận khác."])
	w = may.chay(x.cho_web, BTP, NAY)
	la("thẻ web cùng số", (w["ma"]["C12"], w["thang"]["C12"], w["thang"]["K16"]), ({"2027-01-05": 1}, {"2027-01": 2}, {"2026-12": 5}))
	la("màn Kiểm bánh thấy tình trạng", [(t["thang"], t["duyet"], t["so_co"], t["nguoi"]) for t in may.chay(x.cho_man, BTP, NAY)["menu"]], [("2027-01-01", 1, 2, "Người Thử")])
	# Menu vừa duyệt trong lúc khách gửi đơn: cửa giữ hàng đọc có khoá nên theo menu mới.
	moi = _May(cd=lambda vet, khoa: _cd(MENU) if khoa else _cd({}))
	dung("theo menu mới", "còn 0 cái" in moi.chay(g.kiem_va_giu, _hang("K16", 1), "2027-01-05")[0][0])


@ca("v1100 bản in sẵn cho Google: số từng tháng như trang khách")
def _in():
	import datetime
	dm = s.danh_muc({"banh": {}, "chi_hien": 1, "dat_truoc": {"xa": {"den": "2027-01-31", "tran": 5}, "nhom": [{"ten": "CANDLE", "sizes": [
		{"cm": 12, "ma": "BAWC00139", "gia": 1, "con": 2, "con_mai": 0, "con_xa": 0, "xa_ngay": {"2027-01-02": 1}, "xa_thang": {"2027-01": 2}}]}]}})
	la("31/12, 01/01, 02/01", [s._so_dat_truoc(dm, "BAWC00139", i, datetime.datetime(2026, 12, 27, 10)) for i in (4, 5, 6)], [0, 2, 1])


# ------------------------------------------------------------ xem, duyệt, nhắc

def _goi(may, ham, *a, vai=("Sales Manager",), ghi=None, vet=None, nay=NAY):
	"""Chạy một cửa của màn với quyền `vai`; `ghi` gom các lần ghi cài đặt, `vet` gom vết và tin."""
	from vagabond import btp

	ghi = [] if ghi is None else ghi
	vet = [] if vet is None else vet

	class _Vet:
		def __init__(self, d):
			self.d = d

		def insert(self, **k):
			vet.append(self.d["content"])

	def nem_loi(cau, *x, **k):
		raise RuntimeError(cau)
	with patch.object(frappe, "get_roles", lambda *x: list(vai), create=True), patch.object(btp, "BEP_EMAILS", set()), \
			patch.object(frappe.db, "set_single_value", lambda dt, o, v: ghi.append((dt, o, json.loads(v))), create=True), \
			patch.object(frappe, "get_doc", lambda d: _Vet(d), create=True), patch.object(frappe.db, "get_value", lambda *x, **k: "Người Duyệt", create=True), \
			patch.object(frappe.db, "commit", lambda: vet.append("commit"), create=True), patch.object(btp, "bang_btp", lambda: "bang"), \
			patch.object(frappe, "throw", nem_loi, create=True), patch.object(frappe, "PermissionError", PermissionError, create=True), \
			patch.object(m, "_ban", lambda ma, nay: {"C12": _ngay(20, 2)}):
		def chay():
			with patch.object(ton, "hom_nay", lambda: nay):
				return ham(*a)
		return may.chay(chay)


@ca("v1100 xem menu: chưa duyệt thì máy soạn, có bánh hết vỏ, không có bánh sỉ và bánh mùa; người không đủ vai không xem được")
def _xem():
	r = _goi(_May(), m.xem, "2027-01")
	la("đầu màn", (r["thang"], r["ten"], r["duyet"], r["luc"], r["den"], r["dong"]), ("2027-01-01", "nửa đầu tháng 1/2027", 0, "", "2027-01-15", 0))
	la("các mã", sorted(z["ma"] for b in r["banh"] for z in b["sizes"]), ["C12", "C16", "K12", "K16"])
	la("bánh hết vỏ mà bán đều được chọn sẵn", [(b["ten"], b["chon"]) for b in r["banh"]], [("Bánh Cũ", 1), ("Bánh Kem", 0)])
	la("đang đóng ngày xa thì màn nói rõ", _goi(_May(cd=_cd({}, tran=0)), m.xem, "2027-01")["dong"], 1)
	nem("nhân viên bán hàng", lambda: _goi(_May(), m.xem, "2027-01", vai=("Sales User",)), RuntimeError)
	nem("tháng chưa mở", lambda: _goi(_May(), m.xem, "2027-02"), RuntimeError)
	nem("không có tháng", lambda: _goi(_May(), m.xem, None), RuntimeError)


@ca("v1100 duyệt: ghi đúng menu dưới khoá, giữ trần và menu tháng khác, ngày cuối dời tới hết nửa tháng nhưng không lùi; bỏ menu tháng đã qua")
def _duyet():
	ghi, vet = [], []
	cu = {"2026-11": MENU["2027-01"], "2026-12": MENU["2027-01"]}
	may = _May(cd=_cd(cu, den="2027-01-10", nhac={"2027-01-01": "2026-12-26"}))
	la("trả bảng mới", _goi(may, m.duyet, "2027-01-01", '{"C12": "4", "K12": 0}', "", ghi=ghi, vet=vet), "bang")
	dt, o, d = ghi[0]
	la("đúng ô", (dt, o, len(ghi)), ("Vagabond Settings", x.O_CAI_DAT, 1))
	la("nội dung", (d["den"], d["tran"], sorted(d["menu"]), d["menu"]["2027-01"]["ma"], d["menu"]["2027-01"]["nguoi"], d["nhac"]),
		("2027-01-15", 5, ["2026-12", "2027-01"], {"C12": 4}, "Người Duyệt", {}))
	la("đọc lại được", x.chuan(json.dumps(d))["menu"]["2027-01"]["ma"], {"C12": 4})
	dung("đọc cài đặt có khoá, không đọc thường", "cai_dat_khoa" in may.vet and "cai_dat" not in may.vet)
	dung("có vết, có commit: %s" % vet, "tháng 1/2027: 1 cỡ bánh" in vet[0] and vet[-1] == "commit")
	for den, can in (("2027-02-10", "2027-02-10"), ("", "2027-01-15")):
		ghi = []
		_goi(_May(cd=_cd({}, den=den)), m.duyet, "2027-01-01", '{"C12": 4}', "", ghi=ghi)
		la("ngày cuối từ %r" % den, ghi[0][2]["den"], can)


@ca("v1100 duyệt bị từ chối thì không ghi gì: sai vai, người khác vừa duyệt, web đang đóng, dữ liệu hỏng, mã ngoài bảng BTP")
def _tu_choi():
	ghi = []
	for ten, may, a, vai in (
			("sai vai", _May(), ("2027-01-01", '{"C12": 1}', ""), ("Sales User",)),
			("người khác vừa duyệt", _May(cd=_cd(MENU)), ("2027-01-01", '{"C12": 1}', ""), ("Sales Manager",)),
			("web đang đóng", _May(cd=_cd({}, tran=0)), ("2027-01-01", '{"C12": 1}', ""), ("Sales Manager",)),
			("dữ liệu hỏng", _May(), ("2027-01-01", "{", ""), ("Sales Manager",)),
			("bánh sỉ", _May(), ("2027-01-01", '{"BAWS01": 1}', ""), ("Sales Manager",)),
			("bánh mùa", _May(), ("2027-01-01", '{"NOEL": 1}', ""), ("Sales Manager",)),
			("tháng đã qua", _May(), ("2026-11-01", '{"C12": 1}', ""), ("Sales Manager",)),
			("khoá chỉ có tháng", _May(), ("2027-01", '{"C12": 1}', ""), ("Sales Manager",))):
		nem(ten, lambda may=may, a=a, vai=vai: _goi(may, m.duyet, *a, vai=vai, ghi=ghi), RuntimeError)
	la("chưa ghi gì", ghi, [])
	_goi(_May(cd=_cd(MENU)), m.duyet, "2027-01-01", '{"C12": 1}', 1, ghi=ghi)
	la("đúng bản đang xem thì sửa được", ghi[0][2]["menu"]["2027-01"]["ma"], {"C12": 1})
	# Codex, PR 1082: đồng hồ giả đứng yên, hai lần duyệt cùng một giây, màn cũ vẫn phải bị từ chối.
	sau = _May(cd=json.dumps(ghi[0][2]))
	nem("màn cũ, cùng một giây", lambda: _goi(sau, m.duyet, "2027-01-01", '{"C12": 5}', 1, ghi=ghi), RuntimeError)
	la("không ghi thêm", len(ghi), 1)
	la("màn mới xem được số lần để sửa tiếp", _goi(sau, m.xem, "2027-01")["lan"], 2)


@ca("v1334 mở tiếp nửa sau: có sẵn menu nửa đầu, ngày cuối tới hết tháng, web nhận cả tháng theo menu mới; bấm lại bằng màn cũ thì từ chối")
def _nua_sau():
	nay, cd = date(2027, 1, 10), _cd(MENU, den="2027-01-15", nhac={"2027-01-16": "2027-01-09"})
	r = _goi(_May(cd=cd), m.xem, "2027-01-16", nay=nay)
	la("chưa duyệt, dùng lại menu", (r["duyet"], r["co_menu"], r["lan"], r["den"]), (0, 1, 1, "2027-01-31"))
	la("số nửa đầu", {z["ma"]: z["so"] for b in r["banh"] for z in b["sizes"]}, {"C12": 2, "C16": 0, "K12": 3, "K16": 0})
	ghi = []
	_goi(_May(cd=cd), m.duyet, "2027-01-16", '{"C12": 4}', 1, ghi=ghi, nay=nay)
	d = ghi[0][2]
	la("ghi", (d["den"], d["menu"]["2027-01"]["ma"], d["menu"]["2027-01"]["toi"], d["menu"]["2027-01"]["lan"], d["nhac"]), ("2027-01-31", {"C12": 4}, "2027-01-31", 2, {}))
	sau = json.dumps(d)
	la("không còn chờ", (m.can_nhac(x.chuan(sau), nay), _May(cd=sau).chay(m.con_cho, "2027-01-16")), (None, False))
	nem("màn cũ", lambda: _goi(_May(cd=sau), m.duyet, "2027-01-16", '{"C12": 9}', 1, nay=nay), RuntimeError)


@ca("v1100 đổi ngày cuối và trần ở nút Đổi không làm mất menu đã duyệt")
def _giu_menu():
	from vagabond import btp

	ghi = []
	_goi(_May(cd=_cd(MENU, nhac={"2027-02": "2026-12-27"})), btp.luu_web_nhan_xa, "2027-01-20", 4, ghi=ghi)
	d = ghi[0][2]
	la("còn đủ", (d["den"], d["tran"], d["menu"], d["nhac"]), ("2027-01-20", 4, {"2027-01": dict(MENU["2027-01"], toi="")}, {"2027-02": "2026-12-27"}))


@ca("v1100 nhắc: gửi người giữ mảng, không vào nhóm, link mở thẳng menu; ghi được tin mới tính là đã nhắc; đã duyệt thì bỏ tin đang chờ")
def _gui_nhac():
	import sys

	import vagabond

	tin, ghi = [], []
	gia = SimpleNamespace(link_app=lambda: "https://app.vi-du.vn")
	with patch.dict(sys.modules, {"vagabond.nhan_su": gia}), patch.object(vagabond, "nhan_su", gia, create=True):
		for tra in (None, ["ZL-1"]):
			with patch.object(kz, "bao_hoac_ghi_loi", lambda *a, tra=tra, **k: tin.append((a, k)) or tra):
				_goi(_May(), m.nhac_duyet, ghi=ghi, nay=date(2026, 12, 28))
			la("số lần ghi mốc nhắc", len(ghi), 1 if tra else 0)
		with patch.object(kz, "bao_hoac_ghi_loi", lambda *a, **k: tin.append(1)):
			la("đã duyệt: không gửi", _goi(_May(cd=_cd(MENU)), m.nhac_duyet, nay=date(2026, 12, 28)), None)
	la("chỉ hai lượt gửi", len(tin), 2)
	a, k = tin[0]
	la("link", k["link"], "https://app.vi-du.vn/kiem-banh?menu=2027-01-01")
	la("người nhận", (k["mang"], k["vao_nhom"], k["ma_tin"]), ("bh_menu_web", 0, "bh_menu_dat_truoc"))
	la("mốc", (ghi[0][2]["nhac"], ghi[0][2]["menu"], ghi[0][2]["den"]), ({"2027-01-01": "2026-12-28"}, {}, "2027-01-31"))
	dung("mảng, mã tin, loại gom, điều kiện đều đã khai", k["mang"] in nguoi_giu.MANG and k["ma_tin"] in kz.TIN and k["ma_tin"] in tin_gop.LOAI_CUA_MA
		and kz.DIEU_KIEN[k["kiem"]] == "vagabond.menu_dat_truoc.con_cho")
	la("còn chờ hay không", [_May(cd=c).chay(m.con_cho, k) for c, k in ((_cd({}), "2027-01-01"), (_cd(MENU), "2027-01-01"), (_cd({}), "2027-01"), (_cd(MENU), "2027-01"))], [True, False, True, False])


@ca("v1100 màn duyệt menu chạy thật trong node: soạn sẵn, tích, tìm, chọn tất cả, duyệt, link mở thẳng")
def _man():
	_node("menu_dat_truoc_1100.js", " 0 ca hong")


@ca("v1100 ô số ở nút Đổi và menu khai theo luật ô số, không dùng type number (Codex, PR 1082)")
def _o_so():
	import os

	from vagabond.khung.kiem_thu.thu_o_so_1085 import o_so_chua_khai

	goc = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
	with open(os.path.join(goc, "trang", "kiem-banh.js"), encoding="utf-8") as f:
		ma = f.read()
	dau, cuoi = ma.index("/* ---------- v1096 (anh Việt chọn"), ma.index("/* ---------- v646 Refill ---------- */")
	la("ô số chưa khai", o_so_chua_khai(ma[dau:cuoi]), [])
	dung("không còn type number", 'type="number"' not in ma[dau:cuoi])
	la("đếm được hai ô", ma[dau:cuoi].count("data-khong-ngan="), 2)
