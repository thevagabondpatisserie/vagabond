"""Kiem ke xoay vong hang ngay (anh Viet chot 02/08/2026).

Y anh Viet: cho MOI nhan vien di kiem hang moi ngay de khong bi don viec cuoi
thang. Hai rang buoc anh chot:

1. Phieu kiem ke lap tay: nhan vien chi DEM va chot; dieu chinh ton kho qua
   quan ly duyet (trang thai "Cho duyet" -> quan ly ghi so). Phieu Dem hom nay
   cua bep thi KHONG qua duyet nua: chot la vao so luon (anh Viet 26/12/2026,
   v1085, xem `chot_dem_hang_ngay`).
2. May tu chia lich xoay vong, nhan vien mo app la thay hom nay dem gi, khong
   phai tu nghi - trong thang di het mot vong kho, hang dat tien dem day hon.

Cach chia hang (kieu ABC theo gia tri ton):
- Xep moi ma theo gia tri ton (so luong x gia von) giam dan trong tung kho.
- Cong don den 70% gia tri = hang A, den 90% = hang B, con lai hang C.
- Chu ky dem: A moi 7 ngay, B 15 ngay, C 30 ngay.
- Moi ngay chi liet ke toi da MOI_NGAY ma qua han lau nhat, de mot ca lam
  duoc trong 15-20 phut chu khong thanh gong ganh.
"""

import frappe
from frappe.utils import add_days, cint, flt, getdate, nowdate

VAI_DEM = {
	"System Manager",
	"Stock Manager",
	"Stock User",
	"Kiểm kê viên",
	"Bộ phận đặt hàng",
	"Manufacturing User",
}
VAI_DUYET = {"System Manager", "Stock Manager"}

CHU_KY = {"A": 7, "B": 15, "C": 30}
NGUONG_A = 0.70
NGUONG_B = 0.90
MOI_NGAY = 40


def _duoc_dem():
	if not VAI_DEM & set(frappe.get_roles()):
		frappe.throw("Tài khoản của bạn chưa được cấp quyền kiểm kê.")


def duoc_duyet():
	return bool(VAI_DUYET & set(frappe.get_roles()))


# Phieu da DEM xong (nguoi dem da chot). "Cho duyet" la bep da can, da chot,
# chi con cho quan ly ghi so: mon do DA DEM. v646 (bep Pastry bao 09/11/2026):
# thieu "Cho duyet" thi phieu cho duyet bao lau, 10 mon do bi coi la chua dem
# va sang hom sau may chia lai dung 10 mon do (KK-26-00072 toi KK-26-00080,
# 05/11 toi 09/11, cung 10 ma). Duyet hay khong la viec cua so ton, khong phai
# cua lich dem.
TRANG_THAI_DA_DEM = ("Chờ duyệt", "Đã chốt", "Đã ghi sổ")


def _ngay_dem_gan_nhat(kho):
	"""Ma hang -> ngay duoc dem gan nhat trong kho do."""
	rows = frappe.db.sql(
		"""
		select ct.item_code as ma, max(p.ngay_kiem) as ngay
		from `tabChi Tiet Kiem Ke` ct
		join `tabPhieu Kiem Ke` p on p.name = ct.parent
		where p.kho = %s
		  and p.trang_thai in %s
		  and ct.da_dem = 1
		group by ct.item_code
		""",
		(kho, TRANG_THAI_DA_DEM),
		as_dict=True,
	)
	return {r["ma"]: getdate(r["ngay"]) for r in rows if r.get("ngay")}


def _ton_theo_kho(kho):
	"""Cac ma con ton trong kho kem gia tri ton."""
	return frappe.db.sql(
		"""
		select b.item_code as ma, b.actual_qty as sl, b.stock_value as gia_tri,
		       i.item_name as ten, i.item_group as nhom, i.stock_uom as dvt
		from `tabBin` b
		join `tabItem` i on i.name = b.item_code
		where b.warehouse = %s and b.actual_qty != 0 and i.disabled = 0
		""",
		(kho,),
		as_dict=True,
	)


# v1284 (anh Viet chon 31/12/2026 "Đếm trước món sổ vô lý"): so kho bep ghi con nhieu hon ca luong nhan
# trong SO_NGAY_NHAN ngay thi may tuong bep con du, khong dien san mon do vao phieu dieu chuyen.
SO_NGAY_NHAN = 30


def _da_nhan(kho, cac_ma, hom_nay):
	"""Ma hang -> luong da vao kho trong SO_NGAY_NHAN ngay. Phieu kiem ke khong phai hang ve."""
	if not cac_ma:
		return {}
	return {r["ma"]: flt(r["sl"]) for r in frappe.db.sql(
		"""
		select item_code as ma, sum(actual_qty) as sl
		from `tabStock Ledger Entry`
		where is_cancelled = 0 and actual_qty > 0 and voucher_type != 'Stock Reconciliation'
		  and item_code in %s and warehouse = %s and posting_date >= %s
		group by item_code
		""",
		(tuple(cac_ma), kho, str(add_days(hom_nay, -SO_NGAY_NHAN))),
		as_dict=True,
	)}


def ton_vo_ly(ton, da_nhan, so_ngay_chua_dem):
	"""THUAN: ton so cao vo ly: nhieu hon ca luong nhan 30 ngay qua. `so_ngay_chua_dem` None la chua dem
	bao gio. Moi dem trong 30 ngay thi so la so dem that, khong day len nua, de mon khac toi luot."""
	if so_ngay_chua_dem is not None and so_ngay_chua_dem < SO_NGAY_NHAN:
		return False
	return flt(da_nhan) > 0 and flt(ton) > flt(da_nhan)


def _xep_hang(ds):
	"""Gan hang A/B/C cho tung ma theo gia tri ton luy ke."""
	ds = sorted(ds, key=lambda x: flt(x.get("gia_tri")), reverse=True)
	tong = sum(flt(x.get("gia_tri")) for x in ds) or 1.0
	luy = 0.0
	for x in ds:
		luy += flt(x.get("gia_tri"))
		ty = luy / tong
		x["hang"] = "A" if ty <= NGUONG_A else ("B" if ty <= NGUONG_B else "C")
	return ds


@frappe.whitelist()
def lich_hom_nay(kho=None, gioi_han=None):
	"""Danh sach ma can dem hom nay cua mot kho.

	Tra ca ma chua bao gio duoc dem (uu tien cao nhat) lan ma da qua chu ky.
	"""
	_duoc_dem()
	return lich_kho(kho, gioi_han)


def lich_kho(kho, gioi_han=None):
	"""Như lich_hom_nay nhưng không kiểm vai: tin Zalo kiểm kê sáng (v628) chạy
	bằng lịch nền, và nút Đếm hôm nay đã kiểm vai ở cửa của nó."""
	if not kho:
		frappe.throw("Chưa chọn kho.")
	gioi_han = int(gioi_han or MOI_NGAY)
	hom_nay = getdate(nowdate())

	ds = _xep_hang(_ton_theo_kho(kho))
	lan_cuoi = _ngay_dem_gan_nhat(kho)

	# Chi kho bep: Kho tong giu hang du tru nen ton cao hon luong nhan la binh thuong.
	nhan = _da_nhan(kho, [x["ma"] for x in ds], hom_nay) if la_kho_bep_dem(kho) else {}

	den_han = []
	for x in ds:
		ngay = lan_cuoi.get(x["ma"])
		chu_ky = CHU_KY[x["hang"]]
		if ngay is None:
			qua_han = 9999  # chua bao gio dem
		else:
			qua_han = (hom_nay - ngay).days - chu_ky
		if qua_han >= 0:
			x["ngay_dem_cuoi"] = str(ngay) if ngay else ""
			x["qua_han"] = qua_han
			x["chu_ky"] = chu_ky
			x["vo_ly"] = ton_vo_ly(x.get("sl"), nhan.get(x["ma"]), (hom_nay - ngay).days if ngay else None)
			den_han.append(x)

	# Mon so vo ly len truoc, mon dat truoc. Con lai: qua han lau nhat truoc, cung muc thi hang dat truoc.
	# Khong tra dau `vo_ly` ra ngoai: nguoi dem khong duoc biet so may dang nghi mon nao.
	den_han.sort(key=lambda x: (0, 0, -flt(x.get("gia_tri"))) if x["vo_ly"] else (1, -x["qua_han"], -flt(x.get("gia_tri"))))
	chon = den_han[:gioi_han]
	return {
		"kho": kho,
		"ngay": str(hom_nay),
		"tong_ma_ton": len(ds),
		"tong_den_han": len(den_han),
		"gioi_han": gioi_han,
		"duoc_duyet": 1 if duoc_duyet() else 0,
		"dong": [
			{
				"ma_hang": x["ma"],
				"ten": x.get("ten") or "",
				"nhom": x.get("nhom") or "",
				"dvt": x.get("dvt") or "",
				"hang": x["hang"],
				"ton": flt(x.get("sl")),
				"ngay_dem_cuoi": x.get("ngay_dem_cuoi") or "",
				"qua_han": 0 if x["qua_han"] == 9999 else x["qua_han"],
				"chua_dem_bao_gio": 1 if x["qua_han"] == 9999 else 0,
			}
			for x in chon
		],
	}


@frappe.whitelist()
def tao_phieu_hom_nay(kho=None, gioi_han=None):
	"""Tao san mot Phieu Kiem Ke chua danh sach may chia cho hom nay.

	Nhan vien khong phai tu chon mon: mo app, bam mot nut la co phieu voi
	dung nhung ma den han, di dem roi dien so.
	"""
	_duoc_dem()
	return _tao_phieu_lich(kho, gioi_han)


def _tao_phieu_lich(kho, gioi_han=None, may_chia=False):
	"""`may_chia`: chi nut Dem hom nay truyen. Dau ghi thang vao CSDL sau insert,
	cung giao dich, vi hook `giu_dau_may_chia` xoa dau tren moi duong luu khac."""
	lich = lich_hom_nay(kho, gioi_han)
	if not lich["dong"]:
		return {"ok": 0, "ly_do": "Hôm nay kho này không có mã nào đến hạn đếm."}

	doc = frappe.new_doc("Phieu Kiem Ke")
	doc.ngay_kiem = lich["ngay"]
	doc.kho = kho
	doc.pham_vi = "Tất cả"
	doc.trang_thai = "Đang kiểm"
	doc.nguoi_kiem = frappe.session.user
	doc.ghi_chu = GHI_CHU_LICH % lich["ngay"]
	for d in lich["dong"]:
		doc.append(
			"items",
			{
				"item_code": d["ma_hang"],
				"item_name": d["ten"],
				"item_group": d["nhom"],
				"dvt": d["dvt"],
				"ton_he_thong": d["ton"],
				"da_dem": 0,
			},
		)
	doc.so_mon = len(doc.items)
	doc.flags.ignore_permissions = True
	doc.insert(ignore_permissions=True)
	if may_chia:
		doc.db_set("vgb_may_chia", 1, update_modified=False)
	frappe.db.commit()
	return {"ok": 1, "name": doc.name, "so_mon": doc.so_mon}


# ------------------------------------------- dem hom nay cua bep (v628)
#
# Anh Viet 02/11/2026: bep khong chiu kiem ke. Ra site: tu 01/09 Pastry dem 15
# mon, Baker gan nhu chua, Lab 1 mon. Lich xoay vong o tren co tu 02/08 nhung
# app chua goi lan nao; bep phai lap phieu ca kho (Pastry 205 mon) nen bo.
# Nay moi sang moi kho bep 10 mon may chia san, tin Zalo 07:30 bao ten mon,
# man Kiem ke co nut "Dem hom nay" mo dung phieu do. Khong chan thao tac nao.

MOI_NGAY_BEP = 10
TIEN_TO_KHO_BEP = ("Baker", "Pastry", "Kho Lab")
GHI_CHU_LICH = "Máy chia lịch xoay vòng ngày %s"
# 30/12/2026: phiếu tự mở khi có người xin thêm bao bì bánh mùa (nen_dat.py). Không khoá nhập xuất và chụp
# lại tồn lúc chốt như phiếu trên, nhưng qua duyệt mới ghi sổ.
GHI_CHU_BAO_BI = "Đếm bao bì trước khi đặt thêm, ngày %s"


def la_phieu_dem_hang_ngay(ghi_chu):
	"""THUAN: phieu may chia lich hang ngay (10 mon bep dem buoi sang).

	Codex #527: phieu nay KHONG khoa nhap xuat. Bep dem 10 mon trong luc van
	san xuat, dieu chuyen, nhan hang binh thuong; khoa thi lenh san xuat cua
	dung cac ma do bi chan tu luc bam "Dem hom nay" toi khi quan ly ghi so.
	Phieu kiem ke thuong (lap tay ca kho) van khoa nhu cu."""
	return str(ghi_chu or "").startswith((GHI_CHU_LICH.split("%s")[0], GHI_CHU_BAO_BI.split("%s")[0]))


def la_dem_bao_bi(ghi_chu):
	"""THUAN: phieu dem bao bi banh mua do may mo."""
	return str(ghi_chu or "").startswith(GHI_CHU_BAO_BI.split("%s")[0])


def tu_ghi_so_duoc(doc):
	"""THUAN: phieu nay chot xong la vao so luon, khong cho ai duyet.

	Anh Viet 26/12/2026: "mấy cái phiếu kiểm kê hàng ngày thì cứ kiểm là sẽ vào
	hệ thống luôn, không cần phải kế toán duyệt". Chi phieu may chia cho kho
	nguyen lieu cua bep; phieu lap tay (ca kho, ton dau ky) van qua duyet.

	Kho tong 307 vao cung duong nay (anh Viet 26/12/2026, 20:53).

	Quyen vao so dua tren dau `vgb_may_chia` do may chu giu, khong dua tren ghi
	chu: ghi chu ai co quyen sua phieu cung go duoc (Codex #1058)."""
	return bool(cint(doc.get("vgb_may_chia")) and la_phieu_dem_hang_ngay(doc.get("ghi_chu"))
		and la_kho_dem_ngay(doc.get("kho")))


# ------------------ cửa hàng tự đếm: lệch dưới 2 triệu thì vào sổ luôn (v1421)
#
# Anh Việt chọn 02/01/2027 trên thẻ hỏi phiếu cửa hàng D1, NVHTN tự đếm: "Lệch dưới 2 triệu thì vào sổ luôn".
# Danh sách riêng, không mượn danh sách kho phải bấm Đã nhận: kho thêm vào đó không được tự có đường ghi sổ.
KHO_CUA_HANG = ("Kho D1", "Kho NVHTN")
MUC_TU_VAO_SO = 2000000


class LechQuaMuc(frappe.ValidationError):
	"""Phiếu cửa hàng lệch từ MUC_TU_VAO_SO trở lên: chờ kế toán xem."""


def la_kho_cua_hang(kho):
	"""THUẦN."""
	from vagabond.tin_kho import ten_kho

	return ten_kho(kho) in KHO_CUA_HANG


def cua_hang_tu_dem(doc):
	"""Phiếu lập tay của kho cửa hàng, đếm đúng hôm nay, người đang bấm giữ kho đó (hoặc ghi sổ được)."""
	from vagabond import viec_can_lam

	return bool(la_kho_cua_hang(doc.get("kho")) and not la_phieu_dem_hang_ngay(doc.get("ghi_chu"))
		and str(doc.get("ngay_kiem") or "")[:10] == str(nowdate())[:10]
		and (duoc_duyet() or doc.get("kho") in viec_can_lam._kho_cua()))


def _so_dem(doc):
	return sorted((str(r.get("item_code")), flt(r.get("so_luong")), cint(r.get("da_dem"))) for r in doc.get("items") or [])


def giu_dau_cua_hang(doc, method=None):
	"""Dấu cho phép vào sổ luôn do máy chủ đặt đúng lúc chốt (Đang kiểm sang Chờ duyệt), không nhận từ màn gửi lên.
	Chốt rồi mà đổi kho, đổi ngày, đổi số hay mở lại thì mất dấu, phiếu chờ người ghi sổ."""
	cu, tt = doc.get_doc_before_save(), doc.get("trang_thai")
	giu = 0
	if cu and cu.get("trang_thai") == "Đang kiểm" and tt == "Chờ duyệt":
		giu = cua_hang_tu_dem(doc)
	elif cu and cint(cu.get("vgb_cua_hang_dem")) and tt in TRANG_THAI_DA_DEM and cu.get("trang_thai") in TRANG_THAI_DA_DEM:
		giu = cu.get("kho") == doc.get("kho") and str(cu.get("ngay_kiem")) == str(doc.get("ngay_kiem")) and _so_dem(cu) == _so_dem(doc)
	doc.vgb_cua_hang_dem = 1 if giu else 0


def la_cua_hang_vao_so(doc):
	"""THUẦN: phiếu cửa hàng đã chốt, còn dấu vào sổ luôn."""
	return bool(cint(doc.get("vgb_cua_hang_dem")) and la_kho_cua_hang(doc.get("kho")) and not la_phieu_dem_hang_ngay(doc.get("ghi_chu")))


def may_vao_so_duoc(doc):
	"""THUẦN, một nguồn: máy được ghi sổ phiếu này mà không chờ ai (Đếm hôm nay, hoặc cửa hàng tự đếm)."""
	return tu_ghi_so_duoc(doc) or la_cua_hang_vao_so(doc)


def tong_lech(so_kho):
	"""THUẦN: tổng tiền lệch của phiếu điều chỉnh, thiếu và thừa cộng vào nhau chứ không bù trừ. Cộng theo từng dòng phiếu
	trước, vì hàng theo lô có hai dòng sổ kho (ra hết rồi vào lại) cho một dòng đếm."""
	theo = {}
	for r in so_kho or []:
		theo[r.get("voucher_detail_no")] = theo.get(r.get("voucher_detail_no"), 0) + flt(r.get("stock_value_difference"))
	return sum(abs(x) for x in theo.values())


def _chan_qua_muc(sr):
	"""Đọc đúng số tiền vừa vào sổ kho, không ước lại. Từ mức trở lên thì ném lỗi để cả phiếu điều chỉnh lùi hết."""
	lech = tong_lech(frappe.get_all("Stock Ledger Entry", filters={"voucher_type": "Stock Reconciliation", "voucher_no": sr.name, "is_cancelled": 0},
		fields=["voucher_detail_no", "stock_value_difference"], limit_page_length=0))
	if lech >= MUC_TU_VAO_SO:
		raise LechQuaMuc("Phiếu lệch từ 2 triệu trở lên, chờ kế toán xem rồi ghi sổ.")


def giu_dau_may_chia(doc, method=None):
	"""Dau may chia chi `_tao_phieu_lich` dat. Phieu moi luon bat dau khong co
	dau; phieu cu giu dau dang nam trong CSDL. Doi kho, doi ngay, hay nguoi
	khong duoc dem kho do luu phieu thi mat dau, phieu qua duyet nhu lap tay."""
	cu = doc.get_doc_before_save()
	# Codex #1191: "Đã ghi sổ" chi `_ghi_so` dat, sau khi so kho da doi that. Luu thang trang thai nay
	# la mo khoa Ra ca ma khong co phieu dieu chinh, khong ai biet.
	if doc.get("trang_thai") == "Đã ghi sổ" and (not cu or cu.get("trang_thai") != "Đã ghi sổ") \
			and frappe.flags.get("vgb_kk_dang_ghi_so") != doc.get("name"):
		frappe.throw("Phiếu kiểm kê chỉ sang Đã ghi sổ khi bấm Chốt phiếu hoặc Ghi sổ vào phần mềm.")
	giu = cu and cint(cu.get("vgb_may_chia")) and cu.get("kho") == doc.get("kho") \
		and str(cu.get("ngay_kiem")) == str(doc.get("ngay_kiem")) and duoc_dem_kho(doc.get("kho"))
	doc.vgb_may_chia = 1 if giu else 0
	if giu:
		con = {r.get("item_code") for r in doc.get("items") or []}
		bo = [r.get("item_name") or r.get("item_code") for r in cu.get("items") or [] if r.get("item_code") not in con]
		if bo:
			frappe.throw("Phiếu Đếm hôm nay không bỏ bớt món: %s. Trong kho hết sạch thì nhập 0." % ", ".join(bo[:3]))
		# Vao trang thai da dem tu bat ky dau, ke ca khoi phuc phieu da huy (Codex #1143).
		if doc.get("trang_thai") in TRANG_THAI_DA_DEM and cu.get("trang_thai") not in TRANG_THAI_DA_DEM:
			phai_dem_du(doc)


def phai_dem_du(doc):
	"""Phieu Dem hom nay chot xong la duoc Ra ca, nen con mon chua nhap so thi khong chot."""
	chua = [r.get("item_name") or r.get("item_code") for r in doc.get("items") or [] if not cint(r.get("da_dem"))]
	if chua:
		frappe.throw("Còn %d món chưa nhập số: %s. Đếm đủ rồi chốt. Trong kho hết sạch thì nhập 0."
			% (len(chua), ", ".join(chua[:3]) + (" và %d món nữa" % (len(chua) - 3) if len(chua) > 3 else "")))


LECH_LA = 10


def so_dem_la(dong):
	"""THUAN: mon da dem gap 10 lan hoac chua bang 1/10 ton so, thuong la go
	nham kg voi gram. Chi de HOI LAI nguoi dem truoc khi vao so, khong chan.
	Dem bang 0 la bep het hang that, khong hoi."""
	ra = []
	for r in dong or []:
		sl, ton = flt(r.get("so_luong")), flt(r.get("ton_he_thong"))
		if not cint(r.get("da_dem")) or sl <= 0 or ton <= 0:
			continue
		if sl >= ton * LECH_LA or sl * LECH_LA <= ton:
			ra.append({"ten": r.get("item_name") or r.get("item_code") or "", "sl": sl, "dvt": r.get("dvt") or ""})
	return ra


def moc_dem(doc_or_luc):
	"""THUAN: (ngay, gio HH:MM:SS) cua moc chup ton so, None neu chua co.

	Codex #527 vong 4: phieu dem hang ngay KHONG khoa nhap xuat, nen ghi so
	phai dat dung moc nay. Lay gio luc quan ly bam ghi so thi phat sinh giua
	luc dem va luc duyet bi so dem ghi de (dem 10 kg, xuat 3 kg, duyet: tro
	lai 10 thay vi 7)."""
	import datetime as _dt

	luc = doc_or_luc.get("vgb_chup_luc") if hasattr(doc_or_luc, "get") else doc_or_luc
	if not luc:
		return None
	if isinstance(luc, _dt.datetime):
		t = luc
	else:
		chu = str(luc).strip().replace("T", " ")[:19]
		t = _dt.datetime.strptime(chu if len(chu) == 19 else chu[:16] + ":00", "%Y-%m-%d %H:%M:%S")
	return t.strftime("%Y-%m-%d"), t.strftime("%H:%M:%S")


def giu_gio_chot(doc):
	"""Phiếu lập tay: nhớ giờ người đếm chốt (Đang kiểm sang Chờ duyệt). Máy chủ giữ, không nhận giờ màn gửi lên.

	Phiếu chốt đúng ngày kiểm mà hôm sau quản lý mở ra sửa rồi chốt lại thì giữ giờ cũ: số đó vẫn là số đếm của ngày kiểm."""
	cu = doc.get_doc_before_save()
	truoc = cu.get("vgb_chot_luc") if cu else None
	doc.vgb_chot_luc = truoc
	if not cu or cu.get("trang_thai") != "Đang kiểm" or doc.get("trang_thai") not in ("Chờ duyệt", "Đã chốt"):
		return
	nay = str(frappe.utils.now())
	ngay = str(doc.get("ngay_kiem") or "")[:10]
	if truoc and str(truoc)[:10] == ngay and nay[:10] != ngay:
		return
	doc.vgb_chot_luc = nay


def moc_so_kho(doc):
	"""(ngày, giờ, kiểu) mà phiếu đếm phải vào sổ kho. None: phiếu của hôm nay, chưa có giờ chốt, lấy giờ lúc ghi sổ.

	01/01/2027: phiếu đếm cho ngày 31/12 bị ghi lúc 21:35 ngày 31/12, chỉ vì quản lý bấm Ghi sổ lúc 21:35 hôm sau. Các phiếu
	xuất cuối ngày 23:30 đã nằm trong số đếm lại bị trừ thêm lần nữa, tồn âm, sổ kho từ chối. Giờ bấm nút không nói gì về
	lúc đếm: đếm xong trong đúng ngày kiểm thì lấy giờ chốt, đếm hôm sau cho ngày trước thì là tồn cuối ngày kiểm."""
	if la_phieu_dem_hang_ngay(doc.get("ghi_chu")):
		moc = moc_dem(doc)
		return (moc[0], moc[1], "hang_ngay") if moc else None
	ngay = str(doc.get("ngay_kiem") or "")[:10]
	chot = str(doc.get("vgb_chot_luc") or "").replace("T", " ")
	if ngay and chot[:10] == ngay:
		return ngay, chot[11:26], "chot"
	if ngay and ngay < str(nowdate())[:10]:
		return ngay, "23:59:59", "cuoi_ngay"
	return None


def mon_am_sau_moc(dong, sau):
	"""THUẦN: đặt tồn bằng số đếm rồi chạy tiếp các chứng từ sau mốc, món nào xuống dưới 0. `sau` theo thứ tự thời gian."""
	theo = {}
	for s in sau:
		theo.setdefault(s["item_code"], []).append(s)
	ra = []
	for r in dong:
		ton = flt(r.get("so_luong"))
		thap, luc = 0.0, None
		for s in theo.get(r.get("item_code")) or []:
			if s["voucher_type"] == "Stock Reconciliation":
				# Lần kiểm kê sau đặt lại tồn, từ đó trở đi không còn phụ thuộc số đếm này.
				break
			ton += flt(s["actual_qty"])
			if ton < thap - 0.0005:
				thap, luc = ton, luc or s["posting_datetime"]
		if luc:
			ra.append({"ma": r.get("item_code"), "ten": r.get("item_name") or r.get("item_code"), "dem": flt(r.get("so_luong")), "thieu": -thap,
				"dvt": r.get("dvt") or "", "ngay": str(luc)[:10]})
	return ra


def cau_mon_am(am, ngay):
	"""THUẦN: câu báo cho người ghi sổ, kể đủ món một lượt."""
	from vagabond.tin_kho import so

	def nv(n):
		return "/".join(reversed(str(n)[:10].split("-")))
	ke = ["%s: đếm %s, từ %s bị thiếu %s %s" % (x["ten"], so(x["dem"]), nv(x["ngay"]), so(x["thieu"]), x["dvt"]) for x in am[:15]]
	if len(am) > 15:
		ke.append("và %d món nữa" % (len(am) - 15))
	return ("Chưa ghi sổ được: %d món bán, xuất sau lúc đếm nhiều hơn số đếm.<br>%s<br><br>"
		"Thường là thiếu phiếu nhập hoặc phiếu chuyển hàng về kho này sau ngày %s. Lập đủ phiếu đúng ngày giờ hàng về rồi ghi sổ lại. "
		"Đếm sai thì mở lại phiếu và sửa số đếm. Chưa lập kịp phiếu thì ghi sổ các món còn lại trước." % (len(am), "<br>".join(ke), nv(ngay)))


def _mon_am(dong, kho, luc):
	"""Các dòng đếm mà ghi vào sổ lúc `luc` thì chứng từ về sau kéo tồn xuống dưới 0."""
	sau = frappe.db.sql("""select item_code, posting_datetime, actual_qty, voucher_type from `tabStock Ledger Entry`
		where warehouse = %(kho)s and item_code in %(ma)s and is_cancelled = 0 and posting_datetime > %(moc)s
		order by posting_datetime, creation""", {"kho": kho, "ma": tuple(r.item_code for r in dong),
		"moc": luc}, as_dict=True)
	return mon_am_sau_moc(dong, sau)


def _bao_mon_am(doc, sr, loi):
	"""Sổ kho từ chối vì tồn âm về sau: lõi chỉ nói một món mỗi lần bấm. Gọi SAU khi đã lùi điểm lưu. Không tính ra được
	món nào thì thôi, câu của lõi đi lên như cũ."""
	am = _mon_am([r for r in doc.get("items") or [] if cint(r.da_dem)], doc.kho, "%s %s" % (sr.posting_date, sr.posting_time))
	if am:
		frappe.throw(cau_mon_am(am, sr.posting_date), type(loi))


def chup_lai_khi_chot(doc, method=None):
	"""Phieu dem hang ngay: luc bep chot (Dang kiem -> Cho duyet/Da chot) chup
	lai ton so va moc. Chenh lech va ghi so cung tinh tai moc do; phat sinh sau
	moc (truoc luc quan ly duyet) giu nguyen trong so. Phieu thuong da khoa ma
	tu luc tao nen giu anh chup cu."""
	if not la_phieu_dem_hang_ngay(doc.get("ghi_chu")):
		giu_gio_chot(doc)
		return
	if doc.get("trang_thai") not in ("Chờ duyệt", "Đã chốt"):
		return
	cu = doc.get_doc_before_save()
	if not cu or cu.get("trang_thai") != "Đang kiểm":
		return
	doc.vgb_chup_luc = frappe.utils.now()
	for r in doc.get("items") or []:
		r.ton_he_thong = flt(frappe.db.get_value(
			"Bin", {"item_code": r.item_code, "warehouse": doc.kho}, "actual_qty"))
		r.lech = flt(r.so_luong) - flt(r.ton_he_thong)


def la_kho_bep_dem(ten):
	"""THUAN: kho nguyen lieu cua bep (bo kho thanh pham, bo kho nhom)."""
	t = str(ten or "")
	return t.startswith(TIEN_TO_KHO_BEP) and "Thành phẩm" not in t


def la_kho_dem_ngay(ten):
	"""THUAN: kho co phieu Dem hom nay: kho nguyen lieu cua ba bep va Kho tong
	307 (anh Viet 26/12/2026)."""
	from vagabond.kho_san_xuat import KHO_GOC

	return la_kho_bep_dem(ten) or ten == KHO_GOC


def duoc_dem_kho(kho):
	"""Kho tong 307 chi bo phan Kho, nguoi duoc gan giu kho do, hoac nguoi ghi so
	duoc moi dem. Kho bep nhu cu. Man hinh hoi cung luat nay o `kkCanEditWh`."""
	from vagabond import viec_can_lam, zalo_rieng
	from vagabond.kho_san_xuat import KHO_GOC

	if kho != KHO_GOC or duoc_duyet():
		return True
	return zalo_rieng.ten_phong_ban(viec_can_lam._bo_phan()) == "Kho" or kho in viec_can_lam._kho_cua()


def _can_dem_kho(kho):
	if not duoc_dem_kho(kho):
		frappe.throw("Kho tổng 307 do bộ phận Kho đếm và chốt số.")


def kho_dem_ngay():
	ds = frappe.get_all("Warehouse", filters={"is_group": 0, "disabled": 0}, pluck="name", order_by="name asc")
	return [k for k in ds if la_kho_dem_ngay(k)]


def ten_noi_dem(kho):
	"""THUAN: ten tren the va tin sang: "Bếp Pastry", "Kho tổng 307"."""
	ten = str(kho or "").split(" - ")[0].strip()
	if not la_kho_bep_dem(kho):
		return ten
	return "Bếp " + (ten[4:] if ten.startswith("Kho ") else ten)


def kho_dem_cua_phong(phong_ban, ds_kho):
	"""THUAN: phong ban nay dem kho nao trong cac kho co phieu Dem hom nay.
	"Bếp Baker - TV" dem kho cua Bep Baker, "Sonneto Lab" dem Kho Lab, "Kho" dem Kho tong."""
	from vagabond.kho_san_xuat import KHO_GOC
	from vagabond.zalo_rieng import ten_phong_ban

	pb = ten_phong_ban(phong_ban)
	if not pb:
		return None
	for kho in ds_kho:
		ten = ten_noi_dem(kho)
		if pb == ("Kho" if kho == KHO_GOC else ten) or (la_kho_bep_dem(kho) and pb == "Sonneto " + ten[4:]):
			return kho
	return None


def viec_dem_cua_toi(bo_phan_hs, ds_ngay_ca):
	"""Viec "Đếm 10 món" cua nguoi dang dang nhap truoc khi Ra ca (anh Viet 28/12/2026: "đưa
	luôn vào việc phải làm nếu không làm thì không được check out"). Mot nguoi trong bo phan dem la
	ca bo phan xong. None la khong co viec nay: viec Dem hom nay dang tat, ca khong phai cua hom nay
	(phieu cua hom qua khong mo lai duoc), kho khong co mon den han, hay tai khoan khong co quyen dem
	(khong giu nguoi lai vi viec ho khong lam duoc)."""
	from vagabond import viec_can_lam, viec_tu_dong

	ngay = nowdate()
	if ngay not in [str(x)[:10] for x in ds_ngay_ca] or not VAI_DEM & set(frappe.get_roles()) or not viec_tu_dong.bat("dem_hom_nay"):
		return None
	ds = kho_dem_ngay()
	# Phong ban tren tai khoan truoc: nguoi lam o Lab co ho so nhan su ghi Bep Pastry.
	kho = kho_dem_cua_phong(viec_can_lam._bo_phan(), ds) or kho_dem_cua_phong(bo_phan_hs, ds)
	if not kho or not duoc_dem_kho(kho):
		return None
	p = _phieu_hom_nay(kho, ngay)
	if p:
		return {"kho": kho, "ten": ten_noi_dem(kho), "so_mon": cint(p.get("so_mon")), "da_dem": cint(p.get("da_dem")),
			"xong": 1 if p.get("trang_thai") in TRANG_THAI_DA_DEM else 0}
	so = len(lich_kho(kho, MOI_NGAY_BEP)["dong"])
	return {"kho": kho, "ten": ten_noi_dem(kho), "so_mon": so, "da_dem": 0, "xong": 0} if so else None


def _phieu_hom_nay(kho, ngay):
	"""Phieu may chia cua kho trong ngay, chua huy. Dem lai so mon da dem. Loc theo dau
	`vgb_may_chia` may chu dat: phieu lap tay chep dung ghi chu khong mo khoa Ra ca (Codex #1143)."""
	r = frappe.db.sql("""select p.name, p.trang_thai, p.so_mon,
			(select count(*) from `tabChi Tiet Kiem Ke` c where c.parent = p.name and c.parenttype = 'Phieu Kiem Ke'
				and c.da_dem = 1) da_dem
		from `tabPhieu Kiem Ke` p
		where p.kho = %s and p.ngay_kiem = %s and p.ghi_chu = %s and p.vgb_may_chia = 1 and p.trang_thai != 'Đã huỷ'
		order by p.creation asc limit 1""", (kho, ngay, GHI_CHU_LICH % ngay), as_dict=True)
	return r[0] if r else None


def the_dem_hom_nay(kho, phieu, so_den_han):
	"""THUAN: mot the tren man Kiem ke cho mot kho bep."""
	ten = ten_noi_dem(kho)
	if phieu:
		return {"kho": kho, "ten": ten, "phieu": phieu.get("name"), "trang_thai": phieu.get("trang_thai"),
			"so_mon": cint(phieu.get("so_mon")), "da_dem": cint(phieu.get("da_dem")), "so_den_han": cint(so_den_han)}
	return {"kho": kho, "ten": ten, "phieu": "", "trang_thai": "", "so_mon": min(MOI_NGAY_BEP, cint(so_den_han)),
		"da_dem": 0, "so_den_han": cint(so_den_han)}


@frappe.whitelist()
def ds_dem_hom_nay():
	"""Man Kiem ke: moi kho mot the "Dem hom nay"; Kho tong chi hien voi nguoi dem duoc."""
	_duoc_dem()
	ngay = nowdate()
	ra = []
	for kho in kho_dem_ngay():
		if not duoc_dem_kho(kho):
			continue
		p = _phieu_hom_nay(kho, ngay)
		den_han = 0
		if not p:
			try:
				den_han = lich_kho(kho, MOI_NGAY_BEP)["tong_den_han"]
			except Exception:
				frappe.log_error(frappe.get_traceback(), "kiem_ke: lich %s" % kho)
		ra.append(the_dem_hom_nay(kho, p, den_han))
	return {"ngay": ngay, "kho": ra}


@frappe.whitelist(methods=["POST"])
def mo_phieu_hom_nay(kho=None):
	"""Nut "Dem hom nay": da co phieu may chia trong ngay thi mo lai, chua thi tao.

	Khoa dong kho truoc khi doc, de hai nguoi bam cung luc khong ra hai phieu."""
	_duoc_dem()
	if not la_kho_dem_ngay(kho) or kho not in kho_dem_ngay():
		frappe.throw("Kho này không thuộc danh sách đếm hằng ngày.")
	_can_dem_kho(kho)
	# Codex #527 vòng 5: kho_dem_ngay() vừa đọc thường nên MariaDB REPEATABLE READ đã
	# chụp ảnh số liệu. Kết thúc giao dịch đọc (chưa ghi gì) rồi mới xin khoá, để
	# lần đọc phiếu sau khoá thấy phiếu người bấm trước vừa tạo và commit.
	frappe.db.commit()
	frappe.db.sql("select name from `tabWarehouse` where name = %s for update", (kho,))
	ngay = nowdate()
	p = _phieu_hom_nay(kho, ngay)
	if p:
		return {"ok": 1, "name": p["name"], "so_mon": cint(p.get("so_mon")), "co_san": 1}
	return _tao_phieu_lich(kho, MOI_NGAY_BEP, may_chia=True)


# ---------------------------------------------------- goi y tai khoan (v561)
#
# Anh Viet chot 03/10/2026 (bang duyet so tay, viec so 3): tai khoan chenh
# lech kiem ke DE CHO KE TOAN CHON, may chi goi y. Ke toan chon roi thi may
# nho, lan sau goi y luon, ke toan chi viec xac nhan. Truoc v561 may luon dien
# tai khoan mac dinh cua cong ty, man lai ghi "mac dinh 811" trong khi cong
# ty dang de 632 - ba nguon noi ba so.

KHOA_NHO_TK = "vgb_kiem_ke_tk_da_chon"


def goi_y_tk(nho, kho, dau_ky, mac_dinh, tam_dau_ky):
	"""THUAN. Tra (tai khoan, nguon) de goi y cho mot phieu.

	Thu tu: lan truoc ke toan chon cho DUNG kho nay; roi lan gan nhat chon o
	bat ky kho nao; cuoi cung moi toi mac dinh cua cong ty. Ton dau ky la
	luong rieng, chi nho rieng cho no, khong lan voi kiem ke dinh ky.
	"""
	nho = nho or {}
	if dau_ky:
		if nho.get("dau_ky"):
			return nho["dau_ky"], "lan_truoc"
		return (tam_dau_ky or mac_dinh or ""), "mac_dinh"
	if kho and nho.get("kho:" + kho):
		return nho["kho:" + kho], "lan_truoc_kho"
	if nho.get("chung"):
		return nho["chung"], "lan_truoc"
	return (mac_dinh or tam_dau_ky or ""), "mac_dinh"


def ghi_nho_tk(nho, kho, dau_ky, tk):
	"""THUAN. Tra ban nho moi sau khi ke toan ghi so voi tai khoan tk."""
	ra = dict(nho or {})
	if not tk:
		return ra
	if dau_ky:
		ra["dau_ky"] = tk
		return ra
	ra["chung"] = tk
	if kho:
		ra["kho:" + kho] = tk
	return ra


def _doc_nho():
	import json

	try:
		return json.loads(frappe.db.get_default(KHOA_NHO_TK) or "{}") or {}
	except Exception:
		return {}


@frappe.whitelist()
def tk_goi_y(kho=None, dau_ky=0):
	"""Man ghi so phieu kiem ke hoi tai khoan goi y."""
	_duoc_dem()
	return _tk_goi_y(kho, dau_ky)


def _tk_goi_y(kho, dau_ky=0):
	cong_ty = frappe.db.get_single_value("Global Defaults", "default_company")
	mac_dinh = frappe.db.get_value("Company", cong_ty, "stock_adjustment_account") or ""
	tam = frappe.db.get_value("Account", {"company": cong_ty, "account_type": "Temporary", "is_group": 0}, "name") or ""
	tk, nguon = goi_y_tk(_doc_nho(), kho, cint(dau_ky), mac_dinh, tam)
	if tk and not frappe.db.exists("Account", {"name": tk, "is_group": 0, "disabled": 0}):
		tk, nguon = goi_y_tk({}, kho, cint(dau_ky), mac_dinh, tam)
	return {"tk": tk, "nguon": nguon}


@frappe.whitelist()
def nho_tk(kho=None, tk=None, dau_ky=0):
	"""Ghi so xong thi nho tai khoan ke toan vua chon."""
	import json

	if not duoc_duyet():
		frappe.throw("Chỉ quản lý kho hoặc kế toán mới ghi sổ phiếu kiểm kê.")
	if not tk or not frappe.db.exists("Account", {"name": tk, "is_group": 0}):
		frappe.throw("Tài khoản %s không có trong hệ thống tài khoản." % (tk or ""))
	moi = ghi_nho_tk(_doc_nho(), kho, cint(dau_ky), tk)
	from vagabond import ghi_moc

	ghi_moc.ghi(KHOA_NHO_TK, json.dumps(moi, ensure_ascii=False), ghi_moc.MAC_DINH)
	return {"ok": 1}


@frappe.whitelist()
def phieu_cho_duyet():
	"""Danh sach phieu dang cho quan ly duyet."""
	_duoc_dem()
	return frappe.get_all(
		"Phieu Kiem Ke",
		filters={"trang_thai": "Chờ duyệt"},
		fields=["name", "ngay_kiem", "kho", "nguoi_kiem", "so_mon"],
		order_by="ngay_kiem desc, name desc",
		limit_page_length=100,
	)


# ================================================================ SAP: ba
# nut kiem ke anh Viet duyet 03/09/2026. Phep thuan nam o `kho_sap.py`,
# duoi day chi la phan cham Frappe.

# O them tren phieu va tren dong. Doc dau `kho_sap.py` de biet vi sao.
TRUONG_MOI = {
	"Phieu Kiem Ke": [
		{
			"fieldname": "vgb_chup_luc",
			"label": "Chụp tồn sổ lúc",
			"fieldtype": "Datetime",
			"read_only": 1,
			"description": (
				"Thời điểm máy chụp tồn sổ của các mã trong phiếu. Chênh lệch "
				"đếm ra là chênh lệch so với thời điểm này."
			),
		},
		{
			"fieldname": "vgb_chot_luc",
			"insert_after": "vgb_chup_luc",
			"label": "Người đếm chốt lúc",
			"fieldtype": "Datetime",
			"read_only": 1,
			"no_copy": 1,
			"description": "Giờ người đếm chốt phiếu. Ghi sổ lấy giờ này, không lấy giờ bấm Ghi sổ.",
		},
		{
			"fieldname": "vgb_may_chia",
			"insert_after": "vgb_chup_luc",
			"label": "Phiếu máy chia Đếm hôm nay",
			"fieldtype": "Check",
			"read_only": 1,
			"no_copy": 1,
			"description": "Máy tự đặt khi bếp bấm Đếm hôm nay. Phiếu có dấu này chốt xong là vào sổ kho luôn.",
		},
		{
			"fieldname": "vgb_cua_hang_dem",
			"insert_after": "vgb_may_chia",
			"label": "Cửa hàng tự đếm",
			"fieldtype": "Check",
			"read_only": 1,
			"no_copy": 1,
			"description": "Máy tự đặt khi người giữ Kho D1, Kho NVHTN chốt phiếu. Lệch dưới 2 triệu thì vào sổ kho luôn.",
		},
	],
	# Site that da co san bon o huy mem nay (tao tay tu truoc), site moi cai thi chua: thieu o thi khong khoa duoc phieu nhap da bo.
	"Stock Reconciliation": [
		{"fieldname": "vgb_huy", "insert_after": "cost_center", "label": "Đã huỷ", "fieldtype": "Check", "read_only": 1, "no_copy": 1},
		{"fieldname": "vgb_huy_ly_do", "insert_after": "vgb_huy", "label": "Lý do huỷ", "fieldtype": "Small Text", "read_only": 1, "no_copy": 1},
		{"fieldname": "vgb_huy_luc", "insert_after": "vgb_huy_ly_do", "label": "Huỷ lúc", "fieldtype": "Datetime", "read_only": 1, "no_copy": 1},
		{"fieldname": "vgb_huy_boi", "insert_after": "vgb_huy_luc", "label": "Người huỷ", "fieldtype": "Data", "read_only": 1, "no_copy": 1},
	],
	"Chi Tiet Kiem Ke": [
		{
			"fieldname": "vgb_ly_do_lech",
			"label": "Lý do chênh lệch",
			"fieldtype": "Data",
			"description": "Mã lý do chuẩn, xem danh sách trong vagabond/kho_sap.py.",
		},
	],
}


def moc_khoa(p):
	"""Phiếu đã chốt thì số đếm vào sổ đúng mốc của nó: chứng từ SAU mốc không làm sai số đếm, chỉ chứng từ từ mốc trở về
	trước mới phải chặn. Trả mốc "YYYY-MM-DD HH:MM:SS", rỗng là chặn hết (đang đếm dở, hoặc chưa có mốc).

	01/01/2027: phiếu đếm bánh 31/12 chờ duyệt khoá 315 mã suốt ngày hôm sau, phiếu chuyển bánh về quầy không lập được, bill
	vẫn bán, tới lúc ghi sổ thì âm kho: phiếu đếm và phiếu chuyển chặn lẫn nhau."""
	moc = moc_so_kho(p) if p.get("trang_thai") != "Đang kiểm" else None
	return "%s %s" % moc[:2] if moc else ""


def sau_moc(ngay, gio, moc):
	"""THUẦN: chứng từ ghi sổ sau mốc đếm. Giờ từ CSDL có thể thiếu số 0 đầu ("9:22:17")."""
	g = str(gio or "")
	if g[1:2] == ":":
		g = "0" + g
	return bool(moc and ngay and g and "%s %s" % (str(ngay)[:10], g) > moc)


def _phieu_dang_khoa():
	"""Cac phieu kiem dang khoa ma, kem danh sach ma cua tung phieu."""
	from vagabond import kho_sap

	phieu = frappe.get_all(
		"Phieu Kiem Ke",
		filters={"trang_thai": ["in", list(kho_sap.TRANG_THAI_KHOA)]},
		fields=["name", "kho", "trang_thai", "ngay_kiem", "ghi_chu", "vgb_chot_luc"],
		limit_page_length=0,
	)
	# Codex #527: phieu dem hang ngay khong khoa ma (xem la_phieu_dem_hang_ngay).
	phieu = [p for p in phieu if not la_phieu_dem_hang_ngay(p.get("ghi_chu"))]
	if not phieu:
		return []
	hom_nay = getdate(nowdate())
	ten = [p["name"] for p in phieu]
	dong = frappe.get_all(
		"Chi Tiet Kiem Ke",
		filters={"parent": ["in", ten]},
		fields=["parent", "item_code"],
		limit_page_length=0,
	)
	ma_cua = {}
	for d in dong:
		ma_cua.setdefault(d["parent"], []).append(d["item_code"])
	return [
		{
			"phieu": p["name"],
			"kho": p["kho"],
			"trang_thai": p["trang_thai"],
			"moc": moc_khoa(p),
			"ma": ma_cua.get(p["name"]) or [],
			"con_hieu_luc": kho_sap.con_hieu_luc_khoa(
				getdate(p["ngay_kiem"]) if p.get("ngay_kiem") else None, hom_nay
			),
		}
		for p in phieu
	]


def _dong_chung_tu(doc):
	"""Cac dong cua mot chung tu kho, dua ve dang {ma, kho} de doi chieu."""
	ra = []
	for r in doc.get("items") or []:
		kho = []
		for t in ("warehouse", "s_warehouse", "t_warehouse", "source_warehouse"):
			v = r.get(t)
			if v:
				kho.append(v)
		if not kho and doc.get("set_warehouse"):
			kho.append(doc.get("set_warehouse"))
		ra.append({"ma": r.get("item_code"), "kho": kho})
	return ra


def chan_khi_dang_kiem(doc, method=None):
	"""Chan moi chung tu cham vao ma dang duoc kiem tai kho do.

	SAP dong bang so sach khi lap phieu kiem: dem xong ban them ba cai la
	con so chenh lech thanh so cua mot thoi diem khac, ma nguoi ghi so
	chenh lech thi khong con cach nao biet.

	Dat o `before_submit`: luu nhap thi cu cho luu, chi chan dung luc con so
	sap cham vao ton kho. Phieu kiem bo quen qua hai ngay thi het quyen
	khoa - xem `kho_sap.con_hieu_luc_khoa`.
	"""
	from vagabond import kho_sap

	try:
		mo = [p for p in _phieu_dang_khoa() if not sau_moc(doc.get("posting_date"), doc.get("posting_time"), p.get("moc"))]
		if not mo:
			return
		khoa = kho_sap.khoa_dang_kiem(mo)
		if not khoa:
			return
		vuong = kho_sap.dong_bi_khoa(_dong_chung_tu(doc), khoa)
	except Exception:
		# Hang rao nay KHONG duoc keo do ca he thong: hong thi ghi lai roi cho
		# chung tu di tiep, vi chan nham con te hon khong chan.
		frappe.log_error(frappe.get_traceback(), "kiem_ke: soat khoa dang kiem")
		return
	if not vuong:
		return
	ten = {}
	for v in vuong:
		ten[v["ma"]] = frappe.db.get_value("Item", v["ma"], "item_name") or v["ma"]
	frappe.throw(kho_sap.cau_bi_khoa(vuong, ten))


def _la_quan_ly():
	return bool(VAI_DUYET & set(frappe.get_roles()))


@frappe.whitelist()
def mo_phieu(name):
	"""Mo mot phieu kiem cho app, co CHE TON SO khi dang dem mu.

	Nguoi di dem chi thay so minh dem duoc; quan ly moi thay ca hai cot. Che
	o may chu chu khong chi giau tren man hinh: giau tren man thi mo Desk ra
	van thay, va thoi quen "dem cho khop" hinh thanh tu do.

	Tra ve DUNG khuon cua `frappe.client.get` (co doctype, modified, cac dong
	con nguyen ban ghi) de man hinh giu nguyen duong luu cu, chi khac o cho
	vai o so bi bo trong.
	"""
	from vagabond import kho_sap

	_duoc_dem()
	doc = frappe.get_doc("Phieu Kiem Ke", name)
	quan_ly = _la_quan_ly()
	# v1185: phieu Dem hom nay che voi MOI nguoi khi dang dem. Thu kho co vai Stock Manager,
	# tinh la quan ly, nen truoc day nguoi dem Kho tong thay san so may roi go theo.
	# Phieu da huy mo lai dem tiep duoc nen cung che (Codex #1191).
	hien = kho_sap.duoc_thay_ton_so(doc.trang_thai, quan_ly and not tu_ghi_so_duoc(doc) and not la_dem_bao_bi(doc.get("ghi_chu")))
	ra = doc.as_dict()
	ra["items"] = kho_sap.che_ton_so(ra.get("items") or [], hien)
	ra["dem_mu"] = 0 if hien else 1
	ra["duoc_duyet"] = 1 if quan_ly else 0
	ra["ly_do_lech"] = kho_sap.LY_DO_LECH
	ra["tu_ghi_so"] = 1 if tu_ghi_so_duoc(doc) else 0
	ra["cua_hang_dem"] = 1 if cua_hang_tu_dem(doc) else 0
	ra["dem_bao_bi"] = 1 if la_dem_bao_bi(doc.get("ghi_chu")) else 0
	# Codex #527 vòng 4: phiếu đếm hằng ngày ghi sổ đúng mốc bếp chốt; màn Ghi sổ
	# tra giá vốn theo cùng mốc (máy chủ vẫn tự đặt mốc lúc ghi sổ).
	moc = moc_so_kho(doc)
	ra["moc_ghi_so"] = list(moc[:2]) if moc else []
	ra["moc_kieu"] = moc[2] if moc else ""
	return ra


@frappe.whitelist()
def ghi_ly_do(name, dong, ly_do=None):
	"""Ghi ly do chenh lech cho MOT dong cua phieu kiem."""
	from vagabond import kho_sap

	_duoc_dem()
	ma = str(ly_do or "").strip()
	if ma and not kho_sap.ly_do_theo_ma(ma):
		frappe.throw("Lý do chênh lệch không nằm trong danh sách chuẩn.")
	cha = frappe.db.get_value("Chi Tiet Kiem Ke", dong, "parent")
	if cha != name:
		frappe.throw("Dòng này không thuộc phiếu đang mở.")
	frappe.db.set_value("Chi Tiet Kiem Ke", dong, "vgb_ly_do_lech", ma)
	frappe.db.commit()
	return {"ok": 1, "ly_do": ma}


def soat_truoc_khi_chot(doc, method=None):
	"""Ghi so chenh lech thi moi dong lech phai co ly do chuan.

	SAP bat khai ly do (reason for movement) khi ghi so chenh lech, vi cuoi
	thang bao cao lech theo ly do moi noi duoc nen sua quy trinh nao. Khong
	bat luc dem, chi bat luc chot: dang dem ma bat khai la vuong tay.
	"""
	from vagabond import kho_sap

	# CHI SOAT O BUOC CUA QUAN LY. Nguoi dem dang dem mu thi khong thay
	# chenh lech, bat ho khai ly do la bat khai cai ho khong nhin thay. Ho
	# chot phieu sang "Cho duyet" nhu cu; quan ly mo ra thay hai cot, khai ly
	# do roi moi ghi so duoc.
	if doc.trang_thai not in ("Đã chốt", "Đã ghi sổ"):
		return
	# v1085: phieu Dem hom nay vao so thang tu tay nguoi dem, ho dem mu nen
	# khong co gi de khai. May KHONG bia ly do: o ly do de trong.
	if getattr(getattr(doc, "flags", None), "tu_ghi_so", None):
		return
	cu = doc.get_doc_before_save()
	if cu and cu.trang_thai == doc.trang_thai:
		return
	dong = [
		{
			"ma": r.item_code,
			"ten": r.item_name or r.item_code,
			"lech": flt(r.so_luong) - flt(r.ton_he_thong),
			"ly_do": r.get("vgb_ly_do_lech") or "",
		}
		for r in (doc.get("items") or [])
		if cint(r.da_dem)
	]
	kq = kho_sap.soat_ly_do(dong)
	if kq["thieu"]:
		frappe.throw(
			"Những dòng sau lệch so với tồn sổ mà chưa chọn lý do:<br>%s<br><br>"
			"Chọn lý do rồi chốt lại. Cuối tháng đọc báo cáo lệch theo lý do là "
			"biết nên sửa chỗ nào trong quy trình." % "<br>".join(kq["thieu"][:12])
		)
	if kq["nguoc"]:
		frappe.throw(
			"Lý do chọn ngược chiều với chênh lệch:<br>%s<br><br>Thiếu hàng thì "
			"chọn lý do của bên thiếu, thừa hàng thì chọn lý do của bên thừa."
			% "<br>".join(kq["nguoc"][:12])
		)


def chup_ton_so(doc, method=None):
	"""Ghi lai thoi diem chup ton so cua phieu kiem, mot lan luc phieu sinh ra."""
	if doc.get("vgb_chup_luc"):
		return
	try:
		doc.db_set("vgb_chup_luc", frappe.utils.now(), update_modified=False)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "kiem_ke: chup ton so")


@frappe.whitelist()
def ly_do_ds():
	"""Danh sach ly do chenh lech chuan cho man hinh."""
	from vagabond import kho_sap

	_duoc_dem()
	return {"ly_do": kho_sap.LY_DO_LECH, "can_duyet": sorted(kho_sap.LY_DO_CAN_DUYET)}


@frappe.whitelist()
def phieu_dang_khoa():
	"""Cac phieu kiem dang khoa ma, cho man Cai dat va man kiem ke soi."""
	_duoc_dem()
	return _phieu_dang_khoa()


# #472: ô tồn bị che khi đếm mù không phải là số 0 để lưu ngược vào sổ.
def giu_anh_chup_ton(doc, method=None):
	"""Một nguồn ảnh chụp ở máy chủ cho cả app, Desk và import.

	Dòng cũ giữ ảnh chụp đã lưu; dòng mới đọc Bin tại lúc thêm vào phiếu.
	Không sửa hồi tố các phiếu cũ đã bị lưu 0. Ghi sổ đọc tồn thật bằng core.
	"""
	cu = doc.get_doc_before_save()
	bang = {r.name: r for r in (cu.get("items") or [])} if cu else {}
	for r in doc.get("items") or []:
		truoc = bang.get(r.name)
		if truoc and truoc.item_code == r.item_code and cu.kho == doc.kho:
			r.ton_he_thong = flt(truoc.ton_he_thong)
		else:
			r.ton_he_thong = flt(frappe.db.get_value(
				"Bin", {"item_code": r.item_code, "warehouse": doc.kho}, "actual_qty"))
		r.lech = flt(r.so_luong) - flt(r.ton_he_thong)


@frappe.whitelist()
def ghi_so(name, phieu):
	"""Ghi sổ + đóng phiếu trong MỘT giao dịch, retry không sinh PKK thứ hai.

	ERPNext de591661, stock_reconciliation.py: remove_items_with_no_change
	đọc get_stock_balance_for tại posting_date/time rồi mới bỏ dòng không đổi;
	không còn dòng thì ném EmptyStockReconciliationItemsError. Chỉ bắt đúng
	lỗi đó ở insert, không bắt lỗi submit thành thành công.
	"""
	if not duoc_duyet():
		frappe.throw("Chỉ quản lý kho mới ghi sổ phiếu kiểm kê.")
	return _ghi_so(name, phieu)


def _ghi_so(name, phieu, tu_dong=False):
	"""Thân ghi sổ. `tu_dong`: phiếu Đếm hôm nay, người đếm không có quyền kho
	nên máy ghi thay; người gọi phải tự kiểm vai trước."""
	from erpnext.stock.doctype.stock_reconciliation.stock_reconciliation import (
		EmptyStockReconciliationItemsError,
	)

	# Đọc bản mới nhất ngay trong phép khoá, không SELECT thường trên snapshot
	# REPEATABLE READ sau khi đã đợi phiên khác ghi sổ xong.
	doc = frappe.get_doc("Phieu Kiem Ke", name, for_update=True)
	if tu_dong:
		if not may_vao_so_duoc(doc):
			frappe.throw("Phiếu này phải qua quản lý ghi sổ.")
		doc.flags.tu_ghi_so = True
		doc.flags.ignore_permissions = True
	else:
		doc.check_permission("write")
	if doc.trang_thai == "Đã ghi sổ":
		return {"name": doc.stock_reconciliation, "khong_doi": not bool(doc.stock_reconciliation)}
	if doc.trang_thai not in ("Chờ duyệt", "Đã chốt"):
		frappe.throw("Chốt phiếu đếm trước rồi mở lại màn ghi sổ.")
	frappe.db.savepoint("kiem_ke_ghi_so")
	tin_dau, sr = len(frappe.message_log), None
	try:
		vao = frappe.parse_json(phieu)
		dong = [r for r in doc.get("items") or [] if cint(r.da_dem)]
		if not dong:
			frappe.throw("Phiếu chưa có món đã đếm. Mở lại phiếu và nhập số đếm trước.")
		# Chỉ nhận giá/tài khoản do quản lý xác nhận. Kho, mã và số đếm lấy từ DB;
		# trình duyệt cũ bỏ dòng 0 cũng không làm mất dòng tại cửa ghi sổ này.
		gia = {r.get("item_code"): r for r in vao.get("items") or []}
		sr = frappe.new_doc("Stock Reconciliation")
		sr.company = frappe.db.get_value("Warehouse", doc.kho, "company")
		sr.purpose = vao.get("purpose")
		if sr.purpose not in ("Opening Stock", "Stock Reconciliation"):
			frappe.throw("Chọn điều chỉnh tồn hoặc tồn đầu kỳ rồi thử lại.")
		sr.posting_date = doc.ngay_kiem
		sr.posting_time = vao.get("posting_time")
		moc = moc_so_kho(doc)
		if moc:
			# Codex #527 vòng 4: ghi sổ đúng mốc đếm, không lấy giờ trình duyệt gửi lên.
			sr.posting_date, sr.posting_time = moc[:2]
		sr.set_posting_time = 1
		sr.set_warehouse = doc.kho
		sr.expense_account = vao.get("expense_account")
		if tu_dong:
			sr.vgb_tk_thua = vao.get("tk_thua")
		sr.cost_center = vao.get("cost_center")
		if vao.get("bo_mon_am") and not tu_dong:
			dong = _de_rieng_mon_am(doc, dong, "%s %s" % (sr.posting_date, sr.posting_time))
		for r in dong:
			g = gia.get(r.item_code) or {}
			sr.append("items", {
				"item_code": r.item_code, "warehouse": doc.kho,
				"qty": flt(r.so_luong), "valuation_rate": g.get("valuation_rate"),
				"cost_center": sr.cost_center,
				"batch_no": g.get("batch_no"),
				"use_serial_batch_fields": cint(g.get("use_serial_batch_fields")),
			})
		frappe.db.savepoint("kiem_ke_khong_doi")
		so_tin = len(frappe.message_log)
		try:
			_nop_dieu_chinh(sr, tu_dong)
		except EmptyStockReconciliationItemsError:
			frappe.db.rollback(save_point="kiem_ke_khong_doi")
			del frappe.message_log[so_tin:]
			ma = None
		else:
			ma = sr.name
			if tu_dong and la_cua_hang_vao_so(doc):
				_chan_qua_muc(sr)
		doc.trang_thai = "Đã ghi sổ"
		doc.stock_reconciliation = ma
		frappe.flags.vgb_kk_dang_ghi_so = name
		try:
			doc.save()
		finally:
			frappe.flags.vgb_kk_dang_ghi_so = None
		# v609: tin cho kho (dòng lệch) và kế toán (giá trị chênh lệch đã vào sổ).
		from vagabond import tin_kho
		tin_kho.bao_kiem_ke_da_ghi_so(doc, ma)
		tin_kho.bao_ke_toan_kiem_ke_lech(doc, ma)
		return {"name": ma, "khong_doi": not bool(ma)}
	except Exception as e:
		frappe.db.rollback(save_point="kiem_ke_ghi_so")
		if sr and "NegativeStockError" in [c.__name__ for c in type(e).__mro__]:
			cu = frappe.message_log[tin_dau:]
			del frappe.message_log[tin_dau:]
			_bao_mon_am(doc, sr, e)
			frappe.message_log.extend(cu)
		raise


def _de_rieng_mon_am(doc, dong, luc):
	"""Người ghi sổ chọn ghi các món còn lại trước. Máy chủ tự tính món nào âm, không nhận danh sách từ màn. Món để riêng trở
	về chưa đếm (tồn máy giữ nguyên, mọi nơi đọc lần đếm đều bỏ qua nó), số đã đếm ghi lại ở ghi chú của dòng."""
	from vagabond import chung_tu
	from vagabond.tin_kho import so

	am = {x["ma"]: x for x in _mon_am(dong, doc.kho, luc)}
	if not am:
		return dong
	con = [r for r in dong if r.item_code not in am]
	if not con:
		frappe.throw(cau_mon_am(list(am.values()), luc))
	for r in dong:
		if r.item_code in am:
			r.da_dem = 0
			r.ghi_chu = "Đếm %s, chưa vào sổ: thiếu phiếu nhập hoặc chuyển hàng" % so(am[r.item_code]["dem"])
	chung_tu._ghi_vet("Phieu Kiem Ke", doc.name, "Ghi sổ %d món, để riêng %d món chưa vào sổ: %s" % (
		len(con), len(am), ", ".join(x["ten"] for x in am.values())))
	return con


def _nop(sr):
	"""Trên 100 dòng lõi chỉ XẾP việc nộp chạy nền rồi trả về ngay: phiếu đếm thành "Đã ghi sổ" trong khi phiếu điều chỉnh còn
	nháp, việc nền hỏng thì không ai biết (01/01/2027, phiếu 113 dòng). Nộp tại chỗ để cùng xong hoặc cùng lùi."""
	if len(getattr(sr, "items", None) or []) > 100:
		sr._submit()
	else:
		sr.submit()


def _nop_dieu_chinh(sr, tu_dong):
	"""Người đếm không có quyền kho: lõi ERPNext tự hỏi quyền ở giữa lúc nộp, cờ
	ignore_permissions không qua được. Chỉ đúng bước này chạy quyền hệ thống,
	trả lại người gọi ngay, chủ phiếu vẫn là người đếm."""
	if not tu_dong:
		sr.insert()
		_nop(sr)
		return
	from vagabond import thu_tien

	with thu_tien.nang_quyen_lap_phieu() as goc:
		sr.insert()
		thu_tien._giu_chu(sr, goc)
		_nop(sr)


# ------------------------------------ dem hom nay: chot la vao so (v1085)
#
# Anh Viet 26/12/2026: phieu kiem ke hang ngay khong cho ke toan duyet nua.
# Duong ghi so DUNG CHUNG `_ghi_so` voi man Ghi so: cung moc bep chot, cung
# luat gia von (gia_von_kiem_ke). Tai khoan: hach_toan_kiem_ke. Chi
# khi may KHONG ghi duoc (mon chua co gia von, chua khai tai khoan, so kho bi
# khoa) phieu moi nam lai "Cho duyet" kem ly do cho ke toan xu.

SO_NGAY_THU_LAI = 2


def tra_phieu_chua_vao_so(chi_phieu=None):
	"""Phiếu đếm mang "Đã ghi sổ" mà phiếu điều chỉnh còn NHÁP thì chưa có gì vào sổ: trả về Chờ duyệt, bỏ liên kết, đánh dấu
	bỏ phiếu nháp để không ai nộp nhầm về sau. Không đụng phiếu điều chỉnh đã nộp hay đã huỷ. Chạy lại không đổi gì thêm.
	`chi_phieu`: ca bench chỉ đưa phiếu của mình."""
	from vagabond import chung_tu

	if not frappe.db.has_column("Stock Reconciliation", "vgb_huy"):
		return []  # không khoá được phiếu nháp cũ thì không gỡ liên kết, kẻo nộp cả nháp cũ lẫn phiếu mới
	ds = frappe.db.sql("""select p.name, s.name as sr from `tabPhieu Kiem Ke` p
		join `tabStock Reconciliation` s on s.name = p.stock_reconciliation
		where p.trang_thai = 'Đã ghi sổ' and s.docstatus = 0""" + (" and p.name in %(ten)s" if chi_phieu is not None else ""),
		{"ten": tuple(chi_phieu or [""])}, as_dict=True)
	for r in ds:
		frappe.db.set_value("Phieu Kiem Ke", r.name, {"trang_thai": "Chờ duyệt", "stock_reconciliation": None})
		frappe.db.set_value("Stock Reconciliation", r.sr, {"vgb_huy": 1, "vgb_huy_ly_do": "Chưa vào sổ, ghi sổ lại từ phiếu đếm %s" % r.name})
		chung_tu._ghi_vet("Phieu Kiem Ke", r.name, "Phiếu điều chỉnh %s chưa vào sổ kho, máy trả phiếu đếm về Chờ duyệt để ghi sổ lại." % r.sr)
	return [r.name for r in ds]


def _vao_tu_dong(kho):
	"""Phần quản lý vẫn chọn trên màn Ghi sổ, máy điền thay. Giá vốn để trống
	cho hook gia_von_kiem_ke.dien_gia tra theo đúng mốc."""
	from vagabond import hach_toan_kiem_ke

	cong_ty = frappe.db.get_value("Warehouse", kho, "company")
	# Anh Viet 29/12/2026: hang thieu vao 1381, hang thua vao 3381, khong theo tai khoan nguoi ta chon lan truoc.
	thieu, thua = hach_toan_kiem_ke.tai_khoan(cong_ty)
	return {
		"purpose": "Stock Reconciliation",
		"expense_account": thieu,
		"tk_thua": thua,
		"cost_center": frappe.db.get_value("Company", cong_ty, "cost_center"),
		"items": [],
	}


def _thu_ghi_so(name, kho):
	"""Ghi sổ phiếu ĐÃ CHỐT. Không ghi được thì phiếu giữ nguyên "Chờ duyệt",
	số đếm không mất, trả lý do."""
	from vagabond.loi_csdl import chet_giao_dich

	so_tin, qua_muc = len(frappe.message_log), False
	try:
		kq = _ghi_so(name, _vao_tu_dong(kho), tu_dong=True)
		frappe.db.commit()
		return {"ok": 1, "da_ghi": 1, "name": kq["name"], "khong_doi": kq["khong_doi"]}
	except LechQuaMuc as e:
		# Phiếu điều chỉnh đã nộp rồi mới lùi: lùi cả giao dịch để việc hẹn sau commit của nó không chạy.
		frappe.db.rollback()
		ly_do, qua_muc = str(e), True
	except frappe.ValidationError as e:
		ly_do = frappe.utils.strip_html(str(e))[:300]
	except Exception as e:
		# Phiếu đã chốt và commit từ trước nên lùi cả giao dịch không mất số đếm.
		frappe.db.rollback()
		if not chet_giao_dich(e):
			frappe.log_error(frappe.get_traceback(), "kiem_ke: tu ghi so %s" % name)
		ly_do = "Máy chưa ghi sổ được, sẽ tự thử lại."
	finally:
		# Lời nhắc cho kế toán (hàng sai kho, câu lỗi lõi) không bật lên máy bếp.
		del frappe.message_log[so_tin:]
	from vagabond import tin_kho

	if qua_muc:
		# Bỏ dấu: nhịp nền không thử lại, phiếu thành phiếu chờ người ghi sổ như trước.
		frappe.db.set_value("Phieu Kiem Ke", name, "vgb_cua_hang_dem", 0, update_modified=False)
	tin_kho.bao_dem_chua_vao_so(frappe.get_doc("Phieu Kiem Ke", name), ly_do)
	frappe.db.commit()
	return {"ok": 1, "da_ghi": 0, "ly_do": ly_do}


def cau_lech(doc):
	"""THUAN: cac dong lech cua phieu, lech theo ty le lon len truoc: "Khăn mẫu: máy 150, đếm 120, lệch -30 Cái"."""
	from vagabond.tin_kho import so

	ds = [(flt(r.get("ton_he_thong")), flt(r.get("so_luong")), r) for r in doc.get("items") or [] if cint(r.get("da_dem"))]
	ds = [x for x in ds if abs(x[1] - x[0]) > 0.0005]
	ds.sort(key=lambda x: -abs(x[1] - x[0]) / (abs(x[0]) or 1.0))
	return ["%s: máy %s, đếm %s, lệch %s %s" % (r.get("item_name") or r.get("item_code"), so(t), so(d), so(d - t), r.get("dvt") or "")
		for t, d, r in ds]


def bao_lech_khi_chot(doc, method=None):
	"""Hook on_update, v1185: phieu Dem hom nay vao so khong qua ai duyet, nen lech thi chuong app cua
	giam doc keu. Bam vao LUC CHOT (Dang kiem sang da dem), khong bam vao luc ghi so: may tu ghi, quan ly
	bam Ghi so hay luu thang deu qua day dung mot lan (Codex #1191). Gui sau commit, hong thi chi ghi loi."""
	cu = doc.get_doc_before_save()
	if not cu or cu.get("trang_thai") in TRANG_THAI_DA_DEM or doc.get("trang_thai") not in TRANG_THAI_DA_DEM or not tu_ghi_so_duoc(doc):
		return
	ds, ten, noi = cau_lech(doc), str(doc.get("name")), ten_noi_dem(doc.get("kho"))
	if ds:
		frappe.db.after_commit.add(lambda: _gui_lech(ten, noi, ds))


def _gui_lech(ten, noi, ds):
	try:
		from vagabond import thong_bao
		from vagabond.bao_cham_cong import _giam_doc

		than = "; ".join(ds[:3]) + ("; và %d món nữa" % (len(ds) - 3) if len(ds) > 3 else "")
		for u in sorted(_giam_doc()):
			thong_bao.gui(u, "Đếm lệch %d món" % len(ds), "%s. %s" % (noi, than), "/kiem-ke", "kk-lech-" + ten)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "kiem_ke: bao dem lech")


@frappe.whitelist(methods=["POST"])
def chot_dem_hang_ngay(name, da_xac_nhan=0):
	"""Nút Chốt phiếu của phiếu Đếm hôm nay: chốt rồi vào sổ kho luôn.

	Bấm lại (mạng chậm, hai máy) thì trả kết quả cũ, không sinh phiếu thứ hai."""
	_duoc_dem()
	doc = frappe.get_doc("Phieu Kiem Ke", name, for_update=True)
	doc.check_permission("write")
	if not tu_ghi_so_duoc(doc):
		frappe.throw("Phiếu này phải qua quản lý ghi sổ.")
	_can_dem_kho(doc.kho)
	if doc.trang_thai == "Đã ghi sổ":
		return {"ok": 1, "da_ghi": 1, "name": doc.stock_reconciliation, "khong_doi": not bool(doc.stock_reconciliation)}
	if doc.trang_thai == "Đang kiểm":
		if not any(cint(r.da_dem) for r in doc.get("items") or []):
			frappe.throw("Phiếu chưa có món nào được đếm. Nhập số rồi chốt lại.")
		phai_dem_du(doc)
		la = [] if cint(da_xac_nhan) else so_dem_la(doc.get("items"))
		if la:
			return {"ok": 0, "hoi": la}
		doc.trang_thai = "Chờ duyệt"
		doc.save()
		frappe.db.commit()
	elif doc.trang_thai not in ("Chờ duyệt", "Đã chốt"):
		frappe.throw("Phiếu này đã huỷ. Mở lại phiếu rồi chốt.")
	return _thu_ghi_so(doc.name, doc.kho)


@frappe.whitelist(methods=["POST"])
def vao_so_cua_hang(name):
	"""App gọi ngay sau khi người giữ Kho D1, Kho NVHTN chốt phiếu. Mất mạng giữa chừng thì nhịp nền ghi nốt.
	Bấm lại thì trả kết quả cũ, không sinh phiếu thứ hai."""
	_duoc_dem()
	doc = frappe.get_doc("Phieu Kiem Ke", name)
	doc.check_permission("write")
	if doc.trang_thai == "Đã ghi sổ":
		return {"ok": 1, "da_ghi": 1, "name": doc.stock_reconciliation, "khong_doi": not bool(doc.stock_reconciliation)}
	if doc.trang_thai not in ("Chờ duyệt", "Đã chốt") or not la_cua_hang_vao_so(doc):
		return {"ok": 1, "da_ghi": 0, "ly_do": ""}
	return _thu_ghi_so(doc.name, doc.kho)


def ghi_so_dem_con_lai():
	"""Nhịp nền: phiếu Đếm hôm nay đã chốt mà chưa vào sổ (app mở từ bản cũ, chốt
	trên Desk, lỗi tạm thời) thì ghi nốt. Chỉ phiếu trong SO_NGAY_THU_LAI ngày,
	không tự đụng phiếu cũ tồn từ trước."""
	tu = frappe.utils.add_days(nowdate(), 1 - SO_NGAY_THU_LAI)
	ds = frappe.get_all(
		"Phieu Kiem Ke",
		filters={"trang_thai": ["in", ["Chờ duyệt", "Đã chốt"]], "ngay_kiem": [">=", tu]},
		fields=["name", "kho", "ghi_chu", "vgb_may_chia", "vgb_cua_hang_dem"], order_by="vgb_chup_luc asc", limit_page_length=0,
	)
	return [_thu_ghi_so(p["name"], p["kho"]) for p in ds if may_vao_so_duoc(p)]
