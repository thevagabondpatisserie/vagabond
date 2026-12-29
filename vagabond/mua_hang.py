"""Don mua hang va cong no phai tra (anh Viet 12/08/2026).

Truoc day Uyen phai mo Desk moi theo doi duoc don mua hang: don nao da gui
cho nha cung cap, don nao hang ve roi ma chua co hoa don, don nao tre hen.
Man nay dua het len app, kem chip trang thai de nhin phat la biet.

Ai duoc vao: ke toan, thu mua va giam doc. KHONG mo cho ca tiem - gia mua
va cong no la thong tin nhay cam.

Nguyen tac dat ten trang thai: goi theo viec con phai lam, khong goi theo
ma ky thuat cua ERPNext. "Hang ve roi, chua co hoa don" de hieu hon
"To Bill".
"""

import frappe
from frappe.utils import add_days, cint, flt, getdate, nowdate

# khai = tang khung, cho khai bao man danh sach. Dat ten tat de khong lan
# voi vagabond/hop_dong.py, la mo dun hop dong mua ban chu khong lien quan.
from vagabond.khung import hop_dong as khai
from vagabond.quyen_phan_he import QUYEN_THU_MUA, chan_neu_khong_thu_mua
from vagabond.khung import tinh as _tinh
from vagabond import don_mua_cho as _cho
from vagabond import don_mua_hoa_don as _dmhd
from vagabond import thue_don_mua
from vagabond.bo_phan_nguoi import ten_ngan_bo_phan, ten_ngan_kho

from vagabond.bo_loc_luu import khop_loc

# Danh sach nay o vagabond/quyen_phan_he.py, dung chung voi duyet YCMH,
# danh muc nha cung cap va bang gia mua. Mot noi khai, khong co ban sao -
# truoc 18/08/2026 bon noi giu bon ban va deu lot vai "Bo phan dat hang".
QUYEN_MUA = QUYEN_THU_MUA


def _kiem_quyen():
	chan_neu_khong_thu_mua("xem đơn mua hàng và công nợ phải trả")


# Cac nhom trang thai cua don mua hang. Mot don chi thuoc DUNG MOT nhom -
# xep tu tren xuong, gap nhom nao dung truoc thi lay nhom do.
def _xep_po(d, bc=None):
	"""Xep mot don vao dung mot nhom. Ham THUAN: khong doc ngay he thong,
	khong goi frappe, hom nay lay tu boi canh dua vao.

	Tach thuan de bo kiem thu A6 chay duoc ma khong phai dung ca mot site.
	Luat xep giu nguyen tung dong nhu cu, chi doi cho lay ngay hom nay.
	"""
	# Huy mem xet truoc: don da bo ma van hien "Cho nhan hang" thi thu mua
	# ngoi doi mot chuyen hang khong bao gio ve.
	if _tinh.co(d.get("vgb_huy")):
		return "huy"
	if d.get("docstatus") == 2:
		return "huy"
	if d.get("docstatus") == 0:
		return "nhap"
	if d.get("status") in ("Closed", "Completed"):
		return "dong"
	nhan = _tinh.so(d.get("per_received"))
	# v1186: hoá đơn nối qua phiếu nhập cũng là đã có hoá đơn (don_mua_hoa_don.py).
	hd = _dmhd.phan_tram(d.get("per_billed"), ((bc or {}).get("hoa_don") or {}).get(d.get("name")))
	if nhan < 99.99:
		hom_nay = _tinh.ngay_chu((bc or {}).get("hom_nay"))
		# v930: một nguồn chữ "quá hẹn" (don_mua_cho): Thu mua hẹn lại ngày giao
		# thì đơn ra khỏi nhóm Trễ hẹn tới ngày đó.
		if _cho.la_qua_hen(d.get("schedule_date"), d.get(_cho.O_HEN_LAI), hom_nay):
			return "tre_hen"
		return "cho_nhan" if nhan <= 0.01 else "nhan_mot_phan"
	if hd < 99.99:
		return "cho_hoa_don"
	return "xong"



def _tre_ngay(hen, bc=None):
	"""So ngay tre so voi ngay hen. Ham THUAN, hom nay lay tu boi canh."""
	h = _tinh.ngay_chu(hen)
	n = _tinh.ngay_chu((bc or {}).get("hom_nay"))
	if not h or not n or h >= n:
		return 0
	import datetime
	a = datetime.date(*[int(x) for x in h.split("-")])
	b = datetime.date(*[int(x) for x in n.split("-")])
	return (b - a).days


def _nhom_po(d, hoa_don=None):
	"""Ban co ngay he thong, cho duong cu goi. Ket qua y het _xep_po."""
	return _xep_po(d, {"hom_nay": nowdate(), "hoa_don": hoa_don})


NHOM_PO = [
	{"k": "", "ten": "Tất cả", "ic": "📋"},
	{"k": "nhap", "ten": "Còn nháp", "ic": "📝"},
	{"k": "cho_nhan", "ten": "Chờ nhận hàng", "ic": "🚚"},
	{"k": "nhan_mot_phan", "ten": "Nhận một phần", "ic": "📦"},
	{"k": "tre_hen", "ten": "Trễ hẹn", "ic": "🔴"},
	{"k": "cho_hoa_don", "ten": "Chưa có hoá đơn", "ic": "🧾"},
	{"k": "xong", "ten": "Xong", "ic": "✅"},
	{"k": "dong", "ten": "Đã đóng", "ic": "🔒"},
	{"k": "huy", "ten": "Đã huỷ", "ic": "✖️"},
]


def kho_cua_don(cac_don):
	"""{mã đơn mua: [tên ngắn các kho nhận]}. Một nhà cung cấp hai kho là hai đơn cùng ngày, nhìn kho mới phân biệt được."""
	ra = {}
	for r in frappe.get_all("Purchase Order Item", filters={"parent": ["in", cac_don], "parenttype": "Purchase Order"},
			fields=["parent", "warehouse"], order_by="parent asc, idx asc", limit_page_length=0) if cac_don else []:
		k = ten_ngan_kho(r.warehouse)
		if k and k not in ra.setdefault(r.parent, []):
			ra[r.parent].append(k)
	return ra


@frappe.whitelist()
def ds_po(so_ngay=60, tu_khoa="", ncc=None, nhom=None):
	"""Danh sach don mua hang trong khoang ngay gan day.

	so_ngay = 0 nghia la lay het, dung khi ke toan tra don cu.
	"""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("PO", _kiem_quyen)
	cong_ty = _cong_ty_doc_them()
	if cong_ty is not None:
		return _doc_ds_po_them(so_ngay, tu_khoa, ncc, nhom, cong_ty)
	return _doc_ds_po(so_ngay, tu_khoa, ncc, nhom)


def _doc_ds_po(so_ngay=60, tu_khoa="", ncc=None, nhom=None):
	loc = {"docstatus": ["<", 3]}
	so_ngay = int(so_ngay or 0)
	if so_ngay:
		loc["transaction_date"] = [">=", add_days(nowdate(), -so_ngay)]
	if ncc:
		loc["supplier"] = ncc
	ds = frappe.get_all(
		"Purchase Order",
		filters=loc,
		fields=[
			"name", "supplier", "supplier_name", "transaction_date", "schedule_date",
			"grand_total", "total_qty", "status", "per_received", "per_billed",
			"docstatus", "owner", "vgb_huy", "vgb_huy_ly_do", "vgb_huy_boi",
		] + _o_gui_thu("Purchase Order") + _o_hen_lai() + _o_giao_du(),
		order_by="transaction_date desc, name desc",
		limit_page_length=0,
	)
	# Mot cau hoi cho ca tap, khong phai moi don mot cau.
	try:
		from vagabond import nhan_hang

		con_nhan = nhan_hang.con_lai_theo_don([d.name for d in ds])
	except Exception:
		frappe.log_error(frappe.get_traceback(), "mua_hang: doc so con phai nhan")
		con_nhan = {}

	from vagabond import ncc_tra_loi

	cho_ncc = ncc_tra_loi.don_cho_xu([d.name for d in ds])
	kho = kho_cua_don([d.name for d in ds])
	hoa_don = _dmhd.doc([d.name for d in ds])
	q = (tu_khoa or "").strip().lower()
	ra = []
	for d in ds:
		o = dict(d)
		o["kho"] = kho.get(d.name) or []
		o["ncc_cho"] = 1 if d.name in cho_ncc else 0
		o["nhom"] = _nhom_po(d, hoa_don)
		c = con_nhan.get(d.name) or {}
		dong_roi = o["nhom"] in ("huy", "dong")
		o["con_nhan"] = 0.0 if dong_roi else flt(c.get("sl_con"))
		o["so_mon_con"] = 0 if dong_roi else cint(c.get("so_mon_con"))
		o["ngay"] = str(d.transaction_date or "")
		o["hen"] = _cho.hen_hieu_luc(d.schedule_date, d.get(_cho.O_HEN_LAI))
		o["hen_lai"] = str(d.get(_cho.O_HEN_LAI) or "")
		# v1053: nháp máy soạn cho phần nhà cung cấp giao dư, chờ Thu mua duyệt.
		o["giao_du"] = 1 if (d.get("vgb_du_tu_phieu") or "").strip() else 0
		o["tre_ngay"] = 0
		if o["nhom"] == "tre_hen":
			o["tre_ngay"] = _cho.so_ngay_tre(d.schedule_date, d.get(_cho.O_HEN_LAI), nowdate())
		if q and q not in (
			(d.name or "") + " " + (d.supplier_name or "") + " " + (d.supplier or "")
		).lower():
			continue
		ra.append(o)

	dem = {}
	for o in ra:
		dem[o["nhom"]] = dem.get(o["nhom"], 0) + 1
	dem[""] = len(ra)
	# Dem va tong tinh tren TOAN BO tap khop dieu kien, cat danh sach sau -
	# khong bao gio tinh tren phan da cat.
	chon = (nhom or "").strip()
	loc_ra = [o for o in ra if khop_loc(chon, o["nhom"])]
	return {
		"don": loc_ra[:300],
		"tong_dong": len(loc_ra),
		"bi_cat": max(0, len(loc_ra) - 300),
		"dem": dem,
		"nhom": NHOM_PO,
		# Don da huy khong con la tien phai chi, khong duoc cong vao tong.
		"tong_tien": sum(
			flt(o["grand_total"]) for o in ra if not cint(o.get("vgb_huy"))
		),
	}


@frappe.whitelist()
def xem_po(name):
	"""Chi tiet mot don mua hang, kem cac phieu nhap kho va hoa don da noi
	vao don do - de biet hang ve toi dau, tien tra toi dau."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("PO", _kiem_quyen)
	cong_ty = _cong_ty_doc_them()
	if cong_ty is not None:
		return _doc_xem_po_them(name, cong_ty)
	return _doc_xem_po(name)


def _doc_xem_po(name):
	d = frappe.get_doc("Purchase Order", name)
	# Ba con so tren moi dong: dat, da nhan, con lai. Truoc day man nay chi
	# bay "sl" va "da_nhan", nguoi doc phai tu tru trong dau - ma dung cai
	# phep tru trong dau do la cho de ra nham lan nhap trung lo hang.
	mon = []
	for r in d.items:
		dat = flt(r.qty)
		nhan = flt(r.received_qty)
		con = dat - nhan
		mon.append(
			{
				"dong": r.name,
				"ma": r.item_code,
				"ten": r.item_name,
				"hang": r.get("vgb_hang_mua") or "",
				"dd": r.get("vgb_dac_diem") or "",
				"dan": r.get("vgb_dan_ncc") or "",
				"giao": ten_ngan_bo_phan(r.get("vgb_giao_cho") or ""),
				"kho": ten_ngan_kho(r.warehouse),
				"sl": dat,
				"da_nhan": nhan,
				"con_lai": con if con > 0.0001 else 0.0,
				"dvt": r.uom,
				"gia": flt(r.rate),
				"tien": flt(r.amount),
				"thue": r.get(thue_don_mua.O_DONG) or "",
			}
		)
	from vagabond import dat_san, hang_duoc_mua, ncc_tra_loi, nhan_du, sua_don_mua, ten_ho_so

	hang_duoc_mua.gan(mon)
	pnk = frappe.get_all(
		"Purchase Receipt Item",
		filters={"purchase_order": name, "docstatus": 1},
		fields=["parent"],
		limit_page_length=0,
	)
	hoa_don = _dmhd.doc([name])
	hd = hoa_don.get(name) or {}
	return {
		"name": d.name,
		"ncc": d.supplier,
		"ten_ncc": d.supplier_name,
		"ngay": str(d.transaction_date or ""),
		"hen": str(d.schedule_date or ""),
		"tong": flt(d.grand_total),
		# v1056: tiền hàng TRƯỚC thuế. Đơn giá đã gồm VAT thì total còn lẫn thuế, cộng dòng thuế nữa là hai lần.
		"tong_hang": flt(d.net_total),
		"thue": flt(d.total_taxes_and_charges),
		# v1056: dòng thuế luôn hiện, 0 đ cũng nói rõ là KCT, 0% hay chưa ai chọn.
		"thue_dong": dict(thue_don_mua.thue_hien(d), gom=int(d.get(thue_don_mua.O_GOM) or 0)),
		"ho_so": ten_ho_so.tep_cua("Purchase Order", d.name),
		"trang_thai": d.status,
		"docstatus": d.docstatus,
		"nhom": _nhom_po(
			{
				"name": d.name,
				"docstatus": d.docstatus,
				"status": d.status,
				"per_received": d.per_received,
				"per_billed": d.per_billed,
				"schedule_date": d.schedule_date,
				"vgb_huy": d.get("vgb_huy"),
				_cho.O_HEN_LAI: d.get(_cho.O_HEN_LAI),
			},
			hoa_don,
		),
		# v930: Thu mua hẹn lại ngày giao; ngày hẹn đang hiệu lực và số ngày trễ.
		"hen_lai": str(d.get(_cho.O_HEN_LAI) or ""),
		"hen_hieu_luc": _cho.hen_hieu_luc(d.schedule_date, d.get(_cho.O_HEN_LAI)),
		# Đơn đặt trước 01/12/2026 không nhắc trễ hẹn (anh Việt 21/12 tối): một nguồn với Desk.
		"tre_ngay": _cho.tre_ngay_bao(d.schedule_date, d.get(_cho.O_HEN_LAI), d.transaction_date, nowdate()),
		# Kho đang nhận (phiếu nhập nháp gần đây): không coi là nhà cung cấp chưa giao.
		"dang_nhan": 1 if d.name in _cho.don_dang_nhan([d.name]) else 0,
		"da_nhan": flt(d.per_received),
		"da_hoa_don": _dmhd.phan_tram(d.per_billed, hd),
		"mon": mon,
		# Vì sao không sửa được giá, tên hàng trên đơn này; rỗng là sửa được (sua_don_mua.py).
		"khoa_sua": sua_don_mua.khoa_vi(d),
		"phieu_nhap": sorted({r.parent for r in pnk}),
		"hoa_don": hd.get("hoa_don") or [],
		"hoa_don_nhap": hd.get("hoa_don_nhap") or [],
		"ghi_chu": d.get("terms") or "",
		# Con phai nhan tren ca don, va lich su tung dot giao. Man hinh dung
		# hai thu nay de bay bang lich su "dot 1 ngay 12/08 phieu PR-xxxx".
		"con_nhan": sum(x["con_lai"] for x in mon),
		"so_mon_con": len([x for x in mon if x["con_lai"] > 0.0001]),
		"lich_su_nhan": _lich_su_nhan_po(name),
		# Duong thu di. Man hinh khong tu dich ma loi, may dich san roi day
		# xuong ca cau - de mot ngay doi cau chu thi sua mot cho.
		"gui_thu": _tinh_trang_gui_thu("Purchase Order", name),
		"giao_du": nhan_du.thong_tin(d),
		# v1145: link sản phẩm, địa chỉ kho, thông tin hoá đơn để Thu mua đặt trên sàn. None thì màn không hiện.
		"dat_san": dat_san.khoi(d, mon),
		# v1060: nhà cung cấp trả lời đơn, báo lịch nghỉ trên Cổng nhà cung cấp.
		"ncc_tra_loi": ncc_tra_loi.hien(ncc_tra_loi.con_hieu_luc([d.name]).get(d.name)),
		"ncc_nghi": ncc_tra_loi.lich_nghi(d.supplier, d.company),
	}


def _o_giao_du():
	from vagabond import nhan_du

	return [nhan_du.O_TU_PHIEU] if nhan_du.co_o("Purchase Order", nhan_du.O_TU_PHIEU) else []


def _o_hen_lai():
	"""Ô Hẹn giao lại (v930) có trong bảng thì đọc; chưa migrate xong thì thôi."""
	return [_cho.O_HEN_LAI] if _cho.co_o_hen_lai() else []


def _o_gui_thu(loai_chung_tu):
	"""Ten cac cot trang thai gui email, neu doctype nay co.

	Hoi meta chu khong viet cung: cot nay do `trang_thai_thu.dung` dung ra
	trong after_migrate, va giua hai lan deploy thi no co the chua ton tai.
	Liet ke cung mot cot chua co la ca man Don mua hang khong mo duoc.
	"""
	try:
		from vagabond import trang_thai_thu

		meta = frappe.get_meta(loai_chung_tu)
		return [
			o for o in (trang_thai_thu.O_TRANG_THAI, trang_thai_thu.O_LY_DO)
			if meta.has_field(o)
		]
	except Exception:
		return []


def _tinh_trang_gui_thu(loai_chung_tu, ma):
	"""Tinh trang gui thu cua mot chung tu. Hong thi tra ve rong, khong nem.

	Man Don mua hang khong duoc chet chi vi phan hien trang thai thu hong -
	no la thong tin ben le, con danh sach mon hang moi la viec chinh.
	"""
	try:
		from vagabond import trang_thai_thu

		return trang_thai_thu.tinh_trang(loai_chung_tu, ma)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "mua_hang: tinh trang gui thu")
		return {}


def _lich_su_nhan_po(name):
	"""Cac dot da nhan cua mot don. Goi lai ham dung chung ben nhan_hang."""
	try:
		from vagabond import nhan_hang

		return nhan_hang._lich_su_nhan(name)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "mua_hang: lich su nhan %s" % name)
		return []


# ------------------------------------------------------- cong no phai tra

@frappe.whitelist()
def cong_no_phai_tra():
	"""Con no ai bao nhieu, gom theo nha cung cap.

	Chi tinh hoa don mua DA GHI SO va con outstanding - hoa don nhap chua
	phai la no. Sap xep theo khoan qua han nhieu nhat len dau: do la khoan
	de mat long nha cung cap nhat.
	"""
	_kiem_quyen()
	ds = frappe.get_all(
		"Purchase Invoice",
		filters={"docstatus": 1, "outstanding_amount": [">", 0]},
		fields=[
			"name", "supplier", "supplier_name", "posting_date", "due_date",
			"grand_total", "outstanding_amount", "bill_no", "bill_date", "status",
		],
		order_by="due_date asc",
		limit_page_length=0,
	)
	hom_nay = getdate(nowdate())
	gom = {}
	for r in ds:
		o = gom.setdefault(
			r.supplier,
			{
				"ncc": r.supplier,
				"ten": r.supplier_name or r.supplier,
				"so_hd": 0,
				"tien": 0.0,
				"qua_han": 0.0,
				"so_hd_qua_han": 0,
				"han_gan_nhat": None,
				"hd": [],
			},
		)
		tre = 0
		if r.due_date:
			tre = (hom_nay - getdate(r.due_date)).days
		o["so_hd"] += 1
		o["tien"] += flt(r.outstanding_amount)
		if tre > 0:
			o["qua_han"] += flt(r.outstanding_amount)
			o["so_hd_qua_han"] += 1
		if r.due_date and (not o["han_gan_nhat"] or str(r.due_date) < o["han_gan_nhat"]):
			o["han_gan_nhat"] = str(r.due_date)
		o["hd"].append(
			{
				"name": r.name,
				"so_hd_ncc": r.bill_no or "",
				"ngay": str(r.posting_date or ""),
				"han": str(r.due_date or ""),
				"tre_ngay": tre if tre > 0 else 0,
				"tong": flt(r.grand_total),
				"con_no": flt(r.outstanding_amount),
			}
		)
	ra = list(gom.values())
	# Qua han nhieu nhat len dau, roi den tong no lon nhat.
	ra.sort(key=lambda x: (-x["qua_han"], -x["tien"]))
	return {
		"ncc": ra,
		"tong": sum(x["tien"] for x in ra),
		"tong_qua_han": sum(x["qua_han"] for x in ra),
		"so_ncc": len(ra),
	}


# ---------------------------------------------------------------------------
# Man Don mua hang theo khung dung chung (A2, anh Viet duyet 15/08/2026).
#
# Khai bao nay chay SONG SONG voi ds_po o tren, khong thay the. Duong cu van
# nguyen, app van goi duong cu. Khi nao doi chieu tung con so tren du lieu
# that ma khong lech mot dong thi moi go duong cu.
#
# Duong moi goi bang: vagabond.khung.ds.chay voi ma PO.
# ---------------------------------------------------------------------------

def _truoc_po(dong, bc):
	"""Doc so luong CON PHAI NHAN cua ca tap bang mot cau hoi duy nhat.

	Day la cho duy nhat trong khai bao duoc phep doc co so du lieu. Neu de
	moi dong tu di hoi thi man 300 don thanh 300 cau hoi; con so con lai lai
	nam o bang con Purchase Order Item chu khong nam tren dau don nen bat
	buoc phai hoi them mot lan.
	"""
	from vagabond import nhan_hang

	ten = [r.get("name") for r in dong]
	return {"con_nhan": nhan_hang.con_lai_theo_don(ten), "hoa_don": _dmhd.doc(ten)}


def _con_nhan(r, bc):
	"""So con phai nhan cua mot don. Ham THUAN, chi doc tu boi canh."""
	c = (bc.get("con_nhan") or {}).get(r.get("name")) or {}
	# Don da huy mem hay da dong thi phan con lai khong con la hang se ve.
	# De nguyen so cu la bao cao cong ra mot dong hang khong bao gio den.
	if _tinh.co(r.get("vgb_huy")) or r.get("status") in ("Closed", "Completed"):
		return {"con_nhan": 0.0, "so_mon_con": 0}
	return {
		"con_nhan": _tinh.so(c.get("sl_con")),
		"so_mon_con": _tinh.so(c.get("so_mon_con")),
	}


BANG_PO = khai.bang(
	ma="PO",
	ten="Đơn mua hàng",
	doctype="Purchase Order",
	quyen=QUYEN_MUA,
	loi_quyen=(
		"Đơn mua hàng và công nợ phải trả chỉ mở cho kế toán, thu mua và giám đốc."
	),
	# Docstatus 3 la ban nhap da bo trong Frappe, khong phai chung tu.
	dieu_kien={"docstatus": ["<", 3]},
	truong=[
		"name", "supplier", "supplier_name", "transaction_date", "schedule_date",
		"grand_total", "total_qty", "status", "per_received", "per_billed",
		"docstatus", "owner", "vgb_huy", "vgb_huy_ly_do", "vgb_huy_boi",
		# v930: ô Hẹn giao lại (don_mua_cho.TRUONG_MOI), một nguồn chữ "quá hẹn".
		_cho.O_HEN_LAI,
	],
	cot=khai.cot(
		("name", "Số đơn", "chu"),
		("ngay", "Ngày đặt", "ngay"),
		("supplier_name", "Nhà cung cấp", "chu"),
		("_chip", "Trạng thái", "chip"),
		("hen", "Hẹn giao", "ngay"),
		# Cong so ngay tre cua nhieu don lai ra mot con so vo nghia.
		("tre_ngay", "Trễ (ngày)", "so", True),
		("total_qty", "Số lượng", "so"),
		# Con phai nhan: tong so luong dat tru so da nhan tren tung dong.
		# Day la con so tra loi thang cau hoi cua Kien "hai mon kia dau roi".
		("con_nhan", "Còn phải nhận", "so"),
		("grand_total", "Thành tiền", "tien"),
	),
	loc=khai.loc(
		{"k": "ngay", "nhan": "Khoảng ngày", "kieu": "ngay",
			"truong": "transaction_date", "mac_dinh": 60},
		{"k": "ncc", "nhan": "Nhà cung cấp", "kieu": "chon_mot", "truong": "supplier"},
		{"k": "tu_khoa", "nhan": "mã đơn hoặc tên nhà cung cấp", "kieu": "tim_chu",
			"tim": ["name", "supplier_name", "supplier"]},
	),
	chip=khai.chip(*NHOM_PO),
	xep=_xep_po,
	truoc=_truoc_po,
	them=lambda r, bc: dict(
		{
			"ngay": str(r.get("transaction_date") or ""),
			"hen": _cho.hen_hieu_luc(r.get("schedule_date"), r.get(_cho.O_HEN_LAI)),
			"tre_ngay": _tre_ngay(_cho.hen_hieu_luc(r.get("schedule_date"), r.get(_cho.O_HEN_LAI)), bc)
			if _xep_po(r, bc) == "tre_hen" else 0,
		},
		**_con_nhan(r, bc)
	),
	sap="transaction_date desc, name desc",
	# Giu 300 dung nhu duong cu de doi chieu ra ket qua giong het. Nang len
	# 600 la viec sau, khi da chac hai duong khop nhau.
	tran=300,
	# Don da huy khong con la tien phai chi, khong duoc cong vao tong.
	tinh_dong=lambda r: not _tinh.co(r.get("vgb_huy")),
	tom_tat=[
		("_dong", "Số đơn", "so"),
		("grand_total", "Tổng tiền", "tien"),
	],
	tom_tat_theo_chip=0,
)


def _cong_ty_doc_them():
	from vagabond.quyen_phan_he import duoc_thu_mua
	if duoc_thu_mua():
		return None
	from vagabond.ncc import _cong_ty_doc
	return _cong_ty_doc()


def _mon_po_doc(name):
	"""Chọn đúng trường số lượng; không đọc giá, lời dặn hay hồ sơ."""
	dong = frappe.get_all("Purchase Order Item", filters={"parent": name, "parenttype": "Purchase Order"},
		fields=["item_code", "item_name", "qty", "received_qty", "uom"], order_by="idx", limit_page_length=0)
	return [{"ma": r.item_code, "ten": r.item_name, "sl": flt(r.qty),
		"da_nhan": flt(r.received_qty), "con_lai": max(0, flt(r.qty) - flt(r.received_qty)), "dvt": r.uom} for r in dong]


# per_billed chỉ dùng xếp trạng thái cũ, không trả thông tin hoá đơn.
_TRUONG_PO_DOC = ["name", "supplier", "supplier_name", "transaction_date", "schedule_date",
	"status", "docstatus", "per_received", "per_billed", "vgb_huy"]


def _po_doc(d, hoa_don=None):
	return {"name": d.name, "ncc": d.supplier, "ten_ncc": d.supplier_name,
		"ngay": str(d.transaction_date or ""), "hen": _cho.hen_hieu_luc(d.schedule_date, d.get(_cho.O_HEN_LAI)),
		"nhom": _nhom_po(d, hoa_don), "trang_thai": d.status, "docstatus": d.docstatus, "chi_doc": 1}


def _doc_ds_po_them(so_ngay, tu_khoa, ncc, nhom, cong_ty):
	loc = {"company": cong_ty, "docstatus": ["<", 3]}
	so_ngay = int(so_ngay or 0)
	if so_ngay:
		loc["transaction_date"] = [">=", add_days(nowdate(), -so_ngay)]
	if ncc:
		loc["supplier"] = ncc
	ds = frappe.get_all("Purchase Order", filters=loc, fields=_TRUONG_PO_DOC + _o_hen_lai(),
		order_by="transaction_date desc, name desc", limit_page_length=0)
	q = (tu_khoa or "").strip().lower()
	hoa_don = _dmhd.doc([d.name for d in ds])
	ra, dem = [], {}
	for d in ds:
		if q and q not in " ".join([d.name or "", d.supplier or "", d.supplier_name or ""]).lower():
			continue
		o = _po_doc(d, hoa_don)
		o["supplier"], o["supplier_name"] = o.pop("ncc"), o.pop("ten_ncc")
		dem[o["nhom"]] = dem.get(o["nhom"], 0) + 1
		ra.append(o)
	dem[""] = len(ra)
	chon = (nhom or "").strip()
	loc_ra = [o for o in ra if khop_loc(chon, o["nhom"])]
	return {"don": loc_ra[:300], "tong_dong": len(loc_ra), "bi_cat": max(0, len(loc_ra) - 300),
		"dem": dem, "nhom": NHOM_PO, "chi_doc": 1}


def _doc_xem_po_them(name, cong_ty):
	d = frappe.db.get_value("Purchase Order", {"name": name, "company": cong_ty},
		_TRUONG_PO_DOC + _o_hen_lai(), as_dict=True)
	if not d:
		frappe.throw("Đơn không thuộc công ty đang xem.", frappe.PermissionError)
	ra = _po_doc(d, _dmhd.doc([name]))
	ra["mon"] = _mon_po_doc(name)
	return ra
