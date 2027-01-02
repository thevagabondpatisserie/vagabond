"""Ca bench v1060: Cổng nhà cung cấp trên ERPNext thật. Đăng nhập bắt buộc, công ty này không đọc được công ty khác;
trả lời đơn mua, thanh toán, lịch nghỉ, quà.

Nhà cung cấp, liên hệ, đơn mua, hoá đơn, chương trình quà đều do ca tạo (tên KT1060), không đọc hay sửa bản ghi thật.
Thư và Zalo bị thay bằng bản ghi lại, không gửi ra ngoài.
"""
import json
import re
import uuid
from unittest.mock import patch

import frappe
from frappe.utils import add_days, flt, nowdate

from vagabond import cong_ncc as cn
from vagabond import cong_ncc_muc as cm
from vagabond import cong_ncc_muc_thuan as m
from vagabond import doi_chieu_ncc as dc
from vagabond import don_mua_cho, mua_hang, ncc_tra_loi
from vagabond import xac_minh_ncc as xm
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.gram_bom_252 import _kho_rieng
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_doi_chieu_ncc_977 import _bi_chan, _goi, _ngoai, _nguoi, _nho, _so_cai
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _hoa_don_mua
from vagabond.khung.kiem_that.thu_ma_cap_so import _mon_thu
from vagabond.khung.kiem_that.thu_tra_thieu_639 import _luu


def _mst():
	return "99%08d" % (uuid.uuid4().int % 100000000)


def _ncc(ten, email="", mst=""):
	n = _luu(frappe.get_doc({"doctype": "Supplier", "supplier_name": "KT1060 %s %s" % (ten, frappe.generate_hash(length=6)), "tax_id": mst,
		"supplier_group": frappe.db.get_value("Supplier Group", {"is_group": 0}, "name"), "supplier_type": "Company"})).name
	return (n, _lien_he(n, email)) if email else (n, None)


def _lien_he(ncc, email):
	return _luu(frappe.get_doc({"doctype": "Contact", "first_name": "KT1060 " + frappe.generate_hash(length=6), "links": [{"link_doctype": "Supplier", "link_name": ncc}],
		"email_ids": [{"email_id": email, "is_primary": 1}]})).name


def _email(ten):
	return "%s-%s@ncc.invalid" % (ten, frappe.generate_hash(length=8))


def _don(ncc, sl=10, hen=3, ghi_so=True):
	kho, _tk = _kho_rieng(cong_ty(), "1060" + frappe.generate_hash(length=4))
	po = _luu(frappe.get_doc(dict(doctype="Purchase Order", company=cong_ty(), supplier=ncc, currency="VND", conversion_rate=1, transaction_date=nowdate(), schedule_date=add_days(nowdate(), hen),
		items=[dict(item_code=_mon_thu("KT1060-" + uuid.uuid4().hex[:8]), qty=sl, rate=1000, warehouse=kho, schedule_date=add_days(nowdate(), hen))])))
	if ghi_so:
		po.submit()
	return po


def _dang_nhap(thu, email):
	"""Đúng đường thật: xin mã, đọc mã trong thư, đổi mã lấy phiên. {nhà cung cấp trên cổng: mã phiên}"""
	thu.clear()
	if not cn.phat_ma_vao(email):
		return {}
	la("thư mã tới đúng email, đúng banner đăng nhập", (thu[-1]["recipients"], "banner-dang_nhap_cong_ncc.png" in thu[-1]["message"], "doi_chieu_cong_no" in thu[-1]["message"]), ([email], True, False))
	so = re.search(r">(\d{6})<", thu[-1]["message"]).group(1)
	ra = {}
	for x in _goi(cn.vao, email=email, ma_so=so)["ds"]:
		nen._DA_TAO.append((dc.DT_CONG, x["cong"]))
		ra[frappe.db.get_value(dc.DT_CONG, x["cong"], "ncc")] = x["ma"]
	return ra


@ca("v1060 thật: đăng nhập bằng mã chỉ thấy đúng công ty mình; mọi mục từ chối đơn của công ty khác; đơn nháp không lộ; đổi email hồ sơ, đăng xuất mọi máy là hết vào")
def _dung_cong_ty():
	ea, eb = _email("a"), _email("b")
	a, lh_a = _ncc("Bơ Mẫu", ea, _mst())
	b = _ncc("Bột Mẫu", eb, _mst())[0]
	po_a, po_b, nhap = _don(a), _don(b), _don(a, ghi_so=False)
	hd_a, hd_b = _hoa_don_mua(1000000, a), _hoa_don_mua(7000000, b)
	with _ngoai() as (thu, tin):
		pa, pb = _dang_nhap(thu, ea), _dang_nhap(thu, eb)
		la("mỗi email đúng một công ty", (list(pa), list(pb)), ([a], [b]))
		ma = pa[a]
		truoc = frappe.session.user
		frappe.set_user("Guest")
		try:
			la("mở cổng đúng tên", (_goi(cm.tong, ma=ma)["ten"], _goi(cm.tong, ma=ma)["cho"]), (frappe.db.get_value("Supplier", a, "supplier_name"), 1))
			la("chỉ đơn đã duyệt của mình", [x["name"] for x in _goi(cm.don, ma=ma)["ds"]], [po_a.name])
			la("chỉ hoá đơn của mình", [x["ma"] for x in _goi(cm.thanh_toan, ma=ma)["ds"]], [hd_a.name])
			dung("không câu trả lời nào có tên, đơn, hoá đơn của công ty kia", not any(x in json.dumps([_goi(h, ma=ma) for h in (cm.tong, cm.don, cm.thanh_toan, cn.du_lieu)], ensure_ascii=False, default=str) for x in (b, po_b.name, hd_b.name, hd_b.bill_no, nhap.name)))
			for don in (po_b.name, nhap.name, "la-dau", None):
				la("tải đơn %s" % don, _goi(cm.tai_don, ma=ma, don=don), cn.KHONG_THAY)
				la("trả lời đơn %s" % don, _goi(cm.tra_loi, ma=ma, don=don, dau="x", loai="nhan", ten_nguoi="Kẻ lạ"), cn.KHONG_THAY)
			cong_a = ma.split("-")[0]
			for x in (cong_a, pb[b].split("-")[0] + ma[len(cong_a):], None):
				for h in (cm.tong, cm.don, cm.thanh_toan, cm.luu_lich, cn.du_lieu, cn.dang_xuat):
					la("%s bằng mã không phải phiên" % h.__name__, _goi(h, ma=x), cn.LINK_SAI)
			# Máy bench không có máy chủ web cho wkhtmltopdf lấy ảnh: dựng tờ và quyền in chạy thật, chỉ thay bước đổi ra PDF.
			to = []
			with patch("frappe.utils.pdf.get_pdf", lambda html, *a, **k: to.append(html) or b"%PDF-1.4 thu"):
				k = _goi(cm.tai_don, ma=ma, don=po_a.name)
			la("tờ đơn của mình tải được, đúng đơn", (k["tep"][:5], k["ten"], len(to), po_a.name in to[0]), ("JVBER", "don-dat-hang-%s.pdf" % po_a.name, 1, True))
			frappe.set_user(truoc)
			la("không tin nào gửi đi", len(tin), 0)
			d = frappe.get_doc("Contact", lh_a)
			d.email_ids[0].email_id = _email("moi")
			d.save(ignore_permissions=True)
			la("email bị thay trên hồ sơ: phiên cũ chết, email cũ không xin mã được", (_goi(cm.don, ma=ma), cn.phat_ma_vao(ea)), (cn.LINK_SAI, 0))
			dc.doi_link(cong_ty=cong_ty(), ncc=b)
			la("đăng xuất khỏi mọi máy", _goi(cm.don, ma=pb[b]), cn.LINK_SAI)
		finally:
			frappe.set_user(truoc)
			_nho(a)
			_nho(b)


@ca("v1060 thật: một email khai ở hai mã số thuế thì khoá cả hai, Kế toán duyệt cho đúng một bên mới mở bên đó; chi nhánh cùng mã số thuế thì vào được cả hai")
def _email_trung():
	e, mst = _email("trung"), _mst()
	a, cn2 = _ncc("Tổng Mẫu", e, mst)[0], _ncc("Chi Nhánh Mẫu", e, mst + "-001")[0]
	_don(a)
	_don(cn2)
	with _ngoai() as (thu, _tin):
		p = _dang_nhap(thu, e)
		la("cùng pháp nhân: thấy cả hai", sorted(p), sorted([a, cn2]))
		c = _ncc("Khác Mẫu", e, _mst())[0]
		_don(c)
		la("khai thêm ở công ty khác: khoá hết, phiên đang mở cũng chết", ([_goi(cm.don, ma=x) for x in p.values()], cn.phat_ma_vao(e)), ([cn.LINK_SAI] * 2, 0))
		vao, trung = xm.noi_dang_nhap(frappe.db.get_value(dc.DT_CONG, {"ncc": a}, ["ncc", "xm_email", "xm_duyet"], as_dict=True))
		la("màn Thu mua nêu bên khai trùng", (vao, frappe.db.get_value("Supplier", c, "supplier_name") in trung), ([], True))
		k = dc.cong(c, cong_ty())
		nen._DA_TAO.append((dc.DT_CONG, k.name))
		xm._ghi(k.name, xm_email=e, xm_duyet="Administrator")
		la("Kế toán duyệt cho một bên: chỉ mở bên đó", list(_dang_nhap(thu, e)), [c])
	for x in (a, cn2, c):
		_nho(x)


@ca("v1060 thật: nhà cung cấp nhận đơn, xin đổi ngày, báo thiếu; đơn chỉ đổi khi Thu mua đồng ý; đơn sửa giữa chừng thì trả lời lại; bấm hai lần chỉ một câu")
def _tra_loi():
	e = _email("tl")
	a = _ncc("Trứng Mẫu", e, _mst())[0]
	po = _don(a)
	dem = lambda **k: frappe.db.count(ncc_tra_loi.DT, dict({"don": po.name}, **k))
	hen = lambda: str(frappe.db.get_value("Purchase Order", po.name, don_mua_cho.O_HEN_LAI) or "")
	truoc = frappe.session.user
	mua, thuong = _nguoi("Purchase User"), _nguoi("Employee")
	with _ngoai() as (thu, tin):
		ma = _dang_nhap(thu, e)[a]
		thu.clear()
		x = _goi(cm.don, ma=ma)["ds"][0]
		gui = lambda **k: _goi(cm.tra_loi, **dict({"ma": ma, "don": po.name, "dau": x["dau"], "ten_nguoi": "Trần Mẫu"}, **k))
		la("đơn mới chờ nhận", x["nhom"], m.CHO)
		la("thiếu tên, cách trả lời lạ, dấu cũ", [gui(**k)["ly_do"] for k in ({"loai": "nhan", "ten_nguoi": ""}, {"loai": "la"}, {"loai": "nhan", "dau": "cu"})], ["thieu_ten", "chon_lai", "don_doi"])
		k = gui(loai="nhan")
		la("nhận đơn", (k["ok"], k["don"]["nhom"], k["don"]["tra_loi"]["trang_thai"], len(tin)), (1, m.GIAO, m.DA_NHAN, 0))
		gui(loai="nhan")
		la("bấm hai lần một câu", dem(), 1)
		n1, n2 = add_days(nowdate(), 5), add_days(nowdate(), 6)
		k = gui(loai="ngay", ngay=n1, ghi_chu="<b>xe hỏng</b>")
		la("xin đổi ngày: chờ Thu mua, đơn chưa đổi", (k["don"]["tra_loi"]["trang_thai"], hen(), len(tin)), (m.CHO_TM, "", 1))
		dung("tin gửi riêng người lập đơn, link mở đúng đơn", tin[0][1]["nguoi_giu"] == [[po.owner]] and po.name in tin[0][1]["link"])
		gui(loai="ngay", ngay=n2)
		la("câu sau thay câu trước", (dem(trang_thai=m.DA_THAY), dem(trang_thai=m.CHO_TM)), (1, 1))
		cho = frappe.db.get_value(ncc_tra_loi.DT, {"don": po.name, "trang_thai": m.CHO_TM}, "name")
		la("màn Thu mua thấy", (mua_hang.xem_po(po.name)["ncc_tra_loi"]["ma"], [d["ncc_cho"] for d in mua_hang.ds_po(tu_khoa=po.name)["don"]]), (cho, [1]))
		try:
			for u in ("Guest", thuong):
				frappe.set_user(u)
				_bi_chan("%s không trả lời được" % u, ncc_tra_loi.xu, ma=cho, dong_y=1)
			frappe.set_user(mua)
			_bi_chan("không đồng ý phải có lý do", ncc_tra_loi.xu, ma=cho, dong_y=0, phan_hoi=" ")
			thu.clear()
			with patch.object(frappe.db, "commit", lambda *a, **k: None):
				ncc_tra_loi.xu(ma=cho, dong_y=1)
			la("đồng ý: đơn hẹn lại đúng ngày, một thư tới người đã trả lời", (hen(), [t["recipients"] for t in thu]), (str(n2), [[e]]))
			_bi_chan("bấm lại không xử hai lần", ncc_tra_loi.xu, ma=cho, dong_y=0, phan_hoi="x")
		finally:
			frappe.set_user(truoc)
		x = _goi(cm.don, ma=ma)["ds"][0]
		la("nhà cung cấp thấy đã đồng ý, hẹn mới", (x["tra_loi"]["trang_thai"], x["hen"]), (m.DONG_Y, str(n2)))
		mon = x["mon"][0]["dong"]
		la("số giao được không nhỏ hơn phần chờ", gui(loai="thieu", mon=json.dumps([{"dong": mon, "co": 10}]))["ly_do"], "sai")
		k = gui(loai="thieu", mon=json.dumps([{"dong": mon, "co": 4}]))
		la("báo thiếu", (k["don"]["tra_loi"]["mon"][0]["co"], flt(frappe.db.get_value("Purchase Order Item", mon, "qty"))), (4, 10.0))
		frappe.db.set_value("Purchase Order Item", mon, "qty", 12, update_modified=False)
		x = _goi(cm.don, ma=ma)["ds"][0]
		la("đơn đổi số lượng: câu cũ không còn tính", (x["da_doi"], x["tra_loi"], gui(loai="nhan", dau=k["don"]["dau"])["ly_do"]), (1, None, "don_doi"))
		la("màn Thu mua cũng bỏ câu cũ", (mua_hang.xem_po(po.name)["ncc_tra_loi"], [d["ncc_cho"] for d in mua_hang.ds_po(tu_khoa=po.name)["don"]]), (None, [0]))
		cu = frappe.db.get_value(ncc_tra_loi.DT, {"don": po.name, "trang_thai": m.CHO_TM}, "name")
		thu.clear()
		_bi_chan("bấm Đồng ý từ màn cũ sau khi đơn đã đổi", ncc_tra_loi.xu, ma=cu, dong_y=1)
		la("không thư nào gửi đi, câu cũ giữ nguyên", (len(thu), frappe.db.get_value(ncc_tra_loi.DT, cu, "trang_thai")), (0, m.CHO_TM))
		po.reload()
		po.cancel()
		la("đơn huỷ thì không trả lời được", gui(loai="nhan")["ly_do"], "don_dong")
	_nho(a)


def _ghi_so_unc(pe, so):
	"""Phiếu chi qua ngân hàng phải có uỷ nhiệm chi đính kèm mới ghi sổ được."""
	pe.reference_no, pe.reference_date = so, nowdate()
	_luu(pe)
	_luu(frappe.get_doc({"doctype": "File", "file_name": "UNC-%s.txt" % so, "content": "UNC thu " + so, "is_private": 1, "attached_to_doctype": "Payment Entry", "attached_to_name": pe.name}))
	pe.submit()


@ca("v1060 thật: mục Thanh toán khớp sổ cái và số còn lại từng hoá đơn, từng lần trả hiện đúng tiền")
def _thanh_toan():
	from erpnext.accounts.doctype.payment_entry.payment_entry import get_payment_entry
	from vagabond.khung.kiem_that.thu_phan_bo_app import _tk_ngan_hang
	e = _email("tt")
	a = _ncc("Đường Mẫu", e, _mst())[0]
	_don(a)
	h1, h2 = _hoa_don_mua(5000000, a), _hoa_don_mua(2000000, a)
	pe = get_payment_entry("Purchase Invoice", h1.name, party_amount=3000000, bank_account=frappe.db.get_value("Bank Account", _tk_ngan_hang(h1.company), "account"))
	_ghi_so_unc(pe, "KT1060")
	# Hoá đơn 100 USD, công nợ theo dõi VND, đã trả một triệu: cả tổng, đã trả, còn lại đều phải là VND.
	h3 = frappe.copy_doc(h1)
	h3.update({"currency": "USD", "conversion_rate": 25000, "bill_no": "KT1060-USD-" + frappe.generate_hash(length=6), "payment_schedule": [], "disable_rounded_total": 1})
	h3.items[0].update({"rate": 100, "price_list_rate": 100, "discount_percentage": 0, "discount_amount": 0})
	_luu(h3).submit()
	h3.reload()
	la("nền ca: tờ USD, nợ ghi VND", (h3.currency, h3.party_account_currency, flt(h3.outstanding_amount)), ("USD", "VND", flt(h3.base_grand_total)))
	pe3 = get_payment_entry("Purchase Invoice", h3.name, party_amount=1000000, bank_account=pe.paid_from)
	_ghi_so_unc(pe3, "KT1060-USD")
	with _ngoai() as (thu, _tin):
		k = _goi(cm.thanh_toan, ma=_dang_nhap(thu, e)[a])
	_nho(a)
	theo = {x["ma"]: x for x in k["ds"]}
	la("hoá đơn trả một phần", (theo[h1.name]["tt"], theo[h1.name]["con"], [(x["tien"], x["loai"]) for x in theo[h1.name]["tra"]]), ("mot_phan", flt(h1.grand_total) - 3000000, [(3000000.0, "Thanh toán")]))
	la("hoá đơn chưa trả", (theo[h2.name]["tt"], theo[h2.name]["tra"]), ("chua", []))
	x = theo[h3.name]
	la("hoá đơn ngoại tệ cùng một đơn vị", (x["tien_te"], x["tong"], x["con"], x["tt"], [(y["tien"], y["loai"]) for y in x["tra"]], x["goc"]), ("VND", flt(h3.base_grand_total), flt(h3.base_grand_total) - 1000000, "mot_phan", [(1000000.0, "Thanh toán")], [flt(h3.grand_total), "USD"]))
	la("tổng còn phải trả đúng sổ cái", [(x["tien_te"], x["con"], x["khac"]) for x in k["tong"]], [("VND", _so_cai(a, h1.company), 0.0)])


@ca("v1060 thật: lịch nghỉ lưu, báo một tin, lập đơn giao đúng kỳ nghỉ thì nhắc chứ không chặn; xoá lịch thì hết nhắc")
def _lich():
	e = _email("nghi")
	a = _ncc("Sữa Mẫu", e, _mst())[0]
	_don(a)
	tu, den = add_days(nowdate(), 10), add_days(nowdate(), 20)
	with _ngoai() as (thu, tin):
		ma = _dang_nhap(thu, e)[a]
		luu = lambda **k: _goi(cm.luu_lich, **dict({"ma": ma, "ten_nguoi": "Lê Mẫu"}, **k))
		la("ngược ngày", luu(tu=den, den=tu)["ly_do"], "sai")
		la("lưu", luu(tu=tu, den=den, ghi="Nghỉ Tết")["lich"]["den"], str(den))
		luu(tu=tu, den=den, ghi="Nghỉ Tết")
		so_tin = lambda: sum(x[1].get("ma_tin") == "tm_ncc_don_mua" for x in tin)  # lập đơn mới cũng có tin riêng của nó
		la("bấm hai lần báo một tin", so_tin(), 1)
		nhac = lambda: [x for x in frappe.local.message_log if "nghỉ từ" in str(x)]
		frappe.clear_messages()
		po = _don(a, hen=12)
		la("vẫn ghi sổ được, có nhắc", (po.docstatus, len(nhac())), (1, 1))
		frappe.clear_messages()
		_don(a, hen=2)
		la("giao trước kỳ nghỉ thì không nhắc", len(nhac()), 0)
		la("xoá lịch", (luu()["lich"], so_tin()), (None, 2))
		_don(a, hen=12)
		la("hết nhắc", len(nhac()), 0)
	_nho(a)


@ca("v1060 thật: quà đăng nhập lần đầu mỗi mã số thuế một mã, vào lại không phát thêm; tắt chương trình, hết suất, thiếu mã số thuế thì không phát; bản vá dựng chương trình ở trạng thái tắt")
def _qua():
	from vagabond.patches import v1060_qua_ncc
	mst, e = _mst(), _email("qua")
	a, b = _ncc("Quà Mẫu", e, mst)[0], _ncc("Quà Chi Nhánh", e, mst + "-002")[0]
	c, d = _ncc("Quà Hết Suất", _email("het"), _mst())[0], _ncc("Quà Thiếu Số", _email("thieu"))[0]
	for x in (a, b, c, d):
		_don(x)
	ten = "KT1060-" + frappe.generate_hash(length=6).upper()
	xem = lambda ncc, email=e: cm._phat_qua(frappe._dict(ncc=ncc, cong_ty=cong_ty(), nguoi=email))
	with patch.object(cm, "CTKM_NCC", ten):
		la("bản vá dựng một lần", (v1060_qua_ncc.execute(), v1060_qua_ncc.execute()), (True, False))
		nen._DA_TAO.append(("Vagabond CTKM", ten))
		la("dựng ở trạng thái tắt, 100.000", tuple(frappe.db.get_value("Vagabond CTKM", ten, ["bat", "gia_tri"])), (0, 100000.0))
		la("đang tắt thì không phát", xem(a), None)
		frappe.db.set_value("Vagabond CTKM", ten, {"bat": 1, "so_lan_toi_da": 1})
		q = xem(a)
		nen._DA_TAO += [("Vagabond Voucher", q["ma"]), (cm.DT_QUA, frappe.db.get_value(cm.DT_QUA, {"voucher": q["ma"]}, "name"))]
		la("phát một mã", (q["gia_tri"], q["tt"], q["han"]), (100000.0, "con", str(add_days(nowdate(), m.QUA_HAN_NGAY))))
		la("vào lại, và chi nhánh cùng mã số thuế: vẫn mã đó", (xem(a), xem(b), frappe.db.count("Vagabond Voucher", {"ctkm": ten})), (q, q, 1))
		la("hết suất, tài khoản của tiệm", (xem(c), xem(c, "ai-do@thevagabondpatisserie.com")), (None, None))
		frappe.db.set_value("Vagabond CTKM", ten, "so_lan_toi_da", 5)
		la("thiếu mã số thuế thì nói rõ, không phát", (xem(d), frappe.db.count("Vagabond Voucher", {"ctkm": ten})), ({"thieu_mst": 1, "gia_tri": 100000.0}, 1))
		frappe.db.set_value("Vagabond Voucher", q["ma"], "trang_thai", "Da dung")
		la("đã dùng", xem(a)["tt"], "da_dung")
	bi = frappe.get_doc({"doctype": cm.DT_QUA, "khoa": "tay-1060", "ctkm": ten, "ncc": a, "voucher": "X"})
	_bi_chan("tạo tay trên Desk", bi.insert, ignore_permissions=True)
