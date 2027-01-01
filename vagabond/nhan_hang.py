"""Nhan hang tung phan tu Don mua hang (anh Viet duyet 15/08/2026, PA-B).

Bai toan cua Kien
-----------------
Mot don mua ba mon, nha cung cap chi giao truoc mot mon. Thu mua tao san
MOT phieu nhap kho nhap tu don do; Kien dien so thuc nhan, may loc bo dong
bang 0 roi ghi so. Xong. KHONG ai sinh phieu nhap dot hai, nen tab "Cho
nhan" trong tron va Kien ket luan la het viec - trong khi don mua van con
no hai mon.

Du lieu khong he thieu: ERPNext van giu `received_qty` tren tung dong don
mua va `per_received` tren dau don. Cai thieu la mot cho de nhin, va mot
duong de nhan tiep. Mo dun nay lam dung hai viec do.

Ba phuong an da can nhac, chot PA-B:

  PA-A  Ghi so xong thi may tu sinh mot phieu nhap nhap cho phan con lai.
        Loai: nha cung cap bo khong giao nua thi phieu nhap nam rac vinh
        vien, giao le ba lan la de ba phieu nhap.
  PA-B  Khong sinh nhap. Kien mo thang DON MUA roi bam "Nhan hang dot
        nay". Nguon su that la don mua, dung thiet ke ERPNext.
  PA-C  Dung mot doctype rieng theo doi hang con no. Loai: nhan doi su
        that, lech mot lan la khong ai biet ben nao dung.

Luat nha ap vao day
-------------------
QT-19  So luong con lai LUON tinh lai o may chu truoc khi ghi. Con so may
       khach gui len chi de hien, khong bao gio duoc tin.
QT-20  Khong xoa vinh vien, khong sua so goc. Dong mot don con no thi dung
       trang thai Closed cua ERPNext va ghi vet ai dong, vi sao. So luong
       dat tren don khong bi sua mot chu.
QT-24  Cau bao loi phai noi nguoi dung lam gi tiep.
"""

import datetime
import json
import math

import frappe
from frappe.utils import add_days, cint, flt, getdate, now_datetime, nowdate

from vagabond import bao_bi, kho_cai_dat, kho_sap, lech_phieu_giao, nhan_du
from vagabond.bo_phan_nguoi import ten_ngan_bo_phan
from vagabond.chong_gui_hai import mot_lan

QUYEN_NHAN = {
	"System Manager",
	"Stock Manager",
	"Stock User",
	"Purchase Manager",
	"Purchase User",
	"Accounts Manager",
}

# Sai so cho phep khi so sanh so luong. Duoi muc nay coi nhu bang nhau:
# don vi kg va lit deu co phan le, so sanh bang dau bang tran la sai.
EPS = 0.0001


def _kiem_quyen():
	if not QUYEN_NHAN & set(frappe.get_roles()):
		frappe.throw(
			"Màn nhận hàng chỉ mở cho kho, thu mua và kế toán. Nếu anh chị cần "
			"vào đây thì báo quản lý cấp thêm quyền Kho."
		)


def _so(v):
	"""So luong in ra cho nguoi doc: bo duoi .0 thua."""
	v = flt(v)
	return str(int(v)) if abs(v - int(v)) < EPS else ("%.3f" % v).rstrip("0").rstrip(".")


def _ghi_vet(doctype, name, viec):
	"""Ai lam gi luc nao. Khong co ghi vet thi huy mem chi la xoa cham hon."""
	try:
		frappe.get_doc(
			{
				"doctype": "Comment",
				"comment_type": "Info",
				"reference_doctype": doctype,
				"reference_name": name,
				"content": "%s - %s" % (viec, frappe.session.user),
			}
		).insert(ignore_permissions=True)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "nhan_hang: ghi vet %s" % name)


# ------------------------------------------------------------ so con lai


def con_lai_theo_don(ten_don):
	"""So luong con phai nhan, gom theo don mua. MOT cau hoi cho ca tap.

	Tra ve {ten_don: {so_mon, so_mon_con, sl_dat, sl_nhan, sl_con}}.

	Dung chung cho ba noi: man danh sach cua Kien, cot "Con phai nhan" cua
	bang don mua, va buoc kiem truoc khi ghi phieu. Ba noi cung mot cong
	thuc thi khong bao gio lech nhau.
	"""
	ra = {}
	ds = [x for x in (ten_don or []) if x]
	if not ds:
		return ra
	dong = frappe.get_all(
		"Purchase Order Item",
		filters={"parent": ["in", ds], "docstatus": 1},
		fields=["parent", "qty", "received_qty"],
		limit_page_length=0,
	)
	for r in dong:
		o = ra.setdefault(
			r["parent"],
			{"so_mon": 0, "so_mon_con": 0, "sl_dat": 0.0, "sl_nhan": 0.0, "sl_con": 0.0},
		)
		dat = flt(r["qty"])
		nhan = flt(r["received_qty"])
		con = dat - nhan
		if con < EPS:
			con = 0.0
		o["so_mon"] += 1
		o["sl_dat"] += dat
		o["sl_nhan"] += nhan
		o["sl_con"] += con
		if con > EPS:
			o["so_mon_con"] += 1
	return ra


def _tre_ngay(hen, hom_nay=None):
	if not hen:
		return 0
	hn = hom_nay or getdate(nowdate())
	d = (hn - getdate(hen)).days
	return d if d > 0 else 0


# ------------------------------------------------------- man cua thu kho



# Ba o anh giao nhan tren phieu nhap. Nhan dung ba ten nay, khong nhan rong
# hon: mo rong ra la mo duong cho mot cai bam nham xoa mat o khac.
O_ANH_NHAN = ("custom_hinh_nhan_hang_1", "custom_hinh_nhan_hang_2", "custom_scan_bien_ban")


@frappe.whitelist()
def go_anh_nhan(name=None, truong=None):
	"""Go mot anh giao nhan dinh nham khoi phieu nhap kho.

	Anh Viet chot 24/08/2026: *"chi chan khi phieu da huy"*. Khac hai cua go
	ben ho so thanh toan, o day KHONG chan theo "da ghi so", vi phieu nhap
	duoc insert va submit lien tay ngay luc lap (xem tao_phieu) nen khong co
	nac nao truoc do de chan. Va ba tam anh nay la giay to giao nhan chu
	khong phai can cu cua mot but toan: kho chup nham la phai sua duoc ngay.
	Doi lai moi lan go deu ghi vet ai go, go tam nao.

	Anh o day khong phai tep dinh kem ma la duong dan nam trong mot o Attach,
	nen "go" la xoa duong dan trong o. Tep van nam nguyen trong Trinh quan ly
	tep, dung tinh than khong xoa chung tu (QT-20).
	"""
	_kiem_quyen()
	truong = str(truong or "").strip()
	if truong not in O_ANH_NHAN:
		frappe.throw("Chỉ gỡ được ảnh hàng hoặc biên bản trên phiếu nhận.")
	if not name or not frappe.db.exists("Purchase Receipt", name):
		frappe.throw("Không tìm thấy phiếu nhập %s." % (name or "(trống)"))
	d = frappe.db.get_value("Purchase Receipt", name, ["docstatus", truong], as_dict=True)
	if cint(d.get("docstatus")) == 2:
		frappe.throw(
			"Phiếu nhập %s đã huỷ nên không sửa gì trên đó được nữa. Cần giấy tờ "
			"khác thì lập phiếu mới." % name
		)
	if not str(d.get(truong) or "").strip():
		frappe.throw("Ô này chưa có ảnh nào để gỡ.")
	frappe.db.set_value("Purchase Receipt", name, truong, None, update_modified=False)
	_ghi_vet("Purchase Receipt", name, "Gỡ %s khỏi phiếu nhận." % truong)
	frappe.db.commit()
	return {"ok": 1, "name": name, "truong": truong}


@frappe.whitelist()
def phieu_cho_nhan():
	"""Tên các phiếu nhập nháp Kho phải đếm: hàng đã về (v1385). Số trên ô Nhập kho đọc hàm này."""
	from vagabond import hang_ve

	_kiem_quyen()
	return sorted(hang_ve.can_dem())


@frappe.whitelist()
def phieu_nhap_nhap(phieu=None):
	"""Tab Chờ nhận và màn đếm: {phiếu nháp: {nhom, vi, hen, tre, hd, sl}}. Bỏ phiếu đã huỷ và phiếu của đơn đã đóng,
	đã huỷ. `sl` là số trên hoá đơn theo đơn vị của dòng, chỉ để điền sẵn; người đếm vẫn là người bấm."""
	from vagabond import hang_ve

	_kiem_quyen()
	if phieu is None:
		return hang_ve.phan_loai()
	return hang_ve.phan_loai([str(x) for x in (frappe.parse_json(phieu) or [])][:50])


@frappe.whitelist()
def danh_sach(so_ngay=90, tu_khoa=""):
	"""Cac don mua CON PHAI NHAN, xep don tre hen len dau.

	Tab thu hai cua man Nhap kho. Chi lay don da ghi so, chua huy mem,
	chua dong, va con it nhat mot mon chua nhan du.
	"""
	_kiem_quyen()
	loc = {"docstatus": 1, "status": ["not in", ["Closed", "Completed"]]}
	so_ngay = cint(so_ngay or 0)
	if so_ngay:
		loc["transaction_date"] = [">=", add_days(nowdate(), -so_ngay)]
	don = frappe.get_all(
		"Purchase Order",
		filters=loc,
		fields=[
			"name", "supplier", "supplier_name", "transaction_date",
			"schedule_date", "per_received", "vgb_huy",
		],
		order_by="schedule_date asc, name asc",
		limit_page_length=0,
	)
	# Don da huy mem khong con la hang se ve. De no trong danh sach la thu
	# kho ngoi doi mot chuyen hang khong bao gio den.
	don = [d for d in don if not cint(d.get("vgb_huy"))]
	con = con_lai_theo_don([d["name"] for d in don])

	hom_nay = getdate(nowdate())
	q = (tu_khoa or "").strip().lower()
	ra = []
	for d in don:
		c = con.get(d["name"]) or {}
		if flt(c.get("sl_con")) <= EPS:
			continue
		if q and q not in (
			(d["name"] or "") + " " + (d.get("supplier_name") or "") + " " + (d.get("supplier") or "")
		).lower():
			continue
		ra.append(
			{
				"name": d["name"],
				"ncc": d.get("supplier_name") or d.get("supplier") or "",
				"ngay": str(d.get("transaction_date") or ""),
				"hen": str(d.get("schedule_date") or ""),
				"tre_ngay": _tre_ngay(d.get("schedule_date"), hom_nay),
				"so_mon": c.get("so_mon") or 0,
				"so_mon_con": c.get("so_mon_con") or 0,
				"sl_con": flt(c.get("sl_con")),
				"da_nhan_pt": flt(d.get("per_received")),
			}
		)
	# Tre hen len dau, roi den hen giao gan nhat. Thu kho mo man ra la thay
	# ngay viec dang chay muon.
	ra.sort(key=lambda x: (-x["tre_ngay"], x["hen"] or "9999-12-31", x["name"]))
	return {"don": ra, "tong_dong": len(ra)}


def _lich_su_nhan(ten_don):
	"""Cac phieu nhap DA GHI SO cua mot don, moi phieu mot dong tom tat."""
	dong = frappe.get_all(
		"Purchase Receipt Item",
		filters={"purchase_order": ten_don, "docstatus": 1},
		fields=["parent", "item_code", "qty"],
		limit_page_length=0,
	)
	gom = {}
	for r in dong:
		o = gom.setdefault(r["parent"], {"so_mon": 0, "sl": 0.0})
		o["so_mon"] += 1
		o["sl"] += flt(r["qty"])
	if not gom:
		return []
	# v1308: ảnh phiếu giao Kho chụp lúc nhận. Ba ô này tạo trên Desk, site cài mới không có.
	from vagabond import nhan_du

	o_anh = [o for o in nhan_du.O_ANH if nhan_du.co_o("Purchase Receipt", o)]
	dau = frappe.get_all(
		"Purchase Receipt",
		filters={"name": ["in", list(gom)], "docstatus": 1},
		fields=["name", "posting_date"] + o_anh,
		limit_page_length=0,
	)
	ra = []
	for p in dau:
		g = gom.get(p["name"]) or {}
		ra.append(
			{
				"name": p["name"],
				"ngay": str(p.get("posting_date") or ""),
				"so_mon": g.get("so_mon") or 0,
				"sl": flt(g.get("sl")),
				"anh": [p.get(o) for o in o_anh if p.get(o)],
			}
		)
	ra.sort(key=lambda x: (x["ngay"], x["name"]))
	for i, x in enumerate(ra):
		x["dot"] = i + 1
	return ra


@frappe.whitelist()
def chi_tiet(don):
	"""Mot don mua, dung san thanh cac dong de thu kho nhan dot tiep theo.

	Moi dong tra ve DU BA CON SO: dat, da_nhan, con_lai. Man hinh bay ca ba
	chu khong bay mot - dot hai ma chi thay so dat thi go nham la nhap
	trung ca lo.
	"""
	_kiem_quyen()
	d = frappe.get_doc("Purchase Order", don)
	if d.docstatus != 1:
		frappe.throw(
			"Đơn %s chưa ghi sổ nên chưa nhận hàng được. Báo thu mua gửi duyệt "
			"đơn trước." % don
		)
	if cint(d.get("vgb_huy")):
		frappe.throw("Đơn %s đã huỷ, không nhận hàng vào đơn này được." % don)
	if d.status in ("Closed", "Completed"):
		frappe.throw(
			"Đơn %s đã đóng nên không nhận thêm được. Muốn nhận tiếp thì mở lại "
			"đơn bên phần Đơn mua hàng." % don
		)

	from vagabond import kho_cai_dat, kho_sap

	nguong = kho_cai_dat.doc()
	ma_hang = [r.item_code for r in d.items]
	lo, han, han_min = {}, {}, {}
	if ma_hang:
		for it in frappe.get_all(
			"Item",
			filters={"name": ["in", ma_hang]},
			fields=["name", "has_batch_no", "shelf_life_in_days", "vgb_hsd_toi_thieu"],
			limit_page_length=0,
		):
			lo[it["name"]] = 1 if it.get("has_batch_no") else 0
			han[it["name"]] = cint(it.get("shelf_life_in_days"))
			rieng = cint(it.get("vgb_hsd_toi_thieu"))
			han_min[it["name"]] = rieng if rieng > 0 else nguong["hsd_toi_thieu_chung"]

	from vagabond import hang_can

	# v930: món hàng cân (trái cây theo thùng nặng khác nhau): màn không điền
	# sẵn số đặt, kho cân rồi gõ số kí thực nhận.
	hc = hang_can.tap_hang_can(ma_hang)
	mon = []
	for r in d.items:
		dat = flt(r.qty)
		nhan = flt(r.received_qty)
		con = dat - nhan
		if con < EPS:
			con = 0.0
		mon.append(
			{
				"dong": r.name,
				"ma": r.item_code,
				"ten": r.item_name or r.item_code,
				# v991: hãng và quy cách đã đặt, để Kho nhận đúng hàng.
				"hang": r.get("vgb_hang_mua") or "",
				"dd": r.get("vgb_dac_diem") or "",
				# v1013: đếm xong giao cho bộ phận nào, đã dặn nhà cung cấp đóng gói ra sao.
				"giao": ten_ngan_bo_phan(r.get("vgb_giao_cho") or ""),
				"dan": r.get("vgb_dan_ncc") or "",
				"dvt": r.uom or r.stock_uom or "",
				"kho": r.warehouse or d.get("set_warehouse") or "",
				"sl_dat": dat,
				"sl_da_nhan": nhan,
				"sl_con": con,
				"gia": flt(r.rate),
				"hang_can": 1 if r.item_code in hc else 0,
				"co_lo": lo.get(r.item_code, 0),
				"han_chuan": han.get(r.item_code, 0),
				# Muc han dung toi thieu khi nhan, va so duoc phep nhan du.
				# Man hinh noi truoc, khong de nguoi ta dem xong bam Luu moi
				# biet la khong nhan duoc.
				"hsd_toi_thieu": han_min.get(r.item_code, 0),
				"bat_buoc_hsd": kho_sap.bat_buoc_han_dung(
					lo.get(r.item_code, 0), han_min.get(r.item_code, 0)
				),
				"du_cho_phep": kho_sap.muc_thua_cho_phep(dat, nguong["dung_sai_thua"]),
				"thieu_dong_duoc": kho_sap.thieu_dong_duoc(
					dat, nhan, nguong["dung_sai_thieu"]
				),
			}
		)
	# Mon da nhan du xuong cuoi va lam mo tren man hinh: thu kho chi nhin
	# thay viec CON PHAI LAM.
	mon.sort(key=lambda x: (1 if x["sl_con"] <= EPS else 0, x["ten"]))
	# v1021: hãng được mua và tiêu chuẩn đã chốt, để Kho so với nhãn trên thùng.
	from vagabond import hang_duoc_mua

	hang_duoc_mua.gan(mon)

	ls = _lich_su_nhan(don)
	return {
		"name": d.name,
		"ncc": d.supplier_name or d.supplier or "",
		"ngay": str(d.transaction_date or ""),
		"hen": str(d.schedule_date or ""),
		"tre_ngay": _tre_ngay(d.schedule_date),
		"da_nhan_pt": flt(d.per_received),
		"mon": mon,
		"so_mon_con": len([x for x in mon if x["sl_con"] > EPS]),
		"lich_su": ls,
		"dot_toi": len(ls) + 1,
		"dung_sai_thua": nguong["dung_sai_thua"],
		"dung_sai_thieu": nguong["dung_sai_thieu"],
	}


# ------------------------------------------------------------- ghi phieu


def _doc_dong(dong):
	"""Doc tham so dong tu may khach thanh {ten_dong_don: so_luong}."""
	if isinstance(dong, str):
		try:
			dong = json.loads(dong or "[]")
		except (ValueError, TypeError):
			frappe.throw("Dữ liệu dòng hàng gửi lên không đọc được, vui lòng thử lại.")
	ra = {}
	for x in dong or []:
		khoa = str((x or {}).get("dong") or "").strip()
		if not khoa:
			continue
		ra[khoa] = {
			"sl": flt((x or {}).get("sl")),
			"hsd": str((x or {}).get("hsd") or "").strip(),
			"giu": cint((x or {}).get("giu") or 0),
			# v1053: số máy đọc từ ảnh phiếu giao (doc_phieu_giao.py), chỉ để so sau này.
			"pg": max(0.0, flt((x or {}).get("pg"))),
		}
	return ra



def _han_nhan_cua_dong(r, han):
	"""Một nguồn cảnh báo cho cả nhận theo đơn và PR nháp, không chặn HSD."""
	from vagabond import kho_cai_dat, kho_sap
	nguong = kho_cai_dat.doc()
	theo_lo = cint(frappe.db.get_value("Item", r.item_code, "has_batch_no"))
	toi_thieu = kho_cai_dat.hsd_toi_thieu_cua(r.item_code, nguong["hsd_toi_thieu_chung"])
	ten = r.item_name or r.item_code
	if not han:
		return "Chưa có hạn sử dụng: " + ten if kho_sap.bat_buoc_han_dung(theo_lo, toi_thieu) else None
	kq = kho_sap.soat_han_dung(getdate(han), getdate(nowdate()), toi_thieu)
	if not kq["dat"] or (kq.get("con") is not None and kq["con"] < 0):
		kq["dat"] = 0
		return "Hạn dùng cần kiểm tra: " + kho_sap.cau_han_dung(ten, kq)


def _lo_nhan_thuc_te(r, han, giu=False):
	# Batch.before_save của ERPNext gọi set_expiry_date. Cờ riêng giữ ngày
	# nhãn/trống, không sửa chính sách shelf life của những cửa khác.
	han = getdate(han) if han else None
	if r.get("serial_and_batch_bundle"):
		return None, "Dòng %s đã chia gói lô, giữ HSD từng lô đã lưu; ngày vừa nhập không áp cho cả gói. Kiểm từng lô trên Desk." % r.item_code
	if r.get("batch_no"):
		b = frappe.get_doc("Batch", r.batch_no, for_update=True)
		if b.item != r.item_code:
			frappe.throw("Lô không thuộc đúng mã hàng, mở lại phiếu để kiểm tra.")
		if giu:
			return b.expiry_date, "Chưa đọc được HSD lô %s trên app, giữ hạn đã lưu %s." % (b.name, str(b.expiry_date or "chưa có"))
		if str(b.expiry_date or "") != str(han or ""):
			# Cả sổ kiểu batch_no cũ và sổ qua bundle mới, kể cả đã hủy:
			# không viết lại HSD lịch sử chỉ vì một phiếu nhận mới.
			da_dung = frappe.db.sql("""select s.name from `tabStock Ledger Entry` s
				left join `tabSerial and Batch Entry` e on e.parent=s.serial_and_batch_bundle
				where s.batch_no=%s or e.batch_no=%s limit 1""", (b.name,b.name))
			if da_dung:
				return b.expiry_date, "Lô %s đã có sổ kho, giữ HSD đã lưu %s; ngày nhãn %s không được ghi đè." % (b.name, str(b.expiry_date or "chưa có"), str(han or "chưa có"))
	else:
		b = frappe.get_doc({"doctype":"Batch", "item":r.item_code})
		from vagabond.ma_phieu_sx import nho_nguoi_go_lo, dat_ten_lo
		nho_nguoi_go_lo(b); dat_ten_lo(b)
	b.expiry_date = han
	b.flags.vgb_hsd_thuc_te = True
	if r.get("batch_no"):
		b.save(ignore_permissions=True)
	else:
		b.insert(ignore_permissions=True)
	r.batch_no = b.name
	r.use_serial_batch_fields = 1
	return han, None



def _gia_nhan_nhap(pr):
	"""Giá tạm lấy từ chứng từ cùng công ty/tiền tệ, không tin rate app."""
	thieu = []
	for r in pr.items:
		if flt(r.rate) > 0: continue
		gia = None
		if not r.get("purchase_order"):
			for dt in ("Purchase Receipt", "Purchase Order"):
				rows = frappe.db.sql("""select d.rate,d.conversion_factor
					from `tab%s Item` d join `tab%s` p on p.name=d.parent
					where p.docstatus=1 and p.company=%%s and p.currency=%%s
					and d.item_code=%%s and d.rate>0 and d.conversion_factor>0
					order by d.creation desc limit 1""" % (dt,dt),
					(pr.company,pr.currency,r.item_code),as_dict=True)
				if rows:
					gia=rows[0];break
		if gia:
			r.rate=round(flt(gia.rate)/flt(gia.conversion_factor)*flt(r.conversion_factor or 1),2)
			pr.remarks=((pr.get("remarks") or "")+" | Máy lấy giá mua gần nhất cho "+(r.item_name or r.item_code)).strip(" |")
		else:
			r.allow_zero_valuation_rate=1
			thieu.append(r.item_name or r.item_code)
	if thieu:
		pr.remarks=((pr.get("remarks") or "")+" | Nhập kho khi chưa có giá: "+", ".join(thieu)+" - kế toán bổ sung giá sau.").strip(" |")
	return thieu


NGAY_HOI_GIO_VE = 7


def _gio_ve(dong_nhan, gio_ve):
	"""Hàng về rồi kho mới nhập máy, mà giữa hai lúc đó đã kiểm kê: số đếm đã gồm chuyến hàng.

	dong_nhan: [(dòng phiếu hay dòng đơn, số nhận)]. Trả (câu hỏi cho màn hay None, lúc hàng về hay None).
	gio_ve: "hoi" là app mới, biết hiện câu hỏi; "truoc" là người nhận trả lời hàng về trước lần
	kiểm kê, phiếu ghi trước lần đếm một phút để số đếm giữ nguyên; "sau" là hàng về sau. Bản
	app cũ không gửi gì thì ghi như trước, không trả câu hỏi mà nó không hiểu."""
	if gio_ve not in ("hoi", "truoc"):
		return None, None
	from vagabond import moc_dem

	# Hàng không về trước ngày đặt: lần đếm trước ngày đơn thì dư vì lý do khác. Nhận gộp nhiều đơn
	# khác ngày thì xét riêng từng ngày đặt, đơn mới không che lần đếm của đơn cũ.
	don_cua = [r.get("purchase_order") or (r.parent if r.doctype == "Purchase Order Item" else "") or "" for r, _sl in dong_nhan]
	ngay_dat = {x.name: str(x.transaction_date) for x in frappe.get_all("Purchase Order", filters={"name": ["in", sorted(set(don_cua) - {""})]},
		fields=["name", "transaction_date"], limit_page_length=0)} if any(don_cua) else {}
	som, theo_ngay, ten, thua = str(add_days(nowdate(), -NGAY_HOI_GIO_VE)), {}, {}, {}
	for (r, sl), don in zip(dong_nhan, don_cua):
		k, nhan = (r.item_code, r.warehouse), theo_ngay.setdefault(max(som, ngay_dat.get(don, "")), {})
		nhan[k] = nhan.get(k, 0) + flt(sl) * (flt(r.conversion_factor) or 1.0)
		ten[k] = r.item_name or r.item_code
	for tu, nhan in theo_ngay.items():
		for k, luc in moc_dem.dem_thua_gan_day(nhan, tu).items():
			thua[k] = min(luc, thua.get(k, luc))
	if not thua:
		return None, None
	if gio_ve == "truoc":
		return None, min(thua.values()) - datetime.timedelta(minutes=1)
	return {"luc": moc_dem.gio_vn(min(thua.values())),
		"mon": ["%s, kiểm kê %s thấy dư" % (ten[k], moc_dem.gio_vn(luc)) for k, luc in sorted(thua.items(), key=lambda x: ten[x[0]])]}, None


def _dat_gio_ve(pr, luc):
	pr.posting_date, pr.posting_time, pr.set_posting_time = luc.date(), luc.time().replace(microsecond=0), 1
	pr.remarks = ((pr.get("remarks") or "") + " | Ghi theo giờ hàng về, trước lần kiểm kê; nhập máy lúc %s." % str(now_datetime())[:16]).strip(" |")


@frappe.whitelist(methods=["POST"])
def ghi_phieu_nhap(doc, dong=None, gio_ve=None):
	"""Thay frappe.client.submit cho PR nháp, giữ quyền và validation lõi.

	frappe/client.py submit dựng Document rồi submit. Ở đây kiểm quyền trên
	bản DB trước khi tạo lô, khóa phiếu để retry không tạo lô/SLE lần hai.
	Không commit; lỗi bất cứ bước nào rollback cả Batch lẫn phiếu.
	"""
	_kiem_quyen()
	data = frappe.parse_json(doc) if isinstance(doc, str) else doc
	if not isinstance(data, dict) or data.get("doctype") != "Purchase Receipt" or not data.get("name"):
		frappe.throw("Cần một phiếu nhập kho nháp có sẵn.")
	goc = frappe.get_doc("Purchase Receipt", data["name"], for_update=True)
	goc.check_permission("write"); goc.check_permission("submit")
	if goc.docstatus == 1:
		return {"phieu":goc.name, "canh_bao_han":[t.strip()[len("Kiểm tra HSD: "):] for dong_vet in (goc.remarks or "").splitlines() for t in dong_vet.split(" | ") if t.strip().startswith("Kiểm tra HSD: ")], "da_ghi":1,
			"don_du":nhan_du.don_du_cua_phieu(goc.name)}
	if goc.docstatus != 0 or cint(goc.get("is_return")):
		frappe.throw("Chỉ nhận hàng trên phiếu nháp nhập mua, không phải phiếu trả.")
	if str(data.get("modified")) != str(goc.modified):
		frappe.throw("Phiếu vừa được sửa. Mở lại phiếu để lấy số liệu mới rồi nhận hàng.")
	pr = goc
	nhap = _doc_dong(dong)
	goc_dong = {r.name:r for r in goc.items}
	if not nhap or not set(nhap).issubset(goc_dong):
		frappe.throw("HSD và dòng nhận không khớp. Mở lại phiếu rồi thử lại.")
	pr.set("items", [r for r in pr.items if r.name in nhap])
	hoi, luc_ve = _gio_ve([(r, nhap[r.name]["sl"]) for r in pr.items], gio_ve)
	if hoi:
		return {"hoi_gio": hoi}
	for truong in ("custom_hinh_nhan_hang_1", "custom_hinh_nhan_hang_2", "custom_scan_bien_ban"):
		if truong in data: pr.set(truong, data[truong] or "")
	if data.get(bao_bi.O_VUONG) or data.get(bao_bi.O_VUONG_GHI):
		bao_bi.dat_vuong(pr, data.get(bao_bi.O_VUONG), data.get(bao_bi.O_VUONG_GHI))
	# v1053: dòng của đơn mua thì so với ĐƠN (đọc dưới khoá), không so với số in sẵn trên
	# phiếu nháp. Dư quá dung sai thì phiếu lấy đúng phần đặt, phần dư chờ Thu mua duyệt.
	dong_don = nhan_du.khoa_dong_don([r.get("purchase_order_item") for r in pr.items])
	ty_le = kho_cai_dat.doc()["dung_sai_thua"]
	phan_du, trong_nguong, bo = {}, [], []
	han_theo_lo = {}
	for r in pr.items:
		x = goc_dong.get(r.name)
		sl = nhap[r.name]["sl"]
		p = None if r.get("serial_and_batch_bundle") else dong_don.get(r.get("purchase_order_item"))
		if not math.isfinite(sl) or sl <= 0 or (not p and sl > flt(x.qty) + EPS):
			frappe.throw("Số thực nhận phải lớn hơn 0 và không vượt phiếu nháp.")
		if p:
			he_so = (flt(r.conversion_factor) or 1.0) / p["cf"]
			nhan, du, kq = nhan_du.chia(p["dat"], p["da_nhan"], sl * he_so, ty_le)
			if du > EPS:
				cu = phan_du.setdefault(r.purchase_order_item, {"sl": 0.0, "hsd": nhap[r.name]["hsd"]})
				cu["sl"] += du
				sl = nhan / he_so
			elif kq["qua"]:
				trong_nguong.append(kho_sap.cau_nhan_thua(p["ten"], kq, p["dvt"]))
			# Hai dòng phiếu cùng một dòng đơn: dòng sau tính trên phần dòng trước vừa lấy.
			p["da_nhan"] += nhan
			if sl <= EPS:
				bo.append(r.name)
				continue
		if r.get("serial_and_batch_bundle") and abs(sl-flt(x.qty)) > EPS:
			frappe.throw("Dòng đã chia gói lô, số nhận phải bằng số trên phiếu. Sửa gói trên Desk nếu nhận thiếu rồi mở lại phiếu.")
		r.qty = r.received_qty = sl
		r.set(lech_phieu_giao.O_SL_GIAO, nhap[r.name]["pg"])
		r.rejected_qty = 0
		if r.get("batch_no"):
			if nhap[r.name]["giu"]:
				b = frappe.get_doc("Batch", r.batch_no, for_update=True)
				nhap[r.name]["hsd"] = str(b.expiry_date or "")
			han = str(getdate(nhap[r.name]["hsd"])) if nhap[r.name]["hsd"] else ""
			if r.batch_no in han_theo_lo and han_theo_lo[r.batch_no] != han:
				frappe.throw("Hai dòng cùng lô %s nhưng HSD khác nhau. Một lô chỉ có một hạn, sửa các dòng cho khớp." % r.batch_no)
			han_theo_lo[r.batch_no] = han
	if bo:
		pr.set("items", [r for r in pr.items if r.name not in bo])
	if not pr.items:
		frappe.throw("Đơn mua của phiếu này đã được nhận đủ ở phiếu khác. Mở lại màn Nhập kho để xem phiếu "
			"vừa ghi; hàng này là chuyến giao thêm thì báo Thu mua lập đơn mới.")
	if trong_nguong:
		pr.remarks = ((pr.get("remarks") or "") + " | Nhận dư trong dung sai: " + " ".join(trong_nguong)).strip(" |")
	if luc_ve:
		_dat_gio_ve(pr, luc_ve)
	canh = []
	moc = "nhan_nhap_" + frappe.generate_hash(length=10)
	frappe.db.savepoint(moc)
	try:
		for r in pr.items:
			han = nhap[r.name]["hsd"]
			if cint(frappe.db.get_value("Item", r.item_code, "has_batch_no")):
				han, luu_y = _lo_nhan_thuc_te(r, han, giu=nhap[r.name]["giu"])
				if luu_y: canh.append(luu_y)
			# Gói lô giữ ngày riêng của từng lô, không lấy ô ngày chung để
			# mô tả sai dữ liệu vừa ghi. Hook chứng từ vẫn kiểm từng lô.
			if not r.get("serial_and_batch_bundle"):
				cau = _han_nhan_cua_dong(r, han)
				if cau: canh.append(cau)
		canh = list(dict.fromkeys(canh))
		if canh:
			pr.remarks = ((pr.get("remarks") or "") + " | " + " | ".join("Kiểm tra HSD: " + c for c in canh)).strip(" |")
		thieu_gia = _gia_nhan_nhap(pr)
		pr.submit()
		don_du, mon_du = nhan_du.soan_cac_don(phan_du, dong_don, pr.name)
	except Exception:
		frappe.db.rollback(save_point=moc)
		raise
	return {"phieu":pr.name, "canh_bao_han":canh, "thieu_gia":thieu_gia, "don_du":don_du, "mon_du":mon_du}


def doc_nhieu_phieu(phieu):
	"""THUẦN: tham số nhận gộp từ app -> [(tên phiếu, doc, dong)] xếp theo tên.

	Mỗi phần tử: {doc: {doctype, name, modified, ảnh...}, dong: [...]}. Xếp theo
	tên phiếu để hai người nhận gộp chồng nhau luôn khoá phiếu cùng một thứ tự
	(không khoá chéo). Trùng phiếu thì báo, không ghi hai lần."""
	if isinstance(phieu, str):
		try:
			phieu = json.loads(phieu or "[]")
		except (ValueError, TypeError):
			frappe.throw("Dữ liệu các phiếu gửi lên không đọc được, vui lòng thử lại.")
	ra, da = [], set()
	for x in phieu or []:
		doc = (x or {}).get("doc")
		if isinstance(doc, str):
			doc = json.loads(doc or "{}")
		ten = str((doc or {}).get("name") or "").strip()
		if not ten:
			continue
		if ten in da:
			frappe.throw("Phiếu %s bị gửi hai lần. Mở lại màn nhận hàng rồi thử lại." % ten)
		da.add(ten)
		ra.append((ten, doc, (x or {}).get("dong")))
	if not ra:
		frappe.throw("Chưa có phiếu nào có số lượng để nhập kho.")
	ra.sort(key=lambda t: t[0])
	return ra


@frappe.whitelist(methods=["POST"])
def ghi_nhieu_phieu(phieu=None, vuong=None, vuong_ghi=None, gio_ve=None):
	"""v838 (anh Việt chọn hướng A 16/12/2026): nhận một chuyến giao của nhà
	cung cấp gồm nhiều phiếu nháp, xác nhận MỘT lần.

	Số đo 16/11 tới 16/12/2026: 124 phiếu nhập thật ra chỉ là 52 chuyến cùng nhà
	cung cấp cùng ngày, mỗi chuyến thủ kho mở và xác nhận từng phiếu.

	Ghi từng phiếu bằng đúng ghi_phieu_nhap (cùng quyền, cùng kiểm HSD, giá, lô).
	Cả lô chạy trong một điểm lưu: phiếu nào hỏng thì lùi cả lô và báo đúng phiếu
	đó, không để nửa chuyến đã nhập nửa chưa. Gửi lại sau khi mất phản hồi thì
	phiếu đã ghi trả về "da_ghi", không ghi lần hai.

	vuong, vuong_ghi (v1013): vướng của cả chuyến, ghi vào MỘT phiếu để một chuyến
	không đếm thành nhiều lần; ưu tiên phiếu có bao bì."""
	_kiem_quyen()
	ds = doc_nhieu_phieu(phieu)
	if gio_ve == "hoi":
		# Hỏi một lần cho cả chuyến, TRƯỚC khi ghi phiếu nào.
		sl = {k: x["sl"] for _t, _d, dong in ds for k, x in _doc_dong(dong).items()}
		mo = frappe.get_all("Purchase Receipt", filters={"name": ["in", [t for t, _d, _x in ds]], "docstatus": 0}, pluck="name")
		hoi, _luc = _gio_ve([(r, sl[r.name]) for t in mo for r in frappe.get_doc("Purchase Receipt", t).items if r.name in sl], gio_ve)
		if hoi:
			return {"hoi_gio": hoi}
		gio_ve = "sau"
	if vuong or vuong_ghi:
		co = set(frappe.get_all("Purchase Receipt Item", filters={"parent": ["in", [t for t, _d, _x in ds]],
			"item_group": bao_bi.NHOM}, pluck="parent", limit_page_length=0))
		giu = next((d for t, d, _x in ds if t in co), ds[0][1])
		giu[bao_bi.O_VUONG], giu[bao_bi.O_VUONG_GHI] = vuong, vuong_ghi
	moc = "nhan_gop_" + frappe.generate_hash(length=10)
	frappe.db.savepoint(moc)
	ra = []
	ten = ""
	try:
		for ten, doc, dong in ds:
			ra.append(ghi_phieu_nhap(doc, dong, gio_ve))
	except Exception:
		frappe.db.rollback(save_point=moc)
		# Giữ nguyên lớp lỗi gốc (quy ước code), chỉ nói thêm phiếu nào hỏng.
		frappe.msgprint("Chưa nhập kho phiếu nào trong chuyến này vì phiếu %s chưa ghi được. Sửa phiếu đó hoặc để số 0 rồi xác nhận lại." % ten,
			title="Chưa nhập kho", indicator="red")
		raise
	canh, thieu, don_du, mon_du = [], [], [], []
	for r in ra:
		don_du += r.get("don_du") or []
		mon_du += r.get("mon_du") or []
		canh += [c for c in (r.get("canh_bao_han") or []) if c not in canh]
		thieu += [c for c in (r.get("thieu_gia") or []) if c not in thieu]
	return {"phieu": [r.get("phieu") for r in ra], "canh_bao_han": canh, "thieu_gia": thieu,
		"don_du": don_du, "mon_du": mon_du}


def _bu_gui_lai(ten, vao):
	"""Gửi lại lần nhận đã thành phiếu: đủ các ô màn nhận hàng đọc sau khi lưu."""
	don = vao.get("don")
	sau = con_lai_theo_don([don]).get(don) or {}
	return {"dot": len(_lich_su_nhan(don)), "con_lai": flt(sau.get("sl_con")), "so_mon_con": sau.get("so_mon_con") or 0,
		"don_du": nhan_du.don_du_cua_phieu(ten)}


@frappe.whitelist()
@mot_lan("Purchase Receipt", bu=_bu_gui_lai)
def tao_phieu(don, dong=None, anh1=None, anh2=None, scan=None, ghi_chu=None, vuong=None, vuong_ghi=None, gio_ve=None):
	"""Ghi mot phieu nhap kho cho dot giao nay, dung tu DON MUA.

	Khong dung phieu nhap nhap tao san: don giao le ba lan thi phai lam
	phieu ba lan, ma tao san ba ban nhap la de rac. Dung thang ham dung
	phieu cua ERPNext roi ghi de so luong theo so thuc dem.

	So luong con lai TINH LAI O DAY, khong tin con so may khach gui len, va đọc
	dưới khoá của đơn: hai người cùng nhận một đơn thì người sau thấy số mới.
	Dư quá dung sai thì phiếu lấy đúng phần đặt, phần dư chờ Thu mua duyệt (nhan_du.py).
	"""
	_kiem_quyen()
	goc = frappe.get_doc("Purchase Order", don, for_update=True)
	if goc.docstatus != 1:
		frappe.throw("Đơn %s chưa ghi sổ nên chưa nhận hàng được." % don)
	if cint(goc.get("vgb_huy")):
		frappe.throw("Đơn %s đã huỷ, không nhận hàng vào đơn này được." % don)
	if goc.status in ("Closed", "Completed"):
		frappe.throw(
			"Đơn %s đã đóng nên không nhận thêm được. Mở lại đơn rồi thử lại." % don
		)

	nhap = _doc_dong(dong)
	if not nhap:
		frappe.throw("Chưa có dòng nào để nhập kho.")

	# Bang tra phan con lai, doc tu chinh don goc chu khong tu may khach.
	con_lai, ten_mon, dvt = {}, {}, {}
	for r in goc.items:
		c = flt(r.qty) - flt(r.received_qty)
		con_lai[r.name] = c if c > EPS else 0.0
		ten_mon[r.name] = r.item_name or r.item_code
		dvt[r.name] = r.uom or r.stock_uom or ""

	# DUNG SAI GIAO THUA (anh Viet duyet 03/09/2026, SAP goi la
	# over-delivery tolerance). Truoc day nhap qua so con lai la chan thang,
	# nen nha cung cap giao du nua ky la thu kho dung khong lam gi duoc.
	# Nay du trong nguong thi nhan va GHI VET; quá ngưỡng thì tách phần dư (v1053).
	#
	# Nguong tinh tren so DAT cua dong, khong tinh tren phan con lai: don
	# giao lam nhieu dot thi phan con lai cua dot cuoi rat nho, tinh theo no
	# thi du mot hop cung chan.
	nguong = kho_cai_dat.doc()
	dat_dong, da_nhan_dong = {}, {}
	for r in goc.items:
		dat_dong[r.name] = flt(r.qty)
		da_nhan_dong[r.name] = flt(r.received_qty)

	la, phan_du, du_trong_nguong = {}, {}, []
	for khoa, x in nhap.items():
		sl = flt(x.get("sl"))
		if khoa not in con_lai:
			frappe.throw(
				"Dòng hàng gửi lên không thuộc đơn %s. Vui lòng thoát ra mở lại đơn rồi nhập lại." % don
			)
		if sl <= EPS:
			continue
		nhan, du, kq = nhan_du.chia(dat_dong.get(khoa), da_nhan_dong.get(khoa), sl, nguong["dung_sai_thua"])
		if du > EPS:
			phan_du[khoa] = {"sl": du, "hsd": x.get("hsd") or ""}
			if nhan <= EPS:
				continue
			x = dict(x, sl=nhan)
		elif kq["qua"]:
			du_trong_nguong.append(kho_sap.cau_nhan_thua(ten_mon[khoa], kq, dvt[khoa]))
		la[khoa] = x
	if phan_du and not la:
		frappe.throw("Đơn %s đã được nhận đủ ở phiếu khác. Mở lại đơn để xem phiếu vừa ghi; hàng này là "
			"chuyến giao thêm thì báo Thu mua lập đơn mới." % don)
	if not la:
		frappe.throw("Tất cả các dòng đều để 0, chưa có gì để nhập kho.")
	hoi, luc_ve = _gio_ve([(r, la[r.name].get("sl")) for r in goc.items if r.name in la], gio_ve)
	if hoi:
		return {"hoi_gio": hoi}

	# LO VA HAN DUNG (SAP goi la batch va SLED). Mon quan ly theo lo thi
	# khong duoc nhap ma bo trong han dung: lo khong han thi phep lay hang
	# theo han khong con biet lay cai nao truoc. Mon co khai so ngay toi
	# thieu thi han con lai phai du dai.
	hom_nay = getdate(nowdate())
	ma_dong = {r.name: r.item_code for r in goc.items}
	thieu_han, han_ngan = [], []
	for khoa in la:
		ma = ma_dong.get(khoa)
		if not ma:
			continue
		theo_lo = cint(frappe.db.get_value("Item", ma, "has_batch_no") or 0)
		toi_thieu = kho_cai_dat.hsd_toi_thieu_cua(ma, nguong["hsd_toi_thieu_chung"])
		hsd = (la[khoa].get("hsd") or "").strip()
		if not hsd:
			if kho_sap.bat_buoc_han_dung(theo_lo, toi_thieu):
				thieu_han.append(ten_mon[khoa])
			continue
		kq = kho_sap.soat_han_dung(getdate(hsd), hom_nay, toi_thieu)
		if kq.get("con") is not None and kq["con"] < 0:
			kq["dat"] = 0  # quá hạn vẫn cần nhắc khi mức tối thiểu đang là 0
		if not kq["dat"]:
			han_ngan.append(kho_sap.cau_han_dung(ten_mon[khoa], kq))
	canh_bao_han = []
	if thieu_han:
		canh_bao_han.append("Chưa có hạn sử dụng: " + ", ".join(thieu_han))
	if han_ngan:
		canh_bao_han.append("Hạn dùng cần kiểm tra: " + "; ".join(han_ngan))
	if canh_bao_han:
		frappe.msgprint("<br>".join(canh_bao_han), title="Kiểm tra hạn dùng", indicator="orange")

	from erpnext.buying.doctype.purchase_order.purchase_order import (
		make_purchase_receipt,
	)

	pr = make_purchase_receipt(don)
	pr.posting_date = nowdate()
	pr.set_posting_time = 1

	# Ham dung phieu cua ERPNext tu bo cac dong da nhan DU, nen dong nao con
	# thieu thi chac chan co mat. Van kiem lai: neu giua luc thu kho dem hang
	# va luc bam Luu ma nguoi khac vua nhan mat dong do, dong day bien khoi
	# phieu va neu im lang thi minh ghi thieu hang ma khong ai biet.
	co_trong_phieu = {r.get("purchase_order_item") for r in pr.items}
	mat = [ten_mon[k] for k in la if k not in co_trong_phieu]
	if mat:
		frappe.throw(
			"Trong lúc anh chị đang đếm thì %s đã được người khác nhận mất rồi. "
			"Thoát ra mở lại đơn %s để lấy số còn lại mới nhất." % (", ".join(mat), don)
		)

	giu, thieu_gia = [], []
	for r in pr.items:
		khoa = r.get("purchase_order_item")
		if khoa not in la:
			continue
		r.qty = flt(la[khoa].get("sl"))
		r.set(lech_phieu_giao.O_SL_GIAO, flt(la[khoa].get("pg")))
		r.received_qty = r.qty
		r.rejected_qty = 0
		if cint(frappe.db.get_value("Item", r.item_code, "has_batch_no")):
			# Tạo đúng lô mới của lần nhận này, giữ ngày trên nhãn hoặc để trống.
			# Không đặt thuộc tính han_su_dung chưa có trên PR Item rồi hy vọng
			# core tự chuyển nó sang Batch.expiry_date.
			b = frappe.get_doc({"doctype": "Batch", "item": r.item_code,
				"expiry_date": la[khoa].get("hsd") or None})
			b.flags.vgb_hsd_thuc_te = True
			from vagabond.ma_phieu_sx import nho_nguoi_go_lo, dat_ten_lo
			nho_nguoi_go_lo(b); dat_ten_lo(b)
			b.insert(ignore_permissions=True)
			r.batch_no = b.name
			r.serial_and_batch_bundle = None
			r.use_serial_batch_fields = 1
		# Don chua kip khai gia thi van cho nhap kho, nhung phai noi ra chu
		# khong de gia von am tham bang 0.
		if flt(r.rate) <= 0:
			r.allow_zero_valuation_rate = 1
			thieu_gia.append(r.item_name or r.item_code)
		giu.append(r)
	if not giu:
		frappe.throw(
			"Không dựng được dòng nào cho phiếu nhập. Vui lòng thoát ra mở lại đơn rồi thử lại."
		)
	for i, r in enumerate(giu):
		r.idx = i + 1
	pr.set("items", giu)

	if anh1:
		pr.custom_hinh_nhan_hang_1 = anh1
	if anh2:
		pr.custom_hinh_nhan_hang_2 = anh2
	if scan:
		pr.custom_scan_bien_ban = scan
	bao_bi.dat_vuong(pr, vuong, vuong_ghi)

	dot = len(_lich_su_nhan(don)) + 1
	ghi = "Nhận hàng đợt %d theo đơn %s." % (dot, don)
	if (ghi_chu or "").strip():
		ghi += " " + (ghi_chu or "").strip()
	if thieu_gia:
		ghi += " Nhập khi chưa có giá: %s - kế toán bổ sung giá sau." % ", ".join(
			thieu_gia
		)
	if du_trong_nguong:
		ghi += " Nhận dư trong dung sai: %s" % " ".join(du_trong_nguong)
	if canh_bao_han:
		ghi += " " + "; ".join(canh_bao_han) + "."
	pr.remarks = ((pr.get("remarks") or "") + " | " + ghi).strip(" |")
	if luc_ve:
		_dat_gio_ve(pr, luc_ve)

	pr.flags.ignore_permissions = True
	# v609: ghi sổ ngay nên không báo "chờ kho đếm", chỉ báo "đã nhập" ở on_submit.
	pr.flags.vgb_nhap_ngay = True
	pr.insert()
	pr.submit()

	_ghi_vet(
		"Purchase Order",
		don,
		"Nhận hàng đợt %d: phiếu %s, %d món" % (dot, pr.name, len(pr.items)),
	)
	don_du, mon_du = nhan_du.soan_cac_don(
		phan_du, {k: {"don": don, "ten": ten_mon[k], "dvt": dvt[k]} for k in phan_du}, pr.name)
	frappe.db.commit()

	sau = con_lai_theo_don([don]).get(don) or {}
	return {
		"phieu": pr.name,
		"dot": dot,
		"so_mon": len(pr.items),
		"con_lai": flt(sau.get("sl_con")),
		"so_mon_con": sau.get("so_mon_con") or 0,
		"thieu_gia": thieu_gia,
		"nhan_du": du_trong_nguong,
		"don_du": don_du,
		"mon_du": mon_du,
		"canh_bao_han": canh_bao_han,
	}

# ------------------------------------------------- dong phan con lai lai


@frappe.whitelist()
def dong_con_lai(don, ly_do=None):
	"""Nha cung cap bao khong giao nua: dong phan con no cua don.

	KHONG sua so luong dat, KHONG xoa dong nao (QT-20). Chi dat trang thai
	Closed cua ERPNext va ghi vet ai dong, vi sao. Mo lai duoc bat cu luc
	nao, va so lieu cu van nguyen ven de doi chieu voi nha cung cap.
	"""
	_kiem_quyen()
	return dong_phan_con_lai(don, ly_do)


def dong_phan_con_lai(don, ly_do=None, mua_lai=None):
	"""Thân của dong_con_lai, KHÔNG kiểm quyền: nơi gọi tự kiểm (màn nhận hàng
	theo QUYEN_NHAN, Thu mua theo quyen_phan_he, don_mua_cho.huy_phan_chua_giao v930).

	mua_lai (v1045): lựa chọn của Thu mua cho phần thiếu, xem don_mua_cho.O_MUA_LAI. Kho đóng thì để trống;
	đơn từng Không mua lại rồi được mở lại (kể cả trên Desk) cũng không giữ lựa chọn cũ."""
	from vagabond.don_mua_cho import KHONG_MUA_LAI, O_MUA_LAI

	if not (ly_do or "").strip():
		frappe.throw(
			"Phải ghi lý do đóng thì sau này còn biết vì sao đơn này không nhận "
			"đủ. Ví dụ: nhà cung cấp báo hết hàng, hoặc mình đổi sang mua nơi khác."
		)
	d = frappe.get_doc("Purchase Order", don)
	if d.docstatus != 1:
		frappe.throw("Đơn %s chưa ghi sổ nên không có gì để đóng." % don)
	if d.status == "Closed":
		return {"ok": 1, "da_dong_tu_truoc": 1}
	con = (con_lai_theo_don([don]).get(don) or {})
	d.update_status("Closed")
	if mua_lai or d.get(O_MUA_LAI) == KHONG_MUA_LAI:
		frappe.db.set_value("Purchase Order", don, O_MUA_LAI, mua_lai or None, update_modified=False)
	_ghi_vet(
		"Purchase Order",
		don,
		"Đóng phần còn lại (%s đơn vị chưa nhận). Lý do: %s"
		% (_so(con.get("sl_con")), (ly_do or "").strip()),
	)
	frappe.db.commit()
	return {"ok": 1, "con_lai": flt(con.get("sl_con"))}


@frappe.whitelist()
def mo_lai(don, ly_do=None):
	"""Mo lai mot don da dong nham, de nhan tiep."""
	_kiem_quyen()
	d = frappe.get_doc("Purchase Order", don)
	if d.status != "Closed":
		frappe.throw("Đơn %s không ở trạng thái đã đóng." % don)
	d.update_status("Submitted")
	_ghi_vet(
		"Purchase Order",
		don,
		"Mở lại phần còn lại để nhận tiếp. Lý do: %s"
		% ((ly_do or "").strip() or "không ghi"),
	)
	frappe.db.commit()
	return {"ok": 1}
