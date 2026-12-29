"""v1214 (anh Việt 29/12/2026 "xử hết lỗi sự cố trong màn hôm nay giám đốc đi em"): mỗi ca là một lỗi đã đọc thấy trên site.

Số đo 29/12: "Khách muốn mua chưa chốt" 160 mà chỉ khoảng 14 khách còn dở; thông báo đẩy hỏng 52 lần một ngày (Edge trên
Windows); bản tin cập nhật không vào nhóm Zalo; vài vận đơn cũ báo lỗi mãi; điền đơn mua ngã vì dòng hoá đơn không có mã.
Dữ liệu trong ca là dữ liệu giả.
"""

import datetime
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

frappe = gia_lap()
from vagabond import co_hoi as C  # noqa: E402
from vagabond import co_hoi_thuan as T  # noqa: E402
from vagabond import hom_nay_gd_thuan as G  # noqa: E402
from vagabond import suc_khoe_thuan as S  # noqa: E402
from vagabond import ten_hang_ncc as N  # noqa: E402
from vagabond import thong_bao as B  # noqa: E402
from vagabond import van_don as V  # noqa: E402
from vagabond import zalo_phat_hanh as Z  # noqa: E402

BG = datetime.datetime(2026, 12, 14, 15, 0)


def _ra(chu, nguon="Trang hoặc Pancake"):
	return {"chieu": "Ra", "nguon": nguon, "noi_dung": chu}


@ca("v1214 khách đã trả tiền: đọc lời tiệm xác nhận, không tin lời khách, trợ lý, câu chưa hay khi")
def _tien():
	xin, nhan = _ra("Dạ em gửi chị link thông tin thanh toán ạ"), _ra("Dạ em cảm ơn chị, bên em đã nhận được thanh toán ạ")
	la("tin máy báo thành công", T.da_mua_xong([_ra("Thanh toán thành công cho đơn hàng 123 bằng thẻ")]), True)
	la("xin tiền rồi nhận tiền", T.da_mua_xong([xin, nhan]), True)
	la("nhận rồi lại gửi link cho đơn khác", T.da_mua_xong([nhan, xin]), False)
	la("mới gửi link", T.da_mua_xong([xin]), False)
	la("khách nói đã chuyển, tiệm chưa xác nhận", T.da_mua_xong([dict(nhan, chieu="Vào")]), False)
	la("tin gửi lỗi, khách chưa nhận", T.da_mua_xong([dict(nhan, trang_thai="Lỗi")]), False)
	la("trợ lý không xác nhận tiền", T.da_mua_xong([dict(nhan, nguon="Trợ lý")]), False)
	for chu in ("Em chưa nhận được chuyển khoản ạ", "Sau khi thanh toán thành công chị nhắn em nhé", "Nếu đã nhận được thanh toán em sẽ báo",
			"Dạ em đã nhận được ảnh chị gửi ạ", "Dạ em cảm ơn chị ạ", "", None):
		la("không phải lời báo tiền về: %s" % chu, T.da_mua_xong([_ra(chu)]), False)
	import unicodedata
	la("chữ gõ kiểu tổ hợp vẫn đọc ra", T.da_mua_xong([_ra(unicodedata.normalize("NFD", nhan["noi_dung"]))]), True)


@ca("v1214 Codex #1232: khách mua lần hai trong cùng hội thoại là cơ hội mới, đơn và tiền lần trước không đóng nó")
def _lan_hai():
	def t(gio, chu, chieu="Ra"):
		return {"chieu": chieu, "nguon": "Trang hoặc Pancake", "noi_dung": chu, "luc": BG + datetime.timedelta(hours=gio)}

	don = [BG]
	link, nhan = "Link thông tin thanh toán của đơn", "Tiệm đã nhận được thanh toán"
	la("có đơn, gửi link ngay sau đó", T.da_mua_xong([t(0.1, link)], don), True)
	la("có đơn, đã trả, khách cảm ơn", T.da_mua_xong([t(0.1, link), t(1, nhan), t(2, "Cảm ơn tiệm nhé", "Vào")], don), True)
	la("đã trả rồi tiệm gửi link lần mới", T.da_mua_xong([t(0.1, link), t(1, nhan), t(1.5, link)], don), False)
	la("chưa báo tiền, hôm sau gửi link mới", T.da_mua_xong([t(0.1, link), t(26, link)], don), False)
	la("khách hỏi mua thêm, tiệm trả lời rồi im", T.da_mua_xong([t(1, nhan), t(20, "Mình muốn đặt thêm một bánh", "Vào"), t(21, "Dạ còn bánh ạ")], don), False)
	la("lần hai cũng lên đơn", T.da_mua_xong([t(1, nhan), t(20, "Mình muốn đặt thêm một bánh", "Vào"), t(21.1, link)], don + [BG + datetime.timedelta(hours=21)]), True)
	la("hỏi mua trước khi lên đơn không tính là lần sau", T.da_mua_xong([t(-1, "Cho mình đặt bánh", "Vào")], don), True)
	la("không đơn, không tin", T.da_mua_xong([], []), False)
	# Chính các mẫu máy đang gửi (Codex #1232: tin nhan_tien có số tiền chen giữa bị hiểu là đang xin tiền).
	from vagabond import tin_tu_dong_thuan as TD

	def mau(ma):
		chu = TD.mau(ma)[7]
		for o, v in TD.MAU_THU.items():
			chu = chu.replace(o, v)
		return chu.replace("[anh/chị]", "Quý khách")

	la("chỉ có tin báo đã nhận tiền", T.da_mua_xong([t(3, mau("nhan_tien"))]), True)
	for ma in TD.MA:
		la("đơn còn hiệu lực, 3 giờ sau có tin mẫu " + ma, T.da_mua_xong([t(3, mau(ma))], don), ma not in ("qr", "the", "form"))
	la("đã trả rồi huỷ, không còn đơn", T.da_mua_xong([t(1, nhan), t(3, mau("huy_don"))]), False)
	la("huỷ đơn cũ, còn đơn mới", T.da_mua_xong([t(-1, nhan), t(3, mau("huy_don"))], don), True)
	# Rà QA-1120 trên #1232: hỏi giờ giao và kể lại đơn cũ thì vẫn là đã mua; "đặt lại" là lần mua mới.
	for cau in ("Còn bao nhiêu phút nữa bánh tới?", "Bao nhiêu lâu nữa giao ạ", "Chờ thêm 10 phút nhé", "Hôm qua mình đặt 2 hộp sao chưa thấy",
			"Mình đã đặt bánh lúc sáng", "Cho mình đặt lại giờ giao", "Mình muốn đặt lại lịch giao", "Cho mình lấy lại hoá đơn"):
		la("vẫn đã mua: " + cau, T.da_mua_xong([t(1, nhan), t(20, cau, "Vào"), t(20.1, "Dạ vâng")], don), True)
	for cau in ("Cho mình đặt lại y như hôm qua nhé", "Mua lại hộp hôm trước", "Hôm qua mình đặt 2 hộp ngon quá, cho đặt thêm 1 hộp",
			"Hộp này bao nhiêu vậy", "Mình lấy thêm 2 ổ", "Còn bánh không shop"):
		la("lần mua mới: " + cau, T.da_mua_xong([t(1, nhan), t(20, cau, "Vào"), t(20.1, "Mấy giờ lấy ạ?")], don), False)


@ca("v1214 Codex #1232: đơn đã huỷ ở chứng từ nguồn mà huy_luc còn trống thì không phải đã mua, cả chat này lẫn chat khác")
def _huy():
	from vagabond import hop_thu_don
	ds = [frappe._dict(ma_don="A", gui_luc="2026-12-14 08:00:00"), frappe._dict(ma_don="B", gui_luc="2026-12-14 08:30:00")]
	hoi = []
	with um.patch.object(frappe, "get_all", lambda dt, **k: ds if dt == "Vagabond Don Hop Thu" else []), \
			um.patch.object(hop_thu_don, "da_huy", lambda d, **k: hoi.append(d.ma_don) or d.ma_don == "A"):
		la("chỉ còn đơn B", C._don_chat_con([]), ["2026-12-14 08:30:00"])
		la("khách có đơn B ở chat khác", C._da_mua({"khach": "KH-MAU"}, "2026-12-14 07:00:00"), True)
		ds.pop()
		la("chỉ còn đơn đã huỷ", C._da_mua({"khach": "KH-MAU"}, "2026-12-14 07:00:00"), False)
	dung("có hỏi chứng từ nguồn", "A" in hoi)


def _chay_xong(don=(), tin=(), ht=None):
	loc = {}

	def lay(dt, filters=None, **k):
		loc[dt] = filters
		return list(tin)

	ch = {"quy_tac": "m01_chat", "doi_tuong": "HT-MAU1", "su_kien_luc": "2026-12-14 09:00:00"}
	cong = lambda d, days=0, hours=0, seconds=0: d + datetime.timedelta(days=days, hours=hours, seconds=seconds)  # noqa: E731
	with um.patch.object(frappe, "get_all", lay), um.patch.object(frappe.db, "get_value", lambda *a, **k: ht), \
			um.patch.object(C, "_don_chat_con", lambda l: loc.__setitem__("don", l) or list(don)), \
			um.patch.object(C, "add_to_date", cong), um.patch.object(C, "get_datetime", T.ngay_gio):
		return C._chat_da_xong(ch, BG), loc


@ca("v1214 chat đã xong: có đơn của đúng hội thoại, đã trả tiền trước khi im, hay quá giờ kênh cho nhắn; chưa rõ thì giữ")
def _xong():
	fb = {"kenh": "facebook", "khach_nhan_cuoi": BG - datetime.timedelta(hours=7)}
	la("còn trong giờ, chưa trả tiền: giữ", _chay_xong(ht=fb)[0], (False, ""))
	kq, loc = _chay_xong(don=["2026-12-14 08:00:00"], ht=fb)
	la("đã lên đơn cho hội thoại này", kq, (True, ""))
	dung("đúng hội thoại, không lấy đơn của chat khác", ["hoi_thoai", "=", "HT-MAU1"] in loc["don"])
	kq, loc = _chay_xong(tin=[_ra("Thanh toán thành công cho đơn hàng 9")], ht=fb)
	la("đã trả tiền", kq, (True, ""))
	dung("chỉ đọc tin trong 72 giờ trước lúc im", ["luc", ">=", datetime.datetime(2026, 12, 11, 9, 0)] in loc["Vagabond Tin Nhan"])
	cu = BG - datetime.timedelta(hours=25)
	la("Facebook quá 24 giờ", _chay_xong(ht=dict(fb, khach_nhan_cuoi=cu))[0], (False, "quá giờ kênh chat cho nhắn lại"))
	la("Zalo 25 giờ vẫn nhắn được", _chay_xong(ht={"kenh": "zalo", "khach_nhan_cuoi": cu})[0], (False, ""))
	la("không rõ khách nhắn lúc nào: giữ", _chay_xong(ht={"kenh": "facebook", "khach_nhan_cuoi": None})[0], (False, ""))
	la("form, đơn web không xét ở đây", C._chat_da_xong({"quy_tac": "m01_web"}, BG), (False, ""))


@ca("v1214 lượt quét tự đóng khách đã trả tiền và khách hết giờ nhắn; đơn huỷ bên Pancake không phải bị từ chối")
def _dong():
	doi = []
	ds = [{"name": "CH-%d" % i, "quy_tac": "m01_chat", "doi_tuong": "HT-%d" % i, "su_kien_luc": "2026-12-14 09:00:00", "trang_thai": "Mở"} for i in (1, 2, 3)]
	xong = {"CH-1": (True, ""), "CH-2": (False, "quá giờ kênh chat cho nhắn lại"), "CH-3": (False, "")}
	with um.patch.object(C, "_doc_het", lambda *a, **k: ds), um.patch.object(C, "_da_mua", lambda c, s: False), \
			um.patch.object(C, "_cho_tien", lambda c, s: False), um.patch.object(C, "_nguon_doi", lambda c: ""), \
			um.patch.object(C, "_chat_da_xong", lambda c, bg: xong[c["name"]]), \
			um.patch.object(C, "_doi_tt", lambda ten, tt, kq, *a, **k: doi.append((ten, kq)) or True):
		C._dong_het(BG, {}, {})
	la("đóng đúng hai việc", doi, [("CH-1", "Khách đã mua"), ("CH-2", "Hết điều kiện: quá giờ kênh chat cho nhắn lại")])
	moc = BG - datetime.timedelta(hours=72)
	w = {"trang_thai": "Da huy", "ly_do": "pancake_da_huy", "modified": "2026-12-14 10:00:00"}
	la("huỷ bên Pancake không mở việc", T.web_bi_tu_choi(w, moc)[0], False)
	la("Pancake từ chối vẫn mở việc", T.web_bi_tu_choi(dict(w, ly_do="pancake_tu_choi"), moc)[0], True)
	from vagabond import doi_chieu_don_web
	dung("đúng mã nơi ghi đang dùng", doi_chieu_don_web.LY_DO_HUY in T.MA_NGUOI_HUY)
	with um.patch.object(frappe.db, "get_value", lambda *a, **k: "pancake_da_huy"):
		la("việc cũ đã mở cũng tự đóng", C._nguon_doi({"quy_tac": "m01_web", "doi_tuong": "DW-1"}), "đơn đã huỷ trên Pancake")


@ca("v1214 ô số chỉ đọc bị Frappe ghi 0 là để trống: im 4 giờ mới tính, trần 2 lần")
def _so_0():
	with um.patch.object(frappe.db, "sql", lambda *a, **k: [("co_hoi_gio_im", "0"), ("co_hoi_tran", "0"), ("co_hoi_dung_khan", "0")]):
		cd = C._cai_dat()
	la("mặc định", (T.so_nguyen(cd["co_hoi_gio_im"], T.GIO_IM_MAC_DINH), T.so_nguyen(cd["co_hoi_tran"], T.TRAN_MAC_DINH)), (4, 2))
	la("ô khác giữ nguyên", cd["co_hoi_dung_khan"], "0")
	with um.patch.object(frappe.db, "sql", lambda *a, **k: [("co_hoi_gio_im", "6")]):
		la("số đã đặt giữ nguyên", C._cai_dat()["co_hoi_gio_im"], "6")


@ca("v1214 Khách muốn mua chưa chốt nằm ở Sales, không ở Marketing")
def _bo_phan():
	la("thẻ", [(b["ma"], [d["ma"] for d in b["dong"]]) for b in G.bo_phan({"co_hoi": 3})], [("sales", ["co_hoi"])])


class _Tl:
	def __init__(self, ma, headers=None):
		self.status_code, self.headers = ma, headers or {}


class _Loi(Exception):
	def __init__(self, ma=None, headers=None):
		super().__init__("Push failed: %s Bad 404" % ma)
		self.response = _Tl(ma, headers) if ma else None


WIN, APPLE = "https://wns2-gia.notify.windows.com/w/?token=BIMATGIA", "https://web.push.apple.com/BIMATGIA"


@ca("v1214 thông báo tới Edge trên Windows: không gửi ttl 0 (WNS trả 400), máy khác giữ như cũ; nhật ký không lộ địa chỉ máy")
def _day():
	la("Windows mặc định", B.tuy_chon_day(WIN), {"ttl": 60, "headers": {"X-WNS-Cache-Policy": "cache"}})
	la("Windows giữ 30 phút", B.tuy_chon_day(WIN, 30), {"ttl": 1800, "headers": {"Urgency": "high", "X-WNS-Cache-Policy": "cache"}, "timeout": 10})
	la("Apple như cũ", (B.tuy_chon_day(APPLE), B.tuy_chon_day(APPLE, 5)), ({}, {"ttl": 300, "headers": {"Urgency": "high"}, "timeout": 10}))
	la("tên giống mà khác miền", B.tuy_chon_day("https://notify.windows.com.gia.test/x"), {})
	la("máy đã gỡ app", (B.xet_loi_day(_Loi(410), "a")[0], B.xet_loi_day(_Loi(404), "a")[0]), ("tat", "tat"))
	viec, td, loi = B.xet_loi_day(_Loi(400, {"X-WNS-Error-Description": "Ttl value conflicts"}), B.may_chu_day(WIN))
	dung("400 không bị hiểu là 404 dù lời có số đó", viec == "hong")
	dung("nói máy chủ nào, mã, lý do", "windows.com" in td and "400" in loi and "Ttl value conflicts" in loi)
	dung("không lộ địa chỉ riêng của máy", "BIMATGIA" not in td + loi)
	la("bận, mất mạng: lỗi tạm", (B.xet_loi_day(_Loi(503), "a")[0], B.xet_loi_day(OSError("x"), "a")[0]), ("tam", "tam"))
	from vagabond.loi_gian import la_dong_gian
	dung("lỗi hỏng thật ghi thưa, lỗi tạm thì không", la_dong_gian(td) and not la_dong_gian(B.xet_loi_day(_Loi(503), "a")[1]))


@ca("v1214 gui(): mỗi máy một tuỳ chọn riêng, một máy hỏng không chặn máy khác và chỉ ghi một dòng")
def _gui():
	import sys
	import types

	goi, ghi, tat = [], [], []

	def webpush(subscription_info, **k):
		goi.append((subscription_info["endpoint"], k.get("ttl")))
		if len(goi) == 1:
			raise _Loi(400)

	ds = [{"name": "DK-1", "endpoint": WIN, "khoa_p256dh": "a", "khoa_auth": "b"}, {"name": "DK-2", "endpoint": APPLE, "khoa_p256dh": "a", "khoa_auth": "b"}]
	cd = types.SimpleNamespace(get_password=lambda *a, **k: "x")
	from vagabond import loi_gian
	with um.patch.dict(sys.modules, {"pywebpush": types.SimpleNamespace(webpush=webpush)}), um.patch.object(B, "_ds_dang_ky", lambda u: ds), \
			um.patch.object(B, "_cai_dat", lambda: cd), um.patch.object(B, "dang_khoa_rieng", lambda r: "tot"), um.patch.object(B, "_khoa_vapid", lambda r: "k"), \
			um.patch.object(frappe.db, "set_value", lambda *a, **k: tat.append(a)), \
			um.patch.object(loi_gian, "ghi", lambda td, nd, **k: ghi.append((td, nd))):
		kq = B.gui("nv@vi-du.test", "a", "b")
	la("máy sau vẫn nhận", (kq, goi), ({"gui": 1}, [(WIN, 60), (APPLE, None)]))
	la("một dòng, không tắt đăng ký", (len(ghi), tat), (1, []))
	dung("nêu đăng ký để tìm người", "DK-1" in ghi[0][1])


@ca("v1214 bản tin phát hành: dừng khi thấy bản tin của bản đang chạy, chỉ đọc từ lúc bản lên site")
def _phat_hanh():
	doc = []

	def lay(so):
		doc.append(so)
		return [so] * 100

	la("thấy ở trang 2 thì thôi", len(Z.gom_trang(lay, du=lambda ds: 2 in ds)), 200)
	la("không đọc trang 3", doc, [1, 2])
	hong = False
	try:
		Z.gom_trang(lay, du=lambda ds: False)
	except ValueError:
		hong = True
	dung("không thấy mà vẫn quá trần: báo, không lặng lẽ bỏ", hong)
	la("bản lên 10 giờ trước", round(Z.lui_tu_deploy(datetime.timedelta(hours=10)) * 24, 3), 12.0)
	la("bản lên 9 ngày, hay không biết: 3 ngày", (Z.lui_tu_deploy(datetime.timedelta(days=9)), Z.lui_tu_deploy(None)), (3.0, 3))
	la("giờ máy lệch về sau không ra số âm", round(Z.lui_tu_deploy(datetime.timedelta(hours=-1)) * 24, 3), 2.0)


@ca("v1214 vận đơn cũ Pancake không trả nữa: ghi thưa kèm mã; Pancake bận lúc đọc đơn cũ thì bỏ; đơn hôm nay vẫn ghi ngay")
def _van_don():
	nay, cu, ban = {"ma_don": "1", "loi": "x"}, {"ma_don": "2", "qua_han": True, "tam": False}, {"ma_don": "3", "qua_han": True, "tam": True}
	la("chia", V.loi_can_ghi([nay, cu, ban, dict(ban, qua_han=False)]), ([nay, dict(ban, qua_han=False)], [cu]))
	la("trống", V.loi_can_ghi(None), ([], []))
	la("lỗi tạm", [V.loi_tam_pancake(m) for m in (None, 429, 500, 404, 200)], [True, True, True, False, False])
	dung("không lộ địa chỉ gọi có khoá", "api_key" not in V.vi_sao_khong_doc(None, OSError("https://x?api_key=GIA")) + V.vi_sao_khong_doc(200, KeyError("api_key")))
	la("mã và câu của app", (V.vi_sao_khong_doc(404, ValueError("a")), V.vi_sao_khong_doc(200, ValueError("thiếu ngày giao"))), ("Pancake trả mã 404", "thiếu ngày giao"))


@ca("v1214 dòng hoá đơn không có mã món không làm ngã bước điền đơn mua")
def _ma_trong():
	loc = []
	with um.patch.object(frappe.db, "has_column", lambda *a: False, create=True), \
			um.patch.object(frappe, "get_all", lambda dt, filters=None, **k: loc.append(filters) or [frappe._dict(name="M1")]):
		la("bỏ mã trống", N._mon_song({None, "M2", "M1", ""}), {"M1"})
		la("toàn mã trống", N._mon_song({None}), set())
	la("chỉ hỏi mã thật", loc[0]["name"], ["in", ["M1", "M2"]])


@ca("v1214 Sức khoẻ hệ thống: chuyện vô hại không giữ thẻ mở mãi, nhiều bất thường vẫn báo; nêu tên loại tin thiếu nhóm")
def _suc_khoe():
	x = ("chu_ky_cqt: M-Invoice từ chối tải XML", BG)
	la("một dòng vô hại", S.gom_loi_lap([x]), {})
	la("từ 30 dòng là bất thường", list(S.gom_loi_lap([x] * S.NGUONG_LE)), ["chu_ky_cqt"])
	la("lẫn một lỗi lạ cùng nhóm thì vẫn báo", list(S.gom_loi_lap([x, ("chu_ky_cqt: hỏng lạ", BG)])), ["chu_ky_cqt"])
	la("nhẹ mà có việc phải làm thì vẫn báo", list(S.gom_loi_lap([("van_don: đơn cũ không đọc được từ Pancake", BG)])), ["van_don"])
	g = S.gom_loi_lap([("Zalo: chưa có nhóm nhận tin Tin giả B", BG), ("Zalo: chưa có nhóm nhận tin Tin giả A", BG)] * 2)
	dung("nêu tên, không lặp", "nên không ai nhận được: Tin giả A, Tin giả B (4 lần)" in S.loi_lap("kenh_zalo", g["kenh_zalo"])[1])
