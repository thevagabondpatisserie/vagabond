"""Sổ mẫu lỗi chạy được (#1120): ca của các mẫu chưa có ca khung, và ca của chính bộ chọn mẫu. Dữ liệu giả."""

import copy
import importlib.util
import json
import os
import re

from vagabond import banh_web, so_don_thuan
from vagabond.khung.kiem_thu.nen import ca, dung, la

GOC = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))


def _ml():
	s = importlib.util.spec_from_file_location("mau_loi", os.path.join(GOC, "cong_cu", "mau_loi.py"))
	m = importlib.util.module_from_spec(s)
	s.loader.exec_module(m)
	return m


@ca("ML-001 chữ nhiều dòng giữ chỗ xuống dòng từ hàm lưu")
def _giu_dong():
	la("từng dòng", banh_web.giu_dong("Hộp quà  Tết\r\n6 bánh\n\n\n\nGiao tận nơi "), "Hộp quà Tết\n6 bánh\n\nGiao tận nơi")
	la("rỗng", [banh_web.giu_dong(x) for x in (None, "", " \n ")], ["", "", ""])


@ca("ML-003 đơn chưa trả ở Chờ trả tiền, trả rồi mới Cần phân công, hẹn tự lấy cũng vậy")
def _chua_tra():
	n = lambda tt, **k: so_don_thuan.nhom_viec(dict({"tt": tt, "nguon": "web", "vdo": {"trang_thai": "Chờ giao"}}, **k))
	la("giao tận nơi", [n(x) for x in ("cho_tt", "cho_giao")], ["tra", "gan"])
	o = lambda tt: so_don_thuan.cac_o({"nhom": n(tt), "tt": tt, "nguon": "web", "vdo": {"trang_thai": "Chờ giao"}})
	la("chưa trả thì đếm ở cả hai ô, trả rồi chỉ còn Cần phân công", [sorted(o(x)) for x in ("cho_tt", "cho_giao")], [["gan", "tra"], ["gan"]])
	la("hẹn tự lấy", [n(x, tu_lay=1) for x in ("cho_tt", "cho_giao")], ["tra", "gan"])


@ca("#1120 sổ mẫu lỗi đúng khuôn; sai khuôn, trùng mã, ca bị gỡ thì báo hỏng; mã đổi thì chỉ nhắc")
def _khuon():
	m = _ml()
	doc = m.doc_tep(GOC)
	so, loai = json.loads(doc(m.SO)), m.doc_loai(doc(m.SO_LOAI))
	la("sổ thật", m.kiem_so(so, loai, doc)[0], [])
	dung("mục H8 đọc được", {1, 10, 16} <= loai)

	def hong(sua):
		x = copy.deepcopy(so)
		sua(x)
		return len(m.kiem_so(x, loai, doc)[0])
	la("sai khuôn", [
		hong(lambda x: x[0].pop("sai")), hong(lambda x: x[0].update(la=1)), hong(lambda x: x[1].update(ma=x[0]["ma"])),
		hong(lambda x: x[0].update(loai=99)), hong(lambda x: x[0]["ap_dung"].update(chu=["("])),
		hong(lambda x: x[0].update(chung_cu=["https://vi-du.test/1"])), hong(lambda x: x[0]["ca"][0].update(ten="ca đã gỡ")),
		hong(lambda x: x[0]["ca"][1].update(tep=m.CA_THAT + "thu_khong_co.py")), hong(lambda x: x[0]["ca"].pop(0)),
	], [1] * 9)
	x = copy.deepcopy(so)
	x[0]["dua_loi_lai"]["tu"] = "không còn đoạn này"
	loi, nhac = m.kiem_so(x, loai, doc)
	la("mã đổi thì nhắc, không chặn", (loi, len(nhac)), ([], 1))


@ca("#1120 chọn mẫu theo tệp và theo chữ trong mã app; tài liệu không kéo mẫu; sửa bộ kiểm thì thử mọi mẫu")
def _chon():
	m = _ml()
	so = json.loads(m.doc_tep(GOC)(m.SO))
	c = lambda doi: [x["ma"] for x in m.chon(so, doi)]
	la("theo tệp", c({"vagabond/so_don.py": ""}), ["ML-002", "ML-003"])
	la("theo chữ ở tệp khác", c({"vagabond/man_gia.py": "\tx = banh_web.giu_dong(y)\n"}), ["ML-001"])
	la("chữ trong tài liệu thì thôi", c({"docs/x.md": "giu_dong(", "vagabond/khung/kiem_thu/thu_gia.py": "giu_dong("}), [])
	la("sửa chính ca của mẫu", c({"vagabond/khung/kiem_that/thu_banh_web_644.py": ""}), ["ML-001"])
	la("hỏi trước theo thư mục", c(m.tep_pham_vi(so, ["vagabond"])), [x["ma"] for x in so])
	la("sửa bộ kiểm", c({m.SO: ""}), [x["ma"] for x in so])
	la("đọc diff", m.tach_diff("diff --git a/a.py b/a.py\n--- a/a.py\n+++ b/a.py\n@@ -1 +1 @@\n-cũ\n+++mới\ndiff --git a/b b/b\ndeleted"),
		{"a.py": "cũ\n++mới\n", "b": ""})


@ca("#1519 mẫu giữ luật anh chốt phủ mọi tệp đang làm việc đó: tệp nào đọc nguồn luật, hay được ca quét chữ, thì sửa là được nhắc")
def _phu():
	from vagabond.khung.kiem_thu import thu_chu_the_vagabond_1283 as C
	m = _ml()
	doc = m.doc_tep(GOC)
	so = json.loads(doc(m.SO))
	sot = lambda ma, tep: [t for t in tep if ma not in [x["ma"] for x in m.chon(so, {t: ""})]]
	la("ML-008 theo đúng danh sách quét của ca", sot("ML-008", list(C._tep_khach()) + list(C.TEP_LAN) + ["vagabond/public/web_order/chu-mac-dinh.json", "vagabond/noi_dung_web.py"]), [])
	ma_app = []
	for g, d, ten in os.walk(os.path.join(GOC, "vagabond")):
		d[:] = [x for x in d if x not in ("khung", "patches", "node_modules", "__pycache__")]
		ma_app += [os.path.relpath(os.path.join(g, t), GOC) for t in ten if t.endswith((".py", ".js")) and t != "app_bep.js"]
	for ma, nguon in (("ML-004", r"xuat_khong_chan"), ("ML-005", r"[\".]cho_chot\b"), ("ML-006", r"can_ba_lan"), ("ML-007", r"ben_cho")):
		co = [t for t in ma_app if re.search(nguon, doc(t) or "")]
		dung(ma + " có nguồn để so", len(co) > 1)
		la(ma + " không sót tệp nào đọc nguồn luật", sot(ma, co), [])


@ca("#1120 đưa lỗi trở lại: ca giữ được lỗi thì đạt; ca không bắt, mã vỡ, hay ca đang đỏ sẵn đều không tính là đạt")
def _thu_do():
	import tempfile
	m = _ml()
	with tempfile.TemporaryDirectory() as goc:
		th = os.path.join(goc, "vagabond", "khung", "kiem_thu")
		os.makedirs(th)
		for p in ("vagabond", "vagabond/khung", "vagabond/khung/kiem_thu"):
			open(os.path.join(goc, p, "__init__.py"), "w").close()
		with open(os.path.join(th, "nen.py"), "w", encoding="utf-8") as f:
			f.write(m.doc_tep(GOC)(m.CA_KHUNG + "nen.py") + "\n\ndef gia_lap():\n\tpass\n")
		ma = os.path.join(goc, "vagabond", "mo_dun_gia.py")
		with open(ma, "w", encoding="utf-8") as f:
			f.write("def cong(a, b):\n\treturn a + b\n")

		def thu(thanh, mong=3):
			with open(os.path.join(th, "thu_gia.py"), "w", encoding="utf-8") as f:
				f.write("from vagabond import mo_dun_gia\nfrom vagabond.khung.kiem_thu.nen import ca, la\n@ca('cộng')\ndef _c():\n\tla('x', mo_dun_gia.cong(1, 2), %r)\n" % mong)
			return m.thu_do(goc, {"ca": [{"tep": m.CA_KHUNG + "thu_gia.py", "ten": "cộng"}],
				"dua_loi_lai": {"tep": "vagabond/mo_dun_gia.py", "tu": "a + b", "thanh": thanh}})[0]
		la("bắt đúng, không bắt, mã vỡ lúc chạy, sai cú pháp, đỏ sẵn",
			[thu("a - b"), thu("b + a"), thu("a + khong_co"), thu("a +"), thu("a - b", mong=4)], [True, False, False, False, False])
		with open(ma, encoding="utf-8") as f:
			la("bản gốc giữ nguyên", f.read(), "def cong(a, b):\n\treturn a + b\n")
