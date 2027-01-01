"""v818 #760 phần nền + M01 + M02: quét cơ hội bán hàng và màn Hôm nay. Phép thuần ở co_hoi_thuan.py.

Chỉ MÔ PHỎNG: máy tìm khách chưa chốt, kiểm trước khi liên hệ (đồng ý, danh sách không nhận tin,
trần liên hệ, khiếu nại, đơn mới, cửa sổ chat, giờ) rồi ghi "sẽ làm gì" vào cơ hội. Không gửi gì
cho khách, không đổi đơn, không ghi sổ. Chế độ từng quy tắc và nút dừng khẩn đổi ở màn Hôm nay,
chỉ giám đốc đổi được; mặc định Tắt nên deploy xong chưa có gì chạy.
"""

import datetime
import json

import frappe
from vagabond.quyen_vao import kiem_doc_o
from frappe.utils import add_to_date, cint, get_datetime, now_datetime

from vagabond import chat_rieng, kenh_sonneto
from vagabond import co_hoi_thuan as T

from vagabond.bo_loc_luu import tri_sach

DT = "Vagabond Co Hoi"
CAI_DAT = "Vagabond Settings"
DT_HT = "Vagabond Hoi Thoai"
DT_FORM = "Vagabond Form Khach"
DT_WEB = "Vagabond Don Web"
DT_HO_SO = "Vagabond Ho So CRM"
KHOA_QUET = "vgb_co_hoi_quet"
KHOA_CHE_DO = "vgb_co_hoi_che_do"
TRANG = 500  # mỗi lần đọc một trang; đọc tới hết trang, không cắt cứng (sổ mẫu lỗi loại 2)

XEM = ("Sales User", "Sales Manager", "System Manager", "VGB - Quản lý cửa hàng", "Marketing", "Giám đốc", "AP Giám đốc")
# Xem hết mọi cơ hội; người chỉ có Sales User thấy cơ hội của mình và cơ hội chưa gán ai.
XEM_HET = ("Sales Manager", "System Manager", "VGB - Quản lý cửa hàng", "Marketing", "Giám đốc", "AP Giám đốc")
LAM = ("Sales User", "Sales Manager", "System Manager", "VGB - Quản lý cửa hàng", "Giám đốc", "AP Giám đốc")
# Đổi chế độ quy tắc và dừng khẩn: chính sách, chỉ giám đốc (không gồm System Manager, như #764).
CHINH_SACH = ("Giám đốc", "AP Giám đốc")


TRUONG_MOI = {
	"Vagabond Settings": [
		{"fieldname": "sec_co_hoi", "fieldtype": "Section Break", "insert_after": "bao_cao_sang_trang_thai",
			"label": "Cơ hội bán hàng (màn Hôm nay)", "collapsible": 1,
			"description": "Đổi chế độ ở màn Hôm nay trong app (chỉ giám đốc). Các ô dưới đây hệ thống ghi."},
		{"fieldname": "co_hoi_dung_khan", "fieldtype": "Check", "insert_after": "sec_co_hoi", "read_only": 1,
			"label": "Dừng khẩn mọi quy tắc tự động Marketing"},
		{"fieldname": "co_hoi_chat", "fieldtype": "Select", "insert_after": "co_hoi_dung_khan", "read_only": 1,
			"options": "Tắt\nMô phỏng", "default": "Tắt", "label": "Chat khách chưa chốt"},
		{"fieldname": "co_hoi_form", "fieldtype": "Select", "insert_after": "co_hoi_chat", "read_only": 1,
			"options": "Tắt\nMô phỏng", "default": "Tắt", "label": "Form khách mở rồi bỏ"},
		{"fieldname": "co_hoi_web", "fieldtype": "Select", "insert_after": "co_hoi_form", "read_only": 1,
			"options": "Tắt\nMô phỏng", "default": "Tắt", "label": "Đơn web bị từ chối"},
		{"fieldname": "col_co_hoi", "fieldtype": "Column Break", "insert_after": "co_hoi_web"},
		{"fieldname": "co_hoi_gio_im", "fieldtype": "Int", "insert_after": "col_co_hoi", "read_only": 1,
			"label": "Số giờ khách im mới tính là chưa chốt", "description": "Để trống là 4 giờ."},
		{"fieldname": "co_hoi_tran", "fieldtype": "Int", "insert_after": "co_hoi_gio_im", "read_only": 1,
			"label": "Tối đa lần liên hệ một khách trong 7 ngày", "description": "Gộp mọi chiến dịch. Để trống là 2 lần."},
		{"fieldname": "co_hoi_moc", "fieldtype": "Long Text", "insert_after": "co_hoi_tran", "read_only": 1, "hidden": 1,
			"label": "Mốc bật từng quy tắc (hệ thống ghi)"},
		{"fieldname": "co_hoi_lan_quet", "fieldtype": "Long Text", "insert_after": "co_hoi_moc", "read_only": 1, "hidden": 1,
			"label": "Lượt quét cơ hội cuối (hệ thống ghi)"},
	],
}

O_CAI_DAT = ("co_hoi_dung_khan", "co_hoi_chat", "co_hoi_form", "co_hoi_web", "co_hoi_gio_im", "co_hoi_tran", "co_hoi_moc", "co_hoi_lan_quet")


def _cai_dat():
	"""Đọc thẳng tabSingles (không qua bộ đệm), ô chưa có là None."""
	r = frappe.db.sql("select field, value from `tabSingles` where doctype=%s and field in %s", (CAI_DAT, O_CAI_DAT))
	cd = {k: None for k in O_CAI_DAT}
	cd.update({f: v for f, v in r})
	# v1214: hai ô số chỉ đọc, không màn nào cho điền. Frappe tự ghi 0 cho ô số trống mỗi lần lưu Cài đặt, nên 0 ở đây
	# là "để trống" (4 giờ, 2 lần), không phải số ai đã chọn. Site 29/12: im 0 giờ đã tính, và ai cũng "chạm trần 0 lần".
	for o in ("co_hoi_gio_im", "co_hoi_tran"):
		if not cint(cd[o]):
			cd[o] = None
	return cd


def _ghi_cai_dat(o, gia_tri):
	# Không đẩy mốc sửa của Cài đặt: giám đốc đang mở form Cài đặt không bị báo "đã bị sửa".
	frappe.db.set_single_value(CAI_DAT, o, gia_tri, update_modified=False)


def _co(vai):
	ro = set(frappe.get_roles())
	return bool(ro & set(vai))


def _kiem(vai, viec):
	if not _co(vai):
		frappe.throw("Bạn chưa có quyền " + viec + ".", frappe.PermissionError)


def _bay_gio():
	return now_datetime()


# ---------------------------------------------------------------- đọc nguồn


def _doc_het(doctype, loc, cot, sap="creation asc", hoac=None):
	"""Đọc theo trang tới hết (không cắt ở trang đầu)."""
	ra, dau = [], 0
	while True:
		trang = frappe.get_all(doctype, filters=loc, or_filters=hoac, fields=cot, order_by=sap, limit_start=dau,
			limit_page_length=TRANG, ignore_permissions=True)
		ra.extend(trang)
		if len(trang) < TRANG:
			return ra
		dau += TRANG


def _gioi_han(loc, ds):
	"""Ca bench truyền danh sách bản ghi của ca: chỉ đọc đúng các bản đó."""
	if ds is not None:
		loc.append(["name", "in", list(ds) or ["__khong__"]])
	return loc


COT_HT = ["name", "kenh", "ten_hien", "khach", "sdt", "sales", "giai_doan", "loai_chat", "luu_tru",
	"tin_cuoi_luc", "tin_cuoi_chieu", "khach_nhan_cuoi", "ma_khach_kenh"]


def _ung_vien(quy_tac, moc, bay_gio, cd, gh):
	"""Bản ghi nguồn đủ điều kiện của một quy tắc: [(bản ghi, lúc sự kiện)]."""
	ra = []
	if quy_tac == "m01_chat":
		from vagabond.pancake_tin_thuan import RIENG, la_nhom

		gio_im = T.so_nguyen(cd.get("co_hoi_gio_im"), T.GIO_IM_MAC_DINH)
		loc = _gioi_han([["tin_cuoi_luc", ">=", moc], ["tin_cuoi_chieu", "=", "Ra"]], gh.get("hoi_thoai"))
		for x in _doc_het(DT_HT, loc, COT_HT):
			if la_nhom(x.get("ma_khach_kenh")) or x.get("kenh") == RIENG or kenh_sonneto.la(x.get("kenh")):
				continue  # Sonneto: lời nhắc soạn cho The Vagabond; v1082: nhóm chat không phải một khách hỏi dở; v1144: chat riêng không đưa ra cho Sales khác nhắc
			dk, luc = T.chat_chua_chot(x, bay_gio, gio_im, moc)
			if dk:
				ra.append((x, luc))
	elif quy_tac == "m01_form":
		loc = _gioi_han([["trang_thai", "=", "Chờ khách điền"], ["het_han", ">=", moc], ["het_han", "<=", bay_gio],
			["mo_luc", "is", "set"]], gh.get("form"))
		for x in _doc_het(DT_FORM, loc, ["name", "hoi_thoai", "khach", "sales", "trang_thai", "het_han", "mo_luc"]):
			dk, luc = T.form_bo_do(x, bay_gio, moc)
			if dk and chat_rieng.chu_cua(x.get("hoi_thoai")) is None:
				ra.append((x, luc))
	elif quy_tac == "m01_web":
		loc = _gioi_han([["trang_thai", "=", "Da huy"], ["modified", ">=", moc]], gh.get("don_web"))
		for x in _doc_het(DT_WEB, loc, ["name", "trang_thai", "ly_do", "ho_ten", "dien_thoai", "tien_banh", "creation", "modified"]):
			dk, luc = T.web_bi_tu_choi(x, moc)
			if dk:
				ra.append((x, luc))
	return ra


def _bo_sung(quy_tac, x):
	"""Thêm khách, tên, kênh cho bản ghi form và đơn web (đọc từ hội thoại, hồ sơ CRM)."""
	if quy_tac == "m01_form" and x.get("hoi_thoai"):
		ht = frappe.db.get_value(DT_HT, x["hoi_thoai"], ["ten_hien", "kenh", "sdt", "khach"], as_dict=True) or {}
		x.setdefault("ten_hien", ht.get("ten_hien"))
		x["kenh"] = ht.get("kenh") or ""
		x["sdt"] = ht.get("sdt") or ""
		x["khach"] = x.get("khach") or ht.get("khach") or ""
	if quy_tac == "m01_web":
		sdt = T.chuan_sdt(x.get("dien_thoai"))
		if sdt:
			x["khach"] = frappe.db.get_value(DT_HO_SO, {"sdt": sdt}, "khach") or ""
	return x


# ---------------------------------------------------------------- tín hiệu tự đóng


def _da_mua(ch, sau):
	"""Khách có hoá đơn, đơn chat hay đơn web (còn hiệu lực) SAU sự kiện của cơ hội, mọi kênh."""
	khach, sdt = ch.get("khach"), T.chuan_sdt(ch.get("sdt"))
	if khach and frappe.get_all("Sales Invoice", filters=[["customer", "=", khach], ["docstatus", "=", 1],
			["creation", ">", sau]], pluck="name", limit_page_length=1, ignore_permissions=True):
		return True
	if khach and _don_chat_con([["khach", "=", khach], ["gui_luc", ">", sau]]):
		return True
	return _web_cung_sdt(sdt, sau, ["Da nhan", "Da ghi so"])


def don_chat_con(loc, them=()):
	"""Các đơn chat CÒN hiệu lực. huy_luc tới trễ nên hỏi thẳng chứng từ nguồn qua hop_thu_don.da_huy (Codex #1232)."""
	from vagabond import hop_thu_don

	return [d for d in frappe.get_all("Vagabond Don Hop Thu", filters=[["trang_thai", "=", "Đã lên đơn"]] + loc,
		fields=["huy_luc", "phieu_dat", "ma_don", "gui_luc"] + list(them), order_by="gui_luc asc", limit_page_length=0, ignore_permissions=True)
		if not hop_thu_don.da_huy(d)]


def _don_chat_con(loc):
	"""Lúc lên của các đơn chat còn hiệu lực."""
	return [d.gui_luc for d in don_chat_con(loc)]


def _web_cung_sdt(sdt, sau, cac_tt):
	"""Có đơn web cùng số điện thoại (so sau khi chuẩn hoá), tạo sau mốc, ở các trạng thái đã cho."""
	if not sdt:
		return False
	for d in frappe.get_all(DT_WEB, filters=[["creation", ">", sau], ["trang_thai", "in", cac_tt],
			["dien_thoai", "like", "%" + sdt[-9:]]], fields=["dien_thoai"], limit_page_length=0, ignore_permissions=True):
		if T.chuan_sdt(d.get("dien_thoai")) == sdt:
			return True
	return False


def _cho_tien(ch, sau):
	"""Đơn web của khách đang chờ xác minh tiền (Chờ đối soát, Đang gửi) sau sự kiện: huỷ nhắc."""
	return _web_cung_sdt(T.chuan_sdt(ch.get("sdt")), sau, ["Cho doi soat", "Dang gui"])


def _chat_da_xong(ch, bay_gio):
	"""v1214: chat đã xong việc mua hay không còn nhắn được, dù khách im sau tin của tiệm. Trả (đã mua, chữ hết điều kiện)."""
	from vagabond import hop_thu_thuan

	if ch.get("quy_tac") != "m01_chat":
		return False, ""
	im = get_datetime(ch.get("su_kien_luc"))
	tu, den = add_to_date(im, hours=-T.GIO_DOC_TIN), add_to_date(im, seconds=1)
	don = _don_chat_con([["hoi_thoai", "=", ch.get("doi_tuong")], ["gui_luc", ">=", tu]])
	tin = frappe.get_all("Vagabond Tin Nhan", filters=[["hoi_thoai", "=", ch.get("doi_tuong")], ["chieu", "in", ["Ra", "Vào"]],
		["luc", ">=", tu], ["luc", "<=", den]], fields=["chieu", "nguon", "noi_dung", "trang_thai", "luc"], order_by="luc asc, creation asc",
		limit_page_length=0, ignore_permissions=True)
	if T.da_mua_xong(tin, don):
		return True, ""
	ht = frappe.db.get_value(DT_HT, ch.get("doi_tuong"), ["kenh", "khach_nhan_cuoi"], as_dict=True) or {}
	kn = get_datetime(ht.get("khach_nhan_cuoi")) if ht.get("khach_nhan_cuoi") else None
	# Chưa rõ khách nhắn lúc nào thì giữ. Số giờ của từng kênh chỉ có MỘT nguồn: hop_thu_thuan.cua_so.
	if kn and not hop_thu_thuan.cua_so(ht.get("kenh"), kn.timestamp(), bay_gio.timestamp()).get("mo"):
		return False, "quá giờ kênh chat cho nhắn lại"
	return False, ""


def _nguon_doi(ch):
	qt = ch.get("quy_tac")
	if qt == "m01_chat":
		ht = frappe.db.get_value(DT_HT, ch.get("doi_tuong"), ["luu_tru", "giai_doan", "loai_chat", "tin_cuoi_luc"], as_dict=True)
		return T.nguon_chat_doi(ch, ht)
	if qt == "m01_form":
		tt = frappe.db.get_value(DT_FORM, ch.get("doi_tuong"), "trang_thai")
		return "" if tt == "Chờ khách điền" else ("form đã " + (tt or "xoá").lower())
	if qt == "m01_web" and (frappe.db.get_value(DT_WEB, ch.get("doi_tuong"), "ly_do") or "").strip() in T.MA_NGUOI_HUY:
		return "đơn đã huỷ trong sổ đơn"
	return ""


def _khieu_nai(ch, bay_gio):
	if not ch.get("khach"):
		return False
	return bool(frappe.get_all(DT_HT, filters=[["khach", "=", ch["khach"]], ["kenh", "!=", chat_rieng.RIENG], ["loai_chat", "=", "Khiếu nại"],
		["tin_cuoi_luc", ">=", add_to_date(bay_gio, days=-14)]], pluck="name", limit_page_length=1, ignore_permissions=True))


def _so_lien_he(khach, bay_gio):
	if not khach:
		return 0
	moc = add_to_date(bay_gio, days=-7)
	n = frappe.db.count("Vagabond Lien He Khach", {"khach": khach, "luc": [">=", moc]})
	n += frappe.db.count("Vagabond Tin Zalo Khach", {"khach": khach, "trang_thai": "Đã gửi", "luc_gui": [">=", moc]})
	return n


def _trong_cua_so(ch, bay_gio):
	from vagabond import hop_thu_thuan

	if ch.get("quy_tac") != "m01_chat":
		return False
	ht = frappe.db.get_value(DT_HT, ch.get("doi_tuong"), ["kenh", "khach_nhan_cuoi"], as_dict=True) or {}
	kn = get_datetime(ht.get("khach_nhan_cuoi")) if ht.get("khach_nhan_cuoi") else None
	if not kn:
		return False
	return bool(hop_thu_thuan.cua_so(ht.get("kenh"), kn.timestamp(), bay_gio.timestamp()).get("mo"))


def _xem_truoc(ch, cd, bay_gio):
	"""Mô phỏng bước gửi: kiểm đủ điều kiện ngay lúc này, KHÔNG gửi."""
	ho_so = frappe.db.get_value(DT_HO_SO, ch.get("khach"), ["dy_zalo", "dy_goi", "khong_quang_cao"], as_dict=True) if ch.get("khach") else None
	kq = T.kiem_truoc_gui(ch, ho_so, _so_lien_he(ch.get("khach"), bay_gio), T.so_nguyen(cd.get("co_hoi_tran"), T.TRAN_MAC_DINH),
		_khieu_nai(ch, bay_gio), False, bay_gio.hour, _trong_cua_so(ch, bay_gio))
	return T.hanh_dong(kq, cd.get(T.O_CHE_DO[ch["quy_tac"]]))


# ---------------------------------------------------------------- quét


def quet(gh=None):
	"""Lịch 15 phút. gh: {"hoi_thoai": [...], "form": [...], "don_web": [...], "co_hoi": [...]} của ca bench,
	chỉ đọc và đóng đúng các bản đó. Hai lượt chạy chồng nhau: lượt sau thấy khoá thì bỏ."""
	gh = gh or {}
	if not frappe.db.get_value("DocType", DT, "name"):
		return {"bo": "chưa có doctype"}
	if not frappe.db.sql("select get_lock(%s, 0)", KHOA_QUET)[0][0]:
		return {"bo": "lượt khác đang quét"}
	try:
		return _quet(gh)
	finally:
		frappe.db.sql("select release_lock(%s)", KHOA_QUET)


def _quet(gh):
	bay_gio = _bay_gio()
	cd = _cai_dat()
	kq = {"luc": bay_gio.strftime("%Y-%m-%d %H:%M:%S"), "moi": 0, "dong": 0, "loi": 0, "dung_khan": 0}
	if cint(cd.get("co_hoi_dung_khan")):
		kq["dung_khan"] = 1
		_ghi_lan_quet(kq, gh)
		return kq
	moc_bat = T.doc_json(cd.get("co_hoi_moc"), {})
	for qt, o in T.O_CHE_DO.items():
		if T.che_do(cd.get(o)) == T.TAT:
			continue
		moc = T.moc_xet(bay_gio, moc_bat.get(qt))
		if not moc:
			continue
		for x, luc in _ung_vien(qt, moc, bay_gio, cd, gh):
			try:
				if _tao(qt, _bo_sung(qt, x), luc, bay_gio, cd):
					kq["moi"] += 1
				frappe.db.commit()
			except Exception:
				frappe.db.rollback()
				kq["loi"] += 1
				frappe.log_error(title="Cơ hội bán hàng: tạo từ " + str(x.get("name")), message=frappe.get_traceback())
	kq["dong"] = _dong_het(bay_gio, cd, gh)
	_ghi_lan_quet(kq, gh)
	return kq


def _ghi_lan_quet(kq, gh):
	if gh:
		return  # ca bench không ghi đè lượt quét thật
	_ghi_cai_dat("co_hoi_lan_quet", json.dumps(kq, ensure_ascii=False))
	frappe.db.commit()


def _tao(qt, x, luc, bay_gio, cd):
	"""Tạo một cơ hội nếu chưa có khoá đó và nguồn chưa có cơ hội đang Mở. Trả True nếu tạo."""
	moi = T.tao_co_hoi(qt, x, luc, bay_gio)
	if frappe.db.exists(DT, {"khoa": moi["khoa"]}) or frappe.db.exists(DT, {"quy_tac": qt, "doi_tuong": moi["doi_tuong"], "trang_thai": T.MO}):
		return False
	# Đã mua hay đang chờ tiền ngay từ đầu thì không mở việc.
	sau = moi["su_kien_luc"]
	if _da_mua(moi, sau) or _cho_tien(moi, sau) or any(_chat_da_xong(moi, bay_gio)):
		return False
	moi["hanh_dong"] = _xem_truoc(moi, cd, bay_gio)
	moi["che_do"] = T.che_do(cd.get(T.O_CHE_DO[qt]))
	moi["nhat_ky"] = T.them_nhat_ky("", bay_gio, "Máy tạo (" + moi["che_do"].lower() + ")")
	d = frappe.get_doc(dict(moi, doctype=DT))
	d.flags.vgb_co_hoi = True
	try:
		d.insert(ignore_permissions=True)
	except frappe.DuplicateEntryError:
		return False  # lượt khác vừa tạo cùng khoá (ô khoa unique)
	return True


def _dong_het(bay_gio, cd, gh):
	"""Xét mọi cơ hội đang Mở: khách mua, đang chờ tiền, nguồn hết điều kiện thì tự đóng."""
	loc = _gioi_han([["trang_thai", "=", T.MO]], gh.get("co_hoi"))
	if gh and gh.get("co_hoi") is None:
		# Ca bench chưa đưa danh sách cơ hội: chỉ xét cơ hội sinh từ bản ghi nguồn của ca, không đụng cơ hội thật.
		loc.append(["doi_tuong", "in", (gh.get("hoi_thoai") or []) + (gh.get("form") or []) + (gh.get("don_web") or []) or ["__khong__"]])
	so = 0
	for ch in _doc_het(DT, loc, ["name", "quy_tac", "doi_tuong", "khach", "sdt", "su_kien_luc", "trang_thai"]):
		try:
			sau = ch["su_kien_luc"]
			th = {"da_mua": _da_mua(ch, sau), "cho_tien": False, "nguon_doi": ""}
			if not th["da_mua"]:
				th["cho_tien"] = _cho_tien(ch, sau)
			if not (th["da_mua"] or th["cho_tien"]):
				th["nguon_doi"] = _nguon_doi(ch)
			if not any(th.values()):
				th["da_mua"], th["nguon_doi"] = _chat_da_xong(ch, bay_gio)
			kq = T.xet_dong(ch, th)
			if kq and _doi_tt(ch["name"], kq[0], kq[1], bay_gio, "", chi_khi_mo=True):
				so += 1
			frappe.db.commit()
		except Exception:
			frappe.db.rollback()
			frappe.log_error(title="Cơ hội bán hàng: tự đóng " + ch["name"], message=frappe.get_traceback())
	return so


def _doi_tt(ten, tt, ket_qua, bay_gio, nguoi, chi_khi_mo=True):
	"""Đổi trạng thái SAU khoá dòng: hai người bấm cùng lúc thì người sau thấy đã đóng."""
	r = frappe.db.sql("select trang_thai, nhat_ky from `tab%s` where name=%%s for update" % DT, ten, as_dict=True)
	if not r or (chi_khi_mo and r[0].trang_thai != T.MO):
		return False
	frappe.db.set_value(DT, ten, {"trang_thai": tt, "ket_qua": ket_qua, "dong_luc": bay_gio, "nguoi_dong": nguoi or None,
		"nhat_ky": T.them_nhat_ky(r[0].nhat_ky, bay_gio, tt + ": " + ket_qua, nguoi)}, update_modified=True)
	return True


# ---------------------------------------------------------------- API màn Hôm nay


def _pham_vi():
	"""Sales User chỉ thấy cơ hội của mình và cơ hội chưa gán ai."""
	if _co(XEM_HET):
		return None
	return [["sales", "=", frappe.session.user], ["sales", "is", "not set"]]


COT_MAN = ["name", "quy_tac", "nguon", "doi_tuong", "khach", "ten_khach", "sdt", "hoi_thoai", "kenh", "sales", "ly_do",
	"muc_tin_cay", "gia_tri_uoc_tinh", "nguon_gia_tri", "trang_thai", "ket_qua", "hanh_dong", "che_do",
	"su_kien_luc", "mo_luc", "dong_luc"]


@frappe.whitelist()
def hom_nay(tt="", nguon="", khoang="7_ngay", tim=""):
	"""Danh sách cơ hội cho màn Hôm nay, đếm theo trạng thái và nguồn trong khoảng ngày đã chọn."""
	kiem_doc_o("HOMNAY", lambda: _kiem(XEM, 'xem màn Hôm nay'))
	return _hom_nay(tt, nguon, khoang, tim)


def _hom_nay(tt="", nguon="", khoang="7_ngay", tim="", chi=None):
	"""Thân màn Hôm nay. Ca bench truyền chi = các cơ hội của ca để truy vấn chỉ đọc đúng các bản đó."""
	bay_gio = _bay_gio()
	khoang = khoang if khoang in T.KHOANG else "7_ngay"
	moc = (bay_gio - datetime.timedelta(days=T.KHOANG[khoang])).strftime("%Y-%m-%d 00:00:00")
	dong = _doc_het(DT, _gioi_han([["mo_luc", ">=", moc]], chi), COT_MAN, sap="mo_luc desc", hoac=_pham_vi())
	for r in dong:
		r["ly_do_chu"] = T.LY_DO.get(r.get("ly_do"), "Chưa rõ")
		r["chu_tt"], r["mau"] = T.CHU_TT.get(r.get("trang_thai"), ("", "x"))
		if not r.get("nguon_gia_tri"):
			r["gia_tri_uoc_tinh"] = None
		for k in ("su_kien_luc", "mo_luc", "dong_luc"):
			r[k] = str(r[k]) if r.get(k) else ""
	trong = T.loc_hom_nay(dong, "", "", khoang, "", bay_gio)
	ds = T.loc_hom_nay(trong, tri_sach(tt, T.TRANG_THAI), tri_sach(nguon, T.NGUON), khoang, tim, bay_gio)
	cd = _cai_dat()
	lan = T.doc_json(cd.get("co_hoi_lan_quet"), {})
	return {
		"dong": ds[:300], "con_nua": max(0, len(ds) - 300),
		"dem_tt": T.dem(trong, "trang_thai", T.TRANG_THAI), "dem_nguon": T.dem(trong, "nguon", T.NGUON),
		"tong_ket": T.tong_ket(trong),
		"quy_tac": [{"ma": qt, "ten": v["ten"], "mo_ta": v["mo_ta"], "che_do": T.che_do(cd.get(T.O_CHE_DO[qt]))}
			for qt, v in T.QUY_TAC.items()],
		"dung_khan": cint(cd.get("co_hoi_dung_khan")), "lan_quet": lan, "quet_tre": T.quet_tre(lan, bay_gio),
		"duoc_lam": _co(LAM), "duoc_doi": _co(CHINH_SACH),
		"gio_im": T.so_nguyen(cd.get("co_hoi_gio_im"), T.GIO_IM_MAC_DINH), "tran": T.so_nguyen(cd.get("co_hoi_tran"), T.TRAN_MAC_DINH),
	}


def _cua_toi(ten):
	ch = frappe.db.get_value(DT, ten, ["name", "sales"], as_dict=True)
	if not ch:
		frappe.throw("Không thấy cơ hội này.")
	if not _co(XEM_HET) and (ch.sales or "") not in ("", frappe.session.user):
		frappe.throw("Cơ hội này của Sales khác.", frappe.PermissionError)
	return ch


@frappe.whitelist(methods=["POST"])
def xu_ly(ten, ket_qua):
	"""Nhân viên đánh dấu đã xử lý một cơ hội đang mở."""
	_kiem(LAM, "xử lý cơ hội")
	if ket_qua not in T.KET_QUA_XU_LY:
		frappe.throw("Chọn một kết quả trong danh sách.")
	_cua_toi(ten)
	if not _doi_tt(ten, T.DA_XU_LY, ket_qua, _bay_gio(), frappe.session.user):
		return {"ok": 0, "bao": "Cơ hội đã đóng trước đó, màn đã đọc lại."}
	return {"ok": 1}


@frappe.whitelist(methods=["POST"])
def bo_qua(ten, ly_do):
	"""Bỏ qua có lý do (chọn trong danh sách)."""
	_kiem(LAM, "bỏ qua cơ hội")
	if ly_do not in T.LY_DO_BO_QUA:
		frappe.throw("Chọn một lý do trong danh sách.")
	_cua_toi(ten)
	if not _doi_tt(ten, T.BO_QUA, ly_do, _bay_gio(), frappe.session.user):
		return {"ok": 0, "bao": "Cơ hội đã đóng trước đó, màn đã đọc lại."}
	return {"ok": 1}


@frappe.whitelist(methods=["POST"])
def dat_che_do(quy_tac, che_do):
	"""Giám đốc đổi chế độ một quy tắc (Tắt hay Mô phỏng). Tự chạy chưa mở."""
	_kiem(CHINH_SACH, "đổi chế độ quy tắc")
	if quy_tac not in T.O_CHE_DO:
		frappe.throw("Không có quy tắc này.")
	if che_do not in T.CHE_DO:
		frappe.throw("Chỉ chọn được Tắt hoặc Mô phỏng. Tự chạy chưa mở.")
	# Hai lần bấm nối tiếp nhau: đọc chế độ cũ SAU khoá, mốc bật không bị ghi lệch.
	if not frappe.db.sql("select get_lock(%s, 10)", KHOA_CHE_DO)[0][0]:
		frappe.throw("Đang có người đổi chế độ, thử lại sau ít giây.")
	try:
		cd = _cai_dat()
		o = T.O_CHE_DO[quy_tac]
		moc = T.doi_che_do(T.doc_json(cd.get("co_hoi_moc"), {}), quy_tac, cd.get(o), che_do, _bay_gio())
		_ghi_cai_dat(o, che_do)
		_ghi_cai_dat("co_hoi_moc", json.dumps(moc))
		frappe.db.commit()
	finally:
		frappe.db.sql("select release_lock(%s)", KHOA_CHE_DO)
	return {"ok": 1, "che_do": che_do}


@frappe.whitelist(methods=["POST"])
def dung_khan(bat):
	"""Giám đốc bật hoặc tắt dừng khẩn: bật thì lượt quét không làm gì."""
	_kiem(CHINH_SACH, "dừng khẩn")
	_ghi_cai_dat("co_hoi_dung_khan", 1 if cint(bat) else 0)
	return {"ok": 1, "dung_khan": 1 if cint(bat) else 0}
