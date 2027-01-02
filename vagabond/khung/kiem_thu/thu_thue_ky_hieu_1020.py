"""v1020: thuế bán ra 8% hay 10% và ký hiệu hoá đơn theo NGÀY.

Chị Dung (kế toán) 24/12/2026: từ 0h 01/01/2027 đổi 8% sang 10%, ký hiệu
1C26... sang 1C27.... Ca chốt những chỗ hay sai lúc giao năm: tờ 31/12 xử trễ,
khách trả hàng của tờ năm cũ, gia hạn sát ngày, số hoá đơn đánh lại từ 1.
Bench đối chiếu sổ cái ở kiem_that/thu_thue_ky_hieu_1020.py.
"""
import ast
import datetime
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch

from vagabond import doi_soat_hddt_ra as ds, hddt_bu, hddt_cho_xuat as cx, minvoice_an_toan as at
from vagabond import minvoice_kich_ban as kb, thue_ban_ra as tb
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_minvoice_227 import To, ban_goc, nen_script

HAN = datetime.date(2026, 12, 31)


@ca("v1020 mức thuế: hết ngày 31/12 còn 8, 0h 01/01 là 10; 0, 5, 10 và không chịu thuế giữ nguyên")
def _muc():
	for ngay, mong in (("2026-12-31", 8), ("2026-12-31 23:59:59", 8), (datetime.datetime(2026, 12, 31, 23, 59), 8),
			("2027-01-01", 10), (datetime.datetime(2027, 1, 1, 0, 0), 10), ("2027-02-28", 10), (None, 8), ("hong", 8)):
		la("mức 8 ngày %s" % ngay, tb.doi_muc(8, tb.het_8(ngay, HAN)), mong)
	for m in (0, 5, 10, "N/A", None):
		la("mức %s không đổi" % m, tb.doi_muc(m, True), m)


@ca("v1020 hạn 8%: trống, hỏng hay lùi trước hạn luật thì theo 31/12/2026; gia hạn thì theo ngày mới")
def _han():
	for v in (None, "", "sai", "2026-06-30", "2026-12-31"):
		la("hạn %r" % v, tb.han_hop_le(v), HAN)
	la("gia hạn", tb.han_hop_le("2027-06-30"), datetime.date(2027, 6, 30))
	la("trong thời gian gia hạn", tb.het_8("2027-06-30", tb.han_hop_le("2027-06-30")), False)
	la("hết gia hạn", tb.het_8("2027-07-01", tb.han_hop_le("2027-06-30")), True)


@ca("v1020 dòng thuế đầu phiếu: đổi được hai chiều, dòng 10% người khai không bị hạ")
def _dong():
	la("8 sang 10 nhớ gốc", tb.doi_dong_thue(8, 0, True), (10.0, 8.0))
	la("tính lại không đổi thêm", tb.doi_dong_thue(10, 8, True), (10.0, 8.0))
	la("lùi ngày hay gia hạn thì về 8", tb.doi_dong_thue(10, 8, False), (8.0, 0.0))
	la("10 người khai, trước hạn", tb.doi_dong_thue(10, 0, False), (10.0, 0.0))
	la("10 người khai, sau hạn", tb.doi_dong_thue(10, 0, True), (10.0, 0.0))
	la("người sửa sang 5 thì quên gốc", tb.doi_dong_thue(5, 8, False), (5.0, 0.0))
	la("mô tả", tb.doi_chu("VAT 8% - TV", 8, 10), "VAT 10% - TV")
	la("không đụng 18% hay 0,8%", tb.doi_chu("18% 0,8%", 8, 10), "18% 0,8%")
	la("bảng món", json.loads(tb.doi_bang_mon('{"33311": 8.0, "1331": 5}', True)), {"33311": 10.0, "1331": 5})
	la("chưa tới hạn thì nguyên chuỗi", tb.doi_bang_mon('{"33311": 8.0}', False), '{"33311": 8.0}')


class _Dong(dict):
	meta = NS(has_field=lambda f: True)

	def __getattr__(self, k):
		return self.get(k)

	def __setattr__(self, k, v):
		self[k] = v

	def set(self, k, v):
		self[k] = v


def _phieu(**them):
	return _Dong(dict({"doctype": "Sales Invoice", "docstatus": 0,
		"items": [_Dong(item_tax_rate='{"33311": 8.0}'), _Dong(item_tax_rate='{"33311": 0}')],
		"taxes": [_Dong(charge_type="On Net Total", rate=8, description="VAT 8%")]}, **them))


def _dat(doc, han=HAN, goc=0):
	fr = NS(db=NS(get_value=lambda *a, **k: goc))
	with patch.dict(sys.modules, {"frappe": fr}), patch.object(tb, "han_8", lambda: han):
		tb.dat_dong(doc, tb.dat_dau(doc))
	return json.loads(doc["items"][0].item_tax_rate)["33311"], doc["taxes"][0].rate, doc.get("vgb_thue_10")


@ca("v1020 chứng từ: theo ngày bán, phiếu đặt theo ngày giao, trả hàng theo tờ gốc, đã ghi sổ thì đứng yên")
def _chung_tu():
	la("bán 31/12", _dat(_phieu(posting_date="2026-12-31")), (8.0, 8, 0))
	d = _phieu(posting_date="2027-01-01")
	la("bán 01/01", _dat(d), (10.0, 10.0, 1))
	la("món 0% giữ 0", json.loads(d["items"][1].item_tax_rate)["33311"], 0)
	la("chữ trên dòng thuế", d["taxes"][0].description, "VAT 10%")
	# Lõi nạp lại 8 từ mẫu món ở mỗi lượt tính; đầu phiếu thì còn số cũ.
	d["posting_date"] = "2026-12-31"
	d["items"][0].item_tax_rate = '{"33311": 8.0}'
	la("lùi về 31/12", _dat(d), (8.0, 8.0, 0))
	la("chữ trở lại", d["taxes"][0].description, "VAT 8%")
	la("đặt tháng 12 giao 02/01", _dat(_phieu(doctype="Sales Order", transaction_date="2026-12-20", delivery_date="2027-01-02")), (10.0, 10.0, 1))
	la("đặt và giao tháng 12", _dat(_phieu(doctype="Sales Order", transaction_date="2026-12-20", delivery_date="2026-12-31")), (8.0, 8, 0))
	la("trả hàng tờ 2026 trong 2027", _dat(_phieu(posting_date="2027-01-05", is_return=1, return_against="X"), goc=0), (8.0, 8, 0))
	la("trả hàng tờ 2027", _dat(_phieu(posting_date="2027-01-05", is_return=1, return_against="X"), goc=1), (10.0, 10.0, 1))
	la("điều chỉnh tăng tờ 2026", _dat(_phieu(posting_date="2027-01-05", is_debit_note=1, return_against="X"), goc=0), (8.0, 8, 0))
	la("đã ghi sổ 8%, tính lại sau hạn", _dat(_phieu(posting_date="2027-01-05", docstatus=1)), (8.0, 8, 0))
	la("đã ghi sổ 10%, sau đó mới gia hạn", _dat(_phieu(posting_date="2027-01-05", docstatus=1, vgb_thue_10=1), datetime.date(2027, 6, 30)), (10.0, 10.0, 1))
	x = _phieu(posting_date="2027-01-05", docstatus=1)
	x["_action"] = "submit"
	la("đang ghi sổ thì tính theo ngày", _dat(x), (10.0, 10.0, 1))
	la("được gia hạn trước khi ghi", _dat(_phieu(posting_date="2027-01-05"), datetime.date(2027, 6, 30)), (8.0, 8, 0))


@ca("v1020 ký hiệu: hai số năm theo ngày lập, hai chiều; chuỗi lạ giữ nguyên; dải Fabi không lẫn")
def _ky_hieu():
	for k, ngay, mong in (("1C26MPV", "2026-12-31", "1C26MPV"), ("1C26MPV", "2027-01-01", "1C27MPV"),
			("1C27MPV", "2026-12-31", "1C26MPV"), ("C26MPV", "2027-01-01", "C27MPV"), ("1C26MPV", "2028-02-29", "1C28MPV"),
			("THU", "2027-01-01", "THU"), ("", "2027-01-01", ""), ("1C26MPV", None, "1C26MPV")):
		la("%s ngày %s" % (k, ngay), tb.ky_hieu_theo_ngay(k, ngay), mong)
	la("cùng dải khác năm", tb.cung_dai("C27MPV", "1C26MPV"), True)
	la("khác dải", tb.cung_dai("C26MVO", "1C26MPV"), False)
	la("rỗng không là dải nào", tb.cung_dai("", ""), False)
	la("m-invoice có dải", tb.xet_ky_hieu(["1C26MPV", "1C27MPV"], "1C27MPV"), True)
	la("m-invoice chưa mở dải", tb.xet_ky_hieu(["1C26MPV", "1C27MVO"], "1C27MPV"), False)


def _goi(kh="1C26MPV"):
	return {"data": [{"inv_invoiceSeries": kh, "inv_invoiceIssuedDate": "", "inv_TotalAmount": 110000,
		"inv_TotalAmountWithoutVat": 101852, "inv_vatAmount": 8148, "details": [{"data": [{"inv_itemName": "Bánh A",
		"ma_thue": 8, "inv_quantity": 2, "inv_unitPrice": 50926, "inv_TotalAmountWithoutVat": 101852, "inv_vatAmount": 8148,
		"inv_TotalAmount": 110000}]}]}]}


@ca("v1020 gói gửi m-invoice: tờ 31/12 kéo ngày lập sang 01/01 mang 8% và ký hiệu 27; tiền khách trả không đổi")
def _goi_gui():
	def gui(**si):
		d = at.chuan_goi(dict({"name": "SI-1"}, **si), _goi())["data"][0]
		m = d["details"][0]["data"][0]
		return (d["inv_invoiceSeries"], m["ma_thue"], d["inv_TotalAmountWithoutVat"], d["inv_vatAmount"], m["inv_TotalAmount"])
	la("31/12 xuất đúng ngày, kể cả sau 0h", gui(posting_date="2026-12-31", vgb_hddt_ngay_xuat="2026-12-31"), ("1C26MPV", 8, 101852, 8148, 110000))
	la("31/12 kéo sang 01/01", gui(posting_date="2026-12-31", vgb_hddt_ngay_xuat="2027-01-01"), ("1C27MPV", 8, 101852, 8148, 110000))
	la("bán 01/01", gui(posting_date="2027-01-01", vgb_thue_10=1), ("1C27MPV", 10, 100000, 10000, 110000))


@ca("v1020 kịch bản phát hành: ghi lên đơn ký hiệu của đúng tờ đã gửi, không phải ký hiệu trong Cài đặt")
def _kich_ban():
	def chay(goi_kiem):
		si = To(name="SI-1", docstatus=1, grand_total=110000, posting_date="2027-01-01", items=[To(item_code="A", item_name="Bánh A", uom="Cái", qty=1, amount=110000)])
		f = nen_script(si)
		f.make_post_request = lambda url, **kw: {"token": "t"} if "Login" in url else {"code": "00", "ok": True,
			"data": {"inv_invoiceAuth_id": "ID-1", "inv_invoiceNumber": "1"}}
		f.make_get_request = lambda *a, **k: {}
		def goi(ten, **kw):
			if ten.endswith("kiem_goi"):
				g = kw["goi"]
				g["data"][0]["inv_invoiceSeries"] = goi_kiem
				return g
			return at.phan_loai_phan_hoi_thuan(kw.get("phan_hoi"), kw.get("loi"))
		f.call = goi
		exec(compile(kb.sua_phat_hanh(ban_goc("phat_hanh")), "phat-hanh", "exec"), {"frappe": f, "json": json})
		return si.get("custom_hddt_so"), si.get("custom_hddt_ky_hieu")
	la("tờ đầu năm mới", chay("1C27MPV"), ("1", "1C27MPV"))
	la("tờ năm cũ xuất trễ", chay("1C26MPV"), ("1", "1C26MPV"))
	la("bản v454 đang chạy trên site được nhận ra", kb.BAM_BAN_CU["phat_hanh"].get(
		"b89c49135a6c77179044551aab5e32618a4bcb8dc617eb78dcf6032b6c0bfafb"), "v454")


@ca("v1020 bản vá: kịch bản trên site lạ thì ghi nhật ký rồi đi tiếp, không làm ngã lượt cập nhật")
def _ban_va():
	from vagabond.patches import minvoice_v1020 as p
	vet = []
	f = NS(db=NS(savepoint=lambda t: vet.append("luu"), rollback=lambda save_point: vet.append("lui")),
		get_traceback=lambda: "loi", clear_messages=lambda: None, log_error=lambda *a: vet.append("log"))
	def nem():
		raise ValueError("kịch bản lạ")
	with patch.object(p, "frappe", f), patch.object(kb, "dong_bo", nem):
		p.execute()
	la("lùi rồi ghi nhật ký", vet, ["luu", "lui", "log"])
	vet[:] = []
	with patch.object(p, "frappe", f), patch.object(kb, "dong_bo", lambda: vet.append("va")):
		p.execute()
	la("đúng bản thì vá", vet, ["luu", "va"])


@ca("v1020 thứ tự ngày: tờ 01/01 dải mới không đóng cửa của 31/12; các ngày khác giữ luật cũ")
def _cua():
	for ngay, moi, mong in (("2026-12-31", "2027-01-01", True), ("2026-12-30", "2027-01-01", False),
			("2026-12-30", "2026-12-31", False), ("2026-12-31", "2026-12-31", True), ("2027-01-01", "2027-01-02", False),
			("2027-01-01", "2026-12-31", True), ("2026-12-31", None, True)):
		la("cửa %s khi mới nhất %s" % (ngay, moi), cx.cua_minvoice_con_mo(ngay, moi), mong)
	la("đề xuất giữ đúng ngày bán", cx.che_do_de_xuat("2026-12-31", "2027-01-01", "2027-01-01"), "giu_ngay")
	la("quá hạn ký gửi thì vẫn kéo", cx.che_do_de_xuat("2026-12-31", "2027-01-02", "2027-01-01"), "keo")
	la("nhịp bù mỗi giờ sáng 01/01", hddt_bu.ngay_duoc_bu("2027-01-01", "2027-01-01"), [HAN])
	la("nhịp bù ngày thường", hddt_bu.ngay_duoc_bu("2027-01-03", "2027-01-03"), [])


def _to(so_hd, ngay, kh, **them):
	return dict({"name": "T-%s-%s" % (kh, so_hd), "so_hd": so_hd, "ngay_lap": ngay, "ky_hieu": kh, "trang_thai": "Gốc", "hd_goc": "",
		"mst_doi_tac": ""}, **them)


def _don(ten, so_hd, ngay, kh=""):
	return {"name": ten, "custom_hddt_so": so_hd, "posting_date": ngay, "custom_hddt_ky_hieu": kh}


@ca("v1020 đối soát: số hoá đơn đánh lại từ 1, đơn năm cũ thiếu ký hiệu không nhận nhầm tờ năm mới")
def _doi_soat():
	don = [_don("CU", "5", "2026-02-01")]
	la("tờ 27 số 5 không thuộc đơn 2026", ds.phan_loai([_to("5", "2027-01-01", "C27MPV")], don)["T-C27MPV-5"]["loai"], ds.LOAI_TAO_TAY)
	la("tờ 26 số 5 vẫn nối như cũ", ds.phan_loai([_to("5", "2026-02-01", "C26MPV")], don)["T-C26MPV-5"]["don"], "CU")
	don.append(_don("MOI", "5", "2027-01-01", "1C27MPV"))
	la("đúng đơn khi hai năm trùng số", ds.phan_loai([_to("5", "2027-01-01", "C27MPV")], don)["T-C27MPV-5"]["don"], "MOI")
	la("nối lúc kéo về", ds.chon_don_duy_nhat([_don("CU", "5", "2026-02-01")], "C27MPV"), "")
	la("nối lúc kéo về, cùng năm", ds.chon_don_duy_nhat([_don("CU", "5", "2026-02-01")], "C26MPV"), "CU")
	thay = _to("9", "2027-01-05", "C27MPV", trang_thai="Thay thế", hd_goc="KH C27MPV - So 5 - Ngay 01/01/2027")
	la("tờ thay thế không ghi vào đơn năm cũ", ds.ke_hoach_thay_the([thay], [_don("CU", "5", "2026-02-01")])[0], [])


@ca("v1020 đối soát: tờ thay thế sang năm sau ghi đúng ký hiệu của chính nó, chạy lại không báo xung đột")
def _thay_xuyen_nam():
	def thay(so_hd, ngay, kh, goc):
		return _to(so_hd, ngay, kh, trang_thai="Thay thế", hd_goc="KH %s - So %s - Ngay 01/01/2027" % goc)
	t1 = thay("5", "2027-01-05", "C27MPV", ("C26MPV", "100"))
	t2 = thay("9", "2027-01-06", "C27MPV", ("C27MPV", "5"))
	d = _don("CU", "100", "2026-12-30", "1C26MPV")
	viec, xung = ds.ke_hoach_thay_the([t1], [d])
	la("ghi tờ năm 2027", ([v["moi"] for v in viec], xung), (["1C27MPV 5"], []))
	d["custom_hddt_thay_the"] = viec[0]["moi"]
	la("chạy lại đứng yên", ds.ke_hoach_thay_the([t1], [d]), ([], []))
	la("đời sau thay tiếp", [(v["cu"], v["moi"]) for v in ds.ke_hoach_thay_the([t1, t2], [d])[0]], [("1C27MPV 5", "1C27MPV 9")])
	la("bảng đối soát nối đúng đơn", ds.phan_loai([t1], [d])["T-C27MPV-5"]["don"], "CU")
	la("cùng năm giữ như cũ", [v["moi"] for v in ds.ke_hoach_thay_the([thay("101", "2026-12-31", "C26MPV", ("C26MPV", "100"))],
		[_don("CU", "100", "2026-12-30", "1C26MPV")])[0]], ["1C26MPV 101"])
	la("đơn thiếu ký hiệu", [v["moi"] for v in ds.ke_hoach_thay_the([t1], [_don("CU", "100", "2026-12-30")])[0]], ["C27MPV 5"])
	la("tờ đã có số mẫu", ds.ky_hieu_ghi_thay("1C26MPV", "1C27MPV"), "1C27MPV")
	la("cùng năm giữ nguyên cách đơn ghi", ds.ky_hieu_ghi_thay("C26MPV", "1C26MPV"), "C26MPV")


@ca("v1020 nối tay: cộng đủ tờ gốc 2026 và tờ thay 2027, không vơ tờ trùng số khác năm")
def _cong_to_xuyen_nam():
	class R(dict):
		__getattr__ = dict.get
	to = [_to("100", "2026-12-30", "C26MPV"), _to("5", "2027-01-05", "C27MPV"), _to("5", "2026-01-02", "C26MPV"),
		_to("100", "2027-02-01", "C27MPV"), _to("5", "2027-01-05", "C27MVO")]
	def lay(dt, filters=None, **k):
		return [R(t) for t in to if t["so_hd"] in filters["so_hd"][1]] if "so_hd" in filters else []
	def ten(thay_the, kh="1C26MPV"):
		d = R(_don("CU", "100", "2026-12-30", kh), custom_hddt_thay_the=thay_the)
		with patch.object(ds, "frappe", NS(get_all=lay)):
			return sorted(t["name"] for t in ds._to_cua_don(d, "1C27MPV"))
	la("đủ hai tờ", ten("1C27MPV 5"), ["T-C26MPV-100", "T-C27MPV-5"])
	la("đơn thiếu ký hiệu", ten("1C27MPV 5", ""), ["T-C26MPV-100", "T-C27MPV-5"])
	la("ký hiệu gõ tay khác dải vẫn theo đơn", ten("C26TVP 5"), ["T-C26MPV-100", "T-C26MPV-5"])
	la("chưa có tờ thay", ten(""), ["T-C26MPV-100"])


@ca("v1020 đối soát: khoảng ngày bắc qua giao năm đọc đủ hai ký hiệu, vẫn loại dải Fabi")
def _doi_soat_doc():
	to = [_to("30000", "2026-12-31", "C26MPV"), _to("1", "2027-01-01", "C27MPV"), _to("7", "2027-01-01", "C27MVO")]
	class R(dict):
		__getattr__ = dict.get
	f = NS(get_all=lambda dt, **k: [R(t) for t in to] if dt == ds.DT_TO and "ngay_lap" in (k.get("filters") or {}) else [],
		db=NS(get_single_value=lambda *a: "1C26MPV"))
	ngay = lambda v: tb.doc_ngay(v)
	with patch.object(ds, "frappe", f), patch.object(ds, "getdate", ngay), \
			patch.object(ds, "add_days", lambda d, n: ngay(d) + datetime.timedelta(days=n)):
		ra = ds.doc("2026-12-31", "2027-01-01")[0]
	la("hai tờ của tiệm", [t["ky_hieu"] for t in ra], ["C26MPV", "C27MPV"])


@ca("v1020 màn Cuối ngày: hiện mức và ký hiệu, gửi ngày hết 8% khi lưu, kiểm dải mới")
def _man():
	r = subprocess.run(["node", str(Path(__file__).parent / "hanh_vi" / "thue_ky_hieu_1020.js")], capture_output=True, text=True, timeout=60)
	dung("hành vi màn: " + (r.stdout + r.stderr)[-600:], r.returncode == 0)


@ca("v1020 nút xuất tay từng đơn (Codex PR 998): gói theo mức đã ghi trên chứng từ, không suy lại từ ngày hay Cài đặt")
def _xuat_tay():
	from vagabond import hoa_don_vat
	# Chạy đúng thân hàm trong ban_hang.py; tệp đó cần requests mà CI không có.
	tep = Path(at.__file__).with_name("ban_hang.py")
	cay = ast.parse(tep.read_text(encoding="utf-8"))
	cay.body = [n for n in cay.body if isinstance(n, ast.FunctionDef) and n.name in ("_tach_thue", "xuat_hoa_don_dien_tu")]
	ma = compile(cay, str(tep), "exec")

	def xuat(han=HAN, **si):
		si = To(**dict({"name": "SI-1", "docstatus": 1, "grand_total": 110000, "vgb_xhd_ten": "Bán cho người tiêu dùng",
			"vgb_xhd_mst": "", "vgb_xhd_dia_chi": "", "vgb_xhd_email": "", "vgb_pt_thanh_toan": "Tiền mặt", "custom_pancake_display_id": "",
			"items": [To(item_code="A", item_name="Bánh A", uom="Cái", qty=1, amount=110000)]}, **si))
		gui = []
		def post(url, json=None, **kw):
			gui.append(json["data"][0])
			return NS(raise_for_status=lambda: None, json=lambda: {"code": "00", "ok": True,
				"data": {"inv_invoiceAuth_id": "ID-1", "inv_invoiceNumber": "1"}})
		f = NS(get_doc=lambda *a, **k: si, whitelist=lambda *a, **k: (lambda h: h), db=NS(set_value=lambda *a, **k: None, commit=lambda: None))
		g = {"frappe": f, "flt": lambda x: float(x or 0), "cint": lambda x: int(x or 0), "requests": NS(post=post), "hoa_don_vat": hoa_don_vat,
			"thue_ban_ra": tb, "noi_bo": NS(chan_hoa_don_dien_tu=lambda s: None), "pt_thanh_toan": NS(ma_minvoice=lambda x: "TM"),
			"_kiem_quyen_doc_luu_don": lambda: None, "_yeu_cau_xhd_dung_don": lambda m: None, "_chuan_mst": lambda x: "",
			"cfg": lambda: NS(minvoice_ma_thue=8, minvoice_series="1C26THU"), "_minvoice_login": lambda c: ("https://thu.invalid", "t")}
		exec(ma, g)
		with patch.object(at, "da_gui", lambda s: 0), patch.object(tb, "han_8", lambda: han), \
				patch.object(at, "kiem_goi", lambda p, goi, giu_cho=0: at.chuan_goi(si, goi)):
			g["xuat_hoa_don_dien_tu"]("SI-1")
		d = gui[0]
		return d["details"][0]["data"][0]["ma_thue"], d["inv_vatAmount"], d["inv_TotalAmount"]
	la("điều chỉnh tăng năm 2027 của tờ 2026", xuat(posting_date="2027-01-05", is_debit_note=1, vgb_thue_10=0), (8, 8148, 110000))
	la("bán 05/01", xuat(posting_date="2027-01-05", vgb_thue_10=1), (10, 10000, 110000))
	la("ghi sổ 10% rồi mới có gia hạn", xuat(datetime.date(2027, 6, 30), posting_date="2027-01-05", vgb_thue_10=1), (10, 10000, 110000))
	la("ghi sổ 8% lúc còn gia hạn, sau đó đổi hạn", xuat(posting_date="2027-01-05", vgb_thue_10=0), (8, 8148, 110000))
