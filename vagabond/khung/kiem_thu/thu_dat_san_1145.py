"""v1145: soạn sẵn đơn đặt trên sàn trong chi tiết Đơn mua hàng.

Anh Việt chọn 28/12/2026: hệ thống nhớ link từng món, chia theo kho, soạn địa chỉ và thông tin hoá
đơn; người bấm mua và trả tiền. Mọi tên, số, link trong ca là giả. Bench ở kiem_that/thu_dat_san_1145.py.
"""
import os
import subprocess
from types import SimpleNamespace

from vagabond import dat_san as ds
from vagabond.khung.kiem_thu.nen import ca, dung, la

SP = "https://shopee.vn/Bot-mau-1kg-i.111.222"


@ca("v1145 link dán vào: lấy đúng link trong câu chia sẻ, bỏ đuôi theo dõi của Shopee, giữ link ngắn; link lạ bị từ chối")
def _link():
	for vao, ra in ((SP + "?sp_atk=abc&xptdk=1", SP), ("Xem Bột mẫu 1kg với giá 10.000đ. " + SP + "?x=1. Mua ngay!", SP),
		("https://shopee.vn/product/111/222?a=1", "https://shopee.vn/product/111/222"), ("http://vn.shp.ee/AbC12?smtt=0", "https://vn.shp.ee/AbC12?smtt=0"),
		("https://www.lazada.vn/products/i1.html?skuId=9", "https://www.lazada.vn/products/i1.html?skuId=9"), ("(" + SP + ")", SP)):
		la(vao, ds.doc_link(vao), (ra, ""))
	for vao in ("", "bột mẫu", "javascript:alert(1)", "https://u:p@shopee.vn/a", "https://127.0.0.1/a", "https://localhost/a", "https://shopee.vn:8443/a",
		"https://[::1/a", "https://shopee.vn/" + "a" * 600):
		link, loi = ds.doc_link(vao)
		dung("từ chối " + vao[:30], link == "" and loi)


MAU = """{% set wh = 'x' %}{% if "KHO1" in wh %}{% set wh_dc = "1 &#272;&#432;&#7901;ng M&#7851;u" %}{% elif "KHO2" in wh %}{% set wh_dc = "2 Đường Mẫu" %}{% endif %}
<td>Ng&#432;&#7901;i nh&#7853;n: <b>Người Mẫu</b> (Thủ kho) &middot; 0900 000 000<br>x</td>"""


@ca("v1145 địa chỉ kho và người nhận đọc từ mẫu in đơn đặt hàng; kho lạ hay mẫu đổi kiểu thì để trống, không đoán")
def _dia_chi():
	la("từng kho", [ds.dia_chi_kho(MAU, k) for k in ("Kho KHO1 - TV", "KHO2 - TV", "Kho khác", "", None)], ["1 Đường Mẫu", "2 Đường Mẫu", "", "", ""])
	la("người nhận", ds.nguoi_nhan(MAU), "Người Mẫu (Thủ kho) · 0900 000 000")
	la("mẫu khác", (ds.dia_chi_kho("<p></p>", "KHO1"), ds.nguoi_nhan(""), ds.nguoi_nhan("<td>Người nhận: {{ doc.x }}</td>")), ("", "", ""))


@ca("v1145 chia theo kho, gộp dòng cùng món cùng đơn vị, khác đơn vị giữ riêng, dòng đã nhận đủ không hiện")
def _gom():
	def d(ma, dvt, con, kho, **k):
		return dict({"ma": ma, "ten": "Món " + ma, "dvt": dvt, "con_lai": con, "kho": kho, "gia": 10}, **k)
	r = ds.gom_theo_kho([d("A", "Túi", 1, "K1"), d("A", "Túi", 1, "K1"), d("B", "Chai", 3, "K2"), d("B", "ML", 3, "K2"), d("C", "Hộp", 0, "K1"),
		d("A", "Túi", 2, "K1", hang="Hãng Mẫu"), d("D", "Cái", 0.5, None)])
	la("kho và món", [(n["kho"], [(m["ma"], m["dvt"], m["sl"], m["so_dong"]) for m in n["mon"]]) for n in r],
		[("K1", [("A", "Túi", 2.0, 2), ("A", "Túi", 2.0, 1)]), ("K2", [("B", "Chai", 3.0, 1), ("B", "ML", 3.0, 1)]), ("", [("D", "Cái", 0.5, 1)])])
	la("không còn gì", ds.gom_theo_kho([d("C", "Hộp", 0, "K1")]), [])


@ca("v1145 thông tin hoá đơn: địa chỉ chỉ điền đúng pháp nhân đã khai; nhận ra nhà cung cấp là sàn")
def _hoa_don():
	pn = {"mst": "0000000001", "dia_chi": [{"dia_chi": "9 Đường Mẫu, Phường Mới (Quận cũ), TP. Mẫu"}]}
	la("đúng pháp nhân", ds.hoa_don_cty("Cty Mẫu", "0000000001", "a@example.com", pn)["dia_chi"], "9 Đường Mẫu, Phường Mới, TP. Mẫu")
	la("công ty khác, chưa có mã số thuế", [ds.hoa_don_cty("X", m, "", pn)["dia_chi"] for m in ("0000000002", None)], ["", ""])
	la("sàn", [ds.la_san(*x) for x in (("Shopee", ""), ("Nhà mẫu", ds.KENH_APP), ("Nhà mẫu", "Email"), (None, None), ("Patiki", ""))], [True, True, False, False, False])


class _Loi(Exception):
	pass


def _frappe(co=None, vai=1):
	"""Frappe giả ghi lại thứ tự đọc, khoá, ghi của luu_link."""
	nk = []

	class Doc(SimpleNamespace):
		def save(self, **k):
			nk.append(("sua", self.link, self.loai))

		def insert(self, **k):
			nk.append(("tao", self.link, self.loai))

	def gia_tri(dt, loc, o, for_update=False):
		nk.append((dt, for_update))
		return co if dt == ds.DT else loc

	def nem(chu):
		raise _Loi(chu)
	f = SimpleNamespace(throw=nem, db=SimpleNamespace(exists=lambda dt, n: n != "MA", get_value=gia_tri), get_doc=lambda *a, **k: nk.append(("doc", k)) or Doc())
	return f, nk


def _luu(co=None, vai=True, **o):
	from vagabond import ncc
	f, nk = _frappe(co)
	cu = ds.frappe, ncc._kiem

	def kiem(viec):
		if not vai:
			raise _Loi("không có quyền")
	ds.frappe, ncc._kiem = f, kiem
	try:
		return ds.luu_link(**dict({"ncc": "Shopee", "mon": "M1", "link": SP, "loai": "  chai   900 ml "}, **o)), nk
	except _Loi as e:
		return str(e), nk
	finally:
		ds.frappe, ncc._kiem = cu


@ca("v1145 lưu link: khoá nhà cung cấp trước khi tìm bản ghi cũ, tìm bằng câu đọc có khoá; có rồi thì sửa, không tạo thêm")
def _luu_link():
	r, nk = _luu()
	la("tạo mới", (r, nk), ({"ok": 1, "link": SP, "loai": "chai 900 ml"}, [("Supplier", True), (ds.DT, True), ("doc", {}), ("tao", SP, "chai 900 ml")]))
	la("đã có thì sửa, đọc có khoá", _luu("L1")[1][2:], [("doc", {"for_update": True}), ("sua", SP, "chai 900 ml")])
	la("bỏ link thì bỏ cả phân loại", _luu("L1", link=" ")[1][-1], ("sua", "", ""))


@ca("v1145 không quyền, mã món ma, link hỏng: báo lỗi và không ghi gì")
def _chan():
	for nhan, o in (("quyền", {"vai": False}), ("món", {"mon": "MA"}), ("nhà", {"ncc": "MA"}), ("thiếu món", {"mon": None}), ("link", {"link": "abc"})):
		r, nk = _luu(**o)
		dung(nhan + " bị chặn", isinstance(r, str) and not nk)


@ca("v1145 màn Đơn mua hàng: khối đặt trên sàn hiện đúng, nút chép đúng chữ, link mở tab riêng, chữ lạ không thành mã")
def _man():
	r = subprocess.run(["node", os.path.join(os.path.dirname(__file__), "hanh_vi", "dat_san_1145.js")], capture_output=True, text=True, timeout=60)
	la("hành vi (%s)" % (r.stderr or "")[-300:], r.returncode, 0)
