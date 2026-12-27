"""v1112 Mọi chỗ gọi mo_dun.ten trong app phải trỏ tới tên có thật.

27/12/2026: nút Mã QR của đơn VGB gọi qr_chuyen_khoan.anh_tu_chuoi, hàm chưa từng có, nên bấm là báo lỗi. pyflakes không thấy
lỗi này, ca node giả câu trả lời của máy chủ nên cũng không thấy. Ca này đọc mã nguồn, không chạy, không cần Frappe."""

import ast
import os

from vagabond.khung.kiem_thu.nen import ca, dung, la

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HAM = (ast.FunctionDef, ast.AsyncFunctionDef)
# Chỗ có sẵn, đã tự canh bằng hasattr nên không văng lỗi: (tệp, tên). Không thêm dòng mới vào đây.
CO_SAN = {("thu_hop_dong.py", "vagabond.sepay.tim_theo_noi_dung")}


def _doc(goc):
	ra = {}
	for d, con, tep in os.walk(goc):
		con[:] = [c for c in con if c not in ("khung", "node_modules", "__pycache__", "public")]
		for f in tep:
			if f.endswith(".py"):
				p = os.path.join(d, f)
				ten = os.path.relpath(p, os.path.dirname(goc))[:-3].replace(os.sep, ".")
				with open(p, encoding="utf8") as x:
					ra[ten[:-9] if ten.endswith(".__init__") else ten] = (os.path.relpath(p, goc), x.read())
	return ra


def _con(nut):
	"""Nút bên trong một phạm vi, không đi vào thân hàm con."""
	cho = list(ast.iter_child_nodes(nut))
	while cho:
		n = cho.pop()
		yield n
		if not isinstance(n, HAM):
			cho.extend(ast.iter_child_nodes(n))


def soi(nguon):
	"""{mô đun: (tệp, mã)} -> [(tệp, dòng, tên không có thật)]. THUẦN."""
	cay = {m: ast.parse(ma) for m, (_t, ma) in nguon.items()}
	co, thieu = {}, []

	def ten_cua(m):
		if m not in co:
			r, sao = set(), []
			for n in ast.walk(cay[m]):
				if isinstance(n, HAM + (ast.ClassDef,)):
					r.add(n.name)
				elif isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
					r.add(n.id)
				elif isinstance(n, (ast.Import, ast.ImportFrom)):
					r.update((a.asname or a.name).split(".")[0] for a in n.names)
					sao += [n.module for a in n.names if a.name == "*"]
			co[m] = (r, sao)
		return co[m]

	def co_that(m, ten, da=()):
		if m not in cay or m in da or ten.startswith("__") or m + "." + ten in cay:
			return True
		r, sao = ten_cua(m)
		return ten in r or "__getattr__" in r or any(co_that(s, ten, da + (m,)) for s in sao)

	def di(tep, nut, bien):
		con = list(_con(nut))
		if isinstance(nut, HAM):
			a = nut.args
			che = {x.arg for x in a.args + a.kwonlyargs + a.posonlyargs + [y for y in (a.vararg, a.kwarg) if y]}
			che |= {n.id for n in con if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
			bien = {k: v for k, v in bien.items() if k not in che}
		else:
			bien = dict(bien)
		for n in con:
			if isinstance(n, ast.ImportFrom) and not n.level and n.module:
				for x in n.names:
					if n.module + "." + x.name in cay:
						bien[x.asname or x.name] = n.module + "." + x.name
					elif n.module in cay and x.name != "*" and not co_that(n.module, x.name):
						thieu.append((tep, n.lineno, n.module + "." + x.name))
		for n in con:
			if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id in bien and isinstance(n.ctx, ast.Load) \
					and not co_that(bien[n.value.id], n.attr):
				thieu.append((tep, n.lineno, bien[n.value.id] + "." + n.attr))
			elif isinstance(n, HAM):
				di(tep, n, bien)

	for m, (tep, _ma) in nguon.items():
		di(tep, cay[m], {})
	return sorted(thieu)


@ca("v1112 không chỗ nào trong app gọi hàm hay hằng không có thật ở mô đun khác (nút Mã QR đơn VGB 27/12/2026)")
def _ca_app():
	nguon = _doc(GOC)
	dung("đọc đủ app", len(nguon) > 300 and "vagabond.don_erp" in nguon)
	la("tên không có thật", [x for x in soi(nguon) if (x[0], x[2]) not in CO_SAN], [])


@ca("v1112 phép soi tên bắt đúng: gọi sai trong hàm, nhập sai tên; bỏ qua biến che tên mô đun, tên lấy bằng import *")
def _phep():
	b = "def co():\n\tpass\n\nHANG = 1\n"
	a = ("from vagabond import b, d\nfrom vagabond.b import khong_co\n\ndef f():\n\tfrom vagabond import b as x\n\tx.co()\n\treturn x.mat()\n\n"
		"def g(b):\n\treturn b.bat_ky\n\ndef h():\n\treturn b.HANG, d.co, b.lac\n")
	la("bảng", soi({"vagabond.a": ("a.py", a), "vagabond.b": ("b.py", b), "vagabond.d": ("d.py", "from vagabond.b import *\n")}),
		[("a.py", 2, "vagabond.b.khong_co"), ("a.py", 7, "vagabond.b.mat"), ("a.py", 13, "vagabond.b.lac")])
