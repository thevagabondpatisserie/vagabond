# -*- coding: utf-8 -*-
"""v904 (anh Việt hỏi 18/12/2026 trên màn Hôm nay của giám đốc): lỗi lặp trên máy chủ.

Site 18/12 trong 24 giờ: 1.899 dòng "https://...invoice.xml -> HTTP 400" (M-Invoice từ chối tải XML
hoá đơn mua, chưa tờ nào tải được, mỗi tờ một dòng và tiêu đề là đường dẫn vì log_error gọi theo vị
trí), 141 dòng "mo_hinh_ai: het so du Anthropic" dù mã định 6 giờ một dòng (cờ cache không giữ),
hàng chục dòng cùng một tin Zalo chưa có nhóm nhận, 268 dòng "Session Stopped" lúc deploy, và màn
báo "chưa thấy bản sao lưu" trong khi Frappe Cloud có bản mỗi ngày ở kho ngoài.

Ca chốt:
  - loi_gian.ghi: cùng tiêu đề đã có trong N giờ thì không ghi thêm, kể cả khi cache mất;
  - hết số dư AI: cache quên giữa các lần vẫn chỉ một dòng nhờ đọc bảng Error Log;
  - kéo XML M-Invoice: nhịp dừng sau 3 lần tải hỏng liền, cả nhịp một dòng tiêu đề mô-đun, nhịp sau
    trong 24 giờ không ghi thêm; tải được thì không dừng;
  - tin Zalo chưa có nhóm nhận: gọi nhiều lần chỉ một dòng;
  - một dòng giãn vẫn giữ sự cố mở trên màn Hôm nay (Codex #869);
  - gom lỗi lặp bỏ "Session Stopped"; thư mục sao lưu rỗng không mở sự cố.
(ban_hang kéo requests ở đầu tệp nên không nạp được ở tầng này; lệch tổng Pancake chỉ đổi
cách gọi log_error sang tên tham số.)
Dữ liệu trong ca là dữ liệu giả.
"""

import datetime
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la

gia_lap()

import frappe  # noqa: E402

from vagabond import chu_ky_cqt as C  # noqa: E402
from vagabond import loi_gian as G  # noqa: E402
from vagabond import suc_khoe_thuan as T  # noqa: E402


class _BangLoi(object):
	"""Bảng Error Log giả: exists đọc theo tiêu đề và mốc giờ như frappe.db.exists."""

	def __init__(self):
		self.dong = []

	def exists(self, dt, f=None, *a, **k):
		if dt != "Error Log":
			return False
		moc = f["creation"][1]
		return any(d["method"] == f["method"] and d["creation"] >= moc for d in self.dong)

	def log_error(self, title=None, message=None, *a, **k):
		self.dong.append({"method": title, "message": message, "creation": frappe.utils.now_datetime()})

	def fr(self):
		return types.SimpleNamespace(db=types.SimpleNamespace(exists=self.exists), log_error=self.log_error)


@ca("v904 loi_gian: cùng tiêu đề trong 6 giờ chỉ một dòng; quá 6 giờ, tiêu đề khác thì ghi; bảng hỏng thì vẫn ghi")
def _gian():
	b = _BangLoi()
	fr = b.fr()
	la("lần đầu ghi", G.ghi("mo_dun: viec", "a", fr=fr), True)
	for _ in range(20):
		G.ghi("mo_dun: viec", "a", fr=fr)
	la("20 lần sau không ghi thêm", len(b.dong), 1)
	G.ghi("mo_dun: viec khac", "b", fr=fr)
	la("tiêu đề khác thì ghi", len(b.dong), 2)
	b.dong[0]["creation"] -= datetime.timedelta(hours=7)
	la("quá 6 giờ thì ghi lại", G.ghi("mo_dun: viec", "a", fr=fr), True)
	la("tiêu đề dài: so và ghi cùng chuỗi đã cắt 140", G.ghi("x" * 300, "c", fr=fr) and not G.ghi("x" * 300, "c", fr=fr), True)

	def hong(*a, **k):
		raise RuntimeError("db")
	log = []
	fr2 = types.SimpleNamespace(db=types.SimpleNamespace(exists=hong), log_error=lambda **k: log.append(k["title"]))
	G.ghi("mo_dun: viec", "a", fr=fr2)
	la("không đọc được bảng: thà ghi thừa", log, ["mo_dun: viec"])


@ca("v904 hết số dư AI: cache quên giữa các tiến trình vẫn chỉ MỘT dòng Error Log trong 6 giờ")
def _het_so_du():
	from vagabond import mo_hinh_ai as M

	b = _BangLoi()

	class CacheQuen(object):
		def get_value(self, *a, **k):
			return None

		def set_value(self, *a, **k):
			pass
	with um.patch.object(frappe, "cache", lambda *a, **k: CacheQuen()), \
			um.patch.object(frappe, "db", types.SimpleNamespace(exists=b.exists)), \
			um.patch.object(frappe, "log_error", b.log_error, create=True):
		for _ in range(30):
			M._ghi_het_so_du()
	la("30 lần thấy hết số dư, cache không giữ: một dòng", [d["method"] for d in b.dong], [M.TIEU_DE_HET_SO_DU])
	_con_su_co(b, "mo_hinh_ai")


def _con_su_co(b, nhom):
	"""Codex #869: máy ghi thưa còn MỘT dòng thì màn Hôm nay vẫn phải giữ sự cố mở, mức ít nhất
	Ảnh hưởng bộ phận; không được tự đóng chỉ vì số dòng dưới ngưỡng 5."""
	g = T.gom_loi_lap([(d["method"], d["creation"]) for d in b.dong])
	dung("một dòng giãn vẫn là lỗi lặp nhóm %s" % nhom, nhom in g and g[nhom]["gian"])
	la("mức sự cố nhóm %s" % nhom, T.muc_loi_lap(g[nhom]["so"], g[nhom]["gian"]), T.VUA)


class _KhoPI(object):
	"""Hoá đơn mua giả cho nhịp kéo XML: M-Invoice trả lỗi hay trả được tuỳ danh sách."""

	def __init__(self, n, tai_duoc=()):
		self.ds = [Doi(name="ACC-PINV-2026-%05d" % i, custom_minvoice_id="MI-%d" % i) for i in range(n)]
		self.tai_duoc, self.goi = set(tai_duoc), []

	def xu_ly(self, pi, mi):
		self.goi.append(pi)
		if pi in self.tai_duoc:
			return {"tt": C.CK_CO, "keo": 1, "vet": "", "tai_hong": False}
		return {"tt": C.CK_CHUA, "keo": 0, "vet": "https://m.invalid/%s/download/invoice.xml -> HTTP 400" % mi, "tai_hong": True}


def _nhip(kho, b):
	db = types.SimpleNamespace(sql=lambda q, *a, **k: [(1,)] if "lock" in q else [], commit=lambda: None,
		rollback=lambda: None, exists=b.exists)
	vs = [um.patch.object(frappe, "db", db), um.patch.object(frappe, "log_error", b.log_error, create=True),
		um.patch.object(C, "_co_truong", lambda: True), um.patch.object(C, "ung_vien", lambda *a, **k: list(kho.ds)),
		um.patch.object(C, "xu_ly", kho.xu_ly), um.patch.object(frappe, "get_doc", lambda *a, **k: Doi(), create=True)]
	import vagabond.minvoice_dong_bo as MD
	vs.append(um.patch.object(MD, "_cai_dat", lambda: {"token": "t", "base": "https://m.invalid"}))
	for v in vs:
		v.start()
	try:
		return C.quet()
	finally:
		for v in reversed(vs):
			v.stop()


@ca("v904 kéo XML M-Invoice hỏng chung: nhịp dừng sau 3 lần hỏng liền, một dòng tiêu đề mô-đun, nhịp sau không thêm dòng")
def _keo_xml():
	la("thuần: 3 lần hỏng liền chưa kéo được thì dừng", (C.nen_dung(3, 0), C.nen_dung(2, 0), C.nen_dung(5, 1)), (True, False, False))
	b = _BangLoi()
	kho = _KhoPI(30)
	_nhip(kho, b)
	la("30 tờ chờ mà chỉ gọi M-Invoice 3 lần", len(kho.goi), C.DUNG_SAU_HONG)
	la("cả nhịp một dòng, tiêu đề là tên mô-đun", [d["method"] for d in b.dong], [C.TIEU_DE_TAI_HONG])
	la("nhóm lỗi lặp đúng mô-đun, không thành https", T.nhom_loi(b.dong[0]["method"]), "chu_ky_cqt")
	dung("lời nói rõ có bao nhiêu tờ và nhịp dừng sớm", "3 hoá đơn" in b.dong[0]["message"] and "dừng" in b.dong[0]["message"])
	for _ in range(10):
		_nhip(_KhoPI(30), b)
	la("10 nhịp sau trong 12 giờ: không thêm dòng", len(b.dong), 1)
	# v1214 (anh Việt 29/12/2026): chuyện này vô hại và không ai phải làm gì nên thôi mở sự cố, dòng nhật ký vẫn còn.
	la("một dòng XML không mở sự cố", T.gom_loi_lap([(d["method"], d["creation"]) for d in b.dong]), {})
	dung("dòng giãn luôn nằm trong cửa sổ 24 giờ của màn Hôm nay", C.GIO_BAO_TAI_HONG < 24)
	b2 = _BangLoi()
	kho2 = _KhoPI(6, tai_duoc={"ACC-PINV-2026-00000"})
	la("tờ đầu tải được: không dừng, đi hết 6 tờ", (_nhip(kho2, b2), len(kho2.goi)), (1, 6))


@ca("v904 tin Zalo chưa có nhóm nhận: gọi 20 lần chỉ một dòng Error Log cho mỗi tin")
def _zalo():
	# Bản Frappe giả chung chưa có get_url khi chạy lẻ tệp này (cùng cách thu_tin_zalo_604).
	if not hasattr(frappe.utils, "get_url"):
		frappe.utils.get_url = lambda *a, **k: "https://vagabond.test"
	from vagabond import kenh_zalo as kz

	b = _BangLoi()
	fr = types.SimpleNamespace(flags=types.SimpleNamespace(), db=types.SimpleNamespace(exists=b.exists), log_error=b.log_error)
	with um.patch.object(kz, "frappe", fr), um.patch.object(kz, "bao", lambda *a, **k: []), \
			um.patch.object(kz, "co_nhom_nhan", lambda *a, **k: False):
		for _ in range(20):
			kz.bao_hoac_ghi_loi("viec", "cong_no", "Dự chi", ma_tin=None)
	la("một dòng", len(b.dong), 1)
	dung("tiêu đề nói chưa có nhóm nhận", b.dong[0]["method"].startswith("Zalo: chưa có nhóm nhận"))
	_con_su_co(b, "kenh_zalo")


@ca("v904 gom lỗi lặp bỏ Session Stopped lúc deploy; thư mục sao lưu rỗng không mở sự cố, có tệp cũ vẫn báo cũ")
def _gom():
	luc = datetime.datetime(2026, 8, 15, 9, 0)
	dong = [("Session Stopped", luc)] * 300 + [("mo_hinh_ai: het so du Anthropic", luc)] * 6
	la("chỉ còn nhóm thật", sorted(T.gom_loi_lap(dong)), ["mo_hinh_ai"])
	le = [("hom_nay_gd: đọc chỉ số hỏng", luc)] * 2
	la("lỗi thường dưới 5 dòng vẫn không phải lỗi lặp", T.gom_loi_lap(le), {})
	la("thư mục rỗng: tắt, không mở sự cố", (T.danh_gia_sao_luu(None, luc), T.la_su_co({"tt": T.TAT})), (T.TAT, False))
	la("có tệp quá 26 giờ: vẫn cũ", T.danh_gia_sao_luu(luc - datetime.timedelta(hours=30), luc), T.CU)
	dung("thư mục rỗng: nguồn vẫn đọc được để sự cố cũ tự đóng", T.nguon_doc_duoc([{"tt": T.TAT}]))

