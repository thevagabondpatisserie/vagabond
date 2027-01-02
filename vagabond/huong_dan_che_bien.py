# -*- coding: utf-8 -*-
"""Huong dan che bien: ban thuyet minh cach lam, di kem cong thuc.

Viec anh Viet giao 25/08/2026
-----------------------------
Cong thuc tren he chuyen TRUNG sang don vi QUA. Anh Viet hoi dung cho:
*"vay co nhung cong thuc su dung long trang thi sao ma biet duoc, neu BOM
de la qua?"*

Ban Khai tra loi: *"vi du cai mo York, Egg white... minh quy uoc thanh
trung tren BOM (thi ho cung thay Qua thoi, nhung co thuyet minh Quy trinh
san xuat se biet la so Gam / Long do, so Gam / Long trang). BOM la luong
NVL de lam plan, yeu cau... Quy trinh cong nghe san xuat bo tro cho BOM de
thuc hien san xuat."*

Dung. Va do chinh la ly do tep nay ton tai: BOM tra loi cau "mua bao nhieu,
gia bao nhieu", huong dan tra loi cau "lam the nao cho ra dung mon do".
Hai cau khac nhau, hai cho khac nhau.


Frappe co san luong nao chua
============================
Co ba luong gan giong, da tra tren site that ngay 25/08/2026:

  Routing                       0 ban ghi
  Operation                     1 ban ghi
  Quality Inspection Template   0 ban ghi
  Quality Procedure             0 ban ghi

Tuc la co san nhung tiem chua dung cai nao. Va khong cai nao vua:

1. `Routing` va `Operation` sinh ra cho DIEU DO CONG SUAT: moi cong doan
   gan mot to may (Workstation) va mot so phut, de he xep lich chay may.
   Nhet cach lam banh vao do thi keo theo ca may moc va lich xuong, ma
   tiem khong dieu do theo kieu do. Dung sai cho la sau nay muon dung
   dung cach lai phai go ra.

2. `Quality Inspection Template` chi giu THONG SO do duoc (min, max, cong
   thuc). Khong co cho de anh mau, ma "the nao la dat" cua tiem banh phan
   lon la nhin bang mat.

3. Ca hai deu khong co cho de anh tung buoc, va deu khong nhap tay tren
   dien thoai duoc: form Desk cua Frappe tren dien thoai rat kho go.

Nen dung rieng. Nhung KHONG dung lai tu dau nhung gi Frappe da lam tot:
truong `Attach Image` xu ly anh, `Table` xu ly bang con, `track_changes`
xu ly lich su sua doi, va Print Format xu ly ban in.


Ba quyet dinh dang noi
======================

1. GAN VAO MON, KHONG GAN VAO CONG THUC
   Cong thuc co phien ban that: tren he dang co BOM-BTPB00007-001-1,
   BOM-BTPB00004-002... Gan huong dan vao mot ban cu the thi moi lan bep
   doi cong thuc la huong dan mo coi.
   Gan vao MON thi huong dan song lau bang mon. Van giu o `bom_soan_theo`
   ghi lai soan theo ban nao, va `cong_thuc_da_doi` tu bat len khi cong
   thuc mac dinh cua mon khong con la ban do nua. Bep nhin thay ngay la
   huong dan nay da cu, thay vi lam theo mot ban da bi thay.

2. BANG DINH LUONG NAM O DAY, KHONG NAM O BOM
   Day la cho tra loi cau hoi cua anh Viet. BOM ghi "trung 8,333 Qua".
   Bang dinh luong ghi "long trang 300 gram, tach tu 8,333 qua" va "long
   do 200 gram, tach tu 8,333 qua". O `tach_tu` sinh ra chinh vi cau hoi
   do.
   Co y KHONG bat bang nay phai khop voi BOM: mot ben la luong mua, mot
   ben la luong dung, va giua hai ben co hao hut. Bat khop la ep nguoi
   soan noi doi.

3. KHONG GHI SO, KHONG DUYET HAI CAP
   Huong dan la tai lieu huong dan, khong phai chung tu. Chi co ba trang
   thai Nhap, Dang dung, Ngung dung. Them luong duyet nhieu cap vao day
   thi bep se khong cap nhat nua, va mot ban huong dan cu ma khong ai sua
   con nguy hiem hon la khong co ban nao.
"""

# ------------------------------------------------------------ phan thuan

DT = "Vagabond Huong Dan Che Bien"

TT_NHAP = "Nháp"
TT_DUNG = "Đang dùng"
TT_NGUNG = "Ngừng dùng"
TRANG_THAI = (TT_NHAP, TT_DUNG, TT_NGUNG)

# Ban in A4 dan tuong bep. Anh Viet chot 25/08/2026: co lam.
MAU_IN = "Vagabond - Hướng dẫn chế biến"

# v928 (anh Việt 21/12/2026): dị ứng, hạn dùng, bảo quản KHÔNG gõ tay nữa.
# Bếp bấm chọn ở màn này, kết quả lưu MỘT nơi trên hồ sơ Món (an_toan_mon.py)
# để tem, trang web, báo giá cùng đọc. Ba ô chữ cũ di_ung, han_su_dung,
# bao_quan của hướng dẫn chỉ còn để đọc lại chữ đã gõ trước bản này.


def tong_thoi_gian(chuan_bi, lam, nghi):
	"""Tong so phut cua mot me. THUAN.

	Cong ca ba chang chu khong chi chang lam: bep xep lich theo luc bat
	dau tinh den luc co thanh pham, ma banh thi phan lon thoi gian nam o
	chang nghi va u.
	"""
	ra = 0
	for v in (chuan_bi, lam, nghi):
		try:
			ra += int(v or 0)
		except (TypeError, ValueError):
			pass
	return ra


def thieu_gi(doc):
	"""Huong dan nay con thieu gi de dung duoc. THUAN.

	Tra ve danh sach cau nhac. Rong nghia la du dung.

	Co y KHONG chan luu khi con thieu: bep truong go dan tren dien thoai,
	chan luu la ho bo cuoc. Chi chan luc chuyen sang "Dang dung".
	"""
	doc = doc or {}
	nhac = []
	if not (doc.get("buoc") or []):
		nhac.append("Chưa có bước làm nào.")
	if not (doc.get("dinh_luong") or []):
		nhac.append("Chưa có bảng định lượng. Đây là chỗ ghi số gram thật, "
					"gồm cả lòng trắng và lòng đỏ.")
	if not str(doc.get("anh_dat_chinh") or "").strip():
		nhac.append("Chưa có ảnh món đạt. QC cần ảnh này để so.")
	tt = str(doc.get("trang_thai") or "")
	if tt == TT_DUNG and not str(doc.get("nguoi_duyet") or "").strip():
		nhac.append("Đang dùng mà chưa có người duyệt.")
	return nhac


def buoc_toi_han(buoc):
	"""Cac buoc co danh dau diem toi han. THUAN.

	Ban Word cua to san xuat dang danh dau OPRP o khau nguyen lieu dau vao
	va khau can. Giu lai dung do, vi do la thu doan kiem tra ATTP se hoi.
	"""
	ra = []
	for i, b in enumerate(buoc or []):
		b = b or {}
		muc = str(b.get("diem_toi_han") or "").strip()
		if muc:
			ra.append({
				"stt": i + 1,
				"cong_doan": str(b.get("cong_doan") or "").strip(),
				"muc": muc,
				"bieu_mau": str(b.get("bieu_mau") or "").strip(),
			})
	return ra


# Chép hướng dẫn từ món khác (anh Việt 21/12/2026 chọn "Chép từ món khác").
# Chỉ chép phần làm giống nhau giữa các món; định lượng, mẻ chuẩn, ảnh món đạt
# thuộc riêng từng món. Dị ứng KHÔNG BAO GIỜ chép: máy suy từ công thức của
# chính món đích; "có thể lẫn vết" và "phù hợp ăn kiêng" cũng là của từng món.
PHAN_CHEP = (
	("buoc", "Các bước làm", "Các bước, thời gian chuẩn bị, làm, nghỉ, dụng cụ"),
	("an_toan", "Hạn dùng, bảo quản", "Mốc tính hạn, số giờ từng chặng, rã đông, cách bảo quản, dặn khách. Không chép dị ứng"),
	("tieu_chi", "Tiêu chí QC", "Tiêu chí kiểm, cách đo, cách xử lý khi không đạt"),
)
O_BUOC = ("cong_doan", "mo_ta", "thong_so", "thoi_gian_phut", "nhiet_do", "diem_toi_han", "bieu_mau", "ghi_chu")
# Ảnh chụp là của chính món nguồn: không chép (ca kiểm chốt mọi ô của bảng con
# phải nằm ở một trong hai danh sách, thêm ô mới là phải chọn).
O_BUOC_BO = ("anh",)
O_THOI_GIAN = ("tg_chuan_bi", "tg_lam", "tg_nghi", "dung_cu")
O_TIEU_CHI = ("tieu_chi", "dat_khi", "khong_dat_khi", "loai_do", "do_tu", "do_den", "don_vi", "xu_ly")
O_TIEU_CHI_BO = ("anh_dat", "anh_khong_dat")
# Phần an toàn chép được: mọi khoá trừ dị ứng của riêng món.
AT_KHONG_CHEP = ("vet", "an_kieng")
# Màn lọc tìm tại máy; số hướng dẫn cả tiệm còn dưới vài trăm nên lấy một lượt.
TRAN_NGUON_CHEP = 2000


def o_cua_phan(phan):
	"""THUẦN. Các ô của bản đang soạn mà phần `phan` sẽ thay. Một nguồn cho
	ban_chep (chép gì) và màn (hỏi lại trước khi thay gì, Codex #916)."""
	return {"buoc": ["buoc"] + list(O_THOI_GIAN), "an_toan": ["an_toan"], "tieu_chi": ["tieu_chi"]}[phan]


def phan_cho_man():
	"""THUẦN. Danh sách phần chép gửi màn: mã, tên chip, giải thích, ô sẽ thay,
	khoá an toàn không chép (màn bỏ qua khi xét có chữ hay không)."""
	return [{"ma": k, "ten": t, "giai": g, "o": o_cua_phan(k), "bo": list(AT_KHONG_CHEP)} for k, t, g in PHAN_CHEP]


def ban_chep(hd, tt, phan):
	"""THUẦN. Dựng phần sẽ chép từ hướng dẫn `hd` (dict) và phần an toàn `tt`
	(đã chuẩn hoá) của món nguồn. `phan` là các khoá trong PHAN_CHEP.

	Trả dict chỉ gồm phần được chọn, mỗi dòng bảng là dòng mới (không mang
	name, parent, idx của món nguồn)."""
	hop_le = {k for k, _t, _g in PHAN_CHEP}
	phan = [p for p in (phan or []) if p in hop_le]
	if not phan:
		raise ValueError("Chưa chọn phần nào để chép.")
	hd = hd or {}
	ra = {}
	if "buoc" in phan:
		ra["buoc"] = [{o: (b or {}).get(o) for o in O_BUOC} for b in (hd.get("buoc") or [])]
		for o in o_cua_phan("buoc")[1:]:
			ra[o] = hd.get(o)
	if "tieu_chi" in phan:
		ra["tieu_chi"] = [{o: (x or {}).get(o) for o in O_TIEU_CHI} for x in (hd.get("tieu_chi") or [])]
	if "an_toan" in phan:
		at = {}
		for k, v in (tt or {}).items():
			if k in AT_KHONG_CHEP:
				continue
			if k == "khac":
				v = {kk: vv for kk, vv in (v or {}).items() if kk not in AT_KHONG_CHEP}
			elif k == "chang":
				v = dict(v or {})
			elif isinstance(v, list):
				v = list(v)
			at[k] = v
		ra["an_toan"] = at
	return ra


# ------------------------------------------------------- phan can Frappe

import frappe
from frappe.utils import now_datetime

# Bep pho THEM 25/08/2026 theo quyet dinh cua anh Viet. Bep pho la nguoi
# dung bep hang ngay, chinh ho moi biet buoc nao thuc te lam khac voi ban
# soan. Bat ho phai nho bep truong sua tung chu la huong dan se khong bao
# gio duoc cap nhat.
VAI_SUA = {"System Manager", "Manufacturing Manager", "Giám đốc", "AP Giám đốc",
		   "Bếp phó"}
VAI_XEM = VAI_SUA | {"Manufacturing User", "Stock User", "Bộ phận đặt hàng"}


# Hạn dùng, bảo quản nhập từ tờ giấy, chờ bếp trưởng soát (JSON của an_toan_mon.chuan_hoa).
O_GIAY = "an_toan_giay"


def _vai_sua():
	from vagabond.vai_cua_hang import VAI_QLCT

	if not (VAI_SUA | {VAI_QLCT}) & set(frappe.get_roles()):
		frappe.throw("Chỉ bếp trưởng, bếp phó, quản lý công thức hoặc giám đốc "
					 "mới sửa được hướng dẫn chế biến.")


def _vai_xem():
	from vagabond.vai_cua_hang import VAI_QLCT

	if not (VAI_XEM | {VAI_QLCT}) & set(frappe.get_roles()):
		frappe.throw("Màn Hướng dẫn chế biến dành cho bếp và quản lý sản xuất.")


@frappe.whitelist()
def danh_sach(tu_khoa=None, trang_thai=None, gioi_han=60):
	"""Danh sach huong dan, kem co bao nhieu mon CHUA co huong dan."""
	_vai_xem()
	loc = {}
	if trang_thai:
		loc["trang_thai"] = trang_thai
	from vagabond import tim_kiem

	ds = frappe.get_all(
		DT, filters=tim_kiem.them_loc(loc, DT, tu_khoa, ["name", "ma_mon", "ten_mon"]),
		fields=["name", "ma_mon", "ten_mon", "nhom_mon", "trang_thai",
				"anh_dat_chinh", "cong_thuc_da_doi", "modified"],
		order_by="modified desc", limit_page_length=int(gioi_han or 60),
	)
	for d in ds:
		d["so_buoc"] = frappe.db.count("Vagabond HDCB Buoc", {"parent": d["name"]})
	return {"danh_sach": ds, "so_mon_chua_co": _dem_mon_chua_co()}


def _dem_mon_chua_co():
	"""Bao nhieu mon co cong thuc ma chua co huong dan."""
	co_bom = set(frappe.get_all(
		"BOM", filters={"docstatus": 1, "is_active": 1}, pluck="item"
	))
	co_hd = set(frappe.get_all(DT, pluck="ma_mon"))
	return len(co_bom - co_hd)


@frappe.whitelist()
def chi_tiet(name=None, ma_mon=None):
	"""Mot huong dan. Truyen ma_mon thi tra ban cua mon do, chua co thi rong."""
	_vai_xem()
	if not name and ma_mon:
		name = frappe.db.get_value(DT, {"ma_mon": ma_mon}, "name")
	if not name:
		d = {"chua_co": 1, "ma_mon": ma_mon}
		if ma_mon and frappe.db.exists("Item", ma_mon):
			_them_an_toan(d)
		return d
	doc = frappe.get_doc(DT, name)
	d = doc.as_dict()
	d["thieu"] = thieu_gi(d)
	d["diem_toi_han"] = buoc_toi_han(d.get("buoc"))
	d["tong_phut"] = tong_thoi_gian(d.get("tg_chuan_bi"), d.get("tg_lam"), d.get("tg_nghi"))
	d["mau_in"] = MAU_IN
	_them_an_toan(d)
	_them_cho_soat(d)
	d["lech_ct"] = _lech_cong_thuc(d)
	return d


def _them_cho_soat(d):
	"""Hạn dùng, bảo quản nhập từ tờ giấy còn chờ bếp trưởng soát: màn hiện bản nháp đó kèm số
	tem đang in, tem chưa đổi cho tới khi bếp trưởng xác nhận lúc bấm Lưu (Codex #969)."""
	from vagabond import an_toan_mon as at

	giay = d.pop(O_GIAY, None)
	d["cho_soat"] = None
	if not giay or not d.get("an_toan"):
		return
	cu = d["an_toan"]["tt"]
	d["cho_soat"] = {"gio": cu["chang"].get("chinh"), "bao_quan": at.chu_tem_bao_quan(cu, d["an_toan"].get("bao_quan_cu"))}
	d["an_toan"]["tt"] = at.doc_o(giay)


def _cong_thuc_cua(ma_mon, bom=None):
	"""{bom, me, dvt, dong} của công thức đang dùng (hoặc đúng bản bom). None khi món chưa có."""
	bom = bom or frappe.db.get_value("BOM", {"item": ma_mon, "is_default": 1, "is_active": 1, "docstatus": 1}, "name")
	if not bom:
		return None
	from vagabond.dong_bo_ten_bom import ten_cac_dong

	b = frappe.get_doc("BOM", bom)
	ten = ten_cac_dong(b.items)
	return {"bom": b.name, "ma": b.item, "me": b.quantity, "dvt": b.uom, "dong": [
		{"ma": i.item_code, "ten": ten[i.item_code], "sl": i.qty, "dvt": i.uom, "note": i.get("custom_note") or ""} for i in b.items]}


def _lech_cong_thuc(d):
	"""Dòng định lượng đã lưu lệch tỷ lệ công thức đang dùng. Không so được thì rỗng, không chặn gì."""
	from vagabond.me_lon import he_so_me, lech_ty_le

	if not d.get("dinh_luong"):
		return []
	ct = _cong_thuc_cua(d.get("ma_mon"))
	try:
		return lech_ty_le(d["dinh_luong"], ct["dong"], he_so_me(d.get("me_chuan"), d.get("dvt_me"), ct["me"], ct["dvt"])) if ct else []
	except ValueError:
		return []


@frappe.whitelist()
def nap_cong_thuc(ma_mon, me_chuan=None, dvt_me=None):
	"""Định lượng từ công thức đang dùng, đã nhân theo Mẻ chuẩn. Chỉ đọc.

	Chưa ghi Mẻ chuẩn thì lấy đúng mẻ của công thức. Khác họ đơn vị thì báo lỗi, không đoán."""
	_vai_sua()
	from vagabond.me_lon import he_so_me, nhan_dong

	ct = _cong_thuc_cua(ma_mon)
	if not ct:
		frappe.throw("Món này chưa có công thức nào đang dùng để nạp.")
	if me_chuan in (None, "", 0, "0"):
		me_chuan, dvt_me = ct["me"], ct["dvt"]
	try:
		k = he_so_me(me_chuan, dvt_me, ct["me"], ct["dvt"])
	except ValueError as e:
		frappe.throw(str(e))
	return {"bom": ct["bom"], "me_chuan": me_chuan, "dvt_me": dvt_me, "me_ct": ct["me"], "dvt_ct": ct["dvt"],
		"he_so": round(k, 4), "dong": nhan_dong(ct["dong"], k)}


@frappe.whitelist()
def nhap_tu_giay(ma_mon, to, luu=0):
	"""Nhập tờ giấy Hướng dẫn chế biến đã đọc từ ảnh. Gói `to` theo nhap_to_giay.py.

	luu=0: chỉ kiểm, trả các ô thiếu và dòng lệch. luu=1: đủ ô mới ghi thành bản Nháp. Hạn dùng,
	bảo quản nằm chờ trên bản Nháp, KHÔNG ghi lên Món nên tem không đổi. Không ghi đè hướng dẫn
	đã có nội dung: người đọc ảnh không được xoá công bếp trưởng đã soạn."""
	_vai_sua()
	import json as _json

	from vagabond.nhap_to_giay import soat_to

	if isinstance(to, str):
		try:
			to = _json.loads(to)
		except ValueError:
			frappe.throw("Dữ liệu tờ giấy không đọc được.")
	if not isinstance(to, dict):
		frappe.throw("Dữ liệu tờ giấy không đọc được.")
	ct = _cong_thuc_cua(ma_mon)
	if not ct:
		frappe.throw("Món này chưa có công thức đang dùng. Đề xuất công thức trước rồi nhập hướng dẫn.")
	kq = soat_to(to, ct)
	ra = {"thieu": kq["thieu"], "lech": kq["lech"], "da_luu": 0}
	if kq["thieu"] or not frappe.utils.cint(luu):
		return ra
	ten = frappe.db.get_value(DT, {"ma_mon": ma_mon}, "name", for_update=True)
	doc = frappe.get_doc(DT, ten) if ten else frappe.new_doc(DT)
	if ten and (doc.trang_thai != "Nháp" or doc.buoc or doc.dinh_luong or doc.tieu_chi):
		frappe.throw("Món này đã có hướng dẫn trên app (%s). Mở bản đó sửa thẳng, máy không ghi đè từ tờ giấy." % doc.trang_thai)
	if not ten:
		doc.ma_mon = ma_mon
		doc.nguoi_soan, doc.ngay_soan = frappe.session.user, now_datetime()
	doc.update(kq["huong_dan"])
	doc.set(O_GIAY, _json.dumps(kq["an_toan"], ensure_ascii=False, sort_keys=True))
	doc.phien_ban = int(doc.phien_ban or 0) + 1
	doc.flags.ignore_permissions = True
	doc.save(ignore_permissions=True)
	return dict(ra, da_luu=1, name=doc.name)


def _them_an_toan(d):
	"""Gắn phần an toàn đọc từ hồ sơ Món, cùng danh mục lựa chọn cho màn."""
	from vagabond import an_toan_mon as at

	d["dm"] = at.danh_muc()
	try:
		d["an_toan"] = at.doc_mon(d.get("ma_mon"))
		if d["an_toan"]["tt"].get("chuan"):
			from vagabond import chuan_bao_quan

			m = frappe.db.get_value("Item", d.get("ma_mon"), ["item_name", "item_group"], as_dict=True) or frappe._dict()
			d["an_toan"]["nhom_chuan"] = (chuan_bao_quan.de_xuat(m.item_name, m.item_group) or {}).get("ten") or ""
	except Exception:
		frappe.log_error(frappe.get_traceback(), "huong_dan_che_bien: doc an toan")
		d["an_toan"] = None
	for x in d.get("tieu_chi") or []:
		x["khoang_dat"] = at.khoang_dat(x)


@frappe.whitelist()
def luu(du_lieu=None):
	"""Tao moi hoac ghi de mot huong dan. Nhan mot goi JSON tu man hinh."""
	_vai_sua()
	if isinstance(du_lieu, str):
		import json as _json
		try:
			du_lieu = _json.loads(du_lieu)
		except ValueError:
			frappe.throw("Dữ liệu gửi lên không đọc được.")
	du_lieu = du_lieu or {}
	ma_mon = str(du_lieu.get("ma_mon") or "").strip()
	if not ma_mon:
		frappe.throw("Chưa chọn món.")
	if not frappe.db.exists("Item", ma_mon):
		frappe.throw("Không thấy món %s trên hệ." % ma_mon)

	ten = du_lieu.get("name") or frappe.db.get_value(DT, {"ma_mon": ma_mon}, "name")
	if ten:
		doc = frappe.get_doc(DT, ten)
	else:
		doc = frappe.new_doc(DT)
		doc.ma_mon = ma_mon
		doc.nguoi_soan = frappe.session.user
		doc.ngay_soan = now_datetime()

	# v928: di_ung, han_su_dung, bao_quan không nhận từ màn nữa (chọn ở
	# phần an toàn, lưu trên Món). Chữ cũ trong ba ô đó giữ nguyên để đọc lại.
	for o in ("trang_thai", "me_chuan", "dvt_me", "nang_suat", "hao_hut_cho_phep",
			  "tg_chuan_bi", "tg_lam", "tg_nghi", "dung_cu", "anh_dat_chinh",
			  "ghi_chu", "bom_soan_theo"):
		if o in du_lieu:
			doc.set(o, du_lieu.get(o))

	from vagabond import an_toan_mon as at

	for bang in ("buoc", "dinh_luong", "tieu_chi"):
		if bang in du_lieu:
			doc.set(bang, [])
			for dong in (du_lieu.get(bang) or []):
				dong = dict(dong or {})
				dong.pop("khoang_dat", None)
				if bang == "tieu_chi":
					try:
						dong = at.chuan_tieu_chi(dong)
					except ValueError as e:
						frappe.throw(str(e))
				doc.append(bang, dong)

	# Phần an toàn ghi lên hồ sơ Món qua cửa duy nhất của an_toan_mon. Bản đọc từ tờ giấy thì
	# phải có người soát với tờ rồi mới được lên tem (màn hỏi lại và gửi da_soat_giay).
	if "an_toan" in du_lieu and du_lieu.get("an_toan") is not None:
		if doc.get(O_GIAY) and not du_lieu.get("da_soat_giay"):
			frappe.throw("Hạn dùng, bảo quản của món này nhập từ tờ giấy, chưa ai soát. Tải lại màn, đối chiếu với tờ rồi lưu.")
		at.ghi_mon(ma_mon, du_lieu.get("an_toan"), nguoi=1)
		doc.set(O_GIAY, None)

	# Chuyen sang "Dang dung" thi moi soi du thieu. Con nhap do dang thi
	# cu luu, bep truong go dan tren dien thoai.
	if str(doc.trang_thai or "") == TT_DUNG:
		thieu = thieu_gi(doc.as_dict()) + at.doc_mon(ma_mon)["thieu"]
		if thieu:
			frappe.throw("Chưa dùng được, còn thiếu:<br>- " + "<br>- ".join(thieu))
		if not doc.nguoi_duyet:
			doc.nguoi_duyet = frappe.session.user
			doc.ngay_duyet = now_datetime()

	doc.phien_ban = int(doc.phien_ban or 0) + 1
	doc.cong_thuc_da_doi = 0 if _con_khop(doc) else 1
	doc.flags.ignore_permissions = True
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	return {"ok": 1, "name": doc.name, "phien_ban": doc.phien_ban, "lech_ct": _lech_cong_thuc(doc.as_dict())}


def _con_khop(doc):
	"""Huong dan nay con soan theo dung cong thuc mac dinh cua mon khong."""
	if not doc.get("bom_soan_theo"):
		return True
	mac_dinh = frappe.db.get_value(
		"BOM", {"item": doc.ma_mon, "is_default": 1, "docstatus": 1}, "name"
	)
	return (not mac_dinh) or mac_dinh == doc.bom_soan_theo


@frappe.whitelist()
def luu_nhan_nl(ma_mon=None, nhan=None):
	"""Gắn nhãn dị ứng cho các nguyên liệu của một món (v928).

	nhan: {mã nguyên liệu: [mã nhóm dị ứng]}; danh sách rỗng là đã xác nhận
	không có nhóm nào. Chỉ nhận mã nằm trong cây công thức của đúng món đang
	soạn (hoặc chính món đó khi nó không có công thức): màn này không phải
	chỗ sửa nhãn của mã bất kỳ."""
	_vai_sua()
	from vagabond import an_toan_mon as at

	if isinstance(nhan, str):
		import json as _json
		try:
			nhan = _json.loads(nhan)
		except ValueError:
			frappe.throw("Dữ liệu gửi lên không đọc được.")
	if not isinstance(nhan, dict) or not nhan:
		frappe.throw("Chưa chọn nhãn nào.")
	if not ma_mon or not frappe.db.exists("Item", ma_mon):
		frappe.throw("Không thấy món đang soạn.")
	if not at._co_o(at.O_NL):
		frappe.throw("Hệ thống chưa dựng ô nhãn dị ứng. Báo quản trị hệ thống chạy cập nhật.")
	# Một nguồn với màn đọc dị ứng: cùng tập lá (gồm mã đã ngưng dùng mà công
	# thức vẫn trỏ tới), nên nhãn nào màn hiện thì cửa ghi nhận đúng nhãn đó.
	duoc = set(at.la_cua_mon(ma_mon)[1])
	ghi = {}
	for ma, ds in nhan.items():
		if ma not in duoc:
			frappe.throw("%s không phải nguyên liệu trong công thức của món này." % ma)
		try:
			ghi[ma] = at.ghi_nhan_nl(ds)
		except ValueError as e:
			frappe.throw(str(e))
	for ma, chuoi in ghi.items():
		frappe.db.set_value("Item", ma, at.O_NL, chuoi)
	return {"ok": 1, "so_ma": len(ghi), "di_ung": at.di_ung_mon(ma_mon)}


@frappe.whitelist()
def soat_cong_thuc_da_doi():
	"""Nhip: bat co cho moi huong dan da lech khoi cong thuc mac dinh.

	Chay tay hoac gan lich sau. Chi doi mot o co, khong dong vao noi dung.
	"""
	_vai_xem()
	doi = []
	for d in frappe.get_all(DT, fields=["name", "ma_mon", "bom_soan_theo", "cong_thuc_da_doi"]):
		if not d.bom_soan_theo:
			continue
		mac_dinh = frappe.db.get_value(
			"BOM", {"item": d.ma_mon, "is_default": 1, "docstatus": 1}, "name"
		)
		lech = 1 if (mac_dinh and mac_dinh != d.bom_soan_theo) else 0
		if lech != int(d.cong_thuc_da_doi or 0):
			frappe.db.set_value(DT, d.name, "cong_thuc_da_doi", lech)
			doi.append({"huong_dan": d.name, "mon": d.ma_mon, "da_doi": lech})
	frappe.db.commit()
	return {"so_ban_doi_co": len(doi), "chi_tiet": doi}


def dung_mau_in():
	"""Tao ban ghi Print Format lan dau, neu chua co. Goi tu after_migrate.

	`mau_in.dong_bo()` CO Y khong tu tao ban ghi moi (xem doc cua no): mot
	ban ghi sinh ra lang le trong luc migrate thi khong ai biet no tu dau
	ra. Nen viec tao lan dau nam o day, co ten ham ro rang, chu khong nup
	trong nhip dong bo chung.

	Tao xong thi phan noi dung HTML de `mau_in.dong_bo()` giu dong bo nhu
	moi mau in khac cua tiem.
	"""
	try:
		if frappe.db.exists("Print Format", MAU_IN):
			return 0
		from vagabond.mau_in import doc_mau
		from vagabond.mau_in.le_in import LE_MM

		doc = frappe.get_doc({
			"doctype": "Print Format",
			"name": MAU_IN,
			"doc_type": DT,
			"module": "Vagabond",
			"standard": "No",
			"print_format_type": "Jinja",
			"custom_format": 1,
			"raw_printing": 0,
			"disabled": 0,
			"margin_top": LE_MM, "margin_bottom": LE_MM,
			"margin_left": LE_MM, "margin_right": LE_MM,
			"html": doc_mau("huong_dan_che_bien.html"),
		})
		doc.flags.ignore_permissions = True
		doc.insert(ignore_permissions=True)
		return 1
	except Exception:
		# Khong bao gio duoc lam hong after_migrate.
		frappe.log_error(frappe.get_traceback(), "huong_dan_che_bien: dung mau in")
		return 0


@frappe.whitelist()
def nguon_chep(ma_mon=None, tu_khoa=None):
	"""Các hướng dẫn đã soạn để chép sang món `ma_mon` (bỏ chính nó), kèm ảnh
	món và số bước, số tiêu chí để Bếp chọn đúng món gần giống."""
	_vai_sua()
	from vagabond import tim_kiem

	loc = {"ma_mon": ["!=", ma_mon or ""]}
	ds = frappe.get_all(
		DT, filters=tim_kiem.them_loc(loc, DT, tu_khoa, ["name", "ma_mon", "ten_mon"]),
		fields=["name", "ma_mon", "ten_mon", "nhom_mon", "trang_thai", "modified"],
		order_by="modified desc", limit_page_length=TRAN_NGUON_CHEP,
	)
	anh, dem = {}, {"buoc": {}, "qc": {}}
	ma = [d["ma_mon"] for d in ds if d.get("ma_mon")]
	ten = [d["name"] for d in ds]
	if ma:
		for r in frappe.get_all("Item", filters={"name": ["in", ma]}, fields=["name", "image"]):
			anh[r["name"]] = r.get("image") or ""
	if ten:
		# Đếm một câu cho cả danh sách, không một câu mỗi dòng.
		for k, bang in (("buoc", "Vagabond HDCB Buoc"), ("qc", "Vagabond HDCB QC")):
			for p, n in frappe.db.sql(
					"select parent, count(*) from `tab%s` where parenttype=%%s and parent in %%s group by parent" % bang,
					(DT, tuple(ten))):
				dem[k][p] = n
	for d in ds:
		d["anh"] = anh.get(d["ma_mon"], "")
		d["so_buoc"] = dem["buoc"].get(d["name"], 0)
		d["so_tieu_chi"] = dem["qc"].get(d["name"], 0)
	return {"ds": ds, "phan": phan_cho_man()}


@frappe.whitelist()
def lay_ban_chep(nguon=None, phan=None):
	"""Phần sẽ chép từ hướng dẫn `nguon`. Không ghi gì: màn đặt vào bản đang
	soạn, Bếp soát lại rồi bấm Lưu như thường."""
	_vai_sua()
	import json as _json

	if isinstance(phan, str):
		try:
			phan = _json.loads(phan)
		except ValueError:
			phan = [p.strip() for p in phan.split(",")]
	if not nguon or not frappe.db.exists(DT, nguon):
		frappe.throw("Không thấy hướng dẫn nguồn để chép.")
	doc = frappe.get_doc(DT, nguon)
	tt = {}
	if "an_toan" in (phan or []):
		from vagabond import an_toan_mon as at

		tt = at.doc_mon(doc.ma_mon)["tt"]
	try:
		ra = ban_chep(doc.as_dict(), tt, phan)
	except ValueError as e:
		frappe.throw(str(e))
	ra["ten_nguon"] = doc.ten_mon or doc.ma_mon
	return ra
