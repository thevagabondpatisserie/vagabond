"""v1076 tốc độ đợt 3: ghi mốc chung không được xoá bộ nhớ đệm của cả site; tên người nhớ có hạn."""
import ast
import glob
import os
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, gia_lap, la

gia_lap()

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Chỗ còn dùng đường của Frappe (xoá cả bộ đệm). Chỉ cho việc gieo một lần sau cập nhật và việc người bấm rất hiếm.
# KHÔNG thêm việc chạy theo lịch hay thao tác hằng ngày vào đây: dùng ghi_moc.ghi.
CHO_PHEP = {
	"doi_soat_thu.py": 6, "hang_can.py": 1, "banh_web.py": 1, "goi_y_mua.py": 1, "noi_dung_web.py": 1,  # gieo một lần
	"meta_tru_the.py": 1,  # ngày bắt đầu đọc bù: chỉ ghi khi Cài đặt đổi, giá trị cũ thì Frappe bỏ qua
	"ban_hang.py": 1, "zalo_rieng.py": 1, "nguoi_giu.py": 1, "gia_von_tam.py": 1, "bo_ao.py": 1, "ma_ke_toan.py": 2,
}
CA_SITE = ("__global", "__default")


def _dem(ma):
	"""Số lời gọi ghi mốc theo đường xoá cả bộ đệm. set_default có parent riêng thì chỉ xoá phần của parent đó."""
	n = 0
	for x in ast.walk(ast.parse(ma)):
		if not (isinstance(x, ast.Call) and isinstance(x.func, ast.Attribute)):
			continue
		ten, cha = x.func.attr, next((k.value for k in x.keywords if k.arg == "parent"), None)
		if cha is None and len(x.args) > 2:
			cha = x.args[2]
		if ten in ("set_global", "set_global_default", "add_global_default"):
			n += 1
		elif ten in ("set_default", "add_default") and (cha is None or getattr(cha, "value", "") in CA_SITE):
			n += 1
	return n


@ca("v1076 không chỗ mới nào ghi mốc bằng đường xoá cả bộ nhớ đệm")
def _():
	la("phép đếm nhận đủ kiểu gọi", [_dem(x) for x in ("frappe.db.set_global('a', 1)", "frappe.defaults.set_global_default('a', 1)",
		"frappe.db.set_default('a', 1)", "frappe.db.set_default('a', 1, '__global')", "frappe.db.set_default('a', 1, parent=NOI)",
		"frappe.defaults.set_user_default('a', 1)")], [1, 1, 1, 1, 0, 0])
	co = {}
	for p in glob.glob(os.path.join(GOC, "**", "*.py"), recursive=True):
		tep = os.path.relpath(p, GOC).replace(os.sep, "/")
		if tep.startswith(("khung/", "patches/")):
			continue
		with open(p, encoding="utf-8") as f:
			n = _dem(f.read())
		if n:
			co[tep] = n
	la("đúng danh sách cho phép", co, CHO_PHEP)


class _Db:
	def __init__(self):
		self.dong, self.lenh, self.so = [], [], 0
		self.after_commit, self.after_rollback = types.SimpleNamespace(ds=[]), types.SimpleNamespace(ds=[])
		self.after_commit.add, self.after_rollback.add = self.after_commit.ds.append, self.after_rollback.ds.append

	def sql(self, q, ts):
		self.lenh.append(q.split()[0])
		if q.startswith("select"):
			return [(d["name"], d["defvalue"]) for d in self.dong if (d["defkey"], d["parent"]) == ts]
		if q.startswith("update"):
			for d in self.dong:
				if d["name"] == ts[2]:
					d["defvalue"], d["modified"] = ts[0], ts[1]
		if q.startswith("delete"):
			self.dong = [d for d in self.dong if (d["defkey"], d["parent"]) != ts]


@ca("v1076 ghi mốc: thêm mới, sửa tại chỗ, không đổi thì thôi, dòng trùng gom một; chỉ quên đúng bảng mốc, cả sau commit và khi quay lui")
def _():
	from vagabond import ghi_moc

	db, quen = _Db(), []

	def doc(d):
		def insert(ignore_permissions=False):
			db.so += 1
			db.dong.append(dict(d, name="D%d" % db.so))
		return types.SimpleNamespace(insert=insert)

	def cam(*a, **k):
		raise AssertionError("đã xoá bộ nhớ đệm của cả site")

	gia = types.SimpleNamespace(db=db, get_doc=doc, clear_cache=cam,
		client_cache=types.SimpleNamespace(delete_value=quen.append), utils=types.SimpleNamespace(now=lambda: "nay"))
	gt = lambda k, cha="__global": [d["defvalue"] for d in db.dong if (d["defkey"], d["parent"]) == (k, cha)]  # noqa: E731
	with um.patch.object(ghi_moc, "frappe", gia):
		ghi_moc.ghi("a", "1")
		la("thêm mới", (gt("a"), quen), (["1"], ["defaults::__global"]))
		ghi_moc.ghi("a", "2")
		la("sửa tại chỗ", (gt("a"), db.so, db.dong[0]["modified"]), (["2"], 1, "nay"))
		n = len(quen)
		ghi_moc.ghi("a", "2")
		la("không đổi thì không ghi, không quên", (db.lenh[-1], len(quen)), ("select", n))
		db.dong.append(dict(db.dong[0], name="D9"))
		ghi_moc.ghi("a", 0)
		la("hai dòng trùng gom một, số 0 giữ nguyên", gt("a"), ["0"])
		ghi_moc.ghi("a", "x", ghi_moc.MAC_DINH)
		la("bảng mặc định tách riêng", (gt("a"), gt("a", "__default"), quen[-1]), (["0"], ["x"], "defaults::__default"))
		for ds in (db.after_commit.ds, db.after_rollback.ds):
			del quen[:]
			for f in ds:
				f()
			la("quên lại đúng các bảng đã ghi", quen, ["defaults::__global"] * 3 + ["defaults::__default"])


@ca("v1076 tên người: nhớ trong 10 phút, đổi họ tên thì quá hạn là hiện tên mới, mục nhớ kiểu cũ không dùng")
def _():
	from vagabond import ten_nguoi as t

	kho, ho_ten, luc, hoi = {}, {"a@x.invalid": "Tên Cũ"}, [1000.0], []

	class Cache:
		def hget(self, k, m):
			return kho.get(m)

		def hset(self, k, m, v):
			kho[m] = v

	def get_value(dt, ma, o):
		hoi.append(ma)
		return ho_ten.get(ma)

	gia = types.SimpleNamespace(cache=lambda: Cache(), db=types.SimpleNamespace(get_value=get_value),
		get_all=lambda *a, **k: [{"name": m, "full_name": v} for m, v in ho_ten.items()])
	with um.patch.object(t, "frappe", gia), um.patch.object(t.time, "time", lambda: luc[0]):
		la("đọc hồ sơ", (t.ten("a@x.invalid"), len(hoi)), ("Tên Cũ", 1))
		ho_ten["a@x.invalid"] = "Tên Mới"
		luc[0] += 599
		la("còn hạn: dùng bản nhớ", (t.ten("a@x.invalid"), t.nhieu(["a@x.invalid"]), len(hoi)), ("Tên Cũ", {"a@x.invalid": "Tên Cũ"}, 1))
		luc[0] += 1
		la("hết hạn: danh sách hiện tên mới", t.nhieu(["a@x.invalid"]), {"a@x.invalid": "Tên Mới"})
		la("một người cũng vậy", t.ten("a@x.invalid"), "Tên Mới")
		kho["a@x.invalid"] = "Chuỗi kiểu cũ"
		la("mục kiểu cũ không dùng", t.ten("a@x.invalid"), "Tên Mới")
