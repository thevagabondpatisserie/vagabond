"""Duyet tung dong tren Phieu yeu cau mua hang (anh Viet duyet 15/08/2026).

v1035 (anh Viet chon "Gop lam mot" 24/12/2026): MAN Duyet yeu cau mua da bo, viec duyet va
tu choi nam trong Gom yeu cau mua (gom_mua.py). Tep nay con: luat soat so duyet, ba con so
nen, go duyet, va hai hang rao cua don mua. Phan duoi ke lai vi sao co cac luat do.

Bai toan cua Uyen
-----------------
Nhan vien cac bo phan dat trung mat hang: thu hai dat muoi chua ve, thu nam
lai dat tiep. Hoac dat du trong khi kho tong con day. Uyen muon tu choi
DUNG MOT DONG chu khong huy ca phieu.

Rang buoc anh Viet dat ra: tuyet doi khong sua de len so luong goc cua nhan
vien, va khong xoa vat ly dong nao.

Phuong an da chot (PA-3)
------------------------
Giu nguyen `qty`. Them `sl_duyet` va `ly_do_duyet` ben canh.

    nguoi_duyet_dong trong  chua ai duyet
    sl_duyet = 0            TU CHOI, bat buoc co ly do
    0 < sl_duyet < qty      duyet mot phan
    sl_duyet = qty          duyet du
    sl_duyet > qty          duyet THEM, tu 24/08/2026 (xem soat_so_duyet)

Luat "khong bao gio duyet qua so xin" da duoc noi long ngay 24/08/2026 theo
yeu cau cua anh Viet: mua chan thung thi so mua thuc te phai lon hon so xin.
Phan con giu nguyen la `qty` khong bao gio bi sua de len.

Su co 17/08/2026 va vi sao dau hieu "da duyet" nam o nguoi_duyet_dong
---------------------------------------------------------------------
Ban dau lay "sl_duyet de trong" lam dau hieu chua ai duyet. Sai: sl_duyet
la kieu Float, ma Float trong Frappe KHONG giu duoc gia tri trong, luon ve
0. Nen moi dong chua ai dung toi deu doc ra 0, tuc la "tu choi". Ket qua:
1.321 dong bi coi la da tu choi va khong ra duoc mot don mua nao trong hai
ngay 15 den 17/08.

Dau hieu dung la `nguoi_duyet_dong`, kieu Data, giu duoc chuoi rong that.
Ba cho phai dung chung mot dau hieu nay: chan_don_mua_trai_duyet, danh_sach
va chi_tiet. Dung bao gio quay lai kiem tra `sl_duyet is None`.

Luat da chot (PA A+, anh Viet 17/08/2026): mon nao chua co ten nguoi duyet
thi TUYET DOI khong keo len don mua duoc. De Uyen do mat thoi gian, co nut
"Duyet tat ca cac mon con lai" o cuoi man - xem ham duyet_het.

Hai phuong an bi loai: sua de len `qty` thi mat so goc va phai mo quyen sua
sau khi gui duyet ngay tren chinh o so luong; xoa dong thi vi pham QT-20.

Phan dang gia nhat cua man nay khong phai nut tu choi
----------------------------------------------------
Nut tu choi chi la hanh dong cuoi. Cai lam Uyen mat thoi gian la KHONG BIET
VI SAO NEN TU CHOI. Nen man nay in san ba con so tren tung dong:

    ton kho tong        hang dang nam trong kho
    dang cho ve         da dat don mua, nha cung cap chua giao
    dang cho duyet      cung mat hang dang nam o phieu khac chua xu ly

Ba con so do tinh bang BA cau hoi cho CA PHIEU, khong phai ba cau cho moi
dong - xem boi_canh_hang.
"""

import frappe

from vagabond.quyen_phan_he import QUYEN_THU_MUA

from frappe.utils import cint, flt

# Duyet yeu cau mua la quyet dinh MUA hay khong, va nhin thay ca gia. Do la
# viec cua Thu mua chu khong phai cua nguoi lap yeu cau - truoc 18/08/2026
# vai "Bo phan dat hang" nam trong day nen ai lap yeu cau cung tu duyet
# duoc yeu cau cua chinh minh.
QUYEN_DUYET = QUYEN_THU_MUA

# Sai so cho phep khi so sanh so luong co phan le (kg, lit).
EPS = 0.0001

LOAI = "Purchase"

# Trang thai cung ung san co tren dong, them mot gia tri cho dong bi tu choi.
TT_TU_CHOI = "Từ chối"

# Cac truong tu them, khai o day de after_migrate tu dung lai moi lan deploy.
# Tat ca deu allow_on_submit: phieu da gui duyet roi moi den luot thu mua
# duyet, neu khong cho sua sau khi gui thi khong lam gi duoc.
TRUONG_MOI = {
	"Material Request Item": [
		{
			"fieldname": "sec_duyet_mua",
			"label": "Thu mua duyệt dòng này",
			"fieldtype": "Section Break",
			"insert_after": "trang_thai_cung_ung",
			"collapsible": 0,
		},
		{
			"fieldname": "sl_duyet",
			"label": "Số lượng duyệt",
			"fieldtype": "Float",
			"insert_after": "sec_duyet_mua",
			"allow_on_submit": 1,
			"in_list_view": 0,
			"description": (
				"Để trống là chưa ai duyệt. Bằng 0 là từ chối dòng này. "
				"Không bao giờ được lớn hơn số lượng yêu cầu."
			),
		},
		{
			"fieldname": "ly_do_duyet",
			"label": "Lý do cắt hoặc từ chối",
			"fieldtype": "Small Text",
			"insert_after": "sl_duyet",
			"allow_on_submit": 1,
		},
		{
			"fieldname": "nguoi_duyet_dong",
			"label": "Người duyệt dòng",
			"fieldtype": "Data",
			"insert_after": "ly_do_duyet",
			"allow_on_submit": 1,
			"read_only": 1,
		},
		{
			"fieldname": "duyet_luc",
			"label": "Duyệt lúc",
			"fieldtype": "Datetime",
			"insert_after": "nguoi_duyet_dong",
			"allow_on_submit": 1,
			"read_only": 1,
		},
	]
}


def dam_bao_truong():
	"""Dung cac truong tu them, chay sau moi lan deploy.

	Khai bang ma nguon chu khong bam tay tren Desk: bam tay thi site thu va
	site that lech nhau, va khong ai doc lai duoc vi sao co truong do.
	"""
	from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

	create_custom_fields(TRUONG_MOI, update=True)
	_them_trang_thai_tu_choi()


def _them_trang_thai_tu_choi():
	"""Bo sung "Từ chối" vao o chon trang thai cung ung, giu nguyen cac gia
	tri cu. Khong ghi de ca danh sach: cac gia tri cu dang nam tren du lieu
	that, ghi de la hong het cac dong do."""
	for dt in ("Material Request Item", "Material Request"):
		ten = frappe.db.get_value(
			"Custom Field", {"dt": dt, "fieldname": "trang_thai_cung_ung"}, "name"
		)
		if not ten:
			continue
		cu = frappe.db.get_value("Custom Field", ten, "options") or ""
		if TT_TU_CHOI in [x.strip() for x in cu.split("\n")]:
			continue
		frappe.db.set_value("Custom Field", ten, "options", cu.rstrip("\n") + "\n" + TT_TU_CHOI)


def _kiem_quyen():
	if not QUYEN_DUYET & set(frappe.get_roles()):
		frappe.throw(
			"Duyệt yêu cầu mua hàng chỉ mở cho Thu mua, Kế toán và Giám đốc. "
			"Cần vào đây thì báo quản trị hệ thống cấp thêm chức vụ Thu mua trong màn "
			"Quản lý người dùng."
		)


def _ghi_vet(name, viec):
	try:
		frappe.get_doc(
			{
				"doctype": "Comment",
				"comment_type": "Info",
				"reference_doctype": "Material Request",
				"reference_name": name,
				"content": "%s - %s" % (viec, frappe.session.user),
			}
		).insert(ignore_permissions=True)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "duyet_ycmh: ghi vet %s" % name)


# ------------------------------------------------------ phep thuan soat so


# Nguoi duyet duoc phep duyet CAO HON so nhan vien xin, ke tu 24/08/2026.
# Anh Viet: *"Cho phep nguoi co quyen duyet duoc phep chinh sua so luong
# duyet CAO HON so luong yeu cau (vi du: Quan ly yeu cau 5, Uyen co quyen
# sua thanh 6 de mua cho chan thung/don vi dong goi)."*
#
# Truoc do luat chan cung, va cai ly cua no van dung mot nua: so goc cua
# nhan vien phai con nguyen de doi chieu. Cho nen van KHONG sua `qty`, chi
# cho `sl_duyet` vuot len tren. Hai so nam canh nhau, chenh lech bao nhieu
# nhin la thay.
#
# Doi lai phai co ba lop de con lan ra ai da nang so:
#   1. man hinh hoi xac nhan truoc khi gui (16-mua-hang.js)
#   2. dong ghi vet ghi ro "nang tu X len Y" (xem duyet_dong)
#   3. nhan rieng mau tim tren the dong, khong lan vao mau "Duyet du"
TU_CHOI = "tu_choi"
CAT_BOT = "cat_bot"
DUYET_DU = "duyet_du"
DUYET_THEM = "duyet_them"


def soat_so_duyet(sl, xin, da_dat, ly_do, ten):
	"""Soat mot dong duyet. THUAN: khong doc co so du lieu, khong cham Frappe.

	Tra ve (danh_sach_loi, loai). Loi rong nghia la duyet duoc.

	Tach ra khoi `duyet_dong` de con kiem thu duoc ma khong can site. Truoc
	24/08/2026 ca luong duyet nay KHONG co lay mot ca kiem nao, nen moi lan
	sua luat la mot lan doan mo.
	"""
	sl, xin, da_dat = flt(sl), flt(xin), flt(da_dat)
	ly_do = str(ly_do or "").strip()
	loi = []

	if sl < -EPS:
		loi.append("Số lượng duyệt không được âm (%s)." % ten)
	if sl <= EPS and not ly_do:
		loi.append(
			"%s: từ chối thì phải ghi lý do, để nhân viên đặt hàng biết vì "
			"sao mà lần sau không đặt lại." % ten
		)
	# Da len don mua roi thi khong cho cat xuong duoi so da dat: hang da
	# tren duong ve, cat so tren giay khong lam hang quay dau lai.
	if sl < da_dat - EPS:
		loi.append(
			"%s: đã lên đơn mua %s rồi nên không duyệt xuống %s được. Muốn "
			"dừng thì huỷ hoặc đóng đơn mua trước." % (ten, _so(da_dat), _so(sl))
		)

	if sl <= EPS:
		loai = TU_CHOI
	elif sl < xin - EPS:
		loai = CAT_BOT
	elif sl > xin + EPS:
		loai = DUYET_THEM
	else:
		loai = DUYET_DU
	return loi, loai



# --------------------------------------------------------- ba con so nen


def boi_canh_hang(ma_hang, bo_qua_phieu=None, kho=None, ve_dung_kho=0, cong_ty=None):
	"""Ba con so giup thu mua quyet dinh, quy ve DON VI KHO cua tung mat hang.

	Tra ve {ma_hang: {ton, ton_tat_ca, cho_ve, so_don_cho_ve, hen_gan_nhat,
	                  cho_duyet, so_phieu_cho_duyet}}

	`kho` la kho ma phieu yeu cau se nhan hang, thuong la "Kho tong 307 - TV".
	Truyen vao thi `ton` chi dem Bin cua dung kho do, con `ton_tat_ca` van la
	tong moi kho. Uyen can con so cua kho tong de quyet dinh, chu tong ca bep
	Pastry, Baker, Lab thi khong noi len dieu gi - hang o bep khong keo nguoc
	ve kho tong duoc.

	`ve_dung_kho`: `cho_ve` chi dem don mua giao ve dung `kho` (v1035, ton toi thieu
	cua Kho tong: hang mua thang cho bep khong lam Kho tong day len).

	Ba cau hoi cho CA PHIEU chu khong phai ba cau cho moi dong. Mot phieu
	hai muoi dong ma de moi dong tu di hoi la sau muoi cau hoi, man hinh
	treo va khong ai hieu vi sao cham.

	Con so tra ve nam o don vi kho cua mat hang. Doi sang don vi cua dong
	yeu cau la viec cua ham goi, vi he so quy doi nam tren chinh dong do.
	"""
	ds = sorted({str(x).strip() for x in (ma_hang or []) if str(x or "").strip()})
	if not ds:
		return {}
	ra = {
		m: {
			"ton": 0.0,
			"ton_tat_ca": 0.0,
			"cho_ve": 0.0,
			"so_don_cho_ve": 0,
			"hen_gan_nhat": "",
			"cho_duyet": 0.0,
			"so_phieu_cho_duyet": 0,
		}
		for m in ds
	}

	# 1. TON KHO. Bin giu san so luong theo don vi kho nen chi phai cong.
	#    Dem hai con so: rieng kho nhan hang (thuong la Kho tong 307) va tong
	#    moi kho. Man duyet in con so cua kho nhan hang, vi do moi la so Uyen
	#    dung de quyet dinh co mua nua hay khong.
	tham_doc = {"ds": ds, **({"cong_ty": cong_ty} if cong_ty is not None else {})}
	for r in frappe.db.sql(
		"""select item_code, sum(actual_qty) as sl
		from `tabBin` where item_code in %(ds)s""" + (" and warehouse in (select name from `tabWarehouse` where company = %(cong_ty)s)" if cong_ty is not None else "") + " group by item_code",
		tham_doc,
		as_dict=True,
	):
		ra[r["item_code"]]["ton_tat_ca"] = flt(r["sl"])

	kho = str(kho or "").strip()
	if kho:
		tham_doc = {"ds": ds, "kho": kho, **({"cong_ty": cong_ty} if cong_ty is not None else {})}
		for r in frappe.db.sql(
			"""select item_code, sum(actual_qty) as sl
			from `tabBin`
			where item_code in %(ds)s and warehouse = %(kho)s""" + (" and warehouse in (select name from `tabWarehouse` where company = %(cong_ty)s)" if cong_ty is not None else "") + """
			group by item_code""",
			tham_doc,
			as_dict=True,
		):
			ra[r["item_code"]]["ton"] = flt(r["sl"])
	else:
		for m in ds:
			ra[m]["ton"] = ra[m]["ton_tat_ca"]

	# 2. DANG CHO VE. Da dat don mua, nha cung cap chua giao het.
	#    Bo don da huy mem va don da dong: hai loai do khong con hang se ve.
	#    Nhan he so quy doi vi qty tren don nam o don vi mua (thung, hop),
	#    con ton kho o tren nam o don vi kho (kg, cai).
	tham_doc = {"ds": ds, "eps": EPS, "kho": kho, **({"cong_ty": cong_ty} if cong_ty is not None else {})}
	for r in frappe.db.sql(
		"""select poi.item_code,
			sum((poi.qty - poi.received_qty) * poi.conversion_factor) as sl,
			count(distinct poi.parent) as so_don,
			min(po.schedule_date) as hen
		from `tabPurchase Order Item` poi
		join `tabPurchase Order` po on po.name = poi.parent
		where poi.item_code in %(ds)s
			and poi.docstatus = 1
			and po.status not in ('Closed', 'Completed')
			and ifnull(po.vgb_huy, 0) = 0
			and poi.qty - poi.received_qty > %(eps)s"""
		+ (" and po.company = %(cong_ty)s" if cong_ty is not None else "")
		+ (" and coalesce(nullif(poi.warehouse, ''), %(kho)s) = %(kho)s" if ve_dung_kho and kho else "")
		+ """
		group by poi.item_code""",
		tham_doc,
		as_dict=True,
	):
		o = ra[r["item_code"]]
		o["cho_ve"] = flt(r["sl"])
		o["so_don_cho_ve"] = cint(r["so_don"])
		o["hen_gan_nhat"] = str(r["hen"] or "")

	# 3. DANG CHO DUYET O PHIEU KHAC. Chinh la cai bay anh Viet mo ta: thu
	#    hai dat muoi chua ve, thu nam lai dat tiep. Dem theo SO DA DUYET neu
	#    thu mua da duyet roi, chua duyet thi dem theo so yeu cau.
	dk_bo_qua = " and mri.parent != %(bo_qua)s" if bo_qua_phieu else ""
	tham_doc = {"ds": ds, "loai": LOAI, "eps": EPS, "bo_qua": bo_qua_phieu or "", **({"cong_ty": cong_ty} if cong_ty is not None else {})}
	for r in frappe.db.sql(
		"""select mri.item_code,
			sum((""" + SQL_SO_HIEU_LUC + """ - mri.ordered_qty)
				* mri.conversion_factor) as sl,
			count(distinct mri.parent) as so_phieu
		from `tabMaterial Request Item` mri
		join `tabMaterial Request` mr on mr.name = mri.parent
		where mri.item_code in %(ds)s
			and mri.docstatus = 1
			and mr.material_request_type = %(loai)s
			and mr.status not in ('Stopped', 'Cancelled')
			and """ + SQL_SO_HIEU_LUC + """ - mri.ordered_qty > %(eps)s"""
		+ dk_bo_qua
		+ (" and mr.company = %(cong_ty)s" if cong_ty is not None else "")
		+ """
		group by mri.item_code""",
		tham_doc,
		as_dict=True,
	):
		o = ra[r["item_code"]]
		o["cho_duyet"] = flt(r["sl"])
		o["so_phieu_cho_duyet"] = cint(r["so_phieu"])
	return ra


def _da_duyet(r):
	"""Dong nay da co nguoi duyet chua.

	Doc `nguoi_duyet_dong` chu KHONG doc `sl_duyet`: xem phan dau tep.
	Nhan duoc ca Document lan dict nen dung chung cho moi cho.
	"""
	lay = r.get if hasattr(r, "get") else (lambda k, d=None: r[k] if k in r else d)
	return bool(str(lay("nguoi_duyet_dong") or "").strip())


# Bieu thuc SQL dung chung cho hai cho phai dem "chua duyet" trong mot cau.
SQL_CHUA_DUYET = "ifnull(mri.nguoi_duyet_dong, '') = ''"
# So thuc su se duoc dat mua: chua duyet thi tam lay so nhan vien xin.
SQL_SO_HIEU_LUC = (
	"case when ifnull(mri.nguoi_duyet_dong, '') = '' "
	"then mri.qty else ifnull(mri.sl_duyet, 0) end"
)


def _so(v):
	v = flt(v)
	return str(int(v)) if abs(v - int(v)) < EPS else ("%.3f" % v).rstrip("0").rstrip(".")


def _ngay_vn(s):
	p = str(s or "").split("-")
	return "%s/%s/%s" % (p[2], p[1], p[0]) if len(p) == 3 else str(s or "")


# ---------------------------------------------------------------- ghi


@frappe.whitelist()
def bo_duyet(name, dong_ten, ly_do=None):
	"""Go quyet dinh duyet cua mot dong, tra ve trang thai chua ai duyet.

	Bam nham thi phai sua duoc. Khong xoa gi, chi dua o duyet ve trong va
	ghi vet lai viec go.
	"""
	_kiem_quyen()
	d = frappe.get_doc("Material Request", name)
	r = {x.name: x for x in d.items}.get(str(dong_ten or "").strip())
	if not r:
		frappe.throw("Không thấy dòng này trên phiếu %s." % name)
	if flt(r.ordered_qty) > EPS:
		frappe.throw(
			"%s đã lên đơn mua rồi nên không gỡ duyệt được."
			% (r.item_name or r.item_code)
		)
	cu = r.get("sl_duyet") if _da_duyet(r) else None
	# Dau hieu "chua duyet" nam o nguoi_duyet_dong. sl_duyet dat lai 0 chi
	# cho gon mat, mot minh no khong con y nghia gi.
	r.sl_duyet = 0
	r.ly_do_duyet = None
	r.nguoi_duyet_dong = None
	r.duyet_luc = None
	if r.get("trang_thai_cung_ung") == TT_TU_CHOI:
		r.trang_thai_cung_ung = "Chờ mua"
	d.flags.ignore_permissions = True
	d.save()
	_ghi_vet(
		name,
		"Gỡ duyệt %s (đang là %s). Lý do: %s"
		% (
			r.item_name or r.item_code,
			"chưa duyệt" if cu is None else _so(cu),
			(ly_do or "").strip() or "không ghi",
		),
	)
	frappe.db.commit()
	return {"ok": 1}


# ------------------------------------------------- hang rao cho ha nguon


def _ty_le_dvt(dong_don, dong_xin):
	"""1 đơn vị trên dòng đơn mua bằng bao nhiêu đơn vị của dòng xin. THUẦN.

	Cùng đơn vị, hay thiếu hệ số ở một bên, thì là 1 (so số với số như trước v991)."""
	if (dong_don.get("uom") or "") == (dong_xin.get("uom") or ""):
		return 1.0
	a, b = flt(dong_don.get("conversion_factor")), flt(dong_xin.get("conversion_factor"))
	return a / b if a > 0 and b > 0 else 1.0


def dong_bo_don_mua_theo_duyet(doc, method=None):
	"""Hook before_validate cua Don mua hang: don PHAI theo so thu mua duyet.

	VI SAO PHAI CO, ca that 27/08/2026
	--------------------------------------------------------------------
	Uyen duyet tren app: Cherry bep xin 20 duyet 18, Bot nep xin 3 tu choi,
	Dau hat nho xin 3 tu choi vi doi dau bap, Dau huong duong xin 3 duyet 5.
	Roi bam nut "Tach don theo NCC" ben man quan tri. Nut do KHONG nam trong
	ma nguon app - no la mot manh lenh nam trong co so du lieu, chi Desk co,
	va no dung so BEP XIN chu khong dung so THU MUA DUYET. Ket qua: 5 don
	tao duoc, 3 nha cung cap loi vi hang rao ben duoi chan lai.

	Vay nen luat khong the nam trong tung cai nut. No nam o day, tang duoi
	cung cua viec luu don mua, chay cho MOI duong: nut tren Desk, nut
	"Create > Purchase Order" cua ERPNext, va app. Cung nguyen tac anh Viet
	chot 26/08/2026 cho nut noi phieu nhap kho.

	LAM GI VA KHONG LAM GI
	  * Dong bi tu choi (duyet 0): BO khoi don.
	  * Dong dat NHIEU hon so duyet: ha ve dung so duyet.
	  * Dong dat IT hon so duyet: DE NGUYEN. Dat lam nhieu dot la chuyen
	    binh thuong, tu nang so len la tu bia ra don hang.
	  * Moi thay doi deu KE RA cho nguoi dang bam nhin thay, va ghi vao
	    chinh to don. Cat lang le thi nguoi dat hang khong hieu vi sao so bi
	    doi, dung dieu QT-24.
	  * Con thua so da duyet ma chua dat het thi NOI RO con bao nhieu, de
	    phan duyet them cua thu mua khong roi mat khong ai hay.

	Chua duyet thi khong dung o day, de `chan_don_mua_trai_duyet` o buoc
	validate bao dung cau "chua duyet" cua no.
	"""
	try:
		if cint(doc.get("docstatus")) != 0:
			return
		khoa = [
			r.material_request_item
			for r in (doc.get("items") or [])
			if r.get("material_request_item")
		]
		if not khoa:
			return
		duyet = {
			r["name"]: r
			for r in frappe.get_all(
				"Material Request Item",
				filters={"name": ["in", khoa]},
				fields=["name", "item_name", "item_code", "qty", "sl_duyet",
					"ly_do_duyet", "nguoi_duyet_dong", "uom", "conversion_factor"],
				limit_page_length=0,
			)
		}
		giu, vet = [], []
		# v991: một dòng xin có thể tách nhiều dòng đơn (hai hãng), mỗi dòng một quy
		# cách. Số đã duyệt là của CẢ dòng xin, nên trừ dần qua từng dòng đơn.
		con_duyet = {k: flt(m.get("sl_duyet")) for k, m in duyet.items()}
		da_dat = {}
		for r in doc.get("items") or []:
			m = duyet.get(r.get("material_request_item"))
			if not m or not _da_duyet(m):
				giu.append(r)
				continue
			ten = m.get("item_name") or m.get("item_code")
			ty = _ty_le_dvt(r, m)
			cho = flt(m["sl_duyet"])
			if cho <= EPS:
				vet.append(
					"Bỏ %s: thu mua từ chối%s"
					% (ten, (", %s" % m["ly_do_duyet"]) if m.get("ly_do_duyet") else "")
				)
				continue
			con = con_duyet[r.material_request_item]
			if con <= EPS:
				vet.append("Bỏ một dòng %s: các dòng trên đã đủ số thu mua duyệt %s" % (ten, _so(cho)))
				continue
			cho = con / ty
			if flt(r.qty) * ty > con + EPS:
				vet.append(
					"Hạ %s từ %s xuống %s theo số thu mua duyệt"
					% (ten, _so(r.qty), _so(cho))
				)
				r.qty = cho
			con_duyet[r.material_request_item] = con - flt(r.qty) * ty
			da_dat[r.material_request_item] = da_dat.get(r.material_request_item, 0) + flt(r.qty) * ty
			giu.append(r)
		for k, dat in da_dat.items():
			if con_duyet[k] > EPS:
				vet.append(
					"%s: thu mua duyệt %s, đơn này mới đặt %s, còn %s chưa đặt"
					% (duyet[k].get("item_name") or duyet[k].get("item_code"),
						_so(duyet[k]["sl_duyet"]), _so(dat), _so(con_duyet[k]))
				)
		if not vet:
			return
		if not giu:
			frappe.throw(
				"Không còn dòng nào để đặt: mọi món trên đơn đều đã bị thu mua từ "
				"chối.<br>%s" % "<br>".join(vet),
				title="Đơn mua rỗng sau khi soi phần đã duyệt",
			)
		if len(giu) != len(doc.get("items") or []):
			doc.set("items", [])
			for r in giu:
				doc.append("items", r)
		cau = "Đơn đã được chỉnh theo phần thu mua đã duyệt:\n- " + "\n- ".join(vet)
		doc.remarks = ((doc.get("remarks") or "").strip() + "\n" + cau).strip()
		frappe.msgprint(
			"Đơn đã được chỉnh theo phần thu mua đã duyệt trên phiếu yêu cầu:"
			"<br>%s" % "<br>".join(vet),
			title="Theo đúng số đã duyệt",
			indicator="orange",
		)
	except frappe.ValidationError:
		raise
	except Exception:
		frappe.log_error(frappe.get_traceback(), "duyet_ycmh: dong bo don mua")


def chan_don_mua_trai_duyet(doc, method=None):
	"""Chan don mua hang dat qua so thu mua da duyet.

	Vi sao phai co: app khong tao don mua tu phieu yeu cau, nhung ERPNext
	tren Desk co nut "Create > Purchase Order" va nut do doc `qty`, khong
	biet gi ve `sl_duyet`. Neu khong chan o day thi mot dong da tu choi van
	len duoc don mua, va ca man duyet thanh vo nghia.

	Chan chu khong tu cat: cat lang le thi nguoi dat hang khong hieu vi sao
	so bi doi (QT-24).
	"""
	khoa = [r.material_request_item for r in (doc.get("items") or []) if r.get("material_request_item")]
	if not khoa:
		return
	duyet = {
		r["name"]: r
		for r in frappe.get_all(
			"Material Request Item",
			filters={"name": ["in", khoa]},
			fields=[
				"name", "item_name", "item_code", "qty",
				"sl_duyet", "ly_do_duyet", "nguoi_duyet_dong", "uom", "conversion_factor",
			],
			limit_page_length=0,
		)
	}
	loi = []
	# v991: cộng mọi dòng đơn cùng một dòng xin, quy về đơn vị của dòng xin.
	tong, da_bao = {}, set()
	for r in doc.get("items") or []:
		m = duyet.get(r.get("material_request_item"))
		if m:
			tong[r.material_request_item] = tong.get(r.material_request_item, 0) + flt(r.qty) * _ty_le_dvt(r, m)
	for r in doc.get("items") or []:
		m = duyet.get(r.get("material_request_item"))
		if not m:
			continue
		ten = m.get("item_name") or m.get("item_code")
		# Luat A (anh Viet chot 17/08/2026): chua co ten nguoi duyet thi
		# khong len don duoc. Bao dung chu "chua duyet", dung bao "tu choi".
		if not _da_duyet(m):
			loi.append(
				"%s chưa được thu mua duyệt. Mở màn Gom yêu cầu mua, "
				"bấm Chốt đơn cho nhà cung cấp đó là có đơn mua." % ten
			)
			continue
		cho = flt(m["sl_duyet"])
		if cho <= EPS:
			loi.append(
				"%s đã bị thu mua từ chối%s"
				% (ten, (": %s" % m["ly_do_duyet"]) if m.get("ly_do_duyet") else "")
			)
		elif tong[r.material_request_item] > cho + EPS and r.material_request_item not in da_bao:
			da_bao.add(r.material_request_item)
			loi.append(
				"%s: thu mua chỉ duyệt %s nhưng đơn đang đặt %s"
				% (ten, _so(cho), _so(tong[r.material_request_item]))
			)
	if loi:
		frappe.throw(
			"Đơn mua không khớp với phần thu mua đã duyệt trên phiếu yêu cầu:"
			"<br>%s<br><br>Sửa lại số trên đơn cho khớp, hoặc gỡ món đó khỏi "
			"đơn này rồi xin lại." % "<br>".join(loi)
		)
