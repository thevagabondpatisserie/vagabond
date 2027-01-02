"""Ca kiểm #793: Sức khoẻ hệ thống trên Hôm nay của giám đốc (đợt 2).

Tầng khung kiểm mọi phép quyết định nghĩa (bảy trạng thái khác nhau, gộp sự cố theo khoá, vòng đời
mở, nặng lên, tự hết, tái phát, khi nào gắn nhãn Mới, không tô xanh khi chưa kiểm đủ) và lượt quét
chạy trên bảng sự cố giả trong bộ nhớ. Dữ liệu trong ca là dữ liệu giả.
"""

import re
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

frappe = gia_lap()
from vagabond import suc_khoe as S  # noqa: E402
from vagabond import suc_khoe_thuan as T  # noqa: E402

GOC = Path(__file__).resolve().parents[3]
LUC = datetime(2099, 3, 1, 10, 0, 0)


def _p(n):
	return LUC + timedelta(minutes=n)


@ca("#793 bảy trạng thái khác nhau; chỉ Bình thường tô xanh; tắt, thiếu nguồn, thiếu quyền không mở sự cố")
def _trang_thai():
	ds = [T.ON, T.LOI, T.CU, T.CHUA_CHAY, T.TAT, T.THIEU_NGUON, T.THIEU_QUYEN]
	la("bảy mã khác nhau", len(set(ds)), 7)
	la("bảy chữ khác nhau", len(set(T.CHU_TT[x] for x in ds)), 7)
	la("chỉ Bình thường màu xanh", [x for x in ds if T.MAU_TT[x] == "g"], [T.ON])
	la("sự cố chỉ từ lỗi, cũ, chưa chạy", [x for x in ds if T.la_su_co({"tt": x})], [T.LOI, T.CU, T.CHUA_CHAY])
	la("gộp nguồn lấy trạng thái xấu nhất", T.tom_nguon([T.quan_sat("a", T.ON), T.quan_sat("a", T.LOI, pham_vi="x"),
		T.quan_sat("b", T.TAT), T.quan_sat("b", T.THIEU_NGUON), T.quan_sat("c", T.ON)]),
		{"a": T.LOI, "b": T.THIEU_NGUON, "c": T.ON})


@ca("#793 khoá gộp: cùng nguồn, phạm vi, nguyên nhân là một sự cố; khác một trong ba là sự cố khác")
def _khoa():
	a = T.khoa("tac_vu_nen", "zalo.quet", "cu")
	la("cùng ba thứ (khác hoa thường, khoảng trắng)", T.khoa(" tac_vu_nen", "Zalo.quet ", "CU"), a)
	dung("khác phạm vi", T.khoa("tac_vu_nen", "zalo.gui", "cu") != a)
	dung("khác nguyên nhân", T.khoa("tac_vu_nen", "zalo.quet", "loi") != a)
	dung("khoá ngắn, không lộ phạm vi dài", len(a) <= 40)


@ca("#793 chu kỳ lịch chạy: lấy khoảng vắng lớn nhất, cron lạ không đoán")
def _chu_ky():
	la("*/5", T.chu_ky_phut("Cron", "*/5 * * * *"), 5)
	la("lệch phút 7,22,37,52", T.chu_ky_phut("Cron", "7,22,37,52 * * * *"), 15)
	la("8h và 20h vắng 12 tiếng", T.chu_ky_phut("Cron", "0 8,20 * * *"), 720)
	la("một lần mỗi ngày", T.chu_ky_phut("Cron", "30 23 * * *"), 1440)
	la("hằng tuần", T.chu_ky_phut("Cron", "7 9 * * 1"), 10080)
	la("ngày trong tháng", T.chu_ky_phut("Cron", "0 6 1 * *"), 44640)
	la("khung giờ 0-6", T.chu_ky_phut("Cron", "0 0-6 * * *"), 1080)
	la("Hourly", T.chu_ky_phut("Hourly"), 60)
	la("Daily Long", T.chu_ky_phut("Daily Long"), 1440)
	la("cron hỏng", T.chu_ky_phut("Cron", "x y"), None)
	la("tần suất lạ", T.chu_ky_phut("Mỗi khi rảnh"), None)
	la("trễ = hai chu kỳ cộng 10 phút", T.han_tre(15), 40)


@ca("#793 tác vụ nền: tắt, chưa chạy, cũ, lỗi chưa phục hồi, hỏng rồi chạy lại xong là bình thường")
def _tac_vu():
	g = {"frequency": "Cron", "cron_format": "*/15 * * * *", "creation": _p(-1000)}
	la("đã dừng trên Desk là tắt chủ động", T.danh_gia_tac_vu(dict(g, stopped=1, last_execution=_p(-5)), LUC), T.TAT)
	la("chạy 5 phút trước", T.danh_gia_tac_vu(dict(g, last_execution=_p(-5)), LUC), T.ON)
	la("40 phút là đúng hạn chót", T.danh_gia_tac_vu(dict(g, last_execution=_p(-40)), LUC), T.ON)
	la("41 phút là cũ", T.danh_gia_tac_vu(dict(g, last_execution=_p(-41)), LUC), T.CU)
	la("chưa chạy lần nào, tạo lâu rồi", T.danh_gia_tac_vu(dict(g, last_execution=None), LUC), T.CHUA_CHAY)
	la("chưa chạy, mới tạo: chưa kiểm được", T.danh_gia_tac_vu(dict(g, last_execution=None, creation=_p(-5)), LUC), T.THIEU_NGUON)
	la("lỗi sau lần xong", T.danh_gia_tac_vu(dict(g, last_execution=_p(-5), loi_cuoi=_p(-5), xong_cuoi=_p(-20)), LUC), T.LOI)
	la("lỗi chưa từng xong", T.danh_gia_tac_vu(dict(g, last_execution=_p(-5), loi_cuoi=_p(-5)), LUC), T.LOI)
	la("hỏng rồi chạy lại xong", T.danh_gia_tac_vu(dict(g, last_execution=_p(-5), loi_cuoi=_p(-20), xong_cuoi=_p(-5)), LUC), T.ON)
	la("cron không đọc được thì không đoán", T.danh_gia_tac_vu({"frequency": "Cron", "cron_format": "??", "last_execution": _p(-5)}, LUC), T.THIEU_NGUON)


@ca("#793 lỗi lặp: chỉ nhóm theo tên mô-đun, không lộ nội dung; một lần lẻ không thành sự cố")
def _loi_lap():
	la("tiêu đề mô-đun", T.nhom_loi("hom_nay_gd: đọc chỉ số hỏng"), "hom_nay_gd")
	la("tiêu đề có tên người, số", T.nhom_loi("Khách Nguyễn Văn A 0900000000"), "khac")
	la("tiêu đề mô-đun.hàm", T.nhom_loi("kenh_zalo.gui loi"), "kenh_zalo")
	la("trống", T.nhom_loi(None), "khac")
	dong = [("kenh_zalo: gửi hỏng", _p(-i)) for i in range(6)] + [("tro_ly: lỗi", _p(-1))] * 4 + [("Thư của khách ABC", _p(-2))] * 5
	g = T.gom_loi_lap(dong)
	la("nhóm từ 5 lần", sorted(g), ["kenh_zalo", "khac"])
	la("đếm và mốc", (g["kenh_zalo"]["so"], g["kenh_zalo"]["dau"], g["kenh_zalo"]["cuoi"]), (6, _p(-5), _p(0)))
	la("mức theo số", (T.muc_loi_lap(5), T.muc_loi_lap(30), T.muc_loi_lap(200)), (T.NHE, T.VUA, T.NANG))


@ca("v1061 lỗi lặp nói rõ chuyện gì: tin tiến độ và lời từ chối đúng luật không phải lỗi, lỗi khác nhau không cộng thành một lỗi, việc cần làm nói ai làm gì")
def _noi_ro():
	la("tin tiến độ, bấm nhầm không phải lỗi", T.gom_loi_lap([("Nhật ký: xuất rải 2099-03-01", LUC)] * 40 + [("Vagabond: xuất rải 2099-02-28", LUC)] * 40
		+ [("Máy đang tự kéo đơn Pancake (mỗi 5 phút). Chờ rồi bấm lại.", LUC)] * 9
		+ [("frappe.exceptions.PermissionError: Không được phép in tài liệu đã hủy", LUC)] * 9), {})
	le = [("Lỗi lẻ kiểu %s" % c, LUC) for c in "abcdefghijk"]
	la("11 lỗi khác nhau không thành một lỗi lặp 11 lần", T.gom_loi_lap(le), {})
	g = T.gom_loi_lap(le * 3)
	la("cả đống lỗi lẻ thì vẫn báo, nói là khác nhau", (g["khac"]["so"], g["khac"]["roi"], "33 lỗi lẻ khác nhau" in T.loi_lap("khac", g["khac"])[1]), (33, True, True))
	g = T.gom_loi_lap([("Đơn %d không đọc được" % i, LUC) for i in range(5)])
	la("cùng một kiểu trên năm chứng từ vẫn là lỗi lặp", (g["khac"]["so"], g["khac"]["roi"]), (5, False))
	dung("lời không lộ tiêu đề lạ", "Đơn" not in T.loi_lap("khac", g["khac"])[1])
	# Đúng thẻ người xem hỏi: XML hoá đơn mua một dòng giãn, trước ghi Ảnh hưởng bộ phận và "Báo kỹ thuật đọc Error Log".
	# v1214: chuyện vô hại chỉ còn mở sự cố khi từ NGUONG_LE dòng.
	g = T.gom_loi_lap([("chu_ky_cqt: M-Invoice từ chối tải XML", _p(-90))] * T.NGUONG_LE)
	la("lỗi đã biết, không ai phải làm gì", T.loi_lap("chu_ky_cqt", g["chu_ky_cqt"]), (T.NHE,
		"M-Invoice không cho tải tệp XML của hoá đơn mua, tệp gửi qua email vẫn vào (30 lần). Lần gần nhất 08:30 01/03.", T.KHONG_VIEC))
	g = T.gom_loi_lap([("Vagabond: phát hành trong ngày 2099-03-01", LUC), ("ban_hang tu ghi so: HDB-GIA-1", LUC), ("ban_hang tu ghi so: HDB-GIA-2", LUC),
		("ban_hang: hỏng lạ", LUC)])
	muc, anh, viec = T.loi_lap("ban_hang", g["ban_hang"])
	la("hoá đơn chưa ghi sổ: nặng, đếm riêng lỗi đã biết và chưa biết", (muc, "ghi sổ chưa được, nhịp sau máy thử lại (2 lần); 1 lỗi chưa rõ" in anh), (T.NANG, True))
	dung("việc cần làm nói ai làm, có cả phần chưa rõ", viec.startswith("Quản lý điểm bán") and viec.endswith(T.VIEC_KY_THUAT))
	la("một tờ bị từ chối chưa đủ ngưỡng lặp", sorted(g), ["ban_hang"])
	from vagabond.loi_gian import TIEN_TO_GIAN
	la("mọi lỗi giãn đều có lời riêng (trừ hết số dư AI, tin Pancake: để kỹ thuật)", [t for t in TIEN_TO_GIAN if T.chuyen_loi(t) is None],
		["mo_hinh_ai: het so du Anthropic", "pancake_tin: chưa lấy được tin", "pancake_tin: lỗi xử lý tin"])
	# Codex #1040: lỗi giãn chưa biết giữ mức Ảnh hưởng bộ phận dù cùng nhóm có thêm lỗi phụ đã biết.
	hai = [("pancake_tin: lỗi xử lý tin giả", LUC), ("pancake_tin: chưa lấy được tên khách giả", LUC)]
	la("một mình, rồi thêm lỗi phụ", [T.loi_lap("pancake_tin", T.gom_loi_lap(d)["pancake_tin"])[0] for d in (hai[:1], hai)], [T.VUA, T.VUA])
	ck = {c["ma"]: c["chu_tt"] for c in T.cho_man([], {"sao_luu": T.TAT}, LUC, LUC)["chua_kiem"]}
	la("sao lưu do Frappe Cloud giữ thì không ghi Đang tắt", ck["sao_luu"], "Cất ở kho ngoài")
	qs = S._nguon_loi_lap(LUC, [("Zalo: chưa có nhóm nhận tin Giả", LUC)])
	dung("máy kiểm dùng đúng phép này, không còn câu chung chung", "Chọn tin nhận" in qs[0]["hanh_dong"] and "Error Log" not in qs[0]["hanh_dong"] + qs[0]["anh_huong"])


@ca("#793 sao lưu: không đọc được thư mục là chưa kiểm được, không có tệp là không kiểm tại chỗ (v904), quá 26 giờ là cũ")
def _sao_luu():
	la("đọc hỏng", T.danh_gia_sao_luu(None, LUC, doc_duoc=False), T.THIEU_NGUON)
	# v904: Frappe Cloud cất bản sao lưu ở kho ngoài, thư mục site rỗng là bình thường: không mở sự cố.
	la("không có tệp", T.danh_gia_sao_luu(None, LUC), T.TAT)
	dung("không có tệp: không mở sự cố", not T.la_su_co({"tt": T.danh_gia_sao_luu(None, LUC)}))
	la("25 giờ", T.danh_gia_sao_luu(LUC - timedelta(hours=25), LUC), T.ON)
	la("27 giờ", T.danh_gia_sao_luu(LUC - timedelta(hours=27), LUC), T.CU)


@ca("#793 vòng đời: mở mới gắn Mới; lượt sau cùng kết quả giữ, không báo lại; nặng lên báo; tự hết; tái phát báo")
def _vong_doi():
	q = T.quan_sat("loi_lap", T.LOI, pham_vi="kenh_zalo", nguyen_nhan="kenh_zalo", muc=T.NHE, so=6)
	a, v = T.hop_nhat(None, q, _p(0))
	la("mở", (v, a["trang_thai"], a["muc"], a["so_lan_tai_phat"]), ("mo", T.MO, T.NHE, 0))
	dung("mới thì báo", T.nen_bao(v, None, a))
	a["muc_da_bao"] = a["muc"]
	b, v = T.hop_nhat(a, q, _p(15))
	la("lượt sau giữ, lần đầu không đổi", (v, b["lan_dau"], b["lan_cuoi"]), ("giu", _p(0), _p(15)))
	dung("giữ thì không báo", not T.nen_bao(v, a, b))
	q2 = dict(q, muc=T.VUA, so=40)
	c, v = T.hop_nhat(b, q2, _p(30))
	la("nặng lên", (v, c["muc"], c["so"]), ("nang", T.VUA, 40))
	dung("nặng lên thì báo", T.nen_bao(v, b, c))
	c["muc_da_bao"] = c["muc"]
	# Hai tiến trình cùng thấy nặng lên: tiến trình sau đọc bản đã báo mức này.
	c2, v2 = T.hop_nhat(dict(c, muc=T.NHE), q2, _p(31))
	dung("đã báo đúng mức này rồi thì không báo lại", not T.nen_bao(v2, dict(c, muc=T.NHE), c2))
	q_nhe = dict(q, muc=T.NHE)
	d, v = T.hop_nhat(c, q_nhe, _p(45))
	la("nhẹ đi thì hạ mức, không báo (v1061)", (v, d["muc"], T.nen_bao(v, c, d)), ("giu", T.NHE, False))
	d2, v2 = T.hop_nhat(d, q2, _p(50))
	la("nặng lại đúng mức đã báo: lên mức, không báo lần nữa", (v2, d2["muc"], T.nen_bao(v2, d, d2)), ("nang", T.VUA, False))
	e, v = T.tu_dong(d, True, _p(60))
	la("nguồn đọc được, khoá vắng: tự hết", (v, e["trang_thai"], e["het_luc"], e["can_xem"]), ("het", T.HET, _p(60), 0))
	dung("hết thì không báo", not T.nen_bao(v, d, e))
	f, v = T.hop_nhat(e, q, _p(120))
	la("tái phát", (v, f["trang_thai"], f["het_luc"], f["so_lan_tai_phat"], f["lan_dau"]), ("tai_phat", T.MO, None, 1, _p(120)))
	dung("tái phát thì báo", T.nen_bao(v, e, f))


@ca("#793 tự hết cần bằng chứng: nguồn thiếu, thiếu quyền, không có quan sát thì giữ mở; tắt chủ động thì đóng")
def _bang_chung():
	cu = {"trang_thai": T.MO, "khoa": "k"}
	la("không có quan sát", T.tu_dong(cu, T.nguon_doc_duoc([]), LUC), (cu, None))
	la("thiếu nguồn", T.tu_dong(cu, T.nguon_doc_duoc([T.quan_sat("ai", T.THIEU_NGUON)]), LUC), (cu, None))
	la("thiếu quyền", T.tu_dong(cu, T.nguon_doc_duoc([T.quan_sat("ai", T.THIEU_QUYEN)]), LUC), (cu, None))
	la("lẫn bình thường và thiếu nguồn vẫn giữ", T.tu_dong(cu, T.nguon_doc_duoc([T.quan_sat("ai", T.ON), T.quan_sat("ai", T.THIEU_NGUON)]), LUC), (cu, None))
	dung("bình thường thì đóng", T.tu_dong(cu, T.nguon_doc_duoc([T.quan_sat("ai", T.ON)]), LUC)[1] == "het")
	dung("tắt chủ động thì đóng", T.tu_dong(cu, T.nguon_doc_duoc([T.quan_sat("ai", T.TAT)]), LUC)[1] == "het")
	dung("nguồn còn sự cố khoá khác thì khoá này đóng", T.tu_dong(cu, T.nguon_doc_duoc([T.quan_sat("ai", T.LOI, pham_vi="x")]), LUC)[1] == "het")
	la("đã hết thì không đổi", T.tu_dong({"trang_thai": T.HET}, True, LUC), ({"trang_thai": T.HET}, None))


@ca("#793 cho màn: không bao giờ xanh khi còn nguồn chưa kiểm; máy kiểm ngừng là đỏ; bộ hẹn giờ tắt dựng dòng tại chỗ")
def _cho_man():
	tat_ca_on = {m: T.ON for m, _, _, _ in T.NGUON}
	k = T.cho_man([], tat_ca_on, _p(-5), LUC)
	la("mọi nguồn đã nối ổn nhưng còn nguồn chưa nối: xám", (k["tong"], k["chip"]), ("x", "Chưa kiểm đủ"))
	la("liệt kê đúng nguồn chưa nối", [c["ma"] for c in k["chua_kiem"]], [m for m, _, _ in T.CHUA_NOI])
	k = T.cho_man([], {"tac_vu_nen": T.ON}, _p(-5), LUC)
	dung("nguồn chưa có lượt nào nằm trong chưa kiểm", "ai" in [c["ma"] for c in k["chua_kiem"]])
	la("máy kiểm 50 phút chưa cập nhật: đỏ", (T.cho_man([], tat_ca_on, _p(-50), LUC)["tong"], T.cho_man([], tat_ca_on, _p(-50), LUC)["may_kiem"]), ("r", T.CU))
	la("máy kiểm chưa chạy: vàng", T.cho_man([], tat_ca_on, None, LUC)["tong"], "y")
	sc = [dict(T.hop_nhat(None, T.quan_sat("tac_vu_nen", T.CU, pham_vi="a.b", muc=T.VUA, so=1, anh_huong="x"), _p(-90))[0], can_xem=1),
		dict(T.hop_nhat(None, T.quan_sat("loi_lap", T.LOI, pham_vi="c", muc=T.NANG, so=300), _p(-10))[0])]
	k = T.cho_man(sc, tat_ca_on, _p(-5), LUC)
	la("nặng lên đầu, đỏ", (k["tong"], [d["ten"] for d in k["su_co"]]), ("r", ["Lỗi lặp lại trên máy chủ", "Tác vụ nền theo lịch"]))
	d = k["su_co"][1]
	la("dòng có đủ: bộ phận, số, tồn, mức, Mới", (d["bo_phan"], d["so"], d["ton"], d["chu_muc"], d["moi"]), ("Hệ thống", 1, "1 giờ", "Ảnh hưởng bộ phận", 1))
	la("đếm Mới", k["so_moi"], 1)
	k = T.cho_man([], tat_ca_on, _p(-5), LUC, hen_gio_tat=True)
	la("bộ hẹn giờ tắt: dòng nặng, đỏ, Mới", (k["tong"], k["su_co"][0]["ten"], k["su_co"][0]["moi"]), ("r", "Bộ hẹn giờ của site", 1))
	# Mô phỏng: nếu một ngày mọi nguồn đều đã nối và đều ổn thì mới xanh.
	cu, T.CHUA_NOI = T.CHUA_NOI, ()
	try:
		la("mọi nguồn đã nối và ổn mới xanh", T.cho_man([], tat_ca_on, _p(-5), LUC)["tong"], "g")
		la("một nguồn tắt chủ động thì không xanh", T.cho_man([], dict(tat_ca_on, ai=T.TAT), _p(-5), LUC)["tong"], "x")
	finally:
		T.CHUA_NOI = cu


class _Bang:
	"""Bảng sự cố giả trong bộ nhớ cho ap_luot (đường ghi thật kiểm ở ca bench)."""

	def __init__(self):
		self.ds = {}

	def doc(self, khoa):
		for ten, r in self.ds.items():
			if r["khoa"] == khoa:
				return dict(r, name=ten)
		return None

	def ghi(self, name, d, lich_su):
		name = name or "SC-%d" % (len(self.ds) + 1)
		r = dict(self.ds.get(name, {}), **{o: d.get(o) for o in S.O_BANG})
		r.setdefault("lich_su", [])
		if lich_su:
			r["lich_su"] = (r["lich_su"] + [lich_su])[-30:]
		self.ds[name] = r
		return name

	def get_all(self, dt, filters=None, fields=None, limit_page_length=None):
		ra = []
		for ten, r in self.ds.items():
			if r["trang_thai"] != filters.get("trang_thai"):
				continue
			if "name" in filters and ten not in filters["name"][1]:
				continue
			ra.append(frappe._dict(name=ten, khoa=r["khoa"], nguon=r["nguon"], pham_vi=r["pham_vi"]))
		return ra


def _luot(bang, gia, phut, chi_ten=None):
	cu = (S._doc_sc, S._ghi_sc, S.frappe.get_all)
	S._doc_sc, S._ghi_sc, S.frappe.get_all = bang.doc, bang.ghi, bang.get_all
	try:
		return S.ap_luot(S.doc_nguon(_p(phut), gia), _p(phut), chi_ten)
	finally:
		S._doc_sc, S._ghi_sc, S.frappe.get_all = cu


def _gia(tac_vu=None, loi=None, ai=None, sao_luu=None):
	return {"hen_gio": [T.quan_sat("hen_gio", T.ON)],
		"tac_vu": tac_vu if tac_vu is not None else [],
		"loi": loi if loi is not None else [],
		"ai": ai if ai is not None else {"bat": 0},
		"sao_luu": sao_luu if sao_luu is not None else [_p(-60)]}


def _viec(phut_cuoi, ten="vagabond.ca793.viec_gia"):
	return [{"name": ten, "method": ten, "frequency": "Cron", "cron_format": "*/15 * * * *", "stopped": 0,
		"last_execution": _p(phut_cuoi), "creation": _p(-5000)}]


@ca("#793 lượt quét trên bảng giả: tác vụ trễ mở một sự cố, quét lại không nhân đôi, chạy lại thì tự hết, trễ lần nữa là tái phát")
def _luot_quet():
	b = _Bang()
	kq = _luot(b, _gia(tac_vu=_viec(-60)), 0)
	la("mở một, gắn Mới", (kq["mo"], kq["moi"], len(b.ds)), (1, 1, 1))
	r = list(b.ds.values())[0]
	la("đúng phạm vi, trạng thái Số liệu cũ", (r["pham_vi"], r["tt"], r["can_xem"]), ("ca793.viec_gia", T.CU, 1))
	kq = _luot(b, _gia(tac_vu=_viec(-60)), 15)
	la("quét lại: giữ, không mở thêm, không Mới thêm", (kq["mo"], kq["giu"], kq["moi"], len(b.ds)), (0, 1, 0, 1))
	kq = _luot(b, _gia(tac_vu=_viec(28)), 30)
	la("chạy lại được: tự hết", (kq["het"], list(b.ds.values())[0]["trang_thai"]), (1, T.HET))
	kq = _luot(b, _gia(tac_vu=_viec(43)), 45)
	la("đã hết, quét tiếp không đổi", (kq["het"], kq["mo"]), (0, 0))
	kq = _luot(b, _gia(tac_vu=_viec(43)), 90)
	r = list(b.ds.values())[0]
	la("trễ lần nữa: tái phát trên CÙNG bản ghi", (kq["tai_phat"], kq["moi"], len(b.ds), r["so_lan_tai_phat"]), (1, 1, 1, 1))
	la("lịch sử giữ đủ lượt đổi", [x["viec"] for x in r["lich_su"]], ["mo", "het", "tai_phat"])
	b2 = _Bang()
	kq = _luot(b2, _gia(tac_vu=_viec(-60) + _viec(-60)), 0)
	la("hai quan sát cùng khoá trong một lượt: một sự cố, một lần đếm", (kq["mo"], kq["giu"], len(b2.ds)), (1, 0, 1))


@ca("#793 lượt quét: nguồn không đọc được thì giữ sự cố mở; chi_ten của ca không đóng sự cố ngoài ca")
def _luot_giu():
	b = _Bang()
	_luot(b, _gia(loi=[("kenh_zalo: gửi hỏng", _p(-i)) for i in range(6)]), 0)
	la("mở sự cố lỗi lặp", [r["pham_vi"] for r in b.ds.values()], ["kenh_zalo"])
	# Lượt sau: không đọc được Error Log (dong=None, đọc site hỏng giả lập bằng nguồn thiếu).
	cu = S._nguon_loi_lap
	S._nguon_loi_lap = lambda bay_gio, dong=None, moc_ban=None: [T.quan_sat("loi_lap", T.THIEU_NGUON)]
	try:
		kq = _luot(b, _gia(), 15)
	finally:
		S._nguon_loi_lap = cu
	la("thiếu nguồn: không tự hết", (kq["het"], list(b.ds.values())[0]["trang_thai"]), (0, T.MO))
	kq = _luot(b, _gia(), 30, chi_ten=[])
	la("ca truyền danh sách rỗng: không đóng bản ghi ngoài ca", (kq["het"], list(b.ds.values())[0]["trang_thai"]), (0, T.MO))
	kq = _luot(b, _gia(), 45)
	la("nguồn đọc được, hết lỗi: tự hết", (kq["het"], list(b.ds.values())[0]["trang_thai"]), (1, T.HET))


@ca("#793 AI: tắt trần là Đang tắt, chạm trần là sự cố, trần chưa đặt là chưa kiểm được")
def _ai():
	la("tắt", [q["tt"] for q in S._nguon_ai(LUC, {"bat": 0})], [T.TAT])
	la("bật chưa có phần trăm", [q["tt"] for q in S._nguon_ai(LUC, {"bat": 1, "phan_tram": None})], [T.THIEU_NGUON])
	la("80 phần trăm", [q["tt"] for q in S._nguon_ai(LUC, {"bat": 1, "phan_tram": 80})], [T.ON])
	q = S._nguon_ai(LUC, {"bat": 1, "phan_tram": 100})[0]
	la("chạm trần", (q["tt"], q["muc"], q["mo"]), (T.LOI, T.VUA, "HNGD"))


@ca("#793 nguồn và màn: phục hồi thử luôn ghi chưa kiểm được; câu chữ không gạch dài; lịch máy kiểm đã đăng ký; cửa da_xem có kiểm vai")
def _nguon_man():
	qs = S._nguon_sao_luu(LUC, [_p(-60)])
	la("sao lưu ổn, phục hồi thử chưa nối", [(q["nguon"], q["tt"]) for q in qs], [("sao_luu", T.ON), ("phuc_hoi_thu", T.THIEU_NGUON)])
	moi = (GOC / "vagabond/suc_khoe.py").read_text() + (GOC / "vagabond/suc_khoe_thuan.py").read_text()
	dung("không gạch dài", "\u2014" not in moi and "\u2013" not in moi)
	hooks = (GOC / "vagabond/hooks.py").read_text()
	dung("lịch 15 phút đã đăng ký", re.search(r'"7,22,37,52 \* \* \* \*".*vagabond\.suc_khoe\.quet', hooks) is not None)
	dung("không gửi tin ra ngoài", not re.search(r"zalo|sendmail|thong_bao|enqueue", (GOC / "vagabond/suc_khoe.py").read_text()))
	man = (GOC / "vagabond/public/js/bep/58-crm.js").read_text()
	dung("màn có mục Sức khoẻ hệ thống dưới Anh cần quyết", man.index("hngdChoAnh(c) +") < man.index("hngdSucKhoe(kq.suc_khoe)") < man.index("hngdBoPhan(kq.bo_phan)"))
	vai = []
	frappe.get_roles = lambda *a: vai
	try:
		da_chan = False
		try:
			S.da_xem()
		except Exception:
			da_chan = True
		dung("không vai giám đốc thì da_xem bị chặn", da_chan)
	finally:
		frappe.get_roles = lambda *a: ["System Manager"]


# ------------------------------------------------------------ Codex #798 vòng 1


@ca("#793 Codex #798: tác vụ chưa kiểm được giữ sự cố cũ của chính nó và nguồn không xanh; tác vụ khác chạy lại vẫn tự hết")
def _tac_vu_chua_kiem():
	b = _Bang()
	kq = _luot(b, _gia(tac_vu=_viec(-60, "vagabond.ca793.a") + _viec(-60, "vagabond.ca793.b")), 0)
	la("mở hai sự cố", kq["mo"], 2)
	viec2 = [dict(_viec(28, "vagabond.ca793.a")[0], cron_format="??")] + _viec(28, "vagabond.ca793.b")
	qs = S._nguon_tac_vu(_p(30), [dict(x) for x in viec2], {})
	la("cron hỏng: chưa kiểm được, đúng phạm vi", [(q["pham_vi"], q["tt"]) for q in qs if q["tt"] != T.ON], [("ca793.a", T.THIEU_NGUON)])
	la("nguồn không tô xanh", T.tom_nguon(qs)["tac_vu_nen"], T.THIEU_NGUON)
	kq = _luot(b, _gia(tac_vu=viec2), 30)
	la("a giữ mở (chưa có bằng chứng), b tự hết", (kq["het"], {r["pham_vi"]: r["trang_thai"] for r in b.ds.values()}),
		(1, {"ca793.a": T.MO, "ca793.b": T.HET}))
	# Phép thuần: thiếu nguồn ở phạm vi khác không chặn; thiếu nguồn của cả nguồn thì chặn mọi phạm vi.
	ds = [T.quan_sat("tac_vu_nen", T.THIEU_NGUON, pham_vi="ca793.a"), T.quan_sat("tac_vu_nen", T.ON)]
	la("phạm vi a không đọc được, b đọc được", (T.nguon_doc_duoc(ds, "ca793.a"), T.nguon_doc_duoc(ds, "Ca793.B ")), (False, True))
	la("thiếu nguồn chung chặn mọi phạm vi", T.nguon_doc_duoc([T.quan_sat("tac_vu_nen", T.THIEU_NGUON)], "ca793.b"), False)


@ca("#793 Codex #798: không đọc được nhật ký tác vụ là chưa kiểm được, sự cố lỗi đang mở không bị tự đóng")
def _nhat_ky_hong():
	b = _Bang()
	g = dict(_gia(tac_vu=_viec(-5)), nhat_ky={"vagabond.ca793.viec_gia": {"Failed": _p(-3), "Complete": _p(-20)}})
	kq = _luot(b, g, 0)
	la("mở sự cố Đang lỗi", (kq["mo"], list(b.ds.values())[0]["tt"]), (1, T.LOI))
	g = _gia()
	del g["tac_vu"]
	cu = (S._doc_viec, S._doc_nhat_ky)

	def _hong(*a, **k):
		raise RuntimeError("đọc nhật ký hỏng (giả)")
	S._doc_viec = lambda chi_ten=None: _viec(10)
	S._doc_nhat_ky = _hong
	co_pe = hasattr(S.frappe, "PermissionError")
	if not co_pe:
		S.frappe.PermissionError = type("PermissionError", (Exception,), {})
	try:
		qs = S._nguon_tac_vu(_p(15))
		kq = _luot(b, g, 15)
	finally:
		S._doc_viec, S._doc_nhat_ky = cu
		if not co_pe:
			del S.frappe.PermissionError
	la("nguồn báo chưa kiểm được", [q["tt"] for q in qs], [T.THIEU_NGUON])
	la("sự cố lỗi giữ mở", (kq["het"], list(b.ds.values())[0]["trang_thai"]), (0, T.MO))


@ca("#793 Codex #798: bộ hẹn giờ tắt: Đã xem được lưu, không gắn Mới lại; tắt lần sau (sau một lượt quét mới) mới Mới lại")
def _hen_gio_da_xem():
	on = {m: T.ON for m, _, _, _ in T.NGUON}
	k = T.cho_man([], on, _p(-30), LUC, hen_gio_tat=True, hen_gio_da_xem=_p(-10))
	la("đã xem sau lượt quét cuối: không Mới, không nút Đã xem", (k["su_co"][0]["moi"], k["so_moi"], k["tong"]), (0, 0, "r"))
	k = T.cho_man([], on, _p(-30), LUC, hen_gio_tat=True, hen_gio_da_xem=_p(-40))
	la("đã xem lần tắt trước: lần này Mới lại", (k["su_co"][0]["moi"], k["so_moi"]), (1, 1))
	k = T.cho_man([], on, None, LUC, hen_gio_tat=True, hen_gio_da_xem=_p(-1))
	la("chưa quét lượt nào mà đã xem: không Mới", k["so_moi"], 0)
	# Đường máy chủ: bấm Đã xem khi bộ hẹn giờ tắt thì lưu lúc xem, màn trả về hết Mới.
	luu = {}
	db = S.frappe.db
	thay = {"get_global": lambda k, *a, **kw: luu.get(k, {S.G_LAN_QUET: str(_p(-30))}.get(k)),
		"get_value": lambda *a, **kw: S.DT, "count": lambda *a, **kw: 0, "sql": lambda *a, **kw: []}
	cu_db = {k: getattr(db, k) for k in thay if hasattr(db, k)}
	cu = (S._nguon_hen_gio, S._bay_gio, S.frappe.get_roles, S.frappe.get_all, S.ghi_moc.ghi)
	S.ghi_moc.ghi = luu.__setitem__
	S.frappe.get_all = lambda *a, **kw: []
	S._nguon_hen_gio = lambda bay_gio: [T.quan_sat("hen_gio", T.LOI)]
	S._bay_gio = lambda: LUC
	S.frappe.get_roles = lambda *a: ["Giám đốc"]
	for k, v in thay.items():
		setattr(db, k, v)
	try:
		man = S.da_xem()
	finally:
		S._nguon_hen_gio, S._bay_gio, S.frappe.get_roles, S.frappe.get_all, S.ghi_moc.ghi = cu
		for k in thay:
			if k in cu_db:
				setattr(db, k, cu_db[k])
			else:
				delattr(db, k)
	la("lưu lúc đã xem", luu.get(S.G_HEN_GIO_XEM), str(LUC)[:19])
	la("màn sau Đã xem không còn Mới", (man["so_moi"], man["su_co"][0]["moi"]), (0, 0))


@ca("#793 Codex #798: nạp cả màn Hôm nay của giám đốc với 60 sự cố: 3 dòng nặng nhất, phần còn lại thu vào 'và 57 sự cố nữa'; bấm Đã xem bằng sự kiện thật (hanh_vi/hngd_suc_khoe_793.js)")
def _man_gon():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/hngd_suc_khoe_793.js"], cwd=GOC, capture_output=True, timeout=120)
	ra = r.stdout.decode("utf-8")
	la("ca hành vi node đạt hết", (r.returncode, [d for d in ra.splitlines() if "HONG" in d or "NO:" in d][:5], r.stderr.decode("utf-8")[:300]), (0, [], ""))
	dung("ca node có chạy", " ca đạt, 0 ca hỏng." in ra)
