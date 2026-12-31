"""v1272: phiếu làm món chỉ in món chưa in, chạy trên ERPNext thật.

Khách (Guest) gọi hai lượt qua QR, thu ngân nhận cả hai vào một phiếu tạm tính, rồi
đi đúng cửa màn quầy: `phieu_mon.lay` khi in hoá đơn, sửa bill thêm và bớt món bằng
`ban_hang.pos_sua_don`, giấy không ra bằng `phieu_mon.khong_ra`. Không ghi sổ."""
import json
from unittest.mock import patch

import frappe
from frappe.utils import flt

from vagabond import ban_hang, diem_ban
from vagabond import goi_mon_ban as g
from vagabond import phieu_mon as p
from vagabond.khung.kiem_that.nen import _DA_TAO, _boc_rieng, ca, dung, la
from vagabond.khung.kiem_that.thu_cua_thue_243 import _nen
from vagabond.khung.kiem_that.thu_goi_mon_ban_638 import _nhom_tra


def _tra(ten, gia):
	d = frappe.get_doc(dict(doctype="Item", item_code="KT1272-" + frappe.generate_hash(length=8), item_name=ten,
		item_group=_nhom_tra(), stock_uom=frappe.db.get_value("UOM", {}, "name"), is_stock_item=0, is_sales_item=1,
		standard_rate=gia))
	d.insert(ignore_permissions=True)
	_DA_TAO.append((d.doctype, d.name))
	return d.name


@ca("v1272 hai lượt QR vào một bill: lần in hoá đơn không ra lại món nào; thêm món chỉ ra món thêm một lần; giấy không ra thì in bù; bớt rồi gọi lại vẫn ra phiếu")
@lambda ham: _boc_rieng(ham, ("Accounts Settings",))  # _nen() đổi hai ô thuế: chạy trên Cài đặt riêng của ca
def _():
	cty, _tk, _mau = _nen()
	quay = next((d for d in diem_ban.ds(chi_bat=True) if d["quay"] and d["ma"] in diem_ban.diem_cua_nguon(g.NGUON_TAO)), None)
	dung("có điểm bán có quầy nhận Tại chỗ", quay)
	a, b = _tra("Trà nhài kiểm 1272", 45000), _tra("Sữa gạo kiểm 1272", 40000)
	# Bàn không có phiếu tạm tính nào và không có đơn QR đang chờ, để không món nào rơi vào bill có sẵn (Codex #1327).
	ban = next((x for x in range(g.BAN_TOI_DA, 0, -1) if not frappe.db.exists("Sales Invoice", {"docstatus": 0, "vgb_quay": quay["ma"], "vgb_so_ban": str(x)})
		and not frappe.db.exists(g.DT, {"diem": quay["ma"], "ban": str(x), "trang_thai": g.TT_CHO})), 0)
	dung("có bàn trống cho ca", ban)
	k, cua_ca = g.khoa_ban(g._bi_mat(), quay["ma"], ban), set()

	def co_san():
		"""Mọi bill nháp của quầy không do ca tạo, kèm mốc sửa và dòng hàng."""
		return frappe.db.sql("select s.name, s.modified, s.grand_total, count(d.name), sum(d.qty) from `tabSales Invoice` s left join `tabSales Invoice Item` d "
			"on d.parent = s.name where s.docstatus = 0 and s.vgb_quay = %s and s.name not in %s group by s.name, s.modified, s.grand_total order by s.name",
			(quay["ma"], tuple(cua_ca) or ("",)))
	truoc_ca, tim_goc = co_san(), g._phieu_tam_cua_ban

	def tim_bill(*x):
		ten = tim_goc(*x)
		dung("chỉ chạm bill của ca: %s" % ten, not ten or ten in cua_ca)
		return ten
	kh = frappe.db.get_value("Customer", {"disabled": 0, "is_internal_customer": 0}, "name")

	def goi(ma, sl):
		truoc = frappe.session.user
		try:
			frappe.set_user("Guest")
			r = g.goi(diem=quay["ma"], ban=ban, k=k, nonce="KT1272" + frappe.generate_hash(length=24), mon=json.dumps([{"ma": ma, "sl": sl}]))
		finally:
			frappe.set_user(truoc)
		_DA_TAO.append((g.DT, r["ma"]))
		kq = g.nhan(r["ma"])
		cua_ca.add(kq["hoa_don"])
		return r["ma"], kq

	def lay(si):
		r = p.lay(si)
		if r["lo"]:
			_DA_TAO.append((p.DT, r["lo"]))
		return r, [(m["item_code"], flt(m["qty"])) for m in r["mon"]]

	def sua(si, sl, tc=None, them=()):
		"""Sửa bill đúng cửa màn quầy: giữ dong_goc, đổi số lượng, đổi tuỳ chọn, thêm dòng mới."""
		d = frappe.get_doc("Sales Invoice", si)
		items = [{"item_code": x.item_code, "qty": sl.get(x.name, x.qty), "rate": x.rate, "dong_goc": x.name,
			"tuy_chon": (tc or {}).get(x.name, ", ".join(p.doc_mo_ta(x.description)[0]))} for x in d.items if sl.get(x.name, x.qty)]
		gia = {x.item_code: x.rate for x in d.items}
		items += [{"item_code": ma, "qty": n, "rate": gia[ma], "tuy_chon": c} for ma, n, c in them]
		with patch.object(ban_hang, "_otp_la_sep", return_value=True):
			ban_hang.pos_sua_don(si, items=items)
		don_so(si)

	def don_so(si):
		for ten in frappe.get_all(p.DT, filters={"hoa_don": si}, pluck="name"):
			if (p.DT, ten) not in _DA_TAO:
				_DA_TAO.append((p.DT, ten))

	with patch.object(g, "_gio_mo_cua", return_value={"dang_mo": True, "gio": "7:00 - 22:00"}), \
			patch.object(ban_hang, "_cong_ty", return_value=cty), patch.object(ban_hang, "_khach_le", return_value=kh), \
			patch.object(g, "_phieu_tam_cua_ban", tim_bill):
		_m1, k1 = goi(a, 2)
		luot2, k2 = goi(b, 1)
		si = k1["hoa_don"]
		_DA_TAO.append(("Sales Invoice", si))
		la("cùng một bill; phiếu lúc nhận lượt hai chỉ có món lượt hai", (k2["hoa_don"], [(m["item_code"], m["qty"]) for m in k2["phieu"]["mon"]]), (si, [(b, 1)]))
		r, mon = lay(si)
		la("in hoá đơn: không món nào ra lại", (mon, r["da_co"], r["lo"]), ([], 1, ""))
		la("chip: đã ra 2 ly và 1 ly", sorted(p.tinh_trang(si).values()), [1.0, 2.0])
		p.khong_ra(luot=luot2)
		r, mon = lay(si)
		la("lượt hai không ra giấy: in bù đúng lượt hai", mon, [(b, 1.0)])
		la("lấy lần nữa (máy khác bấm sau): không còn", lay(si)[1], [])
		p.khong_ra(lo=r["lo"])
		la("tờ in bù cũng hỏng: vẫn in bù được", lay(si)[1], [(b, 1.0)])

		dong = {x.item_code: x.name for x in frappe.get_doc("Sales Invoice", si).items}
		sua(si, {dong[a]: 3})
		la("thêm một ly: chỉ ra một ly", lay(si)[1], [(a, 1.0)])
		dong = {x.item_code: x.name for x in frappe.get_doc("Sales Invoice", si).items}
		sua(si, {dong[a]: 1})
		la("bớt hai ly: không ra tờ nào", lay(si)[1], [])
		goi(a, 1)
		la("khách gọi lại qua QR: đã in lúc nhận", lay(si)[1], [])
		dong = [x.name for x in frappe.get_doc("Sales Invoice", si).items if x.item_code == a]
		sua(si, {dong[0]: 2})
		la("thêm lại ở quầy: ra đúng một ly", lay(si)[1], [(a, 1.0)])
		# Codex PR #1322: ly đã in đổi sang Không đá, thêm một ly như ly cũ.
		dong = next(x.name for x in frappe.get_doc("Sales Invoice", si).items if x.item_code == b)
		sua(si, {}, tc={dong: "Không đá"}, them=[(b, 1, "")])
		r, mon = lay(si)
		la("ra đúng ly mới thêm, không phải ly đã đổi", (mon, [m["tc"] for m in r["mon"]]), ([(b, 1.0)], [[]]))
		# Vòng 2: máy khác sửa bill trong lúc tờ này đang in, rồi giấy không ra.
		sua(si, {}, them=[(a, 1, "Nóng")])
		r, mon = lay(si)
		la("ly nóng", mon, [(a, 1.0)])
		dong = next(x.name for x in frappe.get_doc("Sales Invoice", si).items if "Nóng" in (x.description or ""))
		sua(si, {}, tc={dong: "Ấm"})
		p.khong_ra(lo=r["lo"])
		r, mon = lay(si)
		la("in bù đúng ly đã đổi", (mon, [m["tc"] for m in r["mon"]]), ([(a, 1.0)], [["Ấm"]]))
		don_so(si)
		# Vòng 3: lượt QR nhận trước v1272 (chưa có bản ghi), bớt một ly rồi gọi lại.
		luot, _k = goi(b, 2)
		lay(si)
		don_so(si)
		frappe.db.delete(p.DT, {"luot": luot})
		dong = [x.name for x in frappe.get_doc("Sales Invoice", si).items if x.item_code == b][-1]
		sua(si, {dong: 1})
		la("lượt cũ, bớt: không ra tờ", lay(si)[1], [])
		dong = [x.name for x in frappe.get_doc("Sales Invoice", si).items if x.item_code == b][-1]
		sua(si, {dong: 2})
		la("lượt cũ, gọi lại: ra đúng một ly", lay(si)[1], [(b, 1.0)])
		don_so(si)
		# Tách ly (quầy bar báo 31/12): hai ly đã ra phiếu, tách một ly dặn riêng.
		d = frappe.get_doc("Sales Invoice", si)
		tong, goc = flt(d.grand_total), next(x for x in d.items if x.name == [y.name for y in d.items if y.item_code == b][-1])
		la("dòng để tách có hai ly", flt(goc.qty), 2.0)

		def tach_ly(ten, chon):
			d = frappe.get_doc("Sales Invoice", si)
			items = [{"item_code": x.item_code, "qty": 1 if x.name == ten else x.qty, "rate": x.rate, "dong_goc": x.name,
				"tuy_chon": ", ".join(p.doc_mo_ta(x.description)[0])} for x in d.items]
			items.append({"item_code": b, "qty": 1, "rate": 1, "tach_tu": ten, "tuy_chon": chon})
			with patch.object(ban_hang, "_otp_la_sep", return_value=True):
				ban_hang.pos_sua_don(si, items=items)
			don_so(si)
		tach_ly(goc.name, "50% đường")
		d = frappe.get_doc("Sales Invoice", si)
		tach = [x for x in d.items if "50% đường" in (x.description or "")]
		la("ly tách là dòng riêng, đúng giá dòng gốc, tổng bill không đổi", ([(x.item_code, flt(x.qty), flt(x.rate)) for x in tach], flt(d.grand_total)), ([(b, 1.0, flt(goc.rate))], tong))
		la("tách ly đã in: không ra tờ nào", lay(si)[1], [])
		# Dòng hai ly mới in một, tách ra: ly chưa in vẫn phải ra phiếu, đúng một lần.
		sua(si, {[x.name for x in d.items if "50% đường" in (x.description or "")][0]: 2})
		tach_ly([x.name for x in frappe.get_doc("Sales Invoice", si).items if "50% đường" in (x.description or "")][0], "30% đường")
		la("tách dòng in dở: ra đúng một ly chưa in", (lay(si)[1], lay(si)[1]), ([(b, 1.0)], []))
		la("bill có sẵn của quầy giữ nguyên", co_san(), truoc_ca)
