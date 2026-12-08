# -*- coding: utf-8 -*-
"""v746: chọn mô hình AI từ danh sách Anthropic, tự thay khi mô hình bị ngừng.

Anh Việt 08/12/2026: "Lỡ sonnet 5.5 cũng bị khai tử thì sao? Em làm ô trong
cài đặt để anh chọn mô hình được không?". Chọn một ô chung cho mọi việc dùng AI.

Phần màn hình đo và chụp bằng cong_cu/chup_mo_hinh_746.cjs (Chromium 390 px).
Các ca dưới kiểm phần máy chủ: đọc đủ danh sách, chọn bản thay thế, gọi lại
một lần khi mô hình không còn, kiểm lại tên ở đường ghi. Dữ liệu giả.
"""

import json

from vagabond import mo_hinh_ai
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_tro_ly_cho_556 import _nap as _nap_tro_ly


def _m(i, tao, ten=""):
	return {"id": i, "display_name": ten, "created_at": tao, "type": "model"}


class _R:
	def __init__(self, ma, than):
		self.status_code = ma
		self._than = than
		self.text = json.dumps(than)

	def json(self):
		return self._than


KHONG_CO = {"type": "error", "error": {"type": "not_found_error", "message": "model: claude-sonnet-5-5"}}
DUNG = {"content": [{"type": "text", "text": "Được"}], "stop_reason": "end_turn"}


class _Rq:
	"""requests giả: post theo kịch bản theo tên mô hình, get trả các trang /v1/models."""

	def __init__(self, chet=(), trang=None):
		self.chet = set(chet)
		self.trang = trang or []
		self.post_goi, self.get_goi = [], []

	def post(self, url, headers=None, data=None, timeout=None):
		t = json.loads(data)
		self.post_goi.append(t)
		return _R(404, KHONG_CO) if t["model"] in self.chet else _R(200, DUNG)

	def get(self, url, params=None, headers=None, timeout=None):
		self.get_goi.append(dict(params or {}))
		i = len(self.get_goi) - 1
		return _R(200, self.trang[i] if i < len(self.trang) else {"data": [], "has_more": False})


def _mot_trang(ds):
	return [{"data": ds, "has_more": False, "last_id": ds[-1]["id"] if ds else None}]


@ca("v746: danh sách chỉ có mô hình Claude còn dùng được, Sonnet trước, mới nhất trước, đánh dấu mặc định")
def _loc():
	ds = mo_hinh_ai.loc_danh_sach([
		{"data": [_m("claude-opus-5-5", "2026-10-01T00:00:00Z", "Claude Opus 5.5"),
			_m("claude-sonnet-4-5-20250929", "2025-09-29T00:00:00Z"),
			_m("claude-sonnet-5", "2026-05-01T00:00:00Z", "Claude Sonnet 5")]},
		{"data": [_m("claude-sonnet-5-5", "2026-10-15T00:00:00Z", "Claude Sonnet 5.5"),
			_m("claude-opus-5-5", "2026-10-01T00:00:00Z", "Claude Opus 5.5"),
			_m("embedding-x", "2026-11-01T00:00:00Z"), _m("claude-haiku-5-5", "2026-09-01T00:00:00Z")]}])
	la("thứ tự", [x["id"] for x in ds], ["claude-sonnet-5-5", "claude-sonnet-5", "claude-opus-5-5", "claude-haiku-5-5"])
	la("đánh dấu mặc định", [x["id"] for x in ds if x["mac_dinh"]], ["claude-sonnet-5-5"])
	la("tên thiếu thì tự đặt", ds[-1]["ten"], "Claude Haiku 5.5")
	dung("mỗi dòng có câu giải thích", all(x["mo_ta"] for x in ds))


@ca("v746: đọc ĐỦ mọi trang danh sách mô hình (không chỉ trang đầu)")
def _du_trang():
	t1 = [_m("claude-sonnet-%d" % (100 + i), "2026-01-%02dT00:00:00Z" % (1 + i % 28)) for i in range(100)]
	t2 = [_m("claude-opus-%d" % (100 + i), "2026-02-01T00:00:00Z") for i in range(100)]
	t3 = [_m("claude-haiku-5-5", "2026-09-01T00:00:00Z")]
	rq = _Rq(trang=[{"data": t1, "has_more": True, "last_id": "claude-sonnet-199"},
		{"data": t2, "has_more": True, "last_id": "claude-opus-199"},
		{"data": t3, "has_more": False, "last_id": "claude-haiku-5-5"}])
	ds, loi = mo_hinh_ai.lay_danh_sach(rq, "khoa-gia")
	la("không lỗi", loi, "")
	la("đủ 201 mô hình", len(ds), 201)
	la("trang sau gửi after_id", [g.get("after_id") for g in rq.get_goi], [None, "claude-sonnet-199", "claude-opus-199"])
	dung("có mô hình ở trang cuối", "claude-haiku-5-5" in [x["id"] for x in ds])


@ca("v746: bản thay thế: cùng dòng mới nhất, rồi mặc định, không bao giờ là chính tên cũ")
def _thay():
	ds = mo_hinh_ai.loc_danh_sach(_mot_trang([
		_m("claude-sonnet-6", "2027-03-01T00:00:00Z"), _m("claude-sonnet-5", "2026-05-01T00:00:00Z"),
		_m("claude-opus-6", "2027-02-01T00:00:00Z"), _m("claude-opus-5-5", "2026-10-01T00:00:00Z"),
		_m("claude-haiku-5-5", "2026-09-01T00:00:00Z")]))
	la("Sonnet 5.5 ngừng thì Sonnet mới nhất", mo_hinh_ai.ban_thay_the("claude-sonnet-5-5", ds), "claude-sonnet-6")
	la("Opus 5.5 ngừng thì Opus mới nhất còn lại", mo_hinh_ai.ban_thay_the("claude-opus-5-5", ds), "claude-opus-6")
	la("Haiku ngừng hết dòng thì Sonnet mới nhất",
		mo_hinh_ai.ban_thay_the("claude-haiku-5-5", [x for x in ds if x["dong"] != "haiku"]), "claude-sonnet-6")
	la("tên gõ sai thì mặc định nếu còn", mo_hinh_ai.ban_thay_the("mo-hinh-gia",
		ds + [{"id": "claude-sonnet-5-5", "dong": "sonnet", "tao": "2026-10-15"}]), "claude-sonnet-5-5")
	la("tên cũ có trong bảng ngừng", mo_hinh_ai.ban_thay_the("claude-sonnet-4-5", []), "claude-sonnet-5-5")
	la("không đọc được danh sách thì mặc định", mo_hinh_ai.ban_thay_the("claude-opus-5-5", []), mo_hinh_ai.MO_HINH_MAC_DINH)


@ca("v746: lỗi không có mô hình nhận đúng; lỗi 404 khác và lỗi khoá không nhầm")
def _nhan_loi():
	dung("404 not_found model", mo_hinh_ai.khong_co_mo_hinh(404, KHONG_CO))
	dung("401 không phải", not mo_hinh_ai.khong_co_mo_hinh(401, {"error": {"type": "authentication_error", "message": "invalid x-api-key"}}))
	dung("404 đường dẫn sai không phải", not mo_hinh_ai.khong_co_mo_hinh(404, {"error": {"type": "not_found_error", "message": "Not found"}}))


@ca("v746: mô hình bị ngừng thì tự gọi lại MỘT lần bằng bản mới nhất cùng dòng")
def _goi_lai():
	rq = _Rq(chet={"claude-sonnet-5-5"}, trang=_mot_trang([_m("claude-sonnet-6", "2027-03-01T00:00:00Z")]))
	r, dung_mh = mo_hinh_ai.goi(rq, "khoa-gia", "claude-sonnet-5-5",
		lambda m: mo_hinh_ai.than_yeu_cau(m, "hệ", "hỏi", 900, 0), 30)
	la("mã trả về", r.status_code, 200)
	la("mô hình đã dùng", dung_mh, "claude-sonnet-6")
	la("hai lượt gọi", [t["model"] for t in rq.post_goi], ["claude-sonnet-5-5", "claude-sonnet-6"])
	dung("lượt hai dựng thân theo tên mới", "temperature" not in rq.post_goi[1])


@ca("v746: lỗi khác 404 không gọi lại; bản thay thế cũng hỏng thì trả lỗi gốc")
def _khong_goi_lai():
	class _Rq400(_Rq):
		def post(self, url, headers=None, data=None, timeout=None):
			self.post_goi.append(json.loads(data))
			return _R(400, {"error": {"type": "invalid_request_error", "message": "temperature"}})
	rq = _Rq400()
	r, mh = mo_hinh_ai.goi(rq, "k", "claude-sonnet-5-5", lambda m: {"model": m}, 30)
	la("400 gọi một lần", len(rq.post_goi), 1)
	la("400 trả nguyên", (r.status_code, mh), (400, "claude-sonnet-5-5"))
	rq = _Rq(chet={"claude-sonnet-5-5", "claude-sonnet-6"}, trang=_mot_trang([_m("claude-sonnet-6", "2027-03-01T00:00:00Z")]))
	r, mh = mo_hinh_ai.goi(rq, "k", "claude-sonnet-5-5", lambda m: {"model": m}, 30)
	la("cả hai hỏng thì trả lỗi gốc", (r.status_code, mh), (404, "claude-sonnet-5-5"))
	la("không gọi quá hai lần", len(rq.post_goi), 2)

	class _Rq404(_Rq):
		def post(self, url, headers=None, data=None, timeout=None):
			self.post_goi.append(json.loads(data))
			return _R(404, {"error": {"type": "not_found_error", "message": "Not found"}})
	rq = _Rq404(trang=_mot_trang([_m("claude-sonnet-6", "2027-03-01T00:00:00Z")]))
	r, mh = mo_hinh_ai.goi(rq, "k", "claude-sonnet-5-5", lambda m: {"model": m}, 30)
	la("404 không phải mô hình thì không gọi lại", (len(rq.post_goi), mh), (1, "claude-sonnet-5-5"))


@ca("v746: trợ lý hướng dẫn tự đổi khi mô hình chọn bị ngừng, ghi nhật ký tên thật đã dùng")
def _tro_ly_that():
	rq = _Rq(chet={"claude-opus-5-5"}, trang=_mot_trang([_m("claude-opus-6", "2027-02-01T00:00:00Z")]))
	m, _ = _nap_tro_ly(rq.post)
	m.requests.get = rq.get
	tra_loi, mh = m._goi_mo_hinh({"tro_ly_mo_hinh": "claude-opus-5-5"}, "Quy trình hoàn tiền?", "tư liệu", None)
	la("câu trả lời", tra_loi, "Được")
	la("tên ghi nhật ký là tên thật", mh, "claude-opus-6")


@ca("v746: đường ghi kiểm lại tên mô hình: tên lạ, tên đã ngừng, tên Anthropic không còn đều bị chặn")
def _kiem_ghi():
	rq = _Rq(trang=_mot_trang([_m("claude-sonnet-5-5", "2026-10-15T00:00:00Z"), _m("claude-opus-5-5", "2026-10-01T00:00:00Z")]))
	m, fr = _nap_tro_ly(rq.post)
	m.requests.get = rq.get
	for ten in ("gpt-5", "claude-sonnet-4-5", "claude-opus-9"):
		rq.get_goi = []
		try:
			m._kiem_mo_hinh(ten, "khoa-gia")
			dung("phải chặn %s" % ten, False)
		except fr.ValidationError as e:
			dung("câu báo chỉ cách chọn (%s)" % ten, "chọn trong danh sách" in str(e))
	rq.get_goi = []
	la("tên có trong danh sách", m._kiem_mo_hinh("claude-opus-5-5", "khoa-gia"), "claude-opus-5-5")
	la("chưa có khoá thì nhận tên đúng dạng", m._kiem_mo_hinh("claude-opus-5-5", ""), "claude-opus-5-5")
	la("chữ theo hệ thống khớp màn hình", m.MO_HINH_THEO_HE_THONG, "theo_he_thong")


@ca("v746: tên đọc được cho thẻ đang chọn")
def _ten():
	la("Sonnet 5.5", mo_hinh_ai.ten_hien("claude-sonnet-5-5"), "Claude Sonnet 5.5")
	la("Sonnet 5", mo_hinh_ai.ten_hien("claude-sonnet-5"), "Claude Sonnet 5")
	la("Haiku có ngày", mo_hinh_ai.ten_hien("claude-haiku-4-5-20251001"), "Claude Haiku 4.5")
	la("rỗng", mo_hinh_ai.ten_hien(""), "")


@ca("v746: đã tự thay một lần thì lượt sau gọi thẳng bản thay thế; chọn lại và lưu thì xoá cảnh báo")
def _nho_thay():
	import sys
	import types
	fr = sys.modules["frappe"]
	cu_cache = fr.cache
	kho = {}
	fr.cache = lambda *a, **k: types.SimpleNamespace(
		get_value=lambda k: kho.get(k), set_value=lambda k, v, **kw: kho.__setitem__(k, v),
		delete_value=lambda k: kho.pop(k, None))
	cu_log = getattr(fr, "log_error", None)
	fr.log_error = lambda *a, **k: None
	try:
		rq = _Rq(chet={"claude-sonnet-5-5"}, trang=_mot_trang([_m("claude-sonnet-6", "2027-03-01T00:00:00Z")]))
		mo_hinh_ai.goi(rq, "k", "claude-sonnet-5-5", lambda m: {"model": m}, 30)
		la("cảnh báo đã ghi", mo_hinh_ai.doc_canh_bao(), {"cu": "claude-sonnet-5-5", "moi": "claude-sonnet-6"})
		rq.post_goi = []
		r, mh = mo_hinh_ai.goi(rq, "k", "claude-sonnet-5-5", lambda m: {"model": m}, 30)
		la("lượt sau gọi thẳng bản thay thế, một lần", [t["model"] for t in rq.post_goi], ["claude-sonnet-6"])
		la("tên đã dùng", mh, "claude-sonnet-6")
		rq.post_goi = []
		mo_hinh_ai.goi(rq, "k", "claude-opus-5-5", lambda m: {"model": m}, 30)
		la("mô hình khác không bị đổi", [t["model"] for t in rq.post_goi], ["claude-opus-5-5"])
		mo_hinh_ai.xoa_canh_bao()
		la("lưu lại thì hết cảnh báo", mo_hinh_ai.doc_canh_bao(), None)
	finally:
		fr.cache = cu_cache
		if cu_log is not None:
			fr.log_error = cu_log
