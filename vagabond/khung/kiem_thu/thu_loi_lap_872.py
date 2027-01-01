# -*- coding: utf-8 -*-
"""v872 (anh Việt 16/12/2026): hai lỗi lặp trong Error Log và chỗ mù của lượt đọc site qua GitHub.

1. 169 dòng ValueError chiều 16/12: tài khoản Anthropic hết số dư, Gợi ý cho Sales (mỗi phút) và
   trợ lý soạn câu (mỗi tin khách) vẫn gọi đều, mỗi lần một dòng Error Log. Ca chốt: lần đầu thấy
   hết số dư thì nghỉ gọi (không gọi mạng), cả đợt chỉ MỘT dòng Error Log, việc nền ghi lý do lên
   hội thoại cho Sales chứ không ghi Error Log; lỗi khác vẫn ghi như cũ; nạp xong thì chạy lại.
2. 15 dòng LockTimeoutError + 34 dòng "Filelock" ngày 16/12: lịch kéo đơn Pancake 5 phút đụng lịch
   đơn xa phút 18, 48. Ca chốt: khoá bận không ghi Error Log, lịch 5 phút bỏ lượt êm và chỉ báo khi
   bỏ liền 4 lượt, nút tay báo câu dễ hiểu và giữ lớp lỗi gốc, lỗi trong thân không bị đổi lớp.
3. Lượt đọc site v836 trả "cho" rỗng cho MỌI nhóm lỗi vì Error Log thật ghi đường dẫn tương đối
   "apps/vagabond/..." (frappe bỏ đường dẫn bench).
Dữ liệu trong ca là dữ liệu giả.
"""

import datetime
import json
import sys
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la, nem

gia_lap()

import frappe  # noqa: E402

from vagabond import giam_sat_may_thuan as GT  # noqa: E402
from vagabond import mo_hinh_ai as M  # noqa: E402
from vagabond import tro_ly_loi  # noqa: E402

CAU_HET = "Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."


class _R(object):
	def __init__(self, ma, than):
		self.status_code, self._than, self.text = ma, than, json.dumps(than)

	def json(self):
		return self._than


class _Rq(object):
	def __init__(self, *tra):
		self.tra, self.post_goi = list(tra), 0

	def post(self, url, **k):
		self.post_goi += 1
		return self.tra.pop(0) if len(self.tra) > 1 else self.tra[0]


class _Cache(object):
	"""Redis giả có hạn: het_han(khoa) để giả lập hết giờ."""

	def __init__(self):
		self.d = {}

	def get_value(self, k, *a, **kw):
		return self.d.get(k)

	def set_value(self, k, v, expires_in_sec=None, **kw):
		self.d[k] = v

	def het_han(self, k):
		self.d.pop(k, None)


def _het():
	return _R(400, {"type": "error", "error": {"type": "invalid_request_error", "message": CAU_HET}})


def _ok():
	return _R(200, {"content": [{"type": "text", "text": "ừ"}], "usage": {"input_tokens": 1, "output_tokens": 1}})


def _than(m):
	return {"model": m}


def _moi_truong(cache, nhat_ky):
	return [um.patch.object(frappe, "cache", lambda *a, **k: cache),
		um.patch.object(frappe, "log_error", lambda *a, **k: nhat_ky.append(k.get("title") or (a[1] if len(a) > 1 else a)), create=True),
		um.patch.object(M, "_kiem_tran", lambda v: ""), um.patch.object(M, "_ghi_chi_phi", lambda *a: None),
		um.patch.object(M, "doc_canh_bao", lambda: None)]


def _chay(va, ham):
	for v in va:
		v.start()
	try:
		return ham()
	finally:
		for v in reversed(va):
			v.stop()


@ca("v872 hết số dư: lần đầu thấy thì nghỉ gọi, 50 lượt sau không gọi mạng, cả đợt MỘT dòng Error Log, câu báo là câu nạp tiền")
def _het_so_du():
	cache, nk = _Cache(), []

	def lam():
		rq = _Rq(_het())
		r, m = M.goi(rq, "k", "claude-sonnet-5-5", _than, 5, viec="goi_y_sales")
		la("lần đầu có gọi mạng", rq.post_goi, 1)
		dung("trả câu tạm dừng", getattr(r, "tam_dung", False))
		la("mã lỗi để người gọi đi đường lỗi sẵn có", r.status_code, 400)
		dung("câu báo dẫn tới việc nạp tiền", "nạp" in tro_ly_loi.loi_mo_hinh(r.status_code, r.json(), m) and "Billing" in r.text)
		rq2 = _Rq(_het())
		for _ in range(50):
			r2, _m = M.goi(rq2, "k", "claude-sonnet-5-5", _than, 5, viec="tra_loi_khach")
		la("đang nghỉ: không gọi mạng lần nào", rq2.post_goi, 0)
		dung("đang nghỉ: vẫn trả câu tạm dừng", getattr(r2, "tam_dung", False))
		la("cả đợt một dòng Error Log", nk, ["mo_hinh_ai: het so du Anthropic"])
		# Hết 15 phút nghỉ, vẫn chưa nạp: gọi thử lại một lần, KHÔNG ghi thêm dòng (đã báo trong 6 giờ).
		cache.het_han(M.KHOA_HET_SO_DU)
		rq3 = _Rq(_het())
		M.goi(rq3, "k", "claude-sonnet-5-5", _than, 5)
		la("hết giờ nghỉ: thử lại đúng một lần", rq3.post_goi, 1)
		la("vẫn một dòng Error Log", len(nk), 1)
		# Đã nạp: hết giờ nghỉ thì gọi bình thường.
		cache.het_han(M.KHOA_HET_SO_DU)
		rq4 = _Rq(_ok())
		r4, _m = M.goi(rq4, "k", "claude-sonnet-5-5", _than, 5)
		la("nạp xong chạy lại", (rq4.post_goi, r4.status_code), (1, 200))
		# Sau 6 giờ mà lại hết số dư: báo lại một dòng.
		cache.het_han(M.KHOA_DA_BAO_HET_SO_DU)
		M.goi(_Rq(_het()), "k", "claude-sonnet-5-5", _than, 5)
		la("đợt mới báo lại", len(nk), 2)

	_chay(_moi_truong(cache, nk), lam)


@ca("v872 lỗi 400 khác (sai thân yêu cầu) không làm máy nghỉ gọi; redis hỏng thì vẫn gọi như cũ")
def _loi_khac():
	cache, nk = _Cache(), []

	def lam():
		sai = _R(400, {"type": "error", "error": {"type": "invalid_request_error", "message": "max_tokens: field required"}})
		r, _m = M.goi(_Rq(sai), "k", "claude-sonnet-5-5", _than, 5)
		dung("trả nguyên phản hồi lỗi", r is sai)
		rq = _Rq(_ok())
		M.goi(rq, "k", "claude-sonnet-5-5", _than, 5)
		la("không nghỉ: lượt sau vẫn gọi", rq.post_goi, 1)
		la("không ghi Error Log", nk, [])

	_chay(_moi_truong(cache, nk), lam)
	hong = types.SimpleNamespace(get_value=lambda *a, **k: (_ for _ in ()).throw(RuntimeError("redis")),
		set_value=lambda *a, **k: (_ for _ in ()).throw(RuntimeError("redis")))

	def lam2():
		rq = _Rq(_ok())
		r, _m = M.goi(rq, "k", "claude-sonnet-5-5", _than, 5)
		la("redis hỏng vẫn gọi", (rq.post_goi, r.status_code), (1, 200))
		r2, _m = M.goi(_Rq(_het()), "k", "claude-sonnet-5-5", _than, 5)
		dung("redis hỏng, hết số dư: vẫn trả câu tạm dừng", getattr(r2, "tam_dung", False))

	_chay(_moi_truong(hong, []), lam2)


@ca("v872 một nguồn nhận biết hết số dư: câu Anthropic, kiểu billing_error, câu giả của máy; lỗi khác không tính")
def _la_het():
	dung("câu credit balance", tro_ly_loi.la_het_so_du({"error": {"type": "invalid_request_error", "message": CAU_HET}}))
	dung("billing_error", tro_ly_loi.la_het_so_du({"error": {"type": "billing_error", "message": "x"}}))
	dung("câu giả của máy", tro_ly_loi.la_het_so_du({"error": {"type": "het_so_du", "message": "x"}}))
	dung("thân là chữ thô", tro_ly_loi.la_het_so_du("... credit balance is too low ..."))
	dung("lỗi khác không tính", not tro_ly_loi.la_het_so_du({"error": {"type": "rate_limit_error", "message": "slow down"}}))
	dung("thân rỗng", not tro_ly_loi.la_het_so_du(None))


@ca("v872 hộp thư: AI tạm dừng thì _goi ném AiTamDung (vẫn là ValueError) kèm câu ngắn cho Sales; chạm trần giữ câu cũ")
def _hop_thu_goi():
	from vagabond import hop_thu_tro_ly as HT

	va = [um.patch("vagabond.lib.key", lambda c, f: "khoa", create=True),
		um.patch.dict("sys.modules", {"requests": types.ModuleType("requests")})]

	def lam():
		with um.patch.object(M, "goi", lambda *a, **k: (M.TraLoiTamDung(), "m")):
			try:
				HT._goi({"tro_ly_mo_hinh": ""}, "h", "n")
				dung("phải ném", False)
			except HT.AiTamDung as e:
				dung("vẫn là ValueError", isinstance(e, ValueError))
				la("câu ngắn cho Sales", e.ngan, M.CAU_NGAN_HET_SO_DU)
		with um.patch.object(M, "goi", lambda *a, **k: (M.TraLoiVuotTran("Hôm nay máy đã dùng 5,00 USD cho AI"), "m")):
			try:
				HT._goi({"tro_ly_mo_hinh": ""}, "h", "n", viec="dien_don")
				dung("phải ném", False)
			except HT.AiTamDung as e:
				la("chạm trần giữ câu cũ", (str(e), e.ngan), ("Hôm nay máy đã dùng 5,00 USD cho AI",) * 2)

	_chay(va, lam)


def _goi_y_mot(loi):
	"""Chạy hop_thu_goi_y.doc_mot với nguồn giả; _goi ném `loi`. Trả (Error Log, lý do ghi cho Sales)."""
	from vagabond import hop_thu_don as D
	from vagabond import hop_thu_goi_y as G
	from vagabond import hop_thu_tro_ly, lib

	nk, ly_do = [], []
	tin = [Doi(name="T1", chieu="Vào", noi_dung="Cho chị hỏi giá bánh", luc="2026-12-10 10:00:00")]

	def goi(*a, **k):
		raise loi

	va = [um.patch.object(G, "bat", lambda c: 1), um.patch.object(G.hop_thu, "cd", lambda: Doi(goi_y_bat=1)),
		um.patch.object(lib, "cfg", lambda: Doi()), um.patch.object(lib, "key", lambda c, f: "khoa-gia"),
		um.patch.object(D, "so_dien_hom_nay", lambda: 0), um.patch.object(D, "_dem_dien", lambda: 1),
		um.patch.object(frappe, "get_all", lambda *a, **k: tin), um.patch.object(G, "_moc_don", lambda ht: None),
		um.patch.object(G.hop_thu, "cau_mau", lambda c: []), um.patch.object(D, "_mon_cho_ai", lambda: []),
		um.patch.object(hop_thu_tro_ly, "_goi", goi),
		um.patch.object(G, "get_datetime", lambda v: datetime.datetime.fromisoformat(str(v))),
		um.patch.object(G, "_ghi_loi", lambda ht, l: ly_do.append(l)),
		um.patch.object(frappe, "log_error", lambda *a, **k: nk.append(k.get("title")), create=True)]
	_chay(va, lambda: G.doc_mot("HT-1"))
	return nk, ly_do


@ca("v872 Gợi ý cho Sales (mỗi phút): AI tạm dừng thì ghi lý do cho Sales, KHÔNG ghi Error Log; lỗi lạ vẫn ghi")
def _goi_y():
	from vagabond import hop_thu_tro_ly as HT

	nk, ly_do = _goi_y_mot(HT.AiTamDung("câu dài", M.CAU_NGAN_HET_SO_DU))
	la("không ghi Error Log", nk, [])
	la("Sales thấy lý do", ly_do, [M.CAU_NGAN_HET_SO_DU])
	nk, ly_do = _goi_y_mot(ValueError("Mô hình trả lỗi 500"))
	la("lỗi lạ vẫn ghi Error Log", nk, ["Chat tư vấn khách: Gợi ý cho Sales chưa đọc được"])


def _soan(loi):
	from vagabond import hop_thu_thuan as t
	from vagabond import hop_thu_tro_ly as tl

	nk, tt = [], []
	h = Doi(name="HT-1", cho_tra_loi=1, kenh="zalo", loai_chat="Hỏi mua", ten_kenh_khach="")
	tin = [Doi(name="T1", chieu="Vào", noi_dung="Cho chị hỏi giá bánh", luc="2026-12-10 10:00:00")]

	def goi(*a, **k):
		raise loi

	va = [um.patch.object(tl.hop_thu, "cd", lambda: Doi(tro_ly_bat=1, so_tay="", che_do="duyet_tung_tin")),
		um.patch.object(frappe.db, "get_value", lambda *a, **k: h, create=True),
		um.patch.object(frappe, "get_all", lambda *a, **k: tin), um.patch.object(frappe.db, "exists", lambda *a, **k: False, create=True),
		um.patch.object(tl, "_dem_hom_nay", lambda: 0), um.patch.object(tl, "_mon_tro_ly", lambda: []),
		um.patch.object(tl, "_goi", goi), um.patch("vagabond.lib.cfg", lambda: Doi()),
		um.patch("vagabond.tin_tu_dong.xung_cua", lambda ht: "chị"),
		um.patch.object(tl, "_ghi_tt", lambda ht, n: tt.append(n)),
		um.patch.object(frappe, "log_error", lambda *a, **k: nk.append(k.get("title")), create=True)]
	_chay(va, lambda: tl.soan("HT-1"))
	return nk, [(x.get("buoc"), x.get("ly_do")) if isinstance(x, dict) else x for x in tt], t


@ca("v872 trợ lý soạn câu (mỗi tin khách): AI tạm dừng thì ghi lý do lên hội thoại, KHÔNG ghi Error Log; lỗi lạ vẫn ghi")
def _tro_ly():
	from vagabond import hop_thu_tro_ly as HT

	nk, tt, t = _soan(HT.AiTamDung("câu dài", M.CAU_NGAN_HET_SO_DU))
	la("không ghi Error Log", nk, [])
	la("ghi đúng một dòng trạng thái", len(tt), 1)
	dung("trạng thái mang câu ngắn cho Sales (%r)" % (tt,), M.CAU_NGAN_HET_SO_DU in json.dumps(tt, ensure_ascii=False))
	nk, tt, t = _soan(ValueError("Mô hình trả lỗi 500"))
	la("lỗi lạ vẫn ghi Error Log", nk, ["Chat tư vấn khách: trợ lý chưa soạn được"])


# ------------------------------------------------------------ khoá kéo đơn Pancake


class _Timeout(Exception):
	pass


class _LockTimeoutError(Exception):
	pass


def _mo_khoa(ban):
	"""Thư viện filelock giả: `ban` = True thì acquire hết giờ."""
	vet = {"acquire": 0, "release": 0, "cho": None}

	class FileLock(object):
		def __init__(self, duong, timeout=None):
			vet["duong"], vet["cho"] = duong, timeout

		def acquire(self):
			vet["acquire"] += 1
			if ban:
				raise _Timeout("bận")

		def release(self):
			vet["release"] += 1

	fl = types.ModuleType("filelock")
	fl.FileLock, fl.Timeout = FileLock, _Timeout
	flk = types.ModuleType("frappe.utils.file_lock")
	flk.LockTimeoutError = _LockTimeoutError
	return vet, {"filelock": fl, "frappe.utils.file_lock": flk}


@ca("v872 khoá kéo đơn: bận thì ném LockTimeoutError nhưng KHÔNG ghi Error Log 'Filelock'; lỗi trong thân giữ nguyên lớp và nhả khoá")
def _khoa():
	from vagabond import van_don as V

	nk = []
	for ban in (True, False):
		vet, mo = _mo_khoa(ban)
		with um.patch.dict(sys.modules, mo), \
				um.patch.object(frappe.utils, "get_site_path", lambda *p: "/site/" + "/".join(p), create=True), \
				um.patch.object(frappe, "log_error", lambda *a, **k: nk.append(a or k), create=True):
			if ban:
				def vao():
					with V._khoa_pancake(20):
						pass
				nem("bận: ném LockTimeoutError", vao, _LockTimeoutError)
				la("chờ đúng số giây truyền vào", vet["cho"], 20)
				la("đúng tệp khoá cũ (chung với frappe filelock)", vet["duong"].endswith("locks/vagabond_van_don_pancake.lock"), True)
			else:
				def loi_than():
					with V._khoa_pancake(1):
						raise _Timeout("Timeout của việc khác trong thân")
				nem("Timeout trong thân không bị đổi thành khoá bận", loi_than, _Timeout)
				la("nhả khoá dù thân lỗi", (vet["acquire"], vet["release"]), (1, 1))
	la("không dòng Error Log nào", nk, [])


def _lich(tra, cache, nk):
	"""Chạy van_don.dong_bo_tu_dong một lượt; _dong_bo_pancake trả theo `tra` (ngoại lệ hoặc dict)."""
	from vagabond import van_don as V

	_vet, mo = _mo_khoa(False)
	cho = []

	def dong_bo(ngay, cho_s=None, **k):
		cho.append(k.get("cho"))
		if isinstance(tra, Exception):
			raise tra
		return tra

	va = [um.patch.dict(sys.modules, mo), um.patch.object(V, "_dong_bo_pancake", dong_bo),
		um.patch.object(frappe, "cache", lambda *a, **k: cache),
		um.patch.object(frappe, "log_error", lambda *a, **k: nk.append(k.get("title") or (a[1] if len(a) > 1 else "")), create=True),
		um.patch.object(frappe, "get_traceback", lambda *a, **k: "vet", create=True)]
	_chay(va, V.dong_bo_tu_dong)
	return cho


@ca("v872 lịch 5 phút: khoá bận thì bỏ lượt êm (không Error Log), chờ khoá 20 giây; bỏ liền 4 lượt báo MỘT dòng; kéo được thì đếm lại")
def _lich_5_phut():
	from vagabond import van_don as V

	cache, nk = _Cache(), []
	cho = _lich(_LockTimeoutError("bận"), cache, nk)
	la("chờ khoá lâu hơn nút tay", cho, [V.CHO_KHOA_LICH])
	la("bỏ lượt êm", nk, [])
	for _ in range(2):
		_lich(_LockTimeoutError("bận"), cache, nk)
	la("3 lượt bỏ: chưa báo", nk, [])
	_lich(_LockTimeoutError("bận"), cache, nk)
	la("lượt bỏ thứ 4: báo một dòng", nk, ["van_don: khoa keo don Pancake bi giu lien tuc"])
	for _ in range(5):
		_lich(_LockTimeoutError("bận"), cache, nk)
	la("bỏ tiếp: không báo lặp", len(nk), 1)
	_lich({"loi": []}, cache, nk)
	la("kéo được: đếm về 0", cache.get_value(V.KHOA_DEM_BO_LUOT), 0)
	nk2 = []
	_lich(RuntimeError("Pancake hỏng"), _Cache(), nk2)
	la("lỗi khác vẫn ghi Error Log mỗi ngày", nk2, ["van_don: dong bo tu dong 2026-08-15", "van_don: dong bo tu dong 2026-08-16"])


@ca("v872 đếm lượt bỏ (thuần): chỉ báo đúng lần chạm ngưỡng, giá trị lạ coi như 0")
def _dem():
	from vagabond import van_don as V

	la("lần đầu", V.dem_bo_luot_moi(None, True), (1, False))
	la("chạm ngưỡng", V.dem_bo_luot_moi(V.BAO_KHI_BO_LIEN - 1, True), (V.BAO_KHI_BO_LIEN, True))
	la("qua ngưỡng", V.dem_bo_luot_moi(V.BAO_KHI_BO_LIEN, True), (V.BAO_KHI_BO_LIEN + 1, False))
	la("kéo được", V.dem_bo_luot_moi(7, False), (0, False))
	la("số âm", V.dem_bo_luot_moi(-3, True), (1, False))


@ca("v872 nút Đồng bộ (Sales bấm) khi lịch đang kéo: câu dễ hiểu, giữ lớp LockTimeoutError")
def _nut_tay():
	from vagabond import van_don as V

	_vet, mo = _mo_khoa(False)

	def nem_khoa(*a, **k):
		raise _LockTimeoutError("Khoá vagabond_van_don_pancake đang bận")

	def throw(m, exc=None, *a, **k):
		raise (exc or frappe.ValidationError)(m)

	with um.patch.dict(sys.modules, mo), um.patch.object(V, "_la_sales", lambda: True), \
			um.patch.object(V, "_dong_bo_pancake", nem_khoa), um.patch.object(frappe, "throw", throw):
		try:
			V.dong_bo_pancake("2026-12-16")
			dung("phải ném", False)
		except _LockTimeoutError as e:
			dung("câu nói việc cần làm", "Chờ khoảng 1 phút rồi bấm Kéo đơn lại" in str(e) and "vagabond_van_don_pancake" not in str(e))


# ------------------------------------------------------------ lượt đọc site qua GitHub


@ca("v872 lượt đọc site: Error Log thật ghi đường dẫn tương đối apps/vagabond/..., vẫn ra đúng chỗ trong app")
def _cho_tuong_doi():
	vet = ('Traceback (most recent call last):\n'
		'  File "apps/frappe/frappe/utils/background_jobs.py", line 120, in execute_job\n'
		'  File "apps/vagabond/vagabond/hop_thu_goi_y.py", line 128, in doc_mot\n'
		'  File "apps/vagabond/vagabond/hop_thu_tro_ly.py", line 114, in _goi\n'
		'ValueError: Mô hình trả lỗi 400\n')
	la("đường tương đối", GT.cho_trong_app(vet), "vagabond/hop_thu_tro_ly.py:114 _goi")
	la("đường tuyệt đối vẫn chạy", GT.cho_trong_app(vet.replace('"apps/', '"/home/frappe/frappe-bench/apps/')),
		"vagabond/hop_thu_tro_ly.py:114 _goi")
	la("app khác tên gần giống không khớp", GT.cho_trong_app('File "apps/vagabond_x/vagabond/a.py", line 1, in f'), "")
	la("không qua app", GT.cho_trong_app('File "apps/frappe/frappe/a.py", line 1, in f'), "")
	la("lớp lỗi", GT.lop_loi(vet), "ValueError")
