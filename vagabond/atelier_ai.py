# -*- coding: utf-8 -*-
"""App AI tự do của Vagabond Atelier, phần chạm hệ (v917, #825 đợt 2).

Hướng đã bàn với Codex và anh Việt duyệt 19/12/2026 (docs/atelier/de-xuat-app-ai-tu-do.md):
- App AI = lời dặn + công cụ CHỈ ĐỌC + lịch chạy. Kết quả là bản nháp trên trang kết quả.
- Mỗi lần chạy chạy bằng quyền của NGƯỜI CHẠY tại lúc chạy: bấm Chạy ngay là người bấm, lịch là
  chủ app. Kết quả chạy bằng quyền ai thì chỉ người đó xem. Chia sẻ app chỉ chia sẻ cách làm.
- Tiền AI giữ trước mỗi lần gọi dưới MỘT khoá chung của tháng (trần app và trần tiệm cùng lúc).

Phần thuần (đọc câu, kiểm cấu hình, lịch, tiền, đọc kết quả): atelier_ai_thuan.py.
Ca kiểm khung: khung/kiem_thu/thu_atelier_ai_917.py; bench: khung/kiem_that/thu_atelier_ai_917.py.
"""

import json

import frappe
from frappe.utils import get_datetime, now_datetime, nowdate

from vagabond import atelier as at
from vagabond import atelier_ai_thuan as ai
from vagabond import tim_kiem as tk

DT_LAN = "Vagabond Atelier Lan Chay"
DT_THANG = "Vagabond Atelier Tien Thang"
VIEC_AI = "atelier_app_ai"
VIEC_NK_CHAY = "Chạy App AI"
VIEC_NK_LUU = "Lưu"


# ------------------------------------------------------------------ quyền, công cụ


def cong_cu_duoc(nguoi=None):
	"""Công cụ người này được dùng, đọc vai thật mỗi lần gọi. v941: thêm nguồn cho mọi bộ phận; mỗi nguồn
	theo quyền đọc doctype của chính nó, không mở rộng quyền ai."""
	nguoi = nguoi or frappe.session.user
	ra = set()
	if at.la_noi_bo(nguoi):
		# Giọng văn và sổ tay là tài liệu chung của nhân viên (màn Sổ tay mở cho mọi nhân viên).
		ra.update(("giong_van", "so_tay"))
	if frappe.has_permission("Item", "read", user=nguoi):
		ra.update(("mon", "mat_hang"))
	if frappe.has_permission("Bin", "read", user=nguoi):
		ra.add("ton_kho")
	if _cty_doanh_so(nguoi) is not False:
		ra.add("doanh_so")
	if frappe.has_permission("Supplier", "read", user=nguoi):
		ra.add("ncc")
	if at.duoc_phan_he("thu_mua", nguoi) and frappe.has_permission("Supplier Quotation", "read", user=nguoi):
		ra.add("bao_gia")
	ra.add("web")
	return [k for k in ai.CONG_CU if k in ra]


# Quyền người dùng (User Permission) giới hạn hoá đơn bán theo các loại này thì doanh số gộp không lọc
# đúng được: không mở nguồn doanh số cho người đó. Giới hạn theo Công ty thì lọc theo công ty được xem.
_GIOI_HAN_HD_BAN = ("Customer", "Sales Invoice", "Warehouse", "Cost Center", "POS Profile", "Branch", "Territory",
	"Customer Group", "Sales Person", "Project")


_VAI_SALES_DOANH_SO = {"Sales User", "Sales Manager"}


def _cty_doanh_so(nguoi):
	"""False: không đọc được doanh số. None: đọc mọi công ty. list: chỉ các công ty này."""
	# Sales đọc doanh số GỘP THEO MÓN dù vai gốc không mở Hoá đơn bán (anh Việt 22/12/2026). Câu SQL không có cột khách.
	if not frappe.has_permission("Sales Invoice", "read", user=nguoi) and not (_VAI_SALES_DOANH_SO & set(frappe.get_roles(nguoi))):
		return False
	from frappe.permissions import get_user_permissions
	up = get_user_permissions(nguoi) or {}
	if any(up.get(k) for k in _GIOI_HAN_HD_BAN):
		return False
	cty = [x.get("doc") for x in (up.get("Company") or []) if x.get("doc")]
	return cty or None


def _tran():
	gt = {}
	for r in frappe.db.sql("select field, value from `tabSingles` where doctype=%s and field in ('tran_app_ai', 'tran_tiem_ai')",
			(at.DT_CD,), as_dict=True):
		gt[r.field] = r.value
	return ai.tran_hieu_luc(gt.get("tran_app_ai"), ai.TRAN_APP_MD), ai.tran_hieu_luc(gt.get("tran_tiem_ai"), ai.TRAN_TIEM_MD)


def _goi_cau_hinh(ch, nguoi=None):
	duoc = cong_cu_duoc(nguoi)
	tran_app, tran_tiem = _tran()
	return {"cau_hinh": ch, "mo_ta": ai.mo_ta(ch), "hoi": ai.hoi_lai(ch.get("loi_dan")) + ai.hoi_lich(ch.get("loi_dan")),
		"cong_cu": [{"k": k, "ten": v["ten"], "giai": v["giai"], "nhom": v["nhom"], "duoc": k in duoc} for k, v in ai.CONG_CU.items()],
		"lich": [{"k": k, "ten": v["ten"], "giai": v["giai"]} for k, v in ai.LICH.items()],
		"tran_app": tran_app, "tran_tiem": tran_tiem, "uoc": _uoc(ch)}


def _uoc(ch):
	"""Số ước mỗi lần chạy để hiện (không phải khoản giữ): mức tối đa của các lần gọi một lượt thường."""
	from vagabond import chi_phi_ai_thuan as cp
	from vagabond import mo_hinh_ai
	gia = cp.gia_cua(_mo_hinh()) or cp.gia_cua(mo_hinh_ai.MO_HINH_MAC_DINH)
	usd = 0.0
	if "web" in (ch.get("cong_cu") or []):
		usd += ai.usd_toi_da(gia, 3000, ai.DAI_RA, 3) * 0.5
	if any(k in ai.NOI_BO for k in ch.get("cong_cu") or []):
		usd += ai.usd_toi_da(gia, 12000, ai.DAI_RA, 0) * 2
	else:
		usd += ai.usd_toi_da(gia, 6000, ai.DAI_RA, 0)
	return int(round(ai.vnd(usd), -2))


def _mo_hinh():
	from vagabond import mo_hinh_ai
	from vagabond.lib import cfg
	return mo_hinh_ai.chon_mo_hinh(cfg().get("tro_ly_mo_hinh"))


# ------------------------------------------------------------------ tạo, lưu, mở


@frappe.whitelist()
def xem_truoc(cau=None, cau_hinh=None):
	"""Bản xem trước App AI từ câu (lần đầu) hoặc từ cấu hình người đang chỉnh trên màn. Không lưu gì."""
	at._chan_neu_tat()
	at._chan_quyen(ai.PHAN_HE)
	nhap = at._doc_json(cau_hinh)
	if isinstance(nhap, dict):
		ch, loi = ai.kiem_cau_hinh(nhap)
	else:
		cau = str(cau or "").strip()[:ai.DAI_LOI_DAN]
		if not cau:
			frappe.throw("Bạn nói hoặc gõ việc app cần làm.")
		ch = ai.mac_dinh(cau)
		duoc = cong_cu_duoc()
		ch["cong_cu"] = [k for k in ch["cong_cu"] if k in duoc] or [k for k in ai.CONG_CU_MAC_DINH if k in duoc] or ["web"]
		ch, loi = ai.kiem_cau_hinh(ch)
	ra = _goi_cau_hinh(ch)
	ra["hoi_lai"] = loi
	return ra


@frappe.whitelist(methods=["POST"])
def luu(cau_hinh=None, cau_goc=None, name=None):
	"""Lưu App AI của chính người đang đăng nhập. Cấu hình kiểm lại toàn bộ, kể cả quyền từng công cụ."""
	cd = at._chan_neu_tat()
	at._chan_quyen(ai.PHAN_HE)
	nguoi = frappe.session.user
	sach, loi = ai.kiem_cau_hinh(at._doc_json(cau_hinh) or {}, duoc=cong_cu_duoc(nguoi))
	if loi:
		frappe.throw("Chưa lưu được app: " + " ".join(loi))
	at._khoa_nguoi(nguoi)
	if name:
		doc = at._app_cua_toi(name, khoa=True)
		if doc.loai != ai.LOAI:
			frappe.throw("App này không phải App AI.")
		if doc.trang_thai != at.TT_DUNG:
			frappe.throw("App này đã tắt, không sửa được nữa. Bạn tạo app mới.")
	else:
		if not at.ac.con_luot(at._so_app(nguoi), cd["toi_da_app"]):
			frappe.throw("Mỗi người giữ tối đa %d app. Tắt bớt app không dùng rồi tạo app mới." % cd["toi_da_app"],
				title="Đủ số app")
		doc = frappe.get_doc({"doctype": at.DT_APP, "trang_thai": at.TT_DUNG})
	cu_lich = doc.get("lich") or ""
	doc.update({"ten": sach["ten"], "phan_he": sach["phan_he"], "loai": ai.LOAI, "mat_hang": None,
		"cau_hinh": json.dumps(sach, ensure_ascii=False, sort_keys=True), "lich": sach["lich"]})
	if sach["lich"] != cu_lich or not doc.get("chay_tiep"):
		doc.chay_tiep = ai.lan_ke(sach["lich"], now_datetime())
	if cau_goc:
		cu_cau = (doc.cau_goc or "").strip()
		doc.cau_goc = (((cu_cau + "\n") if cu_cau else "") + str(cau_goc).strip()[:ai.DAI_LOI_DAN])[-2000:]
	doc.flags.vgb_atelier = True
	doc.save(ignore_permissions=True) if not doc.is_new() else doc.insert(ignore_permissions=True)
	at._ghi_nk(VIEC_NK_LUU, app=doc.name, ket_qua=("Sửa" if name else "Tạo mới") + " App AI")
	return mo_app(doc.name)


def _goi_lan(r, chi_trang_thai=False):
	ra = {"name": r.name, "trang_thai": r.trang_thai, "theo_lich": bool(r.get("theo_lich")),
		"bat_dau": str(r.bat_dau or ""), "xong_luc": str(r.xong_luc or ""), "tien": int(round(float(r.tien_that or 0))),
		"loi": r.loi or "", "da_xem": bool(r.da_xem), "lan_nay": r.get("lan_nay") or ""}
	if not chi_trang_thai:
		try:
			ra["ket_qua"] = json.loads(r.ket_qua or "null")
		except ValueError:
			ra["ket_qua"] = None
	return ra


def _lan_cua(app, nguoi, n=10):
	return frappe.get_all(DT_LAN, filters={"app": app, "nguoi": nguoi},
		fields=["name", "trang_thai", "theo_lich", "bat_dau", "xong_luc", "tien_that", "loi", "da_xem", "ket_qua", "lan_nay"],
		order_by="creation desc", limit_page_length=n)


@frappe.whitelist()
def mo_app(name=None):
	"""Màn một App AI: cấu hình, các lần chạy CỦA NGƯỜI ĐANG XEM, kết quả mới nhất của họ."""
	at._chan_neu_tat()
	doc, la_chu = at._app_dung_duoc(name)
	if doc.loai != ai.LOAI:
		frappe.throw("App này không phải App AI.")
	if doc.trang_thai != at.TT_DUNG:
		frappe.throw("App này đã tắt.", frappe.DoesNotExistError)
	nguoi = frappe.session.user
	ch, loi = ai.kiem_cau_hinh(at._cau_hinh(doc), duoc=cong_cu_duoc(nguoi))
	lan = _lan_cua(doc.name, nguoi)
	moi = lan[0] if lan else None
	if moi and moi.trang_thai == ai.TT_XONG:
		# Mở app là đã thấy kết quả mới nhất, kết quả cũ hơn đã bị thay: đánh dấu MỌI lần xong chưa xem
		# của người này, để nhãn "Có kết quả mới" (atelier._app_ai_co_ket_qua_moi) cùng điều kiện với màn.
		_xem_het(doc.name, nguoi)
		moi.da_xem = 1
	tran_app, _t = _tran()
	ra = _goi_cau_hinh(ch, nguoi)
	ra.update({"name": doc.name, "ten": doc.ten, "loai": ai.LOAI, "loi": loi, "cua_toi": la_chu, "chia_se": bool(doc.chia_se),
		"chu_ten": "" if la_chu else at._ten_nguoi(doc.owner), "bo_phan": at.bo_phan_cua(doc.owner) if (la_chu or doc.chia_se) else "",
		"chay_tiep": str(doc.get("chay_tiep") or "") if la_chu else "", "lan": [_goi_lan(r, True) for r in lan],
		"moi": _goi_lan(moi) if moi else None, "da_dung_thang": int(round(_da_dung(ai.thang_cua(now_datetime()), app=doc.name))),
		"tran_app": tran_app, "luot_con": max(0, ai.TOI_DA_CHAY_NGAY - _dem_chay_hom_nay(nguoi))})
	return ra


@frappe.whitelist()
def lan_chay(name=None):
	"""Một lần chạy, để màn hỏi lại tới khi xong. Chỉ người chạy xem được."""
	if not name or not frappe.db.exists(DT_LAN, name):
		frappe.throw("Không tìm thấy lần chạy này.", frappe.DoesNotExistError)
	r = frappe.get_doc(DT_LAN, name)
	if r.nguoi != frappe.session.user:
		frappe.throw("Lần chạy này của tài khoản khác.", frappe.PermissionError)
	_ket_neu_chet(r)
	if r.trang_thai == ai.TT_XONG and not r.da_xem:
		_xem_het(r.app, r.nguoi, toi=r.creation)
		r.da_xem = 1
	return _goi_lan(r)


def _xem_het(app, nguoi, toi=None):
	"""Đánh dấu đã xem mọi lần xong của người này trên app (tới lần `toi` nếu có: lần mới hơn chưa thấy)."""
	loc = {"app": app, "nguoi": nguoi, "trang_thai": ai.TT_XONG, "da_xem": 0}
	if toi:
		loc["creation"] = ["<=", toi]
	for n in frappe.get_all(DT_LAN, filters=loc, pluck="name", limit_page_length=0):
		frappe.db.set_value(DT_LAN, n, "da_xem", 1, update_modified=False)


def _ket_neu_chet(r):
	"""Việc nền đã chết (chạy quá 15 phút từ lúc máy nhận, hoặc chờ hàng đợi quá 2 giờ): ghi lỗi để người
	bấm chạy lại (khoản giữ vẫn theo luật giữ). Chờ hàng đợi lâu chưa phải chết (Codex #881)."""
	cau = ai.lan_chet(r.trang_thai, get_datetime(r.bat_dau) if r.bat_dau else None,
		get_datetime(r.chay_luc) if r.get("chay_luc") else None, now_datetime())
	if cau:
		frappe.db.set_value(DT_LAN, r.name, {"trang_thai": ai.TT_LOI, "loi": cau}, update_modified=False)
		r.trang_thai, r.loi = ai.TT_LOI, cau


def _dem_chay_hom_nay(nguoi):
	return frappe.db.count(DT_LAN, {"nguoi": nguoi, "theo_lich": 0, "creation": [">=", nowdate() + " 00:00:00"]})


@frappe.whitelist(methods=["POST"])
def chay(name=None, lan_nay=None, bo_hoi=0):
	"""Bấm Chạy ngay: xếp một lần chạy nền bằng quyền của người bấm. Đang có lần chạy của người này
	cho app này thì trả lần đó, không xếp thêm (bấm hai lần).

	v941: lan_nay là ô "Lần này làm gì" (dặn thêm cho riêng lần chạy này). Lời dặn còn thiếu điều cần biết
	(ai.hoi_lai) mà ô này trống thì trả {"hoi": [...]}, KHÔNG xếp lần chạy, không tốn tiền; bo_hoi=1 là người
	dùng bấm chạy luôn để AI tự chọn."""
	at._chan_neu_tat()
	doc, _la_chu = at._app_dung_duoc(name)
	if doc.loai != ai.LOAI or doc.trang_thai != at.TT_DUNG:
		frappe.throw("App này đã tắt hoặc không phải App AI.")
	nguoi = frappe.session.user
	_sach, loi = ai.kiem_cau_hinh(at._cau_hinh(doc), duoc=cong_cu_duoc(nguoi))
	if loi:
		frappe.throw("Chưa chạy được: " + " ".join(loi))
	lan_nay, loi_ln = ai.kiem_lan_nay(lan_nay)
	if loi_ln:
		frappe.throw(loi_ln)
	if not lan_nay and not frappe.utils.cint(bo_hoi):
		hoi = ai.hoi_lai(_sach["loi_dan"])
		if hoi:
			return {"hoi": hoi}
	at._khoa_nguoi(nguoi)
	for r in frappe.get_all(DT_LAN, filters={"app": doc.name, "nguoi": nguoi, "trang_thai": ai.TT_CHAY},
			fields=["name", "trang_thai", "bat_dau", "chay_luc", "loi"], limit_page_length=5):
		_ket_neu_chet(r)
		if r.trang_thai == ai.TT_CHAY:
			return {"lan": r.name, "da_co": True}
	if _dem_chay_hom_nay(nguoi) >= ai.TOI_DA_CHAY_NGAY:
		frappe.throw("Hôm nay bạn đã chạy App AI đủ %d lần. Mai chạy tiếp." % ai.TOI_DA_CHAY_NGAY, title="Hết lượt")
	_can_khoa_ai()
	lan = _tao_lan(doc, nguoi, theo_lich=0, lan_nay=lan_nay)
	at._ghi_nk(VIEC_NK_CHAY, app=doc.name, ket_qua="Chạy ngay")
	frappe.enqueue("vagabond.atelier_ai.chay_nen", queue="long", timeout=900, enqueue_after_commit=True, lan=lan)
	return {"lan": lan, "da_co": False}


def _can_khoa_ai():
	from vagabond.lib import cfg, key
	if not key(cfg(), "tro_ly_khoa"):
		frappe.throw("Chưa có khoá AI trong Cài đặt (ô khoá Trợ lý) nên App AI chưa chạy được. Báo quản trị hệ thống.")


def _tao_lan(doc, nguoi, theo_lich, ky="", lan_nay=""):
	luc = now_datetime()
	d = frappe.get_doc({"doctype": DT_LAN, "app": doc.name, "nguoi": nguoi, "thang": ai.thang_cua(luc),
		"trang_thai": ai.TT_CHAY, "theo_lich": theo_lich, "bat_dau": luc, "lan_nay": lan_nay or "",
		"khoa": ("%s:%s" % (doc.name, ky)) if ky else None})
	d.flags.vgb_atelier = True
	d.insert(ignore_permissions=True)
	return d.name


# ------------------------------------------------------------------ sổ tiền


def _khoa_thang(thang):
	"""Khoá chung của tháng: MỘT dòng cho mọi app, để kiểm và giữ cả trần app lẫn trần tiệm nối tiếp nhau."""
	if not frappe.db.exists(DT_THANG, thang):
		try:
			d = frappe.get_doc({"doctype": DT_THANG, "thang": thang})
			d.flags.vgb_atelier = True
			d.insert(ignore_permissions=True)
		except frappe.DuplicateEntryError:
			frappe.clear_messages()
	frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT_THANG, thang)


def _da_dung(thang, app=None):
	loc = {"thang": thang}
	if app:
		loc["app"] = app
	dong = frappe.get_all(DT_LAN, filters=loc, fields=["tien_that", "giu", "giu_tt", "giu_luc"], limit_page_length=0)
	return ai.dang_tinh(dong, now_datetime())


def _giu(lan, so_tien):
	"""Giữ tiền cho MỘT lần gọi. Kiểm sau khi lấy khoá chung, tính cả khoản đang giữ. Commit để
	việc nền khác thấy ngay. Trả '' hoặc câu báo không đủ trần."""
	tran_app, tran_tiem = _tran()
	r = frappe.db.get_value(DT_LAN, lan, ["app", "thang"], as_dict=True)
	_khoa_thang(r.thang)
	ly_do = ai.ly_do_khong_giu(_da_dung(r.thang, app=r.app), _da_dung(r.thang), so_tien, tran_app, tran_tiem)
	if not ly_do:
		frappe.db.set_value(DT_LAN, lan, {"giu": so_tien, "giu_tt": ai.GIU_CHUA, "giu_luc": now_datetime()},
			update_modified=False)
	frappe.db.commit()
	return ly_do


def _da_gui(lan):
	"""Đánh dấu ngay TRƯỚC khi gọi mạng: từ đây khoản giữ không tự hoàn."""
	frappe.db.set_value(DT_LAN, lan, "giu_tt", ai.GIU_DA, update_modified=False)
	frappe.db.commit()


def _quyet_toan(lan, so_tien_that):
	"""Gọi xong: cộng tiền thật, trả khoản giữ. Dưới khoá tháng để phép cộng không lẫn với lượt khác."""
	r = frappe.db.get_value(DT_LAN, lan, ["thang", "tien_that"], as_dict=True)
	_khoa_thang(r.thang)
	frappe.db.set_value(DT_LAN, lan, {"tien_that": float(r.tien_that or 0) + float(so_tien_that or 0), "giu": 0, "giu_tt": ""},
		update_modified=False)
	frappe.db.commit()


# ------------------------------------------------------------------ gọi AI


class DungLai(Exception):
	"""Dừng lượt có chủ ý (chạm trần, mất quyền): ghi Tạm dừng, không phải lỗi máy."""


class ChuaGui(DungLai):
	"""Dừng mà CHẮC CHẮN chưa có gì ra mạng (thiếu khoá, thiếu thư viện, trần ngày chặn tại máy chủ):
	khoản giữ của lần gọi này được trả lại. Lỗi mạng không rõ kết quả KHÔNG dùng lớp này."""


def _tra_giu(lan):
	r = frappe.db.get_value(DT_LAN, lan, ["thang"], as_dict=True)
	_khoa_thang(r.thang)
	frappe.db.set_value(DT_LAN, lan, {"giu": 0, "giu_tt": ""}, update_modified=False)
	frappe.db.commit()


def _goi_mot(lan, than, so_tim, goi_ai=None):
	"""Một lần gọi /v1/messages có giữ tiền. Trả JSON câu trả lời. goi_ai(than) để ca bench thay mạng
	(trả (json, mo_hinh))."""
	from vagabond import chi_phi_ai_thuan as cp
	mo_hinh = than["model"]
	gia = cp.gia_cua(mo_hinh)
	if gia is None:
		raise DungLai("Mô hình AI đang chọn chưa có trong bảng giá nên không giữ được tiền. Báo quản trị hệ thống chọn mô hình khác.")
	giu = ai.vnd(ai.usd_toi_da(gia, ai.so_byte(than), than["max_tokens"], so_tim))
	ly_do = _giu(lan, giu)
	if ly_do:
		raise DungLai(ly_do)
	_da_gui(lan)
	try:
		if goi_ai:
			j, mo_hinh = goi_ai(than)
		else:
			j, mo_hinh = _goi_that(than)
	except ChuaGui:
		_tra_giu(lan)
		raise
	usage = j.get("usage") if isinstance(j, dict) else None
	usd = cp.tinh_usd(mo_hinh, usage) if isinstance(usage, dict) and usage else None
	tim = 0
	if isinstance(j, dict):
		tim = int((((j.get("usage") or {}).get("server_tool_use") or {}).get("web_search_requests")) or 0)
	# Không đọc được usage thì quyết toán bằng đúng khoản đã giữ (bảo thủ, không tự hoàn).
	that = ai.vnd(usd + tim * ai.GIA_TIM_USD) if usd is not None else giu
	_quyet_toan(lan, that)
	return j


def _goi_that(than):
	try:
		import requests
	except ImportError:
		raise ChuaGui("Máy chủ thiếu thư viện gọi AI. Báo quản trị hệ thống.")
	from vagabond import mo_hinh_ai, tro_ly_loi
	from vagabond.lib import cfg, key
	khoa = key(cfg(), "tro_ly_khoa")
	if not khoa:
		raise ChuaGui("Chưa có khoá AI trong Cài đặt (ô khoá Trợ lý).")

	def dung(m):
		t = dict(than)
		t["model"] = m
		return t

	r, mo_hinh = mo_hinh_ai.goi(requests, khoa, than["model"], dung, 180, viec=VIEC_AI)
	if getattr(r, "vuot_tran", False):
		# Trần chi AI mỗi ngày chặn ngay tại máy chủ, không gọi mạng: trả khoản giữ.
		raise ChuaGui(tro_ly_loi.loi_mo_hinh(r.status_code, r.json(), mo_hinh))
	if r.status_code >= 400:
		try:
			t = r.json()
		except Exception:
			t = getattr(r, "text", "")[:2000]
		raise RuntimeError(tro_ly_loi.loi_mo_hinh(r.status_code, t, mo_hinh))
	return r.json() or {}, mo_hinh


def _than(mo_hinh, he_thong, cau):
	from vagabond import mo_hinh_ai
	return mo_hinh_ai.than_yeu_cau(mo_hinh, he_thong, cau, ai.DAI_RA, 0)


def _buoc_web(lan, ch, goi_ai=None, lan_nay=""):
	"""Lượt 1: chỉ lời dặn + công cụ tìm của Anthropic. Không công cụ nội bộ, không số của tiệm."""
	from vagabond import mo_hinh_ai
	mo_hinh = _mo_hinh()
	than = _than(mo_hinh, ai.HE_THONG_WEB, ai.cau_web(ch["loi_dan"], lan_nay))
	than["tools"] = [{"type": "web_search_20260318" if mo_hinh_ai.doi_moi(mo_hinh) else "web_search_20250305",
		"name": "web_search", "max_uses": ai.TOI_DA_TIM,
		"user_location": {"type": "approximate", "country": "VN", "timezone": "Asia/Ho_Chi_Minh", "city": "Ho Chi Minh City"}}]
	khoi = []
	for _v in range(ai.VONG_WEB):
		t = dict(than)
		if khoi:
			t["messages"] = than["messages"] + [{"role": "assistant", "content": khoi}]
		j = _goi_mot(lan, t, ai.TOI_DA_TIM, goi_ai)
		khoi = khoi + list(j.get("content") or [])
		if j.get("stop_reason") != "pause_turn":
			break
	cho_phep = ai.link_web(khoi)
	gc = ai.doc_ghi_chep(ai.chu_cuoi({"content": khoi}), cho_phep)
	if gc is None:
		raise RuntimeError("Máy chưa đọc được kết quả tìm trên mạng. Bấm Chạy ngay để thử lại.")
	return gc, cho_phep


def _chay_cong_cu(ten, dau_vao, ch, nguoi):
	"""Chạy MỘT công cụ chỉ đọc bằng quyền người chạy. Công cụ không bật trong app thì từ chối."""
	k = ai.TEN_CONG_CU.get(ten)
	if not k or k not in (ch.get("cong_cu") or []) or k not in cong_cu_duoc(nguoi):
		return {"loi": "Công cụ này không được bật cho app."}
	dau_vao = dau_vao if isinstance(dau_vao, dict) else {}
	if k == "giong_van":
		return _doc_giong_van()
	if k == "mon":
		return _doc_mon(str(dau_vao.get("tim") or "").strip()[:60])
	if k == "so_tay":
		return _doc_so_tay(str(dau_vao.get("hoi") or dau_vao.get("tim") or "").strip()[:200])
	if k == "ton_kho":
		return _doc_ton_kho(str(dau_vao.get("tim") or "").strip()[:60])
	if k == "doanh_so":
		return _doc_doanh_so(dau_vao.get("so_ngay"), str(dau_vao.get("tim") or "").strip()[:60], nguoi, dau_vao.get("xep"))
	if k == "mat_hang":
		tim = str(dau_vao.get("tim") or "").strip()[:60]
		loc = {"disabled": 0, "is_purchase_item": 1}
		if tim:
			loc = tk.them_loc(loc, "Item", tim, ["item_name"])
		ds = frappe.get_list("Item", filters=loc, fields=["name as ma", "item_name as ten", "item_group as nhom", "stock_uom as don_vi"],
			order_by="item_name asc", limit_page_length=30)
		return {"dong": ds}
	if k == "ncc":
		tim = str(dau_vao.get("tim") or "").strip()[:60]
		loc = {"disabled": 0}
		if tim:
			loc = tk.them_loc(loc, "Supplier", tim, ["supplier_name"])
		ds = frappe.get_list("Supplier", filters=loc, fields=["name as ma", "supplier_name as ten", "supplier_group as nhom"],
			order_by="supplier_name asc", limit_page_length=30)
		return {"dong": ds}
	if k == "bao_gia":
		ma = str(dau_vao.get("ma") or "").strip()[:140]
		if not ma or not frappe.db.exists("Item", ma) or not frappe.has_permission("Item", "read", doc=ma, user=nguoi):
			return {"loi": "Không có mặt hàng mã này. Tìm mã bằng doc_mat_hang trước."}
		dl = at.tm.doc_du_lieu(ma) or {}
		bg = _bao_gia_duoc_xem(dl.get("bao_gia") or [])
		bg = sorted(bg, key=lambda d: d.get("ngay") or "", reverse=True)[:15]
		return {"mat_hang": (dl.get("mon") or {}).get("ten"), "don_vi_kho": (dl.get("mon") or {}).get("dvt_kho"),
			"gia_dang_mua_mot_don_vi_kho": dl.get("gia_dang_mua"), "vat_phan_tram": dl.get("vat"),
			"dong": [{k2: d.get(k2) for k2 in ("ten_ncc", "ngay", "han", "xac_nhan", "uom", "he_so", "gia", "phi_giao")} for d in bg]}
	return {"loi": "Công cụ không có."}


def _doc_giong_van():
	"""Giọng văn AI của thương hiệu The Vagabond: bản Marketing lưu, chưa lưu thì bản đi kèm mã (bai_dang)."""
	from vagabond import bai_dang
	gv = bai_dang._giong_van()
	if not str(gv or "").strip():
		return {"loi": "Chưa có giọng văn. Marketing lưu ở màn Giọng văn AI."}
	return {"giong_van": ai.cat_byte(gv, ai.tran_ket_qua("giong_van") - 400)}


def _doc_mon(tim):
	"""Món đang bán (một bộ lọc với Gửi món: đang bán, có giá, không phải mẫu biến thể), theo quyền người chạy."""
	from vagabond import goi_mon_ban, hop_thu_don
	from vagabond import google_merchant as gm
	loc = dict(hop_thu_don._LOC_BAN)
	if tim:
		loc = tk.them_loc(loc, "Item", tim, ["item_name"])
	ds = frappe.get_list("Item", filters=loc, fields=hop_thu_don._COT_THE, order_by="modified desc", limit_page_length=31)
	kq = {"dong": [{"ma": x.name, "ten": x.item_name or x.name, "nhom": x.item_group or "", "gia": int(x.standard_rate or 0),
		"mo_ta": goi_mon_ban.mo_ta_ngan(x.description, 300), "anh": gm.anh_tuyet_doi(x.image)} for x in ds[:30]]}
	if len(ds) > 30:
		kq["con_nua"] = "Còn món khác chưa hiện; tìm theo tên món để đọc đúng món."
	return kq


def _doc_so_tay(hoi):
	"""Mục sổ tay sát câu hỏi (một phép chọn với trợ lý hướng dẫn)."""
	from vagabond import tro_ly_so_tay as st
	if not hoi:
		return {"loi": "Cần câu hỏi hay chủ đề để tìm trong sổ tay."}
	muc = st.chon_muc(hoi, st.so_tay(), so_muc=4)
	if not muc:
		return {"loi": "Sổ tay chưa có mục sát câu này."}
	return {"so_tay": ai.cat_byte(st.gon_tu_lieu(muc, 6000), ai.tran_ket_qua("so_tay") - 400)}


def _doc_ton_kho(tim):
	"""Tồn từng kho của mặt hàng có quản lý kho, theo quyền đọc Item và Bin của người chạy. Xếp tồn thực tăng dần
	TRƯỚC khi cắt trần (Codex #924): việc canh hàng sắp hết không bỏ sót mặt hàng nằm cuối bảng chữ cái."""
	loc = {"disabled": 0, "is_stock_item": 1}
	if tim:
		loc = tk.them_loc(loc, "Item", tim, ["item_name"])
	ma = frappe.get_list("Item", filters=loc, pluck="name", limit_page_length=0)
	if not ma:
		return {"dong": []}
	bin_ = frappe.get_list("Bin", filters={"item_code": ["in", ma]}, fields=["item_code", "warehouse", "actual_qty",
		"projected_qty"], order_by="actual_qty asc, item_code asc", limit_page_length=ai.TOI_DA_TON_KHO + 1)
	con_nua = len(bin_) > ai.TOI_DA_TON_KHO
	bin_ = bin_[:ai.TOI_DA_TON_KHO]
	ten = {m.name: m for m in frappe.get_all("Item", filters={"name": ["in", list({b.item_code for b in bin_}) or [""]]},
		fields=["name", "item_name", "stock_uom"])}
	ra = []
	for b in bin_:
		m = ten.get(b.item_code)
		ra.append({"ma": b.item_code, "ten": m.item_name if m else b.item_code, "kho": b.warehouse,
			"ton": float(b.actual_qty or 0), "du_kien": float(b.projected_qty or 0), "don_vi": m.stock_uom if m else ""})
	kq = {"dong": ra}
	if con_nua:
		kq["con_nua"] = "Còn dòng tồn cao hơn chưa hiện; tìm theo tên để xem mặt hàng cụ thể."
	return kq


def _doc_doanh_so(so_ngay, tim, nguoi, xep=None):
	"""Số bán, tiền bán trước thuế từng món trong N ngày, gộp theo món ở máy chủ cơ sở dữ liệu. KHÔNG có cột
	nào của khách (anh Việt 19/12: AI không đọc dữ liệu khách). Chỉ hoá đơn đã gửi, trừ hàng trả."""
	cty = _cty_doanh_so(nguoi)
	if cty is False:
		return {"loi": "Tài khoản này không được đọc doanh số."}
	try:
		n = int(so_ngay)
	except (TypeError, ValueError):
		n = ai.SO_NGAY_DOANH_SO
	n = min(max(n, 1), ai.TOI_DA_NGAY_DOANH_SO)
	from frappe.utils import add_days
	tu = add_days(nowdate(), -(n - 1))
	den = nowdate()
	dk = ["s.docstatus = 1", "s.posting_date between %(tu)s and %(den)s"]
	tham = {"tu": tu, "den": den}
	if cty:
		dk.append("s.company in %(cty)s")
		tham["cty"] = tuple(cty)
	if tim:
		dk.append("i.item_name like %(tim)s")
		tham["tim"] = "%" + tim.replace("%", "").replace("_", "") + "%"
	ds = frappe.db.sql("""select i.item_code ma, max(i.item_name) ten, sum(i.qty) so, sum(i.base_net_amount) tien,
		count(distinct s.name) so_hd from `tabSales Invoice Item` i join `tabSales Invoice` s on s.name = i.parent
		where %s group by i.item_code order by so %s, i.item_code limit 31""" % (" and ".join(dk),
		"asc" if xep == "tang" else "desc"), tham, as_dict=True)
	kq = {"tu_ngay": str(tu), "den_ngay": str(den), "dong": [{"ma": r.ma, "ten": r.ten, "so_ban": float(r.so or 0),
		"tien_truoc_thue": int(round(float(r.tien or 0))), "so_hoa_don": int(r.so_hd or 0)} for r in ds[:30]]}
	if len(ds) > 30:
		kq["con_nua"] = "Còn món khác chưa hiện; đổi xep để xem đầu kia, hoặc tìm theo tên món."
	return kq


def _bao_gia_duoc_xem(dong):
	"""Chỉ giữ dòng của báo giá mà NGƯỜI CHẠY đọc được (quyền từng chứng từ, User Permission theo
	nhà cung cấp, công ty). frappe.get_list lọc theo người đang đăng nhập: chay_nen đã đổi sang người chạy."""
	ten = sorted({d.get("bao_gia") for d in dong if d.get("bao_gia")})
	if not ten:
		return []
	duoc = set(frappe.get_list("Supplier Quotation", filters={"name": ["in", ten]}, pluck="name", limit_page_length=0))
	return [d for d in dong if d.get("bao_gia") in duoc]


def _buoc_noi_bo(lan, ch, ghi_chep, cho_phep, nguoi, goi_ai=None, lan_nay=""):
	"""Lượt 2: công cụ nội bộ chỉ đọc, nhận ghi chép web dạng chữ, KHÔNG có công cụ tìm web."""
	than = _than(_mo_hinh(), ai.HE_THONG_NOI_BO, ai.cau_noi_bo(ch["loi_dan"], ghi_chep, nowdate(), lan_nay))
	anh_duoc = set()
	cong_cu = ai.khai_cong_cu(ch.get("cong_cu"))
	if cong_cu:
		than["tools"] = cong_cu
	tin = list(than["messages"])
	for vong in range(ai.VONG_NOI_BO):
		t = dict(than)
		t["messages"] = tin
		cuoi = vong == ai.VONG_NOI_BO - 1 or ai.so_byte(tin) > ai.TRAN_NGU_CANH
		if cuoi and "tools" in t:
			# Hết vòng hay hết trần ngữ cảnh: cấm gọi công cụ, bắt trả lời bằng điều đã đọc. Giữ khai công cụ
			# vì lịch sử có khối tool_use; tool_choice none được mọi đời mô hình nhận.
			t["tool_choice"] = {"type": "none"}
			nhac = {"type": "text", "text": "Đã hết lượt đọc. Trả lời ngay bằng khối JSON theo khuôn."}
			cuoi_tin = tin[-1]
			if cuoi_tin.get("role") == "user" and isinstance(cuoi_tin.get("content"), list):
				t["messages"] = tin[:-1] + [{"role": "user", "content": list(cuoi_tin["content"]) + [nhac]}]
		j = _goi_mot(lan, t, 0, goi_ai)
		dung = [b for b in (j.get("content") or []) if isinstance(b, dict) and b.get("type") == "tool_use"]
		if j.get("stop_reason") != "tool_use" or not dung or cuoi:
			kq = ai.doc_ket_qua(ai.chu_cuoi(j), cho_phep, anh_duoc)
			if kq is None:
				raise RuntimeError("Máy chưa đọc được kết quả của AI. Bấm Chạy ngay để thử lại.")
			return kq
		tin = tin + [{"role": "assistant", "content": j.get("content")}]
		tra = []
		for b in dung:
			try:
				v = _chay_cong_cu(b.get("name"), b.get("input"), ch, nguoi)
			except frappe.PermissionError:
				frappe.clear_messages()
				v = {"loi": "Tài khoản này không được đọc phần này."}
			k = ai.TEN_CONG_CU.get(b.get("name"))
			if k in ai.CO_ANH:
				anh_duoc |= ai.anh_tu_ket_qua(v)
			tra.append({"type": "tool_result", "tool_use_id": b.get("id"), "content": ai.cat_json(v, ai.tran_ket_qua(k))})
		tin = tin + [{"role": "user", "content": tra}]
	raise RuntimeError("AI chưa trả lời xong. Bấm Chạy ngay để thử lại.")


def chay_nen(lan, goi_ai=None):
	"""Việc nền của một lần chạy. Kiểm lại mọi điều kiện ở đây (công tắc, app, quyền thật của người
	chạy): giữa lúc xếp và lúc chạy có thể đã đổi. goi_ai để ca bench thay lời gọi mạng."""
	nguoi_cu = frappe.session.user
	try:
		r = frappe.get_doc(DT_LAN, lan)
		if r.trang_thai != ai.TT_CHAY or r.chay_luc:
			return "bo-qua"
		# Nhận lần chạy: từ đây mới tính hạn chạy. Chỉ một việc nền nhận được (chay_luc còn trống).
		k = frappe.db.sql("select trang_thai, chay_luc from `tab%s` where name=%%s for update" % DT_LAN, (lan,), as_dict=True)
		if not k or k[0].trang_thai != ai.TT_CHAY or k[0].chay_luc:
			return "bo-qua"
		frappe.db.set_value(DT_LAN, lan, "chay_luc", now_datetime(), update_modified=False)
		frappe.db.commit()
		frappe.set_user(r.nguoi)
		doc = frappe.get_doc(at.DT_APP, r.app)
		if at.cai_dat()["tat"] or doc.trang_thai != at.TT_DUNG or doc.loai != ai.LOAI:
			raise DungLai("App đã tắt hoặc Vagabond Atelier đang tắt.")
		if not frappe.db.get_value("User", r.nguoi, "enabled") or not at.duoc_phan_he(doc.phan_he, r.nguoi):
			raise DungLai("Người chạy không còn quyền dùng app này.")
		if doc.owner != r.nguoi and not at._cung_bo_phan(doc, r.nguoi):
			raise DungLai("App không còn chia sẻ cho bộ phận của người chạy.")
		ch, loi = ai.kiem_cau_hinh(at._cau_hinh(doc), duoc=cong_cu_duoc(r.nguoi))
		if loi:
			raise DungLai("Cấu hình app không còn hợp lệ: " + " ".join(loi))
		gc, cho_phep = ([], set())
		lan_nay = r.get("lan_nay") or ""
		if "web" in ch["cong_cu"]:
			gc, cho_phep = _buoc_web(lan, ch, goi_ai, lan_nay)
		kq = _buoc_noi_bo(lan, ch, gc, cho_phep, r.nguoi, goi_ai, lan_nay)
		frappe.db.set_value(DT_LAN, lan, {"trang_thai": ai.TT_XONG, "ket_qua": json.dumps(kq, ensure_ascii=False),
			"xong_luc": now_datetime(), "loi": ""}, update_modified=False)
		frappe.db.commit()
		return "xong"
	except Exception as e:
		frappe.db.rollback()
		dung = isinstance(e, DungLai)
		if not dung:
			frappe.log_error(title="atelier: app ai %s" % lan, message=frappe.get_traceback())
		cau = str(e) if isinstance(e, (DungLai, RuntimeError, frappe.ValidationError)) else "App AI chạy chưa được. Bấm Chạy ngay để thử lại."
		try:
			frappe.db.set_value(DT_LAN, lan, {"trang_thai": ai.TT_DUNG if dung else ai.TT_LOI, "loi": cau[:500],
				"xong_luc": now_datetime()}, update_modified=False)
			frappe.db.commit()
		except Exception:
			pass
		return "dung" if dung else "loi"
	finally:
		frappe.set_user(nguoi_cu)


# ------------------------------------------------------------------ lịch


def chay_lich(ds_app=None, bay_gio=None):
	"""Lịch mỗi giờ: App AI tới hạn thì xếp một lần chạy bằng quyền CHỦ APP, mỗi kỳ một lần (khoá kỳ).
	Trần số app mỗi lượt; app chưa tới lượt để lượt sau, không chặn app mới. ds_app: ca bench truyền app của ca."""
	if at.cai_dat()["tat"]:
		return 0
	bay_gio = bay_gio or now_datetime()
	loc = {"loai": ai.LOAI, "trang_thai": at.TT_DUNG, "lich": ["in", ["sang", "tuan", "thang"]], "chay_tiep": ["<=", bay_gio]}
	if ds_app is not None:
		if not ds_app:
			return 0
		loc["name"] = ["in", list(ds_app)]
	xep = 0
	for a in frappe.get_all(at.DT_APP, filters=loc, fields=["name", "owner", "lich", "chay_tiep"], order_by="chay_tiep asc",
			limit_page_length=ai.TOI_DA_LICH_MOI_LUOT):
		try:
			doc = frappe.get_doc(at.DT_APP, a.name)
			ky = ai.ky_cua(a.lich, get_datetime(a.chay_tiep))
			frappe.db.set_value(at.DT_APP, a.name, "chay_tiep", ai.lan_ke(a.lich, bay_gio), update_modified=False)
			if frappe.db.exists(DT_LAN, {"khoa": "%s:%s" % (a.name, ky)}):
				frappe.db.commit()
				continue
			lan = _tao_lan(doc, a.owner, theo_lich=1, ky=ky)
			frappe.db.commit()
			frappe.enqueue("vagabond.atelier_ai.chay_nen", queue="long", timeout=900, lan=lan)
			xep += 1
		except frappe.DuplicateEntryError:
			frappe.db.rollback()
		except Exception:
			frappe.db.rollback()
			frappe.log_error(title="atelier: lich app ai %s" % a.name, message=frappe.get_traceback())
	return xep


# ------------------------------------------------------------------ quyền đọc qua Desk


def dieu_kien_doc_lan(user=None):
	user = user or frappe.session.user
	if at._la_he_thong(user):
		return ""
	return "`tab%s`.nguoi = %s" % (DT_LAN, frappe.db.escape(user))


def co_quyen_doc_lan(doc, ptype=None, user=None):
	user = user or frappe.session.user
	return at._la_he_thong(user) or doc.nguoi == user
