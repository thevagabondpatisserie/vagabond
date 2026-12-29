"""Xuat tra lai nha cung cap - anh Viet giao 02/09/2026.

Vi sao KHONG dung phieu xuat kho thuong
---------------------------------------
Tra hang cho nha cung cap nhin qua thi giong xuat kho: hang roi khoi kho.
Nhung nghiep vu that co HAI ve, va ve thu hai moi la ve quan trong:

  1. Hang ra khoi kho          -> ton giam
  2. Minh khong con no tien no -> cong no phai tra giam

Lap phieu xuat kho thuong thi chi lam duoc ve mot. Hang di roi ma no van
nguyen, va ke toan phai go mot but toan tay de nan lai. Chinh cho phai go
tay do la cho sinh sai.

Nen mo dun nay de xuong PHIEU NHAP MUA DANH DAU TRA LAI (Purchase Receipt
is_return = 1, return_against tro ve phieu nhap goc). ERPNext lo not phan
con lai: gia von hoan dung gia da nhap cua lo do, cong no giam dung so, va
phieu tra noi lai duoc voi phieu nhap goc de sau nay tra cuu.

Vi sao phai chon phieu nhap goc
-------------------------------
Khong phai de cho kho. Tra hang ma khong noi voi phieu nhap nao thi ERPNext
khong biet hoan gia nao: mot ma bot mua thang truoc 80 nghin mot ky, thang
nay 95 nghin, tra ve mot ky thi hoan bao nhieu. Neo vao phieu goc la cach
duy nhat de con so do dung.

Luat phan quyen
---------------
Tra hang lam giam cong no that, nen chi Thu mua, Kho va Ke toan lap duoc.
Ghi so NGAY, khong qua buoc duyet: khac xuat huy o cho hang khong mat di
ma quay ve nha cung cap, va ben do se doi chieu lai - do chinh la lop kiem
tra thu hai.

Quy tac nha
-----------
QT-19  So con tra duoc LUON tinh lai o may chu truoc khi ghi. Con so may
       khach gui len chi de hien.
QT-20  Khong xoa, khong sua chung tu goc. Phieu nhap goc khong bi dong vao
       mot chu.
QT-24  Cau bao loi phai noi nguoi dung lam gi tiep.
"""

import json

import frappe
from frappe.utils import add_days, cint, flt, nowdate

from vagabond import xuat_kho
from vagabond.chong_gui_hai import mot_lan

QUYEN_TRA = {
	"System Manager",
	"Stock Manager",
	"Stock User",
	"Purchase Manager",
	"Purchase User",
	"Accounts Manager",
}

# Ly do tra hang. De o day de sua mot cho la app doi theo, giong cach
# `xuat_kho.LY_DO_HUY` dang lam.
LY_DO = [
	"Hàng lỗi, hư hỏng",
	"Giao sai hàng, sai quy cách",
	"Cận hạn sử dụng",
	"Giao thừa so với đơn đặt",
	"Không đạt kiểm tra chất lượng",
	"Khác",
]

# Sai so cho phep khi so sanh so luong. Kg va lit deu co phan le nen so
# sanh bang dau bang tran la sai.
EPS = 0.0001

TRUONG_MOI = {
	"Purchase Receipt": [
		{
			"fieldname": "vgb_ly_do_tra",
			"label": "Lý do trả hàng",
			"fieldtype": "Data",
			"insert_after": "is_return",
			"description": (
				"Máy điền khi lập phiếu trả trên app. Cuối tháng lọc theo ô "
				"này là biết nhà cung cấp nào hay giao lỗi."
			),
		},
		{
			"fieldname": "vgb_anh_tra",
			"label": "Ảnh hàng trả lại",
			"fieldtype": "Attach Image",
			"insert_after": "vgb_ly_do_tra",
			"description": "Ảnh chụp hàng lỗi, để đối chiếu với nhà cung cấp.",
		},
	]
}


# ------------------------------------------------------------- phần thuần


def la_ly_do_hop_le(ly_do):
	"""Ham THUAN."""
	return (ly_do or "").strip() in set(LY_DO)


def con_tra_duoc(da_nhan, da_tra):
	"""Con tra duoc bao nhieu tren mot dong. Ham THUAN.

	`da_tra` la so DUONG (so da tra cong don). Ket qua khong bao gio am:
	tra qua so da nhan la vo nghia, va so am lot xuong duoi se thanh mot
	dong tra nguoc chieu ma khong ai ngo toi.
	"""
	con = flt(da_nhan) - flt(da_tra)
	return con if con > EPS else 0.0


def con_theo_dong(dong_goc, dong_tra):
	"""Còn trả được trên TỪNG dòng phiếu nhập, theo đơn vị của dòng đó. Ham THUAN.

	Một món có thể nằm hai dòng (hai đơn mua, hai kho, hai đơn vị), nên không gom theo mã.
	`dong_goc`: [{dong, ma, sl, he_so}]. `dong_tra`: [{goc, ma, sl_kho}] của các phiếu trả đã
	ghi sổ; ERPNext ghi số ÂM, đổi dấu ngay ở đây. So với nhau theo đơn vị kho. Phiếu trả cũ
	không ghi dòng gốc thì trừ lần lượt các dòng còn lại của đúng món.
	Trả về {dong: {"da_tra", "con"}}.
	"""
	con = {d["dong"]: flt(d["sl"]) * (flt(d.get("he_so")) or 1.0) for d in dong_goc or []}
	dau, troi = dict(con), []
	for r in dong_tra or []:
		sl = abs(flt(r.get("sl_kho")))
		if r.get("goc") in con:
			con[r["goc"]] -= sl
		else:
			troi.append((r.get("ma"), sl))
	for ma, sl in troi:
		for d in dong_goc or []:
			if d["ma"] != ma or sl <= EPS:
				continue
			lay = min(max(con[d["dong"]], 0.0), sl)
			con[d["dong"]] -= lay
			sl -= lay
	ra = {}
	for d in dong_goc or []:
		k, hs = d["dong"], flt(d.get("he_so")) or 1.0
		ra[k] = {"da_tra": (dau[k] - con[k]) / hs, "con": con_tra_duoc(dau[k] / hs, (dau[k] - con[k]) / hs)}
	return ra


def loc_dong_tra(dong, con, dong_goc):
	"""Lọc và kiểm các dòng người dùng gõ. Ham THUAN.

	Trả về ([{dong, sl}], [câu lỗi]). Dòng số 0 bỏ im lặng. Dòng vượt số còn trả được thì báo
	lỗi kèm tên mã và con số, không bỏ im lặng. Màn cũ chỉ gửi mã: món có đúng một dòng thì
	nhận, món nhiều dòng thì bắt chọn lại phiếu, không đoán dòng.
	"""
	if isinstance(dong, str):
		dong = json.loads(dong or "[]")
	ma_cua, theo_ma, gom, loi = {}, {}, {}, []
	for g in dong_goc or []:
		ma_cua[g["dong"]] = g["ma"]
		theo_ma.setdefault(g["ma"], []).append(g["dong"])
	for d in dong or []:
		ma = (d.get("ma") or d.get("item_code") or "").strip()
		sl = flt(d.get("sl") or d.get("qty"))
		if sl <= EPS:
			continue
		k = d.get("dong")
		if not k:
			cac = theo_ma.get(ma) or []
			if len(cac) > 1:
				loi.append("%s nằm trên %d dòng của phiếu nhập, chọn lại phiếu nhập gốc rồi nhập số trả cho từng dòng" % (ma, len(cac)))
				continue
			k = cac[0] if cac else None
		if k not in ma_cua:
			loi.append("%s không còn trên phiếu nhập gốc" % (ma or "Một món"))
			continue
		gom[k] = gom.get(k, 0.0) + sl
	sach = []
	for k, sl in gom.items():
		c = flt((con.get(k) or {}).get("con"))
		if sl > c + EPS:
			loi.append("%s trả %s nhưng chỉ còn %s trả được" % (ma_cua[k], _so(sl), _so(c)))
		else:
			sach.append({"dong": k, "sl": sl})
	return sach, loi


def _so(v):
	"""So luong in ra cho nguoi doc: bo duoi .0 thua. Ham THUAN."""
	v = flt(v)
	return str(int(v)) if abs(v - int(v)) < EPS else ("%.3f" % v).rstrip("0").rstrip(".")


def dien_giai(ly_do, ghi_chu, phieu_goc):
	"""Dong dien giai in tren phieu tra. Ham THUAN."""
	phan = ["Trả lại nhà cung cấp"]
	if (ly_do or "").strip():
		phan.append(ly_do.strip())
	if (phieu_goc or "").strip():
		phan.append("theo phiếu nhập %s" % phieu_goc.strip())
	dong = " - ".join(phan)
	if (ghi_chu or "").strip():
		dong += ". " + ghi_chu.strip()
	return dong


# ------------------------------------------------ phần chạm Frappe


def _kiem_quyen():
	if not QUYEN_TRA & set(frappe.get_roles()):
		frappe.throw(
			"Màn trả hàng nhà cung cấp chỉ mở cho kho, thu mua và kế toán. "
			"Cần vào đây thì báo quản lý cấp thêm quyền Kho hoặc Thu mua."
		)


@frappe.whitelist()
def khoi_dong():
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("XKTRA", _kiem_quyen)
	ct = xuat_kho._cong_ty_doc_them(QUYEN_TRA)
	return _doc_khoi_dong(cong_ty=ct)


def _doc_khoi_dong(cong_ty=None):
	"""Danh muc ly do va danh sach nha cung cap co phieu nhap gan day.

	Chi liet ke nha cung cap CO phieu nhap trong 90 ngay: danh sach day du
	hon 200 dong ma phan lon khong bao gio tra hang, do xuong o chon chi
	lam nguoi ta phai cuon.
	"""
	tu = add_days(nowdate(), -90)
	ds = frappe.get_all(
		"Purchase Receipt",
		filters={**({"company": cong_ty} if cong_ty is not None else {}), "docstatus": 1, "is_return": 0, "posting_date": [">=", tu]},
		fields=["supplier", "supplier_name"],
		limit_page_length=0,
	)
	gap = {}
	for d in ds:
		if d.supplier:
			gap[d.supplier] = d.supplier_name or d.supplier
	ra = {
		"ly_do": LY_DO,
		"ncc": [{"ma": k, "ten": v} for k, v in sorted(gap.items(), key=lambda x: x[1])],
		"toi": frappe.session.user,
	}

	if cong_ty is not None:
		xuat_kho._che_doc_kho(ra)
	return ra


@frappe.whitelist()
def phieu_cua_ncc(ncc=None, so_ngay=90):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("XKTRA", lambda: None)
	_kiem_quyen()
	return _doc_phieu_cua_ncc(ncc, so_ngay)


def _doc_phieu_cua_ncc(ncc=None, so_ngay=90, cong_ty=None):
	"""Cac phieu nhap da ghi so cua mot nha cung cap, moi nhat truoc."""
	if not ncc:
		frappe.throw("Chưa chọn nhà cung cấp.")
	so_ngay = max(1, min(cint(so_ngay) or 90, 365))
	tu = add_days(nowdate(), -so_ngay)
	ds = frappe.get_all(
		"Purchase Receipt",
		filters={**({"company": cong_ty} if cong_ty is not None else {}),
			"docstatus": 1,
			"is_return": 0,
			"supplier": ncc,
			"posting_date": [">=", tu],
		},
		fields=["name", "posting_date", "set_warehouse", "grand_total", "supplier_name"],
		order_by="posting_date desc, creation desc",
		limit_page_length=60,
	)
	for d in ds:
		d["so_dong"] = frappe.db.count("Purchase Receipt Item", {"parent": d.name})
	return xuat_kho._che_doc_kho(ds) if cong_ty is not None else ds


def _dong_goc(doc):
	return [{"dong": d.name, "ma": d.item_code, "sl": flt(d.qty), "he_so": flt(d.conversion_factor) or 1.0} for d in doc.items]


def _con_cua_phieu(doc):
	"""Còn trả được của từng dòng phiếu nhập."""
	tra = frappe.db.sql("""select i.purchase_receipt_item as goc, i.item_code as ma,
			ifnull(nullif(i.stock_qty, 0), i.qty * ifnull(nullif(i.conversion_factor, 0), 1)) as sl_kho
		from `tabPurchase Receipt Item` i join `tabPurchase Receipt` p on p.name = i.parent
		where p.return_against = %(p)s and p.docstatus = 1 and p.is_return = 1
		order by p.creation, i.idx""", {"p": doc.name}, as_dict=True)
	return con_theo_dong(_dong_goc(doc), tra)


def _hoa_don_cua(phieu_nhap):
	"""Hoá đơn mua đã ghi sổ của phiếu nhập. Có hoá đơn rồi thì phiếu trả chỉ giảm tồn kho; công nợ
	giảm khi ghi sổ hoá đơn điều chỉnh của nhà cung cấp ở màn Đối chiếu (doi_chieu_mua.ghi_so_dieu_chinh).
	Máy không tự soạn thêm một tờ giảm nợ, vì tờ của nhà cung cấp về sau sẽ giảm lần nữa."""
	return sorted(set(frappe.get_all("Purchase Invoice Item", filters={"purchase_receipt": phieu_nhap, "docstatus": 1,
		"parenttype": "Purchase Invoice"}, pluck="parent", limit_page_length=0))) if phieu_nhap else []


@frappe.whitelist()
def dong_cua_phieu(phieu=None):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("XKTRA", lambda: None)
	_kiem_quyen()
	return _doc_dong_cua_phieu(phieu)


def _doc_dong_cua_phieu(phieu=None, cong_ty=None):
	"""Cac dong cua mot phieu nhap kem so CON TRA DUOC.

	QT-19: so con lai tinh lai tai day, khong tin con so may khach gui len.
	"""
	if not phieu or not frappe.db.exists("Purchase Receipt", phieu):
		frappe.throw("Không tìm thấy phiếu nhập %s." % (phieu or "(trống)"))
	doc = frappe.get_doc("Purchase Receipt", phieu)
	if cint(doc.docstatus) != 1:
		frappe.throw("Phiếu nhập %s chưa ghi sổ nên chưa trả hàng theo nó được." % phieu)
	if cint(doc.get("is_return")):
		frappe.throw("Phiếu %s đã là phiếu trả hàng, không trả tiếp theo nó được." % phieu)
	so = _con_cua_phieu(doc)
	anh = xuat_kho.anh_theo_ma([d.item_code for d in doc.items])
	ra = []
	for d in doc.items:
		ra.append(
			{
				"dong": d.name,
				"ma": d.item_code,
				"ten": d.item_name,
				"dvt": d.uom,
				"kho": d.warehouse,
				"da_nhan": flt(d.qty),
				"da_tra": so[d.name]["da_tra"],
				"con": so[d.name]["con"],
				"don_gia": flt(d.rate),
				"anh": anh.get(d.item_code, ""),
			}
		)
	ra = {
		"phieu": doc.name,
		"ngay": str(doc.posting_date),
		"ncc": doc.supplier,
		"ten_ncc": doc.supplier_name or doc.supplier,
		"kho": doc.get("set_warehouse") or "",
		"hoa_don": _hoa_don_cua(doc.name),
		"dong": ra,
	}

	if cong_ty is not None:
		xuat_kho._che_doc_kho(ra)
		for d in ra["dong"]: d["anh"] = ""
	return ra


@frappe.whitelist()
@mot_lan("Purchase Receipt")
def luu(phieu=None, ly_do=None, ghi_chu=None, dong=None, anh=None):
	"""Lap phieu tra hang va GHI SO ngay.

	Ghi so ngay chu khong qua buoc duyet: hang khong mat di ma quay ve nha
	cung cap, va ben do doi chieu lai - do la lop kiem tra thu hai.
	"""
	_kiem_quyen()
	if not phieu:
		frappe.throw("Chưa chọn phiếu nhập gốc.")
	if not la_ly_do_hop_le(ly_do):
		frappe.throw("Chưa chọn lý do trả hàng.")
	# Tới đây chưa ghi gì. Chốt trước khi khoá để mọi câu đọc sau khoá thấy phiếu trả người khác vừa ghi hay
	# vừa huỷ, không dùng ảnh chụp cũ. Khoá theo `return_against` thì không được: ô đó không có chỉ mục.
	# Câu khoá phải là câu ĐẦU TIÊN sau khi chốt: get_doc(for_update=True) có thể đọc cấu trúc bảng trước khi
	# khoá, và chính câu đọc đó mở ảnh chụp cũ (cảnh hai kết nối thật ngày 29/12/2026).
	frappe.db.commit()
	frappe.db.sql("select name from `tabPurchase Receipt` where name = %s for update", (phieu,))
	goc = frappe.get_doc("Purchase Receipt", phieu)
	if cint(goc.docstatus) != 1 or cint(goc.get("is_return")):
		frappe.throw("Phiếu nhập gốc phải là phiếu đã ghi sổ và không phải phiếu trả.")

	dong_goc = {d.name: d for d in goc.items}
	sach, loi = loc_dong_tra(dong, _con_cua_phieu(goc), _dong_goc(goc))
	if loi:
		frappe.throw(
			"Số trả vượt quá số còn trả được: %s. Mở lại phiếu để lấy số mới nhất "
			"rồi nhập lại." % "; ".join(loi)
		)
	if not sach:
		frappe.throw("Phiếu chưa có dòng hàng nào có số lượng lớn hơn 0.")

	tra = frappe.new_doc("Purchase Receipt")
	tra.supplier = goc.supplier
	tra.company = goc.company
	tra.is_return = 1
	tra.return_against = goc.name
	tra.posting_date = nowdate()
	tra.set_posting_time = 0
	tra.vgb_ly_do_tra = (ly_do or "").strip()
	if anh:
		tra.vgb_anh_tra = anh
	tra.remarks = dien_giai(ly_do, ghi_chu, goc.name)
	for d in sach:
		g = dong_goc[d["dong"]]
		tra.append(
			"items",
			{
				"item_code": g.item_code,
				# ERPNext ghi dong tra bang SO AM. Quen dau tru o day thi
				# phieu tra lai lam TANG ton va TANG cong no.
				"qty": -abs(d["sl"]),
				"rate": flt(g.rate),
				"uom": g.uom,
				"stock_uom": g.stock_uom,
				"conversion_factor": flt(g.conversion_factor) or 1,
				"warehouse": g.warehouse,
				"purchase_receipt_item": g.name,
			},
		)
	tra.flags.ignore_permissions = True
	tra.insert(ignore_permissions=True)
	tra.submit()
	frappe.db.commit()
	return {"ok": 1, "name": tra.name, "trang_thai": "Đã ghi sổ", "phieu_goc": goc.name}


@frappe.whitelist()
def ds_phieu(gioi_han=40):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("XKTRA", _kiem_quyen)
	ct = xuat_kho._cong_ty_doc_them(QUYEN_TRA)
	return _doc_ds_phieu(gioi_han, cong_ty=ct)


def _doc_ds_phieu(gioi_han=40, cong_ty=None):
	"""Danh sach phieu tra hang gan day."""
	ds = frappe.get_all(
		"Purchase Receipt",
		filters={**({"company": cong_ty} if cong_ty is not None else {}), "is_return": 1, "docstatus": ["<", 2]},
		fields=[
			"name",
			"posting_date",
			"docstatus",
			"supplier",
			"supplier_name",
			"return_against",
			"grand_total",
			"owner",
			"remarks",
			"vgb_ly_do_tra",
		],
		order_by="creation desc",
		limit_page_length=int(gioi_han or 40),
	)
	ten = {}
	for u in {d.owner for d in ds}:
		ten[u] = frappe.db.get_value("User", u, "full_name") or u
	for d in ds:
		d["nguoi_tao"] = ten.get(d.owner, d.owner)
		d["trang_thai"] = "Chờ ghi sổ" if d.docstatus == 0 else "Đã ghi sổ"
		d["so_dong"] = frappe.db.count("Purchase Receipt Item", {"parent": d.name})
	return xuat_kho._che_doc_kho(ds) if cong_ty is not None else ds


@frappe.whitelist()
def chi_tiet(name=None):
	from vagabond.quyen_vao import kiem_doc_o
	cu = []
	def vai_cu():
		_kiem_quyen()
		cu.append(True)
	kiem_doc_o("XKTRA", vai_cu)
	ct = xuat_kho._cong_ty_doc_them(QUYEN_TRA)
	if not cu: xuat_kho._kiem_phieu_doc("Purchase Receipt", name, "tra", ct)
	return _doc_chi_tiet(name, cong_ty=ct)


def _doc_chi_tiet(name=None, cong_ty=None):
	"""Mot phieu tra hang kem cac dong."""
	doc = frappe.get_doc("Purchase Receipt", name)
	if not cint(doc.get("is_return")):
		frappe.throw("Phiếu %s không phải phiếu trả hàng." % name)
	anh = xuat_kho.anh_theo_ma([d.item_code for d in doc.items])
	ra = {
		"name": doc.name,
		"ngay": str(doc.posting_date),
		"docstatus": doc.docstatus,
		"trang_thai": "Chờ ghi sổ" if doc.docstatus == 0 else "Đã ghi sổ",
		"ncc": doc.supplier,
		"ten_ncc": doc.supplier_name or doc.supplier,
		"phieu_goc": doc.get("return_against") or "",
		"hoa_don": _hoa_don_cua(doc.get("return_against")),
		"ly_do": doc.get("vgb_ly_do_tra") or "",
		"anh": doc.get("vgb_anh_tra") or "",
		"ghi_chu": doc.remarks or "",
		"nguoi_tao": frappe.db.get_value("User", doc.owner, "full_name") or doc.owner,
		"tong_tien": abs(flt(doc.grand_total)),
		"dong": [
			{
				"ma": d.item_code,
				"ten": d.item_name,
				"dvt": d.uom,
				# Hien SO DUONG cho nguoi doc. Trong so ERPNext no la so am,
				# nhung mot dong "tra ve -3 cai" doc len nghe nhu tra nguoc.
				"sl": abs(flt(d.qty)),
				"tien": abs(flt(d.amount)),
				"kho": d.warehouse,
				"anh": anh.get(d.item_code, ""),
			}
			for d in doc.items
		],
	}

	if cong_ty is not None:
		xuat_kho._che_doc_kho(ra)
		ra["anh"] = xuat_kho._anh_doc_kho("Purchase Receipt", name, "vgb_anh_tra", "tra", cong_ty, "vagabond.tra_ncc.tai_anh") if ra.get("anh") else ""
	if cong_ty is not None: xuat_kho._anh_dong_doc_kho(ra, "vagabond.tra_ncc.tai_anh", name)
	return ra


@frappe.whitelist()
def tai_anh(name, ma=None):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("XKTRA", _kiem_quyen)
	return xuat_kho._tai_anh_doc_kho("Purchase Receipt", name, "vgb_anh_tra", "tra", xuat_kho._cong_ty_doc_them(QUYEN_TRA), ma=ma)
