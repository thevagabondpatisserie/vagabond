"""v1019 ca TÍCH HỢP: đơn event đợt 2 (anh Việt 24/12/2026).

1. Tiền của đơn bằng mọi cách trả: Sales ghi khách đã trả (phiếu nạp trả trước, tiền mặt) gắn đơn, máy chọn
   hoặc lập phiếu thanh toán của đơn, chặn thu vượt giá gói, chặn tài khoản cá nhân Giám đốc, chặn khách khác.
   KẾ TOÁN GHI SỔ là thao tác duyệt: sổ cái Nợ tài khoản tiền / Có phải thu đúng khách đúng số; phiếu thanh
   toán cộng tiền lúc ghi sổ, huỷ phiếu nạp thì trừ lại. Đề nghị thanh toán (tao_phieu) nhận trạng thái có dấu.
2. Bánh công ty làm từ món có sẵn: bánh gốc phải có công thức, hộp phải là bao bì; việc các bộ phận bấm xong
   theo bản, khách đổi cỡ thì Thu mua mở lại; Việc cần làm có dòng; Xuất cho event điền sẵn nguyên liệu, hộp.

Dữ liệu GIẢ của ca, chạy trong điểm lưu (nen.py), commit bị khoá, tin Zalo chỉ ghi lại. Phiếu thanh toán và
phiếu nạp thật giữ nguyên (so trước, sau).
"""

import json
from unittest.mock import patch

import frappe
from frappe.utils import add_days, cint, flt, nowdate

from vagabond.khung.kiem_that.nen import _DA_TAO, ca, cau_loi, dung, khong_nem, la


def _nem(ham):
	try:
		ham()
	except Exception as e:
		return cau_loi(e)
	return ""


def _nhom_thuong():
	"""Nhóm lá ngoài nhóm Bao bì: món giả thường không được rơi vào Bao bì (bị lọc khỏi công thức gốc)."""
	from vagabond.de_xuat_cong_thuc import NHOM_BAO_BI

	return frappe.db.get_value("Item Group", {"is_group": 0, "name": ["not in", list(NHOM_BAO_BI)]}, "name")


def _item(duoi, nhom=None, ton=0):
	ma = "KIEMEV1019-%s-%s" % (duoi, frappe.generate_hash(length=5).upper())
	d = frappe.get_doc(dict(doctype="Item", item_code=ma, item_name="Món kiểm 1019 %s" % duoi,
		item_group=nhom or _nhom_thuong(),
		stock_uom=frappe.db.get_value("UOM", {}, "name"), is_stock_item=ton, is_sales_item=1))
	d.insert(ignore_permissions=True)
	return ma


def _don(khach, mon, gia=30000000, ngay=None, co_in=0, nd_in=""):
	return json.dumps({"ten": "Bánh công ty kiểm 1019", "loai": "Teabreak", "ngay": ngay or add_days(nowdate(), 10), "gio": "08:00",
		"dia_diem": "Địa điểm giả", "so_khach": 0, "gia_tri": gia, "ten_khach": "Khách giả 1019", "khach_hang": khach,
		"co_in": co_in, "noi_dung_in": nd_in, "mon": mon}, ensure_ascii=False)


def _that():
	"""Phiếu thanh toán và phiếu nạp gắn phiếu thanh toán đang có trên site trước ca: giữ nguyên."""
	from vagabond import thu_hop_dong as thd
	from vagabond.sao_ke_duyet import O_PHIEU_HD

	return ({r.name: (flt(r.da_thu), r.trang_thai) for r in frappe.get_all(thd.DT, fields=["name", "da_thu", "trang_thai"], limit_page_length=0)},
		{r.name: r.docstatus for r in frappe.get_all("Payment Entry", filters={O_PHIEU_HD: ["is", "set"]}, fields=["name", "docstatus"], limit_page_length=0)})


@ca("v1019 thật: đơn event thu tiền mặt qua phiếu nạp gắn đơn; chặn vượt, chặn TK Giám đốc, chặn khách khác; kế toán ghi sổ Nợ tiền / Có phải thu đúng khách, phiếu thanh toán cộng, đủ thì Đã thu, hết chỗ thì máy lập phiếu mới, huỷ trừ lại; dữ liệu thật giữ nguyên")
def _tien():
	from vagabond import don_event as de
	from vagabond import thu_hop_dong as thd
	from vagabond import tra_truoc_khach as tk
	from vagabond.khung.kiem_that import thu_tra_truoc_khach_607 as t607
	from vagabond.sao_ke_duyet import O_PHIEU_HD

	truoc = _that()
	cty, tk_tien, _mon, kh = t607._nen()
	kh2 = frappe.get_doc({"doctype": "Customer", "customer_name": "Khách khác 1019 " + frappe.generate_hash(length=6),
		"customer_type": "Company", "customer_group": frappe.db.get_value("Customer Group", {"is_group": 0}, "name"),
		"territory": frappe.db.get_value("Territory", {"is_group": 0}, "name")}).insert(ignore_permissions=True).name
	ma = _item("ban")
	with patch.object(de, "_bao_bep", side_effect=lambda *a, **k: None):
		r = de.luu(_don(kh, [{"ma": ma, "sl": 100}]))
	ten = r["ten"]
	doc = frappe.get_doc("Hop Dong Ban Hang", ten)
	la("đơn Đang thực hiện có dấu", doc.trang_thai, "Đang thực hiện")
	# Đề nghị thanh toán từ đơn: trước v1019 trạng thái có dấu bị chặn "chưa chốt".
	ph1 = khong_nem("Đề nghị thanh toán cọc 50%", lambda: thd.tao_phieu(hop_dong=ten, muc_pt=50))
	if not ph1:
		return
	ph1 = ph1.get("name")
	la("phiếu cọc 50% mang mã đơn", (flt(frappe.db.get_value(thd.DT, ph1, "so_tien")), frappe.db.get_value(thd.DT, ph1, "so_hop_dong")),
		(15000000.0, doc.ma_event))

	def nap(tien, nguon="tien_mat", khach=kh):
		kq = tk.tao_phieu_nap(khach, tien, nguon, anh=t607.ANH if nguon != "tien_mat" else "", quay="TCV",
			ma_lan="kiem-1019-" + frappe.generate_hash(length=20).lower(), don_event=ten)
		_DA_TAO.append((kq["doctype"], kq["name"]))
		return frappe.get_doc(kq["doctype"], kq["name"])

	pe1 = khong_nem("ghi khách trả 10.000.000 tiền mặt", lambda: nap(10000000))
	if not pe1:
		return
	la("phiếu nạp nằm chờ kế toán, gắn phiếu cọc", (pe1.docstatus, pe1.get(O_PHIEU_HD)), (0, ph1))
	la("phiếu cọc chưa cộng khi chưa ghi sổ", flt(frappe.db.get_value(thd.DT, ph1, "da_thu")), 0.0)
	t = de.chi_tiet(ten)["tien"]
	la("đơn: chờ kế toán, còn phải thu", (t["da_ghi_so"], t["cho_ghi_so"], t["con"]), (0.0, 10000000.0, 20000000.0))
	# Lệch 1 đồng được nhận (làm tròn), nên vượt 2 đồng mới là vượt thật.
	loi = _nem(lambda: nap(20000002))
	dung("thu vượt phần còn (đã trừ phiếu chờ) bị chặn: %s" % loi, "nhiều hơn số còn phải thu" in loi)
	loi = _nem(lambda: nap(1000000, "gd_thu_ho"))
	dung("tài khoản cá nhân Giám đốc bị chặn: %s" % loi, "Giám đốc" in loi)
	loi = _nem(lambda: nap(1000000, khach=kh2))
	dung("khách khác khách của đơn bị chặn: %s" % loi, "khách của đơn" in loi)

	# Kế toán ghi sổ: thao tác duyệt của đường tiền này.
	if khong_nem("kế toán ghi sổ phiếu 1", lambda: tk.ghi_so_phieu_nap("Payment Entry", pe1.name)) is None and \
			frappe.db.get_value("Payment Entry", pe1.name, "docstatus") != 1:
		return
	pe1.reload()
	gl = frappe.get_all("GL Entry", filters={"voucher_type": "Payment Entry", "voucher_no": pe1.name, "is_cancelled": 0},
		fields=["account", "party_type", "party", "debit", "credit"])
	la("Nợ tài khoản tiền của phiếu", (pe1.paid_to, sum(flt(g.debit) for g in gl if g.account == pe1.paid_to)), (pe1.paid_to, 10000000.0))
	dung("tài khoản Nợ là tiền mặt", frappe.db.get_value("Account", pe1.paid_to, "account_type") == "Cash")
	co = [g for g in gl if flt(g.credit)]
	la("Có phải thu đúng khách đúng số", [(g.party_type, g.party, flt(g.credit)) for g in co], [("Customer", kh, 10000000.0)])
	la("tài khoản Có là phải thu", frappe.db.get_value("Account", co[0].account, "account_type") if co else "", "Receivable")
	la("phiếu cọc cộng đúng một lần", (flt(frappe.db.get_value(thd.DT, ph1, "da_thu")), frappe.db.get_value(thd.DT, ph1, "trang_thai")),
		(10000000.0, thd.TT_CHO))

	pe2 = nap(5000000)
	la("khoản 5.000.000 vào phần còn của phiếu cọc", pe2.get(O_PHIEU_HD), ph1)
	tk.ghi_so_phieu_nap("Payment Entry", pe2.name)
	la("phiếu cọc đủ thì Đã thu", (flt(frappe.db.get_value(thd.DT, ph1, "da_thu")), frappe.db.get_value(thd.DT, ph1, "trang_thai")),
		(15000000.0, thd.TT_DA_THU))
	pe3 = nap(15000000)
	ph2 = pe3.get(O_PHIEU_HD)
	dung("hết phiếu chờ thì máy lập phiếu mới", ph2 and ph2 != ph1)
	la("phiếu máy lập đúng số, đúng đơn", (flt(frappe.db.get_value(thd.DT, ph2, "so_tien")), frappe.db.get_value(thd.DT, ph2, "hop_dong")),
		(15000000.0, ten))
	loi = _nem(lambda: nap(10000))  # từ 10.000 đ (mức nạp tối thiểu) để tới đúng phép chặn vượt
	dung("đã đủ giá gói (tính cả phiếu chờ) thì chặn: %s" % loi, "nhiều hơn số còn phải thu" in loi)

	# Huỷ phiếu nạp đã ghi sổ: phiếu cọc trừ lại, đơn còn phải thu lại.
	pe2.reload()
	pe2.flags.ignore_permissions = True
	if khong_nem("huỷ phiếu nạp 2", lambda: pe2.cancel()) is None and pe2.docstatus != 2:
		return
	la("huỷ thì phiếu cọc trừ lại", (flt(frappe.db.get_value(thd.DT, ph1, "da_thu")), frappe.db.get_value(thd.DT, ph1, "trang_thai")),
		(10000000.0, thd.TT_CHO))
	t = de.chi_tiet(ten)["tien"]
	la("đơn sau huỷ", (t["da_ghi_so"], t["cho_ghi_so"], t["con"]), (10000000.0, 15000000.0, 5000000.0))
	la("hai phiếu thanh toán, hai phiếu nạp còn hiệu lực", (len(t["phieu"]), len(t["nap"])), (2, 2))

	# Codex #1002: đơn đã có phiếu thanh toán, khoản trả đứng tên khách cũ thì không đổi hồ sơ khách.
	with patch.object(de, "_bao_bep", side_effect=lambda *a, **k: None):
		ban = frappe.db.get_value("Hop Dong Ban Hang", ten, "ban_so")
		loi = _nem(lambda: de.luu(_don(kh2, [{"ma": ma, "sl": 100}]), ten=ten, ban_so=ban))
	dung("đổi khách sau khi đã thu bị chặn: %s" % loi, "khách cũ" in loi)
	la("khách của đơn giữ nguyên", frappe.db.get_value("Hop Dong Ban Hang", ten, "khach_hang"), kh)
	# Codex #1002 vòng 2: bản xin đổi khách nằm chờ bếp trưởng (gửi trước khi có tiền), rồi khách cũ trả tiền,
	# bếp trưởng đồng ý: vẫn phải chặn, không để đơn sang khách mới mang tiền của khách cũ.
	ma_yc = "kiem1019" + frappe.generate_hash(length=8)
	frappe.db.set_value("Hop Dong Ban Hang", ten, "doi_cho_bep", json.dumps({"du_lieu": de._chuan(_don(kh2, [{"ma": ma, "sl": 90}])),
		"thay_doi": ["Khách"], "nguoi": "Administrator", "luc": "", "ban_goc": cint(ban), "ma_yc": ma_yc}, ensure_ascii=False),
		update_modified=False)
	with patch.object(de, "_la_bep_truong", return_value=True), patch.object(de, "_bao_bep", side_effect=lambda *a, **k: None):
		loi = _nem(lambda: de.bep_duyet_doi(ten, 1, ma_yc))
	dung("bếp trưởng đồng ý bản xin đổi khách sau khi đã thu bị chặn: %s" % loi, "khách cũ" in loi)
	la("khách của đơn vẫn giữ sau bản xin đổi", frappe.db.get_value("Hop Dong Ban Hang", ten, "khach_hang"), kh)
	frappe.db.set_value("Hop Dong Ban Hang", ten, "doi_cho_bep", None, update_modified=False)

	sau = _that()
	la("phiếu thanh toán thật giữ nguyên", {k: v for k, v in sau[0].items() if k in truoc[0]}, truoc[0])
	la("phiếu nạp thật giữ nguyên", {k: v for k, v in sau[1].items() if k in truoc[1]}, truoc[1])


@ca("v1019 thật: món làm từ món có sẵn (bánh gốc có công thức, hộp nhóm Bao bì, tên theo cỡ); việc bộ phận bấm theo bản, đổi cỡ thì Thu mua mở lại; Việc cần làm có dòng; Xuất cho event điền sẵn")
def _lam_tu():
	from vagabond import don_event as de
	from vagabond import tiec
	from vagabond import tru_nvl_cong_thuc as tnv
	from vagabond.de_xuat_cong_thuc import NHOM_BAO_BI
	from vagabond.khung.kiem_that import thu_don_event_930 as t930

	nhom = NHOM_BAO_BI[0]
	if not frappe.db.exists("Item Group", nhom):
		frappe.get_doc({"doctype": "Item Group", "item_group_name": nhom, "parent_item_group": frappe.db.get_value("Item Group", {"is_group": 1}, "name")}).insert(ignore_permissions=True)
	goc, khong_ct, nvl = _item("goc"), _item("khongct"), _item("nvl", ton=1)
	hop, khong_hop = _item("hop", nhom=nhom, ton=1), _item("khonghop")
	hop_goc = _item("hopgoc", nhom=nhom, ton=1)
	# Codex #1002: công thức bánh bán lẻ có cả hộp của nó; đơn dùng hộp Sales chọn, hộp gốc không được nhân cỡ.
	bom = {goc: {"sl": 2.0, "kho": "", "ten": "BOM-KIEM-1019", "phantom": 0, "tp": [(nvl, 900.0), (hop_goc, 2.0)]}}
	kh = t930._khach_ca()
	dong = lambda **k: [dict({"ten": "", "mon_goc": goc, "ty_le": "1/3", "hop": hop, "sl": 20}, **k)]
	with patch.object(tnv, "bom_cua", side_effect=lambda ma, *a, **k: bom.get(ma)), \
			patch.object(de, "_bao_bep", side_effect=lambda *a, **k: None):
		loi = _nem(lambda: de.luu(_don(kh, dong(mon_goc=khong_ct))))
		dung("bánh gốc chưa có công thức bị chặn: %s" % loi, "chưa có công thức" in loi)
		loi = _nem(lambda: de.luu(_don(kh, dong(hop=khong_hop))))
		dung("hộp không phải bao bì bị chặn: %s" % loi, "không phải bao bì" in loi)
		loi = _nem(lambda: de.luu(_don(kh, dong(), co_in=1)))
		dung("tích in mà không ghi nội dung bị chặn: %s" % loi, "ghi nội dung in" in loi)
		r = de.luu(_don(kh, dong()))
		ten = r["ten"]
		doc = frappe.get_doc("Hop Dong Ban Hang", ten)
		m = doc.mon_event[0]
		la("dòng lưu bánh gốc, cỡ, hộp, tên theo cỡ", (m.mon_goc, flt(m.ty_le), m.hop, m.ten, int(m.lam_rieng)),
			(goc, 0.3333, hop, "Món kiểm 1019 goc cỡ 1/3", 1))
		d = de.chi_tiet(ten)
		v = {x["bp"]: x for x in d["viec"]}
		dung("có việc Thu mua, Kế toán; không in thì không Marketing", "thu_mua" in v and "ke_toan" in v and "mkt" not in v)
		nc = {x["ma"]: x["can"] for x in d.get("nhu_cau") or []}
		la("đơn cần: nguyên liệu theo công thức nhân cỡ, mỗi cái một hộp", (nc.get(nvl), nc.get(hop)), (round(900.0 / 2 * 0.3333 * 20, 3), 20.0))
		dung("hộp của bánh bán lẻ trong công thức gốc không vào nhu cầu", hop_goc not in nc)
		loi = _nem(lambda: de.bo_phan_bam(ten, "du_hang", 99))
		dung("bấm theo bản cũ bị chặn: %s" % loi, "vừa được lưu bản" in loi)
		d = de.bo_phan_bam(ten, "du_hang", doc.ban_so)
		la("Thu mua xong", {x["bp"]: x["xong"] for x in d["viec"]}.get("thu_mua"), 1)
		viec = [x for x in de.viec("Administrator", frappe.get_roles()) if doc.ma_event in json.dumps(x, ensure_ascii=False, default=str)]
		dung("Việc cần làm có dòng của đơn (Kế toán chưa kiểm)", len(viec) >= 1)
		gy = {x["ma"]: x["sl"] for x in tiec.chi_tiet_tiec(ten).get("goi_y") or []}
		la("Xuất cho event điền sẵn", (gy.get(nvl), gy.get(hop)), (round(900.0 / 2 * 0.3333 * 20, 3), 20.0))
		dung("xuất cho event không điền hộp gốc", hop_goc not in gy)
		# Codex #1002: form giao brief mở từ bản cũ thì chặn.
		loi = _nem(lambda: de.brief_cua_viec("ev:%s@%s" % (ten, doc.ban_so + 5)))
		dung("giao brief từ bản đơn cũ bị chặn: %s" % loi, "vừa được lưu bản" in loi)
		# Khách đổi cỡ: lưu bản 2, Thu mua mở lại, Kế toán giữ nguyên.
		d = de.luu(_don(kh, dong(ty_le="1/4")), ten=ten, ban_so=doc.ban_so)
		v = {x["bp"]: x for x in de.chi_tiet(ten)["viec"]}
		la("đổi cỡ: Thu mua mở lại", (v["thu_mua"]["xong"], v["thu_mua"]["mo_lai"]), (0, 1))
		la("đổi cỡ: tên theo cỡ mới", frappe.db.get_value("Hop Dong Mon Event", {"parent": ten}, "ten"), "Món kiểm 1019 goc cỡ 1/4")
		# Codex #1012: huỷ đơn không tăng bản, màn mở từ trước vẫn khớp bản nhưng không được làm tiếp.
		de.huy(ten, "Khách giả thôi đặt")
		ban = frappe.db.get_value("Hop Dong Ban Hang", ten, "ban_so")
		for viec_cu, goi in (("giao brief", lambda: de.brief_cua_viec("ev:%s@%s" % (ten, ban))), ("trả sau hoá đơn", lambda: de.tra_sau(ten, 1, ban))):
			loi = _nem(goi)
			dung("đơn đã huỷ thì chặn %s: %s" % (viec_cu, loi), "đã huỷ" in loi)
