from vagabond.danh_ba_o import tinh_o
"""Ca kiểm v822: màn Hôm nay của giám đốc (phương án B, anh Việt chọn 15/12/2026) và chi phí AI có trần.

Dữ liệu trong ca là dữ liệu giả.
"""

import json
import re
import types
import unittest.mock as um
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

frappe = gia_lap()
from vagabond import chi_phi_ai as C  # noqa: E402
from vagabond import chi_phi_ai_thuan as T  # noqa: E402
from vagabond import hom_nay_gd as G  # noqa: E402
from vagabond import hom_nay_gd_thuan as H  # noqa: E402
from vagabond import mo_hinh_ai as M  # noqa: E402
from vagabond import tro_ly_loi  # noqa: E402

GOC = Path(__file__).resolve().parents[3]


@ca("v822 giá theo mô hình: khớp tiền tố dài nhất, mô hình lạ không đoán giá")
def _gia():
	la("Opus 5.5 không ăn giá Opus 5", T.gia_cua("claude-opus-5-5"), (4.0, 20.0))
	la("Opus 5", T.gia_cua("claude-opus-5"), (5.0, 25.0))
	la("Sonnet 5.5 có đuôi ngày", T.gia_cua("claude-sonnet-5-5-20261201"), (2.0, 10.0))
	la("Fable 5.2", T.gia_cua("claude-fable-5-2"), (8.0, 40.0))
	la("Haiku 5.5", T.gia_cua("Claude-Haiku-5-5"), (0.10, 0.50))
	la("mô hình lạ", T.gia_cua("muse-ember-1.1"), None)
	la("không ăn nhầm tiền tố không có gạch", T.gia_cua("claude-opus-55"), None)
	la("trống", T.gia_cua(""), None)
	u = {"input_tokens": 1000000, "output_tokens": 100000, "cache_read_input_tokens": 1000000, "cache_creation_input_tokens": 1000000}
	# 2 + 1 + 0,1 + 2,5 = 5,6 USD cho Sonnet 5.5 (v874: đọc cache Sonnet 5.5 là 0,05 lần giá vào, không phải 0,1)
	la("tính đủ bốn loại token", T.tinh_usd("claude-sonnet-5-5", u), 5.6)
	la("thiếu usage là 0", T.tinh_usd("claude-sonnet-5-5", None), 0.0)
	la("mô hình chưa có giá thì None, không 0", T.tinh_usd("muse-ember-1.1", u), None)
	la("token âm hay chữ coi như 0", T.doc_usage({"input_tokens": -5, "output_tokens": "x"}), {"vao": 0, "ra": 0, "doc_cache": 0, "ghi_cache": 0,
		"ghi_cache_1h": 0})


@ca("v822 trần chi: tắt thì không áp, 0 là giá trị giám đốc chọn (không đổi thành mặc định), Trợ lý trả lời khách không bị chặn")
def _tran():
	la("công tắc tắt", T.tran_hieu_luc(0, 5), None)
	la("bật mà ô trống", T.tran_hieu_luc(1, None), None)
	la("bật mà ô chuỗi rỗng", T.tran_hieu_luc(1, ""), None)
	la("bật 0 giữ 0", T.tran_hieu_luc(1, 0), 0.0)
	la("bật số âm không áp", T.tran_hieu_luc(1, -1), None)
	la("bật 5", T.tran_hieu_luc(1, "5"), 5.0)
	la("dưới trần được gọi", T.bi_chan("soan_bai", 4.99, 5.0), "")
	cau = T.bi_chan("soan_bai", 5.0, 5.0)
	dung("đúng trần thì chặn và nói việc nào dừng", "AI soạn bài đăng tạm dừng" in cau and "5,00 USD" in cau)
	# v923 (#885): bỏ miễn trần cho trả lời khách; việc tự chạy dừng ở 80% trần.
	dung("trả lời khách bị chặn khi trần 0", T.bi_chan("tra_loi_khach", 0, 0.0) != "")
	dung("trần 0 chặn việc khác", T.bi_chan("goi_y_sales", 0, 0.0) != "")
	la("không áp trần", T.bi_chan("soan_bai", 99, None), "")
	la("việc lạ ghi vào Việc khác", T.ma_viec("xyz"), "khac")
	dung("không có dấu gạch dài trong câu báo", "\u2014" not in cau and "\u2013" not in cau)


@ca("v822 tóm tắt chi phí trong ngày: tốn nhất lên đầu, lượt chưa có giá đếm riêng, màu chip theo phần trăm trần")
def _tom_tat():
	dong = [{"viec": "goi_y_sales", "usd": 0.2}, {"viec": "tra_loi_khach", "usd": 0.5}, {"viec": "tra_loi_khach", "usd": 0.4},
		{"viec": "bo_de", "usd": None}, {"viec": "la", "usd": 0.1}]
	k = T.tom_tat(dong, 5.0)
	la("tổng", k["tong"], 1.2)
	la("lượt", k["luot"], 5)
	la("chưa giá", k["chua_gia"], 1)
	la("thứ tự", [x["ma"] for x in k["viec"]], ["tra_loi_khach", "goi_y_sales", "khac", "bo_de"])
	la("phần trăm", (k["phan_tram"], k["mau"], k["chip"]), (24, "g", "24% trần"))
	la("80% thì vàng", T.tom_tat([{"viec": "khac", "usd": 4}], 5.0)["mau"], "y")
	la("chạm trần thì đỏ", T.tom_tat([{"viec": "khac", "usd": 5}], 5.0)["chip"], "Chạm trần")
	la("trần 0 là chạm trần", T.tom_tat([], 0.0)["chip"], "Chạm trần")
	la("chưa đặt trần", (T.tom_tat(dong, None)["chip"], T.tom_tat(dong, None)["mau"]), ("Chưa đặt trần", "x"))
	la("ngày trống", T.tom_tat([], 5.0)["tong"], 0.0)


class _R(object):
	def __init__(self, ma, than):
		self.status_code, self._than, self.text = ma, than, json.dumps(than)

	def json(self):
		return self._than


class _Rq(object):
	def __init__(self, *tra):
		self.tra, self.post_goi = list(tra), []

	def post(self, url, **k):
		self.post_goi.append(json.loads(k["data"])["model"])
		return self.tra.pop(0)

	def get(self, url, **k):
		return _R(200, {"data": [{"id": "claude-sonnet-5-5"}], "has_more": False})


def _than(m):
	return {"model": m}


@ca("v822 mọi lần gọi AI qua mo_hinh_ai.goi: chạm trần thì không gọi mạng, gọi xong thì ghi đúng việc, mô hình thật và token")
def _goi():
	ghi = []
	ok = _R(200, {"content": [{"type": "text", "text": "ừ"}], "usage": {"input_tokens": 10, "output_tokens": 5}})
	with um.patch.object(C, "kiem_tran", lambda v: ""), um.patch.object(C, "ghi", lambda *a: ghi.append(a)), \
			um.patch.object(M, "doc_canh_bao", lambda: None):
		rq = _Rq(ok)
		r, m = M.goi(rq, "k", "claude-sonnet-5-5", _than, 5, viec="soan_bai")
		la("gọi một lần", rq.post_goi, ["claude-sonnet-5-5"])
		la("ghi việc, mô hình, usage", ghi, [("soan_bai", "claude-sonnet-5-5", {"input_tokens": 10, "output_tokens": 5})])
		del ghi[:]
		M.goi(_Rq(_R(400, {"type": "error", "error": {"type": "invalid_request_error", "message": "x"}})), "k", "claude-sonnet-5-5", _than, 5)
		la("lỗi không tính tiền, không ghi", ghi, [])
		# 404 mô hình bị ngừng: gọi lại bằng bản thay thế, ghi theo tên mô hình THẬT đã dùng.
		cu = _R(404, {"type": "error", "error": {"type": "not_found_error", "message": "model: claude-cu"}})
		with um.patch.object(M, "_ghi_canh_bao", lambda *a: None):
			r, m = M.goi(_Rq(cu, ok), "k", "claude-cu", _than, 5, viec="tro_ly_huong_dan")
		la("mô hình thật", m, "claude-sonnet-5-5")
		la("ghi theo mô hình thật", ghi, [("tro_ly_huong_dan", "claude-sonnet-5-5", {"input_tokens": 10, "output_tokens": 5})])
	del ghi[:]
	with um.patch.object(C, "kiem_tran", lambda v: "Hôm nay máy đã dùng 5,00 USD" if v != "dien_don" else ""), \
			um.patch.object(C, "ghi", lambda *a: ghi.append(a)), um.patch.object(M, "doc_canh_bao", lambda: None):
		rq = _Rq(ok)
		r, m = M.goi(rq, "k", "claude-sonnet-5-5", _than, 5, viec="goi_y_sales")
		la("chạm trần: không gọi mạng", rq.post_goi, [])
		la("mã 429 để người gọi đi đường lỗi sẵn có", r.status_code, 429)
		la("câu báo tới tay người dùng qua tro_ly_loi", tro_ly_loi.loi_mo_hinh(r.status_code, r.json(), m), "Hôm nay máy đã dùng 5,00 USD")
		rq2 = _Rq(ok)
		M.goi(rq2, "k", "claude-sonnet-5-5", _than, 5, viec="dien_don")
		la("việc kiem_tran cho qua thì gọi", rq2.post_goi, ["claude-sonnet-5-5"])
	with um.patch.object(C, "kiem_tran", lambda v: (_ for _ in ()).throw(RuntimeError("hỏng"))), \
			um.patch.object(C, "ghi", lambda *a: (_ for _ in ()).throw(RuntimeError("hỏng"))), um.patch.object(M, "doc_canh_bao", lambda: None):
		rq = _Rq(ok)
		r, m = M.goi(rq, "k", "claude-sonnet-5-5", _than, 5)
		la("sổ chi phí hỏng không làm hỏng câu trả lời", (r.status_code, rq.post_goi), (200, ["claude-sonnet-5-5"]))


@ca("v822 một nguồn: mọi chỗ gọi API Anthropic đều qua mo_hinh_ai.goi và truyền mã việc (không chỗ nào tự gọi /v1/messages)")
def _mot_nguon():
	goc = GOC / "vagabond"
	tu_goi = []
	for p in goc.glob("*.py"):
		s = p.read_text(encoding="utf-8")
		# Tệp nào biết địa chỉ API Anthropic hay mượn tro_ly.API thì không được tự post.
		biet = "api.anthropic.com" in s or "tro_ly.API" in s or re.search(r"^API\s*=.*anthropic", s, re.M)
		if biet and re.search(r"\b(requests|rq)\.post\(", s) and p.name not in ("mo_hinh_ai.py", "hop_thu_tro_ly.py", "zalo_gd_goi.py"):
			tu_goi.append(p.name)
	la("không ai tự post tới /v1/messages", tu_goi, [])
	# v1406 zalo_gd_goi chỉ gõ cửa lịch chạy của claude.ai (không gọi mô hình, không tính vào trần chi AI của app).
	dung("gọi người soạn không chạm /v1/messages", "/v1/messages" not in (goc / "zalo_gd_goi.py").read_text(encoding="utf-8"))
	cho = {"tro_ly.py": "tro_ly_huong_dan", "bai_dang.py": "soan_bai", "tuyen_dung_ai.py": "ho_so_ung_vien",
		"hop_thu_don.py": "dien_don", "hop_thu_goi_y.py": "goi_y_sales", "tro_ly_bo_de.py": "bo_de"}
	for ten, viec in cho.items():
		s = (goc / ten).read_text(encoding="utf-8")
		dung("%s truyền viec=%s" % (ten, viec), 'viec="%s"' % viec in s)
		dung("%s mã việc có tên hiện" % ten, viec in T.TEN_VIEC)
	s = (goc / "hop_thu_tro_ly.py").read_text(encoding="utf-8")
	dung("hộp thư: mặc định trả lời khách", 'viec="tra_loi_khach"' in s and "viec=viec" in s)
	# Đường Meta (bộ đề so Muse) tự post: chưa tính tiền, ghi trong bàn giao.
	dung("đường Meta duy nhất trong hop_thu_tro_ly tự post", s.count("requests.post(") == 1 and "API_META" in s)


@ca("v822 hộp thư: chạm trần thì ném đúng câu báo, không kèm 'Mô hình trả lỗi 429'")
def _hop_thu():
	from vagabond import hop_thu_tro_ly as HT
	with um.patch.object(M, "goi", lambda *a, **k: (M.TraLoiVuotTran("Hôm nay máy đã dùng 5,00 USD cho AI"), "m")), \
			um.patch("vagabond.lib.key", lambda c, f: "khoa", create=True), \
			um.patch.dict("sys.modules", {"requests": types.ModuleType("requests")}):
		# CI không có requests: _goi chỉ cần nạp được tên, lời gọi mạng đã thay bằng M.goi giả.
		try:
			HT._goi({"tro_ly_mo_hinh": ""}, "h", "n", viec="dien_don")
			dung("phải ném", False)
		except ValueError as e:
			la("câu báo", str(e), "Hôm nay máy đã dùng 5,00 USD cho AI")


@ca("v822 bộ phận: màu xấu nhất, chỉ số không có quyền bỏ dòng, đọc hỏng ghi Chưa đọc được (không hiện 0 giả)")
def _bo_phan():
	la("màu", [H.mau_chi_so(0, 1, 5), H.mau_chi_so(1, 1, 5), H.mau_chi_so(5, 1, 5), H.mau_chi_so(None, 1, 5)], ["g", "y", "r", "x"])
	vc = H.viec_ca(12, 20)
	la("việc ca", (vc["chu"], vc["mau"]), ("12/20 việc xong", "y"))
	la("việc ca xong hết", H.viec_ca(3, 3)["mau"], "g")
	la("việc ca không có việc", H.viec_ca(0, 0)["chu"], "0/0 việc xong")
	la("xong lớn hơn tổng (dữ liệu lạ) không ra số âm", H.viec_ca(5, 3)["so"], 0)
	bp = H.bo_phan({"chat": 6, "don_treo": 0, "dat_ban": None, "tru_kho": 2, "ung_vien": 0}, vc)
	la("chỉ bộ phận có dòng", [b["ma"] for b in bp], ["sales", "bep", "nhan_su"])
	la("Sales đỏ vì chat 6", (bp[0]["mau"], bp[0]["chip"]), ("r", "Đang vướng"))
	la("Sales ba dòng, đặt bàn đọc hỏng", [(d["ma"], d["chu"]) for d in bp[0]["dong"]], [("chat", "6"), ("don_treo", "0"), ("dat_ban", "Chưa đọc được")])
	la("Bếp vàng", bp[1]["chip"], "Cần xem")
	la("Nhân sự gồm việc ca", [d["ma"] for d in bp[2]["dong"]], ["ung_vien", "viec_ca"])
	la("hỏng hết thì xám", H.bo_phan({"chat": None})[0]["chip"], "Chưa đọc được")
	la("số âm hay chữ là không đọc được", H.bo_phan({"chat": "x"})[0]["dong"][0]["so"], None)
	la("False không thành 0", H.bo_phan({"chat": False})[0]["dong"][0]["so"], None)
	d = H.dau_trang({"tong": 7}, bp, vc)
	la("đầu trang", d, {"cho_anh": 7, "dang_vuong": 1, "viec_xong": "12/20 việc xong"})
	moi = [{"ma": "C%d" % i, "ngay": "2026-12-%02d" % (20 - i)} for i in range(9)]
	c = H.cho_anh(moi)
	la("cũ nhất lên đầu, đủ mọi việc, màn hiện 5", ([x["ma"] for x in c["ds"]], c["tong"], c["hien"]), (["C%d" % i for i in range(8, -1, -1)], 9, 5))
	la("mọi màn mở được có trong bảng đường dẫn", sorted(set(x[3] for x in H.CHI_SO) - set(_khoa_duong())), [])


def _khoa_duong():
	s = (GOC / "vagabond/public/js/bep/02-trang-chu.js").read_text(encoding="utf-8")
	return re.findall(r"^\s*'[a-z0-9-]+': '([A-Z0-9:]+)',?$", s, re.M)


@ca("v822 tổng hợp: chỉ Giám đốc, AP Giám đốc, System Manager; hàm đếm báo không quyền thì bỏ dòng và xoá câu báo khỏi hàng tin")
def _tong_hop():
	class PE(Exception):
		pass
	frappe.PermissionError = PE
	frappe.local.message_log = ["cũ"]

	def khong_quyen():
		frappe.local.message_log.append("Bạn không có quyền")
		raise PE("x")

	def hong():
		raise RuntimeError("x")
	nguon = (("chat", lambda: 3), ("don_treo", khong_quyen), ("dat_ban", hong), ("hoan_tien", lambda: 0))
	with um.patch.object(G, "_nguon", lambda: nguon):
		la("số liệu", G.so_lieu(), {"chat": 3, "dat_ban": None, "hoan_tien": 0})
	la("câu báo của hàm đếm bị xoá, tin cũ giữ", frappe.local.message_log, ["cũ"])
	with um.patch.object(frappe, "get_roles", lambda *a: ["Sales User"]):
		nem("Sales không mở được", G.tong_hop)
		nem("Sales không xem chi phí AI", C.hom_nay)
	with um.patch.object(frappe, "get_roles", lambda *a: ["System Manager"]):
		nem("System Manager không đặt trần", lambda: C.luu_tran(1, 5))
	dung("tong_hop chỉ đọc (không commit, không ghi)", "commit" not in (GOC / "vagabond/hom_nay_gd.py").read_text(encoding="utf-8"))


@ca("v822 lưu trần: kiểm số, 0 hợp lệ, bật mà chưa có số thì báo, tắt thì giữ số cũ")
def _luu_tran():
	ghi = {}
	frappe.db.set_single_value = lambda dt, o, v: ghi.__setitem__(o, v)
	with um.patch.object(frappe, "get_roles", lambda *a: ["Giám đốc"]), um.patch.object(C, "tom_tat_hom_nay", lambda: dict(ghi)):
		la("bật 2,5", C.luu_tran("1", "2,5"), {"ai_tran_bat": 1, "ai_tran_usd_ngay": 2.5})
		ghi.clear()
		la("0 là giá trị đã chọn", C.luu_tran(1, "0"), {"ai_tran_bat": 1, "ai_tran_usd_ngay": 0.0})
		ghi.clear()
		la("tắt không đụng số", C.luu_tran(0, ""), {"ai_tran_bat": 0})
		nem("bật mà chưa có số", lambda: C.luu_tran(1, ""))
		nem("số âm", lambda: C.luu_tran(1, "-1"))
		nem("chữ", lambda: C.luu_tran(1, "năm"))
		nem("quá lớn", lambda: C.luu_tran(1, "99999"))
	dung("luu_tran chỉ nhận POST", getattr(C.luu_tran, "__vgb_methods__", None) == ["POST"])
	# Ô Cài đặt có trên doctype (đường ghi set_single_value không soi danh sách trường).
	j = json.load(open(GOC / "vagabond/vagabond/doctype/vagabond_settings/vagabond_settings.json", encoding="utf-8"))
	o = {f["fieldname"]: f for f in j["fields"]}
	la("hai ô Cài đặt", (o["ai_tran_bat"]["fieldtype"], o["ai_tran_usd_ngay"]["fieldtype"]), ("Check", "Float"))
	dung("có trong field_order", {"ai_tran_bat", "ai_tran_usd_ngay"} <= set(j["field_order"]))


@ca("v822 đọc ô trần giữ 0 (không qua cfg_o đổi 0 thành chuỗi rỗng); bảng chưa có thì đọc 0 chứ không chặn")
def _doc_o():
	frappe.db.get_single_value = lambda dt, o: {"ai_tran_bat": 1, "ai_tran_usd_ngay": 0.0}[o]
	la("trần 0 đọc ra 0", C.tran_dang_ap(), 0.0)
	frappe.db.sql = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("Table doesn't exist"))
	la("bảng chưa có thì tổng 0", C.da_chi(), 0.0)
	dung("trần 0: việc khác bị chặn", C.kiem_tran("soan_bai") != "")
	dung("v923: trần 0 chặn cả trả lời khách", C.kiem_tran("tra_loi_khach") != "")
	frappe.db.get_single_value = lambda dt, o: (_ for _ in ()).throw(RuntimeError("x"))
	la("đọc Cài đặt hỏng thì cho gọi", C.kiem_tran("soan_bai"), "")
	frappe.db.sql = lambda *a, **k: []


class _Redis:
	"""Redis giả đủ cho bộ đếm: make_key, incrbyfloat, expire, get."""

	def __init__(self):
		self.d, self.han = {}, {}

	def make_key(self, k):
		return "site|" + k

	def incrbyfloat(self, k, v):
		self.d[k] = float(self.d.get(k) or 0) + v
		return self.d[k]

	def exists(self, k):
		return 1 if k in self.d else 0

	def set(self, k, v, nx=False, ex=None):
		if nx and k in self.d:
			return None
		self.d[k] = float(v)
		self.han[k] = ex
		return True

	def expire(self, k, giay):
		self.han[k] = giay

	def get(self, k):
		v = self.d.get(k)
		return None if v is None else str(v).encode()


@ca("v822 Codex #789: cả lô gọi AI khi việc ghi bảng còn xếp hàng thì lần kiểm sau vẫn thấy tiền đã chi (bộ đếm tức thời)")
def _dem_nhanh():
	r = _Redis()
	xep = []
	frappe.db.get_single_value = lambda dt, o: {"ai_tran_bat": 1, "ai_tran_usd_ngay": 1.0}[o]
	frappe.db.sql = lambda *a, **k: [(0,)]
	with um.patch.object(frappe, "cache", lambda *a, **k: r), \
			um.patch.object(frappe, "enqueue", lambda *a, **k: xep.append(k), create=True), \
			um.patch.object(frappe.utils, "today", lambda: "2026-12-15"):
		la("chưa gọi: được gọi", C.kiem_tran("soan_bai"), "")
		# Sonnet 5.5: 100k token ra = 1 USD; việc ghi bảng chỉ mới xếp hàng, bảng vẫn 0
		C.ghi("soan_bai", "claude-sonnet-5-5", {"output_tokens": 100000})
		la("việc ghi đã xếp, chưa chạy", len(xep), 1)
		la("bộ đếm cộng ngay", C.dem_nhanh(), 1.0)
		dung("lần sau bị chặn dù bảng chưa có dòng", C.kiem_tran("goi_y_sales") != "")
		dung("v923: trả lời khách cũng bị chặn", C.kiem_tran("tra_loi_khach") != "")
		dung("khoá giữ có hạn", list(r.han.values()) == [C.GIAY_GIU_DEM])
		dung("khoá theo ngày", "site|vgb_chi_phi_ai_dem:2026-12-15" in r.d)
		C.ghi("bo_de", "muse-ember-1.1", {"input_tokens": 10})
		la("mô hình chưa có giá không cộng", C.dem_nhanh(), 1.0)
	r2 = _Redis()
	frappe.db.sql = lambda *a, **k: [(2.5,)]
	with um.patch.object(frappe, "cache", lambda *a, **k: r2):
		la("Redis mất khoá thì dùng tổng trong bảng", C.da_chi_tam("2026-12-15"), 2.5)
	r3 = _Redis()
	frappe.db.get_single_value = lambda dt, o: {"ai_tran_bat": 1, "ai_tran_usd_ngay": 5.0}[o]
	frappe.db.sql = lambda *a, **k: [(4.0,)]
	with um.patch.object(frappe, "cache", lambda *a, **k: r3), \
			um.patch.object(frappe, "enqueue", lambda *a, **k: None, create=True), \
			um.patch.object(frappe.utils, "today", lambda: "2026-12-15"):
		# Redis mất khoá giữa ngày: bảng đã có 4 USD, lượt mới 1,5 USD chưa ghi bảng, trần 5
		C.ghi("soan_bai", "claude-sonnet-5-5", {"output_tokens": 150000})
		la("dựng lại khoá từ bảng rồi cộng", round(C.da_chi_tam(), 6), 5.5)
		dung("vượt trần thì chặn", C.kiem_tran("goi_y_sales") != "")
		frappe.db.sql = lambda *a, **k: [(9.0,)]
		C.cong_nhanh(0.5)
		la("khoá đã có thì không dựng lại (không cộng trùng tổng bảng)", r3.d["site|vgb_chi_phi_ai_dem:2026-12-15"], 6.0)
		# Hai lượt cùng thấy khoá chưa có (chạy song song): set nx chỉ cho lượt đầu đặt mốc.
		with um.patch.object(r3, "exists", lambda k: 0):
			C.cong_nhanh(0.5)
		la("lượt dựng song song không ghi đè mốc", r3.d["site|vgb_chi_phi_ai_dem:2026-12-15"], 6.5)
	frappe.db.sql = lambda *a, **k: [(2.5,)]
	with um.patch.object(frappe, "cache", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("redis"))):
		la("Redis hỏng thì vẫn đọc bảng", C.da_chi_tam("2026-12-15"), 2.5)
		C.cong_nhanh(1.0)
	frappe.db.sql = lambda *a, **k: []


@ca("v822 Codex #789: hàm đếm trang chủ trả 0 khi thiếu quyền thì màn giám đốc bỏ dòng, không hiện 0 xanh")
def _cong_quyen():
	import importlib
	class PE(Exception):
		pass
	frappe.PermissionError = PE
	frappe.local.message_log = []
	goi = []

	def mo(ten, **k):
		m = types.SimpleNamespace(**k)
		return m

	def dem0():
		goi.append(1)
		return {"so": 0}
	chat_bat = {"bat": 1}
	mods = {
		"vagabond.hop_thu_khach": mo("hop_thu_khach", dem=dem0, VAI_XEM=("Sales User",),
			_co=lambda v: bool(set(v) & set(frappe.get_roles())), cd=lambda: chat_bat),
		"vagabond.ban_hang": mo("ban_hang", dem_don_treo=lambda: {"so": 2}),
		"vagabond.dat_ban": mo("dat_ban", dem_cho_xac_nhan=dem0, QUYEN_DAT_BAN=("Sales User",)),
		"vagabond.tru_kho_bu": mo("tru_kho_bu", dem_chua_tru_kho=lambda: {"so": 1}),
		"vagabond.hang_tang": mo("hang_tang", dem_cho_duyet=lambda: {"cho": 0}),
		"vagabond.hoan_tien": mo("hoan_tien", dem_cho_chi=lambda: {"cho_chi": 0}),
		"vagabond.tuyen_dung": mo("tuyen_dung", dem_cho_goi=dem0, co_quyen=lambda: "Sales User" in frappe.get_roles()),
	}
	that = importlib.import_module
	with um.patch.object(importlib, "import_module", lambda t, *a: mods[t] if t in mods else that(t, *a)), \
			um.patch.object(G, "_co_hoi_mo", lambda: 4):
		with um.patch.object(frappe, "get_roles", lambda *a: ["Giám đốc"]):
			kq = G.so_lieu()
		la("Giám đốc không có vai Sales: bỏ chat, đặt bàn, ứng viên", sorted(kq), sorted(["don_treo", "tru_kho", "hang_tang", "co_hoi", "hoan_tien"]))
		la("không gọi hàm đếm khi thiếu quyền", goi, [])
		with um.patch.object(frappe, "get_roles", lambda *a: ["Giám đốc", "Sales User"]):
			kq = G.so_lieu()
		la("có vai Sales: đủ dòng, 0 thật", (kq["chat"], kq["dat_ban"], kq["ung_vien"]), (0, 0, 0))
		chat_bat["bat"] = 0
		with um.patch.object(frappe, "get_roles", lambda *a: ["Giám đốc", "Sales User"]):
			dung("Chat tư vấn chưa bật: bỏ dòng chat", "chat" not in G.so_lieu())
	la("không để lại câu báo", frappe.local.message_log, [])
	from vagabond import co_hoi
	with um.patch.object(frappe, "get_roles", lambda *a: ["Accounts User"]), \
			um.patch.object(frappe.db, "count", lambda *a, **k: 9, create=True):
		nem("cơ hội: thiếu vai xem thì báo lỗi quyền (bị bỏ dòng)", G._co_hoi_mo)
	with um.patch.object(frappe, "get_roles", lambda *a: ["Giám đốc"]), \
			um.patch.object(frappe.db, "count", lambda *a, **k: 9, create=True):
		la("cơ hội: Giám đốc đọc được", G._co_hoi_mo(), 9)
	dung("co_hoi.XEM có Giám đốc", "Giám đốc" in co_hoi.XEM)


@ca("v822 ghi dòng chi phí: việc nền, tiền theo bảng giá, giữ cờ hệ thống; doctype chỉ đọc cho người")
def _ghi_dong():
	ghi = {}

	class Doc(dict):
		flags = types.SimpleNamespace()

		name = "CP-1"

		def insert(self):
			ghi.update(self)
	with um.patch.object(frappe, "get_doc", lambda d: Doc(d)), \
			um.patch.object(frappe.utils, "get_datetime", lambda v: __import__("datetime").datetime(2026, 12, 15, 9, 30)):
		C.ghi_dong("tra_loi_khach", "claude-haiku-5-5", {"input_tokens": 2000000, "output_tokens": 0}, luc="2026-12-15 09:30:00", nguoi="")
	la("tiền", (ghi["usd"], ghi["co_gia"]), (0.2, 1))
	ghi.clear()
	with um.patch.object(frappe, "get_doc", lambda d: Doc(d)), \
			um.patch.object(frappe.utils, "get_datetime", lambda v: __import__("datetime").datetime(2026, 12, 15, 9, 30)):
		C.ghi_dong("bo_de", "muse-ember-1.1", {"input_tokens": 10}, luc="2026-12-15 09:30:00")
	la("chưa có giá: lưu 0 kèm cờ Có giá bỏ trống (Frappe đổi ô Float trống thành 0)", (ghi["usd"], ghi["co_gia"]), (0, 0))
	with um.patch.object(frappe, "get_all", lambda dt, **k: [{"viec": "bo_de", "usd": 0.0, "co_gia": 0}, {"viec": "soan_bai", "usd": 0.5, "co_gia": 1}]):
		la("đọc lại: chưa giá thành None", C.dong_ngay("2026-12-15"), [{"viec": "bo_de", "usd": None}, {"viec": "soan_bai", "usd": 0.5}])
	la("ngày theo lúc gọi", str(ghi["ngay"]), "2026-12-15")
	la("không người", ghi["nguoi"], None)
	j = json.load(open(GOC / "vagabond/vagabond/doctype/vagabond_chi_phi_ai/vagabond_chi_phi_ai.json", encoding="utf-8"))
	dung("không vai nào tạo, sửa, xoá", all(not (p.get("create") or p.get("write") or p.get("delete")) for p in j["permissions"]))
	la("vai đọc", sorted(p["role"] for p in j["permissions"]), sorted(["System Manager", "Giám đốc", "AP Giám đốc"]))
	dung("ngày có chỉ mục", [f for f in j["fields"] if f["fieldname"] == "ngay"][0].get("search_index") == 1)


@ca("v822 màn trong app: đường dẫn, vgbGo, ô trang chủ chỉ cho giám đốc, gọi đúng hàm máy chủ")
def _man():
	s = (GOC / "vagabond/public/js/bep/02-trang-chu.js").read_text(encoding="utf-8")
	dung("đường dẫn", "'hom-nay-giam-doc': 'HNGD'," in s)
	dung("vgbGo", "if (k === 'HNGD') return go(scrHomNayGd);" in s)
	dung('ô chỉ Giám đốc, AP Giám đốc', all('HNGD' in tinh_o([v]) for v in ('Giám đốc', 'AP Giám đốc')) and 'HNGD' not in tinh_o(['Sales User']))
	dung("bấm ô đi qua vgbGo", "if (t.dataset.nhom === 'HNGD') return vgbGo('HNGD');" in s)
	c = (GOC / "vagabond/public/js/bep/58-crm.js").read_text(encoding="utf-8")
	dung("gọi tong_hop", "api('vagabond.hom_nay_gd.tong_hop'" in c)
	dung("gọi luu_tran", "api('vagabond.chi_phi_ai.luu_tran'" in c)
	dung("ba trạng thái phụ", "ccCho('Đang gom việc của anh...')" in c and "data-hngdthu" in c and "Không có việc nào đang chờ anh quyết." in c)
