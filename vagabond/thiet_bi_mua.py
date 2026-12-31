# -*- coding: utf-8 -*-
"""Hàng về thì tự có dòng thiết bị, nối với mã hàng, đơn mua, nhà cung cấp (anh Việt chọn 31/12/2026).

Anh Việt 23/12/2026: mã TB riêng không khớp mã hàng và đơn mua, muốn mua lại đúng cái tủ đó thì
không biết lấy đâu ra. TB vẫn là số tem của TỪNG CHIẾC; nay mỗi chiếc nhớ mã hàng, đơn mua, phiếu
nhập, nhà cung cấp, giá, thuế, bảo hành. Kho chỉ chụp tem, chọn chỗ đặt.

Một hàm dong_bo(phiếu nhập) đưa sổ thiết bị về đúng trạng thái của chứng từ, chạy bao nhiêu lần
cũng ra một kết quả: phiếu ghi sổ thì đủ số chiếc, phiếu huỷ hoặc hàng trả lại thì ngưng đúng số
chiếc đó (không xoá dòng nào), phiếu lập lại thì dùng tiếp dòng cũ.

Hook chỉ XẾP việc nền sau khi giao dịch xong, nên không bao giờ chặn hay làm chậm việc nhận hàng.
Lượt quét đêm bù việc nền bị mất. Tệp này không ghi sổ kho, sổ cái, không sửa phiếu nhập.

Phần THUẦN đứng trước vạch, phần chạm hệ đứng sau.
"""

import re

# Đồ dưới mức này (chuột máy tính, đèn lẻ, nồi nhỏ) không mở dòng theo dõi riêng.
GIA_TU = 500000
# Phiếu nhập trước ngày này không tự sinh dòng: máy cũ Kho đã khai tay. Ghi sổ hoá đơn mua cũng đổi
# ngày sửa của phiếu, nên lượt đêm vẫn gặp lại phiếu cũ.
TU_NGAY = "2026-12-31"
CHIEC_TOI_DA = 30
_RE_CONG_SUAT = re.compile(r"(?<![\w.,])\d+(?:[.,]\d+)?\s*(?:kW|W|HP|BTU)\b", re.IGNORECASE)
# (chữ đầu của tên mã, loại máy trong sổ). Cụm dài đứng trước. Không khớp thì "Khác", Kho chọn lại.
LOAI_THEO_TEN = (("tủ trưng bày", "Tủ trưng bày bánh"), ("tủ đông", "Tủ đông"), ("tủ mát", "Tủ mát"), ("tủ lạnh", "Tủ mát"),
	("tủ ủ", "Tủ ủ bột"), ("máy lạnh", "Máy lạnh"), ("lò vi sóng", "Lò vi sóng"), ("lò nướng tầng", "Lò tầng"),
	("lò nướng", "Lò đối lưu"), ("lò đối lưu", "Lò đối lưu"), ("máy trộn bột", "Máy trộn bột"), ("máy cán bột", "Máy cán bột"),
	("máy đánh kem", "Máy đánh kem"), ("bếp", "Bếp từ, bếp gas"), ("máy rửa chén", "Máy rửa chén"),
	("máy pha cà phê", "Máy pha cà phê"), ("máy xay cà phê", "Máy xay cà phê"), ("máy làm đá", "Máy làm đá"),
	("máy xay sinh tố", "Máy xay sinh tố"), ("cân", "Cân điện tử"), ("nhiệt kế", "Nhiệt kế"),
	("máy đánh trứng", "Máy đánh trứng cầm tay"), ("máy ảnh", "Máy ảnh"), ("ống kính", "Ống kính"), ("máy quay", "Máy quay"),
	("micro", "Micro"), ("máy tính xách tay", "Máy tính xách tay"), ("điện thoại", "Điện thoại"), ("máy tính bảng", "Máy tính bảng"))


def doan_loai(ten):
	"""THUẦN: loại máy trong sổ Thiết bị theo tên mã hàng."""
	t = " ".join(str(ten or "").lower().split())
	return next((l for c, l in LOAI_THEO_TEN if t == c or t.startswith(c + " ")), "Khác")


def tu_dong(ten_ncc, dac_diem, ds_hang):
	"""THUẦN: (hãng, model, công suất) của chiếc vừa mua, CHỈ từ dòng chứng từ (Codex #1336).

	Một mã hàng dùng chung cho nhiều hãng, nên không lấy hãng, quy cách khai trên mã gán cho chiếc
	mới. Dòng không ghi thì để trống, Kho chụp tem là có. Nhãn hiệu Thu mua đã ghi thắng tên hàng."""
	from vagabond import dac_diem_hang as dd, quy_tac_ma as qt

	da = dict(dd.doc(dac_diem))
	chu = [str(x or "") for x in (ten_ncc, da.get(dd.GOC), da.get(dd.CACH))]
	hang = da[dd.HIEU] if dd.HIEU in da else next((h for h in (qt._hang_trong(c, ds_hang) for c in chu) if h), "")
	cs = next((m for m in map(_RE_CONG_SUAT.search, chu) if m), None)
	return hang[:80], next((k for k in map(qt._ky_hieu, chu) if k), "")[:80], cs.group(0) if cs else ""


def so_chiec(nhom, ten, stock_qty, gia):
	"""THUẦN: dòng phiếu nhập này cần mấy dòng thiết bị. gia là giá một chiếc trước thuế."""
	from vagabond import quy_tac_ma as qt

	if qt.loai(nhom, ten) != qt.THIET_BI or float(gia or 0) < GIA_TU:
		return 0
	n = int(float(stock_qty or 0) + 1e-6)
	return n if 0 < n <= CHIEC_TOI_DA else 0


def can_them(da_co, n, ngay):
	"""THUẦN: số thứ tự các chiếc cần thêm dòng. ngay: ngày phiếu nhập."""
	return list(range(da_co + 1, n + 1)) if str(ngay)[:10] >= TU_NGAY else []


def dong_nguon(r, dong_moi, dong_cu):
	"""THUẦN: dòng của phiếu đã huỷ ứng với dòng r của phiếu lập lại; không phân biệt được thì "" (Codex #1340).

	Theo đúng dòng đơn mua trước, không theo thứ tự dòng. Mã chỉ có một dòng ở cả hai phiếu thì chính là nó."""
	def loc(ds, theo_don):
		return [d for d in ds if d["item_code"] == r["item_code"] and (not theo_don or d["purchase_order_item"] == r["purchase_order_item"])]
	for theo_don in ((True, False) if r["purchase_order_item"] else (False,)):
		cu = loc(dong_cu, theo_don)
		if len(cu) == 1 and len(loc(dong_moi, theo_don)) == 1:
			return cu[0]["name"]
	return ""


def nhan_chiec(ds, n):
	"""THUẦN: (các chiếc chuyển sang phiếu lập lại có n chiếc, số thừa phải hỏi). Chiếc đã có tem, seri đi trước;
	số đã có tem nhiều hơn n thì chuyển hết chứ không đoán chiếc nào bớt đi."""
	co_tem = [m["name"] for m in ds if not m["moi"]]
	if len(co_tem) > n:
		return co_tem, len(co_tem) - n
	return (co_tem + [m["name"] for m in ds if m["moi"]])[:n], 0


def ke_hoach(co, can_ngung):
	"""THUẦN: đưa số chiếc ngưng của một dòng phiếu về đúng số đã trả hoặc huỷ.

	co: [{name, ngung, ngung_theo, moi}] (moi: chưa ai chụp tem, ghi seri). Trả {ngung, dung_lai,
	chua_ro}. Trả một phần mà các chiếc còn lại đều đã có tem thì không đoán chiếc nào đã trả."""
	da = [m for m in co if m["ngung"]]
	can = min(can_ngung, len(co)) - len(da)
	if can < 0:
		return {"ngung": [], "dung_lai": [m["name"] for m in da if m["ngung_theo"]][:-can], "chua_ro": 0}
	con = [m for m in co if not m["ngung"]]
	chon = con if can >= len(con) else [m for m in con if m["moi"]][::-1][:can]
	return {"ngung": [m["name"] for m in chon], "dung_lai": [], "chua_ro": can - len(chon)}


# ------------------------------------------------------------ phần chạm hệ

import frappe  # noqa: E402
from frappe.utils import add_months, cint, flt, getdate  # noqa: E402

from vagabond.bao_tri import DT_MAY, TOI_DA_CHU, TOI_DA_TEN, chu_ky_mac_dinh, nhom_cua  # noqa: E402

PR = "Purchase Receipt"


def khi_phieu_nhap(doc, method=None):
	"""Hook ghi sổ, huỷ Phiếu nhập kho. Chỉ xếp việc, không đọc ghi gì trong giao dịch nhận hàng."""
	try:
		ten = doc.get("return_against") if cint(doc.get("is_return")) else doc.name
		if ten:
			frappe.enqueue("vagabond.thiet_bi_mua.dong_bo", queue="short", enqueue_after_commit=True, phieu=ten)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "thiet_bi_mua: xếp việc")


def quet(phieu=None):
	"""Lượt đêm: phiếu nhập đổi trong hai ngày qua có hàng thuộc nhóm thiết bị thì đồng bộ lại."""
	from vagabond.quy_tac_ma import NHOM_AP

	ds = phieu if phieu is not None else [r[0] for r in frappe.db.sql("""select distinct if(pr.is_return = 1, pr.return_against, pr.name)
		from `tabPurchase Receipt` pr join `tabPurchase Receipt Item` i on i.parent = pr.name
		where pr.docstatus in (1, 2) and pr.modified >= date_sub(now(), interval 2 day) and i.item_group in %s""", (NHOM_AP,)) if r[0]]
	for ten in ds:
		try:
			dong_bo(ten)
			if phieu is None:
				frappe.db.commit()
		except Exception:
			if phieu is not None:
				raise
			frappe.db.rollback()
			frappe.log_error(frappe.get_traceback(), "thiet_bi_mua: %s" % ten)


def dong_bo(phieu):
	"""Đưa các dòng thiết bị của một phiếu nhập về đúng trạng thái chứng từ. Trả {them, ngung, dung_lai}."""
	dau = frappe.db.sql("""select docstatus, is_return, amended_from, supplier, posting_date from `tabPurchase Receipt`
		where name = %s for update""", (phieu,), as_dict=True)
	kq = {"them": [], "ngung": [], "dung_lai": []}
	if not dau or cint(dau[0].is_return) or not cint(dau[0].docstatus):
		return kq
	pr = dau[0]
	dong = frappe.db.sql("""select i.name, i.item_code, i.stock_qty, i.base_net_amount, i.purchase_order, i.purchase_order_item,
			i.vgb_hang_mua, i.vgb_dac_diem, it.item_name, it.item_group
		from `tabPurchase Receipt Item` i join `tabItem` it on it.name = i.item_code
		where i.parent = %s order by i.idx""", (phieu,), as_dict=True) if _du_cot() else []
	for r in dong:
		gia = flt(r.base_net_amount) / flt(r.stock_qty) if flt(r.stock_qty) else 0
		n = so_chiec(r.item_group, r.item_name, r.stock_qty, gia) if pr.docstatus == 1 else 0
		if n:
			nhac = _nhan_lai(pr, phieu, r, gia, n, dong)
		co = _cua_dong(r.name)
		for stt in can_them(len(co), n, pr.posting_date):
			ten = _them(pr, phieu, r, gia, stt, nhac)
			kq["them"].append(ten)
			co.append({"name": ten, "ngung": 0, "ngung_theo": "", "moi": 1})
		if not co:
			continue
		tra = _da_tra(phieu, r.name) if pr.docstatus == 1 else []
		viec = ke_hoach(co, int(sum(flt(t.qty) for t in tra) + 1e-6) if pr.docstatus == 1 else len(co))
		theo = tra[-1].name if tra else phieu
		for ten in viec["ngung"]:
			_ghi(ten, ngung=1, ngung_theo=theo)
		for ten in viec["dung_lai"]:
			_ghi(ten, ngung=0, ngung_theo=None)
		if viec["chua_ro"]:
			_nhac_tra([m["name"] for m in co if not m["ngung"]], viec["chua_ro"], theo)
		kq["ngung"] += viec["ngung"]
		kq["dung_lai"] += viec["dung_lai"]
	return kq


def _du_cot():
	"""Site cài mới chưa có hai ô riêng của dòng phiếu nhập thì chưa làm gì."""
	return all(frappe.db.has_column("Purchase Receipt Item", o) for o in ("vgb_hang_mua", "vgb_dac_diem"))


def _cua_dong(dong):
	# Đọc có khoá: lượt vừa chờ khoá phiếu phải thấy dòng lượt trước mới thêm.
	return [{"name": m.name, "ngung": cint(m.ngung), "ngung_theo": m.ngung_theo or "", "moi": int(not (m.anh_tem or m.so_seri))}
		for m in frappe.db.sql("""select name, ngung, ngung_theo, anh_tem, so_seri from `tabVagabond Thiet Bi`
			where phieu_nhap_dong = %s order by name for update""", (dong,), as_dict=True)]


def _da_tra(phieu, dong):
	return frappe.db.sql("""select r.name, abs(ri.stock_qty) as qty from `tabPurchase Receipt Item` ri
		join `tabPurchase Receipt` r on r.name = ri.parent
		where r.is_return = 1 and r.docstatus = 1 and r.return_against = %s and ri.purchase_receipt_item = %s
		order by r.creation lock in share mode""", (phieu, dong), as_dict=True)


def _nhan_lai(pr, phieu, r, gia, n, dong):
	"""Phiếu lập lại sau khi huỷ: chiếc máy vẫn là chiếc đó, chuyển dòng cũ sang đúng dòng nguồn của phiếu mới. Giá,
	ngày, nhà cung cấp, đơn mua, thuế theo phiếu mới; giữ tem, seri, nhật ký, và ngày bảo hành Kho đã sửa theo tem.
	Trả câu nhắc cho dòng mới khi không phân biệt được dòng nào là máy cũ."""
	cu = pr.amended_from
	if not cu or _cua_dong(r.name):
		return ""
	dong_cu = frappe.db.sql("""select name, item_code, purchase_order_item from `tabPurchase Receipt Item`
		where parent = %s order by idx""", (cu,), as_dict=True)
	nguon = dong_nguon(r, dong, dong_cu)
	if not nguon:
		co_may = frappe.db.count(DT_MAY, {"phieu_nhap": cu, "ma_hang": r.item_code})
		return "Phiếu nhập %s được lập lại, chưa rõ máy cũ nào ứng với dòng này. Xem các máy đã ngưng của phiếu đó." % cu if co_may else ""
	ds = _cua_dong(nguon)
	chon, thua = nhan_chiec(ds, n)
	for i, ten in enumerate(chon, 1):
		doc = frappe.get_doc(DT_MAY, ten)
		moi = _tu_chung_tu(pr, phieu, r, gia, i)
		dong_don_cu = next((d.purchase_order_item for d in dong_cu if d.name == nguon), None)
		if doc.bao_hanh_toi and getdate(doc.bao_hanh_toi) != _het_bao_hanh(doc.ngay_mua, dong_don_cu):
			moi.pop("bao_hanh_toi")
		if doc.ngung_theo:
			moi.update(ngung=0, ngung_theo=None)
		_ghi(ten, **moi)
	if thua:
		_nhac(chon, "Phiếu nhập lập lại %s ít hơn %d chiếc. Chiếc nào không có thì mở Sửa máy, tích Ngưng dùng." % (phieu, thua), phieu)
	return ""


def _ghi(ten, **o):
	doc = frappe.get_doc(DT_MAY, ten)
	doc.update(o)
	doc.flags.vgb_bao_tri = True
	doc.save(ignore_permissions=True)


def _nhac_tra(ds, so, theo):
	_nhac(ds, "Đã trả nhà cung cấp %d chiếc theo %s. Chiếc nào đã trả thì mở Sửa máy, tích Ngưng dùng." % (so, theo), theo)


def _nhac(ds, cau, theo):
	for ten in ds:
		cu = frappe.db.get_value(DT_MAY, ten, "ghi_chu") or ""
		if theo not in cu:
			_ghi(ten, ghi_chu=(cau + ("\n" + cu if cu else ""))[:TOI_DA_CHU])


def _thue(don, dong):
	"""Chữ thuế của món trên đơn mua: "8%", "KCT"; đơn chưa chọn thuế thì rỗng."""
	from vagabond import thue_don_mua as thue

	po = frappe.get_doc("Purchase Order", don)
	t = thue.thue_hien(po)
	if t["thieu"] and t["chon"] != thue.NHIEU:
		return ""
	if t["chon"] == thue.NHIEU:
		muc = next((d.get(thue.O_DONG) for d in po.items if d.name == dong), "") or ""
		return "KCT" if muc == thue.KCT else muc
	return t["nhan"]


def _het_bao_hanh(ngay, dong_don):
	thang = cint(frappe.db.get_value("Purchase Order Item", dong_don, "vgb_bao_hanh_thang")) if dong_don else 0
	return getdate(add_months(getdate(ngay), thang)) if thang and ngay else None


def _tu_chung_tu(pr, phieu, r, gia, stt):
	"""Mọi ô lấy từ chứng từ, một nguồn cho dòng mới và dòng nhận lại từ phiếu đã huỷ."""
	return {"ma_hang": r.item_code, "nha_cung_cap": pr.supplier, "don_mua": r.purchase_order or "", "phieu_nhap": phieu,
		"phieu_nhap_dong": r.name, "khoa_nhap": "%s:%d" % (r.name, stt), "ngay_mua": pr.posting_date, "gia_tri": flt(gia, 0),
		"thue_suat": _thue(r.purchase_order, r.purchase_order_item) if r.purchase_order else "",
		"bao_hanh_toi": _het_bao_hanh(pr.posting_date, r.purchase_order_item)}


def _them(pr, phieu, r, gia, stt, nhac=""):
	from vagabond import quy_tac_ma as qt

	loai = doan_loai(r.item_name)
	nhom = nhom_cua(loai)
	hang, model, cs = tu_dong(r.vgb_hang_mua, r.vgb_dac_diem, qt.ds_hang())
	doc = frappe.new_doc(DT_MAY)
	doc.update({"ten_may": str(r.item_name or r.item_code)[:TOI_DA_TEN], "loai": loai, "nhom": nhom, "chu_ky_ngay": chu_ky_mac_dinh(loai, nhom),
		"hang": hang, "model": model, "cong_suat": cs, "ghi_chu": nhac, **_tu_chung_tu(pr, phieu, r, gia, stt)})
	doc.flags.vgb_bao_tri = True
	doc.insert(ignore_permissions=True)
	return doc.name


def nguon_mua(m):
	"""Khối Mua lại trên chi tiết máy: mã hàng, nhà cung cấp, đơn mua. Máy khai tay mới nối mã thì
	lấy lần mua gần nhất của mã đó, ghi rõ là lần gần nhất, không nhận là đơn của chiếc này."""
	ra = {"ma_hang": m.ma_hang or "", "ten_hang": "", "don_mua": m.don_mua or "", "phieu_nhap": m.phieu_nhap or "",
		"ngay": str(m.ngay_mua or ""), "thue": m.thue_suat or "", "ncc": m.nha_cung_cap or "", "gan_nhat": 0}
	if not m.ma_hang:
		return ra
	ra["ten_hang"] = frappe.db.get_value("Item", m.ma_hang, "item_name") or ""
	if not m.phieu_nhap:
		g = frappe.db.sql("""select po.name, po.supplier, po.transaction_date from `tabPurchase Order Item` i
			join `tabPurchase Order` po on po.name = i.parent where i.item_code = %s and po.docstatus = 1
			order by po.transaction_date desc, po.creation desc limit 1""", (m.ma_hang,), as_dict=True)
		if g:
			ra.update(don_mua=g[0].name, ncc=g[0].supplier, ngay=str(g[0].transaction_date), gan_nhat=1)
	ra["ten_ncc"] = (frappe.db.get_value("Supplier", ra["ncc"], "supplier_name") if ra["ncc"] else "") or ""
	return ra


@frappe.whitelist()
def ds_ma_hang():
	"""Mã hàng loại Thiết bị, máy móc để nối cho máy khai tay: [{ma, ten, phu}]."""
	from vagabond import bao_tri, quy_tac_ma as qt

	bao_tri._kiem_sua()
	cot = ["name", "item_name", "item_group"] + [o for o in ("custom_thuong_hieu", "custom_quy_cach") if frappe.db.has_column("Item", o)]
	return [{"ma": i.name, "ten": i.item_name or i.name, "phu": " · ".join(x for x in (i.name, i.get("custom_thuong_hieu"), i.get("custom_quy_cach")) if x)}
		for i in frappe.get_all("Item", filters={"disabled": 0, "item_group": ["in", qt.NHOM_AP]}, fields=cot, order_by="item_name asc",
			limit_page_length=0) if qt.loai(i.item_group, i.item_name) == qt.THIET_BI]


@frappe.whitelist(methods=["POST"])
def noi_ma(name, ma_hang):
	"""Nối mã hàng cho máy khai tay. Máy sinh từ phiếu nhập thì mã theo chứng từ, không đổi ở đây."""
	from vagabond import bao_tri, quy_tac_ma as qt

	bao_tri._kiem_sua()
	may = frappe.db.sql("select phieu_nhap from `tabVagabond Thiet Bi` where name = %s for update", (name,), as_dict=True)
	if not may:
		frappe.throw("Không thấy máy %s." % name)
	if may[0].phieu_nhap:
		frappe.throw("Máy này đã nối mã theo phiếu nhập %s." % may[0].phieu_nhap)
	i = frappe.db.get_value("Item", {"name": ma_hang, "disabled": 0}, ["item_name", "item_group"], as_dict=True)
	if not i or qt.loai(i.item_group, i.item_name) != qt.THIET_BI:
		frappe.throw("Chọn mã hàng loại thiết bị, máy móc đang dùng.")
	_ghi(name, ma_hang=ma_hang)
	return bao_tri.chi_tiet(name)
