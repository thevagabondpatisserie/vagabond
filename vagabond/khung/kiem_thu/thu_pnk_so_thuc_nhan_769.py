"""Ca kiểm v769: bản in Phiếu nhập kho có sẵn số thực nhận khi phiếu đã nhập kho.

Thu mua (10/12/2026) gửi ảnh bản in PNK đã nhập kho mà cột SL thực nhận, HSD
vẫn trống. Phiếu nháp in để kiểm hàng thì giữ ô trống ghi tay; phiếu đã nhập
kho thì in số kho đã xác nhận trên app.

Phần thuần nằm ở vagabond/mau_in/phieu_nhap.py. Có jinja2 (máy anh, bench)
thì dựng cả mẫu in thật; CI Python trần không có jinja2 thì chỉ kiểm phần
thuần, phần dựng mẫu có ca bench vagabond/khung/kiem_that/thu_mau_in.py.
"""

import re

from vagabond import giay_noi_bo as gn
from vagabond import mau_in
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.mau_in import phieu_nhap as pn

TEP = "phieu_nhap_kho.html"


def _dong():
	# Dữ liệu giả cùng dạng.
	return [
		{"name": "d1", "item_code": "NVLT00001", "item_name": "Bột thử A", "uom": "Túi",
			"qty": 2, "rejected_qty": 0, "purchase_order_item": "poi1", "batch_no": "LO-THU-1"},
		{"name": "d2", "item_code": "NVLT00002", "item_name": "Bơ thử B", "uom": "Kg",
			"qty": 2.5, "rejected_qty": 0.5, "purchase_order_item": None,
			"serial_and_batch_bundle": "GOI-THU-1"},
		{"name": "d3", "item_code": "NVLT00003", "item_name": "Hộp thử C", "uom": "Cái",
			"qty": 1250, "rejected_qty": 0, "purchase_order_item": "poi3"},
	]


@ca("PNK v769: phiếu nháp giữ ô SL thực nhận, HSD trống để ghi tay")
def _nhap():
	ra = pn.dung_dong(0, _dong(), {"d1": 3, "d3": 1500}, {"d1": "01-01-2027"})
	la("không phải phiếu đã nhập", ra["da_nhap"], False)
	la("SL thực nhận trống", [d["sl_nhan_in"] for d in ra["dong"]], ["", "", ""])
	la("HSD trống dù có hạn đã đọc", [d["hsd"] for d in ra["dong"]], ["", "", ""])
	la("tổng thực nhận trống", ra["tong_nhan_in"], "")
	la("số đặt theo đơn mua khi có, theo dòng khi không nối đơn", [d["sl_dat_in"] for d in ra["dong"]], ["3", "2.5", "1,500"])


@ca("PNK v769: phiếu đã nhập kho in số kho đã nhập và HSD theo lô")
def _da_nhap():
	ra = pn.dung_dong(1, _dong(), {"d1": 3, "d3": 1500}, {"d1": "01-01-2027", "d2": "05-01-2027, 09-01-2027"})
	la("là phiếu đã nhập", ra["da_nhap"], True)
	la("SL thực nhận lấy qty của dòng, giữ số lẻ", [d["sl_nhan_in"] for d in ra["dong"]], ["2", "2.5", "1,250"])
	la("HSD theo lô", [d["hsd"] for d in ra["dong"]], ["01-01-2027", "05-01-2027, 09-01-2027", ""])
	la("tổng thực nhận", ra["tong_nhan_in"], "1,254.5")
	la("ghi chú phần bị từ chối", [d["ghi_chu"] for d in ra["dong"]], ["", "Trả lại 0.5", ""])


@ca("PNK v769: phiếu đã huỷ không in số như phiếu đã nhập")
def _huy():
	ra = pn.dung_dong(2, _dong(), {}, {"d1": "01-01-2027"})
	la("không coi là đã nhập", ra["da_nhap"], False)
	la("SL thực nhận trống", [d["sl_nhan_in"] for d in ra["dong"]], ["", "", ""])


@ca("PNK v769 Codex #706: phiếu trả hàng nhà cung cấp đã ghi sổ không đóng dấu đã nhập, không in số âm")
def _tra():
	tra = [dict(d, qty=-abs(d["qty"])) for d in _dong()]
	ra = pn.dung_dong(1, tra, {}, {"d1": "01-01-2027"}, la_tra=True)
	la("không coi là đã nhập", ra["da_nhap"], False)
	la("SL thực nhận trống", [d["sl_nhan_in"] for d in ra["dong"]], ["", "", ""])
	la("HSD trống", [d["hsd"] for d in ra["dong"]], ["", "", ""])
	la("tổng thực nhận trống", ra["tong_nhan_in"], "")
	ra2 = pn.dung_dong(1, _dong(), {}, {}, la_tra=False)
	la("phiếu nhập thường vẫn là đã nhập", ra2["da_nhap"], True)


@ca("PNK v769: số đặt trên đơn mua bằng 0 vẫn là 0, không bị thay bằng số nhận")
def _dat_khong():
	ra = pn.dung_dong(1, _dong()[:1], {"d1": 0}, {})
	la("số đặt 0 giữ nguyên", ra["dong"][0]["sl_dat_in"], "0")
	la("số nhận vẫn in", ra["dong"][0]["sl_nhan_in"], "2")


@ca("PNK v769: định dạng số in")
def _so_in():
	la("số nguyên có phần nghìn", pn.so_in(12000), "12,000")
	la("số lẻ giữ tới 3 chữ số", pn.so_in(0.125), "0.125")
	la("bỏ số 0 thừa", pn.so_in(2.50), "2.5")
	la("làm tròn sai số dấu phẩy động", pn.so_in(0.1 + 0.2), "0.3")
	la("None ra rỗng", pn.so_in(None), "")
	la("0 ra 0", pn.so_in(0), "0")


@ca("PNK v769: HSD đọc từ lô trên dòng hoặc từ gói lô, nhiều lô thì in đủ")
def _han():
	han = {"LO-THU-1": "2027-01-01", "LO-THU-2": "2027-01-05", "LO-THU-3": "2027-01-05", "LO-THU-4": None}
	goi = {"GOI-THU-1": ["LO-THU-2", "LO-THU-3", "LO-THU-4"], "GOI-THU-2": []}
	dl = _dong()
	la("lô ghi thẳng trên dòng", pn.han_cua_dong(dl[0], han.get, goi.get), "01-01-2027")
	la("gói nhiều lô cùng hạn in một lần", pn.han_cua_dong(dl[1], han.get, goi.get), "05-01-2027")
	han["LO-THU-3"] = "2027-01-09"
	la("gói nhiều lô khác hạn in đủ", pn.han_cua_dong(dl[1], han.get, goi.get), "05-01-2027, 09-01-2027")
	la("dòng không lô thì trống", pn.han_cua_dong(dl[2], han.get, goi.get), "")
	la("gói rỗng thì trống", pn.han_cua_dong({"serial_and_batch_bundle": "GOI-THU-2"}, han.get, goi.get), "")


def _dung_mau(docstatus, la_tra=0):
	"""Dựng mẫu in thật bằng jinja2 với doc giả. Trả None khi máy không có jinja2."""
	try:
		import jinja2
	except ImportError:
		return None
	from types import SimpleNamespace as NS

	dong = [NS(**dict(d, get=(lambda k, _d=d: _d.get(k)))) for d in _dong()]
	doc = NS(name="PNK-THU-000001", docstatus=docstatus, is_return=la_tra, supplier="NCC-THU", supplier_name="Nhà cung cấp thử",
		owner="thu@example.com", set_warehouse="Kho D1 - TV", posting_date="2026-12-08", items=dong)
	han = {"LO-THU-1": "2027-01-01", "LO-THU-2": "2027-01-05"}
	goi = {"GOI-THU-1": ["LO-THU-2"]}

	def so_in(d):
		h = {r.name: pn.han_cua_dong(r, han.get, goi.get) for r in d.items} if d.docstatus == 1 and not d.is_return else {}
		return pn.dung_dong(d.docstatus, d.items, {"d1": 3, "d3": 1500}, h, la_tra=bool(d.is_return))

	gia_frappe = NS(
		db=NS(get_value=lambda *a, **k: None),
		utils=NS(formatdate=lambda d, f=None: str(d), now_datetime=lambda: __import__("datetime").datetime(2026, 12, 10, 10, 0)),
	)
	return jinja2.Environment().from_string(mau_in.doc_mau(TEP)).render(
		doc=doc, frappe=gia_frappe, pnk_so_in=so_in, vgb_giay_nhap_kho=lambda dc, so, d: gn.nhap_kho(_dict(dc), so, dict(d, vach=lambda ma, cao: "<img>")))


def _dict(dc):
	d = dict(vars(dc))
	d["items"] = [{k: v for k, v in vars(r).items() if k != "get"} for r in dc.items]
	return d


def _o_bang(html):
	"""Các hàng của bảng hàng hoá, mỗi hàng là danh sách ô đã bỏ thẻ."""
	hang = []
	for tr in re.findall(r"<tr>(.*?)</tr>", html, flags=re.S):
		o = [" ".join(re.sub(r"<[^>]+>", " ", x).replace("&nbsp;", " ").split())
			for x in re.findall(r"<td[^>]*>(.*?)</td>", tr, flags=re.S)]
		if len(o) == 8:
			hang.append(o)
	return hang


@ca("PNK v769: mẫu in thật, phiếu nháp ô trống, phiếu đã nhập có số")
def _mau_that():
	nhap = _dung_mau(0)
	if nhap is None:
		dung("máy không có jinja2: phần dựng mẫu kiểm ở ca bench", True)
		return
	h0 = _o_bang(nhap)
	la("phiếu nháp: 3 dòng", len(h0), 3)
	la("phiếu nháp: cột SL thực nhận trống", [x[5] for x in h0], ["", "", ""])
	la("phiếu nháp: cột HSD trống", [x[6] for x in h0], ["", "", ""])
	dung("phiếu nháp: còn chữ ghi tay", "ghi tay" in nhap)
	dung("phiếu nháp: còn dấu chờ kiểm đếm", "chờ kiểm đếm" in nhap)

	xong = _dung_mau(1)
	h1 = _o_bang(xong)
	la("đã nhập: cột SL đặt", [x[4] for x in h1], ["3", "2,5", "1.500"])
	la("đã nhập: cột SL thực nhận", [x[5] for x in h1], ["2", "2,5", "1.250"])
	la("đã nhập: cột HSD", [x[6] for x in h1], ["01/01/2027", "05/01/2027", ""])
	la("đã nhập: cột Ghi chú", [x[7] for x in h1], ["", "Trả lại 0.5", ""])
	dung("đã nhập: có dấu đã nhập kho", "Đã nhập kho" in xong)
	dung("đã nhập: không còn chữ ghi tay", "ghi tay" not in xong)
	dung("đã nhập: tổng thực nhận 1.254,5", "1.254,5" in xong)

	tra = _dung_mau(1, la_tra=1)
	h2 = _o_bang(tra)
	la("phiếu trả đã ghi sổ: cột SL thực nhận trống", [x[5] for x in h2], ["", "", ""])
	dung("phiếu trả đã ghi sổ: không có dấu đã nhập kho", "Đã nhập kho" not in tra)


@ca("PNK v769: hàm Jinja pnk_so_in được khai trong hooks")
def _hook():
	import os

	goc = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
	src = open(os.path.join(goc, "hooks.py"), encoding="utf-8").read()
	dung("hooks.jinja có vagabond.mau_in.phieu_nhap.pnk_so_in", '"vagabond.mau_in.phieu_nhap.pnk_so_in"' in src)
	dung("hàm có thật", callable(getattr(pn, "pnk_so_in", None)))
