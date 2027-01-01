# -*- coding: utf-8 -*-
"""Chặn đặt trùng khi nhà cung cấp chưa giao (anh Việt họp Kho 21/12/2026).

Chuyện thật
-----------
"Thu mua có đặt hàng cho NCC nhưng NCC quên giao, không giao, rồi bếp không có
hàng để dùng thì lại không biết, mà đi đặt tiếp thêm 1 phiếu nữa. Rồi thành ra
bị 2 phiếu, rồi NCC gộp lại luôn để giao 2 đơn, kho bị nhận nhiều quá cũng không
có chỗ để chứa."

Đọc site 21/12/2026: 88 đơn mua quá ngày hẹn vẫn mở (43 đơn chưa về món nào, cũ
nhất từ 08/10), 22 món đang có từ hai đơn cùng chờ giao, và 60 ngày không có phiếu
nhập nào nhận cùng lúc hai đơn. Nghĩa là NCC giao gộp thì kho nhập hết vào đơn
mới, đơn cũ nằm lại thành "đơn ma". Đơn ma làm dòng "Đang chờ về" trên màn Duyệt
yêu cầu mua và Gom mua lúc nào cũng có, nên không ai để ý nữa.

Anh Việt chọn làm cả hai (thẻ quyết định 21/12/2026):
- A. Đặt lại thì phải xử lý đơn cũ. Món còn đơn cũ QUÁ HẸN chưa giao thì không
  ghi sổ được đơn mới cho món đó, tới khi Thu mua chọn "Huỷ phần chưa giao" (đóng
  phần còn nợ của đơn cũ, nhan_hang.dong_con_lai) hoặc "Hẹn lại ngày giao" (NCC
  hứa giao ngày nào, ô vgb_hen_lai). Chặn ở before_submit của Purchase Order nên
  mọi đường lập đơn (Gom mua, Desk, nút Create của ERPNext) chịu chung một luật.
- B. Bộ phận thấy trước khi xin: màn lập phiếu yêu cầu mua hiện món đã đặt nhà
  cung cấp mà chưa về, kèm nút Nhắc Thu mua; 08:00 mỗi sáng bộ phận đã xin nhận
  tin món mình xin đã đặt mà trễ hẹn.

Một nguồn cho chữ "quá hẹn": hen_hieu_luc và la_qua_hen ở đây. Màn Đơn mua hàng
(mua_hang._xep_po), tin 08:00 (tin_kho.nhac_don_mua_tre_hen) và hàng rào trên đều
gọi hai hàm này (ca thu_dat_trung_ncc_930 chốt).

Phần THUẦN đứng trước vạch, phần chạm hệ đứng sau.
"""

import datetime
import json

import frappe

EPS = 1e-6
# Đơn quá hẹn từ số ngày này mà chưa về món nào thì tin 08:00 ghi "cần chọn".
SO_NGAY_HOI = 3
# Hẹn lại xa nhất bao nhiêu ngày (NCC hứa giao quá xa thì nên huỷ, đặt nơi khác).
HEN_LAI_TOI_DA = 60
O_HEN_LAI = "vgb_hen_lai"
# v1045: Thu mua đã chọn gì cho phần chưa giao lúc huỷ: số phiếu xin mua lại, hoặc KHONG_MUA_LAI.
O_MUA_LAI = "vgb_phieu_mua_lai"
KHONG_MUA_LAI = "Không mua lại"
# Kho đã nhận hàng mà phiếu nhập còn nháp (chưa ghi sổ) thì không coi là nhà cung cấp chưa
# giao (anh Việt hỏi 21/12/2026 "tiêu chí nào để không đánh giá nhầm"). Phiếu nháp cũ hơn
# số ngày này không tính, để phiếu nháp bỏ quên không che đơn ma mãi.
NGAY_PHIEU_NHAP_NHAP = 7
# Anh Việt 21/12/2026 tối: "đơn trễ hẹn em cho bỏ qua luôn đi đừng có chặn vận hành như vậy,
# và cũng không cần báo những đơn nào trước ngày 1.12". Đơn có ngày đặt trước mốc này không
# hiện ở bất kỳ lời nhắc nào (màn xin mua, Gom mua, Desk, chi tiết đơn, tin 08:00), và lập
# đơn mới KHÔNG bao giờ bị chặn: chỉ nhắc.
MOC_BAO = "2026-12-01"


# ------------------------------------------------------------ phần thuần


def _ngay(v):
	"""Chuỗi YYYY-MM-DD từ ngày, datetime hay chuỗi; rỗng thì rỗng. THUẦN."""
	if not v:
		return ""
	if isinstance(v, (datetime.date, datetime.datetime)):
		return v.strftime("%Y-%m-%d")
	return str(v)[:10]


def _so(v):
	try:
		return float(v or 0)
	except (TypeError, ValueError):
		return 0.0


def la_don_bao(ngay_dat):
	"""Đơn đặt từ MOC_BAO trở đi mới được nhắc trễ hẹn; trống ngày đặt thì không nhắc. THUẦN."""
	n = _ngay(ngay_dat)
	return bool(n) and n >= MOC_BAO


def hen_hieu_luc(hen, hen_lai=None):
	"""Ngày hẹn đang có hiệu lực: ngày hẹn trên đơn, hoặc ngày Thu mua hẹn lại nếu
	muộn hơn. THUẦN."""
	a, b = _ngay(hen), _ngay(hen_lai)
	return max(a, b) if (a and b) else (a or b)


def la_qua_hen(hen, hen_lai, hom_nay):
	"""Đã qua ngày hẹn hiệu lực chưa (hôm nay vẫn còn trong hẹn). THUẦN."""
	h = hen_hieu_luc(hen, hen_lai)
	return bool(h) and h < _ngay(hom_nay)


def so_ngay_tre(hen, hen_lai, hom_nay):
	"""Số ngày đã trễ so với hẹn hiệu lực; chưa trễ thì 0. THUẦN."""
	h, n = hen_hieu_luc(hen, hen_lai), _ngay(hom_nay)
	if not h or not n or h >= n:
		return 0
	a = datetime.date(*[int(x) for x in h.split("-")])
	b = datetime.date(*[int(x) for x in n.split("-")])
	return (b - a).days


def tre_ngay_bao(hen, hen_lai, ngay_dat, hom_nay):
	"""Số ngày trễ để NHẮC: đơn đặt trước MOC_BAO thì 0 (không nhắc). Một nguồn cho Desk và
	chi tiết đơn trên app (Codex #912). THUẦN."""
	return so_ngay_tre(hen, hen_lai, hom_nay) if la_don_bao(ngay_dat) else 0


def ngay_vn(v):
	"""dd/mm. THUẦN."""
	s = _ngay(v)
	return ("%s/%s" % (s[8:10], s[5:7])) if len(s) >= 10 else s


def so_gon(x):
	"""12, 1.250, 0,5. THUẦN."""
	x = _so(x)
	if abs(x - round(x)) < 0.0005:
		return "{:,.0f}".format(round(x)).replace(",", ".")
	return ("{:,.3f}".format(x).replace(",", "~").replace(".", ",").replace("~", ".")).rstrip("0").rstrip(",")


def gom_don_mo(dong, hom_nay):
	"""Dòng đơn mua còn nợ -> {mã món: [đơn]} xếp theo hẹn sớm trước. THUẦN.

	dong: [{ma, ten_mon, don, ncc, ten_ncc, ngay, hen, hen_lai, con_lai (đơn vị kho),
	dvt, da_nhan_don (% cả đơn đã nhận)}]. Mỗi đơn của một món là một dòng: đơn có
	hai dòng cùng món thì cộng con_lai."""
	ra = {}
	for d in dong or []:
		con = _so(d.get("con_lai"))
		if con <= EPS or not d.get("ma") or not d.get("don"):
			continue
		ds = ra.setdefault(d["ma"], [])
		cu = [x for x in ds if x["don"] == d["don"]]
		if cu:
			cu[0]["con_lai"] = round(cu[0]["con_lai"] + con, 6)
			if d.get("dang_nhan"):
				cu[0]["dang_nhan"] = 1
			continue
		tre = so_ngay_tre(d.get("hen"), d.get("hen_lai"), hom_nay)
		ds.append({
			"don": d["don"], "ma": d["ma"], "ten_mon": d.get("ten_mon") or d["ma"],
			"ncc": d.get("ncc") or "", "ten_ncc": d.get("ten_ncc") or d.get("ncc") or "",
			"ngay": _ngay(d.get("ngay")), "hen": hen_hieu_luc(d.get("hen"), d.get("hen_lai")),
			"hen_lai": _ngay(d.get("hen_lai")), "con_lai": round(con, 6), "dvt": d.get("dvt") or "",
			"qua_hen": 1 if la_qua_hen(d.get("hen"), d.get("hen_lai"), hom_nay) else 0, "tre_ngay": tre,
			"chua_ve_gi": 1 if _so(d.get("da_nhan_don")) <= 0.01 else 0,
			"dang_nhan": 1 if d.get("dang_nhan") else 0,
		})
	for ds in ra.values():
		ds.sort(key=lambda x: (x["hen"] or "9999", x["don"]))
	return ra


def don_chan(theo_mon, cac_ma, bo_qua_don=None):
	"""Các đơn cũ QUÁ HẸN còn nợ của những món sắp đặt -> nhắc khi lập đơn mới (không chặn).

	Đơn còn trong hẹn KHÔNG nhắc: đặt thêm khi hàng cũ đang trên đường là việc
	thường. Đơn kho đang nhận (phiếu nhập nháp gần đây) KHÔNG nhắc: hàng đã tới,
	chỉ chưa ghi sổ. bo_qua_don: tên đơn đang ghi sổ (không tự nhắc mình). THUẦN."""
	ra = []
	for ma in sorted(set(cac_ma or [])):
		for x in (theo_mon or {}).get(ma) or []:
			if x["qua_hen"] and not x.get("dang_nhan") and x["don"] != bo_qua_don:
				ra.append(x)
	return ra


def cau_chan(chan):
	"""Câu nhắc khi lập đơn mới, kể tối đa 5 dòng rồi "và N dòng nữa". THUẦN."""
	if not chan:
		return ""
	dong = []
	for x in chan[:5]:
		dong.append("- %s: đơn %s của %s, hẹn %s (trễ %d ngày), còn chờ %s %s" % (
			x["ten_mon"], x["don"], x["ten_ncc"], ngay_vn(x["hen"]), x["tre_ngay"], so_gon(x["con_lai"]), x["dvt"]))
	if len(chan) > 5:
		dong.append("- và %d dòng nữa" % (len(chan) - 5))
	return ("Đơn mới đã lập. Lưu ý: món này còn đơn cũ quá hẹn mà nhà cung cấp chưa giao, nhà cung cấp dễ "
		"giao gộp cả hai làm kho nhận dư:<br>%s<br><br>Hỏi nhà cung cấp rồi mở đơn cũ, bấm \"Huỷ phần chưa "
		"giao\" nếu không giao nữa, hoặc \"Hẹn lại ngày giao\" nếu hứa giao."
		% "<br>".join(dong))


def dong_bao_bep(x):
	"""Một dòng cho bộ phận đã xin, không có giá. THUẦN."""
	if x.get("dang_nhan"):
		return "Kho đang nhận hàng của %s (phiếu nhập chưa ghi sổ), còn chờ %s %s" % (
			x["ten_ncc"], so_gon(x["con_lai"]), x["dvt"])
	if x["qua_hen"]:
		return "Đã đặt %s, hẹn %s, trễ %d ngày, còn chờ %s %s" % (
			x["ten_ncc"], ngay_vn(x["hen"]), x["tre_ngay"], so_gon(x["con_lai"]), x["dvt"])
	return "Đã đặt %s, hẹn %s, còn chờ %s %s" % (x["ten_ncc"], ngay_vn(x["hen"]), so_gon(x["con_lai"]), x["dvt"])


def kiem_ngay_hen_lai(ngay, hom_nay):
	"""Ngày hẹn lại hợp lệ: từ hôm nay tới HEN_LAI_TOI_DA ngày. Trả (ngày, lỗi). THUẦN."""
	n, h = _ngay(ngay), _ngay(hom_nay)
	try:
		a = datetime.date(*[int(x) for x in n.split("-")])
		b = datetime.date(*[int(x) for x in h.split("-")])
	except (ValueError, TypeError):
		return None, "Chọn ngày nhà cung cấp hứa giao."
	if a < b:
		return None, "Ngày hẹn lại phải từ hôm nay trở đi."
	if (a - b).days > HEN_LAI_TOI_DA:
		return None, ("Nhà cung cấp hẹn quá %d ngày thì nên huỷ phần chưa giao và đặt nơi khác."
			% HEN_LAI_TOI_DA)
	return n, None


def nhom_ma_tin(nhom):
	"""Nhóm Zalo của bộ phận đã xin -> mã tin 08:00. Kho đã nhận tin của Thu mua. THUẦN."""
	return {"Bếp": "bep_hang_cho_ve", "Bán hàng": "bh_hang_cho_ve"}.get(nhom)


def soan_tin_bo_phan(dong):
	"""Dòng đơn trễ hẹn kèm bộ phận xin -> {mã tin: [dòng tin]}. THUẦN.

	dong: [{bo_phan, nhom (Bếp, Bán hàng, Kho), ten_mon, ten_ncc, hen, tre_ngay,
	con_lai, dvt, don}]. Mỗi món một dòng mỗi bộ phận (hai phiếu xin cùng món
	cùng bộ phận không lặp)."""
	ra, da = {}, set()
	for d in sorted(dong or [], key=lambda x: (x.get("bo_phan") or "", x.get("ten_mon") or "")):
		ma = nhom_ma_tin(d.get("nhom"))
		khoa = (ma, d.get("bo_phan"), d.get("ten_mon"), d.get("don"))
		if not ma or khoa in da:
			continue
		da.add(khoa)
		ra.setdefault(ma, []).append("%s xin %s: %s hẹn %s, trễ %d ngày, còn chờ %s %s" % (
			d.get("bo_phan") or "Bộ phận", d.get("ten_mon"), d.get("ten_ncc"), ngay_vn(d.get("hen")),
			int(d.get("tre_ngay") or 0), so_gon(d.get("con_lai")), d.get("dvt") or ""))
	return ra


# ------------------------------------------------------------ phần chạm hệ

TRUONG_MOI = {
	"Purchase Order": [
		{"fieldname": O_HEN_LAI, "label": "Hẹn giao lại", "fieldtype": "Date", "insert_after": "schedule_date",
			"allow_on_submit": 1, "read_only": 1, "no_copy": 1,
			"description": "Thu mua ghi khi nhà cung cấp trễ hẹn mà hứa giao ngày khác (app, màn Đơn mua hàng)."},
		{"fieldname": O_MUA_LAI, "label": "Mua lại phần chưa giao", "fieldtype": "Data", "insert_after": O_HEN_LAI,
			"allow_on_submit": 1, "read_only": 1, "no_copy": 1,
			"description": "Máy ghi khi Thu mua huỷ phần chưa giao: số phiếu xin mua lại, hoặc Không mua lại."},
	],
}


def co_o_hen_lai():
	try:
		return bool(frappe.db.has_column("Purchase Order", O_HEN_LAI))
	except Exception:
		return False


def sql_sl_da_lo():
	"""SQL: lượng một dòng đơn mua (po, poi) đã lo. Đơn đóng thì chỉ phần đã nhận là hàng có thật; riêng
	đơn mà Thu mua đã chọn mua lại bằng phiếu mới, hoặc chọn không mua lại, thì tính đủ. Không thì phiếu xin cũ
	hiện lại ở Gom, thành mua hai lần hoặc trái ý người vừa chọn."""
	try:
		co = bool(frappe.db.has_column("Purchase Order", O_MUA_LAI))
	except Exception:
		co = False
	return "if(po.status = 'Closed'%s, poi.received_qty, poi.qty)" % ((" and coalesce(po.%s, '') = ''" % O_MUA_LAI) if co else "")


def _loc_pn_song():
	"""Điều kiện bỏ phiếu nhập nháp đã huỷ mềm. Site hay bench chưa dựng ô vgb_huy trên
	Purchase Receipt thì bỏ điều kiện (bench 21/12: thiếu cột làm ngã mọi lần ghi sổ đơn mua)."""
	try:
		co = bool(frappe.db.has_column("Purchase Receipt", "vgb_huy"))
	except Exception:
		co = False
	return " and ifnull(pr.vgb_huy, 0) = 0" if co else ""


def _loc_da_ve(ts):
	"""v1385: chỉ phiếu nháp mà hàng ĐÃ tới mới là "Kho đang nhận" (hang_ve.py). Phiếu Thu mua lập sẵn lúc đặt không được
	che đơn trễ hẹn."""
	from vagabond import hang_ve

	ts["da_ve"] = tuple(sorted(hang_ve.da_toi_kho())) or ("",)
	return " and pr.name in %(da_ve)s"


def doc_dong_mo(cac_ma=None, bo_qua_don=None):
	"""Dòng đơn mua đã ghi sổ còn nợ hàng (chưa đóng, chưa huỷ mềm), theo món.

	cac_ma None là mọi món (cho tin 08:00). Không LIMIT: vài trăm dòng."""
	from frappe.utils import add_days, nowdate

	hen_lai = ("po.%s" % O_HEN_LAI) if co_o_hen_lai() else "null"
	dk, ts = "", {"eps": EPS, "moc_nhap": add_days(nowdate(), -NGAY_PHIEU_NHAP_NHAP), "moc_bao": MOC_BAO}
	if cac_ma is not None:
		ds = sorted({str(x).strip() for x in cac_ma if str(x or "").strip()})
		if not ds:
			return []
		dk += " and poi.item_code in %(ds)s"
		ts["ds"] = ds
	if bo_qua_don:
		dk += " and po.name != %(bo_qua)s"
		ts["bo_qua"] = bo_qua_don
	return frappe.db.sql(
		"""select poi.item_code as ma, max(poi.item_name) as ten_mon, po.name as don, po.supplier as ncc,
			po.supplier_name as ten_ncc, po.transaction_date as ngay, po.schedule_date as hen,
			""" + hen_lai + """ as hen_lai, po.per_received as da_nhan_don,
			sum((poi.qty - poi.received_qty) * poi.conversion_factor) as con_lai, max(poi.stock_uom) as dvt,
			exists(select 1 from `tabPurchase Receipt Item` pri
				join `tabPurchase Receipt` pr on pr.name = pri.parent
				where pr.docstatus = 0""" + _loc_pn_song() + _loc_da_ve(ts) + """ and pr.creation >= %(moc_nhap)s
					and pri.purchase_order = po.name and pri.item_code = poi.item_code) as dang_nhan
		from `tabPurchase Order Item` poi
		join `tabPurchase Order` po on po.name = poi.parent
		where po.docstatus = 1
			and po.status not in ('Closed', 'Completed')
			and ifnull(po.vgb_huy, 0) = 0
			and po.transaction_date >= %(moc_bao)s
			and poi.qty - poi.received_qty > %(eps)s""" + dk + """
		group by poi.item_code, po.name""",
		ts, as_dict=True)


def don_mo_theo_mon(cac_ma, bo_qua_don=None):
	from frappe.utils import nowdate

	return gom_don_mo(doc_dong_mo(cac_ma, bo_qua_don), nowdate())


def kiem_dat_trung(cac_ma, bo_qua_don=None):
	"""Câu nhắc nếu món nào còn đơn cũ quá hẹn chưa giao; rỗng nếu không. KHÔNG ném lỗi:
	anh Việt 21/12/2026 không cho chặn vận hành."""
	return cau_chan(don_chan(don_mo_theo_mon(cac_ma, bo_qua_don), cac_ma, bo_qua_don))


def chan_dat_trung(doc, method=None):
	"""Hook Purchase Order before_submit cho MỌI đường lập đơn: chỉ nhắc (thông báo cam), không chặn.
	Lỗi đọc dữ liệu cũng không được làm ngã việc ghi sổ đơn mua."""
	if str(getattr(doc, "vgb_du_tu_phieu", None) or "").strip():
		# v1053: phần giao dư, hàng đã nằm trong kho, không phải lượt đặt mới.
		return
	cac_ma = [r.get("item_code") for r in (doc.get("items") or []) if r.get("item_code")]
	if not cac_ma:
		return
	try:
		cau = kiem_dat_trung(cac_ma, doc.name)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "don_mua_cho: nhắc đơn cũ quá hẹn")
		return
	if cau:
		frappe.msgprint(cau, title="Còn đơn cũ quá hẹn chưa giao", indicator="orange")


def _khoa_don(don):
	"""Đọc đơn SAU khoá dòng (sổ mẫu lỗi loại 1): hai người bấm cùng lúc thì người sau thấy trạng thái mới."""

	r = frappe.db.sql("""select name, docstatus, status, per_received, schedule_date, ifnull(vgb_huy, 0) as huy
		from `tabPurchase Order` where name = %s for update""", don, as_dict=True)
	if not r:
		frappe.throw("Không tìm thấy đơn mua %s." % don)
	return r[0]


@frappe.whitelist(methods=["POST"])
def hen_lai(don, ngay, ly_do=None):
	"""Thu mua ghi ngày nhà cung cấp hứa giao lại cho đơn đã trễ hẹn."""
	from frappe.utils import nowdate

	from vagabond.quyen_phan_he import chan_neu_khong_thu_mua

	chan_neu_khong_thu_mua("hẹn lại ngày giao của đơn mua")
	if not co_o_hen_lai():
		frappe.throw("Hệ thống chưa cập nhật xong ô Hẹn giao lại. Báo quản trị hệ thống.")
	n, loi = kiem_ngay_hen_lai(ngay, nowdate())
	if loi:
		frappe.throw(loi)
	d = _khoa_don(don)
	if d["docstatus"] != 1 or d["huy"] or d["status"] in ("Closed", "Completed"):
		frappe.throw("Đơn %s không còn chờ giao (đã đóng, đã huỷ hoặc chưa ghi sổ), không cần hẹn lại." % don)
	if _so(d["per_received"]) >= 99.99:
		frappe.throw("Đơn %s đã nhận đủ hàng, không cần hẹn lại." % don)
	frappe.db.set_value("Purchase Order", don, O_HEN_LAI, n, update_modified=False)
	from vagabond import nhan_hang

	nhan_hang._ghi_vet("Purchase Order", don, "Hẹn giao lại %s. Lý do: %s" % (ngay_vn(n), (ly_do or "").strip()
		or "nhà cung cấp hứa giao"))
	frappe.db.commit()
	return {"ok": 1, "hen_lai": n}


def dong_mua_lai(dong, he_so):
	"""Dòng phiếu yêu cầu mua cho phần nhà cung cấp chưa giao. THUẦN.

	dong: [{ma, qty, nhan, uom, cf, kho, dvt}] của đơn mua; he_so: {(mã, đơn vị): hệ số} trên món.
	Đơn vị trên đơn mà món không khai đúng hệ số thì quy ra đơn vị kho, lượng thật không đổi."""
	ra = []
	for d in dong or []:
		con = round(_so(d.get("qty")) - _so(d.get("nhan")), 6)
		if con <= EPS:
			continue
		cf = _so(d.get("cf")) or 1.0
		giu = d.get("uom") == d.get("dvt") or abs(_so((he_so or {}).get((d["ma"], d.get("uom")))) - cf) < 1e-6
		ra.append({"item_code": d["ma"], "warehouse": d.get("kho"), "stock_uom": d.get("dvt"),
			"qty": con if giu else round(con * cf, 6), "uom": d.get("uom") if giu else d.get("dvt"),
			"conversion_factor": cf if giu else 1.0})
	return ra


def _xin_mua_lai(don, ly_do):
	"""Lập một phiếu yêu cầu mua ĐÃ GỬI cho phần chưa giao của đơn sắp đóng. Trả tên phiếu.

	Phiếu MỚI, không mở lại dòng xin cũ: ERPNext vẫn đếm đơn đã đóng vào số đã đặt của dòng cũ, nên
	đơn thay thế nối về dòng đó sẽ bị chặn vì vượt số xin. Không ghi sổ kho, không ghi tiền."""
	from frappe.utils import nowdate

	from vagabond import nhan_hang

	if _co_phieu_nhap_nhap(don):
		frappe.throw("Kho đang nhận hàng của đơn %s, phiếu nhập chưa ghi sổ. Nhờ Kho ghi sổ phiếu nhập trước, "
			"rồi hãy huỷ và mua lại phần thiếu." % don)
	dong = frappe.db.sql("""select poi.item_code as ma, poi.item_name as ten, poi.qty, poi.received_qty as nhan, poi.uom,
			poi.conversion_factor as cf, poi.warehouse as kho, i.stock_uom as dvt, i.disabled,
			i.is_purchase_item as cho_mua, mr.bo_phan_yeu_cau as bo_phan, po.company as cong_ty
		from `tabPurchase Order Item` poi join `tabPurchase Order` po on po.name = poi.parent
		join `tabItem` i on i.name = poi.item_code
		left join `tabMaterial Request` mr on mr.name = poi.material_request
		where poi.parent = %s order by poi.idx""", don, as_dict=True)
	bp_gop = _bo_phan_xin([don])
	for d in dong:
		d.bo_phan = d.bo_phan or (bp_gop.get((don, d.ma)) or [None])[0]
	thieu = [d for d in dong if _so(d.qty) - _so(d.nhan) > EPS]
	if not thieu:
		frappe.throw("Đơn %s đã nhận đủ, không có phần nào để mua lại." % don)
	ngung = [d.ten or d.ma for d in thieu if d.disabled or not d.cho_mua]
	if ngung:
		frappe.throw("Món %s đã ngừng mua nên không đưa vào Gom yêu cầu mua được. Chọn Không mua lại, rồi xin món thay thế."
			% ", ".join(ngung[:5]))
	he_so = {(r.parent, r.uom): _so(r.conversion_factor) for r in frappe.get_all("UOM Conversion Detail",
		filters={"parenttype": "Item", "parent": ["in", sorted({d.ma for d in thieu})]},
		fields=["parent", "uom", "conversion_factor"], limit_page_length=0)}
	mr = frappe.new_doc("Material Request")
	mr.material_request_type = "Purchase"
	mr.company = thieu[0].cong_ty
	mr.transaction_date = mr.schedule_date = nowdate()
	if frappe.get_meta("Material Request").has_field("bo_phan_yeu_cau"):
		mr.bo_phan_yeu_cau = next((d.bo_phan for d in thieu if d.bo_phan), "Thu mua")
	for d in dong_mua_lai(thieu, he_so):
		mr.append("items", dict(d, schedule_date=nowdate()))
	mr.flags.ignore_permissions = True
	mr.insert(ignore_permissions=True)
	mr.submit()
	nhan_hang._ghi_vet("Material Request", mr.name, "Mua lại phần chưa giao của đơn %s. Lý do huỷ: %s" % (don, ly_do))
	return mr.name


@frappe.whitelist(methods=["POST"])
def huy_phan_chua_giao(don, ly_do=None, mua_lai=0):
	"""Nút Huỷ phần chưa giao (màn Đơn mua hàng, Gom mua): đóng phần còn nợ của
	đơn cũ. Mở cho người làm Thu mua (cùng quyền Gom mua, Hẹn lại ngày giao), không
	đòi vai kho như màn nhận hàng (Codex #912).

	mua_lai=1 (v1045): phần chưa giao vào thẳng Gom yêu cầu mua bằng một phiếu xin mới. Mặc định KHÔNG:
	phần lớn lần bấm là dọn đơn cũ, tự đưa lại hết thì mua trùng thứ bộ phận đã xin lại."""
	from vagabond import nhan_hang
	from vagabond.quyen_phan_he import chan_neu_khong_thu_mua

	chan_neu_khong_thu_mua("huỷ phần chưa giao của đơn mua")
	d = _khoa_don(don)
	phieu = None
	# Hai người bấm cùng lúc: người sau thấy đơn đã đóng thì không lập phiếu xin thứ hai.
	if int(_so(mua_lai)) and (ly_do or "").strip() and d["docstatus"] == 1 and d["status"] != "Closed":
		phieu = _xin_mua_lai(don, ly_do.strip())
	# Phiếu xin và lệnh đóng đơn chung một giao dịch: đóng hỏng thì phiếu xin cũng không còn.
	kq = nhan_hang.dong_phan_con_lai(don, ("%s. Đã xin mua lại ở phiếu %s" % (ly_do.strip(), phieu)) if phieu else ly_do,
		phieu or KHONG_MUA_LAI)
	return dict(kq, phieu=phieu) if phieu else kq


@frappe.whitelist()
def tinh_trang(don):
	"""Form Đơn mua hàng trên Desk: đơn còn chờ giao không, quá hẹn chưa, kho đang nhận
	không, người xem có được bấm hai nút không. Một nguồn với app (la_qua_hen)."""
	from frappe.utils import nowdate

	from vagabond.quyen_phan_he import duoc_thu_mua

	if not frappe.has_permission("Purchase Order", "read", don):
		frappe.throw("Không có quyền xem đơn mua %s." % don, frappe.PermissionError)
	cot = ["name", "docstatus", "status", "per_received", "schedule_date", "transaction_date", "vgb_huy"] + (
		[O_HEN_LAI] if co_o_hen_lai() else [])
	d = frappe.db.get_value("Purchase Order", don, cot, as_dict=True) or {}
	return tinh_trang_thuan(d, nowdate(), don in don_dang_nhan([don]), duoc_thu_mua())


def tinh_trang_thuan(d, hom_nay, dang_nhan, sua):
	"""THUẦN: trạng thái chờ giao của một đơn cho form Desk."""
	cho = bool(d) and d.get("docstatus") == 1 and not _so(d.get("vgb_huy")) and \
		d.get("status") not in ("Closed", "Completed") and _so(d.get("per_received")) < 99.99
	hen = hen_hieu_luc(d.get("schedule_date"), d.get(O_HEN_LAI)) if d else ""
	# Đơn đặt trước MOC_BAO: không nhắc trễ hẹn (anh Việt 21/12), nút vẫn còn cho Thu mua dọn.
	bao = bool(d) and la_don_bao(d.get("transaction_date"))
	return {"cho_giao": 1 if cho else 0, "hen": hen, "hen_lai": _ngay(d.get(O_HEN_LAI)) if d else "",
		"qua_hen": 1 if (cho and bao and la_qua_hen(d.get("schedule_date"), d.get(O_HEN_LAI), hom_nay)) else 0,
		"tre_ngay": tre_ngay_bao(d.get("schedule_date"), d.get(O_HEN_LAI), d.get("transaction_date"), hom_nay) if cho else 0,
		"dang_nhan": 1 if (cho and dang_nhan) else 0, "sua": 1 if sua else 0}


def _coi_duoc_mon_da_dat():
	if frappe.session.user in (None, "", "Guest"):
		frappe.throw("Cần đăng nhập.", frappe.PermissionError)


@frappe.whitelist()
def mon_da_dat(ma_hang):
	"""Màn lập phiếu yêu cầu mua: món nào đã đặt nhà cung cấp mà chưa về. Không có giá."""
	_coi_duoc_mon_da_dat()
	if isinstance(ma_hang, str):
		try:
			ma_hang = json.loads(ma_hang or "[]")
		except ValueError:
			ma_hang = [ma_hang]
	ma_hang = [str(x) for x in (ma_hang or []) if x][:200]
	theo = don_mo_theo_mon(ma_hang) if ma_hang else {}
	ra = {}
	for ma, ds in theo.items():
		ra[ma] = [{"don": x["don"], "ten_ncc": x["ten_ncc"], "hen": x["hen"], "con_lai": x["con_lai"], "dvt": x["dvt"],
			"qua_hen": x["qua_hen"], "tre_ngay": x["tre_ngay"], "cau": dong_bao_bep(x)} for x in ds]
	return {"mon": ra, "cho_mua": dang_cho_mua(ma_hang)}


def dang_cho_mua(ma_hang):
	"""v1148: {món: [phiếu xin đã gửi mà Thu mua chưa mua]}, để người xin sau thấy mà khỏi xin trùng.

	Màn chỉ hiện dòng về đúng kho đang chọn. Phiếu hệ thống tự soạn không tính. Lỗi thì coi như không có,
	không làm hỏng màn lập phiếu."""
	if not ma_hang:
		return {}
	try:
		from vagabond.gom_mua import dong_cho_gom

		ra = {}
		for d in dong_cho_gom(ma_hang):
			if not int(d.get("may") or 0):
				ra.setdefault(d["ma"], []).append({"phieu": d["phieu"], "kho": d.get("kho") or "", "bo_phan": d.get("bo_phan") or "",
					"nguoi": d.get("nguoi") or "", "sl": round(_so(d["xin"]) / (_so(d.get("cf")) or 1), 6), "dvt": d.get("uom") or d.get("dvt") or "",
					"tao": str(d.get("tao") or "")[:10]})
		return ra
	except Exception:
		frappe.log_error(frappe.get_traceback(), "don_mua_cho: phiếu xin đang chờ mua")
		return {}


@frappe.whitelist(methods=["POST"])
def nhac_thu_mua(ma_hang):
	"""Nút Nhắc Thu mua: tin Zalo cho Thu mua, mỗi người mỗi món mỗi ngày một lần."""
	from frappe.utils import nowdate

	from vagabond import kenh_zalo

	_coi_duoc_mon_da_dat()
	ma = str(ma_hang or "").strip()
	ds = (don_mo_theo_mon([ma]).get(ma) or []) if ma else []
	if not ds:
		return {"ok": 0, "cau": "Món này hiện không có đơn mua nào đang chờ giao."}
	ten_nguoi = frappe.db.get_value("User", frappe.session.user, "full_name") or frappe.session.user
	dong = ["Món %s, người hỏi %s" % (ds[0]["ten_mon"], ten_nguoi)] + [
		"Đơn %s: %s" % (x["don"], dong_bao_bep(x)) for x in ds[:5]]
	khoa = "hoi_hang:%s:%s:%s" % (ma, frappe.session.user, nowdate())
	ten = kenh_zalo.bao("viec", "kho", "Bộ phận hỏi hàng đã đặt chưa về", dong,
		link=frappe.utils.get_url("/app/purchase-order/%s" % ds[0]["don"]), khoa=khoa,
		ma_tin="tm_bo_phan_hoi_hang", nguon="Purchase Order")
	frappe.db.commit()
	if ten:
		return {"ok": 1, "cau": "Đã nhắc Thu mua qua Zalo."}
	if kenh_zalo.co_nhom_nhan("viec", "kho", "tm_bo_phan_hoi_hang"):
		return {"ok": 1, "cau": "Hôm nay đã nhắc Thu mua món này rồi."}
	return {"ok": 0, "cau": "Chưa có nhóm Zalo nào nhận tin này. Báo quản trị hệ thống tích tin cho nhóm Thu mua."}


def don_nhan_het(dong):
	"""THUẦN: đơn nào MỌI món còn thiếu đều có dòng phiếu nhập nháp (kho đang nhận cả đơn).

	dong: [(đơn, món, có phiếu nháp 0/1)] của các dòng còn thiếu. Đơn thiếu hai món mà phiếu
	nháp chỉ có một món thì KHÔNG tính: món kia vẫn là nhà cung cấp chưa giao (Codex #912)."""
	theo = {}
	for don, _ma, nhan in dong or []:
		if don:
			theo[don] = theo.get(don, True) and bool(int(nhan or 0))
	return {d for d, het in theo.items() if het}


def _co_phieu_nhap_nhap(don):
	"""Đơn có món nào đang nằm trên phiếu nhập kho nháp còn sống không."""
	from frappe.utils import add_days, nowdate

	ts = {"moc": add_days(nowdate(), -NGAY_PHIEU_NHAP_NHAP), "don": don}
	return bool(frappe.db.sql("""select 1 from `tabPurchase Receipt Item` pri
		join `tabPurchase Receipt` pr on pr.name = pri.parent
		where pr.docstatus = 0""" + _loc_pn_song() + _loc_da_ve(ts) + """ and pr.creation >= %(moc)s and pri.purchase_order = %(don)s
		limit 1""", ts))


def don_dang_nhan(cac_don):
	"""Đơn mà mọi món còn thiếu đều có phiếu nhập kho nháp (chưa huỷ mềm, tạo trong
	NGAY_PHIEU_NHAP_NHAP ngày): kho đang nhận. Theo từng món như doc_dong_mo."""
	from frappe.utils import add_days, nowdate

	ds = sorted({x for x in (cac_don or []) if x})
	if not ds:
		return set()
	ts = {"moc": add_days(nowdate(), -NGAY_PHIEU_NHAP_NHAP), "ds": ds, "eps": EPS}
	return don_nhan_het(frappe.db.sql("""select poi.parent, poi.item_code,
			exists(select 1 from `tabPurchase Receipt Item` pri
				join `tabPurchase Receipt` pr on pr.name = pri.parent
				where pr.docstatus = 0""" + _loc_pn_song() + _loc_da_ve(ts) + """ and pr.creation >= %(moc)s
					and pri.purchase_order = poi.parent and pri.item_code = poi.item_code) as nhan
		from `tabPurchase Order Item` poi
		where poi.parent in %(ds)s and poi.qty - poi.received_qty > %(eps)s""", ts))


def ds_qua_hen(hom_nay=None):
	"""Đơn mua quá hẹn hiệu lực còn nợ hàng, mỗi đơn một dòng (cho tin 08:00).

	Một nguồn với màn Đơn mua hàng: dùng la_qua_hen."""
	from frappe.utils import nowdate

	hn = _ngay(hom_nay or nowdate())
	cot = ["name", "supplier_name", "schedule_date", "per_received"] + ([O_HEN_LAI] if co_o_hen_lai() else [])
	ds = frappe.get_all("Purchase Order", filters={"docstatus": 1, "status": ["not in", ("Closed", "Completed")],
		"per_received": ["<", 99.99], "schedule_date": ["<", hn], "vgb_huy": ["!=", 1],
		"transaction_date": [">=", MOC_BAO]},
		fields=cot, order_by="schedule_date asc", limit_page_length=0)
	ra = []
	nhan = don_dang_nhan([d.get("name") for d in ds])
	for d in ds:
		if not la_qua_hen(d.get("schedule_date"), d.get(O_HEN_LAI), hn):
			continue
		d["hen"] = hen_hieu_luc(d.get("schedule_date"), d.get(O_HEN_LAI))
		d["tre_ngay"] = so_ngay_tre(d.get("schedule_date"), d.get(O_HEN_LAI), hn)
		d["dang_nhan"] = 1 if d.get("name") in nhan else 0
		d["can_chon"] = 1 if (d["tre_ngay"] >= SO_NGAY_HOI and _so(d.get("per_received")) <= 0.01
			and not d["dang_nhan"]) else 0
		ra.append(d)
	return ra


def _bo_phan_xin(cac_don):
	"""{(đơn, món): [bộ phận đã xin]} qua dòng phiếu xin nối vào dòng đơn mua."""
	if not cac_don:
		return {}
	from vagabond import gop_dong_mua

	gop = gop_dong_mua.phieu_cua_don(cac_don)
	cua = dict(frappe.get_all("Material Request", filters={"name": ["in", sorted({p for _d, _m, p in gop})]},
		fields=["name", "bo_phan_yeu_cau"], as_list=True, limit_page_length=0)) if gop else {}
	ra = {}
	for r in [{"don": d, "ma": m, "bo_phan": cua.get(p)} for d, m, p in gop] + frappe.db.sql("""select poi.parent as don, poi.item_code as ma, mr.bo_phan_yeu_cau as bo_phan
		from `tabPurchase Order Item` poi
		join `tabMaterial Request` mr on mr.name = poi.material_request
		where poi.parent in %(ds)s and ifnull(poi.material_request, '') != ''""", {"ds": list(cac_don)}, as_dict=True):
		bp = (r.get("bo_phan") or "").strip()
		if bp:
			ds = ra.setdefault((r["don"], r["ma"]), [])
			if bp not in ds:
				ds.append(bp)
	return ra


def _nhom_cua(bo_phan_chung, b):
	"""Nhóm Zalo của bộ phận đã xin: theo ô Nhóm nhận tin quản trị chọn trên Department
	(bo_phan_chung.nhom_tin); chữ bộ phận không phải mã Department thì đoán theo tên (Codex #912)."""
	return bo_phan_chung.nhom_tin(b) or bo_phan_chung.nhom_tin_goi_y(b)


def nhac_bo_phan_tre_hen():
	"""Lịch 08:00: mỗi bộ phận đã xin (Bếp, Bán hàng) nhận tin món mình xin đã đặt mà trễ hẹn."""
	try:
		from frappe.utils import nowdate

		from vagabond import bo_phan_chung, kenh_zalo

		hn = nowdate()
		theo = gom_don_mo(doc_dong_mo(None), hn)
		tre = [x for ds in theo.values() for x in ds if x["qua_hen"] and not x.get("dang_nhan")]
		if not tre:
			return
		bp = _bo_phan_xin({x["don"] for x in tre})
		dong = []
		for x in tre:
			for b in bp.get((x["don"], x["ma"])) or []:
				dong.append(dict(x, bo_phan=b, nhom=_nhom_cua(bo_phan_chung, b)))
		theo_tin = soan_tin_bo_phan(dong)
		link = frappe.utils.get_url("/app/purchase-order?status=To%20Receive%20and%20Bill")
		# Mã tin viết thẳng ở từng lời gọi (ca thu_tin_zalo_604 dò nơi phát theo mã).
		if theo_tin.get("bep_hang_cho_ve"):
			kenh_zalo.bao("viec", "kho", "Hàng bếp đã xin, đặt rồi mà trễ hẹn",
				kenh_zalo.cat_dong(theo_tin["bep_hang_cho_ve"], 10, "món"), link=link,
				khoa="hang-cho-ve:bep:%s" % hn, ma_tin="bep_hang_cho_ve")
		if theo_tin.get("bh_hang_cho_ve"):
			kenh_zalo.bao("viec", "kho", "Hàng cửa hàng đã xin, đặt rồi mà trễ hẹn",
				kenh_zalo.cat_dong(theo_tin["bh_hang_cho_ve"], 10, "món"), link=link,
				khoa="hang-cho-ve:bh:%s" % hn, ma_tin="bh_hang_cho_ve")
	except Exception:
		frappe.log_error(frappe.get_traceback(), "don_mua_cho: tin bộ phận hàng trễ hẹn")
