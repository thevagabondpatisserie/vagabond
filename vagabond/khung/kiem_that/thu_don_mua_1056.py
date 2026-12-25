"""v1056, trên ERPNext thật: lựa chọn thuế trên đơn thắng mọi đường tự điền; soạn đơn từ báo giá; tên hồ sơ.

Mọi nhà cung cấp, mã hàng, tệp do ca tự tạo; nhịp quét tên chỉ chạy trên đúng dòng File của ca.
"""
import base64
import io
import json
import secrets
from unittest.mock import patch

import frappe
from frappe.utils import add_days, flt, getdate, today

from vagabond import bao_gia_mua as bg, in_don_mua, tep_dinh_kem, ten_ho_so as th, thue_don_mua as tm
from vagabond.ten_hang_ncc import O_HANG
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, chu_thu, dung, la
from vagabond.khung.kiem_that.thu_bao_bi_1013 import _the_gioi
from vagabond.khung.kiem_that.thu_mua_hddt_227 import _luu
from vagabond.khung.kiem_that.thu_thue_ky_hieu_1020 import _han, _nam_tai_chinh
from vagabond.khung.kiem_that.thu_thue_mua_1054 import _dung, _po


def _so(d):
	d.reload()
	return round(flt(d.net_total)), round(flt(d.total_taxes_and_charges)), round(flt(d.grand_total)), len(d.taxes)


def _chon(po, chon, *dong, gom=0):
	bg.doi_thue(po.name, chon, gom, json.dumps({r.name: m for r, m in zip(po.items, dong)}))
	return _so(po)


def _pdf():
	"""Một tờ PDF thật, trống, mỗi lần một ruột khác: Frappe mở PDF ra soát trước khi lưu."""
	from pypdf import PdfWriter

	w, b = PdfWriter(), io.BytesIO()
	w.add_blank_page(72, 72)
	w.add_metadata({"/Title": chu_thu()})
	w.write(b)
	return b.getvalue()


def _anh():
	from PIL import Image

	b = io.BytesIO()
	Image.frombytes("RGB", (8, 8), secrets.token_bytes(192)).save(b, "JPEG")
	return b.getvalue()


def _tep(ten="BG final (2).pdf"):
	return tep_dinh_kem.nap_tam(ten, base64.b64encode(_pdf()).decode(), "kt1056")["url"]


def _loi(viec):
	try:
		viec()
	except Exception as e:
		return str(e) or "lỗi"
	return ""


@ca("v1056 thật: món khai mẫu 8% mà đơn chọn KCT thì thuế 0 đ, không còn dòng thuế; lưu lại, xác nhận vẫn vậy; đổi qua lại mọi mức đều đúng")
def _mot_muc():
	w = _the_gioi()
	_nam_tai_chinh()
	with _han():
		po = _po(w, _dung(w, 8), "2026-12-31")
		la("ban đầu theo mẫu món", _so(po), (100000, 8000, 108000, 1))
		for chon, mong in (("10%", (100000, 10000, 110000, 1)), ("5%", (100000, 5000, 105000, 1)), ("0%", (100000, 0, 100000, 1)),
				("8%", (100000, 8000, 108000, 1)), (tm.CHUA_CHON, (100000, 0, 100000, 0)), (tm.KCT, (100000, 0, 100000, 0))):
			la(chon, _chon(po, chon), mong)
			la(chon + ", nhãn", (tm.thue_hien(po)["nhan"], tm.thue_hien(po)["thieu"]), (tm.nhan_muc(chon, 0), int(chon == tm.CHUA_CHON)))
		po.save(ignore_permissions=True)
		la("lưu lại", _so(po), (100000, 0, 100000, 0))
		la("bản in", in_don_mua.vgb_thue_in(po, po.items[0])["nhan"], "KCT")
		bg.xac_nhan(po.name)
		la("xác nhận", _so(po) + (po.docstatus,), (100000, 0, 100000, 0, 1))
		dung("đơn đã xác nhận thì không đổi thuế ở đây được", "đã xác nhận" in _loi(lambda: _chon(po, "10%")))
		la("đơn đứng yên", _so(po), (100000, 0, 100000, 0))


@ca("v1056 thật: một món KCT cạnh món 8% trong cùng đơn; giá đã gồm VAT thì tổng giữ nguyên, thuế tách ra; 8% sang 10% theo ngày cần hàng")
def _nhieu_muc():
	w = _the_gioi()
	_nam_tai_chinh()
	with _han():
		po = _po(w, _dung(w, 8, 8), "2026-12-31")
		la("KCT cạnh 8%", _chon(po, tm.NHIEU, tm.KCT, "8%"), (200000, 8000, 208000, 1))
		la("in từng món", [in_don_mua.vgb_thue_in(po, d)["nhan"] for d in po.items], ["KCT", "8%"])
		la("một món chưa chọn thì báo thiếu", (_chon(po, tm.NHIEU, "", "8%"), tm.thue_hien(po)["thieu"]), ((200000, 8000, 208000, 1), 1))
		sau = _po(w, _dung(w, 8, 8), "2027-01-05")
		la("cần tháng 1: 8% thành 10%, KCT giữ", _chon(sau, tm.NHIEU, tm.KCT, "8%"), (200000, 10000, 210000, 1))
		la("cả đơn 8% cần tháng 1", (_chon(sau, "8%"), tm.thue_hien(sau)["nhan"]), ((200000, 20000, 220000, 1), "10%"))
		la("giá đã gồm VAT 10%", _chon(sau, "10%", gom=1), (181818, 18182, 200000, 1))
		from vagabond.mua_hang import xem_po
		x = xem_po(sau.name)
		la("mở lại đơn: tiền hàng trước thuế, cộng thuế ra đúng tổng", (round(x["tong_hang"]), round(x["thue_dong"]["tien"]), round(x["tong"])), (181818, 18182, 200000))
		sau.save(ignore_permissions=True)
		la("lưu lại vẫn vậy", _so(sau), (181818, 18182, 200000, 1))


@ca("v1056 thật: phí vận chuyển người dùng thêm vào đơn được giữ khi đổi thuế; đơn cũ không có ô chọn tính như trước")
def _phi():
	w = _the_gioi()
	_nam_tai_chinh()
	phi = frappe.db.get_value("Account", {"company": w.ct, "is_group": 0, "disabled": 0, "root_type": "Expense"}, "name")
	with _han():
		po = _po(w, _dung(w, 8), "2026-12-31")
		po.append("taxes", {"charge_type": "Actual", "account_head": phi, "tax_amount": 30000, "description": "Phí giao", "category": "Total", "add_deduct_tax": "Add"})
		po.save(ignore_permissions=True)
		la("đơn không chọn, như cũ", _so(po), (100000, 38000, 138000, 2))
		la("KCT còn phí", _chon(po, tm.KCT), (100000, 30000, 130000, 1))
		la("tách thuế và phí", (tm.thue_hien(po)["tien"], tm.thue_hien(po)["phi"]), (0, 30000))
		la("10% còn phí", _chon(po, "10%"), (100000, 40000, 140000, 2))


@ca("v1056 thật: phiếu nhập kho theo lựa chọn của đơn; giá đã gồm VAT thì giá kho và bút toán theo tiền hàng trước thuế, Nợ Có bằng nhau")
def _nhap():
	from erpnext.buying.doctype.purchase_order.purchase_order import make_purchase_receipt

	w = _the_gioi()
	can = getdate(today())

	def nhap(chon, gom, *dong):
		po = _po(w, _dung(w, 8, 8), today())
		_chon(po, chon, *dong, gom=gom)
		bg.xac_nhan(po.name)
		pr = make_purchase_receipt(po.name)
		pr.flags.ignore_permissions = True
		_luu(pr)
		pr.submit()
		gl = frappe.get_all("GL Entry", filters={"voucher_no": pr.name, "is_cancelled": 0}, fields=["account", "debit", "credit"])
		loai = lambda k: {frappe.db.get_value("Account", g.account, "account_type") for g in gl if flt(g[k])}  # noqa: E731
		kho = sum(flt(x.stock_value_difference) for x in frappe.get_all("Stock Ledger Entry", filters={"voucher_no": pr.name}, fields=["stock_value_difference"]))
		return _so(pr)[:3], (loai("debit"), round(sum(flt(g.debit) for g in gl))), (loai("credit"), round(sum(flt(g.credit) for g in gl))), round(kho)

	def mong(so, hang):
		return so, ({"Stock"}, hang), ({"Stock Received But Not Billed"}, hang), hang

	with _han(can):
		la("KCT", nhap(tm.KCT, 0), mong((200000, 0, 200000), 200000))
		la("KCT cạnh 8%", nhap(tm.NHIEU, 0, tm.KCT, "8%"), mong((200000, 8000, 208000), 200000))
		la("10% đã gồm VAT", nhap("10%", 1), mong((181818, 18182, 200000), 181818))
	with _han(getdate(add_days(today(), -1))):
		la("8% đã gồm VAT, nhập sau hạn", nhap("8%", 1), mong((181818, 18182, 200000), 181818))


@ca("v1056 thật: lưu đơn từ báo giá ra đúng một đơn nháp dù bấm hai lần, tệp nằm trong đơn với đúng tên hồ sơ; tổng khác số vừa xem thì không lưu")
def _bao_gia():
	w = _the_gioi()
	mon = _dung(w, 8, 8)
	url = _tep()
	d = {"ncc": w.ncc, "ngay_can": str(add_days(today(), 3)), "thue": tm.KCT, "gom": 0, "so": "BG-MAU", "tong_doc": 250000, "tep": [{"url": url, "loai": "bao-gia"}],
		"mon": [{"viet": "Hộp ghi trên báo giá", "ma": mon[0], "dvt": w.dvt, "sl": 2, "gia": 100000}, {"viet": "Túi", "ma": mon[1], "dvt": w.dvt, "sl": 1, "gia": 50000}]}
	truoc = frappe.db.count("Purchase Order")
	x = bg.xem_thu(json.dumps(d))
	la("xem thử không lưu gì", (x["tong"], x["so"]["khop"], frappe.db.count("Purchase Order")), (250000, 1, truoc))
	frappe.db.savepoint("kt1056")
	dung("tổng khác số vừa xem", "khác số vừa xem" in _loi(lambda: bg.luu(json.dumps(dict(d, tong_xem=260000, tep=[{"url": _tep(), "loai": "bao-gia"}])))))
	frappe.db.rollback(save_point="kt1056")
	mot, hai = bg.luu(json.dumps(dict(d, tong_xem=x["tong"]))), bg.luu(json.dumps(dict(d, tong_xem=x["tong"])))
	la("bấm hai lần ra một đơn", (mot["don"], hai.get("da_co")), (hai["don"], 1))
	po = frappe.get_doc("Purchase Order", mot["don"])
	la("đơn nháp, thuế theo lựa chọn", (po.docstatus, _so(po)), (0, (250000, 0, 250000, 0)))
	la("giữ tên hàng trên báo giá", po.items[0].get(O_HANG), "Hộp ghi trên báo giá")
	bg.them_ho_so(po.name, json.dumps([_tep("scan0007.pdf")]), "hop-dong")
	hs = th.tep_cua("Purchase Order", po.name)
	la("loại giấy", [t["loai"] for t in hs], ["bao-gia", "hop-dong"])
	dt = th.gon(po.supplier_name, th.DAI_DOI_TAC)
	la("tên hồ sơ", [t["ten"] for t in hs], ["%s_bao-gia_%s_1.pdf" % (po.name, dt), "%s_hop-dong_%s_1.pdf" % (po.name, dt)])
	la("tên gốc còn nguyên", "scan0007" in hs[1]["goc"], True)
	th.mo(hs[1]["tep"])
	la("tải về đúng tên", (frappe.local.response.filename, frappe.local.response.filecontent[:4]), (hs[1]["ten"], b"%PDF"))
	import zipfile
	bg.tai_bo(po.name)
	la("cả bộ", zipfile.ZipFile(io.BytesIO(frappe.local.response.filecontent)).namelist(), [t["ten"] for t in hs])
	for k in ("filename", "filecontent", "type", "display_content_as"):
		frappe.local.response.pop(k, None)


@ca("v1056 thật: món tặng giá 0 đ trên báo giá, mã đã từng mua: xem thử và lưu ra cùng một tổng, giá vẫn 0; lưu lại vẫn 0")
def _gia_khong():
	from vagabond import gia_don_mua

	w = _the_gioi()
	mon = _dung(w, 8, 8)
	d = {"ncc": w.ncc, "ngay_can": str(add_days(today(), 3)), "thue": tm.KCT, "gom": 0, "tep": [{"url": _tep(), "loai": "bao-gia"}],
		"mon": [{"viet": "Hộp", "ma": mon[0], "dvt": w.dvt, "sl": 1, "gia": 100000}, {"viet": "Mẫu tặng", "ma": mon[1], "dvt": w.dvt, "sl": 1, "gia": 0}]}
	lan = [{"ncc": w.ncc, "ngay": today(), "luc": "1", "hd": "HD-GIA", "gia": 30000}]
	with patch.object(gia_don_mua, "_lan_mua", lambda ma, cty: {m: lan for m in ma}):
		x = bg.xem_thu(json.dumps(d))
		la("xem thử", x["tong"], 100000)
		po = frappe.get_doc("Purchase Order", bg.luu(json.dumps(dict(d, tong_xem=x["tong"])))["don"])
		la("đã lưu", (_so(po), po.items[1].rate), ((100000, 0, 100000, 0), 0))
		_chon(po, "10%")
		la("đổi thuế rồi vẫn 0", (_so(po), po.items[1].rate), ((100000, 10000, 110000, 1), 0))


@ca("v1058 thật: nhà cung cấp giao dư trên đơn KCT, đơn nhiều mức, đơn giá đã gồm VAT: phần dư theo đúng lựa chọn thuế và giá của đơn gốc, món tặng vẫn 0 đ")
def _giao_du():
	from vagabond import gia_don_mua, nhan_du
	from vagabond.mua_hang import xem_po

	w = _the_gioi()
	mon = _dung(w, 8, 8)
	lan = [{"ncc": w.ncc, "ngay": today(), "luc": "1", "hd": "HD-GIA", "gia": 30000}]
	with _han(getdate(add_days(today(), -1))):
		for chon, dong, gom, mong in ((tm.KCT, (), 0, (100000, 0, 100000, 0)), (tm.NHIEU, (tm.KCT, "8%"), 0, (100000, 0, 100000, 1)),
				("8%", (), 1, (90909, 9091, 100000, 1))):
			po = _po(w, mon, today())
			po.items[1].rate = po.items[1].price_list_rate = 0
			po.save(ignore_permissions=True)
			_chon(po, chon, *dong, gom=gom)
			bg.xac_nhan(po.name)
			with patch.object(gia_don_mua, "_lan_mua", lambda ma, cty: {m: lan for m in ma}):
				du = frappe.get_doc("Purchase Order", nhan_du.soan_don(po.name, {r.name: {"sl": r.qty, "hsd": ""} for r in po.items}, "PNK-GIA-1058"))
			nen._DA_TAO.append(("Purchase Order", du.name))
			la(chon + ": phần dư", (_so(du), flt(du.items[1].rate)), (mong, 0.0))
			la(chon + ": lựa chọn chép sang", (du.get(tm.O_CHON), [d.get(tm.O_DONG) or "" for d in du.items]), (chon, list(dong) or ["", ""]))
			dung("màn đơn nhận ra phần giao dư", bool(xem_po(du.name)["giao_du"]))
			dung("không xác nhận riêng, bỏ qua bước nhập kho", "Nhập kho phần dư" in _loi(lambda: bg.xac_nhan(du.name)))
			la("đơn vẫn nháp", frappe.db.get_value("Purchase Order", du.name, "docstatus"), 0)


@ca("v1056 thật: người không thuộc Thu mua không soạn, không xem thử, không đổi thuế, không xác nhận, không tải hồ sơ được")
def _quyen():
	def cam(*_a, **_k):
		raise frappe.PermissionError("không có quyền")
	with patch.object(bg, "chan_neu_khong_thu_mua", cam):
		for ten, viec in (("đọc", lambda: bg.doc_bao_gia("[]")), ("kết quả", lambda: bg.ket_qua("x")), ("tìm món", lambda: bg.tim_mon("a")), ("đơn vị", lambda: bg.mon_da_chon("x")),
				("xem thử", lambda: bg.xem_thu("{}")), ("lưu", lambda: bg.luu("{}")), ("đổi thuế", lambda: bg.doi_thue("x", "8%")), ("xác nhận", lambda: bg.xac_nhan("x")),
				("thêm hồ sơ", lambda: bg.them_ho_so("x", "[]")), ("tải bộ", lambda: bg.tai_bo("x"))):
			la(ten, _loi(viec), "không có quyền")


@ca("v1056 thật: tệp gắn thẳng vào chứng từ có tên ngay; tệp cũ gắn bằng tay thì nhịp quét đặt tên; hồ sơ nhân sự không bị đổi; hai dòng tệp chung một đường dẫn không lẫn tên")
def _ten():
	w = _the_gioi()
	po = _po(w, _dung(w, 8), today())
	f = _luu(frappe.get_doc({"doctype": "File", "file_name": "IMG_1.jpg", "content": _anh(), "is_private": 1,
		"attached_to_doctype": "Purchase Order", "attached_to_name": po.name}))
	ten = lambda n: frappe.db.get_value("File", n, th.O_TEN) or ""  # noqa: E731
	dung("có tên ngay", ten(f.name).startswith(po.name + "_anh_") and ten(f.name).endswith(".jpg"))
	treo = _luu(frappe.get_doc({"doctype": "File", "file_name": "cu.pdf", "content": _pdf(), "is_private": 1}))
	la("tệp treo chưa có tên", ten(treo.name), "")
	frappe.db.set_value("File", treo.name, {"attached_to_doctype": "Purchase Order", "attached_to_name": po.name})
	la("quét đúng tệp của ca, lần hai không còn gì", (th.quet([treo.name]), th.quet([treo.name])), (1, 0))
	dung("tệp cũ có tên", ten(treo.name).startswith(po.name + "_chung-tu_"))
	hai = _po(w, _dung(w, 8), today())
	g = frappe.get_doc({"doctype": "File", "file_name": "cu.pdf", "file_url": treo.file_url, "is_private": 1,
		"attached_to_doctype": "Purchase Order", "attached_to_name": hai.name})
	g.flags.copy_from_existing_file = True
	_luu(g)
	la("mỗi đơn thấy tên của mình", [th.tep_cua("Purchase Order", p.name)[-1]["ten"].split("_")[0] for p in (po, hai)], [po.name, hai.name])
	dung("hai dòng hai tên", ten(g.name) != ten(treo.name))
	la("hồ sơ nhân sự không thuộc diện", "Employee" in th.DOCTYPE_BO and "Vagabond Ho So Nhan Su" in th.DOCTYPE_BO, True)
