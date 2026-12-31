"""v1200 Đặt in, trên ERPNext thật: Thu mua không có vai Marketing có mở được brief in và tệp riêng tư không,
báo giá, duyệt giá, đổi giá, in lại (hai dòng tệp chung một tệp), nối đơn mua trong cùng lượt lưu, đơn sửa lại
đi theo bản sửa, hoá đơn chỉ để xem. Mọi tài khoản, brief, nhà in, mã hàng, đơn, hoá đơn do ca tự tạo.
"""
import json
import unittest.mock as um

import frappe
from frappe.utils import add_days, flt, today

from vagabond import bao_gia_mua as bg, brief_thiet_ke as B, dat_in as D, kenh_zalo, tep_dinh_kem, thue_don_mua as tm, trang_nha_in as N
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_bao_bi_1013 import _the_gioi as _mua
from vagabond.khung.kiem_that.thu_brief_thiet_ke_949 import _nguoi, _o, _tep, _the_gioi, _theo_vai_cua_ca
from vagabond.khung.kiem_that.thu_de_xuat_mon_732 import _Doi, _nem
from vagabond.khung.kiem_that.thu_don_mua_1056 import _pdf
from vagabond.khung.kiem_that.thu_thue_mua_1054 import _dung


def _w():
	w = _the_gioi()
	w["tm"] = _nguoi(w["tag"], "thu-mua", ["Thu mua"])
	return w


def _so_chung_tu():
	return tuple(frappe.db.count(x) for x in ("GL Entry", "Stock Ledger Entry", "Payment Entry", "Purchase Invoice", "Purchase Order"))


def _in(w, khoa="khoa-in-1", **x):
	"""Brief in ấn đã duyệt mẫu, đi đường Đã có file in."""
	with _Doi(w["mkt"]):
		d = B.tao(_o(w["tag"], **dict({"loai": B.L_IN, "co_khac": "A5", "dung_cho": D.TIEM}, **x)), w["ds"], json.dumps([_tep(w["tag"], 7)]), khoa, co_file=1)
		nen._DA_TAO.append((B.DT, d["name"]))
		la("đã có file in thì chờ duyệt mẫu ngay", (d["trang_thai"], d["vong"]), (B.TT_DUYET, 1))
		return B.duyet(d["name"], d["ban_luu"])


def _gia(d, **x):
	return D.them_gia(d["name"], d["ban_luu"], json.dumps(dict({"ten_nha_in": "In Giả", "so_luong": 100, "tong": 1000000}, **x)))


def _to_bao_gia(w):
	f = frappe.get_doc({"doctype": "File", "file_name": "bg-%s.pdf" % w["tag"], "content": _pdf(), "is_private": 1}).insert(ignore_permissions=True)
	nen._DA_TAO.append(("File", f.name))
	return f


@ca("v1200 thật: báo giá, Thu mua trả giá, duyệt giá, đặt in; designer và người ngoài không duyệt được; bản cũ không ghi đè; không sinh chứng từ nào")
def _luong():
	w, tin = _w(), []
	ghi = lambda *a, **k: tin.append((k.get("ma_tin"), k.get("nguoi_giu"), k.get("nguon")))
	with um.patch("vagabond.kenh_zalo.bao", ghi), _theo_vai_cua_ca(w):
		d, truoc = _in(w), _so_chung_tu()
		ma = d["name"]
		la("duyệt mẫu xong là chờ báo giá, trạng thái brief giữ nguyên", (d["trang_thai"], d["dat_in"]["tt"]), (B.TT_XONG, D.IN_BG))
		la("Việc cần làm của designer", [x["nhom"] for x in B.viec(w["ds"], ["Employee"], [ma])], ["Xin báo giá nhà in"])
		tin.clear()
		with _Doi(w["ds"]):
			to = _to_bao_gia(w)
			d1 = D.them_gia(ma, d["ban_luu"], json.dumps({"ten_nha_in": "In Giả", "so_luong": 100, "tong": "1.000.000"}), to.name)
			g = d1["dat_in"]["bao_gia"][0]
			la("một báo giá, đủ số", (g["tong"], g["don_gia"], g["url"], d1["dat_in"]["tt"]), (1000000.0, 10000.0, to.file_url, D.IN_DG))
			la("bấm hai lần không ra hai báo giá", (_gia(d).get("xung_dot"), frappe.db.count("Vagabond Brief Bao Gia", {"parent": ma})), (1, 1))
			_nem("designer không tự duyệt giá", lambda: D.duyet_gia(ma, d1["ban_luu"], g["ma"]), frappe.PermissionError)
			_nem("chưa duyệt giá thì chưa đặt in", lambda: D.da_dat(ma, d1["ban_luu"]), frappe.PermissionError)
		la("báo Thu mua", tin, [("tm_gia_in", [[w["tm"]]], "%s|in|%s" % (ma, D.IN_DG))])
		dung("tin còn đúng bước", B.con_mo(tin[0][2]))
		with _Doi(w["khac"]):
			_nem("người ngoài không xem", lambda: B.chi_tiet(ma), frappe.PermissionError)
			_nem("người ngoài không ghi giá", lambda: _gia(d1), frappe.PermissionError)
		with _Doi(w["mkt"]):
			_nem("Marketing không duyệt giá", lambda: D.duyet_gia(ma, d1["ban_luu"], g["ma"]), frappe.PermissionError)
			tep_muon = _to_bao_gia(w)
		with _Doi(w["tm"]):
			la("Thu mua có ô Brief, thấy việc in", (B.co_brief(), [r["name"] for r in B.danh_sach("mo", tim=w["tag"])["ds"]]), (2, [ma]))
			la("đếm theo bước in", B.danh_sach(D.IN_DG, tim=w["tag"])["dem_tt"].get(D.IN_DG), 1)
			la("Việc cần làm của Thu mua", [x["nhom"] for x in B.viec(w["tm"], ["Thu mua"], [ma])], ["Giá in chờ duyệt"])
			dung("Thu mua đọc được tệp báo giá riêng tư", frappe.has_permission("File", "read", doc=frappe.get_doc("File", to.name), user=w["tm"]))
			_nem("không mượn được tệp người khác", lambda: D.them_gia(ma, d1["ban_luu"], json.dumps({"ten_nha_in": "X", "tong": 5}), tep_muon.name), frappe.ValidationError)
			d2 = D.chua_dong_y(ma, d1["ban_luu"], "Cao quá")
			la("trả giá", (d2["dat_in"]["tt"], d2["dat_in"]["bao_gia"][0]["tt"], d2["dat_in"]["ly_do"]), (D.IN_BG, D.BG_CHE, "Cao quá"))
			dung("tin của bước cũ bị bỏ", not B.con_mo(tin[0][2]))
		with _Doi(w["ds"]):
			d3 = _gia(_gia(d2, tong=900000), ten_nha_in="In Khác", tong=800000)
		moi = [x for x in d3["dat_in"]["bao_gia"] if x["tt"] == D.BG_CHO]
		with _Doi(w["tm"]):
			la("bản cũ không duyệt đè", D.duyet_gia(ma, d2["ban_luu"], moi[1]["ma"]).get("xung_dot"), 1)
			d4 = D.duyet_gia(ma, d3["ban_luu"], moi[1]["ma"])
			la("chọn một, nhà kia thôi", [x["tt"] for x in d4["dat_in"]["bao_gia"]], [D.BG_CHE, D.BG_KHONG, D.BG_DUYET])
		la("báo designer và người giao", tin[-1][:2], ("mkt_brief", [[w["ds"], w["mkt"]]]))
		with _Doi(w["ds"]):
			d5 = D.doi_gia(ma, d4["ban_luu"], "Tăng số lượng")
			la("đổi giá thì phải duyệt lại", (d5["dat_in"]["tt"], d5["dat_in"]["bao_gia"][2]["tt"], d5["dat_in"]["quyen"]["da_dat"]), (D.IN_BG, D.BG_THAY, False))
			d6 = _gia(d5, tong=850000)
		with _Doi(w["gd"]):
			d6 = D.duyet_gia(ma, d6["ban_luu"], d6["dat_in"]["bao_gia"][-1]["ma"])
		with _Doi(w["ds"]):
			d7 = D.da_dat(ma, d6["ban_luu"], str(add_days(today(), 5)))
			la("đã đặt in, hết việc", (d7["dat_in"]["tt"], d7["dat_in"]["ngay_giao"], B.viec(w["ds"], ["Employee"], [ma])), (D.IN_XONG, str(add_days(today(), 5)), []))
			_nem("đã đặt thì không ghi giá nữa", lambda: _gia(d7), frappe.PermissionError)
		la("không sinh sổ, đơn, hoá đơn, phiếu chi nào", _so_chung_tu(), truoc)


@ca("v1200 thật: in lại dùng đúng file đã duyệt, bấm hai lần một brief, người mới mở được tệp, giá so với lần trước")
def _in_lai():
	w = _w()
	with um.patch("vagabond.kenh_zalo.bao", lambda *a, **k: None), _theo_vai_cua_ca(w):
		d = _in(w)
		with _Doi(w["tm"]):
			_nem("chưa đặt in thì chưa in lại", lambda: D.in_lai(d["name"], "x", str(add_days(today(), 9)), "khoa-lai-0"), frappe.PermissionError)
			d = _gia(d)
			d = D.duyet_gia(d["name"], d["ban_luu"], d["dat_in"]["bao_gia"][0]["ma"])
			d = D.da_dat(d["name"], d["ban_luu"])
			moi = D.in_lai(d["name"], "200 tờ", str(add_days(today(), 9)), "khoa-lai-1")
			nen._DA_TAO.append((B.DT, moi["name"]))
			la("bấm hai lần một brief", D.in_lai(d["name"], "200 tờ", str(add_days(today(), 9)), "khoa-lai-1")["name"], moi["name"])
			la("vào thẳng bước báo giá, đúng số lượng mới", (moi["trang_thai"], moi["dat_in"]["tt"], moi["chat_lieu"], moi["dat_in"]["in_lai_tu"]), (B.TT_XONG, D.IN_BG, "200 tờ", d["name"]))
			la("cùng tệp đã duyệt", [t["url"] for t in moi["tep"]], [t["url"] for t in d["tep"]])
			m2 = _gia(moi, so_luong=200, tong=2400000)
			la("so đơn giá lần trước: 10.000 lên 12.000", (m2["dat_in"]["lan_truoc"]["don_gia"], m2["dat_in"]["bao_gia"][0]["lech"]), (10000.0, 20.0))
			la("brief cũ không tự so với lần sau", B.chi_tiet(d["name"])["dat_in"]["lan_truoc"], None)
			frappe.db.set_value(B.DT, moi["name"], "co_khac", "A3", update_modified=False)
			la("in lại mà đổi kích thước thì giá cỡ cũ không phải lần trước", B.chi_tiet(moi["name"])["dat_in"]["lan_truoc"], None)
			frappe.db.set_value(B.DT, moi["name"], "co_khac", "A5", update_modified=False)
		k = _in(w, "khoa-in-khach", dung_cho=D.KHACH, don_khach="EV-CU", muc_dich="Đơn EV-CU, khách Giả")
		with _Doi(w["tm"]):
			k = D.khong_in(k["name"], k["ban_luu"], "Khách huỷ")
			lai = lambda khoa, **a: D.in_lai(k["name"], "50 tờ", str(add_days(today(), 9)), khoa, **a)
			_nem("chưa nói in cho ai", lambda: lai("khoa-lai-2"), frappe.ValidationError)
			_nem("chưa ghi đơn khách mới", lambda: lai("khoa-lai-2", dung_cho=D.KHACH, don_khach=" "), frappe.ValidationError)
			x, y = lai("khoa-lai-2", dung_cho=D.KHACH, don_khach="EV-MOI"), lai("khoa-lai-3", dung_cho=D.TIEM, don_khach="EV-MOI")
			for z in (x, y):
				nen._DA_TAO.append((B.DT, z["name"]))
			la("brief mới mang đơn mới, không còn chữ của đơn cũ", [(z["dung_cho"], z["don_khach"], z["muc_dich"]) for z in (x, y)], [(D.KHACH, "EV-MOI", ""), (D.TIEM, "", "")])
		f = frappe.get_doc("File", {"attached_to_doctype": B.DT, "attached_to_name": moi["name"]})
		dung("designer mở được tệp từ brief mới", frappe.has_permission("File", "read", doc=f, user=w["ds"]) and len(f.get_content(encodings=[])) > 100)


@ca("v1200 thật: Thu mua soạn đơn từ báo giá đã duyệt, đơn nối brief trong cùng lượt lưu; đơn thứ hai lùi cả đơn; đơn sửa lại đi theo bản sửa; hoá đơn chỉ để xem")
def _don():
	m = _mua()
	mon = _dung(m, 8, 8)
	w = _w()
	# Đúng nhóm vai Thu mua ở nguoi_dung.py: Purchase User để ERPNext cho đọc tài khoản phải trả lúc lưu đơn.
	frappe.get_doc("User", w["tm"]).add_roles("Purchase User")
	with um.patch("vagabond.kenh_zalo.bao", lambda *a, **k: None), _theo_vai_cua_ca(w):
		d = _in(w)
		ma = d["name"]
		with _Doi(w["ds"]):
			d = D.them_gia(ma, d["ban_luu"], json.dumps({"nha_in": m.ncc, "so_luong": 2, "tong": 200000}), _to_bao_gia(w).name)
			_nem("designer không soạn đơn mua", lambda: D.tep_soan_don(ma), frappe.PermissionError)
		with _Doi(w["tm"]):
			_nem("chưa duyệt giá thì chưa soạn đơn", lambda: D.tep_soan_don(ma), frappe.PermissionError)
			d = D.duyet_gia(ma, d["ban_luu"], d["dat_in"]["bao_gia"][0]["ma"])
			ng = D.soan_don(ma)["nguon"]
			url = D.tep_soan_don(ma, ng)["tep"][0]["url"]
			dong = tep_dinh_kem.dong_tep(url)
			la("tệp để soạn đơn đang treo, của Thu mua", (dong.owner, dong.attached_to_name), (w["tm"], None))
			nhap = {"ncc": m.ncc, "ngay_can": str(add_days(today(), 3)), "thue": tm.KCT, "gom": 0, "tep": [{"url": url, "loai": "bao-gia"}],
				"mon": [{"viet": "Hộp", "ma": mon[0], "dvt": m.dvt, "sl": 2, "gia": 100000}]}
			don = bg.luu(json.dumps(nhap), brief=ma, nguon=ng)["don"]
			x = B.chi_tiet(ma)["dat_in"]
			la("brief nối đơn, nhớ mã hàng", (x["don_mua"], x["don_tt"], x["don_tong"], x["ma_hang"], x["quyen"]["don_mua"]), (don, "Nháp", 200000.0, mon[0], False))
			la("tờ báo giá vẫn còn trong brief", frappe.db.count("File", {"file_url": url, "attached_to_doctype": B.DT, "attached_to_name": ma}), 1)
			_nem("đã có đơn thì không đổi giá", lambda: D.doi_gia(ma, B.chi_tiet(ma)["ban_luu"], "x"), frappe.ValidationError)
			so = frappe.db.count("Purchase Order")
			# Tờ khác, để qua được lớp chặn cùng tệp và tới đúng lớp chặn của brief.
			nhap2 = dict(nhap, tep=[{"url": _to_bao_gia(w).file_url, "loai": "bao-gia"}])
			frappe.db.savepoint("kt1200")
			la("lưu lần nữa từ cùng việc in thì nhận lại đơn cũ", bg.luu(json.dumps(nhap2), brief=ma), {"don": don, "da_co": 1})
			frappe.db.rollback(save_point="kt1200")
			la("không thêm đơn", (frappe.db.count("Purchase Order"), B.chi_tiet(ma)["dat_in"]["don_mua"]), (so, don))
		po = frappe.get_doc("Purchase Order", don)
		po.flags.ignore_permissions = True
		po.submit()
		po.cancel()
		la("đơn huỷ thì soạn lại được", D.don_mua(frappe.get_doc(B.DT, ma)), "")
		sua = frappe.copy_doc(po)
		sua.amended_from, sua.docstatus = po.name, 0
		sua.insert(ignore_permissions=True)
		la("đi theo đơn sửa lại", D.don_mua(frappe.get_doc(B.DT, ma)), sua.name)
		sua.submit()
		from erpnext.buying.doctype.purchase_order.purchase_order import make_purchase_invoice
		pi = make_purchase_invoice(sua.name)
		pi.bill_no = "HD-%s" % w["tag"]
		pi.insert(ignore_permissions=True)
		with _Doi(w["tm"]):
			la("hoá đơn về hiện trên brief", [(h["ma"], h["tong"], h["tt"]) for h in B.chi_tiet(ma)["dat_in"]["hoa_don"]], [(pi.name, flt(pi.grand_total), "Chờ ghi sổ")])
		with _Doi(w["ds"]):
			la("designer không thấy hoá đơn mua", B.chi_tiet(ma)["dat_in"]["hoa_don"], [])
		la("xem brief không ghi sổ hoá đơn", frappe.db.get_value("Purchase Invoice", pi.name, "docstatus"), 0)


@ca("v1304 thật: duyệt giá xong đơn mua soạn sẵn, lưu kèm tờ báo giá, xác nhận; bấm hai lần một đơn; giá chia lẻ không báo lệch; hoá đơn, đơn mua thấy in cho ai; không sinh bút toán")
def _don_soan_san():
	from vagabond import doi_chieu_mua, mua_hang
	m = _mua()
	mon = _dung(m, 8)
	w = _w()
	frappe.get_doc("User", w["tm"]).add_roles("Purchase User")
	so_sach = lambda: (frappe.db.count("GL Entry"), frappe.db.count("Stock Ledger Entry"), frappe.db.count("Payment Entry"))
	with um.patch("vagabond.kenh_zalo.bao", lambda *a, **k: None), _theo_vai_cua_ca(w), um.patch.object(D, "nguoi_duyet_gia", lambda: [w["tm"]]):
		truoc = so_sach()
		d = _in(w, dung_cho=D.KHACH, don_khach="EV-GIA", muc_dich="Quà bàn tiệc giả")
		ma = d["name"]
		with _Doi(w["ds"]):
			# 1.000.000 đ chia 3.000 cái ra 333,3333 đ: đơn giá phải làm tròn.
			d = D.them_gia(ma, d["ban_luu"], json.dumps({"nha_in": m.ncc, "so_luong": 3000, "tong": 1000000, "ngay_giao": str(add_days(today(), 4))}), _to_bao_gia(w).name)
			_nem("designer không soạn đơn", lambda: D.soan_don(ma), frappe.PermissionError)
		with _Doi(w["tm"]):
			_nem("chưa duyệt giá thì chưa có đơn", lambda: D.soan_don(ma), frappe.PermissionError)
			d = D.duyet_gia(ma, d["ban_luu"], d["dat_in"]["bao_gia"][0]["ma"])
			la("màn được bảo mở đơn ngay", (d["dat_in"]["mo_don"], d["dat_in"]["quyen"]["don_mua"]), (1, True))
			po_truoc = frappe.db.count("Purchase Order")
			s = D.soan_don(ma)
			la("soạn chỉ đọc, chưa lập đơn nào", frappe.db.count("Purchase Order"), po_truoc)
			x = s["d"]
			la("điền sẵn từ báo giá đã duyệt", (x["ncc"], x["ngay_can"], x["tong_doc"], x["gom"], x["mon"][0]["sl"], x["mon"][0]["ma"]), (m.ncc, str(add_days(today(), 4)), 1000000.0, 1, 3000.0, ""))
			x["mon"][0].update(ma=mon[0], dvt=m.dvt)
			x["thue"] = "10%"
			gui = json.dumps(dict(x, tep=[]))
			xem = bg.xem_thu(gui)
			la("tổng sau thuế đúng giá đã duyệt, lệch vì làm tròn thì không báo", (xem["so"]["khop"], abs(xem["tong"] - 1000000) < 50, xem["thue"]["tien"] > 0), (1, True, True))
			don = bg.luu(gui, brief=ma, nguon=s["nguon"])["don"]
			la("bấm lần hai nhận lại đúng đơn đó", (bg.luu(gui, brief=ma, nguon=s["nguon"]), frappe.db.count("Purchase Order")), ({"don": don, "da_co": 1}, po_truoc + 1))
			la("tờ báo giá tự nằm trong hồ sơ của đơn", frappe.db.count("File", {"attached_to_doctype": "Purchase Order", "attached_to_name": don}), 1)
			la("tờ gốc còn trong brief", frappe.db.count("File", {"attached_to_doctype": B.DT, "attached_to_name": ma, "file_url": s["tep"][0]["url"]}), 1)
			la("xác nhận", bg.xac_nhan(don)["docstatus"], 1)
			doi = [{"ma": ma, "ten": d["ten"], "cho": D.KHACH, "don_khach": "EV-GIA", "muc_dich": "Quà bàn tiệc giả"}]
			la("đơn mua nói in cho ai", mua_hang.xem_po(don)["viec_in"], doi)
			la("đơn khác không bị gắn nhầm", D.cua_don(["KHONG-CO"]), [])
		la("lập, xác nhận đơn không sinh bút toán nào", so_sach(), truoc)
		from erpnext.buying.doctype.purchase_order.purchase_order import make_purchase_invoice
		pi = make_purchase_invoice(don)
		pi.bill_no = "HD-%s" % w["tag"]
		pi.insert(ignore_permissions=True)
		la("hoá đơn của đơn cũng nói in cho ai", doi_chieu_mua._viec_in(pi.name), doi)


def _tk_6418():
	from vagabond import in_tang as T
	ct = nen.cong_ty()
	tk = frappe.db.get_value("Account", {"company": ct, "account_number": T.SO_TK, "is_group": 0, "disabled": 0}, "name")
	if tk:
		return tk
	cha = frappe.db.get_value("Account", {"company": ct, "root_type": "Expense", "is_group": 1}, "name")
	return frappe.get_doc(dict(doctype="Account", company=ct, account_name="KT1296 Chi phí khác", account_number=T.SO_TK, parent_account=cha,
		account_currency=frappe.get_cached_value("Company", ct, "default_currency"), is_group=0)).insert(ignore_permissions=True).name


@ca("v1304 thật: hàng in để tặng: đơn mua tự điền mã chung, xác nhận xong không ai phải nhận hàng; hoá đơn điện tử Nợ 6418 đúng tiền, Có phải trả, không sổ kho; tem nhãn cùng nhà in vẫn đi kho; huỷ đơn được")
def _don_de_tang():
	from vagabond import in_tang as T, mua_hang, nhan_hang
	from vagabond.khung.kiem_that.he_so_252 import _luu
	from vagabond.khung.kiem_that.thu_mua_hddt_227 import _nguon, _phieu
	m = _mua()
	hop = _dung(m, 8)[0]
	w = _w()
	ct = nen.cong_ty()
	tk = _tk_6418()
	la("tạo mã chung, chạy lại vẫn một mã", (T.dam_bao(), T.dam_bao(), frappe.db.count("Item Default", {"parent": T.MA, "company": ct})), (T.MA, T.MA, 1))
	it = frappe.get_doc("Item", T.MA)
	la("không quản kho, không bán, mua được", (it.is_stock_item, it.is_sales_item, it.is_purchase_item, it.is_fixed_asset), (0, 0, 1, 0))
	# Kế toán đổi tài khoản trên mã thì lượt cập nhật sau không ghi đè.
	dong = next(d for d in it.item_defaults if d.company == ct)
	goc_tk = dong.expense_account
	khac = frappe.db.get_value("Account", {"company": ct, "root_type": "Expense", "is_group": 0, "disabled": 0, "name": ["!=", goc_tk]}, "name")
	frappe.db.set_value("Item Default", dong.name, "expense_account", khac)
	T.dam_bao()
	la("giữ tài khoản Kế toán chọn", frappe.db.get_value("Item Default", dong.name, "expense_account"), khac)
	frappe.db.set_value("Item Default", dong.name, "expense_account", tk)
	frappe.clear_document_cache("Item", T.MA)
	frappe.get_doc("User", w["tm"]).add_roles("Purchase User")
	so_sach = lambda: (frappe.db.count("GL Entry"), frappe.db.count("Stock Ledger Entry"))  # noqa: E731
	def viec(cho, soan=None):
		"""Việc in tới đơn mua đã xác nhận: (brief, đơn, bản soạn)."""
		d = _in(w, khoa="khoa-" + frappe.generate_hash(length=6), dung_cho=cho)
		with _Doi(w["tm"]):
			d = D.them_gia(d["name"], d["ban_luu"], json.dumps({"nha_in": m.ncc, "so_luong": 100, "tong": 650000}))
			d = D.duyet_gia(d["name"], d["ban_luu"], d["dat_in"]["bao_gia"][0]["ma"])
			s = D.soan_don(d["name"])
			x = dict(s["d"], thue=tm.KCT, tep=[])
			if soan:
				soan(x["mon"], s)
			don = bg.luu(json.dumps(x), brief=d["name"], nguon=s["nguon"])["don"]
			bg.xac_nhan(don)
		return d["name"], don, s
	with um.patch("vagabond.kenh_zalo.bao", lambda *a, **k: None), _theo_vai_cua_ca(w):
		truoc = so_sach()
		ma, don, s = viec(D.TANG)
		la("mã chung điền sẵn, tên thật của món in vẫn trên dòng", (s["d"]["mon"][0]["ma"], s["d"]["mon"][0]["viet"]), (T.MA, frappe.db.get_value(B.DT, ma, "ten")))
		po = frappe.get_doc("Purchase Order", don)
		la("không còn gì phải nhận", (flt(po.per_received), po.items[0].received_qty, po.status, nhan_hang.con_lai_theo_don([don])[don]["sl_con"]), (100.0, 100.0, "To Bill", 0.0))
		la("màn đơn mua nói không nhập kho", mua_hang.xem_po(don)["khong_kho"], 1)
		la("xác nhận đơn không sinh bút toán", so_sach(), truoc)
		la("mã chung không làm mốc so giá, không gợi ý, không nối vào brief", (T.MA in [x["ma"] for x in D._ma_goi_y(frappe.get_doc(B.DT, ma))], T.MA in [x["ma"] for x in bg.tim_mon()["ds"]],
			T.MA in [x["ma"] for x in bg.tim_mon("", 1)["ds"]], frappe.db.get_value(B.DT, ma, "ma_hang") or ""), (False, False, True, ""))
		# Brief ghi Tiệm dùng, Thu mua bấm Hàng để tặng ngay trên đơn.
		def bam_tang(mon, s):
			la("việc thường không tự điền mã chung, nhưng có nút", (mon[0]["ma"], s["tang"]), ("", T.MA))
			mon[0].update(ma=T.MA, dvt=it.stock_uom)
		ma2, _don2, _s = viec(D.TIEM, bam_tang)
		la("brief ghi theo là để tặng", frappe.db.get_value(B.DT, ma2, "dung_cho"), D.TANG)
		# Đơn lẫn hàng tồn kho: chỉ dòng để tặng khỏi nhận, hộp vẫn chờ Kho.
		def them_hop(mon, s):
			mon[0].update(sl=50, gia=1000)
			mon.append(dict(mon[0], ma=hop, dvt=m.dvt, sl=6, gia=100000, viet="Hộp"))
		_ma3, don3, _s = viec(D.TANG, lambda mon, s: them_hop(mon, s))
		la("hộp vẫn phải nhận", (nhan_hang.con_lai_theo_don([don3])[don3]["sl_con"], frappe.db.get_value("Purchase Order", don3, "status"), mua_hang.xem_po(don3)["khong_kho"]), (6.0, "To Receive and Bill", 0))
		p3 = frappe.get_doc("Purchase Order", don3)
		p3.flags.ignore_permissions = True
		p3.cancel()
		la("huỷ đơn được", p3.docstatus, 2)
	# Hoá đơn điện tử của nhà in về, Kế toán gắn mã chung, ghi sổ.
	ten = "Thiệp ca kiểm " + w["tag"]
	goc = _nguon([dict(ten=ten, sluong=100, dgia=6500, thtien=650000, dvtinh=it.stock_uom, tchat=1)], 0, 650000)
	hd = _phieu([(ten, 100, 6500)], mon=T.MA)
	_luu(hd)
	hd.custom_minvoice_id = goc.name
	hd.save()
	hd.submit()
	gl = nen.so_cai_cua(hd)
	la("Nợ 6418 đúng số trên hoá đơn", sum(d.debit - d.credit for d in gl if d.account == tk), 650000)
	la("Có phải trả nhà cung cấp", [(d.account, d.credit - d.debit) for d in gl if d.account == hd.credit_to], [(hd.credit_to, 650000)])
	la("chỉ hai tài khoản, cân", ({d.account for d in gl}, sum(d.debit - d.credit for d in gl)), ({tk, hd.credit_to}, 0))
	la("không sổ kho", frappe.db.count("Stock Ledger Entry", {"voucher_type": hd.doctype, "voucher_no": hd.name}), 0)
	la("không nhớ tên hàng này vào mã chung", frappe.db.count("MInvoice NCC Map", {"item_code": T.MA}), 0)


@ca("v1304 thật: giá nhà in gửi qua link, không kèm tờ nào: vẫn lên đơn được, brief nhớ nhà cung cấp đã chọn; thuế theo đơn gần nhất của nhà đó; mã gợi ý chỉ trong nhóm đồ in")
def _don_khong_to():
	m = _mua()
	mon = _dung(m, 8)
	w = _w()
	frappe.get_doc("User", w["tm"]).add_roles("Purchase User")
	la("nhà chưa có đơn cũ thì không đoán thuế", D._thue_lan_truoc(None)[0], tm.CHUA_CHON)
	with um.patch("vagabond.kenh_zalo.bao", lambda *a, **k: None), _theo_vai_cua_ca(w):
		d = _in(w)
		ma = d["name"]
		with _Doi(w["tm"]):
			d = D.them_gia(ma, d["ban_luu"], json.dumps({"ten_nha_in": "Nhà lạ %s" % w["tag"], "so_luong": 0, "tong": 300000}))
			d = D.duyet_gia(ma, d["ban_luu"], d["dat_in"]["bao_gia"][0]["ma"])
			s = D.soan_don(ma)
			la("nhà lạ để người chọn, không tệp", (s["d"]["ncc"], s["tep"], s["d"]["mon"][0]["sl"], s["d"]["mon"][0]["gia"]), ("", [], 1, 300000.0))
			gui = dict(s["d"], ncc=m.ncc, thue=tm.KCT, tep=[])
			gui["mon"][0].update(ma=mon[0], dvt=m.dvt)
			don = bg.luu(json.dumps(gui), brief=ma, nguon=s["nguon"])["don"]
			bg.xac_nhan(don)
			la("brief nhớ nhà cung cấp", (frappe.db.get_value(B.DT, ma, "nha_in"), frappe.db.get_value("Vagabond Brief Bao Gia", {"parent": ma}, "nha_in")), (m.ncc, m.ncc))
			_nem("đơn không từ việc in thì vẫn phải có tờ báo giá", lambda: bg.luu(json.dumps(gui)), frappe.ValidationError)
			la("lần sau thuế theo đơn này", D._thue_lan_truoc(m.ncc)[0], tm.KCT)
			nhom = {frappe.db.get_value("Item", x["ma"], "item_group") for x in D._ma_goi_y(frappe.get_doc(B.DT, ma))}
			dung("gợi ý chỉ trong nhóm đồ in", nhom <= set(D.NHOM_HANG_IN))


@ca("v1200 thật: Thu mua lập được brief in, không lập được brief mạng xã hội; không thấy brief mạng xã hội")
def _thu_mua():
	w = _w()
	with um.patch("vagabond.kenh_zalo.bao", lambda *a, **k: None), _theo_vai_cua_ca(w):
		with _Doi(w["mkt"]):
			x = B.tao(_o(w["tag"]), w["ds"], json.dumps([_tep(w["tag"], 8)]), "khoa-mxh-1")
			nen._DA_TAO.append((B.DT, x["name"]))
		with _Doi(w["tm"]):
			_nem("brief mạng xã hội", lambda: B.tao(_o(w["tag"]), w["ds"], "[]", "khoa-tm-1"), frappe.PermissionError)
			_nem("không mở brief mạng xã hội", lambda: B.chi_tiet(x["name"]), frappe.PermissionError)
			d = B.tao(_o(w["tag"], loai=B.L_IN, co_khac="A5", dung_cho=D.KHACH, don_khach="EV-GIA"), w["ds"], "[]", "khoa-tm-2")
			nen._DA_TAO.append((B.DT, d["name"]))
			la("chỉ thấy brief in", [r["name"] for r in B.danh_sach("mo", tim=w["tag"])["ds"]], [d["name"]])
			# Cửa đọc chuẩn của Frappe: tài liệu, danh sách, tệp đính kèm (Codex #1219).
			tep = frappe.get_doc("File", {"attached_to_doctype": B.DT, "attached_to_name": x["name"]})
			doc_duoc = lambda ma, u: bool(frappe.has_permission(B.DT, "read", doc=frappe.get_doc(B.DT, ma), user=u))
			la("Thu mua đọc brief in, không đọc brief mạng xã hội và tệp của nó", (doc_duoc(d["name"], w["tm"]), doc_duoc(x["name"], w["tm"]), bool(frappe.has_permission("File", "read", doc=tep, user=w["tm"]))), (True, False, False))
			la("danh sách chuẩn cũng vậy", frappe.get_list(B.DT, filters={"name": ["in", [d["name"], x["name"]]]}, pluck="name"), [d["name"]])
			la("Marketing và người làm đọc như cũ", (doc_duoc(x["name"], w["mkt"]), doc_duoc(x["name"], w["ds"]), doc_duoc(x["name"], w["khac"])), (True, True, False))
			la("mục đích giữ lại", (d["dung_cho"], d["don_khach"], d["dat_in"]), (D.KHACH, "EV-GIA", None))
			_nem("Thu mua không duyệt mẫu", lambda: B.duyet(d["name"], B.nop(d["name"], d["ban_luu"], "[]", "https://x.example/a")["ban_luu"]), frappe.PermissionError)


@ca("v1200 thật: link gửi nhà in, khách vãng lai xem đúng tệp đã duyệt và gửi giá vào thẳng brief; bấm hai lần một báo giá; tắt link, hết hạn, đã duyệt giá thì thôi nhận")
def _link():
	w, tin, dau = _w(), [], [""]
	guest = lambda ma, khoa="khoagui00001", **k: N.gui_gia(ma, khoa, **dict({"ten_nha_in": "In Qua Link", "so_luong": "1.000", "tong": "6.960.000", "ngay_giao": str(add_days(today(), 6)), "ghi_chu": "Chưa gồm phí giao", "ban": dau[0]}, **k))
	with um.patch("vagabond.kenh_zalo.bao", lambda *a, **k: tin.append((k.get("ma_tin"), k.get("nguoi_giu")))), _theo_vai_cua_ca(w):
		d, truoc = _in(w), _so_chung_tu()
		ma = d["name"]
		with _Doi(w["khac"]):
			_nem("người ngoài brief không tạo link", lambda: D.gui_nha_in(ma, d["ban_luu"], "giấy 300"), frappe.PermissionError)
		with _Doi(w["ds"]):
			_nem("thiếu chất liệu", lambda: D.gui_nha_in(ma, d["ban_luu"], " "), frappe.ValidationError)
			d1 = D.gui_nha_in(ma, d["ban_luu"], "giấy 300, 1.000 tờ", "cán mờ")
			url = d1["dat_in"]["link"]["url"]
			d2 = D.gui_nha_in(ma, d1["ban_luu"], "giấy 300, 1.000 tờ", "cán mờ, bo góc")
			la("sửa quy cách giữ nguyên link", d2["dat_in"]["link"]["url"], url)
		k, tin[:] = url.rsplit("/", 1)[1], []
		with _Doi("Guest"):
			_nem("khách không gọi được cửa nội bộ", lambda: D.gui_nha_in(ma, d2["ban_luu"], "x"), frappe.PermissionError)
			x = N.cong_khai(N._doc(k).as_dict())
			dau[0] = x["dau"]
			la("trang đúng brief", (x["ten"], x["chat_lieu"], x["loi"], len(x["tep"])), (d["ten"], "giấy 300, 1.000 tờ", "cán mờ, bo góc", 1))
			t = N._tep(k, 1)
			la("tải đúng tệp gốc", (t[0], t[3]), (frappe.get_doc("File", {"attached_to_doctype": B.DT, "attached_to_name": ma}).get_content(encodings=[]), True))
			la("tệp không có, mã sai", (N._tep(k, 2), N._tep(k, 0), N._doc("k7m2xq9pabcd"), N._doc("%")), (None,) * 4)
			la("thiếu tên, thiếu giá, mã sai", [guest(*a, **b)["ok"] for a, b in (((k,), {"ten_nha_in": ""}), ((k,), {"tong": "0"}), ((k,), {"so_luong": ""}), (("k7m2xq9pabcd",), {}), ((k, "x"), {}))], [0] * 5)
			with um.patch("vagabond.cong_ncc._tep_gui", lambda: (b"<html>", "a.pdf")):
				la("tệp giả dạng PDF bị chặn", guest(k)["cau"], N.CAU_TEP)
			la("chưa vào báo giá nào", frappe.db.count("Vagabond Brief Bao Gia", {"parent": ma}), 0)
			with um.patch("vagabond.cong_ncc._tep_gui", lambda: (_pdf(), "bao gia.pdf")):
				la("nhận, bấm lại vẫn một báo giá", (guest(k), guest(k), frappe.db.count("Vagabond Brief Bao Gia", {"parent": ma})), ({"ok": 1}, {"ok": 1}, 1))
		la("báo đúng Thu mua", tin, [("tm_gia_in", [[w["tm"]]])])
		with _Doi(w["tm"]):
			d3 = B.chi_tiet(ma)
			g = d3["dat_in"]["bao_gia"][0]
			la("giá vào brief, chờ duyệt", (d3["dat_in"]["tt"], g["nha_in"], g["tong"], g["don_gia"], g["tu_link"], g["co_ma"], g["ten_tep"]), (D.IN_DG, "In Qua Link", 6960000.0, 6960.0, 1, 0, "bao gia.pdf"))
			dung("Thu mua mở được tệp nhà in gửi", frappe.has_permission("File", "read", doc=frappe.get_doc("File", {"file_url": g["url"]}), user=w["tm"]))
		with _Doi("Guest"):
			la("giá thứ hai", guest(k, "khoagui00002", tong="5.000.000"), {"ok": 1})
			with um.patch.object(N, "TOI_DA_CHO", 2):
				la("đủ số báo giá thì thôi nhận", guest(k, "khoagui00003")["ok"], 0)
		with _Doi(w["ds"]):
			d4 = B.chi_tiet(ma)
			d4 = D.bo_gia(ma, d4["ban_luu"], d4["dat_in"]["bao_gia"][1]["ma"])
			la("designer bỏ được giá gửi nhầm", len(d4["dat_in"]["bao_gia"]), 1)
		with _Doi(w["tm"]):
			d5 = D.duyet_gia(ma, d4["ban_luu"], g["ma"])
		with _Doi("Guest"):
			la("đã duyệt giá: vẫn xem file, không nhận giá", (bool(N._doc(k)), guest(k, "khoagui00004")["ok"]), (True, 0))
		frappe.db.set_value(B.DT, ma, "link_het", add_days(today(), -1), update_modified=False)
		with _Doi("Guest"):
			la("hết hạn", (N._doc(k), N._tep(k, 1), guest(k, "khoagui00005")["ok"]), (None, None, 0))
		frappe.db.set_value(B.DT, ma, "link_het", add_days(today(), 9), update_modified=False)
		with _Doi(w["ds"]):
			la("tắt link", D.tat_link(ma, d5["ban_luu"])["dat_in"]["link"], None)
		with _Doi("Guest"):
			la("link đã tắt", (N._doc(k), N._tep(k, 1), N._doc("")), (None, None, None))
		la("không sinh sổ, đơn, hoá đơn, phiếu chi nào", _so_chung_tu(), truoc)


@ca("v1304 thật: đổi file, kích thước giữa chừng: giá cũ thôi dùng, link giữ nguyên nhưng không phát file cũ, giá từ trang mở trước khi đổi bị từ chối; đã có đơn mua hay đã đặt in thì không đổi; không sinh chứng từ")
def _doi_mau():
	w, tin = _w(), []
	so_gia = lambda ma: frappe.db.count("Vagabond Brief Bao Gia", {"parent": ma})
	with um.patch("vagabond.kenh_zalo.bao", lambda *a, **k: tin.append((k.get("ma_tin"), k.get("nguoi_giu")))), _theo_vai_cua_ca(w):
		d, truoc = _in(w), _so_chung_tu()
		ma = d["name"]
		with _Doi(w["ds"]):
			d = D.gui_nha_in(ma, d["ban_luu"], "giấy 300, 100 tờ")
			k = d["dat_in"]["link"]["url"].rsplit("/", 1)[1]
			cu = N.dau_trang(N._doc(k).as_dict())
			d = _gia(_gia(d, ten_nha_in="In Rẻ Mẫu Cũ", tong=100000), ten_nha_in="In Cao Quá", tong=50000)
		with _Doi(w["tm"]):
			d = D.chua_dong_y(ma, d["ban_luu"], "Hỏi lại")
			d = _gia(_gia(d), ten_nha_in="In Rẻ Không Chọn", tong=90000)
			d = D.duyet_gia(ma, d["ban_luu"], d["dat_in"]["bao_gia"][2]["ma"])
			la("đủ ba trạng thái trước khi đổi mẫu", [x["tt"] for x in d["dat_in"]["bao_gia"]], [D.BG_CHE, D.BG_CHE, D.BG_DUYET, D.BG_KHONG])
		so_cu = so_gia(ma)
		frappe.db.set_value(B.DT, ma, "ma_hang", frappe.db.get_value("Item", {}, "name"), update_modified=False)
		with _Doi(w["khac"]):
			_nem("người ngoài không đổi mẫu", lambda: D.sua_mau(ma, d["ban_luu"], "x"), frappe.PermissionError)
		tin.clear()
		with _Doi(w["mkt"]):
			_nem("phải ghi đổi gì", lambda: D.sua_mau(ma, d["ban_luu"], " "), frappe.ValidationError)
			la("bản cũ không ghi đè", D.sua_mau(ma, d["ban_luu"] - 1, "x").get("xung_dot"), 1)
			with um.patch.object(D, "don_mua", lambda doc: "PO-GIA"):
				_nem("đã có đơn mua thì huỷ đơn trước", lambda: D.sua_mau(ma, d["ban_luu"], "x"), frappe.ValidationError)
			d1 = D.sua_mau(ma, d["ban_luu"], "Kích thước A4")
			la("về Cần sửa, còn link, nêu cần đổi gì", (d1["trang_thai"], d1["dat_in"], d1["sua_in"], d1["ly_do_tra"]), (B.TT_SUA, None, 1, "Kích thước A4"))
			la("bấm lần hai không ghi thêm", D.sua_mau(ma, d["ban_luu"], "Kích thước A4").get("xung_dot"), 1)
		la("báo designer", tin, [("mkt_brief", [[w["ds"]]])])
		r = frappe.get_doc(B.DT, ma)
		la("mọi giá của mẫu cũ thôi dùng, còn lý do cũ", ({x.trang_thai for x in r.bao_gia}, "Hỏi lại" in r.bao_gia[0].ly_do, r.gia_nguoi, r.gia_luc), ({D.BG_THAY}, True, None, None))
		gui = lambda khoa, ban: N.gui_gia(k, khoa, ten_nha_in="In Qua Link", so_luong="100", tong="900.000", ban=ban)
		with _Doi("Guest"):
			la("trang chỉ còn tên, không phát file cũ, không nhận giá", (sorted(N.cong_khai(N._doc(k).as_dict())), N._tep(k, 1), gui("khoadoi00001", cu)["cau"]), (["sua", "ten"], None, N.CAU_SUA))
		with _Doi(w["tm"]):
			_nem("đang sửa mẫu thì không ghi giá", lambda: _gia(d1), frappe.PermissionError)
			_nem("đang sửa mẫu thì không đặt in", lambda: D.da_dat(ma, d1["ban_luu"]), frappe.PermissionError)
		with _Doi(w["mkt"]):
			o = _o(w["tag"], loai=B.L_IN, co_khac="A4", dung_cho=D.TIEM, chat_lieu="giấy 300, 100 tờ")
			d2 = B.sua(ma, d1["ban_luu"], o)
			la("đổi được kích thước, bỏ mặt hàng đã nối theo kích thước cũ", (d2["co_khac"], frappe.db.get_value(B.DT, ma, "ma_hang")), ("A4", None))
		with _Doi(w["ds"]):
			d3 = B.nop(ma, d2["ban_luu"], json.dumps([_tep(w["tag"], 9)]))
		with _Doi(w["mkt"]):
			d4 = B.duyet(ma, d3["ban_luu"])
			la("duyệt lại mẫu là chờ báo giá, cùng link", (d4["vong"], d4["dat_in"]["tt"], d4["sua_in"], d4["dat_in"]["link"]["url"].endswith(k)), (2, D.IN_BG, 0, True))
		with _Doi("Guest"):
			x = N.cong_khai(N._doc(k).as_dict())
			la("link cũ phát file mới, kích thước mới", (x["kho"], len(x["tep"]), N._tep(k, 1)[0] == frappe.get_doc("File", {"file_url": d4["tep"][-1]["url"], "attached_to_name": ma}).get_content(encodings=[])), ("A4", 1, True))
			la("giá từ trang mở trước khi đổi thì không nhận", (gui("khoadoi00002", cu), gui("khoadoi00003", None)["ok"], so_gia(ma)), ({"ok": 0, "cau": N.CAU_DOI}, 0, so_cu))
			la("tải lại trang rồi gửi thì nhận", (gui("khoadoi00002", x["dau"]), so_gia(ma)), ({"ok": 1}, so_cu + 1))
		with _Doi(w["tm"]):
			d5 = B.chi_tiet(ma)
			g = d5["dat_in"]["bao_gia"][-1]["ma"]
			la("giá rẻ của mẫu cũ không làm mốc cho mẫu mới", ([x["ngan"] for x in d5["dat_in"]["soat"]["gia"][g]["dau"]], d5["dat_in"]["soat"]["gia"][g]["muc_tieu"]), (["Chưa có giá để so"], None))
			d6 = D.duyet_gia(ma, d5["ban_luu"], d5["dat_in"]["bao_gia"][-1]["ma"])
			d7 = D.da_dat(ma, d6["ban_luu"])
			_nem("đã đặt in thì không đổi mẫu", lambda: D.sua_mau(ma, d7["ban_luu"], "x"), frappe.PermissionError)
		la("không sinh sổ, đơn, hoá đơn, phiếu chi nào", _so_chung_tu(), truoc)


@ca("v1304 thật: soát giá đọc đơn mua đã xác nhận, đơn giá đã gồm thuế; Thu mua nối mặt hàng cũ thì so lại; tin báo mang điểm bất thường; designer không thấy phần soát, không nối được")
def _soat():
	m, w, tin = _mua(), _w(), []
	mon = _dung(m, 8, 8)
	frappe.get_doc("User", w["tm"]).add_roles("Purchase User")
	frappe.db.set_value("Item", mon[0], "item_name", "Hộp giả %s 90x80x70 mm" % w["tag"])
	with um.patch("vagabond.kenh_zalo.bao", lambda *a, **k: tin.append((k.get("ma_tin"), a[3]))), _theo_vai_cua_ca(w):
		with _Doi(w["tm"]):
			don = bg.luu(json.dumps({"ncc": m.ncc, "ngay_can": str(add_days(today(), 3)), "thue": "8%", "gom": 0, "tep": [{"url": _to_bao_gia(w).file_url, "loai": "bao-gia"}],
				"mon": [{"viet": "Hộp", "ma": mon[0], "dvt": m.dvt, "sl": 100, "gia": 5000}]}))["don"]
		po = frappe.get_doc("Purchase Order", don)
		d = _in(w, ten="Hộp giả %s" % w["tag"], co_khac="9 x 8 x 7 cm")
		ma = d["name"]
		giong = lambda: [x["ma"] for x in D._gan_giong(frappe.get_doc(B.DT, ma))]
		la("đơn mua còn nháp không làm mốc", mon[0] in giong(), False)
		po.flags.ignore_permissions = True
		po.submit()
		truoc = _so_chung_tu()
		la("cùng loại, cùng kích thước, cùng tên thì đứng đầu", giong()[:1], [mon[0]])
		with _Doi(w["ds"]):
			d = _gia(d, so_luong=100, tong=800000)
			la("designer không thấy phần soát", d["dat_in"]["soat"], None)
			_nem("designer không nối mặt hàng", lambda: D.gan_ma(ma, d["ban_luu"], mon[0]), frappe.PermissionError)
		g = d["dat_in"]["bao_gia"][0]["ma"]
		dung("tin báo nói mới một nhà báo giá", tin[-1][0] == "tm_gia_in" and "hỏi thêm một nhà in" in tin[-1][1][0])
		with _Doi(w["tm"]):
			la("chưa nối thì gợi ý hàng gần giống", B.chi_tiet(ma)["dat_in"]["soat"]["gan_giong"][0]["ma"], mon[0])
			_nem("mã không có", lambda: D.gan_ma(ma, d["ban_luu"], "KHONG-CO"), frappe.ValidationError)
			d = D.gan_ma(ma, d["ban_luu"], mon[0])
			s = d["dat_in"]["soat"]
			la("giá cũ 5.000 cộng thuế 8%, đúng đơn, đúng nhà", [(x["don"], x["don_gia"], x["ma_nha"], x["so_luong"]) for x in s["lich_su"]], [(don, 5400.0, m.ncc, 100.0)])
			la("mức nên đề nghị", (s["gia"][g]["dau"][0]["muc"], s["gia"][g]["muc_tieu"]["don_gia"], s["gia"][g]["muc_tieu"]["bot"]), ("r", 5400.0, 260000.0))
			with um.patch.object(D, "_soat", side_effect=ValueError("giả lập")):
				la("soát hỏng thì màn vẫn mở, vẫn còn quyền duyệt", (B.chi_tiet(ma)["dat_in"]["soat"]["loi"], B.chi_tiet(ma)["dat_in"]["quyen"]["duyet_gia"]), (1, True))
			d = D.gan_ma(ma, d["ban_luu"], "")
			la("bỏ nối", (d["dat_in"]["ma_hang"], d["dat_in"]["soat"]["lich_su"]), ("", []))
			d = D.gan_ma(ma, d["ban_luu"], mon[0])
		with _Doi(w["ds"]):
			_gia(d, so_luong=100, tong=700000, ten_nha_in="In Khác")
		dung("tin báo mang điểm bất thường", "Đơn giá cao hơn lần trước" in tin[-1][1][0])
		with _Doi(w["tm"]):
			d = B.chi_tiet(ma)
			d = D.duyet_gia(ma, d["ban_luu"], g)
			la("cảnh báo không chặn duyệt", (d["dat_in"]["tt"], d["dat_in"]["soat"]), (D.IN_OK, None))
		la("soát giá không sinh chứng từ nào", _so_chung_tu(), truoc)


@ca("v1200 bản vá execute() tích tin báo giá in cho nhóm giả đang nhận yêu cầu mua, chạy lại không đổi; nhóm thật giữ nguyên")
def _ban_va():
	from vagabond.patches import v1200_tin_gia_in as v
	loc = {"parenttype": "Vagabond Settings", "parentfield": "zalo_nhom"}
	doc = lambda bo: {r.name: r.tin_nhan for r in frappe.get_all("Vagabond Kenh Zalo", filters=dict(loc, name=["not in", bo or [""]]), fields=["name", "tin_nhan"], limit_page_length=0)}
	that, ten, goc = doc([]), [], frappe.get_all
	for i, tn in enumerate((kenh_zalo.TIN_MOC["tm_gia_in"], "kt_kiem_ke_lech")):
		d = frappe.get_doc(dict(doctype="Vagabond Kenh Zalo", parent="Vagabond Settings", idx=910 + i, ten_nhom="Nhóm kiểm 1200 số %d" % i, tin_nhan=tn, bat=0, **loc))
		d.name = "KIEM1200-" + frappe.generate_hash(length=8)
		d.db_insert()
		ten.append(d.name)

	def chi_nhom_ca(dt, *a, **k):
		if dt == "Vagabond Kenh Zalo":
			k = dict(k, filters=dict(k.get("filters") or {}, name=["in", ten]))
		return goc(dt, *a, **k)
	with um.patch.object(frappe, "get_all", side_effect=chi_nhom_ca):
		la("tích một nhóm rồi thôi", (v.execute(), v.execute()), (1, 0))
	la("đúng tin", [frappe.db.get_value("Vagabond Kenh Zalo", n, "tin_nhan") for n in ten], ["%s, tm_gia_in" % kenh_zalo.TIN_MOC["tm_gia_in"], "kt_kiem_ke_lech"])
	la("nhóm thật giữ nguyên", doc(ten), that)


@ca("v1304 thật: bản soạn đơn mở trước khi đổi mẫu, đổi giá thì không lưu được, không chép tờ báo giá mới; soạn lại thì lưu đúng giá mới, đúng một đơn")
def _soan_cu():
	m = _mua()
	mon = _dung(m, 8)
	w = _w()
	frappe.get_doc("User", w["tm"]).add_roles("Purchase User")
	dem = lambda: (frappe.db.count("Purchase Order"), frappe.db.count("File"))  # noqa: E731
	with um.patch("vagabond.kenh_zalo.bao", lambda *a, **k: None), _theo_vai_cua_ca(w):
		ma = _in(w)["name"]

		def duyet(tong):
			"""Ghi và duyệt một giá có tờ báo giá, trả bản soạn đơn của giá đó."""
			d = D.them_gia(ma, B.chi_tiet(ma)["ban_luu"], json.dumps({"nha_in": m.ncc, "so_luong": 100, "tong": tong}), _to_bao_gia(w).name)
			D.duyet_gia(ma, d["ban_luu"], d["dat_in"]["bao_gia"][-1]["ma"])
			return D.soan_don(ma)

		def gui(s):
			x = dict(s["d"], thue=tm.KCT, tep=[])
			x["mon"][0].update(ma=mon[0], dvt=m.dvt)
			return json.dumps(x)
		with _Doi(w["tm"]):
			s1 = duyet(500000)
			D.doi_gia(ma, B.chi_tiet(ma)["ban_luu"], "Nhà in báo lại")
			s2 = duyet(400000)
			truoc = dem()
			_nem("số trên màn là của giá cũ thì không lưu", lambda: bg.luu(gui(s1), brief=ma, nguon=s1["nguon"]), frappe.ValidationError)
			_nem("app cũ không gửi dấu cũng không lưu", lambda: bg.luu(gui(s1), brief=ma), frappe.ValidationError)
			_nem("đọc từng dòng từ bản soạn cũ cũng dừng", lambda: D.tep_soan_don(ma, s1["nguon"]), frappe.ValidationError)
			la("không đơn nào, không tệp nào được tạo", dem(), truoc)
			D.sua_mau(ma, B.chi_tiet(ma)["ban_luu"], "Kích thước A4")
		with _Doi(w["ds"]):
			d = B.nop(ma, B.chi_tiet(ma)["ban_luu"], json.dumps([_tep(w["tag"], 9)]))
		with _Doi(w["mkt"]):
			B.duyet(ma, d["ban_luu"])
		with _Doi(w["tm"]):
			s3 = duyet(400000)
			truoc = dem()
			_nem("cùng số tiền nhưng mẫu đã đổi thì cũng phải soạn lại", lambda: bg.luu(gui(s2), brief=ma, nguon=s2["nguon"]), frappe.ValidationError)
			la("vẫn chưa có đơn", dem(), truoc)
			don = bg.luu(gui(s3), brief=ma, nguon=s3["nguon"])["don"]
			la("soạn lại thì lưu đúng giá đang duyệt", (flt(frappe.db.get_value("Purchase Order", don, "grand_total")), dem()[0]), (400000.0, truoc[0] + 1))
			la("đơn đã có thì bản soạn cũ nhận lại đúng đơn đó", bg.luu(gui(s1), brief=ma, nguon=s1["nguon"]), {"don": don, "da_co": 1})
