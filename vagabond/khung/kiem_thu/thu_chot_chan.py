"""Chốt chặn tự động (cong_cu/chot_chan.py) và bố cục luật ba tầng (anh Việt chốt 22/11/2026).

Dữ liệu mẫu ở đây dựng lúc chạy bằng cách ghép chuỗi, để chính tệp này không
chứa dãy số hay token trông như thật (chốt chặn quét cả tệp kiểm).
"""
import io
import json
import os
import re
import sys
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, la

GOC = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, os.path.join(GOC, "cong_cu"))
import chot_chan as CC  # noqa: E402
import hook_truoc_commit as HK  # noqa: E402


@ca("chốt chặn C4: APPVER lùi hoặc đứng yên khi đổi mã app là lỗi; ca #592 và #594 cùng v675")
def _appver():
	la("đọc APPVER", CC.doc_appver("x\n\tvar APPVER = '683';\n"), 683)
	la("tăng là được", CC.kiem_appver(683, 684, True), [])
	dung("lùi là lỗi", CC.kiem_appver(683, 682, False) and "lùi" in CC.kiem_appver(683, 682, False)[0])
	# #592 merge trước với v675; #594 cũng đặt v675 và đổi mã app.
	loi = CC.kiem_appver(675, 675, True)
	dung("PR merge sau cùng số là lỗi: %s" % loi, len(loi) == 1 and "675" in loi[0])
	la("chỉ đổi tài liệu, ca kiểm, sổ tay thì không cần nâng", CC.kiem_appver(683, 683, False), [])
	la("phân loại tệp", [CC.la_ma_app(t) for t in ("vagabond/chi_phi_meta.py", "vagabond/public/js/bep/12-van-don.js",
		"vagabond/khung/kiem_thu/thu_x.py", "vagabond/so_tay/ke-toan.md", "AGENTS.md", "docs/a.md", "vagabond/AGENTS.md")],
		[True, True, False, False, False, False, False])


@ca("chốt chặn C6: patches.txt giữ mọi dòng của nhánh nền, có đúng một dòng cho số mới, không trùng")
def _patches():
	d = CC.DONG_PATCH
	nen = "a.b\n%s #v682\n%s #v683\n" % (d, d)
	la("đủ dòng cũ, thêm dòng số mới", CC.kiem_patches(nen, nen + "%s #v684\n" % d, 683, 684), [])
	loi = CC.kiem_patches(nen, "a.b\n%s #v684\n" % d, 683, 684)
	dung("mất dòng của phiên khác là lỗi", any("mất dòng" in x and "#v683" in x for x in loi))
	loi = CC.kiem_patches(nen, nen, 683, 684)
	dung("nâng số mà thiếu dòng là lỗi", any("chưa có dòng" in x for x in loi))
	loi = CC.kiem_patches(nen, nen + "%s #v684\n%s #v684\n" % (d, d), 683, 684)
	dung("dòng trùng là lỗi", any("trùng" in x for x in loi))


DIFF = """diff --git a/docs/a.md b/docs/a.md
--- a/docs/a.md
+++ b/docs/a.md
@@ -3,0 +4,2 @@
+dòng một
+dòng hai
diff --git a/anh.png b/anh.png
Binary files differ
@@ -10 +12 @@
"""


@ca("chốt chặn: đọc đúng dòng thêm mới và số dòng từ git diff -U0")
def _dong_them():
	la("dòng thêm", CC.dong_them(DIFF), [("docs/a.md", 4, "dòng một"), ("docs/a.md", 5, "dòng hai")])
	# Git đặt tên có dấu trong dấu nháy và mã hoá bát phân khi core.quotePath bật (Codex #609).
	nhay = '+++ "b/docs/ghi-ch\\303\\272 \\"x\\".md"\n@@ -0,0 +1 @@\n+dòng có dấu\n'
	la("tên tệp trong dấu nháy", CC.dong_them(nhay), [('docs/ghi-chú "x".md', 1, "dòng có dấu")])
	la("tệp bị xoá thì không có dòng thêm", CC.dong_them("+++ /dev/null\n@@ -1 +0,0 @@\n"), [])


@ca("chốt chặn C7: em dash, en dash trên dòng thêm mới của tệp chữ")
def _gach():
	r = CC.tim_gach([("docs/a.md", 1, "a \u2014 b"), ("x.py", 2, "a \u2013 b"), ("anh.png", 3, "\u2014"), ("x.py", 4, "a - b")])
	la("bắt đúng hai dòng", [(t, s) for t, s, _ in r], [("docs/a.md", 1), ("x.py", 2)])


@ca("chốt chặn C9: token và khoá trên dòng thêm mới, mọi tệp")
def _bi_mat():
	gia = "gh" + "p_" + "A1b2C3d4" * 5
	meta = "EA" + "AB" + "x9Y8z7W6" * 6
	r = CC.tim_bi_mat([("vagabond/a.py", 1, "TOKEN = '%s'" % gia), ("docs/b.md", 2, "ma: %s" % meta),
		("vagabond/a.py", 3, "doc khoa tu Cai dat, khong ghi vao ma")])
	la("bắt token GitHub và mã Meta", [s for _, s, _ in r], [1, 2])


@ca("chốt chặn C8: dữ liệu thật trên dòng thêm mới của ca kiểm, tài liệu (ca #592); dữ liệu giả hay định danh công khai thì cho qua")
def _du_lieu():
	so_tk = "10" + "3350" + "7466"
	the = "4" + "5391488" + "03436467"
	dt = "0" + "916384572"
	email = "nguyenvan" + "a1987" + "@gmail.com"
	dong = [
		("vagabond/khung/kiem_thu/thu_x.py", 1, "'MBVCB.CT tu %s NGUYEN VAN A toi 00000001'" % so_tk),
		("vagabond/khung/kiem_thu/thu_x.py", 2, "'RetailVISA-%s'" % the),
		("docs/a.md", 3, "goi %s" % dt),
		("docs/a.md", 4, "lien he %s" % email),
		("vagabond/khung/kiem_thu/thu_x.py", 5, "'CT tu %s'  # du-lieu-gia" % so_tk),
		("vagabond/khung/kiem_thu/thu_x.py", 6, "'0909111222', '0912345678', 'The 000000001'"),
		("vagabond/khung/kiem_thu/thu_x.py", 7, "'MST: 0318561568', 'goi 0931 224 334', 'ketoan@thevagabondpatisserie.com'"),
		("vagabond/chi_phi_meta.py", 8, "'CT tu %s'" % so_tk),
	]
	r = CC.tim_du_lieu_that(dong)
	la("bắt bốn dòng thật, bỏ qua dòng ghi giả, số giả, định danh công khai, tệp ngoài vùng", [s for _, s, _ in r], [1, 2, 3, 4])
	dung("câu báo chỉ cách sửa", all("du-lieu-gia" in c for _, _, c in r))
	la("số giả", [CC.la_so_gia(x) for x in ("0909111222", "0912345678", "0903000111", "000000001", "0909121912", so_tk, dt)],
		[True, True, True, True, True, False, False])
	la("hotline viết kiểu +84 vẫn là định danh công khai", CC.la_so_gia("+84" + "931224334"), True)
	la("Luhn", (CC.luhn(the), CC.luhn("4" + "5391488" + "03436468")), (True, False))
	# Số giả hay định danh công khai đứng trước không được che số thật cùng loại phía sau (Codex #609).
	sau = [
		("docs/a.md", 1, "'0909111222, ' + '%s'" % dt),
		("docs/a.md", 2, "'MST 0318561568, MST %s'" % ("03" + "17294856")),
		("docs/a.md", 3, "'CT tu 00000001 toi %s'" % so_tk),
		("docs/a.md", 4, "'STK %s, STK %s'" % ("1234567890", so_tk)),
	]
	la("mọi số trên một dòng đều được xét", [s for _, s, _ in CC.tim_du_lieu_that(sau)], [1, 2, 3, 4])


@ca("chốt chặn C11 (#951, anh nhắc 24/09 và 22/12/2026): màn mới chưa khai đã so với màn nào, anh Việt chọn ngày nào thì đỏ")
def _man_moi():
	nen = {"scrTaoDon", "scrDon"}
	T = CC.VUNG_MAN + "99-x.js"

	def kiem(js):
		loi, khai = CC.kiem_man_moi(nen, {T: js})
		return [s for _, s, _ in loi], len(khai)
	la("đúng ca #951: thêm màn mà không nói gì", kiem("  function scrTaoDonNgoai() {\n  }\n"), ([1], 0))
	la("đủ các cách viết hàm màn", kiem("async function scrA() {}\nwindow.scrB = function () {}\nconst scrC = () => 1\n"
		"const scrD = x => frame(x);\nlet scrE = async y => y;\nscrF = boc(taoDon);\n"), ([1, 2, 3, 4, 5, 6], 0))
	la("gọi, so sánh, chú thích thì không phải định nghĩa", kiem("go(scrA);\nif (x === scrB) y();\nscrC == 1;\n// function scrD() {}\n/* scrE = 1 */\n"), ([], 0))
	la("mã cũ trong chú thích nhiều dòng không phải màn", kiem("/* Ví dụ:\nfunction scrA() {}\n*/\nfunction scrB() {}\n"), ([4], 0))
	la("dấu mở chú thích nằm trong chuỗi hay regex thì không nuốt màn phía sau",
		kiem("var a = '/*';\nx.replace(/[`'\"/*]/g, '');\nvar b = c / 2;\nfunction scrA() {}\n"), ([4], 0))
	la("regex đứng sau chú thích, sau return hay typeof, mở đầu ${...}", [kiem(x + "\nfunction scrA() {}\n/* hết */\n") for x in
		("const re = /* ghi chú */ /[/*]/;", "x = // ghi chú\n /[/*]/;", "return /[/*]/;", "typeof /[/*]/;",
		"typeof/**/typeof /[/*]/;", "typeof typeof /[/*]/;", "`x${/[/*]/}`;", "`x${1}y${/[/*]/}`;")], [([2], 0), ([3], 0)] + [([2], 0)] * 6)
	la("sửa màn đang có thì không hỏi", kiem("function scrDon() {}\nfunction taoDon() {}\n"), ([], 0))
	du = "/* Màn mới: đã so với scrTaoDon, anh Việt chọn 22/12/2026 */\n"
	la("khai đủ thì qua, và liệt kê cho người rà", kiem(du + "function scrMoi() {}\n"), ([], 1))
	la("chú thích xuống dòng vẫn đọc được", kiem("/* Màn mới: đã so với scrTaoDon, anh Việt\n * chọn 22/12/2026. */\nfunction scrMoi() {}\n"), ([], 1))
	la("so với màn không có thật", kiem(du.replace("scrTaoDon", "scrBia") + "function scrMoi() {}\n"), ([2], 0))
	la("ngày không có thật", kiem(du.replace("22/12", "32/12") + "function scrMoi() {}\n"), ([2], 0))
	la("thiếu ngày anh chọn", kiem("/* Màn mới: đã so với scrTaoDon */\nfunction scrMoi() {}\n"), ([2], 0))
	la("không mượn lời khai của màn phía trên", kiem(du + "function scrMoi() {}\nfunction scrHai() {}\n"), ([3], 1))
	la("không mượn qua thân hàm", kiem(du + "function scrMoi() {\n  x();\n}\nfunction scrHai() {}\n"), ([5], 1))
	la("không mượn qua hàm thường", kiem(du + "function tinhGi() {\n}\nfunction scrHai() {}\n"), ([4], 0))
	con = "/* Màn con của scrMoi: xem một phiếu */\nfunction scrXem() {}\n"
	la("màn con của màn mới đã khai", kiem(du + "function scrMoi() {}\n" + con), ([], 2))
	la("màn con của màn không có", kiem(con)[0], [0])
	la("hai màn khai con của nhau là né", kiem("/* Màn con của scrB: a */\nfunction scrA() {}\n/* Màn con của scrA: b */\nfunction scrB() {}\n")[0], [0, 0])
	la("tự nhận là con của chính mình", kiem("/* Màn con của scrA: a */\nfunction scrA() {}\n")[0], [0])
	W = CC.VUNG_TRANG
	# Codex #1010: màn có ô riêng trên trang chủ thì không được khai là màn con để khỏi hỏi anh.
	tep = {T: "/* Màn con của scrDon: xem một phiếu */\nfunction scrMoi() {}\n"}
	nha = "  if (k === 'MOI') return go(scrMoi);\n"
	la("màn có ô phân hệ mà khai màn con", [s for _, s, _ in CC.kiem_man_moi(nen, tep, CC.man_o_phan_he(nha))[0]], [2])
	la("tin Zalo mở thẳng phiếu thì vẫn là màn con", CC.kiem_man_moi(nen, tep, CC.man_o_phan_he("if (l === 'moi') return go(scrMoi);"))[0], [])
	la("ô phân hệ đã bỏ vào chú thích thì không tính", CC.man_o_phan_he("/*\n" + nha + "*/\n// " + nha), set())
	la("trang www mới", [len(x) for x in CC.kiem_trang_moi({W + "a.html"}, {W + "a.html": "x", W + "b.html": "<p>x</p>",
		W + "c.html": "<!-- Màn mới: đã so với a.html, anh Việt chọn 22/12/2026 -->",
		W + "d.html": "<!-- Màn mới: đã so với khong-co.html, anh Việt chọn 22/12/2026 -->"})], [2, 1])


@ca("chốt chặn C12, C13 (anh nhắc 09/12, 14/11, 21/12, 23/12/2026): chữ hiện ra có 'anh chị', 'shipper', hay mời nhắn Zalo trong luồng đặt bánh")
def _chu_da_nhac():
	B = "vagabond/public/web_vue/banh/x.js"
	P = "vagabond/a.py"

	def bat(*dong):
		ra = []
		for i, (t, c) in enumerate(dong, 1):
			ra += [(i, x[:3]) for _, _, x in CC.tim_chu_da_nhac([(t, 1, c)], lambda _: c)]
		return ra
	la("anh chị trong câu báo, tin, sổ tay", bat((P, "frappe.throw(\"Không thấy phiếu. Nhờ anh chị mở lại.\")"), (P, "x = 'Dạ anh/chị ơi'"),
		("vagabond/so_tay/a.md", "Anh chị bấm nút Lưu."), ("vagabond/www/a.html", "<p>Mời Anh / Chị</p>")),
		[(1, "C12"), (2, "C12"), (3, "C12"), (4, "C12")])
	la("shipper", bat((P, "x = 'Chờ shipper tới lấy bánh'"), ("vagabond/so_tay/a.md", "Shipper bấm Nhận đơn")), [(1, "C12"), (2, "C12")])
	la("mã, chú thích, ô máy điền, tên chức vụ thì cho qua", bat((P, "# nhờ anh chị xem"), (P, "d.get('shipper')"), (P, "x = 'Dạ tiệm gửi [anh/chị] mã'"),
		(P, "return 'anh/chị'"), (P, "k = 'Shipper nội bộ'"), ("vagabond/so_tay/a.md", "Chọn gói Shipper"), ("vagabond/so_tay/a.md", "Từ khoá: shipper"),
		("vagabond/so_tay/_phien-ban.md", "shipper"), ("docs/a.md", "anh chị"), ("vagabond/khung/a.py", "x = 'nhờ anh chị'"),
		(P, "x = 'anh chị em một nhà, đã chọn'  # chu-da-duyet 24/12/2026"), (P, "x = 'không viết anh chị'  # khong-hien-chu: lời dặn AI")), [])
	la("thiếu ngày duyệt thì không được miễn", bat((P, "x = 'Nhờ anh chị xem'  # chu-da-duyet")), [(1, "C12")])
	la("mời nhắn tin trong luồng đặt bánh", bat((B, "t('k', 'Cần thêm, nhắn Zalo cho chúng tôi')"), (B, "const chuGọi = 'https://zalo.me/x đây'"),
		("vagabond/public/web_vue/si/app.js", "t('k', 'Nhắn Zalo cho Sales')")), [(1, "C13"), (2, "C13")])
	# Codex #1010: nhãn và đường dẫn không có dấu tiếng Việt.
	J = "vagabond/public/js/bep/x.js"
	la("nhãn, đường dẫn chỉ có chữ không dấu", bat((J, "toast('Shipper');"), ("vagabond/x/doctype/y/y.json", '"label": "Shipper",'), (J, "h += '<b>Shipper</b>';"),
		(B, "h('a', {href: 'https://zalo.me/example'}, 'Zalo')"), (B, "x = 'https://m.me/example'")),
		[(1, "C12"), (2, "C12"), (3, "C12"), (4, "C13"), (5, "C13")])
	la("tên vai, tên trường, câu SQL trong mã thì không phải nhãn", bat((P, "return 'Shipper' in vai"), (P, "x = 'select shipper from t'"), (J, "o.shipper = d['shipper'];")), [])

	def ca_tep(tep, chu):
		return [(s, c[:3]) for _, s, c in CC.tim_chu_da_nhac([(tep, i, c) for i, c in enumerate(chu.splitlines(), 1)], lambda _: chu)]
	la("chú thích cuối dòng và nhiều dòng", ca_tep(J, "x(); // 'anh chị' là chữ cũ cần tránh\n/* a\n 'nhờ anh chị xem'\n*/\ny('Nhờ anh chị xem');\n"), [(5, "C12")])
	la("chuỗi trải nhiều dòng", ca_tep(B, "const x = `<p>\n Cần thêm thì nhắn Zalo\n <!-- anh chị -->\n</p>`;\n"), [(2, "C13")])
	la("chuỗi backtick lồng trong ${...}", ca_tep(B, "const h = `<div>${ok ? `Bấm đây` : `Nhắn Zalo`}</div>`;\n"), [(1, "C13")])
	la("lồng ba tầng, có ngoặc nhọn, xuống dòng; đọc đúng số dòng và phần sau", ca_tep(B, "const h = `<b>${ds.map(x => {\n  return `<i>${x ? `Nhắn\\` Zalo` : 'Nhờ anh chị'}</i>`;\n"
		"})}\n Chờ shipper</b>`;\n// 'Nhắn Zalo'\ny('Nhắn Zalo');\n"), [(2, "C12"), (4, "C12"), (6, "C13")])
	cu = "\n// 'nhờ anh chị'\n"  # đọc lệch backtick thì chú thích này bị coi là chữ hiện ra
	la("chữ sau ${...}, backtick có dấu thoát, ngoặc nhọn trong ${...}", [ca_tep(J, x + cu) for x in ("x = `<b>${a} Nhờ anh chị</b>`;", "x = `a \\` Nhờ anh chị`;",
		"x = `<b>${f({a: 1}, /* 'anh chị' */ 2)}</b>`;")], [[(1, "C12")], [(1, "C12")], []])
	la("backtick trong regex, dấu chia, regex mở đầu ${...}", [ca_tep(J, x + cu) for x in ("x.replace(/`/g, '');", "a = b / 2;", "a = `x${/'/}`;", "a = `x${1}y${/'/}`;")], [[]] * 4)
	la("dấu chia rồi chú thích trên cùng dòng", [ca_tep(J, "a = %s / 2; // 'nhờ anh chị'\n" % x) for x in ("b", "'6'", "`6`", "f(1)", "`${n}`", "`a${n}b${`c`}`", "d[0]", "(1)")], [[]] * 8)
	la("mã trong ${...} không phải chữ hiện ra", ca_tep(J, "x = `<b>Giao: ${d.shipper /* 'anh chị' */}</b>`;\n"), [])
	la("đường dẫn có // trong chuỗi không nuốt phần sau", ca_tep(J, "x('https://a.vn/b', 'Nhờ anh chị xem');\n"), [(1, "C12")])
	la("HTML: bỏ chú thích, mã, tên lớp; giữ chữ và chuỗi trong script", ca_tep("vagabond/www/web_moi/banh.html",
		"<!-- Không mời khách\n nhắn Zalo. -->\n<script>\nconst shipper = danhSach;\nbao('Chờ shipper tới');\n</script>\n<p class=\"shipper\">{{ shipper }}</p>\n<p>Nhắn Zalo</p>\n"),
		[(5, "C12"), (8, "C13")])
	than = 'def f():\n\t"""Đầu\n\tthì thành "Anh Chị Bình"\n\t"""\n\treturn "Nhờ anh chị xem"\n'
	dong = [(P, i, c) for i, c in enumerate(than.splitlines(), 1)]
	la("docstring không phải chữ hiện ra", [s for _, s, _ in CC.tim_chu_da_nhac(dong, lambda t: than)], [5])
	la("tệp Python hỏng thì vẫn xét", [s for _, s, _ in CC.tim_chu_da_nhac(dong, lambda t: than.replace("def f()", "def ("))], [3, 5])


@ca("chốt chặn C11 tới C13 chạy thật trên git: trước CHAN_TU_NHAC chỉ cảnh báo, từ ngày đó là lỗi")
def _nhac_that():
	import datetime
	import shutil
	import tempfile
	if not shutil.which("git"):
		return
	that, tam, cu = datetime.date, tempfile.mkdtemp(), os.getcwd()

	def ghi(tep, chu):
		p = os.path.join(tam, *tep.split("/"))
		os.makedirs(os.path.dirname(p), exist_ok=True)
		io.open(p, "w", encoding="utf-8").write(chu)
	try:
		_git_tam(tam, "init", "-q")
		ghi(CC.TEP_APPVER, "var APPVER = '700';\n")
		ghi(CC.VUNG_MAN + "10-a.js", "function scrDon() {}\n")
		ghi(CC.VUNG_TRANG + "a.html", "<p>x</p>\n")
		_git_tam(tam, "add", "-A")
		_git_tam(tam, "commit", "-q", "-m", "nen")
		nen = _git_tam(tam, "rev-parse", "HEAD").strip()
		# Chuyển scrDon sang tệp khác không phải màn mới; scrMoi thì phải.
		ghi(CC.VUNG_MAN + "10-a.js", "var x = 'Nhờ anh chị xem';\n")
		ghi(CC.VUNG_MAN + "11-b.js", "function scrDon() {}\nfunction scrMoi() {}\n")
		# scrO khai màn con nhưng có ô trên trang chủ: phải đỏ khi chạy thật.
		ghi(CC.VUNG_MAN + "12-c.js", "/* Màn con của scrDon: xem một phiếu */\nfunction scrO() {}\n")
		ghi(CC.TEP_O_PHAN_HE, "  if (k === 'O') return go(scrO);\n")
		ghi(CC.VUNG_TRANG + "b.html", "<p>x</p>\n")
		_git_tam(tam, "add", "-A")
		os.chdir(tam)

		def chay(ngay):
			with um.patch.object(CC.datetime, "date", um.Mock(today=lambda: that(*ngay))):
				loi, canh = CC.chay(nen, muc=True)
			return sorted(c[:3] for _, _, c in loi if c[:3] in ("C11", "C12", "C13")), len([c for c in canh if " C1" in c])
		la("mốc", CC.CHAN_TU_NHAC, "2026-12-28")
		la("trước ngày chặn", chay((2026, 12, 27)), ([], 4))
		la("từ ngày chặn", chay((2026, 12, 28)), (["C11", "C11", "C11", "C12"], 0))
	finally:
		os.chdir(cu)
		shutil.rmtree(tam, ignore_errors=True)


@ca("chốt chặn C14: luật mới phải ghi đã tìm chỗ cũ và ca nào giữ; luật nhắc lại phải có ca thật; mục cũ không bị hỏi lại")
def _luat_moi():
	def soi(than, them=None, dau="## Luật giả (anh Việt 08/01/2027)"):
		chu = "# Sổ\n\n## Mục cũ\n- không có gì\n\n" + dau + "\n" + than + "\n\n## Mục sau\n- Chỗ cũ: của mục sau\n- Máy giữ: thu_cua_muc_sau"
		dong = chu.split("\n")
		them = [(CC.TEP_LUAT, i, d) for i, d in enumerate(dong, 1) if (d in them if them is not None else 6 <= i <= 6 + than.count("\n") + 1)]
		return [(s, "Chỗ cũ" in c, "nhắc lại" in c) for _t, s, c in CC.kiem_luat_moi(them, chu)]
	la("thiếu cả hai, không mượn dòng của mục sau", soi("- Nguyên văn"), [(6, True, False), (6, False, False)])
	la("đủ", soi("- Chỗ cũ: đã tìm a.py, không còn\n- Máy giữ: `thu_luat_gia_1`"), [])
	la("kiểu Ca chốt đang dùng vẫn nhận", soi("- Chỗ cũ: không có\n- Một nguồn x. Ca chốt `thu_luat_gia_1` (khung)."), [])
	la("chưa viết được ca thì nói lý do", [len(soi("- Chỗ cũ: không có\n- Máy giữ: " + x)) for x in ("chưa, vì là luật giọng văn", "chưa", "chưa, vì ", "sẽ làm")], [0, 1, 1, 1])
	la("dòng để trống không tính", soi("- Chỗ cũ:\n- Máy giữ: thu_a"), [(6, True, False)])
	lai = "- Anh Việt nhắc lại 09/01/2027"
	la("nhắc lại thì lý do không đủ", soi("- Chỗ cũ: không có\n- Máy giữ: chưa, vì khó\n" + lai, [lai]), [(6, False, True)])
	la("nhắc lại đã có ca", soi("- Ca chốt: `thu_a_1`\n" + lai, [lai]), [])
	lai_dau = "## Luật giả (anh Việt 08/01/2027, nhắc lại 09/01/2027)"
	la("chữ nhắc lại nằm ngay tiêu đề (Codex #1519)", [soi("- Chỗ cũ: không có\n- Máy giữ: " + x, dau=lai_dau) for x in ("chưa, vì khó", "thu_a_1")], [[(6, False, True)], []])
	la("ca viết bằng js vẫn là ca (Codex #1519)", soi("- Chỗ cũ: không có\n- Ca chốt `pos_gia_1.js`"), [])
	chu = "## Luật (anh Việt)\n- Chỗ cũ: không có\n- Máy giữ: thu_khong_co"
	la("tên ca bịa thì không tính, ca thật thì được", [len(CC.kiem_luat_moi([(CC.TEP_LUAT, 1, "## Luật")], chu, {t})) for t in ("thu_khac", "thu_khong_co")], [1, 0])
	dung("đọc được tên ca thật của repo", {"thu_chot_chan", "pos_o_anh_1296"} <= CC._ten_ca())
	la("sửa chữ trong mục cũ thì thôi", soi("- Nguyên văn", ["- Nguyên văn"]), [])
	la("tệp khác thì thôi", CC.kiem_luat_moi([("docs/khac.md", 1, "## Luật")], "## Luật"), [])


@ca("chốt chặn C10: chỉ cảnh báo khi PR xoá nhiều dòng một tệp")
def _xoa():
	r = CC.xoa_nhieu("3\t120\tAGENTS.md\n10\t5\tx.py\n-\t-\tanh.png\n")
	la("một cảnh báo", len(r), 1)
	dung("nêu tên tệp", "AGENTS.md" in r[0])


@ca("chốt chặn: cảnh báo 3 ngày đầu, từ CHAN_TU mới chặn (anh Việt chốt 22/11/2026)")
def _che_do():
	la("mốc", CC.CHAN_TU, "2026-11-26")
	la("trước, đúng ngày, sau", [CC.dang_chan(x) for x in ("2026-11-25", "2026-11-26", "2026-12-01")], [False, True, True])


@ca("hook trước commit: chỉ xét git commit, git push; chặn mã 2 khi đã tới ngày chặn; hook hỏng thì không làm kẹt phiên")
def _hook():
	import datetime
	that = datetime.date

	def chay(lenh, loi, ngay, hong=False):
		def gia_chay(base=None, cay=False, muc=False):
			if hong:
				raise RuntimeError("git hỏng")
			return loi, []
		with um.patch.object(sys, "stdin", io.StringIO(json.dumps({"tool_input": {"command": lenh}}))), \
				um.patch.object(CC, "chay", gia_chay), um.patch.object(sys, "stderr", io.StringIO()), \
				um.patch.object(HK.datetime, "date", um.Mock(today=lambda: that(*ngay))):
			return HK.main()
	l1 = [("docs/a.md", 1, "C7 có em dash")]
	la("lệnh khác thì bỏ qua", chay("ls -la", l1, (2026, 12, 1)), 0)
	la("trước ngày chặn chỉ cảnh báo", chay("git commit -m x", l1, (2026, 11, 24)), 0)
	la("từ ngày chặn thì chặn", chay("git commit -m x", l1, (2026, 11, 26)), 2)
	la("git push cũng chặn", chay("git push origin HEAD:x", l1, (2026, 12, 1)), 2)
	la("không lỗi thì cho chạy", chay("git commit -m x", [], (2026, 12, 1)), 0)
	la("chốt chặn hỏng thì cho chạy", chay("git commit -m x", l1, (2026, 12, 1), hong=True), 0)


@ca("hook đọc đúng lệnh git commit: -a, --all, -i, đường dẫn, tham số có giá trị, heredoc, nhiều lệnh nối nhau")
def _doc_commit():
	def dc(lenh):
		r = HK.doc_commit(lenh, cwd="/kho")
		return {k: r[k] for k in ("all", "include", "duong_dan")} if isinstance(r, dict) else r
	la("không có commit", dc("git push origin HEAD:x"), None)
	la("commit thường", dc("git commit -m 'sua -- x'"), {"all": False, "include": False, "duong_dan": []})
	la("-am", dc("git commit -am x"), {"all": True, "include": False, "duong_dan": []})
	la("--amend không phải -a", dc("git commit --amend -m x")["all"], False)
	la("-qF - heredoc, lệnh sau", dc("git add -A && git commit -q -F - <<'EOF'\nSua a\nEOF\ngit push origin HEAD:x"),
		{"all": False, "include": False, "duong_dan": []})
	la("đường dẫn sau --", dc("git commit -m 'a b' -- docs/a.md docs/b.md")["duong_dan"], ["docs/a.md", "docs/b.md"])
	la("đường dẫn không có --, lệnh sau xuống dòng", dc('git commit -m x docs/a.md\ngit push')["duong_dan"], ["docs/a.md"])
	la("-i, --author=, -mgiá trị dính", dc("git commit -i --author='A <a@vi.du>' -mabc docs/a.md"),
		{"all": False, "include": True, "duong_dan": ["docs/a.md"]})
	la("--message giá trị tách", dc("git commit --message x --all")["all"], True)
	la("hở dấu nháy", dc("git commit -m 'don"), "?")
	la("đường dẫn trong tệp thì xét chặt", dc("git commit -m x --pathspec-from-file=ds.txt"), "?")
	# Lệnh đứng trước commit trong cùng chuỗi (Codex #609 vòng 4).
	r = HK.doc_commit("cd /kho/con && git status && git add -A docs && git commit -m x", cwd="/kho")
	la("git add đứng trước, theo cd", (r["truoc"], r["chat"], r["cwd"]), ([("/kho/con", ["-A", "docs"])], False, "/kho/con"))
	r = HK.doc_commit("sed -i s/a/b/ docs/a.md && git commit -am x", cwd="/kho")
	la("lệnh lạ đứng trước thì xét chặt", r["chat"], True)
	r = HK.doc_commit("git add -p && git commit -m x", cwd="/kho")
	la("git add tương tác thì xét chặt", (r["truoc"], r["chat"]), ([], True))


def _git_tam(thu_muc, *a):
	import subprocess
	return subprocess.run(("git", "-C", thu_muc, "-c", "user.email=kiem@vi.du", "-c", "user.name=kiem",
		"-c", "commit.gpgsign=false") + a, capture_output=True, text=True, check=True).stdout


@ca("chốt chặn chạy thật trên git: tên tệp có dấu, bản đã stage khác bản làm việc, hook chặn đúng nội dung sắp commit (Codex #609)")
def _git_that():
	import datetime
	import shutil
	import tempfile
	if not shutil.which("git"):
		return
	that = datetime.date
	tam = tempfile.mkdtemp()
	cu = os.getcwd()
	token = "gh" + "p_" + "A1b2C3d4" * 5
	try:
		_git_tam(tam, "init", "-q")
		os.makedirs(os.path.join(tam, "docs"))
		io.open(os.path.join(tam, "docs", "a.md"), "w", encoding="utf-8").write("dòng cũ\n")
		tep_ver = os.path.join(tam, *CC.TEP_APPVER.split("/"))
		os.makedirs(os.path.dirname(tep_ver))
		io.open(tep_ver, "w", encoding="utf-8").write("var APPVER = '700';\n")
		_git_tam(tam, "add", "-A")
		_git_tam(tam, "commit", "-q", "-m", "nen")
		nen = _git_tam(tam, "rev-parse", "HEAD").strip()
		_git_tam(tam, "update-ref", "refs/remotes/origin/main", nen)
		os.chdir(tam)
		with um.patch.dict(os.environ, {"GITHUB_ACTIONS": ""}):
			# 1. Tên tệp có dấu.
			io.open(os.path.join(tam, "docs", "ghi-chú.md"), "w", encoding="utf-8").write("ma: %s\n" % token)
			_git_tam(tam, "add", "docs/ghi-chú.md")
			for kieu in ({"cay": True}, {"muc": True}):
				loi, _ = CC.chay(nen, **kieu)
				dung("tệp tên có dấu vẫn bị quét (%s): %s" % (kieu, loi), any(t == "docs/ghi-chú.md" and "C9" in c for t, _, c in loi))
			_git_tam(tam, "rm", "-q", "-f", "docs/ghi-chú.md")
			# 2. Stage token rồi khôi phục riêng bản làm việc.
			io.open(os.path.join(tam, "docs", "a.md"), "a", encoding="utf-8").write("ma: %s\n" % token)
			_git_tam(tam, "add", "docs/a.md")
			io.open(os.path.join(tam, "docs", "a.md"), "w", encoding="utf-8").write("dòng cũ\n")
			la("bản làm việc sạch", CC.chay(nen, cay=True)[0], [])
			loi, _ = CC.chay(nen, muc=True)
			dung("bản đã stage bị bắt: %s" % loi, any(t == "docs/a.md" and "C9" in c for t, _, c in loi))

			def hook(lenh):
				with um.patch.object(sys, "stdin", io.StringIO(json.dumps({"tool_input": {"command": lenh}}))), \
						um.patch.object(sys, "stderr", io.StringIO()), \
						um.patch.object(HK.datetime, "date", um.Mock(today=lambda: that(2026, 12, 1))):
					return HK.main()
			la("hook chặn commit nội dung đã stage", hook("git commit -m x"), 2)
			# 3. Đã commit token, rồi đưa index và bản làm việc về như nhánh nền:
			# git push vẫn phải bị chặn vì HEAD có token.
			_git_tam(tam, "commit", "-q", "-m", "co token")
			_git_tam(tam, "reset", "-q", nen, "--", "docs/a.md")
			la("index và bản làm việc sạch", (CC.chay(nen, muc=True)[0], CC.chay(nen, cay=True)[0]), ([], []))
			la("hook chặn push commit có token", hook("git push origin HEAD:x"), 2)
			# Codex #609 vòng 2: HEAD còn lỗi nhưng bản sắp commit đã sạch thì commit sửa lỗi phải đi được.
			la("commit sửa lỗi không bị chặn", hook("git commit -m sua"), 0)
			la("amend sửa lỗi không bị chặn", hook("git commit --amend -m sua"), 0)
			_git_tam(tam, "commit", "-q", "-m", "sua")
			la("đã sửa thì push đi được", hook("git push origin HEAD:x"), 0)
			# Token chỉ ở bản làm việc: commit thường không ghi nó, commit -a thì có.
			io.open(os.path.join(tam, "docs", "a.md"), "a", encoding="utf-8").write("ma: %s\n" % token)
			la("commit thường bỏ qua phần chưa stage", hook("git commit -m x"), 0)
			la("commit -a xét cả bản làm việc", hook("git commit -am x"), 2)
			la("commit --all xét cả bản làm việc", hook("git commit --all -m x"), 2)
			io.open(os.path.join(tam, "docs", "a.md"), "w", encoding="utf-8").write("dòng cũ\n")
			# Codex #609 vòng 3. A: commit có đường dẫn ghi bản làm việc của đường dẫn đó.
			io.open(os.path.join(tam, "docs", "a.md"), "a", encoding="utf-8").write("ma: %s\n" % token)
			la("commit -- đường dẫn xét bản làm việc của tệp đó", hook("git commit -m update -- docs/a.md"), 2)
			la("commit đường dẫn không có --", hook("git commit -m update docs/a.md"), 2)
			la("commit --only", hook("git commit --only -m update docs/a.md"), 2)
			io.open(os.path.join(tam, "docs", "b.md"), "w", encoding="utf-8").write("sạch\n")
			_git_tam(tam, "add", "docs/b.md")
			la("commit đường dẫn khác thì không ghi tệp có token", hook("git commit -m b -- docs/b.md"), 0)
			io.open(os.path.join(tam, "docs", "a.md"), "w", encoding="utf-8").write("dòng cũ\n")
			# B: đã stage token, bản làm việc đã sửa sạch: commit -a và commit đường dẫn ghi bản sạch.
			io.open(os.path.join(tam, "docs", "a.md"), "a", encoding="utf-8").write("ma: %s\n" % token)
			_git_tam(tam, "add", "docs/a.md")
			io.open(os.path.join(tam, "docs", "a.md"), "w", encoding="utf-8").write("dòng cũ\n")
			la("commit -am sửa lỗi không bị chặn", hook("git commit -am fix"), 0)
			la("commit đường dẫn sửa lỗi không bị chặn", hook("git commit -m fix -- docs/a.md"), 0)
			la("commit thường vẫn ghi index có token", hook("git commit -m x"), 2)
			la("commit --only tệp khác bỏ qua index có token", hook("git commit -m b -- docs/b.md"), 0)
			la("commit -i tệp khác vẫn ghi index có token", hook("git commit -i -m x -- docs/b.md"), 2)
			la("index thật không bị hook đổi", _git_tam(tam, "diff", "--cached", "--name-only").split(), ["docs/a.md", "docs/b.md"])
			_git_tam(tam, "reset", "-q")
			# Không đọc được lệnh: xét cả index lẫn bản làm việc.
			io.open(os.path.join(tam, "docs", "a.md"), "a", encoding="utf-8").write("ma: %s\n" % token)
			la("lệnh hở dấu nháy thì xét chặt", hook("git commit -m 'don"), 2)
			# Codex #609 vòng 4. git add đứng trước commit trong cùng lệnh.
			dung("bản làm việc đang có token", bool(CC.chay(nen, cay=True)[0]) and not CC.chay(nen, muc=True)[0])
			la("git add rồi commit, token chỉ ở bản làm việc", hook("git add docs/a.md && git commit -m update"), 2)
			la("cd rồi git add rồi commit", hook("cd %s && git add -A && git commit -m update" % tam), 2)
			la("index thật vẫn sạch", _git_tam(tam, "diff", "--cached", "--name-only"), "")
			la("lệnh lạ đứng trước thì xét chặt", hook("touch docs/c.md && git commit -m x"), 2)
			la("dựng index tạm hỏng thì xét chặt", hook("git add khong-co.md; git commit -m x"), 2)
			io.open(os.path.join(tam, "docs", "a.md"), "w", encoding="utf-8").write("dòng cũ\n")
			io.open(os.path.join(tam, "docs", "a.md"), "a", encoding="utf-8").write("ma: %s\n" % token)
			_git_tam(tam, "add", "docs/a.md")
			io.open(os.path.join(tam, "docs", "a.md"), "w", encoding="utf-8").write("dòng cũ\n")
			la("git add -A sửa lỗi đã stage thì cho qua", hook("git add -A && git commit -m fix"), 0)
			_git_tam(tam, "reset", "-q")
			# Tệp mới tên có dấu đã stage, commit theo đường dẫn.
			io.open(os.path.join(tam, "docs", "ghi-chú.md"), "w", encoding="utf-8").write("ma: %s\n" % token)
			_git_tam(tam, "add", "docs/ghi-chú.md")
			la("tệp mới tên có dấu, commit theo đường dẫn", hook("git commit -m update -- docs/ghi-chú.md"), 2)
			_git_tam(tam, "rm", "-q", "-f", "docs/ghi-chú.md")
			io.open(os.path.join(tam, "docs", "a.md"), "w", encoding="utf-8").write("dòng cũ\n")
			# 4. APPVER lùi chỉ ở bản đã stage: đọc đúng tệp trong index.
			io.open(tep_ver, "w", encoding="utf-8").write("var APPVER = '699';\n")
			_git_tam(tam, "add", CC.TEP_APPVER)
			io.open(tep_ver, "w", encoding="utf-8").write("var APPVER = '700';\n")
			dung("APPVER lùi trong bản đã stage bị bắt", any("C4" in c or "lùi" in c for _, _, c in CC.chay(nen, muc=True)[0]))
	finally:
		os.chdir(cu)
		shutil.rmtree(tam, ignore_errors=True)


@ca("chốt chặn trên CI, #637 01/12/2026: checkout nông mà đào một tầng không ra cha đầu thì lấy thẳng commit cha đầu ghi trong commit gộp")
def _cha_dau():
	ma1, ma2 = "a" * 40, "b" * 40
	la("đọc parent đầu", CC._cha_dau_tu_commit("tree " + "c" * 40 + "\nparent " + ma1 + "\nparent " + ma2 + "\nauthor x\n\nparent " + "d" * 40), ma1)
	la("commit gốc không có cha", CC._cha_dau_tu_commit("tree " + "c" * 40 + "\nauthor x\n\nparent " + ma1), "")
	goi = []
	co = [False, False, False]

	def chay(lenh, **k):
		goi.append(lenh[1:])
		if lenh[1] == "rev-parse":
			return um.Mock(returncode=0 if co.pop(0) else 1)
		return um.Mock(returncode=0, stderr="")

	def git(*a, **k):
		if a[0] == "cat-file":
			return "tree " + "c" * 40 + "\nparent " + ma1 + "\nparent " + ma2 + "\n"
		return ma1 + "\n"
	with um.patch.dict(os.environ, {"GITHUB_ACTIONS": "true"}), um.patch.object(CC.subprocess, "run", side_effect=chay), um.patch.object(CC, "_git", side_effect=git):
		la("trả đúng cha đầu", CC._tim_nen(None), ma1)
	dung("đã thử đào một tầng rồi lấy thẳng cha đầu", ("fetch", "-q", "--deepen=1", "origin") in goi and ("fetch", "-q", "--depth=1", "origin", ma1) in goi)
	la("không còn hỏi HEAD^1 sau khi lấy cha", co, [])


@ca("luật ba tầng: AGENTS.md gốc gọn, CLAUDE.md dẫn về nó, mọi đường dẫn trong luật gốc có thật")
def _luat():
	goc = io.open(os.path.join(GOC, "AGENTS.md"), encoding="utf-8").read()
	dung("AGENTS.md gốc dưới 160 dòng: %d" % goc.count("\n"), goc.count("\n") < 160)
	la("CLAUDE.md gốc chỉ dẫn về AGENTS.md", io.open(os.path.join(GOC, "CLAUDE.md"), encoding="utf-8").read().strip(), "@AGENTS.md")
	thieu = [p for p in re.findall(r"\]\(([^)#]+)\)", goc) if not p.startswith("http") and not os.path.exists(os.path.join(GOC, p))]
	la("đường dẫn chết trong luật gốc", thieu, [])
	for d in ("vagabond/public/js/bep", "vagabond/khung/kiem_thu", "vagabond/khung/kiem_that", "vagabond/public/web_vue",
			"vagabond/public/web_order", "vagabond/patches"):
		dung("%s có AGENTS.md và CLAUDE.md dẫn về nó" % d, os.path.exists(os.path.join(GOC, d, "AGENTS.md"))
			and io.open(os.path.join(GOC, d, "CLAUDE.md"), encoding="utf-8").read().strip() == "@AGENTS.md")
	dung("không đặt luật trong www (Frappe phát thành trang công khai)",
		not any(f.upper().startswith(("AGENTS", "CLAUDE")) for f in os.listdir(os.path.join(GOC, "vagabond", "www"))))
	for p in ("vgb-control-tower/README.md", "docs/van-hanh-agent/luat-cu.md", "docs/van-hanh-agent/so-mau-loi.md",
			"docs/van-hanh-agent/nghiem-thu-va-ra.md"):
		dung("có %s" % p, os.path.exists(os.path.join(GOC, p)))
	hook = json.load(io.open(os.path.join(GOC, ".claude", "settings.json"), encoding="utf-8"))
	dung("hook Claude Code gọi chốt chặn", "hook_truoc_commit.py" in json.dumps(hook))
