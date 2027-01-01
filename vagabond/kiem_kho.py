# -*- coding: utf-8 -*-
"""Kiem kho theo diem ban: ton dau, nhap theo dot, da ban, co the ban.

Anh Viet 02/09/2026: *"Trong man kiem banh theo ngay em cho them 2 tab nua
la Kiem banh 9 TCV va tab Kiem banh NVHTN dum anh voi cac truong ton dau,
nhap banh (chia ra cac dot: dot 1, dot 2, dot 3,...), da ban (tu dong bo
realtime tu hoa don ban hang sang), co the ban,... so co the ban nay se
hien thi sang man tinh tien luon ke ben moi mon khi ma thu ngan tim mon de
bam cho khach de biet mon do con hay khong. (Anh se dung man nay luon de
kiem xuat nhap ton cho D1 chu khong dung cai man nhap kho em lam, cho
tien)"*

Khac gi voi bang "Kiem banh ngay" da co
---------------------------------------
Bang cu dem banh cua BEP theo NGAY GIAO, nguon so la don Pancake. No tra
loi cau "hom nay con nhan duoc bao nhieu don nua".

Bang nay dem banh TRONG TU cua MOT QUAY, nguon so la hoa don ban ra tai
chinh quay do. No tra loi cau "ngay luc nay tren quay con bao nhieu cai".
Hai cau hoi khac nhau nen hai bang khong tron vao nhau duoc.

Ba dieu phai giu
----------------
1. Cot "da ban" KHONG SUA TAY. May doc thang tu hoa don ban ra cua dung
   quay do trong dung ngay do. Mo cua cho sua tay la mo cua cho lech.
2. Hoa don con NHAP (docstatus 0) van tinh la da ban. Thu ngan bam mon cho
   khach la cai banh do roi khoi tu, ke toan chua ghi so khong lam no quay
   lai. Cung mot le voi bai hoc v377.
3. Ton dau ngay mai lay theo SO KIEM TAY neu co nguoi kiem, khong co thi
   lay so may tinh. Nguoi dem tu bao gio cung dung hon phep tru.

Vi sao khong lam bang doctype kiem ke cua ERPNext
-------------------------------------------------
Kiem ke ERPNext ghi thang vao so cai kho va can quyen Stock Manager, moi
lan luu la mot but toan. Bang nay la so tay cua quay, sales bam tren dien
thoai vai chuc lan mot ngay. Hai muc dich khac han nhau. Muon dua so nay
vao so cai thi van phai qua phieu kiem ke that, va do la viec rieng.
"""

import json

import frappe
from frappe.utils import add_days, cint, flt, getdate, now_datetime

from vagabond import kiem_cuoi_ngay_thuan

DT = "Vagabond Kiem Kho Diem"
DT_DONG = "Vagabond Kiem Kho Dong"

SO_DOT = 6
O_NHAP = tuple("nhap_%d" % i for i in range(1, SO_DOT + 1))

# Cot nguoi duoc sua tay. "da ban", "co the ban", "lech" khong nam trong
# day - do la ca ly do bang nay ton tai.
SUA_DUOC = frozenset(("ton_dau", "hong", "dieu_chinh", "kiem_tay", "ghi_chu")) | frozenset(O_NHAP)

TT_BAN = "Dang ban"
TT_CHOT = "Da chot"

# Ma may TU THEM vao bang khi thay co ban ra. Chi banh, vi neu tu them ca
# ca phe, tra, topping thi bang cua mot quay dai vai tram dong va khong ai
# doc noi. Nhung thu khac van THEM TAY duoc, va them roi thi may van dem.
TIEN_TO_TU_THEM = ("BAWC", "BAWS", "BANU", "BAEN", "BACF", "BASS")

QUYEN_SUA = {"System Manager", "Accounts Manager", "Sales Manager"}


# ----------------------------------------------------------- phan THUAN
# Khong cham Frappe, kiem thu duoc tren may CI tay khong.

def la_banh(ma):
	"""Ma nay co phai loai may tu dua vao bang khong. THUAN."""
	return str(ma or "").strip().upper().startswith(TIEN_TO_TU_THEM)


def ten_phieu(diem, ngay):
	"""Ten phieu cua mot diem trong mot ngay. THUAN."""
	return "KKD-%s-%s" % (str(diem or "").strip().upper(), ngay)


def tong_nhap(o):
	"""Cong sau dot nhap lai. THUAN. Nhan dict hoac doc row."""
	t = 0
	for k in O_NHAP:
		t += cint((o.get(k) if hasattr(o, "get") else getattr(o, k, 0)) or 0)
	return t


def tinh_co_the_ban(ton_dau, nhap, da_ban, hong, dieu_chinh):
	"""Con lai tren quay. THUAN.

	Khong ep ve khong: so am la dau hieu co cai da ban ma khong ai ghi
	nhap, va do chinh la thu can nhin thay chu khong phai thu can giau.
	"""
	return cint(ton_dau) + cint(nhap) - cint(da_ban) - cint(hong) + cint(dieu_chinh)


def tinh_lech(kiem_tay, co_kiem, co_the_ban):
	"""Kiem tay tru so may. THUAN. Chua ai kiem thi tra 0."""
	if not co_kiem:
		return 0
	return cint(kiem_tay) - cint(co_the_ban)


def sau_dem(o, ban=None):
	"""Số bán ra SAU lúc đếm của dòng này. THUẦN. Dòng chưa đếm, hay đếm trước bản v1200 (không ghi giờ), trả 0.

	Đếm xong quầy vẫn bán tiếp: phần này không làm món thành lệch, và phải trừ khỏi số chuyển sang ngày mai."""
	from vagabond.kiem_cuoi_ngay_thuan import ban_sau_dem

	lay = (lambda k: o.get(k) if hasattr(o, "get") else getattr(o, k, None))
	if not _co_kiem(o) or not lay("dem_luc"):
		return 0
	return ban_sau_dem(lay("da_ban") if ban is None else ban, lay("ban_luc_dem"))


def ton_sang_mai(o):
	"""Tồn đầu ngày mai của một dòng. MỘT chỗ cho cả chốt ngày và lúc mở bảng ngày mới. THUẦN."""
	lay = (lambda k: o.get(k) if hasattr(o, "get") else getattr(o, k, None))
	return con_lai_ngay_mai(cint(lay("kiem_tay")) - sau_dem(o), _co_kiem(o), lay("co_the_ban"))


def dot_ke_tiep(o):
	"""Dot nhap trong dau tien, 0 neu sau dot da day. THUAN."""
	for i, k in enumerate(O_NHAP, start=1):
		if not cint((o.get(k) if hasattr(o, "get") else getattr(o, k, 0)) or 0):
			return i
	return 0


def dang_theo_doi(o):
	"""Dong nay da co ai khai so chua. THUAN.

	Dong may TU THEM vi thay co ban ra ma chua ai khai ton dau, chua ai ghi
	dot nhap nao, thi KHONG phai la dong dang theo doi ton. Con lai cua no
	la mot so am vo nghia (bang dung so da ban), va man tinh tien ma ve chip
	"het" cho nhung dong do la chan ban ca tu banh trong ngay dau bat bang.

	Co nguoi cham vao mot o bat ky la tu do tro di dong duoc theo doi that.
	"""
	lay = (lambda k: (o.get(k) if hasattr(o, "get") else getattr(o, k, 0)) or 0)
	if cint(lay("theo_doi")):
		return True
	# Luoi do cho phieu dung truoc khi co co `theo_doi`: co so khai la co
	# theo doi. Khong co luoi nay thi cac phieu cua ngay 02/09 mat chip.
	return bool(cint(lay("ton_dau")) or tong_nhap(o) or cint(lay("hong")) or cint(lay("dieu_chinh")))


# Ma banh si khong len web ban le (anh Viet 10/08/2026, ap cho ca tab In store).
TIEN_TO_KHONG_LEN_WEB = ("BAWS",)


# v642 (anh Việt 06/11/2026): bánh còn ĐÚNG 1 cái thì không bày lên web (tab Tại
# quầy, gọi món tại bàn): cái cuối cùng dễ bị bán cùng lúc ở quầy hay kênh khác
# (Grab, Pancake), khách web đặt rồi mới biết hết. Còn từ 2 trở lên mới bày.
TON_AN_WEB = 1


def dong_len_web(cac_dong, ban, tat=None):
	"""Nhung dong cua mot quay duoc bay len tab In store. THUAN.

	cac_dong: dict/row cua bang kiem kho;  ban: {ma: da ban};  tat: {ma: {"tat"}}.
	Tra [(ma, con)] chi cho dong DANG THEO DOI, con > 0, khong phai banh si,
	khong bi cong tac tay tat. Ba hang rao nay phai giu:
	  - dong chua ai khai thi khong bay (cung le voi man tinh tien),
	  - con <= TON_AN_WEB (1) thi khong bay: khach chi can biet cai gi CON, va
	    cai cuoi cung de quay ban, tranh hai kenh cung ban (v642),
	  - cong tac tay bat len la an, du so con duong.
	"""
	ra = []
	lay = (lambda o, k: (o.get(k) if hasattr(o, "get") else getattr(o, k, 0)) or 0)
	for r in cac_dong or []:
		ma = str(lay(r, "ma_hang") or "").strip()
		if not ma or ma.upper().startswith(TIEN_TO_KHONG_LEN_WEB):
			continue
		if not dang_theo_doi(r):
			continue
		if ((tat or {}).get(ma) or {}).get("tat"):
			continue
		con = tinh_co_the_ban(
			lay(r, "ton_dau"), tong_nhap(r), (ban or {}).get(ma) or 0,
			lay(r, "hong"), lay(r, "dieu_chinh"),
		)
		if con > TON_AN_WEB:
			ra.append((ma, con))
	return ra


# Giờ sớm nhất trong ngày được phép chốt sổ. Anh Việt 03/09/2026: ngày
# 02/09 quầy District 1 bấm Chốt ngày lúc giữa buổi, bảng khoá cứng, sales
# không nhập tiếp được và số đã chạy sang tồn đầu hôm sau.
GIO_CHOT_SOM_NHAT = 17


def chot_som(gio, gio_som_nhat=GIO_CHOT_SOM_NHAT):
	"""Bấm chốt vào giờ này có phải là sớm bất thường không. THUẦN.

	Không CHẶN, chỉ để màn hình hỏi lại cho chắc. Chặn cứng theo giờ là sai:
	có ngày tiệm đóng sớm, có ngày kiểm sổ lúc trưa vì đổi ca. Cái sai của
	bản trước không phải là thiếu hàng rào giờ, mà là bấm nhầm rồi KHÔNG MỞ
	LẠI ĐƯỢC - xem `mo_lai`.
	"""
	try:
		g = int(gio)
	except (TypeError, ValueError):
		return False
	return 0 <= g < int(gio_som_nhat)


# Anh Việt chọn 31/12/2026: hai quầy đều ghi đủ mà không lệch món nào, vì số Còn nằm sẵn trên bảng.
GIO_AN_CON = 20
# NVHTN chốt ngày trước 20:00 (31/12/2026 chốt 19:59) nên mốc chung không chạm tới.
GIO_AN_RIENG = {"NVHTN": 18}
# Số đếm ghi trước giờ này không phải số tủ cuối ngày: 31/12/2026 một quầy ghi gần đủ món từ sáng rồi chốt luôn.
GIO_DEM_CUOI_NGAY = 18
# Đã bán đi cùng số Còn: các ô kia quầy tự gõ, để lại Đã bán là cộng trừ ra đúng số Còn.
O_AN = ("co_the_ban", "da_ban")


def gio_an(diem):
	"""Giờ bắt đầu giấu số Còn của một quầy. THUẦN."""
	return GIO_AN_RIENG.get(str(diem or "").strip().upper(), GIO_AN_CON)


def co_so_quay(o):
	"""Dòng này có số nào ngoài lần đếm không. THUẦN."""
	return any(cint(o.get(k)) for k in ("ton_dau", "da_ban", "hong", "dieu_chinh")) or bool(tong_nhap(o))


def dem_som(o, ngay, bay_gio):
	"""Giờ đếm "HH:MM" nếu món đếm trước 18:00 mà nay đã tới giờ đếm cuối ngày, còn lại trả "". THUẦN.

	Chỉ xét phiếu của hôm nay: phiếu ngày cũ mà mời đếm lại là lấy số tủ hôm nay ghi vào hôm qua."""
	ngay, luc = str(ngay)[:10], str(o.get("dem_luc") or "")
	if not _co_kiem(o) or not luc or str(bay_gio)[:10] != ngay or bay_gio.hour < GIO_DEM_CUOI_NGAY:
		return ""
	if luc[:16] >= "%s %02d:00" % (ngay, GIO_DEM_CUOI_NGAY) or not (co_so_quay(o) or cint(o.get("kiem_tay"))):
		return ""
	return luc[11:16]


def cau_dem_lai(ten):
	"""Câu nhắc lúc chốt khi có món đếm từ sớm, không có món nào thì trả "". ten: tên các món. THUẦN."""
	if not ten:
		return ""
	con = len(ten) - 3
	return "%d món đếm trước %d:00, chưa đếm lại: %s%s. Vẫn chốt thì tồn ngày mai tính theo số đếm đó. Bấm OK để chốt, bấm Huỷ để đếm lại." % (
		len(ten), GIO_DEM_CUOI_NGAY, ", ".join(ten[:3]), " và %d món khác" % con if con > 0 else "")


def nhac_dem_lai(doc):
	"""Câu nhắc của cả phiếu. Hộp hỏi trước khi chốt (phieu_dem) và chot() cùng gọi hàm này."""
	bay_gio = now_datetime()
	som = [r for r in doc.dong if dem_som(r, doc.ngay, bay_gio)]
	ten = _ten_hang([r.ma_hang for r in som]) if som else {}
	return cau_dem_lai([ten.get(r.ma_hang) or r.ten_banh or r.ma_hang for r in som])


def an_con(o, ngay, bay_gio, da_chot=False, gio=GIO_AN_CON):
	"""Món này có phải giấu số Còn ở Kiểm bánh không. THUẦN.

	Từ 20:00 (quầy có giờ riêng: gio_an) của ngày trên phiếu tới khi đếm món đó. Đếm từ trước 18:00 thì
	phải đếm lại, không thì cả tối vẫn nhìn số Còn mà chốt. Phiếu ngày cũ mở lại cũng giấu. Phiếu đã chốt thì
	hết ngày mới cho xem, để không ai chốt, nhìn số rồi mở lại mà ghi. Món không có số nào thì không cần đếm."""
	if _co_kiem(o) and not dem_som(o, ngay, bay_gio):
		return False
	ngay, hom_nay = str(ngay)[:10], str(bay_gio)[:10]
	if hom_nay < ngay or (hom_nay == ngay and bay_gio.hour < gio) or (da_chot and hom_nay > ngay):
		return False
	return bool(_co_kiem(o) or co_so_quay(o))


def an_con_phieu(r, doc, bay_gio):
	"""an_con theo đúng giờ của quầy và trạng thái phiếu. Mọi chỗ trả số ra màn gọi hàm này."""
	return an_con(r, doc.ngay, bay_gio, doc.tinh_trang == TT_CHOT, gio_an(doc.diem))


def ma_an_con(diem, ngay):
	"""Mã đang giấu số Còn của một quầy, cho khối khác trên cùng màn Kiểm bánh (Món trên sàn)."""
	bay_gio = now_datetime()
	if str(bay_gio)[:10] == str(ngay)[:10] and bay_gio.hour < gio_an(diem):
		return set()
	ten = ten_phieu(diem, getdate(ngay))
	if not frappe.db.exists(DT, ten):
		return set()
	doc = frappe.get_doc(DT, ten)
	return {r.ma_hang for r in doc.dong if an_con_phieu(r, doc, bay_gio)}


def con_lai_ngay_mai(kiem_tay, co_kiem, co_the_ban):
	"""So chay sang ton dau ngay mai. THUAN.

	Co nguoi dem tu thi lay so nguoi dem. Nguoi dem bao gio cung dung hon
	phep tru, vi phep tru khong biet cai banh roi xuong san.
	"""
	so = cint(kiem_tay) if co_kiem else cint(co_the_ban)
	return max(0, so)


# ------------------------------------------------------ phan cham Frappe

def _diem_co_quay():
	"""Cac diem ban co quay that, theo thu tu cau hinh."""
	from vagabond import diem_ban

	return [d for d in diem_ban.ds(chi_bat=True) if d["quay"]]


def _kiem_diem(diem):
	ma = str(diem or "").strip().upper()
	for d in _diem_co_quay():
		if d["ma"] == ma:
			return d
	frappe.throw("Điểm bán %s không có quầy bán trực tiếp." % (ma or "(trống)"))


def vai_sua():
	"""Các vai ghi được bảng của quầy. MỘT nguồn cho chỗ chặn ghi và chỗ giao việc đếm."""
	from vagabond.vai_cua_hang import VAI_QLCH

	return QUYEN_SUA | {VAI_QLCH}


def _duoc_sua():
	return bool(set(frappe.get_roles()) & vai_sua())


def _chan_neu_khong_duoc_sua():
	if not _duoc_sua():
		frappe.throw("Anh chị không có quyền sửa bảng kiểm kho.")


def da_ban(diem, ngay):
	"""{ma_hang: so luong} ban ra tai quay nay trong ngay nay.

	docstatus < 2 - bill con NHAP van tinh, xem dieu 2 dau tep.
	vgb_huy = 0   - bill da huy tra hang ve tu.
	vgb_tam_tinh  - phieu tam tinh chua phai ban, khong tru.
	Ngay: theo ngay ban tai quay (ngay_ban.dk_sql), khong theo ngay ghi so,
	de bill doi ngay khi duyet hang tang khong bi dem hai lan (v573).
	"""
	from vagabond import ngay_ban

	try:
		r = frappe.db.sql(
			"""select sii.item_code as ma, sum(sii.qty) as sl
			from `tabSales Invoice Item` sii
			join `tabSales Invoice` si on si.name = sii.parent
			where si.docstatus < 2
			  and ifnull(si.vgb_huy, 0) = 0
			  and ifnull(si.vgb_tam_tinh, 0) = 0
			  and ifnull(si.vgb_quay, '') = %(quay)s
			  and """ + ngay_ban.dk_sql("si") + """
			group by sii.item_code""",
			{"quay": str(diem or "").strip().upper(), "ngay": getdate(ngay)},
			as_dict=True,
		)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "kiem_kho: dem da ban loi")
		return {}
	ra = {}
	for d in r:
		ma = str(d.get("ma") or "").strip()
		if not ma:
			continue
		ra[ma] = ra.get(ma, 0) + cint(d.get("sl"))
	return ra


def _ho_so_hang(ds_ma):
	"""{ma: {"ten", "hinh"}} cho một loạt mã, đọc một lượt.

	Ảnh đi cùng dòng dữ liệu chứ không để màn hình đi hỏi thêm một vòng.
	Anh Việt 29/08/2026: *"chỗ tên món phải đi kèm ảnh món cho dễ nhận
	dạng, cái này phải làm ở backend"*, và nhắc lại 02/09/2026 khi ô tìm mã
	của bảng kiểm kho ra tên trơ không ảnh.

	Món chưa có ảnh thì để TRỐNG, màn hình vẽ ô rỗng. Không lấy chữ cái đầu
	tên món thay ảnh - quy tắc thường trực từ 01/09/2026.
	"""
	ds_ma = sorted({str(m).strip() for m in (ds_ma or []) if str(m).strip()})
	ra = {}
	for i in range(0, len(ds_ma), 200):
		try:
			r = frappe.get_all(
				"Item", filters={"name": ["in", ds_ma[i:i + 200]]},
				fields=["name", "item_name", "image"],
				limit_page_length=0, ignore_permissions=True,
			)
		except Exception:
			continue
		for d in r:
			ra[d["name"]] = {
				"ten": d.get("item_name") or d["name"],
				"hinh": d.get("image") or "",
			}
	return ra


def _ten_hang(ds_ma):
	return {m: o["ten"] for m, o in _ho_so_hang(ds_ma).items()}


def _phieu_truoc(diem, ngay):
	"""Phieu cua ngay lien truoc, de keo ton dau sang."""
	ma = ten_phieu(diem, add_days(getdate(ngay), -1))
	if frappe.db.exists(DT, ma):
		return frappe.get_doc(DT, ma)
	return None


def _lay_hoac_tao(diem, ngay):
	d = _kiem_diem(diem)
	ngay = getdate(ngay)
	ma = ten_phieu(d["ma"], ngay)
	if frappe.db.exists(DT, ma):
		return frappe.get_doc(DT, ma)
	doc = frappe.new_doc(DT)
	doc.diem = d["ma"]
	doc.ngay = ngay
	doc.tinh_trang = TT_BAN
	cu = _phieu_truoc(d["ma"], ngay)
	if cu:
		for r in cu.dong:
			ton = ton_sang_mai(r)
			if not ton and not la_banh(r.ma_hang):
				# Mon them tay ma het sach thi khong keo sang, de bang
				# ngay moi khong dai them vi nhung dong bang khong.
				continue
			doc.append("dong", {
				"ma_hang": r.ma_hang, "ten_banh": r.ten_banh, "ton_dau": ton,
				"theo_doi": 1 if dang_theo_doi(r) else 0,
			})
	doc.insert(ignore_permissions=True)
	frappe.db.commit()
	return doc


def _co_kiem(r):
	"""Dong nay da co nguoi dem tay chua.

	Khong the lay "kiem_tay > 0" lam dau hieu: dem duoc con SO KHONG cung
	la mot ket qua dem, va do la ket qua hay gap nhat cuoi ngay. Nen giu
	rieng mot co `da_kiem`.
	"""
	return 1 if cint(r.get("da_kiem") if hasattr(r, "get") else getattr(r, "da_kiem", 0) or 0) else 0


def _tinh_lai(doc, ban=None):
	"""Do lai cot may cho ca phieu. Tra ve True neu co gi doi."""
	if ban is None:
		ban = da_ban(doc.diem, doc.ngay)
	doi = False
	co = {r.ma_hang for r in doc.dong}
	# Ban ra ma khong co dong -> them dong, khong duoc de mat so da ban.
	thieu = [m for m in ban if m not in co and la_banh(m)]
	if thieu:
		ten = _ten_hang(thieu)
		for m in sorted(thieu):
			doc.append("dong", {"ma_hang": m, "ten_banh": ten.get(m) or m})
			doi = True
	for r in doc.dong:
		db = cint(ban.get(r.ma_hang) or 0)
		ctb = tinh_co_the_ban(r.ton_dau, tong_nhap(r), db, r.hong, r.dieu_chinh)
		# Số máy tại lúc đếm: bán tiếp sau khi đếm không làm món thành lệch.
		lc = tinh_lech(r.kiem_tay, _co_kiem(r), ctb + sau_dem(r, db))
		if cint(r.da_ban) != db or cint(r.co_the_ban) != ctb or cint(r.lech) != lc:
			r.da_ban, r.co_the_ban, r.lech = db, ctb, lc
			doi = True
	return doi


def _luu_may(doc, ban=None):
	"""Cap nhat cot may roi ghi xuong, chi ghi khi that su co doi."""
	if doc.tinh_trang == TT_CHOT:
		return doc
	if _tinh_lai(doc, ban):
		doc.save(ignore_permissions=True)
		frappe.db.commit()
	return doc


def _ra_dong(r, doc):
	"""Một dòng cho màn Kiểm bánh. Món đang giấu số Còn thì số đó không rời máy chủ."""
	o, bay_gio = _ra_so(r), now_datetime()
	o["an_con"] = 1 if an_con_phieu(r, doc, bay_gio) else 0
	if o["an_con"]:
		o.update({k: None for k in O_AN})
		if o["da_kiem"]:
			# Số đếm cũ trừ phần bán sau đó cũng ra số Còn: giấu luôn, chỉ để lại giờ đếm.
			o.update(kiem_tay=0, da_kiem=0, lech=0, sau_dem=0, ly_do="", dem_luc="", dem_som=dem_som(r, doc.ngay, bay_gio))
	return o


def _ra_so(r):
	return {
		"ma_hang": r.ma_hang,
		"ten_banh": r.ten_banh or r.ma_hang,
		"ton_dau": cint(r.ton_dau),
		"nhap": [cint(r.get(k) or 0) for k in O_NHAP],
		"tong_nhap": tong_nhap(r),
		"da_ban": cint(r.da_ban),
		"hong": cint(r.hong),
		"dieu_chinh": cint(r.dieu_chinh),
		"co_the_ban": cint(r.co_the_ban),
		"kiem_tay": cint(r.kiem_tay),
		"da_kiem": _co_kiem(r),
		"theo_doi": 1 if dang_theo_doi(r) else 0,
		"lech": cint(r.lech),
		"ghi_chu": r.ghi_chu or "",
		"dem_luc": str(r.get("dem_luc") or "")[11:16],
		"sau_dem": sau_dem(r),
		"ly_do": r.get("ly_do_lech") or "",
		# Ô đợt nào lấy số từ Nhận bánh (v1200), để màn ghi nhãn cho quầy khỏi gõ lại.
		"tu_nhan": sorted(kiem_cuoi_ngay_thuan.doc_noi(r.get("nguon_nhap"))["o"]),
	}


@frappe.whitelist()
def diem_ds():
	"""Cac tab diem ban cho man hinh. Mo them chi nhanh la co tab moi."""
	return [
		{"ma": d["ma"], "ten": d["ten_ngan"] or d["ten"], "phu": d["phu"] or d["dia_chi"]}
		for d in _diem_co_quay()
	]


def _noi_nhan_banh(doc):
	"""v1200: đợt bên Nhận bánh tự vào đợt nhập. Hỏng thì bảng vẫn mở với số đang có."""
	from vagabond import kiem_cuoi_ngay

	try:
		if kiem_cuoi_ngay.dong_bo_nhan(doc.diem, doc.ngay):
			return frappe.get_doc(DT, doc.name)
	except Exception:
		frappe.db.rollback()
		frappe.log_error(frappe.get_traceback(), "kiem_kho: noi Nhan banh loi")
		return frappe.get_doc(DT, doc.name)
	return doc


def _cho_tra_loi(doc):
	from vagabond import kiem_cuoi_ngay

	try:
		return kiem_cuoi_ngay.cho_tra_loi(doc)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "kiem_kho: doc dot nhan cho tra loi")
		return {}


@frappe.whitelist()
def bang(diem, ngay=None):
	"""Bang kiem kho cua mot diem trong mot ngay, cot may da do lai."""
	ngay = getdate(ngay) if ngay else getdate()
	doc = _lay_hoac_tao(diem, ngay)
	doc = _noi_nhan_banh(doc)
	doc = _luu_may(doc)
	# Ten va anh doc THANG tu danh muc Hang hoa moi lan mo bang, khong luu
	# lai trong dong. Ten luu trong dong la ten luc them ma, doi ten mon
	# ben danh muc thi bang nay con giu ten cu - dung cai bay dang lam man
	# Ke hoach san xuat hien "Nuoc, ml" cho mot mon da doi ten tu lau.
	ho_so = _ho_so_hang([r.ma_hang for r in doc.dong])
	cho = _cho_tra_loi(doc)
	dong = []
	for r in sorted(doc.dong, key=lambda x: str(x.ma_hang or "")):
		o = _ra_dong(r, doc)
		h = ho_so.get(r.ma_hang) or {}
		o["ten_banh"] = h.get("ten") or o["ten_banh"]
		o["hinh"] = h.get("hinh") or ""
		if cho.get(r.ma_hang):
			o["cho_tra_loi"] = cho[r.ma_hang]
		dong.append(o)
	return {
		"diem": doc.diem,
		"ngay": str(doc.ngay),
		"tinh_trang": doc.tinh_trang,
		"chot_luc": str(doc.chot_luc or ""),
		"sua_duoc": 1 if (_duoc_sua() and doc.tinh_trang != TT_CHOT) else 0,
		"so_dot": SO_DOT,
		"ghi_chu": doc.ghi_chu or "",
		"dong": dong,
		"do_uong": _do_uong_bang(doc.diem, doc.ngay),
		# Công tắc bán web của đồ uống chỉ cho ngày hôm nay (tắt tới hết ngày),
		# không phụ thuộc bảng đã chốt hay chưa.
		"sua_web": 1 if (_duoc_sua() and getdate(doc.ngay) == getdate()) else 0,
	}


def _do_uong_bang(diem, ngay):
	"""Mục "Đồ uống" của bảng (v638, anh Việt 04/11/2026): TOÀN BỘ món nước đang
	dùng, là hàng bán, có giá ở điểm này. Không đếm số, không thành dòng của
	bảng (đồ uống pha theo ly); chỉ có công tắc Bán trên web của hôm đang xem.
	Lỗi đọc thì mục rỗng, bảng bánh vẫn mở được."""
	from vagabond import goi_mon_ban

	try:
		return [
			{"ma_hang": x["ma"], "ten": x["ten"], "hinh": x["anh"], "gia": x["gia"], "nhom": x["nhom_goc"],
				"ban_web": x["ban_web"], "den_ngay": x["den_ngay"]}
			for x in goi_mon_ban.do_uong_cua_diem(diem, ngay)
		]
	except Exception:
		frappe.log_error(frappe.get_traceback(), "kiem_kho: muc do uong loi")
		return []


@frappe.whitelist(methods=["POST"])
def ban_web_do_uong(diem=None, ma_hang=None, bat=1, ngay=None):
	"""Công tắc "Bán trên web" của một đồ uống trên bảng kiểm kho.

	Tắt dùng ĐÚNG cơ chế tat_ban_web có sẵn (ô ngày trên mặt hàng): tắt tới hết
	ngày đang xem, sáng hôm sau tự bán lại. Ô đó đặt trên mặt hàng nên tắt là
	tắt ở mọi quầy, màn hình nói rõ điều này."""
	from vagabond import goi_mon_ban, tat_ban_web

	_chan_neu_khong_duoc_sua()
	_kiem_diem(diem)
	ma = str(ma_hang or "").strip()
	nhom = frappe.db.get_value("Item", ma, "item_group") if ma else None
	if not nhom or not goi_mon_ban.la_do_uong(nhom):
		frappe.throw("Mã %s không phải đồ uống của quầy." % (ma or "(trống)"))
	return tat_ban_web.ghi(ma, 0 if cint(bat) else 1, str(getdate(ngay)) if ngay else None)


@frappe.whitelist()
def luu_o(diem, ngay, ma_hang, truong, gia_tri):
	"""Sua mot o tren dien thoai."""
	_chan_neu_khong_duoc_sua()
	truong = str(truong or "").strip()
	if truong not in SUA_DUOC:
		frappe.throw("Cột này máy tự tính, không sửa tay được.")
	doc = _lay_hoac_tao(diem, ngay)
	if doc.tinh_trang == TT_CHOT:
		frappe.throw("Ngày này đã chốt sổ, không sửa nữa.")
	dem_lai = False
	for r in doc.dong:
		if r.ma_hang != ma_hang:
			continue
		if truong == "ghi_chu":
			r.ghi_chu = str(gia_tri or "")[:500]
		elif truong == "kiem_tay":
			# Chuoi rong nghia la xoa lan dem, khong phai dem duoc khong.
			# v1200: đi chung một đường với tấm Đếm bánh, để có giờ đếm và số đã bán lúc đếm.
			from vagabond import kiem_cuoi_ngay

			_tinh_lai(doc)
			kiem_cuoi_ngay.ghi_dem_quay(r, None if str(gia_tri or "").strip() == "" else max(0, cint(gia_tri)))
		elif truong == "dieu_chinh":
			r.dieu_chinh = cint(gia_tri)  # cot nay duoc am, do la nghia cua no
		else:
			vao = cint(r.ton_dau) + tong_nhap(r)
			r.set(truong, max(0, cint(gia_tri)))
			if truong != "hong":
				from vagabond import kiem_cuoi_ngay

				dem_lai = kiem_cuoi_ngay.bo_dem_cu_quay(r, vao)
			if truong in O_NHAP and r.get("nguon_nhap"):
				# Quầy tự sửa ô đang lấy từ Nhận bánh: theo số tay, máy thôi kéo lại.
				r.nguon_nhap = json.dumps(kiem_cuoi_ngay_thuan.go_noi(
					kiem_cuoi_ngay_thuan.doc_noi(r.get("nguon_nhap")), truong))
		# Co nguoi cham vao dong nay, tu day tro di no duoc theo doi that.
		r.theo_doi = 1
		_tinh_lai(doc)
		doc.save(ignore_permissions=True)
		frappe.db.commit()
		return dict(_ra_dong([x for x in doc.dong if x.ma_hang == ma_hang][0], doc), dem_lai=1 if dem_lai else 0)
	frappe.throw("Không thấy mã %s trong bảng." % ma_hang)


@frappe.whitelist()
def them_dong(diem, ngay, ma_hang):
	"""Them mot ma vao bang cua ngay dang xem."""
	_chan_neu_khong_duoc_sua()
	ma_hang = str(ma_hang or "").strip()
	if not ma_hang:
		frappe.throw("Thiếu mã hàng.")
	if not frappe.db.exists("Item", ma_hang):
		frappe.throw("Không có mã %s trong danh mục Hàng hoá." % ma_hang)
	doc = _lay_hoac_tao(diem, ngay)
	if doc.tinh_trang == TT_CHOT:
		frappe.throw("Ngày này đã chốt sổ, không thêm dòng nữa.")
	if any(r.ma_hang == ma_hang for r in doc.dong):
		frappe.throw("Mã này đã có trong bảng.")
	# Them tay la mot quyet dinh cua nguoi, nen dong nay theo doi ngay.
	doc.append("dong", {
		"ma_hang": ma_hang, "theo_doi": 1,
		"ten_banh": _ten_hang([ma_hang]).get(ma_hang) or ma_hang,
	})
	_tinh_lai(doc)
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	return {"ok": 1}


@frappe.whitelist()
def xoa_dong(diem, ngay, ma_hang):
	"""Go mot dong go nham - chi khi dong do trang tron."""
	_chan_neu_khong_duoc_sua()
	doc = _lay_hoac_tao(diem, ngay)
	if doc.tinh_trang == TT_CHOT:
		frappe.throw("Ngày này đã chốt sổ, không xoá dòng nữa.")
	for r in doc.dong:
		if r.ma_hang != ma_hang:
			continue
		if cint(r.ton_dau) or tong_nhap(r) or cint(r.da_ban) or cint(r.hong) or cint(r.dieu_chinh):
			frappe.throw("Mã %s đang có số, không xoá được. Xoá số về 0 trước đã." % ma_hang)
		doc.remove(r)
		doc.save(ignore_permissions=True)
		frappe.db.commit()
		return {"ok": 1}
	frappe.throw("Không thấy mã %s trong bảng." % ma_hang)


@frappe.whitelist()
def tim_mon(diem=None, tu_khoa="", ngay=None):
	"""Tim ma de them tay vao bang. Bo qua nhung ma da co trong bang."""
	tu = str(tu_khoa or "").strip()
	if len(tu) < 2:
		return []
	da_co = set()
	try:
		doc = _lay_hoac_tao(diem, ngay) if diem else None
		if doc:
			da_co = {r.ma_hang for r in doc.dong}
	except Exception:
		da_co = set()
	try:
		from vagabond import tim_kiem

		r = frappe.get_all(
			"Item",
			# v583: tim theo tung tu, bo dau, bo dau cau (tim_kiem.py).
			filters=tim_kiem.them_loc({"disabled": 0}, "Item", tu, ["name", "item_name"]),
			fields=["name", "item_name", "image"], limit_page_length=30, ignore_permissions=True,
		)
	except Exception:
		return []
	return [
		{
			"ma_hang": d["name"],
			"ten_banh": d.get("item_name") or d["name"],
			"hinh": d.get("image") or "",
		}
		for d in r if d["name"] not in da_co
	]


@frappe.whitelist()
def chot(diem, ngay=None, dong_y_som=0):
	"""Chot so cuoi ngay. So con lai chay sang ton dau ngay mai.

	Bấm chốt sớm hơn giờ đóng cửa thì máy HỎI LẠI một lần chứ không chặn:
	trả về `hoi_lai` kèm câu hỏi, màn hình hiện lên, người bấm đồng ý thì
	gọi lại kèm `dong_y_som`. Xem `chot_som`.
	Món đếm từ trước 18:00 chưa đếm lại thì cũng hỏi một lần như vậy (`dem_som`), cùng cờ đồng ý.
	Màn Kiểm bánh đã nhắc trong hộp hỏi đầu (DEM_BANH.hoiChot) thì gửi sẵn cờ, không hỏi lần hai.
	"""
	_chan_neu_khong_duoc_sua()
	ngay = getdate(ngay) if ngay else getdate()
	doc = _lay_hoac_tao(diem, ngay)
	if doc.tinh_trang == TT_CHOT:
		frappe.throw("Ngày %s đã chốt rồi." % ngay)

	hom_nay = getdate()
	if ngay == hom_nay and not cint(dong_y_som) \
			and chot_som(now_datetime().hour):
		return {
			"hoi_lai": 1,
			"cau_hoi": (
				"Bây giờ mới %dh, chưa tới giờ đóng cửa. Chốt sổ bây giờ là "
				"khoá bảng hôm nay, cả ca sau không nhập thêm được nữa.\n\n"
				"Vẫn chốt chứ?" % now_datetime().hour
			),
		}
	_tinh_lai(doc)
	if not cint(dong_y_som):
		nhac = nhac_dem_lai(doc)
		if nhac:
			return {"hoi_lai": 1, "dem_lai": 1, "cau_hoi": nhac}
	doc.tinh_trang = TT_CHOT
	doc.chot_luc = now_datetime()
	doc.chot_boi = frappe.session.user
	doc.save(ignore_permissions=True)

	mai = getdate(add_days(ngay, 1))
	ma_mai = ten_phieu(doc.diem, mai)
	sau = frappe.get_doc(DT, ma_mai) if frappe.db.exists(DT, ma_mai) else None
	if sau is not None and sau.tinh_trang == TT_CHOT:
		frappe.throw(
			"Ngày %s đã chốt sổ rồi nên không nhận tồn đầu từ ngày %s được. "
			"Anh chị mở lại ngày %s trước." % (mai, ngay, mai)
		)
	if sau is None:
		sau = frappe.new_doc(DT)
		sau.diem, sau.ngay, sau.tinh_trang = doc.diem, mai, TT_BAN
	cu = {r.ma_hang: r for r in sau.dong}
	for r in doc.dong:
		ton = ton_sang_mai(r)
		if r.ma_hang in cu:
			cu[r.ma_hang].ton_dau = ton
		elif ton or la_banh(r.ma_hang):
			sau.append("dong", {
				"ma_hang": r.ma_hang, "ten_banh": r.ten_banh, "ton_dau": ton,
				"theo_doi": 1 if dang_theo_doi(r) else 0,
			})
	_tinh_lai(sau)
	if sau.get("__islocal") or not sau.name:
		sau.insert(ignore_permissions=True)
	else:
		sau.save(ignore_permissions=True)
	frappe.db.commit()
	return {"ok": 1, "ngay_mai": str(mai)}


@frappe.whitelist()
def mo_lai(diem, ngay=None):
	"""Mở lại một ngày đã chốt nhầm.

	Anh Việt 03/09/2026: ngày 02/09 quầy District 1 bấm Chốt ngày lúc giữa
	buổi. Bản trước KHÔNG có đường mở lại, nên bảng của chính hôm đó khoá
	cứng tới nửa đêm và phải vào Desk sửa tay. Đó mới là lỗi thật, chứ không
	phải chuyện bấm sớm.

	KHÔNG đụng vào tồn đầu của ngày hôm sau. Lý do: chốt xong có thể sales
	đã nhập tiếp cho ngày mai, xoá số đó đi là lấy mất công của người khác.
	Sửa xong bảng hôm nay thì bấm Chốt ngày lại, lúc đó tồn đầu ngày mai mới
	được ghi đè bằng số mới. Máy nói rõ điều này ra để người bấm biết còn
	một bước nữa phải làm.
	"""
	_chan_neu_khong_duoc_sua()
	ngay = getdate(ngay) if ngay else getdate()
	d = _kiem_diem(diem)
	ma = ten_phieu(d["ma"], ngay)
	if not frappe.db.exists(DT, ma):
		frappe.throw("Ngày %s chưa có bảng kiểm kho." % ngay)
	doc = frappe.get_doc(DT, ma)
	if doc.tinh_trang != TT_CHOT:
		frappe.throw("Ngày %s đang mở, không cần mở lại." % ngay)

	chot_cu = str(doc.chot_luc or "")[:16]
	nguoi_cu = doc.chot_boi or ""
	doc.tinh_trang = TT_BAN
	doc.chot_luc = None
	doc.chot_boi = None
	_tinh_lai(doc)
	doc.save(ignore_permissions=True)

	# Ghi vết: mở lại một ngày đã chốt là việc phải truy được về sau.
	try:
		from vagabond import ten_nguoi

		frappe.get_doc({
			"doctype": "Comment", "comment_type": "Info",
			"reference_doctype": DT, "reference_name": ma,
			"content": "Mở lại ngày %s (trước đó %s chốt lúc %s)." % (
				ngay, ten_nguoi.ten(nguoi_cu) if nguoi_cu else "ai đó", chot_cu or "?"),
		}).insert(ignore_permissions=True)
	except Exception:
		pass
	frappe.db.commit()
	return {
		"ok": 1,
		"nhac": (
			"Đã mở lại ngày %s. Tồn đầu ngày mai vẫn đang giữ số của lần chốt "
			"trước; sửa xong bảng nhớ bấm Chốt ngày lại thì số mới mới chạy "
			"sang." % ngay
		),
	}


@frappe.whitelist()
def con_lai(diem, ngay=None):
	"""{ma_hang: so con} cho man tinh tien - nhe, goi lien tuc duoc.

	Khong dung doc day du va khong ghi gi xuong: man tinh tien goi cai nay
	moi lan thu ngan mo o tim mon, ghi xuong o day la ghi vai chuc lan mot
	phut cho mot con so chi de nhin.
	"""
	d = _kiem_diem(diem)
	ngay = getdate(ngay) if ngay else getdate()
	ma = ten_phieu(d["ma"], ngay)
	if not frappe.db.exists(DT, ma):
		return {}
	try:
		dong = frappe.get_all(
			DT_DONG, filters={"parent": ma, "parenttype": DT},
			fields=["ma_hang", "theo_doi", "ton_dau", "hong", "dieu_chinh"] + list(O_NHAP),
			limit_page_length=0, ignore_permissions=True,
		)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "kiem_kho: con lai loi")
		return {}
	ban = da_ban(d["ma"], ngay)
	ra = {}
	for r in dong:
		# Dong chua ai khai thi KHONG bao so ra man tinh tien. Xem
		# `dang_theo_doi`.
		if not dang_theo_doi(r):
			continue
		ra[r["ma_hang"]] = tinh_co_the_ban(
			r["ton_dau"], tong_nhap(r), ban.get(r["ma_hang"]) or 0, r["hong"], r["dieu_chinh"]
		)
	return ra


def rieng_banh_menu(menu, x):
	"""v652: (ảnh riêng, mô tả) của một bánh trên tủ theo menu đã xuất bản của
	điểm. Ảnh riêng rỗng thì dùng đường ảnh cũ (danh mục, Pancake). THUẦN."""
	if not menu:
		return "", x.get("mo_ta") or ""
	from vagabond.bien_tap_menu import rieng_banh

	anh, mo_ta = rieng_banh(menu, x.get("ma"), "", x.get("mo_ta"))
	return anh, mo_ta


def banh_tren_quay(ma_diem, ngay=None):
	"""Bánh trên tủ của MỘT quầy đang bày lên tab Tại quầy: [{ma, ten, con,
	gia_chung, nhom, anh_goc}]. Một phép cho cả trang khách (con_tren_quay_web)
	lẫn cửa gọi món tại bàn (goi_mon_ban), để số "còn" khách thấy và số máy
	chủ chặn khi gọi là một (v638)."""
	from vagabond import tat_ban_web

	ngay = getdate(ngay) if ngay else getdate()
	ma_phieu = ten_phieu(ma_diem, ngay)
	if not frappe.db.exists(DT, ma_phieu):
		return []
	dong = frappe.get_all(
		DT_DONG, filters={"parent": ma_phieu, "parenttype": DT},
		fields=["ma_hang", "theo_doi", "ton_dau", "hong", "dieu_chinh"] + list(O_NHAP),
		limit_page_length=0, ignore_permissions=True,
	)
	ban = da_ban(ma_diem, ngay)
	tat = tat_ban_web.bang([r["ma_hang"] for r in dong], ngay)
	con_theo_ma = dict(dong_len_web(dong, ban, tat))
	if not con_theo_ma:
		return []
	ds = frappe.get_all(
		"Item", filters={"item_code": ["in", list(con_theo_ma)]},
		fields=["item_code", "item_name", "image", "standard_rate", "disabled", "is_sales_item", "item_group", "description"],
		limit_page_length=0, ignore_permissions=True,
	)
	from vagabond.goi_mon_ban import mo_ta_ngan

	ra = []
	for x in sorted(ds, key=lambda x: str(x.get("item_name") or x["item_code"])):
		if cint(x.get("disabled")) or not cint(x.get("is_sales_item", 1)):
			continue
		ra.append({
			"ma": x["item_code"], "ten": x.get("item_name") or x["item_code"],
			"con": int(con_theo_ma[x["item_code"]]), "gia_chung": x.get("standard_rate") or 0,
			"nhom": x.get("item_group") or "", "anh_goc": x.get("image") or "",
			# v639: một dòng mô tả cho dòng món trên trang bàn.
			"mo_ta": mo_ta_ngan(x.get("description")),
		})
	return ra


def gop_combo_kenh(tai_ban, giao):
	"""THUẦN (v670): gộp combo bày Tại bàn và combo bày cho đơn Giao thành một danh
	sách, mỗi combo mang cờ tai_ban, giao (0 hoặc 1) như món. Cùng mã ở hai kênh thì
	giữ số bộ "con" của từng kênh (con_giao). Trả [(combo, cờ)] theo thứ tự Tại bàn
	rồi combo chỉ bán Giao."""
	theo = {}
	for c in tai_ban or []:
		theo[c["ma"]] = [dict(c), {"tai_ban": 1, "giao": 0}]
	for c in giao or []:
		if c["ma"] in theo:
			theo[c["ma"]][1]["giao"] = 1
			theo[c["ma"]][1]["con_giao"] = int(c.get("con") or 0)
		else:
			theo[c["ma"]] = [dict(c), {"tai_ban": 0, "giao": 1, "con_giao": int(c.get("con") or 0)}]
	return [tuple(v) for v in theo.values()]


GOI_NHIEU_TOI_DA = 24        # số mã gửi ra trang; trang chỉ bày vài món có ảnh, còn bán


def xep_goi_nhieu(da_ban, ma_dang_ban):
	"""THUẦN: mã đang bán của quầy, món bán nhiều nhất trước; bằng nhau thì theo mã. Chỉ trả
	thứ tự, không trả số bán vì trang này ai cũng mở được."""
	co = set(ma_dang_ban or [])
	ds = [(ma, sl) for ma, sl in (da_ban or {}).items() if ma in co and flt(sl) > 0]
	return [ma for ma, _ in sorted(ds, key=lambda x: (-flt(x[1]), x[0]))][:GOI_NHIEU_TOI_DA]


@frappe.whitelist(allow_guest=True)
def con_tren_quay_web():
	"""Trang đặt bánh gọi mỗi phút trên mọi trình duyệt đang mở: kết quả giống
	nhau cho mọi khách nên đệm 30 giây cho cả site (v693, sự cố hết trần thời
	gian máy chủ 25/11/2026, xem bo_dem_web)."""
	from vagabond.bo_dem_web import qua_bo_dem

	return qua_bo_dem("con_tren_quay_web", _con_tren_quay_web_tinh)


def _con_tren_quay_web_tinh():
	"""Tab "In store" cua trang dat banh: tung quay dang con gi, bao nhieu cai.

	Anh Viet 03/09/2026: *"em cho them 1 tab In Store ke ben tab In Season
	de dong bo nhung mon co the ban va so luong banh len tab do lay tu man
	kiem banh nhe de khach nao hoi thi gui cai link do de khach lua."*

	Nguon so la bang kiem kho cua CHINH quay do trong ngay hom nay, dung cai
	sales dang nhap tung dot va thu ngan dang tru tung hoa don. Khong dung
	bang kiem banh ngay cua bep - bang do dem banh cho don online.

	Chi DOC. Khong ghi gi xuong: day la cua khach vang lai goi.
	Chi tra ten, anh, gia, so con - khong tra ton dau, da ban, hong hay
	ghi chu noi bo cua quay.
	"""
	from vagabond import diem_ban, goi_mon_ban, kiem_banh
	from vagabond.anh_web import anh_cong_khai, chon_anh, la_anh_pancake_da_chep
	from vagabond.lib import cfg as _cfg, key as _key

	ngay = getdate()
	ra = {"ngay": str(ngay), "cap_nhat": str(now_datetime())[:16], "quay": []}
	try:
		cac_diem = _diem_co_quay()
	except Exception:
		return ra

	c = _cfg()
	k = _key(c, "pancake_api_key")
	co_pancake = bool(k and c.pancake_shop_id)

	for d in cac_diem:
		q = {
			"ma": d["ma"], "ten": d["ten"], "ten_ngan": d.get("ten_ngan") or d["ten"],
			"dia_chi": d.get("dia_chi") or d.get("phu") or "", "mon": [], "do_uong": [], "topping": [],
		}
		ra["quay"].append(q)
		try:
			cac_banh = banh_tren_quay(d["ma"], ngay)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "kiem_kho: in store loi")
			cac_banh = []
		# v638: giá theo bảng giá điểm bán (giá riêng của điểm, không có thì giá
		# chung), cùng phép cửa gọi món tại bàn dùng để tính tiền.
		gia_diem = diem_ban.gia_rieng(d["ma"]) if cac_banh else {}
		# v652: ảnh, mô tả bánh sửa riêng ở Biên tập menu (bản đã xuất bản) đứng trước danh mục món.
		from vagabond import bien_tap_menu

		menu_diem = None
		if cac_banh:
			try:
				menu_diem = bien_tap_menu.menu_dang_chay(d["ma"])[0]
			except Exception:
				frappe.log_error(frappe.get_traceback(), "kiem_kho: doc menu banh rieng loi")
		for x in cac_banh:
			anh_rieng, mo_ta = rieng_banh_menu(menu_diem, x)
			# #367: anh ho so mon ERP truoc, Pancake sau, anh nen cuoi cung.
			# Mot thu tu cho moi tab, xem vagabond/anh_web.py.
			anhs = []
			if not anh_rieng and co_pancake and (not anh_cong_khai(x["anh_goc"])
					or la_anh_pancake_da_chep(x["anh_goc"], x["ma"])):
				try:
					anhs = kiem_banh._anh_pancake(c, k, x["ma"]) or []
				except Exception:
					anhs = []
			anh = chon_anh(anh_rieng or x["anh_goc"], anhs, ma_hang=x["ma"])[0]
			q["mon"].append({
				"ma": x["ma"],
				"ten": x["ten"],
				"gia": goi_mon_ban.gia_mon(x["ma"], gia_diem, x["gia_chung"]),
				"anh": anh,
				"con": x["con"],
				"nhom": x["nhom"],
				"mo_ta": mo_ta,
				# v662: bán Tại bàn (QR) và bán Giao (WEBORDER) theo tick ở Biên tập menu.
				"tai_ban": 1 if bien_tap_menu.ban_o_kenh(menu_diem, x["ma"], bien_tap_menu.KENH_TAI_BAN) else 0,
				"giao": 1 if bien_tap_menu.ban_o_kenh(menu_diem, x["ma"], bien_tap_menu.KENH_GIAO) else 0,
			})
		# v638 (anh Việt 04/11/2026): đồ uống đang bật bán web của quầy, chỉ
		# trong khoá RIÊNG `do_uong` để tab khác (trang cũ, editor) đọc `mon`
		# không thấy đồ uống. Không có số "còn": đồ uống pha theo ly.
		try:
			from vagabond import bien_tap_menu

			# v640: thứ tự nhóm và món, món ẩn, tuỳ chọn và topping theo menu đang
			# chạy của điểm (Đơn hàng và Sales > Biên tập menu), cùng nguồn cửa gọi món.
			ds_uong = goi_mon_ban.do_uong_cua_diem(d["ma"], ngay)
			ds_tp = goi_mon_ban.topping_cua_diem(d["ma"])
			menu_uong = bien_tap_menu.menu_hien_hanh(d["ma"], ds_uong, ds_tp)
			nhom_menu, uong = bien_tap_menu.ap_menu(menu_uong, ds_uong, bien_tap_menu.KENH_MOI)
			for x in uong:
				if not x["ban_web"]:
					continue
				q["do_uong"].append({
					"tai_ban": 1 if bien_tap_menu.ban_o_kenh(menu_uong, x["ma"], bien_tap_menu.KENH_TAI_BAN) else 0,
					"giao": 1 if bien_tap_menu.ban_o_kenh(menu_uong, x["ma"], bien_tap_menu.KENH_GIAO) else 0,
					"ma": x["ma"], "ten": x["ten"], "gia": x["gia"], "anh": chon_anh(x["anh"], [], ma_hang=x["ma"])[0],
					"nhom": goi_mon_ban.NHAN_DO_UONG, "tc": x["tc"], "tp": x["tp"], "nhom_hien": x["nhom_hien"],
					# v639: nhóm gốc, mô tả, cờ đóng sẵn.
					"nhom_goc": x["nhom_goc"], "mo_ta": x.get("mo_ta") or "", "khong_pha": int(x.get("khong_pha") or 0),
				})
			q["nhom_menu"] = nhom_menu
			# v639: topping kèm ly nước của quầy; món nào kèm được gì nằm ở "tp" từng món.
			q["topping"] = ds_tp if q["do_uong"] else []
		except Exception:
			frappe.log_error(frappe.get_traceback(), "kiem_kho: do uong tai quay loi")
		# v642 (anh Việt 06/11/2026): combo cố định đang chạy của quầy, kiểm thành
		# phần trên đúng bánh và nước đang bày ở đây, cùng phép cửa gọi món
		# (goi_mon_ban.bang_mon) nên trang bày combo nào thì gọi được combo đó.
		try:
			bang = {m["ma"]: {"ten": m["ten"], "loai": "banh", "con": m["con"], "nhom_goc": m.get("nhom") or ""} for m in q["mon"]}
			bang.update({m["ma"]: {"ten": m["ten"], "loai": "nuoc", "nhom_goc": m.get("nhom_goc") or ""} for m in q["do_uong"]})
			ban = goi_mon_ban.combo_ban_duoc(goi_mon_ban.doc_combo_ban(d["ma"]), bang)
			# v670 (Minh Vũ 17/11): combo cho tab Tại quầy đặt giao (WEBORDER): thành phần
			# phải là món đã tick Giao, luật bán xét nguồn phiếu của đơn giao; cùng phép
			# bang_mon(kenh=KENH_GIAO) dùng lúc đặt nên trang bày combo nào thì đặt được.
			from vagabond import don_quay

			bang_giao = {k: v for k, v in bang.items() if any(m["ma"] == k and m.get("giao") for m in q["mon"] + q["do_uong"])}
			giao = goi_mon_ban.combo_ban_duoc(goi_mon_ban.doc_combo_ban(d["ma"], don_quay.nguon_combo(d)), bang_giao)
			q["combo"] = [dict(c, anh=chon_anh(c.get("anh") or "", [], ma_hang=c["ma"])[0] if c.get("anh") else "", **co)
				for c, co in gop_combo_kenh(ban, giao)]
		except Exception:
			frappe.log_error(frappe.get_traceback(), "kiem_kho: combo tai quay loi")
			q["combo"] = []
		# 31/12/2026: mục Được gọi nhiều của trang quét QR trên bàn, theo hoá đơn thật.
		try:
			q["hot"] = xep_goi_nhieu(diem_ban.da_ban_nho(d), [m["ma"] for m in q["mon"] + q["do_uong"]])
		except Exception:
			frappe.log_error(frappe.get_traceback(), "kiem_kho: goi nhieu tai quay loi")
			q["hot"] = []
	return ra
