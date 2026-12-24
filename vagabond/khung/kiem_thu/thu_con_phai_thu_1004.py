# -*- coding: utf-8 -*-
"""v1007 (anh Việt 24/12/2026): nhân viên giao hàng thu đúng số khách còn nợ.

Khoản cọc từng bị trừ hai lần (`prepaid` đã gồm ô tiền từng kênh) khi đơn chưa có hoá đơn, bị bỏ quên khi
hoá đơn còn nháp, và làm mất cả phần còn lại khi máy điền phương thức theo khoản cọc. Dữ liệu trong ca là giả."""

from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import Doi, ca, gia_lap, la

gia_lap()

import frappe  # noqa: E402

from vagabond import gia_pancake as G, van_don as vd  # noqa: E402
from vagabond.khung.kiem_thu.thu_ho_pancake_1004 import _don, _dong_bo_van_don  # noqa: E402

LOAI = {"Tiền mặt": "Cash", "Chuyển khoản": "Bank", "OnePay": "Bank", "Công nợ": "General", "Hàng tặng": "General"}
COC = {"prepaid": 200000, "transfer_money": 200000, "cod": 340000}
DU = {"prepaid": 540000, "transfer_money": 540000, "cod": 0}


def _loai(ten):
	return None if not ten else LOAI.get(ten) == "Cash"


def _hd(pt="", may=0, ghi_so=0, no=540000):
	return {"name": "HD-GIA", "docstatus": ghi_so, "grand_total": 540000, "outstanding_amount": no, "vgb_pt_thanh_toan": pt, "vgb_pt_do_may": may}


@ca("v1007 khách còn nợ: khoản cọc trừ đúng một lần dù ghi ở ô nào, đơn giảm hết là 0, đơn sổ ERP đọc con_thu")
def _():
	for k in G.O_KENH:
		la("cọc ở ô " + k, G.con_phai_thu(_don(**{"prepaid": 200000, k: 200000})), 340000.0)
		la("chỉ có ô kênh " + k, G.con_phai_thu(_don(**{"prepaid": None, k: 200000})), 340000.0)
	la("cọc hai kênh", G.con_phai_thu(_don(prepaid=300000, cash=100000, transfer_money=200000)), 240000.0)
	la("cọc chưa rõ kênh", G.con_phai_thu(_don(prepaid=200000)), 340000.0)
	la("trả dư", G.con_phai_thu(_don(prepaid=590000)), 0.0)
	la("giảm hết: tổng 0 là số thật", G.con_phai_thu(_don(total_price_after_sub_discount=0)), 0.0)
	la("thiếu ô tổng sau giảm", G.con_phai_thu(_don(total_price_after_sub_discount=None)), 500000.0)
	la("sổ ERP", G.con_phai_thu(_don(so_don_erp=1, con_thu=120000, prepaid=0)), 120000.0)


@ca("v1007 nhịp Vận đơn thu đúng phần còn lại ở mọi trạng thái hoá đơn: chạy thật, đơn mới và đơn đã có")
def _():
	for ten, o, si, can in (
		("cọc, chưa có hoá đơn", COC, None, 340000),
		("cọc, hoá đơn nháp chưa có phương thức", COC, _hd(), 340000),
		("cọc, hoá đơn nháp Tiền mặt", COC, _hd("Tiền mặt"), 340000),
		("cọc, máy điền Chuyển khoản theo khoản cọc", COC, _hd("Chuyển khoản", 1), 340000),
		("cọc, Sales tự chọn Chuyển khoản cho cả đơn", COC, _hd("Chuyển khoản"), 0),
		("cọc, Công nợ", COC, _hd("Công nợ"), 0),
		("cọc, hàng tặng còn sót cờ máy", COC, _hd("Hàng tặng", 1), 0),
		("trả đủ, hoá đơn nháp chưa có phương thức", DU, _hd(), 0),
		("trả đủ, máy điền Chuyển khoản", DU, _hd("Chuyển khoản", 1), 0),
		("chưa trả, hoá đơn nháp", {}, _hd(), 540000),
		("web trả online đủ mà Pancake chưa kịp nhận", {}, _hd("OnePay", 1), 0),
		("đã ghi sổ và hết nợ", {}, _hd("Tiền mặt", 0, 1, 0), 0),
		("đã ghi sổ, khoản cọc chưa cấn vào", COC, _hd("Tiền mặt", 0, 1), 340000),
		("đơn giảm hết", {"total_price_after_sub_discount": 0, "cod": 0}, _hd(), 0)):
		with patch.object(vd, "_pt_thu_tien_mat", _loai):
			la(ten + ": đơn mới", _dong_bo_van_don(_don(**o), None, si), can)
			la(ten + ": đơn đã có", _dong_bo_van_don(_don(**o), 999, si), can)


@ca("v1007 đơn web trả online mà Pancake chưa nhận: không thu lần hai, đơn tăng tiền hay phí giao trả sau thì thu đúng phần thiếu")
def _():
	du, tang = {"900001": 540000}, {"total_price_after_sub_discount": 640000}
	for ten, o, si, web, can in (
		("chưa có hoá đơn, Pancake chưa ghi gì", {}, None, du, 0),
		("chưa có hoá đơn, Pancake còn cọc cũ", COC, None, du, 0),
		("máy điền OnePay, Pancake còn cọc cũ", COC, _hd("OnePay", 1), du, 0),
		("hoá đơn nháp chưa có phương thức", COC, _hd(), du, 0),
		("Pancake đã nhận đủ: không trừ hai lần", dict(DU, **tang), None, du, 100000),
		("đơn tăng tiền sau khi trả online", tang, _hd("OnePay", 1), du, 100000),
		("trả online tiền bánh, phí giao trả khi nhận", {}, None, {"900001": 500000}, 40000),
		("đơn khác trả online", {}, None, {"900009": 540000}, 540000),
		("đơn sổ ERP chưa nhận khoản online", {"so_don_erp": 1, "con_thu": 540000}, None, du, 0),
		("đơn sổ ERP đã nhận", {"so_don_erp": 1, "con_thu": 0}, None, du, 0),
		("đơn sổ ERP còn nợ một phần", {"so_don_erp": 1, "con_thu": 40000}, None, {"900001": 300000}, 40000)):
		with patch.object(vd, "_pt_thu_tien_mat", _loai):
			la(ten + ": đơn mới", _dong_bo_van_don(_don(**o), None, si, None, web), can)
			la(ten + ": đơn đã có", _dong_bo_van_don(_don(**o), 999, si, None, web), can)


@ca("v1007 hoá đơn đã ghi sổ: không thu quá số còn nợ trên sổ dù quầy đã thu một phần; đơn tăng sau khi ghi sổ thì thu thêm phần tăng")
def _():
	quay = {"900001": {"so": 540000, "moc": 540000, "tay_truoc": 0, "web": False, "pt": "Tiền mặt"}}
	tang = {"total_price_after_sub_discount": 640000}
	for ten, o, hd, thu, web, can in (
		("quầy thu một phần, kế toán ghi thu phần còn lại", tang, dict(_hd("Tiền mặt", 0, 1, 0), grand_total=640000), quay, None, 0),
		("quầy thu một phần, sổ còn nợ phần còn lại", tang, dict(_hd("Tiền mặt", 0, 1, 100000), grand_total=640000), quay, None, 100000),
		("sổ chưa cấn khoản quầy thu", tang, dict(_hd("Tiền mặt", 0, 1, 640000), grand_total=640000), quay, None, 100000),
		("đơn tăng sau khi ghi sổ, quầy đã thu", tang, _hd("Tiền mặt", 0, 1, 0), quay, None, 100000),
		("đơn tăng sau khi ghi sổ, chưa ai thu", tang, _hd("Tiền mặt", 0, 1), None, None, 640000),
		("Sales gỡ khoản cọc ghi nhầm sau khi quầy thu: khách còn nợ khoản đó", {}, None,
			{"900001": {"so": 340000, "moc": 540000, "tay_truoc": 200000, "web": False, "pt": "Tiền mặt"}}, None, 200000),
		("kế toán ghi thu đủ, Pancake chưa biết", {}, _hd("Tiền mặt", 0, 1, 0), None, None, 0),
		("đơn giảm sau khi ghi sổ", {"total_price_after_sub_discount": 500000}, _hd("Tiền mặt", 0, 1), None, None, 500000)):
		with patch.object(vd, "_pt_thu_tien_mat", _loai):
			la(ten + ": đơn mới", _dong_bo_van_don(_don(**o), None, hd, thu, web), can)
			la(ten + ": đơn đã có", _dong_bo_van_don(_don(**o), 999, hd, thu, web), can)


@ca("v1007 nhịp tạo vận đơn gặp đơn thiếu ô tiền: lấy theo hoá đơn, chưa có hoá đơn thì hoãn kèm câu báo, không ghi 0")
def _():
	thieu = {"id": "900001", "display_id": "900001", "status": 1}
	with patch.object(vd, "_pt_thu_tien_mat", _loai):
		la("hoá đơn nháp", _dong_bo_van_don(thieu, None, _hd("Tiền mặt")), 540000.0)
		la("thiếu riêng ô tổng: vẫn trừ khoản cọc", _dong_bo_van_don(dict(thieu, prepaid=200000, transfer_money=200000), None, _hd("Tiền mặt")), 340000.0)
		la("thiếu riêng ô tổng, lập tay", vd._thu_theo_hoa_don(dict(thieu, prepaid=200000), Doi(_hd("Tiền mặt")), ""), 340000.0)
		la("có tổng mới, thiếu ô đã trả", _dong_bo_van_don(dict(thieu, total_price_after_sub_discount=640000), None, _hd("Tiền mặt")), 640000.0)
		la("trả online đủ", _dong_bo_van_don(thieu, None, _hd("Tiền mặt"), None, {"900001": 540000}), 0.0)
		la("hoá đơn ghi sổ hết nợ", _dong_bo_van_don(thieu, None, _hd("Tiền mặt", 0, 1, 0)), 0.0)
		la("máy điền mà thiếu ô đã trả: không biết", vd._thu_khi_giao(thieu, _hd("Chuyển khoản", 1), None), None)
		la("hàng tặng", vd._thu_khi_giao(thieu, _hd("Hàng tặng", 1), None), 0.0)
	la("không nguồn nào biết", vd._thu_khi_giao(thieu, None, None), None)

	class _Hoan(Exception):
		pass

	def nem(cau, *a):
		raise _Hoan(cau)
	with patch.object(frappe, "throw", nem, create=True):
		try:
			la("phải hoãn", vd._thu_don_moi(thieu, None, None, 0), "hoãn")
		except _Hoan as e:
			la("câu báo", "chưa tạo vận đơn" in str(e), True)
		with patch.object(vd, "_pt_thu_tien_mat", _loai):
			for ten, o in (("không đọc được Pancake", {}), ("thiếu ô tiền", thieu)):
				try:
					la(ten, vd._thu_theo_hoa_don(o, Doi(_hd("Chuyển khoản", 1)), ""), "chặn")
				except _Hoan as e:
					la(ten + ": câu báo", "gõ số tiền thu hộ" in str(e), True)
			la("người tự chọn chuyển khoản thì lập được", vd._thu_theo_hoa_don({}, Doi(_hd("Chuyển khoản")), ""), 0.0)
		la("đơn đủ số thì tạo", vd._thu_don_moi(_don(), None, None, 0), 540000.0)


@ca("v1007 một phép duy nhất tính tiền nhân viên giao hàng phải thu: không đường nào tự gọi phép trừ riêng")
def _():
	import inspect

	ma = inspect.getsource(vd)
	la("con_sau_quay chỉ gọi trong một hàm", ma.count("con_sau_quay("), 1)
	la("con_phai_thu gọi ở phép chung và ở phép hỏi cọc", ma.count("con_phai_thu("), 2)


@ca("v1007 số khách trả online đọc theo cả hai mã đơn, bỏ đơn web đã huỷ")
def _():
	from vagabond import thanh_toan_web as ttw

	cau = []

	def doc(c, g=None, **k):
		cau.append((c, g))
		return [Doi(pancake_id="900002", pancake_display_id="gia3", vgb_tt_da_thu=200000)]
	with patch.object(frappe.db, "sql", doc, create=True):
		la("khoản", ttw.da_tra_online(["900002", " gia3 ", None, ""]), {"900002": 200000.0, "GIA3": 200000.0})
		la("không có mã thì không hỏi", (ttw.da_tra_online([None, ""]), len(cau)), ({}, 1))
	la("mã hỏi", cau[0][1], {"ma": ("900002", "GIA3")})
	la("bỏ đơn huỷ", "trang_thai != 'Da huy'" in cau[0][0], True)


@ca("v1007 đơn thiếu ô tiền, vận đơn đã có: chỉ hạ khi có nguồn chắc, không nâng, không biết thì giữ; chạy thật cả lớp giữ trường")
def _():
	thieu, tong_thieu = {"id": "900001", "display_id": "900001", "status": 1}, dict({"id": "900001", "display_id": "900001", "status": 1}, prepaid=200000, transfer_money=200000)
	for ten, o, cu, si, quay, web, can in (
		("chưa có hoá đơn: giữ", thieu, 123, None, None, None, 123),
		("chỉ thiếu ô tổng, chưa có hoá đơn: giữ", tong_thieu, 123, None, None, None, 123),
		("hoá đơn nháp, đang ghi phần còn lại: không nâng", thieu, 340000, _hd("Tiền mặt"), None, None, 340000),
		("máy điền theo khoản cọc: giữ", thieu, 340000, _hd("Chuyển khoản", 1), None, None, 340000),
		("Sales chọn chuyển khoản", thieu, 540000, _hd("Chuyển khoản"), None, None, 0),
		("hoá đơn ghi sổ hết nợ", thieu, 540000, _hd("Tiền mặt", 0, 1, 0), None, None, 0),
		("khách vừa trả online", thieu, 540000, _hd("OnePay", 1), None, {"900001": 540000}, 0),
		("quầy vừa thu nốt", thieu, 340000, _hd("Tiền mặt"), {"900001": {"so": 340000, "moc": 540000, "tay_truoc": 0, "web": False, "pt": "Tiền mặt"}}, None, 0),
		("cọc, quầy thu nốt, đơn tăng, máy điền theo khoản cọc", dict(thieu, total_price_after_sub_discount=640000), 100000,
			_hd("Chuyển khoản", 1), {"900001": {"so": 340000, "moc": 540000, "tay_truoc": 0, "web": False, "pt": "Tiền mặt"}}, None, 100000),
		("như trên, đơn không tăng", dict(thieu, total_price_after_sub_discount=540000), 100000,
			_hd("Chuyển khoản", 1), {"900001": {"so": 340000, "moc": 540000, "tay_truoc": 0, "web": False, "pt": "Tiền mặt"}}, None, 0),
		("đủ ô, máy điền, Sales gỡ cọc ghi nhầm sau khi quầy thu", _don(prepaid=100000, transfer_money=100000), 999,
			_hd("Chuyển khoản", 1), {"900001": {"so": 340000, "moc": 540000, "tay_truoc": 200000, "web": False, "pt": "Tiền mặt"}}, None, 100000),
		("thiếu ô tổng, còn khoản cọc", tong_thieu, 540000, _hd("Tiền mặt"), None, None, 340000)):
		with patch.object(vd, "_pt_thu_tien_mat", _loai):
			la(ten, _dong_bo_van_don(o, cu, si, quay, web), can)


@ca("v1007 lập vận đơn tay từ hoá đơn: cùng phép với nhịp đồng bộ; hoá đơn hết nợ thì không thu cả tổng")
def _():
	def tao(o, si, quay=None, web=None):
		with patch.object(vd, "_pt_thu_tien_mat", _loai), patch.object(vd, "_quay_da_thu", lambda ds: quay or {}), \
			patch.object(vd, "_web_da_tra", lambda ds: web or {}):
			return vd._thu_theo_hoa_don(o, Doi(si), "900001" if o or web or quay else "")
	web = {"900001": 540000}
	la("web trả đủ, Pancake còn cọc", tao(_don(**COC), _hd("OnePay", 1), web=web), 0.0)
	la("web trả đủ, không đọc được Pancake", tao({}, _hd(), web=web), 0.0)
	quay = {"900001": {"so": 340000, "moc": 540000, "tay_truoc": 200000, "web": False, "pt": "Tiền mặt"}}
	la("cọc rồi quầy thu nốt, không đọc được Pancake", tao({}, _hd("Tiền mặt"), quay), 0.0)
	la("quầy thu nốt, đơn tăng tiền, không đọc được Pancake", tao({}, dict(_hd("Tiền mặt"), grand_total=640000), quay), 100000.0)
	the = {"900001": dict(quay["900001"], pt="Chuyển khoản")}
	la("hoá đơn mang cách quầy thu, đơn tăng tiền, không đọc được Pancake",
		tao({}, dict(_hd("Chuyển khoản", 1), grand_total=640000), the), 100000.0)
	la("Pancake trả đơn thiếu ô tiền", tao({"id": "900001"}, _hd()), 540000.0)
	la("web trả đủ, không đọc được Pancake, hoá đơn ghi sổ còn nợ", tao({}, _hd(ghi_so=1), web=web), 0.0)
	la("cọc", tao(_don(**COC), _hd()), 340000.0)
	la("quầy đã thu", tao(_don(), _hd(), {"900001": {"so": 540000, "moc": 540000, "pt": "Tiền mặt"}}), 0.0)
	la("không có đơn Pancake, nháp", tao({}, _hd()), 540000.0)
	la("không có đơn Pancake, đã ghi sổ hết nợ", tao({}, _hd(ghi_so=1, no=0)), 0.0)
	la("không có đơn Pancake, chuyển khoản", tao({}, _hd("Chuyển khoản")), 0.0)


@ca("v1007 Đối soát COD và nút Đã nhận đủ cùng một số: phần còn lại của đơn cọc không bị xoá về 0, đơn trả sau vẫn về 0")
def _():
	don = {"P1": (340000, _hd("Chuyển khoản", 1)), "P2": (540000, _hd("Chuyển khoản", 1)), "P3": (340000, _hd("Chuyển khoản")),
		"P4": (540000, _hd("Tiền mặt")), "P5": (540000, _hd())}
	vds = [Doi(name="VD-" + p, ma_don=p, khach="Khách Giả", shipper="giao@gia", kenh="Shipper nội bộ", tien_thu_ho=t,
		da_doi_soat=0, chuyen="", pancake_id=p, hoa_don="") for p, (t, _s) in don.items()]
	ghi = []

	def get_all(dt, **k):
		return vds if dt == "Van Don" else [Doi(s, custom_pancake_id=p) for p, (_t, s) in don.items()]

	def get_value(dt, loc, *a, **k):
		return "Giao Giả" if dt == "User" else Doi(don[loc["custom_pancake_id"]][1])
	with patch.object(vd, "_pt_thu_tien_mat", _loai), patch.object(vd, "_la_sales", lambda: True), \
		patch.object(frappe, "get_all", get_all, create=True), patch.object(frappe.db, "get_value", get_value, create=True), \
		patch.object(frappe.db, "set_value", lambda *a, **k: None, create=True), patch.object(frappe.db, "commit", lambda: None, create=True), \
		patch.object(frappe, "session", Doi(user="sales@gia"), create=True), \
		patch.object(frappe, "get_doc", lambda d: Doi(insert=lambda **k: ghi.append(d["content"])), create=True):
		g = vd.doi_soat_cod("2026-12-24")[0]
		vd.xac_nhan_cod("giao@gia", "2026-12-24")
	la("từng đơn", {d["ma_don"]: (d["cod"], d["chua_ro"], d["coc"]) for d in g["don"]},
		{"P1": (340000.0, 1, 1), "P2": (0.0, 0, 0), "P3": (0.0, 0, 0), "P4": (540000.0, 0, 0), "P5": (540000.0, 1, 0)})
	la("tổng", g["tong_cod"], 1420000.0)
	la("nút Đã nhận đủ ghi cùng số", "1420000" in ghi[0], True)
