# -*- coding: utf-8 -*-
"""v992: chặn tạo mã hàng trùng ở mọi cửa (anh Việt chốt 23/12/2026).

Bẫy cần giữ:
  1. chỉ chặn ở một màn, còn Desk và nhập hàng loạt đi vòng;
  2. chặn luôn việc sửa mã cũ đang trùng tên (mã cũ phải sửa được bình thường);
  3. hai người cùng tạo: người chờ khoá đọc ảnh chụp cũ nên không thấy mã vừa tạo;
  4. hỏi "mã cùng loại" với bánh, bán thành phẩm, làm phiền người dùng.
"""

import io
import os
import subprocess
import sys
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()
import frappe  # noqa: E402

# Cùng cách thu_diem_ban_631: Frappe giả không có frappe.model.naming.
if "vagabond.danh_muc" not in sys.modules and "frappe.model.naming" not in sys.modules:
	sys.modules["frappe.model.naming"] = types.SimpleNamespace(getseries=lambda *a: "00001")

from vagabond import danh_muc as dm  # noqa: E402
from vagabond import ma_trung as mt  # noqa: E402

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class _Item(dict):
	flags = {}

	def __init__(self, moi=True, cu=None, **k):
		super().__init__(k)
		self._moi, self._cu, self.name = moi, cu, k.get("item_code")

	def is_new(self):
		return self._moi

	def get_doc_before_save(self):
		return self._cu


class _Db:
	"""ds: mã giao dịch này nhìn thấy; vua: mã người khác vừa ghi xong, chỉ câu đọc khoá mới thấy."""
	def __init__(self, ds, vua=(), khoa=1):
		self.ds, self.vua, self.khoa, self.cau, self.sau = list(ds), list(vua), khoa, [], []
		self.after_commit = self.after_rollback = types.SimpleNamespace(add=self.sau.append)

	def sql(self, q, t=None, as_dict=False):
		self.cau.append(q.split("(")[0].strip() if "_lock(" in q else ("khoa" if "lock in share mode" in q else "doc"))
		if "get_lock(" in q:
			return [[self.khoa]]
		if "`tabItem Group`" in q:
			return [["x"]] if t[0] == "Nhóm con nguyên liệu" else []
		if "item_name = %s" in q:
			return [d for d in self.ds + self.vua if d["ten"].lower() == t[0].lower()]
		if "creation >" in q:
			return [d for d in self.vua if not d.get("cu")]
		if "modified >" in q:
			return self.vua
		return [d for d in self.ds if not d["disabled"]]


def _m(ma, ten, tat=0):
	return frappe._dict(ma=ma, ten=ten, nhom="N", disabled=tat)


NL = "Nguyên vật liệu Thô"
KHO = [_m("NVLT00902", "Kem sữa béo, Cream, Hãng X"), _m("NVLT00903", "Kem sữa béo, Hãng Y"), _m("NVLT00904", "Đường vàng", 1),
	_m("BANH00901", "Bánh cuộn vị thử, size 16cm")]


def _luu(db, **k):
	try:
		with um.patch.object(frappe, "db", db):
			mt.kiem_mon(_Item(**k))
	except frappe.ValidationError as e:
		return str(e)
	return ""


@ca("v992 so tên: khác hãng, khác quy cách là cùng loại; khác quả, khác cách dùng thì không")
def _so_ten():
	for a, b, mong in (
		("Kem sữa béo, Hãng X", "Kem sữa béo, Hãng Y 500ml", True),
		("Bơ nhạt đông lạnh, Hãng X", "Bơ nhạt Unsalted, Hãng Y", True),
		("Dâu rừng xay nhuyễn, Hãng X", "Dâu rừng nghiền nhuyễn đông lạnh, Hãng Y", True),
		("Trái dâu rừng", "Quả dâu rừng, Kg", True),
		("Dâu rừng xay nhuyễn", "Dâu rừng nguyên trái", False),
		("Xoài xay nhuyễn", "Ổi hồng xay nhuyễn", False),
		("Chanh vàng nghiền", "Chanh xanh nghiền", False),
		("Bột nếp", "Bột năng", False),
		("Muối", "Muối hạt", False),
		("Trái", "Trái", True),
		("", "", False), (", ,", "Kem", False), (None, "Kem", False),
	):
		la("%s / %s" % (a, b), (mt.cung_loai(a, b), mt.cung_loai(b, a)), (mong, mong))


@ca("v992 trùng y hệt tên thì không lưu, ở mọi nhóm, kể cả khi đã chọn lý do; mã đã khoá không tính")
def _trung_ten():
	for ten in ("Bánh cuộn vị thử, size 16cm", "banh  cuon VI THU size 16cm"):
		cau = _luu(_Db(KHO), item_code="BANH00999", item_name=ten, item_group="Bánh", **{mt.O_LY_DO: "Loại hàng khác hẳn"})
		dung(ten + ": " + cau, "BANH00901" in cau and "đang dùng đúng tên này" in cau)
	la("mã khoá", _luu(_Db(KHO), item_code="NVLT00999", item_name="Đường vàng", item_group=NL), "")
	la("mã mới đang khoá sẵn", _luu(_Db(KHO), item_code="B", item_name="Bánh cuộn vị thử, size 16cm", item_group="Bánh", disabled=1), "")
	la("tên khác", _luu(_Db(KHO), item_code="B", item_name="Bánh cuộn vị thử, size 20cm", item_group="Bánh"), "")
	cau = _luu(_Db(KHO), item_code="BANH00901X", item_name=None, item_group="Bánh")
	la("chưa có tên thì so bằng mã", cau, "")


@ca("v992 nguyên liệu cùng loại: phải chọn lý do; nhóm con cũng áp; bánh và bán thành phẩm không hỏi")
def _cung_loai():
	ten = "Kem sữa béo, Hãng Z"
	for nhom in (NL, "Nhóm con nguyên liệu"):
		cau = _luu(_Db(KHO), item_code="M", item_name=ten, item_group=nhom)
		dung(cau, "NVLT00902" in cau and "NVLT00903" in cau and "Vì sao cần mã riêng" in cau and "BANH" not in cau)
		la("có lý do thì qua", _luu(_Db(KHO), item_code="M", item_name=ten, item_group=nhom, **{mt.O_LY_DO: "Khác dị ứng"}), "")
		dung("lý do chỉ khoảng trắng", _luu(_Db(KHO), item_code="M", item_name=ten, item_group=nhom, **{mt.O_LY_DO: "  "}) != "")
	for nhom in ("Bán thành phẩm Bánh", "Bánh lạnh", None):
		la("không hỏi: %s" % nhom, _luu(_Db(KHO), item_code="M", item_name=ten, item_group=nhom), "")
	la("nhiều mã thì kể năm rồi đếm phần còn lại", mt.cau_gan([_m("A%d" % i, "K") for i in range(8)]).count("(K)"), 5)
	dung("đếm phần còn lại", "và 3 mã nữa" in mt.cau_gan([_m("A%d" % i, "K") for i in range(8)]))
	dung("khác hãng không phải là lý do chọn được", not any("ãng" in k.replace("Loại hàng", "") for k, _x in mt.LY_DO))


@ca("v992 mã cũ sửa ô khác thì không đụng tới; đổi tên hoặc bật lại thành trùng mới chặn")
def _ma_cu():
	ds = KHO + [_m("BANH00902", "Bánh cuộn vị thử, size 16cm")]

	def sua(cu, **k):
		db = _Db(ds)
		return _luu(db, moi=False, cu=cu, item_code="BANH00902", item_group="Bánh", **k), len(db.cau)

	ten = "Bánh cuộn vị thử, size 16cm"
	la("đang trùng sẵn, sửa ô khác: không đọc gì", sua({"item_name": ten, "disabled": 0}, item_name=ten), ("", 0))
	dung("đổi tên thành trùng", "BANH00901" in sua({"item_name": "Tên cũ", "disabled": 0}, item_name=ten)[0])
	dung("bật lại mã trùng", "BANH00901" in sua({"item_name": ten, "disabled": 1}, item_name=ten)[0])
	la("đổi tên thành tên riêng: không tự báo trùng chính nó", sua({"item_name": "Cũ", "disabled": 0}, item_name="Bánh tên riêng")[0], "")
	la("chỉ sửa chữ hoa, dấu phẩy của chính nó", _luu(_Db(KHO), moi=False, cu={"item_name": "Bánh cuộn vị thử, size 16cm", "disabled": 0},
		item_code="BANH00901", item_group="Bánh", item_name="BÁNH CUỘN vị thử size 16cm"), "")
	la("khoá mã trùng thì cho", sua({"item_name": "Cũ", "disabled": 0}, item_name=ten, disabled=1)[0], "")
	la("đổi tên nguyên liệu cũ: không hỏi lý do", _luu(_Db(KHO), moi=False, cu={"item_name": "Kem", "disabled": 0}, item_code="NVLT00902",
		item_name="Kem sữa béo", item_group=NL), "")


@ca("v992 hai người cùng tạo: người sau chờ khoá, đọc bản vừa ghi, khoá giữ tới hết giao dịch; không lấy được khoá thì dừng")
def _cung_luc():
	db = _Db([], vua=[_m("NVLT00950", "Kem sữa béo, Hãng Q")])
	dung("mã cùng loại vừa ghi", "NVLT00950" in _luu(db, item_code="M", item_name="Kem sữa béo, Hãng Z", item_group=NL))
	la("khoá trước rồi mới đọc, chưa nhả", db.cau, ["select get_lock", "doc", "khoa", "khoa"])
	la("nhả ở cả hai đường kết thúc", len(db.sau), 2)
	with um.patch.object(frappe, "db", db):
		db.sau[0]()
	la("nhả khoá", db.cau[-1], "select release_lock")
	dung("vừa bị khoá thì bản mới thắng ảnh cũ", _luu(_Db([_m("A", "Tên thử một")], vua=[_m("A", "Tên thử một", 1)]),
		item_code="M", item_name="Tên thử một", item_group="Bánh") == "")
	# Codex 972: mã tạo từ lâu, người trước vừa đổi tên hoặc bật lại, tên khác dấu phẩy.
	doi = _m("BANH00960", "Bánh thử mốc, size 16")
	doi["cu"] = 1
	for truoc in ([_m("BANH00960", "Tên cũ")], []):
		dung("mã cũ vừa đổi tên hoặc bật lại", "BANH00960" in _luu(_Db(truoc, vua=[doi]),
			item_code="M", item_name="Bánh thử mốc size 16", item_group="Bánh"))
	db = _Db([], khoa=0)
	dung("không lấy được khoá", "Đang có người tạo mã" in _luu(db, item_code="M", item_name="Tên", item_group="Bánh"))
	la("không đọc khi chưa có khoá", (db.cau, db.sau), (["select get_lock"], []))


@ca("v992 mã cố định của phần mềm và mã con theo mẫu không bị chặn")
def _ngoai_le():
	from vagabond.phi_giao import MA_PHI_GIAO
	ds = [_m("X", "Phí giao hàng"), _m("Y", "Nhà xưởng và cải tạo mặt bằng")]
	la("phí giao", _luu(_Db(ds), item_code=MA_PHI_GIAO, item_name="Phí giao hàng", item_group="Dịch vụ"), "")
	la("tài sản", _luu(_Db(ds), item_code="TSCD-NHAXUONG", item_name="Nhà xưởng và cải tạo mặt bằng", item_group="Tài sản"), "")
	dung("mã tự đặt gần giống thì vẫn chặn", _luu(_Db(ds), item_code="TSCD-LA", item_name="Phí giao hàng", item_group="Tài sản") != "")
	la("mã con", _luu(_Db(ds), item_code="C", item_name="Phí giao hàng", variant_of="M", item_group="Dịch vụ"), "")


@ca("v992 mọi cửa: hook ở Item, ô lý do được dựng, không cửa nào còn bỏ qua được")
def _moi_cua():
	hooks = io.open(os.path.join(GOC, "hooks.py"), encoding="utf-8").read()
	khoi = hooks[hooks.index('\t"Item": {'):]
	dung("hook", "vagabond.ma_trung.kiem_mon" in khoi[:khoi.index('"Item Alternative"')])
	dung("dựng ô", 'ma_trung.TRUONG_MOI' in io.open(os.path.join(GOC, "truong_tu_them.py"), encoding="utf-8").read())
	con, tu_cap = [], []
	for thu, _x, tep in os.walk(GOC):
		if "khung" in thu:
			continue
		for t in tep:
			if t.endswith((".py", ".js")):
				chu = io.open(os.path.join(thu, t), encoding="utf-8").read()
				if "bo_qua_trung" in chu:
					con.append(t)
				if t.endswith(".py") and "max(name) from `tabItem` where" in chu:
					tu_cap.append(t)
	la("không còn đường bỏ qua", con, [])
	la("không còn chỗ tự đếm số mã hàng", tu_cap, [])
	o = mt.TRUONG_MOI["Item"][0]
	la("lựa chọn trên Desk đúng bằng trên màn", o["options"].split("\n"), [""] + [k for k, _m2 in mt.LY_DO])


@ca("v992 một nguồn tiền tố: ô Mã master trước, khai sai khuôn hoặc trống thì đọc mã đang dùng")
def _tien_to():
	with um.patch.object(dm, "_co_truong", lambda *a: True), \
		um.patch.object(frappe, "get_all", lambda *a, **k: [{"name": "NVLT00001"}, {"name": "NVLT00002"}, {"name": "KHAC00001"}]):
		for khai, mong in (("bawc", "BAWC"), ("ITEM_TYPE_OTHER", "NVLT"), ("", "NVLT"), (None, "NVLT")):
			with um.patch.object(frappe.db, "get_value", lambda *a, _k=khai, **k: _k, create=True):
				la("%s" % khai, dm.tien_to_nhom("Nhóm"), mong)


@ca("v992 màn Danh mục sản phẩm: xem trước báo cần lý do, máy chủ kiểm lại lý do và chặn trước khi cấp số")
def _man():
	def xem(ten, nhom=NL, loai="nvl", trung=()):
		with um.patch.object(dm, "_kiem_quyen", lambda: None), um.patch.object(dm, "tien_to_nhom", lambda n: "NVLT"), \
			um.patch.object(dm, "_so_ke_tiep", lambda t: 5), um.patch.object(dm, "_dvt_quen", lambda n: "Gram"), \
			um.patch.object(dm, "tim_trung", lambda **k: list(trung)), um.patch.object(frappe, "db", _Db(KHO)):
			return dm.xem_truoc(nhom=nhom, loai=loai, ten=ten)
	k = xem("Kem sữa béo, Hãng Z", trung=[{"ma": "NVLT00902", "ten": "K", "nhom": "N", "tat": 0, "muc": 1, "vi_sao": "gần giống"},
		{"ma": "NVLT00977", "ten": "Khác", "nhom": "N", "tat": 0, "muc": 1, "vi_sao": "gần giống"}])
	la("cần lý do, mã cùng loại đứng trước, không lặp", (k["can_ly_do"], k["chan"], [t["ma"] for t in k["trung"]]),
		(1, 0, ["NVLT00902", "NVLT00903", "NVLT00977"]))
	k = xem("Kem sữa béo, Hãng Y")
	la("trùng y hệt: chặn, không mời chọn lý do", (k["can_ly_do"], k["chan"]), (0, 1))
	la("tên ngắn không hỏi", [xem(t)[o] for t in ("", "Ke") for o in ("can_ly_do", "chan")], [0, 0, 0, 0])

	class Doc(types.SimpleNamespace):
		def set(self, o, v):
			setattr(self, o, v)

		def insert(self):
			self.name = self.item_code

	def tao(ten, ly_do=None):
		cap, docs = [], []

		def moi(dt):
			docs.append(Doc(flags=types.SimpleNamespace(), standard_rate=0))
			return docs[-1]
		db = _Db(KHO)
		db.exists, db.get_value, db.get_default, db.commit = (lambda *a, **k: True), (lambda *a, **k: 0), (lambda *a, **k: ""), (lambda: None)
		with um.patch.object(dm, "_kiem_quyen", lambda: None), um.patch.object(dm, "_duoc_tao", lambda: True), \
			um.patch.object(dm, "_ma_moi", lambda t: cap.append(t) or t + "00999"), um.patch.object(dm, "_co_truong", lambda *a: False), \
			um.patch.object(frappe, "db", db), um.patch.object(frappe, "new_doc", moi, create=True):
			try:
				dm.tao(nhom=NL, loai="nvl", ten=ten, tien_to="NVLT", dvt="Gram", ly_do=ly_do)
				return "", cap, getattr(docs[0], mt.O_LY_DO, None)
			except frappe.ValidationError as e:
				return str(e), cap, None
	cau, cap, _o = tao("Kem sữa béo, Hãng Z")
	dung("chưa có lý do: " + cau, "Đã có mã cùng loại" in cau and not cap)
	la("có lý do", tao("Kem sữa béo, Hãng Z", "Khác bảo quản"), ("", ["NVLT"], "Khác bảo quản"))
	dung("lý do lạ", "không có trong danh sách" in tao("Kem sữa béo, Hãng Z", "Khác hãng")[0])
	dung("trùng y hệt dù có lý do", "đúng tên này" in tao("Kem sữa béo, Hãng Y", "Khác bảo quản")[0])


@ca("v992 màn: chip lý do, đổi tên thì bỏ lý do cũ, thiếu lý do thì chưa gửi (chạy mã trình duyệt)")
def _trinh_duyet():
	r = subprocess.run(["node", os.path.join(GOC, "khung", "kiem_thu", "hanh_vi", "ma_trung_992.js")], capture_output=True, text=True, timeout=60)
	dung((r.stdout + r.stderr)[-900:], r.returncode == 0)
