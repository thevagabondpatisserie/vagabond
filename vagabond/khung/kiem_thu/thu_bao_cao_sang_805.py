# -*- coding: utf-8 -*-
"""v805 (#760) bản tin sáng Telegram chạy trên máy chủ ERP (bao_cao_sang_meta.py) và
phần đọc thêm số hội thoại, lượt mua, doanh thu theo Meta trong lượt 07:13
(quang_cao_meta.py).

Ca chốt các bẫy anh Việt nêu 14/12/2026: nguồn thiếu không được thành 0, nguồn
này lỗi nguồn kia vẫn chạy, ngày 1 lấy tháng trước, chạy lại không gửi trùng,
hết giờ chờ sau khi Telegram có thể đã nhận thì chỉ gửi lại một lần có nhãn, dấu
đang gửi phải ghi trước lời gọi gửi, công tắc tắt thì không gửi, điểm nhịp công
khai không lộ số. Kênh gửi là kênh giả, dữ liệu là dữ liệu giả cùng dạng.
"""

import json
import os
import re
import unittest.mock as um
from datetime import date, datetime, timedelta, timezone

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import bao_cao_sang_meta as B  # noqa: E402
from vagabond import quang_cao_meta as Q  # noqa: E402
from vagabond import quang_cao_meta_gio as G  # noqa: E402

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TK1, TK2, TK3 = "act_100000805", "act_200000805", "act_300000805"


def _vn(y, m, d, h, mi=0):
	"""Giờ Việt Nam đổi ra UTC có múi giờ."""
	return datetime(y, m, d, h, mi, tzinfo=B.MUI_GIO_VN).astimezone(timezone.utc)


def _r(ngay, tk, tien, tin=0, mua=0, dt=0, co=1, tt="VND"):
	return {"ngay": ngay, "tai_khoan": tk, "so_tien": tien, "tien_te": tt, "hoi_thoai": tin, "luot_mua": mua,
		"doanh_thu_meta": dt, "co_ket_qua": co}


# ------------------------------------------------------------ ngày, tháng


@ca("v805 bản tin: ngày số liệu là hôm qua giờ VN; ngày 1 lấy cả tháng trước; 01/03 lấy tháng 2; chưa 08:00 không gửi")
def _ngay():
	la("14/12 08:00 -> 13/12", B.ngay_bao(_vn(2026, 12, 14, 8)), date(2026, 12, 13))
	la("lũy kế từ 01/12", B.dau_thang(B.ngay_bao(_vn(2026, 12, 14, 8))), date(2026, 12, 1))
	la("01/01 -> 31/12 năm trước", B.ngay_bao(_vn(2027, 1, 1, 8)), date(2026, 12, 31))
	la("ngày 1 lũy kế cả tháng trước", B.dau_thang(B.ngay_bao(_vn(2027, 1, 1, 8))), date(2026, 12, 1))
	la("01/03 -> 28/02", B.ngay_bao(_vn(2027, 3, 1, 8)), date(2027, 2, 28))
	la("nửa đêm 00:30 VN vẫn là hôm qua theo VN (UTC còn ngày trước)", B.ngay_bao(_vn(2026, 12, 14, 0, 30)), date(2026, 12, 13))
	dung("07:59 chưa gửi", not B.toi_gio_gui(_vn(2026, 12, 14, 7, 59)))
	dung("08:00 gửi", B.toi_gio_gui(_vn(2026, 12, 14, 8)))


# ------------------------------------------------------------ số Meta


@ca("v805 bản tin: tài khoản lỗi hay chưa đọc xong không cộng phần nào, ghi Thiếu nguồn; dòng chưa có số kết quả thì số kết quả là thiếu, không phải 0")
def _tong_hop():
	d = date(2026, 12, 13)
	tt = {TK1: {"moc": "2026-12-13", "ten": "TK giả 1"}, TK2: {"moc": "2026-12-12", "ten": "TK giả 2"},
		TK3: {"moc": "2026-12-13", "loi": "Mã truy cập Meta đã hết hạn.", "ten": "TK giả 3"}}
	dong = [
		_r("2026-12-13", TK1, 100000, 5, 1, 400000),
		_r("2026-12-02", TK1, 50000, 2, 0, 0),
		_r("2026-11-30", TK1, 999999, 9, 9, 9),  # tháng trước: không vào lũy kế 12
		_r("2026-12-13", TK2, 777777, 7, 7, 7),  # chưa đọc xong 13/12
		_r("2026-12-13", TK3, 888888, 8, 8, 8),  # đang lỗi
	]
	m = B.tong_hop_meta(dong, tt, [TK1, TK2, TK3], d)
	v = m["tien_te"]["VND"]
	la("chi hôm qua chỉ TK1", v["chi_ngay"], 100000.0)
	la("lũy kế tháng 12 chỉ TK1", v["chi_thang"], 150000.0)
	la("hội thoại tháng", v["tin_thang"], 7)
	la("doanh thu hôm qua", v["dt_ngay"], 400000.0)
	la("hai tài khoản thiếu", len(m["thieu"]), 2)
	dung("nêu tài khoản chưa đọc xong", any("TK giả 2" in x and "chưa đọc xong" in x for x in m["thieu"]))
	dung("nêu mã hết hạn", any("TK giả 3" in x and "hết hạn" in x for x in m["thieu"]))
	# Dòng 02/12 đọc trước v805 (co_ket_qua 0): tiền vẫn cộng, số kết quả tháng là thiếu.
	dong[1] = _r("2026-12-02", TK1, 50000, co=0)
	v = B.tong_hop_meta(dong, tt, [TK1], d)["tien_te"]["VND"]
	la("tiền tháng vẫn đủ", v["chi_thang"], 150000.0)
	la("kết quả tháng thiếu, không 0", (v["dt_thang"], v["tin_thang"], v["mua_thang"]), (None, None, None))
	la("kết quả hôm qua đủ", (v["dt_ngay"], v["tin_ngay"]), (400000.0, 5))
	# Tài khoản đọc xong mà Meta không trả dòng nào: 0 thật, có số.
	m = B.tong_hop_meta([], {TK1: {"moc": "2026-12-13"}}, [TK1], d)
	la("0 thật", (m["co_so"], m["tien_te"]["VND"]["chi_ngay"]), (True, 0.0))
	# Không tài khoản nào dùng được: không có số, không phải 0.
	m = B.tong_hop_meta(dong, {TK1: {"moc": "2026-12-10"}}, [TK1], d)
	la("không có số", (m["co_so"], m["tien_te"]), (False, {}))
	# Hai tiền tệ không cộng.
	m = B.tong_hop_meta([_r("2026-12-13", TK1, 10, tt="USD"), _r("2026-12-13", TK1, 1000)], {TK1: {"moc": "2026-12-13"}}, [TK1], d)
	la("hai bảng tiền tệ", sorted(m["tien_te"]), ["USD", "VND"])
	la("phần trăm mẫu 0 là chưa tính được", (B.phan_tram(10, 0), B.phan_tram(10, None), B.phan_tram(25, 100)), (None, None, "25,0%"))
	la("định dạng tiền", (B.tien(1234567), B.tien(10, "USD")), ("1.234.567đ", "10 USD"))


@ca("v805 bản tin: chữ ghi ƯỚC TÍNH, thiếu số ghi 'thiếu số' không ghi 0; GitHub lỗi vẫn có phần Meta; Meta thiếu vẫn có phần GitHub")
def _chu():
	d = date(2026, 12, 13)
	luc = _vn(2026, 12, 14, 8)
	m = B.tong_hop_meta([_r("2026-12-13", TK1, 100000, 5, 1, 400000), _r("2026-12-01", TK1, 1, co=0)],
		{TK1: {"moc": "2026-12-13"}, TK2: {"loi": "Chưa kết nối được tới Meta."}}, [TK1, TK2], d)
	chu = B.soan_tin(d, m, None, "GitHub đang giới hạn lượt đọc.", luc)
	dung("có ước tính", "ƯỚC TÍNH" in chu)
	dung("chi hôm qua", "Chi tiêu hôm qua: 100.000đ" in chu)
	dung("lũy kế 01/12-13/12", "Lũy kế 01/12-13/12: 100.001đ" in chu)
	dung("tháng thiếu số kết quả", "Hội thoại mới: hôm qua 5, tháng thiếu số" in chu)
	dung("tỷ lệ hôm qua", "hôm qua 25,0%" in chu)
	dung("GitHub thiếu vẫn gửi phần Meta", "Chưa đọc được GitHub" in chu and "THIẾU NGUỒN" in chu)
	dung("nêu tài khoản lỗi", "Chưa kết nối được tới Meta" in chu)
	chu = B.soan_tin(d, {"co_so": False, "tien_te": {}, "thieu": ["Meta: lỗi giả."]}, B.tien_do({"body": ""}, [], []), "", luc)
	dung("Meta thiếu: không có dòng số 0", "Chi tiêu hôm qua" not in chu and "Chưa có số Meta" in chu)
	dung("vẫn có tiến độ", "TIẾN ĐỘ #760" in chu and "Link: https://github.com/" in chu)
	dung("gửi lại có nhãn", B.soan_tin(d, None, None, "x", luc, gui_lai=True).startswith("[Gửi lại, có thể trùng]"))
	dai = B.soan_tin(d, {"co_so": False, "tien_te": {}, "thieu": ["x" * 200] * 40}, None, "y", luc)
	dung("cắt dưới trần Telegram", len(dai) <= B.TOI_DA_KY_TU)
	dung("không em dash, en dash", chr(0x2014) not in chu and chr(0x2013) not in chu)


# ------------------------------------------------------------ tiến độ #760


THAN = """## Các PR
- [ ] **M01 · Khách chưa chốt và đơn bỏ dở.** Nối...
- [x] **M02 · Hôm nay.** Gom...
- [ ] **M03 · Lịch dịp.** Một...
"""


@ca("v805 tiến độ #760: tách đã nhận, có PR, đã rà (đúng SHA đầu), đã gộp, đã lên site (có biên nhận); kẹt theo nhãn [BỊ CHẶN] mới nhất")
def _tien_do():
	la("đọc 3 phần", [x[:1] + x[2:] for x in B.doc_phan_issue(THAN)], [("M01", False), ("M02", True), ("M03", False)])
	nhan = B.phan_da_nhan([{"body": "**[Claim] Claude nhận làm chính #760**", "user": {"login": "u"}},
		{"body": "[Claim M02] Người viết | Codex", "user": {"login": "u"}}])
	la("claim", nhan, {"M00": "Claude", "M02": "Codex"})
	luc = _vn(2026, 12, 14, 8)
	pr_site = B.trang_thai_pr({"number": 1, "title": "v805: bản tin sáng (#760)", "state": "closed",
		"pull_request": {"merged_at": "2026-12-14T00:00:00Z"}, "head": {"ref": "claude/x"}}, B.SITE_CO)
	la("gộp và có bằng chứng phát hành là lên site", (pr_site["trang_thai"], pr_site["phan"], pr_site["ai"]), (B.B_SITE, "M00", "Claude"))
	pr_gop = B.trang_thai_pr({"number": 2, "title": "v806: M01 khách chưa chốt", "state": "closed",
		"merged_at": "2026-12-14T00:00:00Z"}, None)
	la("gộp mà chưa có bằng chứng", pr_gop["trang_thai"], B.B_GOP)
	ra_cu = [{"user": {"login": "chatgpt-codex-connector[bot]"}, "commit_id": "cu", "body": "Didn't find any major issues"}]
	pr_mo = {"number": 3, "title": "v807: M01 phần 2", "state": "open", "head": {"sha": "moi", "ref": "codex/y"},
		"updated_at": "2026-12-14T00:00:00Z"}
	la("rà bản cũ thì chưa tính rà", B.trang_thai_pr(pr_mo, None, ra_cu)["trang_thai"], B.B_PR)
	ra_moi = [dict(ra_cu[0], commit_id="moi")]
	la("rà đạt đúng SHA", B.trang_thai_pr(pr_mo, None, ra_moi)["trang_thai"], B.B_RA)
	la("có góp ý", B.trang_thai_pr(pr_mo, None, [dict(ra_moi[0], body="P1: lỗi")])["trang_thai"], B.B_GOP_Y)
	cmt = [{"body": "[BỊ CHẶN]\nthiếu mã", "html_url": "u1"}, {"body": "ghi chú thường"}]
	la("kẹt theo nhãn", B.trang_thai_pr(pr_mo, None, [], cmt, luc)["ket"], "bị chặn: u1")
	cmt.append({"body": "[ĐÃ ĐẨY - CHỜ KIỂM]\nđã gỡ", "html_url": "u2"})
	la("nhãn mới hơn gỡ kẹt", B.trang_thai_pr(pr_mo, None, [], cmt, luc)["ket"], "")
	cu = dict(pr_mo, updated_at="2026-12-10T00:00:00Z")
	dung("đứng yên 2 ngày là kẹt", "đứng yên" in B.trang_thai_pr(cu, None, [], [], luc)["ket"])
	td = B.tien_do({"body": THAN}, [{"body": "[Claim M03] Claude"}], [pr_site, pr_gop, B.trang_thai_pr(pr_mo, None, ra_moi)])
	bang = {x["ma"]: x["trang_thai"] for x in td["phan"]}
	la("trạng thái từng phần", bang, {"M00": B.B_SITE, "M01": B.B_GOP, "M02": B.B_CHUA, "M03": B.B_NHAN})
	chu = B.soan_tin(date(2026, 12, 13), None, td, "", luc)
	dung("đếm", "Đã nhận 3/4 phần. Có PR 2, đã rà đạt 0, đã gộp 2, đã lên site 1." in chu)
	dung("chưa ai nhận", "Chưa ai nhận: M02" in chu)
	chu2 = B.soan_tin(date(2026, 12, 13), None, td, "", luc, bam_cu=B.bam_tien_do(td))
	dung("không đổi thì nói rõ", "Không có thay đổi" in chu2 and "Không có thay đổi" not in chu)


# ------------------------------------------------------------ chống trùng, gửi


@ca("v805 gửi: chạy lại không gửi trùng; đang gửi dưới 10 phút bỏ qua; chưa rõ gửi lại đúng một lần có nhãn; lỗi chắc chắn thử tối đa 3")
def _quyet_dinh():
	luc = _vn(2026, 12, 14, 8, 20)
	la("chưa có", B.quyet_dinh(None, luc), ("gui", False))
	la("đã gửi", B.quyet_dinh({"tt": B.TT_DA_GUI}, luc), ("bo_qua", False))
	la("đang gửi 5 phút", B.quyet_dinh({"tt": B.TT_DANG_GUI, "luc": (luc - timedelta(minutes=5)).isoformat()}, luc), ("bo_qua", False))
	la("đang gửi 20 phút là chưa rõ", B.quyet_dinh({"tt": B.TT_DANG_GUI, "luc": (luc - timedelta(minutes=20)).isoformat()}, luc), ("gui", True))
	la("chưa rõ lần đầu", B.quyet_dinh({"tt": B.TT_CHUA_RO}, luc), ("gui", True))
	la("chưa rõ đã gửi lại", B.quyet_dinh({"tt": B.TT_CHUA_RO, "da_gui_lai": 1}, luc), ("bo_qua", False))
	la("lỗi lần 2", B.quyet_dinh({"tt": B.TT_LOI, "lan": 2}, luc), ("gui", False))
	la("lỗi lần 3 dừng", B.quyet_dinh({"tt": B.TT_LOI, "lan": 3}, luc), ("bo_qua", False))
	la("kết nối hỏng là lỗi chắc", B.phan_loai_gui("ket_noi")[0], B.TT_LOI)
	la("hết giờ là chưa rõ", B.phan_loai_gui("het_gio")[0], B.TT_CHUA_RO)
	la("200 khớp chat", B.phan_loai_gui(None, 200, {"ok": True, "result": {"message_id": 9, "chat": {"id": 123, "type": "private"}}}, "123"),
		(B.TT_DA_GUI, "", 9))
	la("200 lệch chat là chưa rõ", B.phan_loai_gui(None, 200, {"ok": True, "result": {"message_id": 9, "chat": {"id": 5}}}, "123")[0], B.TT_CHUA_RO)
	dung("401 báo mã bot", "Mã bot" in B.phan_loai_gui(None, 401, {})[1])
	la("5xx chưa rõ", B.phan_loai_gui(None, 502, None)[0], B.TT_CHUA_RO)
	la("thiếu cấu hình", len(B.kiem_cau_hinh(1, False, False, "")), 2)
	la("tắt thì không đòi gì", B.kiem_cau_hinh(0, False, False, ""), [])
	la("đủ", B.kiem_cau_hinh(1, True, True, "123456789"), [])
	s = B.che("https://api.telegram.org/bot123456:ABCdef_ghi-jk/sendMessage ghp_abcDEF123", ("zzz",))
	dung("che mã bot, mã GitHub", "ABCdef" not in s and "ghp_abc" not in s)


class _Site:
	"""Bản giả tabSingles, khoá và Error Log cho chay()."""

	def __init__(self, bat=1, token="123456:" + "A" * 30, chat="123456789"):
		self.o = {"bao_cao_sang_bat": bat, "bao_cao_sang_tg_chat": chat,
			"bao_cao_sang_ghep": json.dumps({"bot": "123456", "chat": chat, "kieu": "private", "nguoi": "gd@x"})}
		self.mat = {"bao_cao_sang_tg_token": token}
		self.vet = []

	def sql(self, q, a=None, **k):
		if "get_lock" in q:
			return [[1]]
		return [[1]]

	def set_single_value(self, dt, f, v):
		self.o[f] = v
		self.vet.append(("ghi", json.loads(v) if f == "bao_cao_sang_trang_thai" else v))

	def commit(self):
		self.vet.append(("commit",))

	def tt(self):
		return json.loads(self.o.get("bao_cao_sang_trang_thai") or "{}")


def _rieng(token, chat):
	return {"id": int(chat), "type": "private", "first_name": "Giam"}, ""


def _chay(site, luc, gui, doc_chat_tg=_rieng):
	db = B.frappe.db
	with um.patch.object(B, "_o", lambda f: site.o.get(f)), um.patch.object(B, "_mat", lambda f: site.mat.get(f, "")), \
			um.patch.object(db, "sql", site.sql), um.patch.object(db, "set_single_value", site.set_single_value, create=True), \
			um.patch.object(db, "commit", site.commit), \
			um.patch.object(B.frappe, "log_error", lambda *a, **k: site.vet.append(("log", a)), create=True), \
			um.patch.object(B, "doc_meta", lambda d: B.tong_hop_meta([_r(str(d), TK1, 1000)], {TK1: {"moc": str(d)}}, [TK1], d)), \
			um.patch.object(B, "doc_github", lambda luc, v: B.tien_do({"body": THAN}, [], [])), \
			um.patch.object(B, "_appver", lambda: 805), \
			um.patch.object(B, "_bay_gio", lambda: luc):
		return B.chay(luc, gui, doc_chat_tg)


@ca("v805 chay: tắt thì không gửi; thiếu cấu hình không gửi; gửi một lần, chạy lại không gửi; dấu đang gửi đã commit TRƯỚC khi gọi gửi; chưa rõ gửi lại một lần có nhãn")
def _chay_ca():
	gui = []

	def kenh_gia(token, chat, chu):
		gui.append(chu)
		return B.TT_DA_GUI, "", 77

	s = _Site(bat=0)
	la("tắt", _chay(s, _vn(2026, 12, 14, 8), kenh_gia), {"tt": B.TT_TAT})
	la("tắt thì kênh giả không nhận gì", gui, [])
	s = _Site(chat="")
	la("thiếu mã chat", _chay(s, _vn(2026, 12, 14, 8), kenh_gia)["tt"], B.TT_CAU_HINH)
	la("thiếu cấu hình không gửi", gui, [])
	s = _Site()
	dung("chưa 08:00 không gửi", "bo_qua" in _chay(s, _vn(2026, 12, 14, 7, 30), kenh_gia) and not gui)

	thay = []

	def kenh_soi(token, chat, chu):
		thay.append((s.tt()["ngay"]["2026-12-13"]["tt"], s.vet[-1]))
		gui.append(chu)
		return B.TT_DA_GUI, "", 77

	la("gửi được", _chay(s, _vn(2026, 12, 14, 8), kenh_soi)["tt"], B.TT_DA_GUI)
	la("lúc gọi gửi, dấu đang gửi đã lưu và đã commit", thay, [(B.TT_DANG_GUI, ("commit",))])
	la("lưu message_id", s.tt()["ngay"]["2026-12-13"]["mid"], 77)
	_chay(s, _vn(2026, 12, 14, 8, 20), kenh_soi)
	_chay(s, _vn(2026, 12, 14, 8, 40), kenh_soi)
	la("08:20, 08:40 không gửi trùng", len(gui), 1)
	dung("bản tin có số giả và tiến độ", "1.000đ" in gui[0] and "TIẾN ĐỘ #760" in gui[0])

	gui.clear()
	s = _Site()

	def het_gio(token, chat, chu):
		gui.append(chu)
		return B.TT_CHUA_RO, "Hết giờ chờ Telegram trả lời; có thể đã gửi.", None

	_chay(s, _vn(2026, 12, 14, 8), het_gio)
	_chay(s, _vn(2026, 12, 14, 8, 20), het_gio)
	_chay(s, _vn(2026, 12, 14, 8, 40), het_gio)
	la("chưa rõ: gửi lần đầu và đúng một lần gửi lại", len(gui), 2)
	dung("lần gửi lại có nhãn", gui[1].startswith("[Gửi lại, có thể trùng]") and not gui[0].startswith("[Gửi lại"))
	dung("Error Log có ghi, không lộ mã", any(v[0] == "log" for v in s.vet) and "AAAA" not in json.dumps(s.tt()))

	gui.clear()
	s = _Site()
	_chay(s, _vn(2026, 12, 31, 8), kenh_gia)
	_chay(s, _vn(2027, 1, 1, 8), kenh_gia)
	la("mỗi ngày một bản, kể cả không đổi", len(gui), 2)
	dung("ngày sau báo không đổi", "Không có thay đổi" in gui[1])
	n = B.nhip_ra_ngoai(s.tt(), _vn(2027, 1, 1, 9), 1)
	la("điểm nhịp chỉ có ngày, trạng thái", sorted(n), ["bat", "can_co", "luc_chay", "ngay_bao", "tt"])
	la("điểm nhịp đúng ngày", (n["ngay_bao"], n["tt"], n["can_co"]), ("2026-12-31", B.TT_DA_GUI, "2026-12-31"))
	dung("điểm nhịp không có số tiền", "1000" not in json.dumps(n))


# ------------------------------------------------------------ nguồn 07:13


@ca("v805 lượt 07:13: đọc thêm actions trong cùng lời gọi; dòng cũ thiếu số kết quả được ghi lại; số kết quả đổi thì ghi; trùng thì không")
def _doc_them():
	dung("TRUONG có actions, action_values", "actions" in Q.TRUONG.split(",") and "action_values" in Q.TRUONG.split(","))
	it = {"date_start": "2026-12-13", "date_stop": "2026-12-13", "campaign_id": "c1", "spend": "1000", "account_currency": "VND",
		"actions": [{"action_type": Q.TIN, "value": "3"}, {"action_type": "omni_purchase", "value": "2"}, {"action_type": "purchase", "value": "2"}],
		"action_values": [{"action_type": "omni_purchase", "value": "500000"}, {"action_type": "purchase", "value": "500000"}]}
	d = Q.doc_dong(it)
	la("số kết quả", (d["hoi_thoai"], d["luot_mua"], d["doanh_thu_meta"], d["co_ket_qua"]), (3, 2, 500000.0, 1))
	n = date(2026, 12, 13)
	k = Q.khoa_dong(TK1, n, "c1")
	ghi, vk = Q.ke_hoach_ghi({k: (1000, "VND")}, [d], TK1, n, n)
	la("dòng cũ hai cột (trước v805) được ghi lại", len(ghi), 1)
	kq = {"hoi_thoai": 3, "luot_mua": 2, "doanh_thu_meta": 500000, "co_ket_qua": 1}
	ghi, vk = Q.ke_hoach_ghi({k: (1000, "VND", kq)}, [d], TK1, n, n)
	la("đủ và trùng thì không ghi", (ghi, vk), ([], []))
	ghi, vk = Q.ke_hoach_ghi({k: (1000, "VND", dict(kq, hoi_thoai=4))}, [d], TK1, n, n)
	la("hội thoại đổi thì ghi", len(ghi), 1)
	ghi, vk = Q.ke_hoach_ghi({k: (1000, "VND", dict(kq, co_ket_qua=0))}, [d], TK1, n, n)
	la("chưa đánh dấu có kết quả thì ghi", len(ghi), 1)
	k2 = Q.khoa_dong(TK1, n, "c2")
	ghi, vk = Q.ke_hoach_ghi({k: (1000, "VND", kq), k2: (0, "VND", dict(kq, doanh_thu_meta=0, luot_mua=0))}, [d], TK1, n, n)
	la("Meta không trả nữa mà còn hội thoại: về 0", vk, [k2])
	ghi, vk = Q.ke_hoach_ghi({k: (1000, "VND", kq)}, [d, dict(d)], TK1, n, n)
	la("hai dòng một chiến dịch một ngày: cộng cả kết quả", (ghi[0]["so_tien"], ghi[0]["hoi_thoai"], ghi[0]["doanh_thu_meta"]),
		(2000.0, 6, 1000000.0))


@ca("v805 lượt 07:13: đọc bù số kết quả từ ngày còn thiếu, chỉ từ ngày 1 tháng trước, không trước ngày bắt đầu")
def _doc_bu():
	tn = date(2026, 11, 1)
	la("không thiếu: như cũ", Q.khoang_doc(date(2026, 12, 13), tn, 3, date(2026, 12, 12)), (date(2026, 12, 10), date(2026, 12, 13)))
	la("thiếu từ 01/12", Q.khoang_doc(date(2026, 12, 13), tn, 3, date(2026, 12, 12), date(2026, 12, 1)), (date(2026, 12, 1), date(2026, 12, 13)))
	la("không trước ngày bắt đầu", Q.khoang_doc(date(2026, 12, 13), date(2026, 12, 5), 3, date(2026, 12, 12), date(2026, 12, 1)),
		(date(2026, 12, 5), date(2026, 12, 13)))
	la("mốc đọc bù 13/12 -> 01/11", Q.moc_doc_bu_ket_qua(date(2026, 12, 13)), date(2026, 11, 1))
	la("mốc đọc bù 31/12 -> 01/11", Q.moc_doc_bu_ket_qua(date(2026, 12, 31)), date(2026, 11, 1))
	la("mốc đọc bù 01/01 -> 01/12 (ngày 1 vẫn đủ tháng trước)", Q.moc_doc_bu_ket_qua(date(2027, 1, 1)), date(2026, 12, 1))


@ca("v805 một nguồn: màn Quảng cáo Meta và lượt 07:13 dùng chung rut_ket_qua; không chỗ nào khác tự viết mã hội thoại")
def _mot_nguon():
	dung("cùng một hàm", G.rut_ket_qua is Q.rut_ket_qua and G.TIN == Q.TIN and G.MUA == Q.MUA)
	cho = []
	for ten in os.listdir(GOC):
		if ten.endswith(".py"):
			with open(os.path.join(GOC, ten), encoding="utf-8") as f:
				if "messaging_conversation_started_7d" in f.read():
					cho.append(ten)
	la("chỉ quang_cao_meta.py khai mã hội thoại", cho, ["quang_cao_meta.py"])


@ca("v805 xuất Excel, CSV: dòng chưa có số kết quả để trống, không ghi 0; CSV có BOM cho Excel")
def _xuat():
	b = B.bang_xuat([_r("2026-12-02", TK1, 5, co=0), _r("2026-12-01", TK1, 7, 1, 1, 10)])
	la("tiêu đề", b[0][0], "Ngày")
	la("sắp theo ngày", [r[0] for r in b[1:]], ["2026-12-01", "2026-12-02"])
	la("thiếu là trống", b[2][7:11], ["", "", "", "Chưa"])
	c = B.csv_tu_bang(b)
	dung("BOM", c.startswith("﻿"))


@ca("v805 cấu hình: lịch 08:00, 08:20, 08:40 gọi chay; ô Cài đặt nối đúng chuỗi insert_after; mã chỉ ở ô Password")
def _cau_hinh():
	with open(os.path.join(GOC, "hooks.py"), encoding="utf-8") as f:
		h = f.read()
	dung("lịch", re.search(r'setdefault\("0,20,40 8 \* \* \*", \[\]\)\.append\("vagabond\.bao_cao_sang_meta\.chay"\)', h))
	o = B.TRUONG_MOI["Vagabond Settings"]
	ten = [x["fieldname"] for x in o]
	for i, x in enumerate(o[1:], 1):
		la("nối %s" % x["fieldname"], x["insert_after"], ten[i - 1])
	la("đầu nhóm sau ô mã sửa ngân sách", o[0]["insert_after"], "meta_ads_ma_sua")
	la("mã là Password", sorted(x["fieldname"] for x in o if x["fieldtype"] == "Password"),
		["bao_cao_sang_gh_token", "bao_cao_sang_tg_token"])
	with open(os.path.join(GOC, "truong_tu_them.py"), encoding="utf-8") as f:
		t = f.read()
	dung("dựng ô sau nhóm quang_cao_meta_gio", t.index('"bao_cao_sang_meta")') > t.index('"quang_cao_meta_gio")'))
	with open(os.path.join(GOC, "vagabond", "doctype", "vagabond_chi_phi_quang_cao_ngay", "vagabond_chi_phi_quang_cao_ngay.json"), encoding="utf-8") as f:
		j = json.load(f)
	cot = {x["fieldname"] for x in j["fields"]}
	dung("bảng có bốn cột mới", {"hoi_thoai", "luot_mua", "doanh_thu_meta", "co_ket_qua"} <= cot)
	dung("đẩy mốc modified", j["modified"] > "2026-11-18 16:00:00")


# ------------------------------------------- chặn #764 lần 2: đúng chat riêng


@ca("Chặn #764 lần 2: chỉ gửi tới chat riêng đã ghép đúng bot; nhóm, kênh, chat riêng khác, chưa ghép, đổi bot hay chat, không kiểm được: 0 lời gọi gửi, không ghi đã gửi")
def _dung_dich():
	luc = _vn(2026, 12, 14, 8)
	CHAT = "123456789"

	def chay_voi(info_loi, site=None, cfg_chat=None):
		site = site or _Site()
		if cfg_chat is not None:
			site.o["bao_cao_sang_tg_chat"] = cfg_chat
		goi = []

		def gui(token, chat, chu):
			goi.append(chat)
			return B.TT_DA_GUI, "", 77

		kq = _chay(site, luc, gui, lambda t, c: info_loi)
		return kq, goi, site

	kq, goi, site = chay_voi(({"id": int(CHAT), "type": "private", "first_name": "Giam"}, ""))
	la("đúng chat riêng đã ghép: gửi đúng một lần", (kq["tt"], goi), (B.TT_DA_GUI, [CHAT]))
	sai = {
		"nhóm": ({"id": int(CHAT), "type": "group"}, ""),
		"siêu nhóm": ({"id": int(CHAT), "type": "supergroup"}, ""),
		"kênh": ({"id": int(CHAT), "type": "channel"}, ""),
		"chat riêng khác": ({"id": 987654321, "type": "private"}, ""),
		"không kiểm được": (None, "không kết nối được Telegram (ConnectTimeout)"),
	}
	for ten, il in sai.items():
		kq, goi, site = chay_voi(il)
		la("%s: 0 lời gọi gửi, trạng thái chặn" % ten, (goi, kq["tt"], site.tt()["ngay"]["2026-12-13"]["tt"]),
			([], B.TT_SAI_DICH, B.TT_SAI_DICH))
		dung("%s: có ghi Error Log" % ten, any(v[0] == "log" for v in site.vet))
	for ten, ghep in (("chưa ghép", ""), ("đổi bot sau khi ghép", json.dumps({"bot": "999", "chat": CHAT, "kieu": "private"})),
			("đổi chat sau khi ghép", json.dumps({"bot": "123456", "chat": "111111111", "kieu": "private"}))):
		st = _Site()
		st.o["bao_cao_sang_ghep"] = ghep
		kq, goi, st = chay_voi(({"id": int(CHAT), "type": "private"}, ""), st)
		la("%s: 0 lời gọi gửi" % ten, (goi, kq["tt"]), ([], B.TT_SAI_DICH))
	dung("đổi mã chat sau khi ghép bị chặn ngay ở bản ghép", "Mã chat đã đổi" in B.kiem_dich("123456:x", "222222222",
		{"bot": "123456", "chat": "111111111", "kieu": "private"}, {"id": 111111111, "type": "private"}, ""))
	kq, goi, site = chay_voi(({"id": -100123456789, "type": "supergroup"}, ""), cfg_chat="-100123456789")
	la("mã nhóm trong Cài đặt: thiếu cấu hình, 0 lời gọi gửi", (goi, kq["tt"]), ([], B.TT_CAU_HINH))
	dung("câu nói rõ chỉ chat riêng", "chỉ gửi chat riêng" in " ".join(kq["loi"]))
	tat = _Site(bat=0)
	kq, goi, _s = chay_voi(({"id": int(CHAT), "type": "private"}, ""), tat)
	la("công tắc tắt: không gửi", goi, [])
	la("chặn thì lượt sau thử lại, có giới hạn", (B.quyet_dinh({"tt": B.TT_SAI_DICH, "lan": 1}, luc)[0],
		B.quyet_dinh({"tt": B.TT_SAI_DICH, "lan": 3}, luc)[0]), ("gui", "bo_qua"))
	la("điểm nhịp chỉ có trạng thái chung", sorted(B.nhip_ra_ngoai({"ngay": {"2026-12-13": {"tt": B.TT_SAI_DICH,
		"loi": "Telegram trả về chat khác " + CHAT}}}, luc, 1)), ["bat", "can_co", "luc_chay", "ngay_bao", "tt"])
	la("trả lời gửi từ nhóm không tính đã gửi", B.phan_loai_gui(None, 200, {"ok": True, "result": {"message_id": 9,
		"chat": {"id": 123, "type": "group"}}}, "123")[0], B.TT_CHUA_RO)


class _Doc(dict):
	def __init__(self, truoc=None, **k):
		super().__init__(**k)
		self._truoc = truoc

	def __getattr__(self, k):
		return self.get(k)

	def __setattr__(self, k, v):
		if k == "_truoc":
			return dict.__setattr__(self, k, v)
		self[k] = v

	def get_doc_before_save(self):
		return self._truoc


def _nem(msg, *a, **k):
	raise ValueError(msg)


@ca("Chặn #764 lần 2: ghép ở Cài đặt cần lưu một lần để thấy tên chat, rồi giám đốc tích xác nhận; nhóm không ghép được; đổi mã chat thì bỏ ghép")
def _ghep_cai_dat():
	TOK = "123456:" + "A" * 30
	rieng = {"id": 123456789, "type": "private", "first_name": "Giam", "last_name": "Doc", "username": "gd"}

	def luu(doc, info=rieng, vai=("Giám đốc",), cu=TOK):
		goi = []

		def dc(t, c):
			goi.append(c)
			return (info, "") if info else (None, "mã bot sai hoặc đã bị thu hồi")
		with um.patch.object(B, "_mat", lambda f: cu), um.patch.object(B, "doc_chat", dc), \
				um.patch.object(B.frappe, "get_roles", lambda *a: list(vai), create=True), \
				um.patch.object(B.frappe, "msgprint", lambda *a, **k: None, create=True), \
				um.patch.object(B.frappe, "throw", _nem, create=True), \
				um.patch.object(B.frappe, "PermissionError", PermissionError, create=True), \
				um.patch.object(B, "_bay_gio", lambda: _vn(2026, 12, 14, 9)):
			B.kiem_luu_cai_dat(doc)
		return doc, goi

	d1, _g = luu(_Doc(None, bao_cao_sang_tg_token="*" * 10, bao_cao_sang_tg_chat="123456789", bao_cao_sang_xac_nhan=1))
	la("lần lưu đầu chỉ hiện tên, chưa ghép dù đã tích", (d1["bao_cao_sang_ghep"], d1["bao_cao_sang_xac_nhan"]), ("", 0))
	dung("hiện tên chat", d1["bao_cao_sang_chat_thay"].startswith("Chat riêng với Giam Doc (@gd)"))
	truoc = _Doc(None, **d1)
	d2, _g = luu(_Doc(truoc, **dict(d1, bao_cao_sang_xac_nhan=1)))
	g = json.loads(d2["bao_cao_sang_ghep"])
	la("giám đốc tích sau khi thấy tên: ghép", (g["bot"], g["chat"], g["kieu"]), ("123456", "123456789", "private"))
	dung("bản ghép không chứa mã bot", "A" * 30 not in d2["bao_cao_sang_ghep"])
	try:
		luu(_Doc(truoc, **dict(d1, bao_cao_sang_xac_nhan=1)), vai=("Sales",))
		dung("người không phải giám đốc bị chặn", False)
	except Exception as e:
		dung("người không phải giám đốc bị chặn", "giám đốc" in str(e))
	for vai in (("System Manager",), ("System Manager", "Administrator", "Accounts Manager")):
		try:
			luu(_Doc(truoc, **dict(d1, bao_cao_sang_xac_nhan=1)), vai=vai)
			dung("chỉ quản trị %s không ghép được (Codex P1)" % "+".join(vai), False)
		except ValueError as e:
			dung("chỉ quản trị %s không ghép được (Codex P1)" % "+".join(vai), "giám đốc" in str(e))
	d2b, _g = luu(_Doc(truoc, **dict(d1, bao_cao_sang_xac_nhan=1)), vai=("System Manager", "AP Giám đốc"))
	dung("AP Giám đốc ghép được", bool(d2b["bao_cao_sang_ghep"]))
	nhom = dict(rieng, type="group")
	d3, _g = luu(_Doc(None, bao_cao_sang_tg_token="*" * 10, bao_cao_sang_tg_chat="123456789"), info=nhom)
	dung("nhóm: báo không dùng được", d3["bao_cao_sang_chat_thay"].startswith("Không dùng được: đây là nhóm"))
	d4, _g = luu(_Doc(_Doc(None, **d3), **dict(d3, bao_cao_sang_xac_nhan=1)), info=nhom)
	la("nhóm: tích cũng không ghép", (d4["bao_cao_sang_ghep"], d4["bao_cao_sang_xac_nhan"]), ("", 0))
	da = _Doc(None, **d2)
	d5, _g = luu(_Doc(da, **dict(d2, bao_cao_sang_tg_chat="987654321")))
	la("đổi mã chat: bỏ ghép, bỏ tích", (d5["bao_cao_sang_ghep"], d5["bao_cao_sang_xac_nhan"]), ("", 0))
	d6, _g = luu(_Doc(da, **dict(d2, bao_cao_sang_tg_token="999999:" + "B" * 30)))
	la("đổi mã bot: bỏ ghép, bỏ tích", (d6["bao_cao_sang_ghep"], d6["bao_cao_sang_xac_nhan"]), ("", 0))
	cu8 = _Doc(None, bao_cao_sang_tg_token="*" * 10, bao_cao_sang_tg_chat="123456789", bao_cao_sang_chat_thay="")
	d8, _g = luu(_Doc(cu8, **dict(cu8, bao_cao_sang_xac_nhan=1)))
	la("tích khi chưa từng thấy tên chat: chưa ghép, hiện tên", (d8["bao_cao_sang_ghep"], d8["bao_cao_sang_xac_nhan"],
		d8["bao_cao_sang_chat_thay"].startswith("Chat riêng")), ("", 0, True))
	cu9 = _Doc(None, **dict(cu8, bao_cao_sang_chat_thay="Chat riêng với Nguoi Khac. Đúng là mình thì tích ô xác nhận rồi Lưu."))
	d9, _g = luu(_Doc(cu9, **dict(cu9, bao_cao_sang_xac_nhan=1)))
	la("tên chat đã đổi so với lúc xem: chưa ghép", d9["bao_cao_sang_ghep"], "")
	d10, goi = luu(_Doc(da, **dict(d2, bao_cao_sang_tg_chat="")))
	la("xoá mã chat: bỏ ghép, không gọi Telegram", (d10["bao_cao_sang_ghep"], d10["bao_cao_sang_xac_nhan"], goi), ("", 0, []))
	d7, goi = luu(_Doc(da, **d2))
	la("lưu lại không đổi gì: giữ ghép, không gọi Telegram", (d7["bao_cao_sang_ghep"], goi), (d2["bao_cao_sang_ghep"], []))


@ca("v805 GitHub: đọc đủ mọi trang (nhãn [BỊ CHẶN] ở trang 2 vẫn thấy); quá trần thì báo lỗi, không coi là đủ; PR không nhắc #760 bị loại")
def _github():
	pr_cmt = [{"body": "ghi chú %d" % i} for i in range(150)] + [{"body": "[BỊ CHẶN]\nthiếu", "html_url": "u-trang-2"}]

	def gh(duong, ma, params=None):
		params = params or {}
		trang = params.get("page", 1)
		if duong.endswith("/issues/760"):
			return {"body": THAN, "state": "open"}
		if duong.endswith("/issues/760/comments"):
			return [] if trang > 1 else [{"body": "[Claim] Claude"}]
		if duong == "/search/issues":
			return {"items": [] if trang > 1 else [
				{"number": 9, "title": "v806: M01 khách chưa chốt", "body": "Refs #760", "state": "open"},
				{"number": 8, "title": "v806: việc khác", "body": "Refs #7600", "state": "open"}]}
		if duong.endswith("/pulls/9"):
			return {"head": {"sha": "s9", "ref": "claude/m01"}, "merged_at": None}
		if duong.endswith("/pulls/9/reviews"):
			return []
		if duong.endswith("/issues/9/comments"):
			return pr_cmt[(trang - 1) * 100:trang * 100]
		raise AssertionError(duong)

	with um.patch.object(B, "_gh_get", gh), um.patch.object(B, "_mat", lambda f: ""):
		td = B.doc_github(_vn(2026, 12, 14, 8), 805)
	m01 = [x for x in td["phan"] if x["ma"] == "M01"][0]
	la("M01 có PR 9, Claude", (m01["trang_thai"], [p["so"] for p in m01["pr"]], m01["ai"]), (B.B_PR, [9], ["Claude"]))
	la("kẹt thấy ở trang 2", [p["ket"] for p in m01["ket"]], ["bị chặn: u-trang-2"])
	dung("PR nhắc #7600 không tính", all(p["so"] != 8 for x in td["phan"] for p in x["pr"]) and not td["khac"])

	def nhieu(duong, ma, params=None):
		return [{"body": "x"}] * 100

	with um.patch.object(B, "_gh_get", nhieu):
		try:
			B._gh_het_trang("/repos/x/issues/1/comments", "")
			dung("quá trần phải ném", False)
		except ValueError as e:
			dung("quá trần nêu rõ", "quá 500" in str(e))


@ca("Codex #764: điểm nhịp lấy công tắc HIỆN HÀNH; bật mà lịch chưa từng chạy thì máy giám sát vẫn thấy bật và báo")
def _nhip_hien_hanh():
	n = B.nhip_ra_ngoai({}, _vn(2026, 12, 14, 8, 50), 1)
	la("chưa chạy lần nào mà công tắc bật", (n["bat"], n["ngay_bao"]), (1, ""))
	la("lần chạy cuối ghi bật nhưng nay đã tắt", B.nhip_ra_ngoai({"bat": 1, "ngay": {"2026-12-12": {"tt": "da_gui"}}},
		_vn(2026, 12, 14, 8, 50), 0)["bat"], 0)
	site = _Site()
	db = B.frappe.db
	with um.patch.object(B, "_o", lambda f: site.o.get(f)), um.patch.object(db, "sql", site.sql), \
			um.patch.object(B, "_bay_gio", lambda: _vn(2026, 12, 14, 8, 50)):
		la("hàm nhip đọc ô Cài đặt", B.nhip()["bat"], 1)


@ca("Codex #764: ngày bắt đầu đọc giữa tháng thì lũy kế ghi đúng khoảng thực có, nhãn CHƯA ĐỦ THÁNG và báo thiếu")
def _do_phu():
	d = date(2026, 12, 13)
	m = B.tong_hop_meta([_r("2026-12-10", TK1, 1000), _r("2026-12-13", TK1, 500)], {TK1: {"moc": "2026-12-13"}}, [TK1], d,
		tu_ngay=date(2026, 12, 10))
	la("lũy kế từ 10/12", (m["tu"], m["thang_du"], m["tien_te"]["VND"]["chi_thang"]), ("2026-12-10", False, 1500.0))
	dung("báo thiếu 01/12-09/12", any("01/12-09/12" in x for x in m["thieu"]))
	chu = B.soan_tin(d, m, None, "x", _vn(2026, 12, 14, 8))
	dung("nhãn chưa đủ tháng", "Lũy kế 10/12-13/12 (CHƯA ĐỦ THÁNG): 1.500đ" in chu)
	m = B.tong_hop_meta([_r("2026-12-02", TK1, 9000), _r("2026-12-13", TK1, 1000)], {TK1: {"moc": "2026-12-13"}}, [TK1], d,
		tu_ngay=date(2026, 12, 10))
	la("dòng lưu trước ngày bắt đầu hiện hành không cộng (Codex vòng 2)", m["tien_te"]["VND"]["chi_thang"], 1000.0)
	chu = B.soan_tin(d, m, None, "x", _vn(2026, 12, 14, 8))
	dung("nhãn và số cùng khoảng", "Lũy kế 10/12-13/12 (CHƯA ĐỦ THÁNG): 1.000đ" in chu)
	m = B.tong_hop_meta([], {TK1: {"moc": "2026-12-13"}}, [TK1], d, tu_ngay=date(2026, 11, 1))
	la("bắt đầu trước tháng: đủ tháng, không báo", (m["tu"], m["thang_du"], m["thieu"]), ("2026-12-01", True, []))
	m = B.tong_hop_meta([], {TK1: {"moc": "2026-12-13"}}, [TK1], d, tu_ngay=date(2026, 12, 20))
	la("bắt đầu sau ngày số liệu: không có số", m["co_so"], False)


# ------------------------------------------------------- anh Việt chặn #764


def _pr764():
	with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "du_lieu", "pr_764_tieu_de_than.txt"), encoding="utf-8") as f:
		t = f.read()
	return t.split("\n", 1)


@ca("Chặn #764 (1): phần của PR lấy từ tiêu đề hay dòng khai báo, mã nhắc trong câu tham chiếu không đổi phần; claim chỉ tính ở đầu comment")
def _phan_khai_bao():
	td, than = _pr764()
	dung("thân #764 có nhắc M01", "M01" in than)
	la("đúng tiêu đề và thân #764 là phần 0", B.phan_cua_pr(td, than), "M00")
	la("PR M01 thật (đối chứng)", B.phan_cua_pr("v806: M01 khách chưa chốt và đơn bỏ dở", "Refs #760"), "M01")
	la("tiêu đề trung tính, thân chỉ nhắc", B.phan_cua_pr("v810: sửa nhỏ", "Refs #760, làm sau M01 và trước M02."), "Khác")
	la("dòng khai báo trong thân", B.phan_cua_pr("v810: sửa nhỏ", "Tóm tắt, nhắc M01.\n\n**Phần:** M02\nRefs #760"), "M02")
	la("khai báo phần 0", B.phan_cua_pr("v810: sửa nhỏ", "Phần việc #760: 0"), "M00")
	bang = ("**Trạng thái #760**\n\n| Phần | Người viết |\n|---|---|\n| M04 | Codex |\n"
		"Ghi claim dạng [Claim M04] khi nhận.")
	nhan = B.phan_da_nhan([
		{"body": bang, "user": {"login": "chu"}},
		{"body": "**[Claim M01] Claude** (14/12). Người viết: Claude, người rà: Codex. Nhánh `claude/m01`.", "user": {"login": "chu"}},
		{"body": "[Claim M05] Người viết: Codex. Rà: Claude, nhánh claude/khong-lien-quan", "user": {"login": "chu"}},
		{"body": "[Claim M06]", "user": {"login": "ai-do"}}])
	la("claim đầu comment, người viết khai báo", nhan, {"M01": "Claude", "M05": "Codex", "M06": "ai-do"})


def _bn(ver="v806", sha="c" * 40, login="thevagabondpatisserie", assoc="OWNER", live=True, luc="2026-12-14T15:00:00Z",
		dau="[ĐÃ DEPLOY]", hoan=None):
	k = {"version": ver, "sha": sha, "live_verified": live, "features": ["x"]}
	if hoan is not None:
		k["hoan_tac"] = hoan
	return {"user": {"login": login}, "author_association": assoc, "created_at": luc, "html_url": "bn-" + ver,
		"body": "%s\nVagabond | Bản %s\n<!-- telegram-release\n%s\n-->" % (dau, ver, json.dumps(k))}


@ca("Chặn #764 (2): chỉ ghi Đã lên site khi có biên nhận [ĐÃ DEPLOY] của chủ repo đã kiểm site, đúng bản đang chạy và commit gộp nằm trong bản")
def _bien_nhan():
	la("hợp lệ", (B.bien_nhan_phat_hanh([_bn()]) or {}).get("ver"), 806)
	for ten, x in (("người khác", _bn(login="nguoi-khac")), ("không phải OWNER", _bn(assoc="MEMBER")),
			("chưa kiểm site", _bn(live=False)), ("sha cắt ngắn", _bn(sha="c" * 10)),
			("dòng đầu khác", _bn(dau="[SẴN SÀNG DEPLOY]")),
			("không có khối", dict(_bn(), body="[ĐÃ DEPLOY]\nbản v806 đã lên site"))):
		la("bỏ: " + ten, B.bien_nhan_phat_hanh([x]), None)
	la("lấy cái mới nhất", B.bien_nhan_phat_hanh([_bn("v806", luc="2026-12-14T15:00:00Z"),
		_bn("v805", luc="2026-12-13T15:00:00Z")])["ver"], 806)
	la("không biên nhận", B.xet_ban_dang_chay(None, 806)[0], False)
	la("site chạy bản khác", B.xet_ban_dang_chay(B.bien_nhan_phat_hanh([_bn()]), 807)[0], False)
	la("đúng bản đang chạy", B.xet_ban_dang_chay(B.bien_nhan_phat_hanh([_bn()]), 806)[0], True)
	la("số PR bị hoàn tác", B.so_bi_hoan_tac('Reverts thevagabondpatisserie/vagabond#13\n\nReverts khac/repo#14'), [13])

	# PR 11 (M01) gộp trước biên nhận; 12 (M02) gộp sau; 13 (M03) đã gộp nhưng PR 20
	# hoàn tác nằm trong bản; 14 (M04) chỉ có số v805 ở tiêu đề nhỏ hơn site.
	gop = {11: "g11", 12: "g12", 13: "g13", 14: "g14", 20: "g20"}
	trong = {"g11": "ahead", "g12": "diverged", "g13": "ahead", "g14": "behind", "g20": "ahead"}

	def gh_voi(bien_nhan):
		def gh(duong, ma, params=None):
			trang = (params or {}).get("page", 1)
			if duong.endswith("/issues/760"):
				return {"body": THAN + "- [ ] **M04 · Bốn.** x\n", "state": "open"}
			if duong.endswith("/issues/760/comments"):
				return []
			if duong == "/repos/thevagabondpatisserie/vagabond/issues/comments":
				return [] if trang > 1 else bien_nhan
			if duong == "/search/issues" and "Reverts" in params["q"]:
				return {"items": [] if trang > 1 else [{"number": 20, "body": "Reverts thevagabondpatisserie/vagabond#13"}]}
			if duong == "/search/issues":
				return {"items": [] if trang > 1 else [
					{"number": n, "title": t, "body": "Refs #760", "state": "closed", "pull_request": {"merged_at": "2026-12-14T00:00:00Z"}}
					for n, t in ((11, "v806: M01 a"), (12, "v806: M02 b"), (13, "v806: M03 c"), (14, "v805: M04 d"))]}
			if "/pulls/" in duong:
				return {"merge_commit_sha": gop[int(duong.rsplit("/", 1)[1])]}
			if "/compare/" in duong:
				return {"status": trong[duong.rsplit("/", 1)[1].split("...")[0]]}
			raise AssertionError(duong)
		return gh

	def chay(bien_nhan, appver):
		with um.patch.object(B, "_gh_get", gh_voi(bien_nhan)), um.patch.object(B, "_mat", lambda f: ""):
			td = B.doc_github(_vn(2026, 12, 15, 8), appver)
		return {x["ma"]: x["trang_thai"] for x in td["phan"] if x["ma"] != "M00"}, td

	bang, td = chay([_bn()], 806)
	la("bản gộp nhiều PR có biên nhận hợp lệ", bang,
		{"M01": B.B_SITE, "M02": B.B_GOP, "M03": B.B_HOAN, "M04": B.B_GOP})
	dung("ghi nguồn xác nhận", "biên nhận v806" in td["site"])
	chu = B.soan_tin(date(2026, 12, 14), None, td, "", _vn(2026, 12, 15, 8))
	dung("bản tin ghi rõ chưa xác nhận", "M02 Hôm nay: Đã gộp, chưa xác nhận phát hành" in chu and "Lên site: theo biên nhận v806" in chu)
	bang, td = chay([], 806)
	la("thiếu biên nhận: không PR nào lên site", set(bang.values()), {B.B_GOP})
	dung("nói rõ thiếu biên nhận", "chưa thấy biên nhận" in td["site"])
	bang, td = chay([_bn(live=False), _bn(login="khach", luc="2026-12-15T00:00:00Z")], 806)
	la("biên nhận không hợp lệ không tính", set(bang.values()), {B.B_GOP})
	bang, td = chay([_bn()], 807)
	la("site đã chạy bản sau biên nhận", set(bang.values()), {B.B_GOP})
	dung("nói rõ lệch bản", "site đang chạy v807" in td["site"])
	bang, td = chay([_bn(hoan=["#11"])], 806)
	la("biên nhận ghi hoàn tác", bang["M01"], B.B_HOAN)
	hoan = B.trang_thai_pr({"number": 13, "title": "v806: M03 c", "state": "closed",
		"merged_at": "2026-12-14T00:00:00Z"}, B.SITE_HOAN)
	td = B.tien_do({"body": THAN}, [{"body": "[Claim M03] Claude"}], [hoan])
	la("phần đã claim mà PR bị hoàn tác vẫn ghi hoàn tác (Codex vòng 3)",
		[x["trang_thai"] for x in td["phan"] if x["ma"] == "M03"], [B.B_HOAN])
	lam_lai = B.trang_thai_pr({"number": 15, "title": "v807: M03 làm lại", "state": "open", "head": {"sha": "s15"}}, None)
	td = B.tien_do({"body": THAN}, [{"body": "[Claim M03] Claude"}], [hoan, lam_lai])
	m03 = [x for x in td["phan"] if x["ma"] == "M03"][0]
	la("làm lại thắng, dấu hoàn tác còn ở việc kẹt", (m03["trang_thai"], [p["so"] for p in m03["ket"]]), (B.B_PR, [13]))
	chu = B.soan_tin(date(2026, 12, 14), None, td, "", _vn(2026, 12, 15, 8))
	dung("bản tin nói hoàn tác", "- #13 chưa rõ: đã gộp rồi bị hoàn tác trong bản đang chạy" in chu)

	def loi(duong, ma, params=None):
		if duong == "/repos/thevagabondpatisserie/vagabond/issues/comments":
			raise ValueError("GitHub trả lỗi HTTP 502.")
		return gh_voi([])(duong, ma, params)

	with um.patch.object(B, "_gh_get", loi), um.patch.object(B, "_mat", lambda f: ""):
		td = B.doc_github(_vn(2026, 12, 15, 8), 806)
	la("lỗi đọc biên nhận vẫn ra tiến độ, không lên site", {x["trang_thai"] for x in td["phan"] if x["ma"] in ("M01", "M02")}, {B.B_GOP})
	dung("ghi lỗi", "HTTP 502" in td["site"])


@ca("Codex #764: Codex rà đạt bằng issue comment đúng SHA đầu PR là Đã rà đạt; comment đạt của SHA cũ hay tài khoản khác không tính")
def _codex_comment():
	pr = {"number": 5, "title": "v808: M01", "state": "open", "head": {"sha": "a" * 40, "ref": "claude/m01"}}
	dat = {"user": {"login": B.CODEX}, "body": "Codex Review: Didn't find any major issues. Reviewed commit: `%s`" % ("a" * 10)}
	la("comment đạt đúng SHA", B.trang_thai_pr(pr, None, [], [dat])["trang_thai"], B.B_RA)
	cu = dict(dat, body=dat["body"].replace("a" * 10, "b" * 10))
	la("comment đạt SHA cũ", B.trang_thai_pr(pr, None, [], [cu])["trang_thai"], B.B_PR)
	gia = dict(dat, user={"login": "nguoi-khac-codex"})
	la("tài khoản khác", B.trang_thai_pr(pr, None, [], [gia])["trang_thai"], B.B_PR)
	gop_y = [{"user": {"login": B.CODEX}, "commit_id": "a" * 40, "body": "P2: lỗi"}]
	la("góp ý rồi rà lại đạt cùng SHA", B.trang_thai_pr(pr, None, gop_y, [dat])["trang_thai"], B.B_RA)
	la("chỉ góp ý", B.trang_thai_pr(pr, None, gop_y, [])["trang_thai"], B.B_GOP_Y)
