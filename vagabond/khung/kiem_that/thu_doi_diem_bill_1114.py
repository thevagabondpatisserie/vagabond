"""v1114: đổi điểm tích lũy trên bill Tạm tính khách gọi qua QR, chạy trên ERPNext thật.

Đi đúng các cửa: khách (Guest) gọi món bằng link ký thật, thu ngân nhận thành bill Tạm
tính, quầy gắn khách thành viên, xin mã, xác nhận, bỏ dùng điểm, trừ lại số khác, chốt
bill rồi ghi sổ. Đối chiếu sổ điểm, hoá đơn và sổ cái. Khách, điểm, món đều lập trong ca;
mã xác nhận sinh cố định và KHÔNG gửi đi đâu (_gui_zns thay bằng bản giả).
"""
import json
from unittest.mock import patch

import frappe
from frappe.utils import add_days, flt, getdate, today

from vagabond import ban_hang, diem_ban, diem_otp, khach_hang, nhap_khach, tich_diem_ban, uu_dai_ban
from vagabond import goi_mon_ban as g
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_cua_thue_243 import _nen
from vagabond.khung.kiem_that.thu_goi_mon_ban_638 import _tra

MA = "246810"
CD = {"quy_doi": 1.0, "tran_pt": 50.0, "otp_giay": 180, "bill_toi_thieu": 10000.0, "gia_lap": 1, "mau_zns": ""}


def _khach(sdt, ten, diem):
	kh = nhap_khach.khach_cho_don(sdt, ten, "Ca kiểm v1114")
	_DA_TAO.append(("Customer", kh))
	khach_hang._ghi_so_diem(kh, diem, "So du dau ky", ghi_chu="Ca kiểm v1114")
	return kh


def _du(kh):
	return flt(frappe.db.sql("select sum(diem) from `tabVagabond So Diem` where khach = %s", (kh,))[0][0])


def _chan(nhan, fn, chu):
	"""Phải ném lỗi có đúng câu; không ném là đỏ."""
	try:
		fn()
	except frappe.ValidationError as e:
		dung("%s (%s)" % (nhan, e), chu in str(e))
	else:
		dung(nhan + ": phải bị chặn", False)


@ca("v1114 bill gọi món qua QR: gắn khách, trừ điểm bằng mã, bỏ, trừ lại, chốt, ghi sổ; sổ điểm, hoá đơn và sổ cái khớp nhau")
def _tron_vong():
	cty, tk_thue, _mau = _nen()
	quay = next((d for d in diem_ban.ds(chi_bat=True) if d["quay"] and d["ma"] in diem_ban.diem_cua_nguon(g.NGUON_TAO)), None)
	dung("có điểm bán có quầy nhận Tại chỗ", quay)
	if not quay:
		return
	ma = _tra(50000)
	gia = g.gia_mon(ma, diem_ban.gia_rieng(quay["ma"]), 50000)
	ban = 84
	k = g.khoa_ban(g._bi_mat(), quay["ma"], ban)
	le = frappe.db.get_value("Customer", {"disabled": 0, "is_internal_customer": 0}, "name")
	with patch.object(g, "_gio_mo_cua", return_value={"dang_mo": True, "gio": "7:00 - 22:00"}), \
			patch.object(ban_hang, "_cong_ty", return_value=cty), patch.object(ban_hang, "_khach_le", return_value=le), \
			patch.object(ban_hang, "KHACH_LE", le), patch.object(diem_otp, "_cd", return_value=CD), \
			patch.object(diem_otp, "_sinh_ma", return_value=MA), patch.object(diem_otp, "_gui_zns", return_value=(True, "", True)):
		a = _khach("0909111401", "Khách Mẫu Một", 200000)
		b = _khach("0909111402", "Khách Mẫu Hai", 50000)
		truoc = frappe.session.user
		try:
			frappe.set_user("Guest")
			r = g.goi(diem=quay["ma"], ban=ban, k=k, nonce="KT1114" + frappe.generate_hash(length=24), mon=json.dumps([{"ma": ma, "sl": 4}]))
		finally:
			frappe.set_user(truoc)
		la("khách gọi được (%s)" % (r or {}).get("cau"), (r or {}).get("ok"), 1)
		if not (r or {}).get("ok"):
			return
		_DA_TAO.append((g.DT, r["ma"]))
		n = khong_nem("thu ngân nhận đơn", lambda: g.nhan(r["ma"]))
		if not n:
			return
		hd = n["hoa_don"]
		_DA_TAO.append(("Sales Invoice", hd))
		tong = flt(4 * gia)

		def so():
			x = frappe.db.get_value("Sales Invoice", hd, ["vgb_giam_diem", "discount_amount", "grand_total"], as_dict=True)
			return flt(x.vgb_giam_diem), flt(x.discount_amount), flt(x.grand_total)

		la("chưa gắn khách thì không dùng điểm được", diem_otp.tinh_trang(hd)["dung_duoc"], 0)
		khong_nem("gắn khách", lambda: tich_diem_ban.gan_quay(hd, khach=a))
		tt = diem_otp.tinh_trang(hd)
		la("khách dùng được tối đa một nửa bill", (tt["dung_duoc"], flt(tt["so_du"]), flt(tt["toi_da"])), (1, 200000.0, tong / 2))

		khong_nem("xin mã", lambda: diem_otp.xin_ma(hd, 60000, tu_bill=1))
		la("xin mã chưa đổi gì", (_du(a), so()), (200000.0, (0.0, 0.0, tong)))
		khong_nem("xác nhận", lambda: diem_otp.xac_nhan(hd, MA, tu_bill=1))
		la("trừ đúng", (_du(a), so()), (140000.0, (60000.0, 60000.0, tong - 60000)))
		_chan("nhập lại mã cũ", lambda: diem_otp.xac_nhan(hd, MA, tu_bill=1), "")
		khong_nem("bỏ dùng điểm", lambda: diem_otp.go_luot_tru(hd, tu_bill=1))
		la("trả đủ, bill về giá cũ", (_du(a), so()), (200000.0, (0.0, 0.0, tong)))
		_chan("bỏ lần hai", lambda: diem_otp.go_luot_tru(hd, tu_bill=1), "")
		la("không trả hai lần", _du(a), 200000.0)

		khong_nem("xin mã lại", lambda: diem_otp.xin_ma(hd, 40000, tu_bill=1))
		khong_nem("trừ lại", lambda: diem_otp.xac_nhan(hd, MA, tu_bill=1))
		la("đang dùng điểm mà đổi khách: máy trả lại đủ", tich_diem_ban.gan_quay(hd, khach=b)["tra_diem"], 40000)
		la("điểm khách cũ, bill, khách mới", (_du(a), so(), frappe.db.get_value("Sales Invoice", hd, "customer")), (200000.0, (0.0, 0.0, tong), b))
		khong_nem("xin mã cho khách mới", lambda: diem_otp.xin_ma(hd, 30000, tu_bill=1))
		khong_nem("trừ của khách mới", lambda: diem_otp.xac_nhan(hd, MA, tu_bill=1))
		la("trừ đúng khách mới", (_du(a), _du(b), so()), (200000.0, 20000.0, (30000.0, 30000.0, tong - 30000)))

		khong_nem("chốt bill", lambda: ban_hang.pos_chot(hd, pt="Tiền mặt"))
		la("chốt không đổi số tiền", so(), (30000.0, 30000.0, tong - 30000))
		_chan("chốt rồi không bỏ được", lambda: diem_otp.go_luot_tru(hd, tu_bill=1), "đã chốt")
		_chan("chốt rồi không xin mã được", lambda: diem_otp.xin_ma(hd, 1000, tu_bill=1), "đã chốt")
		la("sổ điểm không đổi", _du(b), 20000.0)

		si = frappe.get_doc("Sales Invoice", hd)
		khong_nem("chuẩn bị ghi sổ", lambda: ban_hang._chuan_bi_ghi_so(si))
		khong_nem("ghi sổ", lambda: si.submit())
		si.reload()
		la("đã ghi sổ, đúng tiền khách trả", (si.docstatus, flt(si.grand_total)), (1, tong - 30000))
		gl = frappe.get_all("GL Entry", filters={"voucher_type": "Sales Invoice", "voucher_no": hd, "is_cancelled": 0},
			fields=["account", "debit", "credit"], limit_page_length=0)

		def rong(tk):
			return round(sum(flt(x.credit) - flt(x.debit) for x in gl if x.account == tk))
		la("sổ cái cân", round(sum(flt(x.debit) - flt(x.credit) for x in gl)), 0)
		la("Có thuế đầu ra đúng số thuế trên hoá đơn sau khi trừ điểm", rong(tk_thue), round(flt(si.total_taxes_and_charges)))
		thu = {d.income_account for d in si.items}
		la("Có doanh thu bằng tiền khách trả trừ thuế", sum(rong(t) for t in thu), round(flt(si.grand_total) - flt(si.total_taxes_and_charges)))
		tm = frappe.db.get_value("Mode of Payment Account", {"parent": "Tiền mặt", "company": cty}, "default_account")
		co_thu = tm and any(x.account == tm for x in gl)
		la("Nợ %s đúng tiền khách trả" % ("tiền mặt" if co_thu else "phải thu"), -rong(tm if co_thu else si.debit_to), round(tong - 30000))


@ca("v1114 đổi khách nợ của đơn nháp giữa hai khách đều có liên hệ: ERPNext lưu được, liên hệ theo khách mới")
def _doi_khach_no():
	cty, _tk, _mau = _nen()
	quay = next((d for d in diem_ban.ds(chi_bat=True) if d["quay"] and d["ma"] in diem_ban.diem_cua_nguon(g.NGUON_TAO)), None)
	le = frappe.db.get_value("Customer", {"disabled": 0, "is_internal_customer": 0}, "name")
	with patch.object(ban_hang, "_cong_ty", return_value=cty), patch.object(ban_hang, "_khach_le", return_value=le):
		r = khong_nem("lập bill", lambda: ban_hang.tao_don_tay(nguon=g.NGUON_TAO, quay=quay["ma"],
			items=[dict(item_code=_tra(40000), qty=1, rate=40000)], tam_tinh=1))
		if not r:
			return
		_DA_TAO.append(("Sales Invoice", r["name"]))
		for kh in (_khach("0909111405", "Khách Mẫu Năm", 1000), _khach("0909111406", "Khách Mẫu Sáu", 1000)):
			khong_nem("gán khách nợ " + kh, lambda: ban_hang.luu_khach_no(r["name"], kh))
			x = frappe.db.get_value("Sales Invoice", r["name"], ["customer", "contact_person"], as_dict=True)
			la("đứng tên khách mới", x.customer, kh)
			if x.contact_person:
				dung("liên hệ của đúng khách", frappe.db.exists("Dynamic Link", {"parenttype": "Contact", "parent": x.contact_person, "link_doctype": "Customer", "link_name": kh}))


@ca("v1114 bill Tạm tính ngày trước còn treo: máy chủ trả kèm khi xem hôm nay, không tính bill của ngày đang xem")
def _tam_cu():
	cty, _tk, _mau = _nen()
	quay = next((d for d in diem_ban.ds(chi_bat=True) if d["quay"] and d["ma"] in diem_ban.diem_cua_nguon(g.NGUON_TAO)), None)
	le = frappe.db.get_value("Customer", {"disabled": 0, "is_internal_customer": 0}, "name")
	with patch.object(ban_hang, "_cong_ty", return_value=cty), patch.object(ban_hang, "_khach_le", return_value=le):
		r = khong_nem("lập bill tạm tính", lambda: ban_hang.tao_don_tay(nguon=g.NGUON_TAO, quay=quay["ma"],
			items=[dict(item_code=_tra(40000), qty=1, rate=40000)], tam_tinh=1))
		if not r:
			return
		_DA_TAO.append(("Sales Invoice", r["name"]))
		frappe.db.set_value("Sales Invoice", r["name"], "posting_date", add_days(today(), -1), update_modified=False)

		def con(ngay):
			# Gọi thẳng phép đọc: pos_ds_bill đọc cột vgb_ghi_chu chỉ có trên site, bench cài mới không có.
			return r["name"] in [x["name"] for x in ban_hang._tam_tinh_ngay_truoc(ban_hang._loc_diem_ban(quay["ma"]), getdate(ngay))]
		la("xem hôm nay thì có", con(today()), True)
		la("bill của đúng ngày đang xem không tính là ngày trước", con(add_days(today(), -1)), False)
		frappe.db.set_value("Sales Invoice", r["name"], "vgb_huy", 1, update_modified=False)
		la("huỷ rồi thì hết nhắc", con(today()), False)


@ca("v1114 khách tự dùng điểm trên trang gọi món (Guest): trừ đúng trần, bấm hai lần chỉ trừ một, số khác không đụng được, bỏ thì trả đủ, chốt rồi thì thôi")
def _khach_tu_dung():
	cty, tk_thue, _mau = _nen()
	quay = next((d for d in diem_ban.ds(chi_bat=True) if d["quay"] and d["ma"] in diem_ban.diem_cua_nguon(g.NGUON_TAO)), None)
	dung("có điểm bán có quầy nhận Tại chỗ", quay)
	if not quay:
		return
	ma = _tra(50000)
	ban = 85
	k = g.khoa_ban(g._bi_mat(), quay["ma"], ban)
	le = frappe.db.get_value("Customer", {"disabled": 0, "is_internal_customer": 0}, "name")
	with patch.object(g, "_gio_mo_cua", return_value={"dang_mo": True, "gio": "7:00 - 22:00"}), \
			patch.object(ban_hang, "_cong_ty", return_value=cty), patch.object(ban_hang, "_khach_le", return_value=le), \
			patch.object(ban_hang, "KHACH_LE", le), patch.object(diem_otp, "_cd", return_value=CD):
		a = _khach("0909111403", "Khách Mẫu Ba", 500000)
		b = _khach("0909111404", "Khách Mẫu Bốn", 500000)

		def khach_goi(fn, kh=None, sdt="0909111403", **kw):
			"""Gọi đúng như trang khách: phiên Guest, số đã đăng nhập là sdt."""
			truoc = frappe.session.user
			try:
				frappe.set_user("Guest")
				with patch.object(uu_dai_ban, "_phien", return_value=(sdt if kh else None, kh)):
					return fn(**dict(dict(diem=quay["ma"], ban=ban, k=k), **kw))
			finally:
				frappe.set_user(truoc)

		r = khach_goi(g.goi, nonce="KT1114" + frappe.generate_hash(length=24), mon=json.dumps([{"ma": ma, "sl": 4}]))
		la("khách gọi được (%s)" % (r or {}).get("cau"), (r or {}).get("ok"), 1)
		if not (r or {}).get("ok"):
			return
		_DA_TAO.append((g.DT, r["ma"]))
		n = khong_nem("thu ngân nhận đơn", lambda: g.nhan(r["ma"]))
		if not n:
			return
		hd = n["hoa_don"]
		_DA_TAO.append(("Sales Invoice", hd))
		tong = flt(frappe.db.get_value("Sales Invoice", hd, "grand_total"))
		nua = flt(int(tong / 2))

		def so():
			x = frappe.db.get_value("Sales Invoice", hd, ["vgb_giam_diem", "discount_amount", "grand_total"], as_dict=True)
			return flt(x.vgb_giam_diem), flt(x.discount_amount), flt(x.grand_total)

		la("bill chưa gắn số thì không trừ", (khach_goi(tich_diem_ban.dung_diem, a)["ok"], _du(a), so()), (0, 500000.0, (0.0, 0.0, tong)))
		khong_nem("gắn khách", lambda: tich_diem_ban.gan_quay(hd, khach=a))
		la("chưa đăng nhập, sai khoá bàn, số khác đều không trừ", (
			khach_goi(tich_diem_ban.dung_diem)["ok"], khach_goi(tich_diem_ban.dung_diem, a, k="0" * 16)["ok"],
			khach_goi(tich_diem_ban.dung_diem, b, "0909111404")["ok"], _du(a), _du(b), so()),
			(0, 0, 0, 500000.0, 500000.0, (0.0, 0.0, tong)))

		kq = khong_nem("khách bấm Dùng", lambda: khach_goi(tich_diem_ban.dung_diem, a)) or {}
		la("trừ đúng một nửa bill", (kq.get("ok"), flt(kq.get("tong")), _du(a), so()), (1, tong - nua, 500000.0 - nua, (nua, nua, tong - nua)))
		la("bấm lần hai không trừ thêm", (khach_goi(tich_diem_ban.dung_diem, a)["ok"], _du(a), so()), (0, 500000.0 - nua, (nua, nua, tong - nua)))
		la("số khác không bỏ được", (khach_goi(tich_diem_ban.bo_diem, b, "0909111404")["ok"], _du(b), so()), (0, 500000.0, (nua, nua, tong - nua)))
		la("quầy thấy đang dùng điểm", flt(diem_otp.tinh_trang(hd)["da_tru"]), nua)

		khong_nem("khách bấm Bỏ", lambda: khach_goi(tich_diem_ban.bo_diem, a))
		la("trả đủ, bill về giá cũ", (_du(a), so()), (500000.0, (0.0, 0.0, tong)))
		khong_nem("bỏ lần hai", lambda: khach_goi(tich_diem_ban.bo_diem, a))
		la("không trả hai lần", (_du(a), so()), (500000.0, (0.0, 0.0, tong)))

		khong_nem("dùng lại", lambda: khach_goi(tich_diem_ban.dung_diem, a))
		khong_nem("chốt bill", lambda: ban_hang.pos_chot(hd, pt="Tiền mặt"))
		la("chốt rồi khách không bỏ, không dùng thêm", (khach_goi(tich_diem_ban.bo_diem, a)["ok"], khach_goi(tich_diem_ban.dung_diem, a)["ok"],
			_du(a), so()), (0, 0, 500000.0 - nua, (nua, nua, tong - nua)))
		si = frappe.get_doc("Sales Invoice", hd)
		khong_nem("chuẩn bị ghi sổ", lambda: ban_hang._chuan_bi_ghi_so(si))
		khong_nem("ghi sổ", lambda: si.submit())
		si.reload()
		gl = frappe.get_all("GL Entry", filters={"voucher_type": "Sales Invoice", "voucher_no": hd, "is_cancelled": 0},
			fields=["account", "debit", "credit"], limit_page_length=0)
		thu = {d.income_account for d in si.items}

		def co(ds):
			return round(sum(flt(x.credit) - flt(x.debit) for x in gl if x.account in ds))
		la("sổ cái: cân, thuế và doanh thu theo tiền khách trả", (flt(si.grand_total), co({x.account for x in gl}), co({tk_thue}), co(thu)),
			(tong - nua, 0, round(flt(si.total_taxes_and_charges)), round(tong - nua - flt(si.total_taxes_and_charges))))
