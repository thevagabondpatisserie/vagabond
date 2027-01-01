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


def chup_lai_khi_chot(doc, method=None):
	"""Phieu dem hang ngay: luc bep chot (Dang kiem -> Cho duyet/Da chot) chup
	lai ton so va moc. Chenh lech va ghi so cung tinh tai moc do; phat sinh sau
	moc (truoc luc quan ly duyet) giu nguyen trong so. Phieu thuong da khoa ma
	tu luc tao nen giu anh chup cu."""
	if not la_phieu_dem_hang_ngay(doc.get("ghi_chu")):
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
	if zalo_rieng.ten_phong_ban(viec_can_lam._bo_phan()) == "Kho" or kho in viec_can_lam._kho_cua():
		return True
	# v1332: ho so nhan su ghi Kho thi dem duoc, du tai khoan ghi bo phan khac. Khong thi vua khong dem duoc
	# vua khong bi giu Ra ca.
	return zalo_rieng.ten_phong_ban(_bo_phan_ho_so()) == "Kho"


def _bo_phan_ho_so():
	"""Bo phan HIEN TAI trong ho so nhan su cua nguoi dang dang nhap."""
	from vagabond import cham_cong
	return (cham_cong.toi() or {}).get("bo_phan") or ""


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


NGAY_GIU_CA_CU = "2027-01-02"   # ca truoc ngay nay khong bi doi dem bu (v1332)


def kho_dem_cua_nguoi(bo_phan_hs, bo_phan_tk, ds_kho):
	"""THUAN: kho nguoi nay phai dem. Theo HO SO nhan su: bo phan tren tai khoan tung doi theo phieu
	nguoi do lap, lam thu kho thanh nguoi bep va het viec dem (30/12/2026). Tai khoan chi quyet khi
	ho so chua ghi bo phan, hoac nguoi lam o Lab ma ho so ghi bep khac."""
	tk = kho_dem_cua_phong(bo_phan_tk, ds_kho)
	hs = kho_dem_cua_phong(bo_phan_hs, ds_kho)
	if not str(bo_phan_hs or "").strip():
		return tk
	if tk and hs and la_kho_bep_dem(hs) and tk == kho_dem_cua_phong("Bếp Lab", ds_kho):
		return tk
	return hs


def viec_dem_cua_toi(bo_phan_lich, ds_ngay_ca):
	"""Viec "Đếm 10 món" cua nguoi dang dang nhap truoc khi Ra ca (anh Viet 28/12/2026: "đưa
	luôn vào việc phải làm nếu không làm thì không được check out"). Mot nguoi trong bo phan dem la
	ca bo phan xong. None la khong co viec nay: viec Dem hom nay dang tat, kho khong co mon den han, hay
	tai khoan khong co quyen dem (khong giu nguoi lai vi viec ho khong lam duoc).

	v1332: ca cua ngay truoc (Ra ca sau nua dem, xin bo sung gio ra) ma ngay do kho chua dem xong thi dem
	phieu cua hom nay: phieu cu khong mo lai duoc, ma tha thi cho qua 0 gio la khoi dem."""
	from vagabond import viec_can_lam, viec_tu_dong

	ngay = nowdate()
	ca = max([str(x)[:10] for x in ds_ngay_ca if x and str(x)[:10] <= ngay] or [""])
	if (ca != ngay and ca < NGAY_GIU_CA_CU) or not VAI_DEM & set(frappe.get_roles()) or not viec_tu_dong.bat("dem_hom_nay"):
		return None
	ds = kho_dem_ngay()
	# Codex #1402: lich xep truoc khi chuyen bo phan con ghi bo phan cu, nen doc ho so hien tai truoc.
	kho = kho_dem_cua_nguoi(_bo_phan_ho_so() or bo_phan_lich, viec_can_lam._bo_phan(), ds)
	if not kho or not duoc_dem_kho(kho):
		return None
	if ca != ngay and (_phieu_hom_nay(kho, ca) or {}).get("trang_thai") in TRANG_THAI_DA_DEM:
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
			"fieldname": "vgb_may_chia",
			"insert_after": "vgb_chup_luc",
			"label": "Phiếu máy chia Đếm hôm nay",
			"fieldtype": "Check",
			"read_only": 1,
			"no_copy": 1,
			"description": "Máy tự đặt khi bếp bấm Đếm hôm nay. Phiếu có dấu này chốt xong là vào sổ kho luôn.",
		},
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


def _phieu_dang_khoa():
	"""Cac phieu kiem dang khoa ma, kem danh sach ma cua tung phieu."""
	from vagabond import kho_sap

	phieu = frappe.get_all(
		"Phieu Kiem Ke",
		filters={"trang_thai": ["in", list(kho_sap.TRANG_THAI_KHOA)]},
		fields=["name", "kho", "trang_thai", "ngay_kiem", "ghi_chu"],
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
		mo = _phieu_dang_khoa()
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
	ra["dem_bao_bi"] = 1 if la_dem_bao_bi(doc.get("ghi_chu")) else 0
	# Codex #527 vòng 4: phiếu đếm hằng ngày ghi sổ đúng mốc bếp chốt; màn Ghi sổ
	# tra giá vốn theo cùng mốc (máy chủ vẫn tự đặt mốc lúc ghi sổ).
	ra["moc_ghi_so"] = list(moc_dem(doc) or []) if la_phieu_dem_hang_ngay(doc.get("ghi_chu")) else []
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
		if not tu_ghi_so_duoc(doc):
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
		moc = moc_dem(doc) if la_phieu_dem_hang_ngay(doc.get("ghi_chu")) else None
		if moc:
			# Codex #527 vòng 4: phiếu đếm hằng ngày không khoá nhập xuất, ghi sổ
			# đúng mốc bếp chốt đếm, không lấy giờ trình duyệt gửi lên.
			sr.posting_date, sr.posting_time = moc
		sr.set_posting_time = 1
		sr.set_warehouse = doc.kho
		sr.expense_account = vao.get("expense_account")
		if tu_dong:
			sr.vgb_tk_thua = vao.get("tk_thua")
		sr.cost_center = vao.get("cost_center")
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
	except Exception:
		frappe.db.rollback(save_point="kiem_ke_ghi_so")
		raise


def _nop_dieu_chinh(sr, tu_dong):
	"""Người đếm không có quyền kho: lõi ERPNext tự hỏi quyền ở giữa lúc nộp, cờ
	ignore_permissions không qua được. Chỉ đúng bước này chạy quyền hệ thống,
	trả lại người gọi ngay, chủ phiếu vẫn là người đếm."""
	if not tu_dong:
		sr.insert()
		sr.submit()
		return
	from vagabond import thu_tien

	with thu_tien.nang_quyen_lap_phieu() as goc:
		sr.insert()
		thu_tien._giu_chu(sr, goc)
		sr.submit()


# ------------------------------------ dem hom nay: chot la vao so (v1085)
#
# Anh Viet 26/12/2026: phieu kiem ke hang ngay khong cho ke toan duyet nua.
# Duong ghi so DUNG CHUNG `_ghi_so` voi man Ghi so: cung moc bep chot, cung
# luat gia von (gia_von_kiem_ke). Tai khoan: hach_toan_kiem_ke. Chi
# khi may KHONG ghi duoc (mon chua co gia von, chua khai tai khoan, so kho bi
# khoa) phieu moi nam lai "Cho duyet" kem ly do cho ke toan xu.

SO_NGAY_THU_LAI = 2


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

	so_tin = len(frappe.message_log)
	try:
		kq = _ghi_so(name, _vao_tu_dong(kho), tu_dong=True)
		frappe.db.commit()
		return {"ok": 1, "da_ghi": 1, "name": kq["name"], "khong_doi": kq["khong_doi"]}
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


def ghi_so_dem_con_lai():
	"""Nhịp nền: phiếu Đếm hôm nay đã chốt mà chưa vào sổ (app mở từ bản cũ, chốt
	trên Desk, lỗi tạm thời) thì ghi nốt. Chỉ phiếu trong SO_NGAY_THU_LAI ngày,
	không tự đụng phiếu cũ tồn từ trước."""
	tu = frappe.utils.add_days(nowdate(), 1 - SO_NGAY_THU_LAI)
	ds = frappe.get_all(
		"Phieu Kiem Ke",
		filters={"trang_thai": ["in", ["Chờ duyệt", "Đã chốt"]], "ngay_kiem": [">=", tu]},
		fields=["name", "kho", "ghi_chu", "vgb_may_chia"], order_by="vgb_chup_luc asc", limit_page_length=0,
	)
	return [_thu_ghi_so(p["name"], p["kho"]) for p in ds if tu_ghi_so_duoc(p)]
