"""v977 Đối chiếu công nợ với nhà cung cấp: màn Thu mua và trang supplier.thevagabondpatisserie.com.

Anh Việt 22/12/2026: thay thư tay đề nghị đối chiếu công nợ cuối năm. Toàn dữ liệu giả.
Số khớp sổ cái thật, khoá, quyền chạy ở bench (kiem_that/thu_doi_chieu_ncc_977.py).
"""
import ast
import datetime as dt
import hashlib
import io
import json
import os
import re
import subprocess
import zipfile

from vagabond import doi_chieu_ncc_thuan as t
from vagabond import ten_mien as mien
from vagabond import xac_minh_ncc as xm
from vagabond.khung.kiem_thu.nen import ca, dung, la

GOI = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D = dt.date
ERP = "[Trả trước khi lên ERP]"


def _doc(p):
	with open(os.path.join(GOI, p), encoding="utf-8") as f:
		return f.read()


def _ct(ma, ngay, no=0, co=0, loai="Purchase Invoice", **k):
	return dict({"ma": ma, "ngay": ngay, "no": no, "co": co, "loai_ct": loai, "tien_te": "VND"}, **k)


DONG = [
	_ct("HDM-1", "2026-03-02", co=10000000, so_hd="00000123", ngay_hd="2026-03-01"),
	_ct("HDM-2", "2026-04-02", no=500000, tra_hang=1, so_hd="00000130"),
	_ct("HDM-3", "2026-05-02", no=1000000, co=1000000, so_hd="00000140"),
	_ct("PC-1", "2026-04-10", no=6000000, loai="Payment Entry"),
	_ct("PC-2", "2026-04-11", co=200000, loai="Payment Entry"),
	_ct("PC-3", "2026-04-12", no=300000, co=300000, loai="Payment Entry"),
	_ct("BT-1", "2026-10-01", no=700000, loai="Journal Entry", ghi_chu=ERP + " Cấn hóa đơn HDM-1, ghi chú nội bộ", ngay_tra="2026-03-15"),
	_ct("BT-2", "2026-10-02", no=50000, loai="Journal Entry", ghi_chu="ghi chú nội bộ"),
]


@ca("v977 biên bản: mỗi chứng từ vào đúng một cột, cuối kỳ luôn bằng số dư sổ cái; không lộ ghi chú nội bộ")
def _tinh():
	k = t.tinh({"VND": 2000000}, DONG, ERP)
	la("một đồng tiền", len(k), 1)
	k = k[0]
	la("đầu, phát sinh, thanh toán, điều chỉnh", [k[c] for c in ("dau", "phat_sinh", "thanh_toan", "dieu_chinh")], [2000000, 10500000, 7500000, -50000])
	la("cuối kỳ bằng đầu kỳ cộng Có trừ Nợ của sổ", k["cuoi"], 2000000 + sum(r["co"] - r["no"] for r in DONG))
	la("loại từng dòng", {d["ma"]: d["loai"] for d in k["dong"]}, {"HDM-1": "Hoá đơn", "HDM-2": "Hàng trả lại", "HDM-3": "Hoá đơn", "PC-1": "Thanh toán",
		"PC-2": "Hoàn tiền", "BT-1": "Thanh toán trước khi lên hệ thống", "BT-2": "Điều chỉnh, cấn trừ"})
	la("xếp theo ngày ghi sổ", [d["ma"] for d in k["dong"]][:3], ["HDM-1", "HDM-2", "PC-1"])
	la("trả trước ERP hiện ngày trả thật", [d["ngay_goc"] for d in k["dong"] if d["ma"] == "BT-1"], ["2026-03-15"])
	dung("ghi chú nội bộ không ra ngoài", "nội bộ" not in json.dumps(k, ensure_ascii=False))


@ca("v977 biên bản: hoá đơn trả hàng được hoàn tiền ngay, ngoại tệ tách riêng, không có gì thì rỗng")
def _tinh_khac():
	k = t.tinh({}, [_ct("TH", "2026-02-01", no=400, co=400, tra_hang=1)], ERP)[0]
	la("trả hàng và hoàn tiền ngay", (k["phat_sinh"], k["thanh_toan"], k["cuoi"]), (-400, -400, 0))
	k = t.tinh({"USD": 10.5}, [_ct("A", "2026-01-02", co=5)], ERP)
	la("đồng Việt Nam đứng đầu, không cộng lẫn", [(x["tien_te"], x["cuoi"]) for x in k], [("VND", 5), ("USD", 10.5)])
	la("rỗng", (t.tinh({"VND": 0}, [], ERP), t.tinh({}, [], ERP)), ([], []))
	la("nợ âm là đã trả trước", t.tinh({"VND": -100}, [], ERP)[0]["cuoi"], -100)


@ca("v977 dấu của biên bản đổi khi một dòng đổi dù tổng giữ nguyên; tổng đọc lại từ bản chụp vẫn bằng nhau")
def _dau():
	a = t.tinh({}, [_ct("A", "2026-01-02", co=100), _ct("B", "2026-01-02", co=200)], ERP)
	b = t.tinh({}, [_ct("A", "2026-01-02", co=150), _ct("B", "2026-01-02", co=150)], ERP)
	la("cùng tổng", t.tong(a), t.tong(b))
	dung("khác dấu", t.dau_so(a) != t.dau_so(b))
	doc_lai = json.loads(json.dumps(a, ensure_ascii=False))
	la("qua JSON vẫn cùng dấu và cùng tổng", (t.dau_so(doc_lai), t.tong(doc_lai)), (t.dau_so(a), t.tong(a)))


@ca("v977 kỳ: năm, tháng, 28/02, năm nhuận; kỳ tương lai, sai dạng bị từ chối; tháng 1 mặc định năm trước")
def _ky():
	hn = D(2026, 12, 22)
	la("năm nay", t.doc_ky("2026", hn), (D(2026, 1, 1), D(2026, 12, 31), "Năm 2026"))
	la("tháng 2", [t.doc_ky(k, D(2028, 5, 1))[1] for k in ("2026-02", "2028-02")], [D(2026, 2, 28), D(2028, 2, 29)])
	la("tháng 12", t.doc_ky("2026-12", hn)[1:], (D(2026, 12, 31), "Tháng 12/2026"))
	la("từ chối", [t.doc_ky(k, hn) for k in ("2027", "2027-01", "2026-13", "abc", "", None, "2019", "2026-1", "2026-12-01")], [None] * 9)
	la("mặc định 31/12 và 01/01", (t.cac_ky(D(2026, 12, 31))[1], t.cac_ky(D(2027, 1, 1))[1]), ("2026", "2026"))
	la("bốn chip đầu tháng 1", [x["k"] for x in t.cac_ky(D(2027, 1, 1))[0]], ["2027", "2026", "2027-01", "2026-12"])


@ca("v977 hạn trả lời và lúc được xác nhận: 31/12 hạn 05/01 như thư cũ, gửi muộn thì 5 ngày từ hôm gửi; trong ngày 31/12 chưa xác nhận được")
def _han():
	la("gửi trong kỳ", t.han_tra_loi("2026-12-31", D(2026, 12, 25)), D(2027, 1, 5))
	la("gửi muộn", t.han_tra_loi(D(2026, 12, 31), "2027-01-20"), D(2027, 1, 25))
	la("hết kỳ", [t.het_ky("2026-12-31", x) for x in ("2026-12-30", "2026-12-31", "2027-01-01")], [False, False, True])


@ca("v977 trạng thái từng dòng: đã xác nhận mà sổ đổi thì thành Số đã đổi; số đếm chip tính sau nhóm và ô tìm; dòng lệch đứng đầu")
def _loc():
	so, khac = {"VND": {"cuoi": 5}}, {"VND": {"cuoi": 6}}
	la("chip", [t.chip(*x) for x in ((t.LAP, None, so), ("", None, so), (t.GUI, None, so), (t.LECH, None, so), (t.XONG, so, so), (t.XONG, so, khac), (t.XONG, None, so))],
		["chua_gui", "chua_gui", "cho", "lech", "xong", "doi", "doi"])
	ds = [dict(ncc=n, ten=n, ma=n, mst="", nhom=nh, chip=c, tong={"VND": {"cuoi": s}}) for n, nh, c, s in
		(("Bơ Mẫu", "NL", "cho", 9), ("Bột Mẫu", "NL", "lech", 1), ("Hộp Mẫu", "BB", "chua_gui", 3), ("Đường Mẫu", "NL", "chua_gui", 7))]
	ra, dem = t.loc(ds)
	la("thứ tự", [r["ten"] for r in ra], ["Bột Mẫu", "Đường Mẫu", "Hộp Mẫu", "Bơ Mẫu"])
	ra, dem = t.loc(ds, "chua_gui", "NL")
	la("lọc nhóm và trạng thái", ([r["ten"] for r in ra], dem["tat_ca"], dem["chua_gui"], dem["cho"]), (["Đường Mẫu"], 3, 1, 1))
	la("tìm không phân biệt hoa thường", [r["ten"] for r in t.loc(ds, tu_khoa="HỘP")[0]], ["Hộp Mẫu"])


@ca("v977 tệp nhận theo nội dung thật: PDF, JPG, PNG, xlsx; tệp giả đuôi, Excel có macro, zip thường bị từ chối")
def _tep():
	def zipp(*ten):
		b = io.BytesIO()
		with zipfile.ZipFile(b, "w") as z:
			for n in ten:
				z.writestr(n, "x")
		return b.getvalue()
	la("nhận", [t.duoi_tep(b) for b in (b"%PDF-1.7", b"\xff\xd8\xff\xe0", b"\x89PNG\r\n\x1a\n", zipp("xl/workbook.xml"))], ["pdf", "jpg", "png", "xlsx"])
	la("từ chối", [t.duoi_tep(b) for b in (b"", None, b"<html>", b"MZ", zipp("a.txt"), zipp("xl/workbook.xml", "xl/vbaProject.bin"), b"PK\x03\x04hong", b"<svg/>")], [""] * 8)


@ca("v977 số tiền người ngoài gõ: chấm hay phẩy ngăn nghìn đều đọc được, 0 vẫn là 0, viết tắt hay số lẻ thì hỏi lại")
def _so():
	la("đọc", [t.doc_so(x) for x in ("12.500.000", "12,500,000 đ", "12500000", "12 500 000 VND", "0", 0, "-1.000")], [12500000] * 4 + [0, 0, -1000])
	la("hỏi lại", [t.doc_so(x) for x in ("", None, "12,5", "12tr", "1.25.000", "abc", "1" * 16, "1.0000")], [None] * 8)
	la("in ra", [t.tien(1234567), t.tien(-0.3), t.tien(-5000), t.tien(1234.5, "USD")], ["1.234.567 đ", "0 đ", "-5.000 đ", "1.234,50 USD"])


@ca("v977 tên miền supplier chỉ có một trang ở /; không mở được app, Desk, đăng nhập, hr; hr và trang khách không đổi")
def _mien():
	S, H = mien.MIEN_NCC, mien.MIEN_NS
	la("tên miền anh Việt đặt", S, "supplier.thevagabondpatisserie.com")
	la("cho qua", [mien.chuyen_mien_ns(S, d) for d in ("/", "", "/api/method/vagabond.cong_ncc.du_lieu", "/assets/a.png", "/favicon.ico", "/robots.txt", "/.well-known/x")], [""] * 7)
	la("về trang chính", [mien.chuyen_mien_ns(S + ":443", d) for d in ("/app", "/desk", "/login", "/bep", "/banh", "/cong-no-phai-tra", "/private/files/x")], ["/"] * 7)
	la("API khác của hệ không gọi được qua supplier", [mien.chuyen_mien_ns(S, d) for d in ("/api/method/x", "/api/method/login", "/api/method/vagabond.cong_ncc", "/api/resource/Supplier", "/api/v2/document/Supplier", "/api/method/vagabond.xac_minh_ncc.duyet")], ["/"] * 6)
	la("lệnh gửi kèm ở trang chủ cũng không", (mien.chuyen_mien_ns(S, "/", "login"), mien.chuyen_mien_ns(H, "/", "login")), ("/", ""))
	la("chỉ đúng tên miền", [t.la_trang(h, d, S) for h, d in ((S, "/"), (S.upper() + ":443", ""), (S, "/app"), (H, "/"), (mien.MIEN_CHINH, "/"), (mien.MIEN_APP, "/"))],
		[True, True, False, False, False, False])
	la("miền khác không bị đụng", [mien.chuyen_mien_ns(m, "/app") for m in (mien.MIEN_APP, mien.MIEN_DESK, mien.MIEN_CHINH)], [""] * 3)
	la("hr giữ nguyên", (mien.chuyen_mien_ns(H, "/"), mien.chuyen_mien_ns(H, "/login")), ("", "/"))


@ca("v977 cửa ngoài: mọi hàm trang supplier là POST, có chặn gọi dồn, kiểm mã link trước khi đọc gì; không hàm nào ghi sổ")
def _cua():
	cay = ast.parse(_doc("cong_ncc.py"))
	mo = [f for f in cay.body if isinstance(f, ast.FunctionDef) and any("whitelist" in ast.dump(d) for d in f.decorator_list)]
	la("mười cửa", sorted(f.name for f in mo), ["bao_lech", "dang_xuat", "du_lieu", "gui_ma", "gui_ma_vao", "khong_phai_toi", "nop_tep", "tai_bien_ban", "vao", "xac_nhan"])
	for f in mo:
		tt = " ".join(ast.unparse(d) for d in f.decorator_list)
		dung("%s: POST, có giới hạn lượt" % f.name, "methods=['POST']" in tt and "rate_limit(" in tt)
		if f.name not in ("gui_ma_vao", "vao"):
			than = [ast.unparse(x) for x in f.body if not (isinstance(x, ast.Expr) and isinstance(x.value, ast.Constant))]
			la("%s kiểm mã đầu tiên" % f.name, than[:2], ["c = _cong(ma)", "if not c:\n    return LINK_SAI"])
	for p in ("cong_ncc.py", "doi_chieu_ncc.py", "xac_minh_ncc.py"):
		ma = _doc(p)
		la("%s không tạo hay duyệt chứng từ kế toán" % p, re.findall(r"\.submit\(|\.cancel\(|new_doc\(|make_gl|\"doctype\": \"(?:Journal Entry|Payment Entry|Purchase Invoice)\"", ma), [])


@ca("v977 không tự gửi ra ngoài: không có lịch chạy nào gọi tới đối chiếu công nợ")
def _lich():
	h = _doc("hooks.py")
	la("trong hooks chỉ có bộ dựng trang", re.findall(r"vagabond\.(?:doi_chieu_ncc|cong_ncc|xac_minh_ncc)[\w.]*", h), ["vagabond.cong_ncc.TrangCongNCC"])


@ca("v977 mã xác nhận: đúng mới qua, hết hạn, đã dùng, sai 5 lần đều chặn; tối đa 5 mã mỗi 30 phút")
def _ma_xn():
	bg = dt.datetime(2027, 1, 3, 9, 0)
	c = {"ma_bam": "dung", "ma_han": bg + dt.timedelta(minutes=1), "ma_sai": 4}
	la("kết luận", [xm.ket_luan_ma(dict(c, **k), b, bg) for k, b in (({}, "dung"), ({}, "khac"), ({"ma_sai": 5}, "dung"), ({"ma_han": bg}, "dung"), ({"ma_han": None}, "dung"), ({"ma_bam": ""}, ""), ({"ma_bam": None}, "dung"))],
		["", "ma_sai", "ma_sai_nhieu", "ma_het_han", "ma_het_han", "ma_het_han", "ma_het_han"])
	la("đếm trong 30 phút", [xm.dem_luot({"ma_dem": 5, "ma_tu": bg - dt.timedelta(minutes=p)}, bg)[0] for p in (0, 29, 30)] + [xm.dem_luot({}, bg)[0]], [5, 5, 0, 0])


@ca("v977 người nhận mã: người đề nghị không tự duyệt; đề nghị vừa bị sửa thì phải xem lại; địa chỉ hiện ra ngoài đã che")
def _nguoi_nhan():
	c = {"cho_nguoi": "mua@example.com", "cho_email": "a@example.com", "cho_sdt": ""}
	la("người khác duyệt được", xm.loi_duyet(c, "a@example.com", "", "ke-toan@example.com"), "")
	dung("tự duyệt bị chặn", "không tự duyệt" in xm.loi_duyet(c, "a@example.com", "", "mua@example.com"))
	dung("email đã đổi", "vừa được sửa" in xm.loi_duyet(c, "cu@example.com", "", "ke-toan@example.com"))
	dung("số đã đổi", "vừa được sửa" in xm.loi_duyet(dict(c, cho_sdt="900000111"), "a@example.com", "", "ke-toan@example.com"))
	dung("không còn đề nghị", "Không còn" in xm.loi_duyet({}, "", "", "ke-toan@example.com"))
	la("che", [xm.che_email("ketoan@example.com"), xm.che_email("abc@example.com"), xm.che_email(""), xm.che_sdt("900000111"), xm.che_sdt("")], ["ke***@example.com", "a***@example.com", "", "090 *** 111", ""])


@ca("v1000 email trên hồ sơ dùng ngay; chính người gửi vừa sửa hồ sơ thì không; ưu tiên email đang gửi thư tới")
def _ho_so_dung_ngay():
	mua, cu, moi = "mua@example.com", xm.HO_SO_SAN[:8] + "01 09:00:00", xm.HO_SO_SAN + " 00:00:00"
	la("tin được", [xm.tin_ho_so(*x) for x in ((mua, cu, mua), (mua, moi, mua), ("ke-toan@example.com", moi, mua), (None, moi, mua), (mua, None, mua))], [True, False, True, True, True])
	ds = [("a@example.com", False), ("b@example.com", True), ("c@example.com", True)]
	la("chọn", [xm.chon_ho_so(ds, u) for u in ([], ["c@example.com"], ["a@example.com"], ["la@example.com", "c@example.com"])], ["b@example.com", "c@example.com", "b@example.com", "c@example.com"])
	la("không có email tin được", [xm.chon_ho_so([], ["a@example.com"]), xm.chon_ho_so(ds[:1], ["a@example.com"])], ["", ""])


class _KhoGia:
	"""Redis giả vừa đủ cho đăng nhập: cộng nguyên tử, hạn sống, xoá."""

	def __init__(self):
		self.d, self.han, self.gio, self.chen = {}, {}, 0, None

	def _con(self, k):
		if k in self.han and self.han[k] <= self.gio:
			self.d.pop(k, None)
			self.han.pop(k)
		return k in self.d

	def make_key(self, k):
		return k

	def incrby(self, k, n):
		self.d[k] = (self.d[k] if self._con(k) else 0) + n
		return self.d[k]

	def expire(self, k, giay):
		self.han[k] = self.gio + giay

	def ttl(self, k):
		return -2 if not self._con(k) else self.han[k] - self.gio if k in self.han else -1

	def set(self, k, v, ex=None):
		self.d[k] = v.encode()
		self.expire(k, ex)

	def getset(self, k, v):
		self._nhuong()
		cu = self.d[k] if self._con(k) else None
		self.han.pop(k, None)
		self.d[k] = v.encode()
		return cu

	def _nhuong(self):
		"""Cho người khác chen vào đúng trước lệnh sắp chạy."""
		viec, self.chen = self.chen, None
		if viec:
			viec()

	def delete(self, k):
		self._nhuong()
		co = self._con(k)
		self.d.pop(k, None)
		self.han.pop(k, None)
		return int(co)


@ca("v1000 đăng nhập bằng mã: đúng email, đúng mã mới vào; dùng một lần; sai 5 lần, hết 10 phút, mã cũ đều chặn; tối đa 5 mã mỗi 30 phút")
def _vao_bang_ma():
	import sys
	import types
	from unittest import mock
	if "frappe.rate_limiter" not in sys.modules:
		sys.modules["frappe.rate_limiter"] = types.ModuleType("frappe.rate_limiter")
		sys.modules["frappe.rate_limiter"].rate_limit = lambda **k: (lambda f: f)
	from vagabond import cong_ncc as cn
	from vagabond import dang_nhap as dn
	kho, thu, xep = _KhoGia(), [], []
	A, B, LA = "ketoan@example.com", "khac@example.com", "la@example.com"
	cong = {A: [types.SimpleNamespace(ncc="NCC-A", cong_ty="CT")], B: [types.SimpleNamespace(ncc="NCC-B", cong_ty="CT")]}
	fr = types.SimpleNamespace(cache=lambda: kho, flags={}, enqueue=lambda *a, **k: xep.append(k["email"]),
		db=types.SimpleNamespace(get_value=lambda dt_, ten, cot: ten))
	with mock.patch.object(cn, "frappe", fr), mock.patch.object(cn, "cac_cong_cua", lambda e: cong.get(e, [])), \
			mock.patch.object(cn.dc, "cong", lambda n, ct: types.SimpleNamespace(name="c" + n.lower().replace("-", ""), ncc=n, cong_ty=ct, lan_link=0)), mock.patch.object(cn, "mo_phien", lambda c, e: "phien-" + c.ncc), mock.patch.object(dn, "_bam", lambda x: hashlib.sha256(x.encode()).hexdigest()), \
			mock.patch.object(cn.xm, "thu_ma", lambda e, ten, ma, *k: thu.append((e, ma))):
		def vao(e, ma):
			r = cn.vao(e, ma)
			return [x["ma"] for x in r["ds"]] if r["ok"] else r["ly_do"]

		def khac(ma):
			return "%06d" % ((int(ma) + 1) % 1000000)

		dung("email thật, email lạ, email sai dạng trả cùng một câu", cn.gui_ma_vao(A) == cn.gui_ma_vao(LA) == cn.gui_ma_vao("sai dạng"))
		la("tra và gửi đều để việc nền làm", xep, [A, LA])
		la("email lạ không có thư", (cn.phat_ma_vao(LA), thu), (0, []))
		la("email trên hồ sơ có thư", cn.phat_ma_vao(A), 1)
		m1 = thu[-1][1]
		dung("mã 6 số", re.match(r"^[0-9]{6}$", m1))
		dung("không cất mã trần", all(m1 not in str(k) + str(v) for k, v in kho.d.items()))
		la("mã của email này không mở được email khác", vao(B, m1), "vao_sai")
		la("đúng mã thì vào đúng công ty", vao(A, m1), ["phien-NCC-A"])
		la("mã dùng một lần", vao(A, m1), "vao_sai")
		cn.phat_ma_vao(A)
		m2 = thu[-1][1]
		la("sai 4 lần, lần 5 đúng vẫn vào", [vao(A, khac(m2)) for _ in range(4)] + [vao(A, m2)], ["vao_sai"] * 4 + [["phien-NCC-A"]])
		cn.phat_ma_vao(A)
		m3 = thu[-1][1]
		la("sai 5 lần thì mã hỏng, kể cả gõ đúng", [vao(A, khac(m3)) for _ in range(5)] + [vao(A, m3)], ["vao_sai"] * 6)
		cn.phat_ma_vao(A)
		m4 = thu[-1][1]
		kho.gio += 601
		la("quá 10 phút thì mã hết hạn", vao(A, m4), "vao_sai")
		cn.phat_ma_vao(A)
		m5 = thu[-1][1]
		la("mã thứ 6 trong 30 phút không gửi", (cn.phat_ma_vao(A), len(thu)), (0, 5))
		la("mã cuối vẫn dùng được khi hết lượt xin", vao(A, m5), ["phien-NCC-A"])
		kho.gio += 1800
		la("qua 30 phút thì xin lại được", cn.phat_ma_vao(A), 1)
		m6 = thu[-1][1]
		cn.phat_ma_vao(A)
		dung("mã mới thay mã cũ", thu[-1][1] == m6 or vao(A, m6) == "vao_sai")
		kho.gio += 1801
		cn.phat_ma_vao(A)
		m7, kq = thu[-1][1], []
		kho.chen = lambda: kq.append(vao(A, m7))
		kq.append(vao(A, m7))
		la("hai người gõ cùng một mã cùng lúc: chỉ một người vào", sorted(map(str, kq)), ["['phien-NCC-A']", "vao_sai"])
		cn.phat_ma_vao(A)
		m8 = thu[-1][1]
		kho.chen = lambda: cn.phat_ma_vao(A)
		cu = vao(A, m8)
		dung("mã vừa bị thay thì không vào được nữa", thu[-1][1] == m8 or cu == "vao_sai")
		la("mã cũ không xoá nhầm mã mới vừa gửi", vao(A, thu[-1][1]), ["phien-NCC-A"])
		kho.gio += 1801
		cn.phat_ma_vao(A)
		m9, xoa = thu[-1][1], kho.delete
		kho.delete = lambda k: (xoa(k), setattr(kho, "chen", lambda: (setattr(kho, "delete", xoa), cn.phat_ma_vao(A))))[0]
		cn.phat_ma_vao(A)
		song = [m for m in dict.fromkeys(x[1] for x in thu[-3:]) if vao(A, m) != "vao_sai"]
		dung("hai lượt xin mã cùng lúc: chỉ một mã còn sống", m9 in [x[1] for x in thu[-3:]] and len(song) == 1)
		kho.d["vgb_ncc_vao:dem:" + B] = 9  # lượt đếm đầu đứt trước khi đặt hạn
		cn.phat_ma_vao(B)
		kho.gio += 1801
		la("đếm thiếu hạn thì được đặt bù, không khoá email mãi", cn.phat_ma_vao(B), 1)


@ca("v977 hai doctype chỉ quản trị đọc, không ai sửa tay; mô-đun chặn lưu ngoài mã app")
def _doctype():
	for d in ("vagabond_cong_ncc", "vagabond_doi_chieu_ncc"):
		j = json.loads(_doc("vagabond/doctype/%s/%s.json" % (d, d)))
		la("%s quyền" % d, j["permissions"], [{"read": 1, "report": 1, "role": "System Manager"}])
		la("%s field_order" % d, j["field_order"], [f["fieldname"] for f in j["fields"]])
		dung("%s chặn" % d, "vgb_doi_chieu" in _doc("vagabond/doctype/%s/%s.py" % (d, d)))


@ca("v977 trang supplier và thẻ Đối chiếu trên app chạy thật bằng node: thoát ký tự, xác nhận, số vừa đổi, báo lệch, link chết, gửi loạt")
def _node():
	k = subprocess.run(["node", os.path.join(GOI, "khung", "kiem_thu", "hanh_vi", "doi_chieu_ncc_977.js")], capture_output=True, text=True, timeout=60)
	la("node", (k.stdout.strip()[-3:], k.stderr[-600:]), ("XONG"[-3:], ""))
