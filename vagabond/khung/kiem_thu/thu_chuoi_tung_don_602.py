# -*- coding: utf-8 -*-
"""v602: chuỗi ghi sổ cuối ngày, xuất rải và kéo đơn treo đi TỪNG ĐƠN.

Sự cố gốc, đêm 17/10/2026 (đọc trên site thật sáng 18/10): chuỗi 23h ghi sổ
và xuất xong 4 đơn lúc 23:03:25-23:03:36, rồi không ghi thêm đơn nào nhưng
vẫn giữ khoá đơn Sales (nhịp đồng bộ trượt khoá lúc 23:04, 23:32, 00:00),
tới khi hàng đợi dài cắt ở 3600 giây. Cờ ngày vẫn là 16/10, nhật ký vẫn là
của 16/10. Còn nháp: 62 đơn Sales (40.059.778 đ, cả 62 "đủ điều kiện"), 26
bill Trần Cao Vân, 2 bill Nguyễn Văn Trỗi.

Các ca dưới đây dựng ĐÚNG đường đi đó bằng hàm thật nạp từ ban_hang.py, chỉ
thay phần chạm hệ (cơ sở dữ liệu, hàng đợi, m-invoice) bằng bản giả. Ca
"đơn thứ hai kẹt" dựng lại vụ 17/10: trên mã cũ cả lô dừng ở đơn kẹt và cờ
không bao giờ được đặt; trên mã mới các đơn khác vẫn được ghi sổ.
"""

import ast
import contextlib
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace as NS

from vagabond import hddt_bu
from vagabond.khung.kiem_thu.nen import ca, dung, la

GOC = Path(__file__).resolve().parents[2]
SRC = GOC / "ban_hang.py"


class D(dict):
	__getattr__ = dict.get
	__setattr__ = dict.__setitem__


def nap(ten, g):
	"""Nạp đúng MỘT hàm từ ban_hang.py vào không gian tên giả."""
	fn = next(n for n in ast.parse(SRC.read_text()).body if isinstance(n, ast.FunctionDef) and n.name == ten)
	g.setdefault("giu_phien", contextlib.nullcontext)  # v1150: giữ phiên có ca riêng (thu_doi_nguoi_1150)
	exec(compile(ast.Module(body=[fn], type_ignores=[]), str(SRC), "exec"), g)
	return g[ten]


def _than(ten):
	s = SRC.read_text()
	i = s.find("def %s(" % ten)
	return s[i:s.find("\ndef ", i + 10)]


class Ket(Exception):
	"""Giả lập một đơn đứng yên tới lúc hàng đợi cắt lượt chạy."""


# ---------------------------------------------------------------- THUẦN


@ca("v602 thuần: mã lượt ghi sổ cố định theo tên đơn, để chống xếp trùng")
def _job():
	la("mã", hddt_bu.job_ghi_so("HDB-26-10-03421"), "vgb-ghi-so-HDB-26-10-03421")
	la("bỏ khoảng trắng", hddt_bu.job_ghi_so(" HDB-1 "), "vgb-ghi-so-HDB-1")
	dung("trần một đơn ngắn hơn hẳn một giờ", hddt_bu.GIAY_MOI_DON <= 300)
	dung("chờ khoá dòng ngắn hơn 50 giây mặc định", hddt_bu.GIAY_CHO_KHOA_DONG < 50)


@ca("v602 thuần: chọn đơn để xếp bỏ đơn cần người xử, bỏ trùng, giữ thứ tự")
def _chon():
	rows = [D(name="A", ly="san_sang"), D(name="B", ly="chua_pt"), D(name="A", ly=""),
		D(name="C", ly="chua_ve_tien"), D(name="", ly=""), D(name="E", ly="tang_cho_duyet")]
	la("chỉ A, C", hddt_bu.chon_de_xep(rows, lambda r: r.ly), ["A", "C"])
	la("rỗng", hddt_bu.chon_de_xep([], lambda r: ""), [])


@ca("v602 thuần: lượt chạy tới muộn thì bỏ đơn đã ghi sổ, đã huỷ, tạm tính hay đã đổi ngày")
def _con_duoc():
	ok = D(docstatus=0, vgb_huy=0, vgb_tam_tinh=0, posting_date="2026-10-17")
	dung("đơn nháp đúng ngày", hddt_bu.con_duoc_ghi_so(ok, "2026-10-17"))
	for mo, sua in (("đã ghi sổ", {"docstatus": 1}), ("đã huỷ", {"vgb_huy": 1}),
			("tạm tính", {"vgb_tam_tinh": 1}), ("đã kéo sang ngày khác", {"posting_date": "2026-10-18"})):
		dung(mo + " thì bỏ", not hddt_bu.con_duoc_ghi_so(D(ok, **sua), "2026-10-17"))


@ca("v602 thuần: tin báo động nói số đơn, số tiền, lý do; không còn đơn thì im")
def _bao_dong_thuan():
	la("không còn đơn", hddt_bu.soan_bao_dong("2026-10-17", "23:20", {}, {}, {}), None)
	t = hddt_bu.soan_bao_dong("2026-10-17", "23:20", {"san_sang": 62, "chua_ve_tien": 2},
		{"san_sang": 40059778, "chua_ve_tien": 500000}, {"chua_ve_tien": "Chuyển khoản chưa về tiền"})
	la("tiêu đề", t[0], "Ngày 17/10/2026 lúc 23:20 còn 64 đơn chưa ghi sổ, 40.559.778 đ")
	dung("đơn đủ điều kiện nói trước, chỉ nút Chạy ngay", t[1][0].startswith("62 đơn đủ điều kiện") and "Chạy ngay" in t[1][0])
	dung("lý do cần người xử có câu tiếng Việt", "2 đơn: Chuyển khoản chưa về tiền (500.000 đ)" in t[1])
	dung("chỉ chỗ xem từng đơn", "Đơn còn treo" in t[1][-1])


# ------------------------------------------------- chuỗi 23h: dựng lại vụ 17/10


def _g_chuoi(rows, xep, moc, ghi_inline, cho=None, ph=None):
	"""Không gian tên giả cho tu_ghi_so_cuoi_ngay lượt chính trên hàng đợi."""
	f = NS(set_user=lambda *a: None, log_error=lambda *a, **kw: None, local=NS(message_log=[]),
		db=NS(commit=lambda: None, rollback=lambda: None, count=lambda *a, **kw: len(rows),
			get_all=lambda *a, **kw: [], set_single_value=lambda *a: moc.append(a)),
		enqueue=lambda *a, **kw: None)
	g = dict(frappe=f, cfg=lambda: D(tu_ghi_so_bat=1, tu_ghi_so_gio="23:00", tu_ghi_so_quay="TCV\nNVHTN"),
		cint=lambda x: int(x or 0), nowdate=lambda: "2026-10-17",
		now_datetime=lambda: datetime(2026, 10, 17, 23, 1), _gio_hop_le=lambda x: x or "23:00",
		hddt_cho_xuat=NS(xuat_ngay_cu_truoc=lambda: True), _dong_bo_doanh_so=lambda *a: None,
		pancake_nhip=NS(ghi_ok=lambda: None), _khach_le=lambda: "Khách lẻ",
		_con_nhap=lambda ngay, quay: rows, _ly_do_xep=lambda r, k="": "", hddt_bu=hddt_bu,
		_xep_ghi_so=lambda ds, ngay, cho_xuat=True, nguon="": xep.append((list(ds), ngay, cho_xuat, nguon)) or len(ds),
		_ghi_so_mot_don=ghi_inline, _khoa_dong_bo=lambda **kw: object(), _mo_khoa_dong_bo=lambda *a: None,
		_bao_hoan_phat_hanh=lambda *a: None,
		phat_hanh_cuoi_ngay=lambda *a, **kw: (ph if ph is not None else []).append(a),
		cho_ghi_so_roi_phat_hanh=lambda ngay, ds, cho_xuat=True, so_loi=0: (cho if cho is not None else []).append(
			(ngay, list(ds), cho_xuat)))
	return g


@ca("v602 chuỗi 23h (vụ 17/10): xếp MỌI đơn thành lượt riêng, không ghi sổ lần lượt dưới một khoá, đặt cờ ngày")
def _chuoi_xep_het():
	rows = [D(name="HDB-%d" % i) for i in range(1, 91)]
	xep, moc, inline, cho, ph = [], [], [], [], []
	g = _g_chuoi(rows, xep, moc, lambda *a, **kw: inline.append(a) or (1, 1, ""), cho, ph)
	nap("tu_ghi_so_cuoi_ngay", g)(bo_qua_gio=True, tren_hang_doi=True)
	# Codex #488 vòng 2 (P1): xếp xong chưa phải ghi sổ xong. Lượt chính giao
	# ĐÚNG danh sách đã xếp cho lượt chờ, không phát hành thẳng.
	la("giao lượt chờ đúng 90 đơn đã xếp", [(c[0], len(c[1]), c[2]) for c in cho], [("2026-10-17", 90, True)])
	la("không phát hành thẳng khi các lượt riêng chưa xong", ph, [])
	la("xếp một lần đủ 90 đơn", (len(xep), len(xep[0][0]) if xep else 0), (1, 90))
	la("ngày và nguồn", (xep[0][1], xep[0][3]), ("2026-10-17", "cuoi-ngay"))
	la("không ghi sổ đơn nào ngay trong lượt chính", inline, [])
	dung("đặt cờ ngày sau khi xếp", ("Vagabond Settings", "tu_ghi_so_lan_cuoi", "2026-10-17") in moc)


# ------------------------------------- lượt chờ trước phát hành (Codex #488 vòng 2)


@ca("v602 thuần: trần chờ 25 phút, luôn dừng trước 23:45 để kịp phát hành và ký")
def _tran_cho():
	la("23:00 chờ đủ trần", hddt_bu.giay_cho_toi_da(23 * 3600), hddt_bu.GIAY_CHO_LO)
	la("chạy tay 23:40 chỉ chờ 5 phút", hddt_bu.giay_cho_toi_da(23 * 3600 + 40 * 60), 300)
	# Codex #488 vòng 4: lượt bắt đầu từ 23:45 vẫn chờ tối thiểu 5 phút, chỉ
	# không vượt 23:58 để còn giờ ký trước 0h.
	la("bắt đầu 23:45 vẫn chờ 5 phút", hddt_bu.giay_cho_toi_da(23 * 3600 + 45 * 60), hddt_bu.GIAY_CHO_TRE)
	la("bắt đầu 23:55 chờ tới 23:58", hddt_bu.giay_cho_toi_da(23 * 3600 + 55 * 60), 180)
	la("từ 23:58 hết giờ trong ngày", hddt_bu.giay_cho_toi_da(23 * 3600 + 58 * 60), 0)
	la("lô của ngày đã qua: 0", hddt_bu.giay_cho_toi_da(5 * 60, cung_ngay=False), 0)
	dung("trần chờ ngắn hơn trần một giờ của lượt chính", hddt_bu.GIAY_CHO_LO <= 1800)


@ca("v602 thuần: còn chờ đơn nháp có lượt chưa xong; lượt xong mà còn nháp hay đơn đã ghi sổ thì thôi")
def _con_cho():
	tt = {"A": 1, "B": 0, "C": 0, "D": 0, "E": 2}
	chay = {"B": True, "C": False, "D": None}
	la("chỉ B và D", hddt_bu.con_cho(["A", "B", "C", "D", "E", "X"], tt, lambda t: chay.get(t, False)), ["B", "D"])
	la("giao tiếp chỉ theo hàng đợi xác nhận còn chạy", hddt_bu.con_cho(["A", "B", "C", "D"], tt, lambda t: chay.get(t, False), chi_chac=True), ["B"])
	la("đếm theo sổ, không theo số đã xếp", hddt_bu.ket_qua_lo(["A", "B", "C", "E", "X"], tt), (1, ["B", "C"]))


class _Gio:
	"""Đồng hồ giả: sleep tua giờ, monotonic đọc giờ."""

	def __init__(self):
		self.t = 0.0
		self.ngu = []

	def monotonic(self):
		return self.t

	def sleep(self, s):
		self.ngu.append(s)
		self.t += s


def _g_cho(buoc, chay, gio_luc=datetime(2026, 10, 17, 23, 2)):
	"""Lượt chờ với cơ sở dữ liệu giả có ẢNH CHỤP như MariaDB REPEATABLE READ:
	get_all trả trạng thái lúc commit gần nhất. buoc: danh sách trạng thái
	thật theo thời gian, mỗi lần commit lấy bước kế tiếp."""
	su = []
	db = NS(i=-1, anh={})

	def commit():
		db.i = min(db.i + 1, len(buoc) - 1)
		db.anh = dict(buoc[db.i])
		su.append("commit")

	def get_all(dt, filters=None, fields=None, limit_page_length=None):
		su.append("doc")
		return [D(name=k, docstatus=v) for k, v in db.anh.items() if k in filters["name"][1]]
	gio = _Gio()
	f = NS(set_user=lambda *a: None, db=NS(commit=commit, get_all=get_all))
	g = dict(frappe=f, hddt_bu=hddt_bu, cint=lambda x: int(x or 0), time=gio,
		# Hàng đợi được hỏi TRƯỚC lần commit kế tiếp; bước i là trạng thái
		# cùng lúc của hàng đợi và sổ, nên hỏi ở bước sắp đọc (i + 1).
		now_datetime=lambda: gio_luc, nowdate=lambda: gio_luc.strftime("%Y-%m-%d"),
		_job_dang_chay=lambda t: chay(t, min(db.i + 1, len(buoc) - 1)),
		phat_hanh_cuoi_ngay=lambda *a: su.append(("ph",) + a),
		_bao_hoan_phat_hanh=lambda *a: su.append(("hoan",) + a),
		phat_hanh_sau_rai=lambda *a: su.append(("rai",) + a),
		_giao_tiep=lambda *a: su.append(("tiep",) + a))
	nap("_trang_thai_lo", g)
	nap("_giay_cho", g)
	return g, su, gio


@ca("v602 lượt chờ (Codex #488 P1): đợi các lượt riêng xong rồi mới phát hành, nhật ký đếm số ĐÃ ghi sổ")
def _cho_roi_phat_hanh():
	# Đúng chuỗi Codex mô tả: 3 đơn đã xếp, lúc đầu chưa đơn nào ghi sổ; lượt
	# của B chạy lâu hơn; lượt của C xong mà C vẫn nháp (lỗi). Phát hành phải
	# tới SAU khi B ghi sổ, với số 2 đơn đã ghi sổ và 1 đơn cần xem lại.
	buoc = [{"A": 0, "B": 0, "C": 0}, {"A": 1, "B": 0, "C": 0}, {"A": 1, "B": 1, "C": 0}]
	g, su, gio = _g_cho(buoc, lambda t, i: {0: True, 1: t == "B"}.get(i, False))
	nap("cho_ghi_so_roi_phat_hanh", g)("2026-10-17", ["A", "B", "C"])
	ph = [x for x in su if isinstance(x, tuple)]
	la("phát hành đúng một lần, số thật: ghi sổ 2, cần xem lại 1", ph, [("ph", "2026-10-17", 2, 1)])
	la("phát hành nằm sau lần đọc thấy B đã ghi sổ", su.index(ph[0]), len(su) - 1)
	la("nghỉ giữa hai lần đếm", gio.ngu, [hddt_bu.GIAY_NGHI_CHO] * 2)
	dung("đóng giao dịch trước MỖI lần đọc", all(su[i - 1] == "commit" for i, x in enumerate(su) if x == "doc"))


@ca("v602 lượt chờ: lượt riêng kẹt thì dừng chờ ở trần, vẫn phát hành phần đã ghi sổ")
def _cho_tran():
	buoc = [{"A": 1, "B": 0}]
	g, su, gio = _g_cho(buoc, lambda t, i: True)
	nap("cho_ghi_so_roi_phat_hanh", g)("2026-10-17", ["A", "B"])
	# Codex #488 vòng 4: B còn chạy sau trần thì giao lượt chờ TIẾP cho riêng
	# B, sau lượt phát hành, ký của phần đã ghi sổ.
	la("phát hành 1 đơn đã ghi, 1 cần xem lại, rồi giao tiếp B", [x for x in su if isinstance(x, tuple)],
		[("ph", "2026-10-17", 1, 1), ("tiep", "2026-10-17", ["B"])])
	dung("chờ không quá trần", sum(gio.ngu) <= hddt_bu.GIAY_CHO_LO + hddt_bu.GIAY_NGHI_CHO)
	dung("có chờ thật", sum(gio.ngu) >= hddt_bu.GIAY_CHO_LO - hddt_bu.GIAY_NGHI_CHO)
	g, su, gio = _g_cho(buoc, lambda t, i: True, gio_luc=datetime(2026, 10, 17, 23, 58))
	nap("cho_ghi_so_roi_phat_hanh", g)("2026-10-17", ["A", "B"])
	la("từ 23:58 không chờ, phát hành ngay", (gio.ngu, [x for x in su if isinstance(x, tuple)][0]), ([], ("ph", "2026-10-17", 1, 1)))
	g, su, gio = _g_cho(buoc, lambda t, i: None)
	nap("cho_ghi_so_roi_phat_hanh", g)("2026-10-17", ["A", "B"])
	la("hàng đợi không trả lời thì không giao tiếp theo phỏng đoán", [x[0] for x in su if isinstance(x, tuple)], ["ph"])


@ca("v602 lượt chờ (Codex #488 vòng 4 P1): chạy chuỗi lúc 23:45 vẫn đợi các lượt riêng vừa xếp rồi mới phát hành, ký")
def _cho_muon():
	buoc = [{"A": 0, "B": 0}, {"A": 1, "B": 0}, {"A": 1, "B": 1}]
	g, su, gio = _g_cho(buoc, lambda t, i: i < 2, gio_luc=datetime(2026, 10, 17, 23, 45))
	nap("cho_ghi_so_roi_phat_hanh", g)("2026-10-17", ["A", "B"])
	la("đợi đủ rồi phát hành số thật, không giao tiếp", [x for x in su if isinstance(x, tuple)], [("ph", "2026-10-17", 2, 0)])
	la("có chờ", gio.ngu, [hddt_bu.GIAY_NGHI_CHO] * 2)


@ca("v602 lượt chờ tiếp: đi đường phát hành bù và ký riêng các đơn đó, không ghi đè nhật ký chuỗi")
def _cho_tiep():
	buoc = [{"B": 0}, {"B": 1}]
	g, su, gio = _g_cho(buoc, lambda t, i: i == 0)
	nap("cho_ghi_so_roi_phat_hanh", g)("2026-10-17", ["B"], cho_xuat=True, noi_goi="tiep")
	la("phát hành sau rải cho B", [x for x in su if isinstance(x, tuple)], [("rai", "2026-10-17", ["B"], [])])


@ca("v602 giao tiếp: còn giờ thì xếp lượt chờ tiếp nhãn tiep; từ 23:58 chỉ ghi dấu")
def _giao_tiep():
	giao, log = [], []
	f = NS(log_error=lambda *a, **kw: log.append(a))
	g = dict(frappe=f, hddt_bu=hddt_bu, now_datetime=lambda: datetime(2026, 10, 17, 23, 30, 5),
		_giao_luot_cho=lambda *a: giao.append(a))
	nap("_giay_cho", g)
	nap("_giao_tiep", g)("2026-10-17", ["B"])
	la("xếp lượt chờ tiếp", giao, [("2026-10-17", ["B"], True, "tiep", "vgb-cho-tiep-20261017233005")])
	giao.clear()
	g["now_datetime"] = lambda: datetime(2026, 10, 17, 23, 58, 30)
	nap("_giao_tiep", g)("2026-10-17", ["B"])
	la("hết giờ: không xếp, ghi dấu", (giao, len(log)), ([], 1))
	# Codex #488 vòng 5 (P1): qua nửa đêm giờ trong ngày quay về 00:05, không
	# được mở lại cửa chờ cho lô của hôm trước.
	giao.clear()
	log.clear()
	g["now_datetime"] = lambda: datetime(2026, 10, 18, 0, 5, 0)
	nap("_giao_tiep", g)("2026-10-17", ["B"])
	la("qua nửa đêm: không xếp lượt tiếp cho hôm trước", (giao, len(log)), ([], 1))
	la("cùng giờ đó, lô của hôm nay vẫn được chờ", nap("_giay_cho", g)("2026-10-18"), hddt_bu.GIAY_CHO_LO)
	la("lô hôm trước: 0", nap("_giay_cho", g)("2026-10-17"), 0)


@ca("v602 lượt chờ qua nửa đêm: lô của hôm trước không chờ thêm, phát hành phần đã có rồi thôi")
def _cho_qua_dem():
	buoc = [{"A": 1, "B": 0}]
	g, su, gio = _g_cho(buoc, lambda t, i: True, gio_luc=datetime(2026, 10, 18, 0, 5))
	nap("cho_ghi_so_roi_phat_hanh", g)("2026-10-17", ["A", "B"])
	la("không ngủ chờ", gio.ngu, [])
	# Codex #488 vòng 6: qua ngày thì không phát hành, ký tờ của hôm trước ở
	# đây; báo hoãn với số đã ghi sổ thật, tờ đi đường hoá đơn ngày cũ.
	la("báo hoãn, không phát hành", [x for x in su if isinstance(x, tuple)], [("hoan", "2026-10-17", 1, ["B"], "cuoi-ngay")])


class _SuKien:
	"""Dòng thời gian theo SỰ KIỆN để dựng đúng chuỗi đua Codex mô tả: mỗi
	lần hỏi hàng đợi, commit hay đọc sổ là một bước; lượt riêng của A commit
	và rời hàng đợi đúng ở bước k."""

	def __init__(self, k):
		self.k, self.e, self.anh = k, 0, {}

	def buoc(self):
		self.e += 1
		return self.e

	def chay(self, t):
		return self.buoc() < self.k

	def commit(self):
		self.anh = {"A": 1 if self.buoc() >= self.k else 0}

	def doc(self, dt, filters=None, fields=None, limit_page_length=None):
		self.buoc()
		return [D(name=n, docstatus=v) for n, v in self.anh.items()]


@ca("v602 lượt chờ (Codex #488 vòng 5 P1): lượt riêng xong đúng giữa lần đọc sổ và lần hỏi hàng đợi vẫn được ký")
def _dua_mot_don():
	# Một đơn A, xuất rải. Thử mọi bước k mà lượt riêng của A commit rồi rời
	# hàng đợi. Đúng: dù xong lúc nào, A cũng vào danh sách phát hành, ký.
	ket = {}
	for k in range(1, 10):
		sk = _SuKien(k)
		su = []
		gio = _Gio()
		f = NS(set_user=lambda *a: None, db=NS(commit=sk.commit, get_all=sk.doc))
		g = dict(frappe=f, hddt_bu=hddt_bu, cint=lambda x: int(x or 0), time=gio,
			now_datetime=lambda: datetime(2026, 10, 18, 15, 10), nowdate=lambda: "2026-10-18", _job_dang_chay=sk.chay,
			phat_hanh_cuoi_ngay=lambda *a: su.append(("ph",) + a),
			_bao_hoan_phat_hanh=lambda *a: su.append(("hoan",) + a),
			phat_hanh_sau_rai=lambda *a: su.append(("rai",) + a),
			_giao_tiep=lambda *a: su.append(("tiep",) + a))
		nap("_trang_thai_lo", g)
		nap("_giay_cho", g)
		nap("cho_ghi_so_roi_phat_hanh", g)("2026-10-18", ["A"], cho_xuat=True, noi_goi="xuat-rai")
		ket[k] = [x for x in su if isinstance(x, tuple)]
	sai = {k: v for k, v in ket.items() if v != [("rai", "2026-10-18", ["A"], [])]}
	la("mọi thời điểm A xong đều được phát hành, ký", sai, {})


@ca("v602 lượt chờ: đang hoãn phát hành thì báo hoãn với số ĐÃ ghi sổ và đơn còn nháp, không phát hành")
def _cho_hoan():
	buoc = [{"A": 0, "B": 0}, {"A": 1, "B": 0}]
	g, su, gio = _g_cho(buoc, lambda t, i: i == 0)
	nap("cho_ghi_so_roi_phat_hanh", g)("2026-10-17", ["A", "B"], cho_xuat=False)
	la("báo hoãn đúng số", [x for x in su if isinstance(x, tuple)], [("hoan", "2026-10-17", 1, ["B"], "cuoi-ngay")])


@ca("v602 vụ 17/10: đơn thứ hai đứng yên tới lúc bị cắt, các đơn còn lại vẫn ghi sổ, khoá được nhả")
def _don_ket():
	# Đúng chuỗi của lượt chạy riêng: mỗi đơn gọi ghi_so_mot_don_nen một lần.
	# Đơn HDB-2 đứng yên (Ket), như đơn thứ năm đêm 17/10. Trên mã cũ cả vòng
	# dừng ở đây; trên mã mới chỉ lượt của HDB-2 dừng.
	so = {"HDB-1": D(name="HDB-1", docstatus=0, posting_date="2026-10-17", vgb_quay="", custom_pancake_display_id="1"),
		"HDB-2": D(name="HDB-2", docstatus=0, posting_date="2026-10-17", vgb_quay="", custom_pancake_display_id="2"),
		"HDB-3": D(name="HDB-3", docstatus=0, posting_date="2026-10-17", vgb_quay="TCV")}
	da_ghi, khoa, sql = [], [], []

	def ghi(si, sepay=None, cho_xuat=True):
		if si.name == "HDB-2":
			raise Ket()
		da_ghi.append((si.name, sepay))
		return 1, 1, ""
	f = NS(set_user=lambda *a: None, get_doc=lambda dt, ten: so[ten], log_error=lambda *a, **kw: None,
		db=NS(sql=lambda q: sql.append(q)))
	g = dict(frappe=f, hddt_bu=hddt_bu, _khoa_dong_bo=lambda **kw: khoa.append("lay") or "K",
		_mo_khoa_dong_bo=lambda k: khoa.append("nha"), _ly_do_xep=lambda *a, **kw: "",
		_sepay_theo_don=lambda shop, ma: {"tu": ma}, cfg=lambda: D(pancake_shop_id="S"), _ghi_so_mot_don=ghi,
		nowdate=lambda: "2026-10-17")
	fn = nap("ghi_so_mot_don_nen", g)
	for ten in ("HDB-1", "HDB-2", "HDB-3"):
		try:
			fn(ten, "2026-10-17")
		except Ket:
			pass
	la("hai đơn còn lại vẫn ghi sổ", [x[0] for x in da_ghi], ["HDB-1", "HDB-3"])
	la("khoá lấy và nhả đủ ba lần, kể cả lượt kẹt", khoa, ["lay", "nha"] * 3)
	la("đơn Sales hỏi SePay riêng, bill quầy không", [x[1] for x in da_ghi], [{"tu": ["1"]}, None])
	dung("mỗi lượt đặt trần chờ khoá dòng", len(sql) == 3 and all("innodb_lock_wait_timeout = 20" in q for q in sql))


@ca("v602 lượt riêng: không lấy được khoá thì không làm gì; đơn đã ghi sổ, khác ngày, tặng chờ duyệt thì bỏ")
def _luot_bo():
	goi = []
	f = NS(set_user=lambda *a: None, db=NS(sql=lambda q: None), log_error=lambda *a, **kw: None,
		get_doc=lambda dt, ten: D(name=ten, docstatus=1 if ten == "DA" else 0,
			posting_date="2026-10-16" if ten == "CU" else "2026-10-17", vgb_quay="TCV"))
	g = dict(frappe=f, hddt_bu=hddt_bu, _mo_khoa_dong_bo=lambda k: None,
		_ly_do_xep=lambda si, *a: "tang_cho_duyet" if si.name == "TANG" else "",
		_sepay_theo_don=lambda *a: None, cfg=lambda: D(), _ghi_so_mot_don=lambda *a, **kw: goi.append(a[0].name) or (1, 0, ""),
		nowdate=lambda: "2026-10-17")
	g["_khoa_dong_bo"] = lambda **kw: None
	la("không khoá thì thôi", nap("ghi_so_mot_don_nen", dict(g))("OK", "2026-10-17"), (0, 0, ""))
	g["_khoa_dong_bo"] = lambda **kw: "K"
	fn = nap("ghi_so_mot_don_nen", g)
	for ten in ("DA", "CU", "TANG", "OK"):
		fn(ten, "2026-10-17")
	la("chỉ đơn hợp lệ được ghi", goi, ["OK"])


@ca("v602 xếp: mỗi đơn một lượt hàng đợi default, trần riêng, mã cố định, chống trùng; hỏng hàng đợi thì làm tại chỗ")
def _xep():
	xep, tai_cho = [], []
	f = NS(enqueue=lambda ham, **kw: xep.append((ham, kw)), log_error=lambda *a, **kw: None, get_traceback=lambda: "")
	g = dict(frappe=f, hddt_bu=hddt_bu, ghi_so_mot_don_nen=lambda *a, **kw: tai_cho.append(a))
	la("trả số đã xếp", nap("_xep_ghi_so", g)(["A", "B"], "2026-10-17", cho_xuat=False, nguon="vet"), 2)
	ham, kw = xep[0]
	la("hàm", ham, "vagabond.ban_hang.ghi_so_mot_don_nen")
	la("tham số lượt", (kw["queue"], kw["timeout"], kw["job_id"], kw["deduplicate"], kw["ten"], kw["cho_xuat"], kw["nguon"]),
		("default", hddt_bu.GIAY_MOI_DON, "vgb-ghi-so-A", True, "A", False, "vet"))

	def hong(*a, **kw):
		raise RuntimeError("redis")
	f.enqueue = hong
	la("hỏng hàng đợi vẫn đếm", nap("_xep_ghi_so", g)(["C"], "2026-10-17"), 1)
	la("và làm tại chỗ", tai_cho, [("C", "2026-10-17")])


@ca("v602 vét 5 phút: còn đơn nháp thì xếp lại, không ghi sổ trong lượt; không còn thì im")
def _vet():
	for so_con, mong in ((3, 1), (0, 0)):
		rows = [D(name="X%d" % i) for i in range(so_con)]
		xep, moc, inline = [], [], []
		g = _g_chuoi(rows, xep, moc, lambda *a, **kw: inline.append(a) or (1, 1, ""))
		g["cfg"] = lambda: D(tu_ghi_so_bat=1, tu_ghi_so_gio="23:00", tu_ghi_so_quay="", tu_ghi_so_lan_cuoi="2026-10-17")
		g["now_datetime"] = lambda: datetime(2026, 10, 17, 23, 30)
		nap("tu_ghi_so_cuoi_ngay", g)()
		la("%d đơn còn: số lần xếp" % so_con, len(xep), mong)
		la("không ghi sổ tại chỗ", inline, [])
		if so_con:
			la("nguồn vét", xep[0][3], "vet")
			dung("không đặt lại cờ ngày", not any(m[1] == "tu_ghi_so_lan_cuoi" for m in moc))


@ca("v602 mã nguồn: không đường ghi sổ tự động nào còn gọi _ghi_so_mot_don trong vòng lặp")
def _mot_nguon():
	for ten in ("tu_ghi_so_cuoi_ngay", "xuat_rai_trong_ngay", "_keo_va_xep"):
		than = _than(ten)
		dung(ten + " không tự ghi sổ", "_ghi_so_mot_don(" not in than and ".submit()" not in than)
		dung(ten + " đi qua _xep_ghi_so", "_xep_ghi_so(" in than)
	dung("chỉ lượt riêng gọi _ghi_so_mot_don", "_ghi_so_mot_don(" in _than("ghi_so_mot_don_nen"))


@ca("v602 mã nguồn (Codex #488 vòng 2): báo số ghi sổ và phát hành chỉ còn đi qua lượt chờ đếm từ sổ")
def _mot_cua_bao_so():
	# Chốt cấu trúc, không thay ca hành vi: không còn chỗ nào tự đưa số đã
	# XẾP vào câu báo "ghi sổ N đơn" hay vào lượt phát hành cuối ngày.
	s = SRC.read_text()
	la("báo hoãn chỉ gọi ở lượt chờ", s.count("_bao_hoan_phat_hanh("), 2)
	dung("lời gọi báo hoãn nằm trong lượt chờ", "_bao_hoan_phat_hanh(" in _than("cho_ghi_so_roi_phat_hanh"))
	la("phát hành cuối ngày chỉ gọi ở lượt chờ", s.count("phat_hanh_cuoi_ngay(") - s.count('"vagabond.ban_hang.phat_hanh_cuoi_ngay"'), 2)
	dung("lời gọi phát hành nằm trong lượt chờ", "phat_hanh_cuoi_ngay(" in _than("cho_ghi_so_roi_phat_hanh"))
	for ten in ("tu_ghi_so_cuoi_ngay", "xuat_rai_trong_ngay"):
		dung(ten + " giao lượt chờ", "_giao_luot_cho(" in _than(ten))


# -------------------------------------------------------- xuất rải và kéo


@ca("v602 xuất rải: đơn Sales đã giao đủ 2 giờ được xếp cùng bill quầy, cùng một đường")
def _rai_sales():
	xep = []
	f = NS(set_user=lambda *a: None, log_error=lambda *a, **kw: None, get_traceback=lambda: "",
		db=NS(get_all=lambda *a, **kw: [D(name="Q1", vgb_quay="TCV")]))
	g = dict(frappe=f, cfg=lambda: D(tu_ghi_so_bat=1, tu_ghi_so_gio="23:00"), cint=lambda x: int(x or 0),
		hddt_cho_xuat=NS(xuat_ngay_cu_truoc=lambda: True), nowdate=lambda: "2026-10-18",
		now_datetime=lambda: datetime(2026, 10, 18, 15, 10), _gio_hop_le=lambda x: x, hddt_bu=hddt_bu,
		_quay_tu_ghi_so=lambda: ["TCV"], _sales_da_giao_du_gio=lambda ngay, truong: [D(name="S1", vgb_quay="")],
		_khach_le=lambda: "", _ly_do_xep=lambda r, k="": "",
		_xep_ghi_so=lambda ds, ngay, cho_xuat=True, nguon="": xep.append((list(ds), nguon)) or len(ds),
		_bao_hoan_phat_hanh=lambda *a: bao.append(a),
		_giao_luot_cho=lambda *a: giao.append(a))
	bao, giao = [], []
	nap("xuat_rai_trong_ngay", g)()
	la("xếp cả bill quầy lẫn đơn Sales đã giao", xep, [(["Q1", "S1"], "xuat-rai")])
	# Codex #488 vòng 3 (P1): không hoãn thì vẫn giao lượt chờ để phát hành
	# bù và KÝ sau khi các lượt riêng xong, như đuôi xuất rải trước v602.
	la("phát hành ngay: giao lượt chờ để ký, không báo", (giao, bao),
		([("2026-10-18", ["Q1", "S1"], True, "xuat-rai", "vgb-cho-xuat-rai-202610181510")], []))
	# Codex #488 vòng 2 (P1, dòng báo hoãn của xuất rải): đang hoãn phát hành
	# thì KHÔNG báo số đã xếp; giao lượt chờ đúng danh sách đã xếp.
	xep.clear()
	giao.clear()
	g["hddt_cho_xuat"] = NS(xuat_ngay_cu_truoc=lambda: False)
	nap("xuat_rai_trong_ngay", g)()
	la("hoãn: không báo số đã xếp", bao, [])
	la("hoãn: giao lượt chờ đúng danh sách, cờ hoãn, nhãn xuất rải",
		[(a[0], a[1], a[2], a[3], a[4]) for a in giao], [("2026-10-18", ["Q1", "S1"], False, "xuat-rai", "vgb-cho-xuat-rai-202610181510")])


@ca("v602 lượt chờ của xuất rải (Codex #488 vòng 3 P1): xong thì phát hành bù và KÝ phần đã ghi sổ, không chạy phát hành cuối ngày")
def _cho_rai_ky():
	buoc = [{"Q1": 0, "S1": 0}, {"Q1": 1, "S1": 0}]
	g, su, gio = _g_cho(buoc, lambda t, i: i == 0, gio_luc=datetime(2026, 10, 18, 15, 10))
	g["phat_hanh_sau_rai"] = lambda *a: su.append(("rai",) + a)
	nap("cho_ghi_so_roi_phat_hanh", g)("2026-10-18", ["Q1", "S1"], cho_xuat=True, noi_goi="xuat-rai")
	la("phát hành sau rải với đúng phiếu đã ghi sổ và phiếu còn nháp", [x for x in su if isinstance(x, tuple)],
		[("rai", "2026-10-18", ["Q1"], ["S1"])])


def _g_sau_rai(bat_ph=True, bat_ky=True, khoa=True, tao=0, trong_ngay=lambda d: True, loi=()):
	su = []
	f = NS(log_error=lambda *a, **kw: su.append(("log", a[1])), get_traceback=lambda: "")
	g = dict(frappe=f, cint=lambda x: int(x or 0), _cong_tac_minvoice=lambda: (bat_ph, bat_ky),
		_con_trong_ngay=trong_ngay, QUA_NUA_DEM="qua %s",
		_khoa_hddt=lambda cho=5: su.append(("khoa",)) or ("K" if khoa else None),
		_mo_khoa_dong_bo=lambda k: su.append(("nha", k)),
		_goi_server_script=lambda ten, ts: su.append(("ph", ts["phieu"])) or {"tao_ok": tao, "loi": list(loi)},
		_ky_theo_lo=lambda ngay, **kw: su.append(("ky", ngay)) or {"loi": []})
	return nap("phat_hanh_sau_rai", g), su


@ca("v602 phát hành sau rải: phát hành bù từng phiếu đã ghi sổ rồi ký cả khi hook đã phát hành trước (kịch bản báo 0 tờ mới)")
def _sau_rai():
	fn, su = _g_sau_rai(tao=0)
	fn("2026-10-18", ["Q1", "S1"], [])
	la("thứ tự: khoá, phát hành từng phiếu, ký, nhả khoá", su,
		[("khoa",), ("ph", "Q1"), ("ph", "S1"), ("ky", "2026-10-18"), ("nha", "K")])
	fn, su = _g_sau_rai(bat_ky=False)
	fn("2026-10-18", ["Q1"], [])
	la("tắt ký ở m-invoice thì không ký", [x for x in su if x[0] == "ky"], [])
	fn, su = _g_sau_rai(khoa=False)
	fn("2026-10-18", ["Q1"], [])
	la("không lấy được khoá hoá đơn thì thôi, nhịp sau làm", su, [("khoa",)])
	fn, su = _g_sau_rai()
	fn("2026-10-18", [], ["S1"])
	la("không có phiếu đã ghi sổ: không phát hành, không ký, chỉ ghi dấu", su, [("log", "Nhật ký: xuất rải 2026-10-18")])
	fn, su = _g_sau_rai()
	fn("2026-10-18", ["Q1"], ["S1"])
	dung("còn nháp thì ghi dấu sau khi ký, là nhật ký không phải lỗi (v1061)", su[-1] == ("log", "Nhật ký: xuất rải 2026-10-18") and ("ky", "2026-10-18") in su)
	fn, su = _g_sau_rai(loi=["tên người mua quá dài"])
	fn("2026-10-18", ["Q1"], ["S1"])
	la("tờ bị từ chối thì là lỗi thật", su[-1], ("log", "Vagabond: phát hành trong ngày 2026-10-18"))


@ca("v602 chọn đơn (Codex #488 vòng 3 P2): đơn Sales tạm tính không vào hàng đợi, ở cả bước đọc, bước lọc lý do và lúc kéo")
def _tam_tinh():
	import vagabond.ghi_so_dieu_kien as gsdk
	g = dict(ghi_so_dieu_kien=gsdk)
	ly = nap("_ly_do_xep", g)
	rows = [D(name="S-TT", docstatus=0, vgb_huy=0, vgb_tam_tinh=1, vgb_quay="", vgb_pt_thanh_toan=""),
		D(name="S-OK", docstatus=0, vgb_huy=0, vgb_tam_tinh=0, vgb_quay="", vgb_pt_thanh_toan=""),
		D(name="Q-TT", docstatus=0, vgb_huy=0, vgb_tam_tinh=1, vgb_quay="TCV", vgb_pt_thanh_toan="Tiền mặt")]
	la("lý do giữ tạm tính cho đơn Sales", ly(rows[0]), "tam_tinh")
	la("đơn Sales chưa ghi phương thức vẫn xếp (suy theo nguồn lúc ghi sổ)", ly(rows[1]), "")
	la("chỉ xếp đơn không tạm tính", hddt_bu.chon_de_xep(rows, ly), ["S-OK"])
	goi = []
	f = NS(db=NS(get_all=lambda dt, filters=None, **kw: goi.append(filters) or []))
	nap("_con_nhap", dict(frappe=f))("2026-10-17", ["TCV"])
	dung("đọc đơn Sales đã bỏ tạm tính", goi[0].get("vgb_tam_tinh") == 0)
	dung("đọc bill quầy đã bỏ tạm tính", goi[1].get("vgb_tam_tinh") == 0)


@ca("v602 lượt chờ của xuất rải: đợi các lượt riêng xong rồi báo hoãn với số ĐÃ ghi sổ và nhãn xuất rải")
def _cho_hoan_rai():
	buoc = [{"Q1": 0, "S1": 0}, {"Q1": 1, "S1": 0}]
	g, su, gio = _g_cho(buoc, lambda t, i: i == 0, gio_luc=datetime(2026, 10, 18, 15, 10))
	nap("cho_ghi_so_roi_phat_hanh", g)("2026-10-18", ["Q1", "S1"], cho_xuat=False, noi_goi="xuat-rai")
	la("báo hoãn số thật", [x for x in su if isinstance(x, tuple)], [("hoan", "2026-10-18", 1, ["S1"], "xuat-rai")])


@ca("v602 giao lượt chờ: hàng đợi dài, trần một giờ, mã lượt và chống trùng; hỏng hàng đợi thì làm tại chỗ")
def _giao():
	xep, lam = [], []
	f = NS(enqueue=lambda *a, **kw: xep.append((a, kw)), log_error=lambda *a, **kw: None, get_traceback=lambda: "")
	g = dict(frappe=f, cho_ghi_so_roi_phat_hanh=lambda *a, **kw: lam.append((a, kw)))
	fn = nap("_giao_luot_cho", g)
	fn("2026-10-18", ["Q1"], False, "xuat-rai", "vgb-cho-hoan-xuat-rai-1")
	a, kw = xep[0]
	la("hàm và hàng đợi", (a[0], kw["queue"], kw["timeout"], kw["job_id"], kw["deduplicate"]),
		("vagabond.ban_hang.cho_ghi_so_roi_phat_hanh", "long", 3600, "vgb-cho-hoan-xuat-rai-1", True))
	la("tham số", (kw["ngay"], kw["ds"], kw["cho_xuat"], kw["noi_goi"]), ("2026-10-18", ["Q1"], False, "xuat-rai"))
	la("không làm tại chỗ khi xếp được", lam, [])

	def hong(*a, **kw):
		raise RuntimeError("redis")
	f.enqueue = hong
	fn("2026-10-18", ["Q1"], True, "cuoi-ngay", "x")
	la("hỏng hàng đợi thì làm tại chỗ", lam, [(("2026-10-18", ["Q1"]), {"cho_xuat": True, "noi_goi": "cuoi-ngay"})])


@ca("v602 đơn Sales đã giao: lọc vận đơn Đã giao, đủ 2 giờ, đúng ngày; chưa có vận đơn nào thì trả rỗng")
def _sales_da_giao():
	goi = []

	def get_all(dt, **kw):
		goi.append((dt, kw.get("filters")))
		return ["HDB-9"] if dt == "Van Don" else [D(name="HDB-9")]
	f = NS(db=NS(get_all=get_all), log_error=lambda *a, **kw: None, get_traceback=lambda: "")
	from datetime import timedelta
	g = dict(frappe=f, hddt_bu=hddt_bu, now_datetime=lambda: datetime(2026, 10, 18, 15, 0), timedelta=timedelta)
	kq = nap("_sales_da_giao_du_gio", g)("2026-10-18", ["name"])
	la("trả đơn", [r.name for r in kq], ["HDB-9"])
	vd = goi[0][1]
	la("lọc vận đơn", (vd["trang_thai"], vd["giao_luc"], vd["ngay_giao"]), ("Đã giao", ["<=", datetime(2026, 10, 18, 13, 0)], "2026-10-18"))
	si = goi[1][1]
	dung("chỉ đơn Sales nháp đúng ngày", si["docstatus"] == 0 and si["posting_date"] == "2026-10-18" and si["vgb_quay"] == ["in", ["", None]])
	goi.clear()
	f.db.get_all = lambda dt, **kw: []
	la("không vận đơn thì rỗng", nap("_sales_da_giao_du_gio", dict(g))("2026-10-18", ["name"]), [])


@ca("v602 kéo đơn treo: đổi ngày qua cửa giữ ngày bán gốc, rồi xếp ghi sổ; bill quầy gọi đích danh cũng kéo được")
def _keo():
	da_doi, xep = [], []
	si = {"HDB-1": D(name="HDB-1", docstatus=0, posting_date="2026-10-17"),
		"Q-1": D(name="Q-1", docstatus=0, posting_date="2026-10-17"),
		"HDB-TT": D(name="HDB-TT", docstatus=0, posting_date="2026-10-17", vgb_tam_tinh=1)}
	f = NS(get_doc=lambda dt, ten: si[ten], local=NS(message_log=[]), get_roles=lambda: ["Accounts Manager"],
		whitelist=lambda *a, **kw: (lambda h: h),
		throw=lambda m: (_ for _ in ()).throw(Exception(m)), db=NS(commit=lambda: None, rollback=lambda: None))
	treo = [D(name="HDB-1", posting_date="2026-10-17", grand_total=100, custom_pancake_display_id="91", ly_do="san_sang", hom_nay=0),
		D(name="HDB-TT", posting_date="2026-10-17", grand_total=70, custom_pancake_display_id="92", ly_do="tam_tinh", hom_nay=0)]
	g = dict(frappe=f, cint=lambda x: int(x or 0), flt=float, json=__import__("json"), nowdate=lambda: "2026-10-18",
		_kiem_quyen_ghi_so=lambda: None, QUYEN_SUA_NGAY={"Accounts Manager"}, _quet_don_treo=lambda n: treo,
		_bill_quay_nhap_cu=lambda ten, n: [D(name=t, posting_date="2026-10-17", grand_total=50, custom_pancake_display_id="") for t in ten],
		hddt_cho_xuat=NS(xuat_ngay_cu_truoc=lambda: True),
		_doi_ngay_ban_nhap=lambda s, ngay, ly_do, cach: da_doi.append((s.name, ngay)),
		_xep_ghi_so=lambda ds, ngay, cho_xuat=True, nguon="": xep.append((list(ds), ngay, nguon)) or len(ds))
	g["_keo_va_xep"] = nap("_keo_va_xep", g)
	# HDB-TT là đơn Sales tạm tính gọi đích danh (Codex #488 vòng 3 P2): không kéo, không xếp.
	kq = nap("keo_va_ghi_so", g)(ds='["HDB-1","Q-1","HDB-TT"]', chay_thu=0)
	la("đổi ngày qua cửa chung", da_doi, [("HDB-1", "2026-10-18"), ("Q-1", "2026-10-18")])
	la("xếp ghi sổ đủ hai", xep, [(["HDB-1", "Q-1"], "2026-10-18", "keo")])
	la("đếm", (kq["keo"], kq["da_xep"], kq["loi"]), (2, 2, []))
	dung("không tự ghi sổ trong yêu cầu web", "si.submit()" not in _than("keo_va_ghi_so") + _than("_keo_va_xep"))


# ------------------------------------------------------------- báo động


@ca("v602 báo động: còn đơn hôm nay chưa ghi sổ thì báo Zalo chủ đề Hoá đơn, loại Cảnh báo; không còn thì im")
def _bao_dong():
	import sys
	from unittest.mock import patch
	gui = []
	kz = NS(bao_hoac_ghi_loi=lambda *a, **kw: gui.append((a, kw)) or ["Z1"])
	for rows, mong in (([D(name="S1", vgb_quay="", grand_total=100, custom_pancake_display_id="91"),
			D(name="Q1", vgb_quay="TCV", grand_total=50)], 1), ([], 0)):
		gui.clear()
		f = NS(set_user=lambda *a: None, db=NS(commit=lambda: None), log_error=lambda *a, **kw: None, get_traceback=lambda: "")
		g = dict(frappe=f, cfg=lambda: D(tu_ghi_so_bat=1, tu_ghi_so_quay="TCV", pancake_shop_id="S"),
			cint=lambda x: int(x or 0), flt=float, _khach_le=lambda: "", _con_nhap=lambda ngay, q: rows,
			_quay_bat_cfg=lambda c: ["TCV"], _sepay_theo_don=lambda *a: {}, _ly_do_treo=lambda r, s: "san_sang",
			_gan_can_ck=lambda ds: None,  # v659 Codex #567: chuông gắn số phải chuyển khoản một lượt
			ghi_so_dieu_kien=NS(ly_do=lambda r, **kw: "chua_ve_tien"), hddt_bu=hddt_bu,
			now_datetime=lambda: datetime(2026, 10, 17, 23, 20), LY_DO_TREO={"chua_ve_tien": "Chưa về tiền"})
		with patch.dict(sys.modules, {"vagabond.kenh_zalo": kz}):
			import vagabond
			co = hasattr(vagabond, "kenh_zalo")
			cu = getattr(vagabond, "kenh_zalo", None)
			vagabond.kenh_zalo = kz
			try:
				nap("bao_dong_ghi_so", g)("2026-10-17")
			finally:
				if co:
					vagabond.kenh_zalo = cu
				else:
					delattr(vagabond, "kenh_zalo")
		la("%d đơn: số tin" % len(rows), len(gui), mong)
		if mong:
			a, kw = gui[0]
			la("loại, chủ đề", a[:2], ("canh_bao", "hoa_don"))
			dung("tiêu đề có số đơn", "còn 2 đơn chưa ghi sổ" in a[2])
			la("chống trùng theo ngày giờ", kw["khoa"], "ghi-so-ket:2026-10-17:23:20")


@ca("v602 thuần (Codex #488 vòng 6 P1): qua ngày thì không phát hành tờ của hôm trước")
def _con_phat_hanh():
	la("cùng ngày, được phát hành", hddt_bu.con_phat_hanh(True, "2026-10-17", "2026-10-17"), True)
	la("qua nửa đêm: không", hddt_bu.con_phat_hanh(True, "2026-10-17", "2026-10-18"), False)
	la("đang hoãn thì vẫn hoãn", hddt_bu.con_phat_hanh(False, "2026-10-17", "2026-10-17"), False)


@ca("v602 lượt riêng (Codex #488 vòng 6 P1): xếp trước nửa đêm, chạy sau 0h thì ghi sổ mà không phát hành")
def _luot_qua_dem():
	goi = []
	si = D(name="HDB-9", docstatus=0, posting_date="2026-10-17", vgb_quay="TCV")
	f = NS(set_user=lambda *a: None, db=NS(sql=lambda q: None), log_error=lambda *a, **kw: None,
		get_doc=lambda dt, ten: si)
	g = dict(frappe=f, hddt_bu=hddt_bu, _khoa_dong_bo=lambda **kw: "K", _mo_khoa_dong_bo=lambda k: None,
		_ly_do_xep=lambda *a, **kw: "", _sepay_theo_don=lambda *a: None, cfg=lambda: D(),
		_ghi_so_mot_don=lambda s, sp=None, cho_xuat=True: goi.append(cho_xuat) or (1, 0, ""),
		nowdate=lambda: "2026-10-18")
	nap("ghi_so_mot_don_nen", g)("HDB-9", "2026-10-17", cho_xuat=True)
	la("ghi sổ, cờ phát hành tắt", goi, [False])
	g["nowdate"] = lambda: "2026-10-17"
	nap("ghi_so_mot_don_nen", g)("HDB-9", "2026-10-17", cho_xuat=True)
	la("cùng ngày vẫn phát hành", goi[-1], True)


@ca("v602 báo động (Codex #488 vòng 6 P2): mốc báo theo giờ chuỗi đã khai, không báo trước khi chuỗi chạy")
def _moc_bao_dong():
	la("chuỗi 23:00", hddt_bu.moc_bao_dong("23:00"), ["23:20", "23:45"])
	la("chuỗi 23:30", hddt_bu.moc_bao_dong("23:30"), ["23:50", "23:55"])
	la("chuỗi 23:40", hddt_bu.moc_bao_dong("23:40"), ["23:55"])
	la("chuỗi 22:00", hddt_bu.moc_bao_dong("22:00"), ["22:20", "22:45"])
	dung("23:20 báo khi chuỗi 23:00", hddt_bu.den_luc_bao_dong("23:21", "23:00"))
	dung("23:20 không báo khi chuỗi 23:30", not hddt_bu.den_luc_bao_dong("23:20", "23:30"))
	dung("23:50 báo khi chuỗi 23:30", hddt_bu.den_luc_bao_dong("23:50", "23:30"))
	dung("23:25 không phải mốc", not hddt_bu.den_luc_bao_dong("23:25", "23:00"))
	gui = []
	g = dict(cfg=lambda: D(tu_ghi_so_gio="23:30"), _gio_hop_le=lambda x: x or "23:00", hddt_bu=hddt_bu,
		now_datetime=lambda: datetime(2026, 10, 18, 23, 20), nowdate=lambda: "2026-10-18",
		bao_dong_ghi_so=lambda ngay: gui.append(ngay))
	fn = nap("bao_dong_ghi_so_toi", g)
	fn()
	la("23:20 với chuỗi 23:30: không báo", gui, [])
	g["now_datetime"] = lambda: datetime(2026, 10, 18, 23, 50, 40)
	fn()
	la("23:50: báo", gui, ["2026-10-18"])


@ca("v602 phát hành sau rải (Codex #488 vòng 7 P1): qua nửa đêm giữa vòng thì dừng phát hành và ký")
def _sau_rai_qua_dem():
	dem = {"n": 0}

	def trong_ngay(d):
		dem["n"] += 1
		return dem["n"] <= 1
	fn, su = _g_sau_rai(trong_ngay=trong_ngay)
	fn("2026-10-17", ["Q1", "S1", "S2"], [])
	la("chỉ phát hành phiếu trước nửa đêm, không ký", [x for x in su if x[0] in ("ph", "ky")], [("ph", "Q1")])
	la("ghi dấu lý do dừng, là lỗi thật", su[-1], ("log", "Vagabond: phát hành trong ngày 2026-10-17"))


def _g_lo(trong):
	goi = []
	g = dict(frappe=NS(log_error=lambda *a, **kw: None, get_traceback=lambda: ""), hddt_bu=hddt_bu,
		hddt_cho_xuat=NS(bo_sung_nguon=lambda ngay: []),
		MOI_LO_HDDT=20, TOI_DA_LO_HDDT=40, QUA_NUA_DEM="qua %s", _con_trong_ngay=trong,
		_goi_server_script=lambda ten, ts: goi.append(ten) or {"tim_thay": 20, "tao_ok": 20, "can_ky": 20, "da_ky": 20, "loi": []})
	return g, goi


@ca("v602 phát hành, ký theo lô (Codex #488 vòng 7 P1): kiểm lại ngày trước MỖI lô; đường ngày cũ không bị chặn")
def _lo_qua_dem():
	dem = {"n": 0}

	def trong(d):
		dem["n"] += 1
		return dem["n"] <= 2
	g, goi = _g_lo(trong)
	kq = nap("_phat_hanh_theo_lo", g)("2026-10-17", trong_ngay="2026-10-17")
	la("dừng sau 2 lô khi qua nửa đêm", len(goi), 2)
	dung("báo lý do", any("qua 2026-10-17" in x for x in kq.get("loi") or []))
	dem["n"] = 0
	g, goi = _g_lo(trong)
	nap("_ky_theo_lo", g)("2026-10-17", trong_ngay="2026-10-17")
	la("ký cũng dừng sau 2 lô", len(goi), 2)
	g, goi = _g_lo(lambda d: False)
	nap("_phat_hanh_theo_lo", g)("2026-10-15")
	dung("đường hoá đơn ngày cũ (không truyền trong_ngay) vẫn chạy", len(goi) >= 1)


@ca("v602 phát hành cuối ngày (Codex #488 vòng 7 P1): truyền ngày của lô cho lô phát hành, ký; qua nửa đêm bỏ phần tờ chờ xuất")
def _cuoi_ngay_qua_dem():
	vet = []
	g = dict(
		frappe=NS(set_user=lambda *a: None, log_error=lambda *a, **k: None,
			db=NS(set_single_value=lambda *a: None, commit=lambda: None)),
		hddt_cho_xuat=NS(tu_doi_chieu_co=lambda **kw: None,
			phat_hanh=lambda *a, **kw: vet.append(("cho_xuat_ph", kw.get("trong_ngay"))) or {"tim_thay": 0, "tao_ok": 0, "loi": []},
			ky=lambda *a, **kw: vet.append(("cho_xuat_ky", kw.get("trong_ngay"))) or {"can_ky": 0, "da_ky": 0, "loi": []}),
		_khoa_hddt=lambda **kw: object(), _mo_khoa_dong_bo=lambda *a: None, _cong_tac_minvoice=lambda: (1, 1),
		_phat_hanh_theo_lo=lambda d, **kw: vet.append(("lo", kw.get("trong_ngay"))) or {"tim_thay": 1, "tao_ok": 1, "loi": []},
		_ky_theo_lo=lambda d, **kw: vet.append(("ky", kw.get("trong_ngay"))) or {"can_ky": 1, "da_ky": 1, "loi": []},
		_gop_cho_xuat=lambda a, b: dict(a, loi_cho_xuat=[]), _goi_server_script=None,
		_con_trong_ngay=lambda d: False,
		hddt_bu=hddt_bu, now_datetime=lambda: datetime(2026, 10, 18, 0, 1), cint=lambda x: int(x or 0))
	nap("phat_hanh_cuoi_ngay", g)("2026-10-17", 3, 0)
	la("lô nhận ngày của lô, phần tờ chờ xuất bỏ khi qua nửa đêm", vet, [("lo", "2026-10-17"), ("ky", "2026-10-17")])
	# Codex #488 vòng 8: còn trong ngày thì tờ chờ xuất cũng nhận ngày để tự
	# kiểm lại trước MỖI tờ.
	vet.clear()
	g["_con_trong_ngay"] = lambda d: True
	g["now_datetime"] = lambda: datetime(2026, 10, 17, 23, 30)
	nap("phat_hanh_cuoi_ngay", g)("2026-10-17", 3, 0)
	la("tờ chờ xuất nhận ngày của lô", [x for x in vet if x[0].startswith("cho_xuat")],
		[("cho_xuat_ph", "2026-10-17"), ("cho_xuat_ky", "2026-10-17")])


def _nap_cx(ten, g):
	"""Nạp một hàm từ hddt_cho_xuat.py vào không gian tên giả."""
	src = GOC / "hddt_cho_xuat.py"
	fn = next(n for n in ast.parse(src.read_text()).body if isinstance(n, ast.FunctionDef) and n.name == ten)
	exec(compile(ast.Module(body=[fn], type_ignores=[]), str(src), "exec"), g)
	return g[ten]


@ca("v602 tờ chờ xuất (Codex #488 vòng 8 P1): kiểm lại ngày trước MỖI tờ khi phát hành, ký; đường thử lại hẹn hôm qua không bị chặn")
def _cho_xuat_tung_to():
	ngay = {"v": "2026-10-17"}
	goi = []

	def kb(ten, ts):
		goi.append(ts["phieu"])
		ngay["v"] = "2026-10-18"  # tờ đầu xong thì qua nửa đêm
		return {"tim_thay": 1, "tao_ok": 1, "da_ky": 1, "loi": []}
	g = dict(nowdate=lambda: ngay["v"], QUA_NUA_DEM="qua %s", frappe=NS(log_error=lambda *a, **kw: None,
		get_traceback=lambda: "", db=NS(get_all=lambda *a, **kw: ["T1", "T2", "T3"])),
		ds_cho_xuat=lambda d: [D(name="T1"), D(name="T2"), D(name="T3")], cint=lambda x: int(x or 0),
		getdate=lambda x: x, TRUONG_NGAY_XUAT="vgb_hddt_ngay_xuat",
		gom_ket_qua=lambda ds: {"tim_thay": sum(int(x.get("tim_thay") or 0) for x in ds),
			"tao_ok": sum(int(x.get("tao_ok") or 0) for x in ds), "loi": sum((x.get("loi") or [] for x in ds), [])})
	_nap_cx("_qua_ngay", g)
	kq = _nap_cx("phat_hanh", g)("2026-10-17", kb, trong_ngay="2026-10-17")
	la("phát hành dừng sau tờ đầu", goi, ["T1"])
	dung("báo lý do", "qua 2026-10-17" in kq["loi"])
	goi.clear()
	ngay["v"] = "2026-10-17"
	kq = _nap_cx("ky", g)("2026-10-17", kb, trong_ngay="2026-10-17")
	la("ký dừng sau tờ đầu", (goi, kq["da_ky"]), (["T1"], 1))
	goi.clear()
	ngay["v"] = "2026-10-18"
	_nap_cx("phat_hanh", g)("2026-10-17", kb)
	la("không truyền trong_ngay (thử lại tờ hẹn hôm qua): làm đủ", goi, ["T1", "T2", "T3"])
	nhip_bu = _than("xuat_hddt_con_thieu_tu_dong")
	dung("nhịp bù truyền ngày cho lượt HÔM NAY", "tn = str(d) if d == hom_nay else None" in nhip_bu
		and "hddt_cho_xuat.phat_hanh(str(d), _goi_server_script, trong_ngay=tn)" in nhip_bu
		and "_phat_hanh_theo_lo(str(d), trong_ngay=tn)" in nhip_bu)


@ca("v602 lịch: báo động 23:20, 23:45 và 07:30; chủ đề Hoá đơn có ở máy chủ và màn Cài đặt")
def _lich():
	h = (GOC / "hooks.py").read_text()
	# Codex #488 vòng 7 (P2): giờ chuỗi khai được ngoài giờ 23, nên nhịp chạy cả ngày.
	dung("nhịp 5 phút cả ngày", '"*/5 * * * *", []).append("vagabond.ban_hang.bao_dong_ghi_so_toi")' in h)
	dung("07:30 sáng", '"30 7 * * *", []).append("vagabond.ban_hang.bao_dong_ghi_so_sang")' in h)
	# Đọc hằng số từ mã nguồn, không import (kenh_zalo cần frappe.utils thật).
	kz = {}
	for n in ast.parse((GOC / "kenh_zalo.py").read_text()).body:
		if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in ("CHU_DE", "TEN_CHU_DE"):
			kz[n.targets[0].id] = ast.literal_eval(n.value)
	dung("máy chủ có chủ đề hoa_don", "hoa_don" in kz["CHU_DE"] and kz["TEN_CHU_DE"]["hoa_don"] == "Hoá đơn")
	js = (GOC / "public" / "js" / "cai_dat_loi_chung.js").read_text()
	dung("màn Cài đặt có chủ đề và dòng giải thích", "'hoa_don'" in js and "hoa_don: ['🧾', 'Hoá đơn'," in js)
