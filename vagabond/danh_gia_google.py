"""v1127 Đánh giá Google: đọc đánh giá của khách trên Google về app và trả lời tại chỗ.

Anh Việt 27/12/2026: đưa đánh giá Google về ERP, nằm trong phân hệ Khách hàng, ô riêng, bên Chat có
nút mở sang. Dùng chung kết nối Google của màn Bài đăng (mxh.py), không thêm khoá mới.

Máy đọc 15 phút một lần, mỗi ngày một lượt đọc đủ. Đánh giá mới thì AI soạn sẵn câu trả lời. Mặc định
người bấm Gửi từng câu; giám đốc hay quản trị bật tự trả lời thì máy tự gửi đúng nhóm sao đã bật (anh Việt
28/12/2026; chính sách Google cấm tự trả lời khi chủ hồ sơ chưa đồng ý rõ). Đánh giá
1 tới 3 sao báo chuông app cho Marketing, quản lý và giám đốc, và nằm ở Việc cần làm của Marketing tới khi trả lời xong. Nội dung của khách chỉ giữ khi còn đọc lại được từ
Google, quá hạn thì xoá (chính sách: tối đa 30 ngày). Điểm trung bình lấy số Google trả, không tự tính.
"""

import json

import frappe
from frappe.utils import add_to_date, cint, now_datetime

from vagabond import danh_gia_google_thuan as T

from vagabond.bo_loc_luu import khop_loc, tri, tri_sach

DT = "Vagabond Danh Gia Google"
CAI_DAT = "Vagabond Settings"
O_TT = "danh_gia_google_tt"
O_TU_GUI = "danh_gia_google_tu_gui"
KHOA_QUET = "vgb_danh_gia_google"
TRANG_GG = 50  # mức cao nhất Google cho một lần đọc
TRANG_MAN = 30
SOAN_MOI_LUOT = 10

VAI = ("Sales User", "Sales Manager", "System Manager", "VGB - Quản lý cửa hàng", "Marketing", "Giám đốc", "AP Giám đốc")
VAI_TU_GUI = ("System Manager", "Giám đốc", "AP Giám đốc")
VAI_BAO = ("Marketing", "Sales Manager", "VGB - Quản lý cửa hàng", "Giám đốc", "AP Giám đốc")

TRUONG_MOI = {
	"Vagabond Settings": [
		{"fieldname": O_TT, "fieldtype": "Long Text", "insert_after": "co_hoi_lan_quet", "read_only": 1, "hidden": 1,
			"label": "Lượt đọc đánh giá Google cuối (hệ thống ghi)"},
		{"fieldname": O_TU_GUI, "fieldtype": "Long Text", "insert_after": O_TT, "read_only": 1, "hidden": 1,
			"label": "Mức tự trả lời đánh giá Google (đổi ở màn Đánh giá Google)"},
	],
}

COT = ["name", "trang_thai", "sao", "ten_dia_diem", "ten_khach", "anh_khach", "noi_dung", "ban_dich", "anh", "tao_luc", "sua_luc",
	"tra_loi", "tra_loi_luc", "ly_do_tu_choi", "nhap", "nhap_boi", "nguoi_gui", "gui_luc", "link"]
O_KHACH = ("ten_khach", "anh_khach", "noi_dung", "ban_dich", "anh")
O_TRA_LOI = ("tra_loi", "tra_loi_luc", "ly_do_tu_choi", "trang_thai")


def _kiem():
	if not set(frappe.get_roles()) & set(VAI):
		frappe.throw("Bạn chưa có quyền xem đánh giá Google.", frappe.PermissionError)


def _doc_tt():
	"""Trạng thái lượt đọc: {"moc", "luc", "day_du", "loi", "ho_so": [{ma, ten, tb, tong}]}."""
	r = frappe.db.sql("select value from `tabSingles` where doctype=%s and field=%s", (CAI_DAT, O_TT))
	try:
		d = json.loads((r and r[0][0]) or "{}")
	except ValueError:
		d = {}
	return d if isinstance(d, dict) else {}


def _ghi_tt(d):
	# Không đẩy mốc sửa: người đang mở form Cài đặt không bị báo "đã bị sửa".
	frappe.db.set_single_value(CAI_DAT, O_TT, json.dumps(d, ensure_ascii=False), update_modified=False)


def _chu(dt):
	return str(dt)[:19] if dt else ""


# ---------------------------------------------------------------- gọi Google


def _goi(pt, duong, tok, **k):
	from vagabond import mxh

	return mxh._goi_gg(pt, "%s/%s" % (mxh.GG_BAI, duong), tok, ten="Google", cau_loi=_cau_loi, **k)


def _cau_loi(ma, tra):
	from vagabond import mxh

	return T.loi_google(ma, tra, mxh.CAU_NOI_LAI_GG)


def _tok():
	"""Mã truy cập Google, None khi chưa nối."""
	from vagabond import mxh

	c = mxh._cfg()
	return mxh._gg_token(c) if mxh._gg_co_cau_hinh(c) else None


def da_noi():
	from vagabond import mxh

	return bool(mxh._gg_co_cau_hinh(mxh._cfg()))


# ---------------------------------------------------------------- ghi bản đọc được


def _ghi(bg, luc_hoi):
	"""Ghi một đánh giá vừa đọc. luc_hoi: lúc bắt đầu hỏi Google. Trả True nếu có gì mới.
	Câu trả lời vừa gửi từ app sau luc_hoi thì giữ của app: bản Google đưa là bản cũ."""
	# Đọc có khoá: bản chụp thường của giao dịch có thể cũ hơn câu người khác vừa gửi xong.
	cu = frappe.db.get_value(DT, {"khoa": bg["khoa"]}, list(bg) + ["name", "gui_luc", "nhap_boi"], as_dict=True, for_update=True)
	if not cu:
		d = frappe.new_doc(DT)
		d.update(bg)
		d.doc_luc = luc_hoi
		d.flags.vgb_danh_gia = True
		d.insert(ignore_permissions=True)
		return True
	ten = cu.name
	moi = dict(bg)
	if T.google_cu(bg, cu, luc_hoi):
		for o in O_TRA_LOI:
			moi.pop(o)
	doi = {o: v for o, v in moi.items() if _chu_so(cu.get(o)) != _chu_so(v)}
	if doi.get("tra_loi") and cu.nhap_boi in T.MAY_SOAN + tuple(T.BAM_SOAN.values()):
		doi["nhap"] = ""  # đã có người trả lời thẳng trên Google, câu máy soạn hết việc
	elif ("noi_dung" in doi or "sao" in doi) and cu.nhap_boi in T.BAM_SOAN.values():
		doi["nhap"] = ""  # câu cho lời cũ không còn đúng, nhưng người đã nhận việc này nên giữ dấu, máy không soạn rồi tự gửi
	elif ("noi_dung" in doi or "sao" in doi) and cu.nhap_boi in T.MAY_SOAN + ("Chưa soạn được",):
		doi.update({"nhap": "", "nhap_boi": ""})  # khách sửa đánh giá: câu máy soạn cho lời cũ không còn đúng, soạn lại
	co_moi = bool(doi)
	doi["doc_luc"] = luc_hoi
	frappe.db.set_value(DT, ten, doi, update_modified=co_moi)
	return co_moi


def _chu_so(v):
	"""Giá trị để so: giờ thành chữ, trống và None là một."""
	return "" if v is None else (_chu(v) if hasattr(v, "strftime") else str(v))


def _doc_ho_so(tok, d, day_du):
	"""Đọc đánh giá của một hồ sơ, mới sửa trước. Lượt nhanh dừng ở trang không còn gì mới; lượt đủ đọc hết
	mọi trang. Trả (điểm trung bình, tổng số) Google đưa."""
	trang, da, tb, tong = "", set(), None, None
	while True:
		luc = now_datetime()
		p = {"pageSize": TRANG_GG, "orderBy": "updateTime desc"}
		if trang:
			p["pageToken"] = trang
		tra = _goi("GET", d["ma"] + "/reviews", tok, params=p)
		if not trang:
			tb, tong = tra.get("averageRating"), tra.get("totalReviewCount")
		co_moi = False
		for rv in tra.get("reviews") or []:
			bg = T.ban_ghi(rv, d)
			if bg and _ghi(bg, luc):
				co_moi = True
		frappe.db.commit()
		trang = tra.get("nextPageToken") or ""
		if not trang or (not day_du and not co_moi):
			return tb, tong
		if trang in da:
			raise ValueError("Google trả lặp một trang đánh giá")
		da.add(trang)


def _don(bay_gio, doc_du, moi_ho_so=True):
	"""Xoá nội dung khách theo chính sách Google. doc_du: mã các hồ sơ vừa đọc đủ (biết chắc cái nào đã gỡ).
	moi_ho_so=False: ca bench chỉ dọn đúng hồ sơ của ca."""
	trong = {o: "" for o in O_KHACH}
	if doc_du:
		for ten in frappe.get_all(DT, filters={"dia_diem": ["in", doc_du], "trang_thai": ["!=", T.GO],
				"doc_luc": ["<", add_to_date(bay_gio, days=-T.NGAY_GO)]}, pluck="name", limit_page_length=0):
			frappe.db.set_value(DT, ten, dict(trong, trang_thai=T.GO, nhap=""))
	loc = [["doc_luc", "<", add_to_date(bay_gio, days=-T.NGAY_GIU)]]
	if not moi_ho_so:
		loc.append(["dia_diem", "in", doc_du or ["__khong__"]])
	for ten in frappe.get_all(DT, filters=loc, or_filters=[[o, "!=", ""] for o in O_KHACH], pluck="name", limit_page_length=0):
		frappe.db.set_value(DT, ten, trong)
	frappe.db.commit()


# ---------------------------------------------------------------- lượt đọc


def quet(chi_nhanh=0):
	"""Lịch 15 phút. Hai lượt chồng nhau thì lượt sau bỏ."""
	if not frappe.db.get_value("DocType", DT, "name"):
		return {"bo": "chưa có doctype"}
	if not frappe.db.sql("select get_lock(%s, 0)", KHOA_QUET)[0][0]:
		return {"bo": "lượt khác đang đọc"}
	try:
		return _quet(cint(chi_nhanh))
	finally:
		frappe.db.sql("select release_lock(%s)", KHOA_QUET)


def _con_giu():
	"""Còn giữ nội dung khách nào không? Không nhìn mốc đọc xong lần đầu: lượt đầu dở dang cũng đã có nội dung."""
	return bool(frappe.db.get_value("DocType", DT, "name")
		and frappe.get_all(DT, or_filters=[[o, "!=", ""] for o in O_KHACH], pluck="name", limit_page_length=1))


def quet_nen():
	"""Nhịp 15 phút: đã nối Google thì xếp lượt đọc vào hàng đợi dài. Chưa nối mà còn giữ nội dung khách thì vẫn xếp
	để dọn đúng hạn; không có gì thì bỏ qua cho nhẹ."""
	if da_noi() or _con_giu():
		frappe.enqueue("vagabond.danh_gia_google.quet", queue="long", timeout=1200, job_id="vgb-danh-gia-google", deduplicate=True)


def _quet(chi_nhanh=0):
	from vagabond import mxh

	bay_gio = now_datetime()
	tt = _doc_tt()
	try:
		tok = _tok()
		if not tok:
			_don(bay_gio, [])  # mất kết nối thì hạn giữ nội dung vẫn chạy
			return {"chua_noi": 1}
		ho_so = T.chon_ho_so(mxh._gg_ds_dia_diem(tok, cau_loi=_cau_loi))
	except mxh.LoiDang as e:
		tt["loi"] = e.chu
		_ghi_tt(tt)
		_don(bay_gio, [])
		return {"loi": e.chu}
	except Exception:
		frappe.db.rollback()
		frappe.log_error(title="Đánh giá Google: đọc danh sách cửa hàng", message=frappe.get_traceback())
		tt["loi"] = "Hệ thống chưa đọc được danh sách cửa hàng từ Google, quản trị hệ thống xem nhật ký lỗi."
		_ghi_tt(tt)
		_don(bay_gio, [])
		return {"loi": tt["loi"]}
	day_du = not chi_nhanh and (not tt.get("moc") or tt.get("day_du") != str(bay_gio)[:10])
	cu = {x.get("ma"): x for x in tt.get("ho_so") or []}
	ds, loi, du = [], "" if ho_so else "Tài khoản Google đã nối không có hồ sơ nào đã xác minh.", []
	for d in ho_so:
		x = {"ma": d["ma"], "ten": d["ten_ngan"], "tb": (cu.get(d["ma"]) or {}).get("tb"), "tong": (cu.get(d["ma"]) or {}).get("tong")}
		try:
			x["tb"], x["tong"] = _doc_ho_so(tok, d, day_du)
			if day_du:
				du.append(d["ma"])
		except mxh.LoiDang as e:
			frappe.db.rollback()
			loi = "%s: %s" % (d["ten_ngan"], e.chu)
		except Exception:
			frappe.db.rollback()
			loi = "%s: hệ thống chưa đọc được đánh giá, quản trị hệ thống xem nhật ký lỗi." % d["ten_ngan"]
			frappe.log_error(title="Đánh giá Google: đọc hồ sơ", message=frappe.get_traceback())
		ds.append(x)
	tt.update({"ho_so": ds, "loi": loi, "luc": _chu(bay_gio)})
	if day_du and ho_so and not loi:
		tt["day_du"] = str(bay_gio)[:10]
		tt.setdefault("moc", _chu(bay_gio))
	_ghi_tt(tt)
	frappe.db.commit()
	_don(bay_gio, du)
	kq = {"ho_so": len(ds), "loi": loi, "day_du": int(day_du)}
	if not chi_nhanh:
		kq["bao"] = _bao(tt.get("moc"))
		kq["soan"] = _soan_san(T.moc_viec(tt.get("moc")))  # soạn cho mọi đánh giá đang là việc của Marketing
		kq["tu_gui"] = _tu_gui()
	return kq


def _bao(moc, chi=None):
	"""Chuông app cho Marketing, quản lý, giám đốc khi có đánh giá 1 tới 3 sao mới. Mỗi đánh giá báo một lần."""
	if not moc:
		return 0
	from vagabond import thong_bao

	loc = {"trang_thai": T.CHUA, "sao": ["<=", T.SAO_THAP], "da_bao": 0, "sua_luc": [">=", moc]}
	if chi is not None:
		loc["name"] = ["in", chi or ["__khong__"]]
	n = 0
	for d in frappe.get_all(DT, filters=loc, fields=COT + ["da_bao"], order_by="sua_luc asc", limit_page_length=0):
		if not T.can_bao(d, moc):
			continue
		# Ghi đã báo và chốt trước khi bắn: thà lỡ một chuông còn hơn rung lặp mỗi 15 phút.
		frappe.db.set_value(DT, d.name, "da_bao", 1, update_modified=False)
		frappe.db.commit()
		thong_bao.bao_cho_vai(VAI_BAO, "Khách chấm %s sao" % d.sao, "%s: %s" % (d.ten_dia_diem, (d.noi_dung or "Khách không viết gì.")[:120]),
			"/bep/danh-gia-google?mo=" + d.name, "danh-gia-" + d.name)
		n += 1
	return n


def _soan_san(moc, chi=None):
	"""AI soạn sẵn cho đánh giá từ mốc này. Soạn hỏng thì ghi lại để không gọi lại mỗi 15 phút; nhân viên bấm Soạn lại."""
	if not moc:
		return 0
	from vagabond.hop_thu_tro_ly import AiTamDung

	loc = {"trang_thai": T.CHUA, "tao_luc": [">=", moc], "nhap_boi": ["is", "not set"]}
	if chi is not None:
		loc["name"] = ["in", chi or ["__khong__"]]
	n = 0
	for d in frappe.get_all(DT, filters=loc, fields=COT, order_by="tao_luc asc", limit_page_length=SOAN_MOI_LUOT):
		if not T.can_soan(d, moc):
			continue
		try:
			chu, boi = _soan(d)
		except AiTamDung:
			break  # chạm trần chi hay hết số dư: để nguyên, lượt sau thử lại
		except Exception:
			chu, boi = "", "Chưa soạn được"
			frappe.log_error(title="Đánh giá Google: AI soạn câu trả lời", message=frappe.get_traceback())
		# Trong lúc AI chạy, nhân viên có thể đã tự gõ hay đã gửi: khách có thể vừa sửa lời: chỉ ghi khi ô còn trống và đánh giá còn nguyên.
		frappe.db.sql("update `tab%s` set nhap=%%s, nhap_boi=%%s where name=%%s and trang_thai=%%s and sua_luc=%%s and ifnull(nhap,'')='' and ifnull(nhap_boi,'')=''" % DT,
			(chu, boi, d.name, T.CHUA, d.sua_luc))
		frappe.db.commit()
		n += 1
	return n


def _doc_tu_gui():
	"""Mức tự trả lời đang bật: {"muc", "tu_khen", "tu_che", "boi", "luc"}. Đọc thẳng bảng, không qua bộ nhớ đệm."""
	r = frappe.db.sql("select value from `tabSingles` where doctype=%s and field=%s", (CAI_DAT, O_TU_GUI))
	try:
		d = json.loads((r and r[0][0]) or "{}")
	except ValueError:
		d = {}
	return d if isinstance(d, dict) else {}


def _tu_gui(chi=None):
	"""Tự gửi các câu máy đã soạn cho đánh giá mới, đúng mức giám đốc đã bật. Câu nào có người đụng vào thì để người đó gửi."""
	cd = _doc_tu_gui()
	if cd.get("muc") not in (T.KHEN, T.MOI):
		return 0
	from vagabond import mxh

	loc = {"trang_thai": T.CHUA, "nhap_boi": ["in", T.MAY_SOAN], "tao_luc": [">=", min(x for x in (cd.get("tu_khen"), cd.get("tu_che")) if x)]}
	if chi is not None:
		loc["name"] = ["in", chi or ["__khong__"]]
	n, hong = 0, {}
	for d in frappe.get_all(DT, filters=loc, fields=COT, order_by="tao_luc asc", limit_page_length=0):
		if not T.can_tu_gui(d, cd) or hong.get(d.ten_dia_diem, 0) >= 3:
			continue
		frappe.db.commit()  # mở bản chụp mới: vừa có người tắt tự trả lời thì câu này đọc thấy ngay
		try:
			kq = _gui_len(d.name, d.nhap, tu_dong=True)
			frappe.db.commit()
			n += int(bool(kq.get("ok")))
		except mxh.LoiDang as e:
			frappe.db.rollback()
			if e.ma == 404:
				continue
			if e.ma != 400:
				# Mất mạng, hết hạn mức, mất kết nối: lượt sau gửi tiếp. Một cửa hàng hỏng không giữ chân cửa hàng kia.
				hong[d.ten_dia_diem] = hong.get(d.ten_dia_diem, 0) + 1
				continue
			# Google chê chính câu này: để người sửa, không gửi lại mỗi 15 phút.
			frappe.db.sql("update `tab%s` set nhap_boi=%%s where name=%%s and nhap=%%s" % DT, ("Google không nhận câu máy soạn", d.name, d.nhap))
			frappe.db.commit()
		except Exception:
			frappe.db.rollback()
			frappe.log_error(title="Đánh giá Google: tự trả lời", message=frappe.get_traceback())
			hong[d.ten_dia_diem] = hong.get(d.ten_dia_diem, 0) + 1
	return n


@frappe.whitelist(methods=["POST"])
def dat_tu_gui(muc):
	"""Giám đốc hay quản trị bật, tắt tự trả lời. Đây là lời đồng ý mà Google đòi, nên ghi ai bật lúc nào."""
	_kiem()
	if not set(frappe.get_roles()) & set(VAI_TU_GUI):
		frappe.throw("Chỉ giám đốc hoặc quản trị hệ thống được đổi mức tự trả lời.", frappe.PermissionError)
	if muc not in (T.TAT, T.KHEN, T.MOI):
		frappe.throw("Chọn một mức tự trả lời trên màn.")
	cd = T.doi_muc(_doc_tu_gui(), muc, now_datetime(), _ten_toi())
	frappe.db.set_single_value(CAI_DAT, O_TU_GUI, json.dumps(cd, ensure_ascii=False), update_modified=False)
	return {"muc": cd["muc"], "boi": cd["boi"], "luc": cd["luc"]}


def _soan(d, viec="tra_loi_danh_gia"):
	"""(câu, do ai). viec: mã việc để tính trần chi AI, máy tự soạn dừng sớm hơn người bấm. Khách chỉ chấm sao thì dùng câu mẫu, khỏi gọi AI."""
	if not str(d.get("noi_dung") or "").strip():
		return T.cau_khong_chu(int(d.get("sao") or 0)), "Câu mẫu"
	from vagabond import hop_thu_tro_ly
	from vagabond.lib import cfg

	chu = T.sach_cau(hop_thu_tro_ly._goi(cfg(), T.LUAT, T.de_bai(d), viec=viec))
	if not chu:
		raise ValueError("AI trả câu trống")
	return T.kem_moi(chu, d.get("sao")), "AI"


# ---------------------------------------------------------------- màn


def _dong(d):
	"""Một đánh giá cho màn."""
	d = dict(d)
	try:
		d["anh"] = [u for u in json.loads(d.get("anh") or "[]") if str(u).startswith("https://")]
	except ValueError:
		d["anh"] = []
	for o in ("tao_luc", "sua_luc", "tra_loi_luc", "gui_luc"):
		d[o] = _chu(d.get(o))
	d["mau"] = T.MAU.get(d["trang_thai"], "x")
	d["khach_sua"] = int(T.khach_sua_sau(d))
	d["nguoi_gui"] = (frappe.db.get_value("User", d["nguoi_gui"], "full_name") or "") if d.get("nguoi_gui") else ""
	d["may_gui"] = int(d.get("nhap_boi") == T.MAY_GUI and bool(d.get("tra_loi")))
	return d


def _mot(ten):
	d = frappe.db.get_value(DT, str(ten or ""), COT, as_dict=True)
	if not d:
		frappe.throw("Không thấy đánh giá này. Tải lại màn Đánh giá Google.")
	return d


@frappe.whitelist()
def danh_sach(tt=T.CHUA, sao="", cua_hang="", khoang="90_ngay", tim="", bat_dau=0):
	_kiem()
	return _danh_sach(tt, sao, cua_hang, khoang, tim, bat_dau)


def _danh_sach(tt=T.CHUA, sao="", cua_hang="", khoang="90_ngay", tim="", bat_dau=0, chi=None):
	"""chi: ca bench chỉ đọc đúng bản ghi của ca."""
	dk, gt = ["1=1"], {}
	ngay = T.KHOANG.get(khoang, 90)
	if ngay:
		dk.append("sua_luc >= %(tu)s")
		gt["tu"] = add_to_date(now_datetime(), days=-ngay)
	if str(tim or "").strip():
		dk.append("(ten_khach like %(tim)s or noi_dung like %(tim)s or ban_dich like %(tim)s)")
		gt["tim"] = "%" + str(tim).strip().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
	if chi is not None:
		dk.append("name in %(chi)s")
		gt["chi"] = tuple(chi) or ("__khong__",)
	nhom = frappe.db.sql("select trang_thai, sao, ten_dia_diem, count(*) so from `tab%s` where %s group by trang_thai, sao, ten_dia_diem"
		% (DT, " and ".join(dk)), gt, as_dict=True)
	loc = {"tt": tri_sach(tt, T.TRANG_THAI), "sao": tri_sach(sao, "12345"), "ch": str(cua_hang or "")}

	an_go = not loc["tt"] or tri(loc["tt"])[0]

	def khop(x, bo=""):
		# Đánh giá đã gỡ chỉ hiện khi bấm đúng chip đó, không lẫn vào Tất cả.
		# Loại trừ một trạng thái cũng không kéo đánh giá đã gỡ vào.
		return ((bo == "tt" or (khop_loc(loc["tt"], x.trang_thai) and (x.trang_thai != T.GO or not an_go)))
			and (bo == "sao" or khop_loc(loc["sao"], str(x.sao or 0))) and (bo == "ch" or khop_loc(loc["ch"], x.ten_dia_diem)))

	def dem(bo, o, gtri):
		return sum(int(x.so) for x in nhom if khop(x, bo) and x.get(o) == gtri)
	tong = sum(int(x.so) for x in nhom if khop(x))
	gt.update({"go": T.GO, "bd": max(0, cint(bat_dau)), "sl": TRANG_MAN})
	if an_go:
		dk.append("trang_thai != %(go)s")
	# Tên cột nằm trong mã, giá trị luôn đi qua tham số.
	for k, cot in (("tt", "ifnull(trang_thai, '')"), ("sao", "ifnull(sao, 0)"), ("ch", "ifnull(ten_dia_diem, '')")):
		tru, chon = tri(loc[k])
		if chon:
			dk.append("%s %s %%(%s)s" % (cot, "not in" if tru else "in", k))
			gt[k] = tuple(cint(x) for x in chon) if k == "sao" else tuple(chon)
	ds = frappe.db.sql("select %s from `tab%s` where %s order by sua_luc desc, name desc limit %%(bd)s, %%(sl)s"
		% (", ".join(COT), DT, " and ".join(dk)), gt, as_dict=True)
	st, tg, vai = _doc_tt(), _doc_tu_gui(), set(frappe.get_roles())
	return {"tu_gui": {"muc": tg.get("muc") or T.TAT, "boi": tg.get("boi") or "", "luc": tg.get("luc") or "", "doi": int(bool(vai & set(VAI_TU_GUI)))},
		"dong": [_dong(d) for d in ds], "tong": tong, "con_nua": max(0, tong - gt["bd"] - len(ds)),
		"dem_tt": [{"t": t, "so": dem("tt", "trang_thai", t)} for t in T.TRANG_THAI],
		"dem_sao": [{"t": s, "so": dem("sao", "sao", s)} for s in (5, 4, 3, 2, 1)],
		"dem_cua_hang": [{"t": c, "so": dem("ch", "ten_dia_diem", c)} for c in sorted({x.ten_dia_diem for x in nhom if x.ten_dia_diem})],
		"ho_so": [{"ten": x.get("ten"), "tb": x.get("tb"), "tong": x.get("tong")} for x in st.get("ho_so") or []],
		"luc": st.get("luc") or "", "loi": st.get("loi") or "", "noi": int(da_noi()), "da_doc": int(bool(st.get("moc"))),
		"quan_tri": int("System Manager" in vai)}


@frappe.whitelist()
def dem():
	"""Số đánh giá 90 ngày qua còn chờ trả lời, cho ô Đánh giá Google ở trang chủ và nút bên Chat."""
	_kiem()
	return {"so": frappe.db.count(DT, {"trang_thai": ["in", [T.CHUA, T.TU_CHOI]], "sua_luc": [">=", add_to_date(now_datetime(), days=-90)]})}


def viec(chi=None):
	"""Dòng Việc cần làm của Marketing: đánh giá xấu chưa trả lời, câu bị từ chối. Trả lời xong thì dòng tự hết."""
	moc = T.moc_viec(_doc_tt().get("moc"))
	if not moc:
		return []
	cd, ra = _doc_tu_gui(), []
	loc = {"trang_thai": ["in", [T.CHUA, T.TU_CHOI]], "sua_luc": [">=", moc]}
	if chi is not None:
		loc["name"] = ["in", chi or ["__khong__"]]
	for d in frappe.get_all(DT, filters=loc, fields=COT, order_by="sua_luc asc", limit_page_length=0):
		if not T.can_nguoi(d, moc, cd):
			continue
		loi = " ".join(str(d.noi_dung or "").split())
		ra.append({"loai": "danh_gia_google", "ma": d.name, "nhom": "Đánh giá Google cần trả lời", "tieu": "Khách chấm %s sao" % d.sao,
			"phu": "%s · %s" % (d.ten_dia_diem, (loi[:90] + "..." if len(loi) > 90 else loi) or "Khách không viết gì"), "ngay": _chu(d.sua_luc)[:10],
			"tt": "gg_tu_choi" if d.trang_thai == T.TU_CHOI else "cho_tra_loi"})
	return ra


def loi_khen(hom_nay=None, chi=None):
	"""Khách gửi lời khen dưới Pháp ngữ hôm nay ở màn Chấm công. Mọi nhân viên đọc được nên chỉ trả câu khen,
	cửa hàng và tháng, không trả tên khách. Câu lấy từ nội dung đang còn được giữ, không chép sang bảng khác."""
	hom_nay = str(hom_nay or now_datetime())[:10]
	nho = "vgb_loi_khen:" + hom_nay
	if chi is None:
		kq = frappe.cache().get_value(nho)
		if kq is not None:
			return kq or None
	loc = {"sao": 5, "trang_thai": ["!=", T.GO], "noi_dung": ["!=", ""]}
	if chi is not None:
		loc["name"] = ["in", chi or ["__khong__"]]
	d = T.chon_khen(frappe.get_all(DT, filters=loc, fields=["khoa", "noi_dung", "tao_luc", "ten_dia_diem"], limit_page_length=0), hom_nay)
	kq = {"cau": d["cau"], "cua_hang": d["ten_dia_diem"] or "", "thang": "%s/%s" % (int(_chu(d["tao_luc"])[5:7]), _chu(d["tao_luc"])[:4]) if d.get("tao_luc") else ""} if d else None
	if chi is None:
		# Nhớ một giờ: khách gỡ hay sửa lời thì câu trên màn cũng đổi theo trong ngày.
		frappe.cache().set_value(nho, kq or {}, expires_in_sec=3600)
	return kq


@frappe.whitelist()
def xem(ten):
	"""Mở một đánh giá: hỏi lại Google để thấy bản mới nhất. Google lỗi thì vẫn trả bản đang có kèm câu báo."""
	_kiem()
	d = _mot(ten)
	bao = ""
	if d.trang_thai != T.GO:
		bao = _doc_mot(d.name)
	return dict(_dong(_mot(ten)), bao=bao)


def _doc_mot(ten):
	"""Đọc lại một đánh giá từ Google rồi ghi. Trả câu báo, trống là tốt."""
	from vagabond import mxh

	luc = now_datetime()
	try:
		tok = _tok()
		if not tok:
			return "Chưa nối Google nên chưa kiểm được bản mới nhất."
		g = frappe.db.get_value(DT, ten, ["ma_google", "dia_diem", "ten_dia_diem"], as_dict=True)
		rv = _goi("GET", g.ma_google, tok)
	except mxh.LoiDang as e:
		if e.ma == 404:
			frappe.db.set_value(DT, ten, dict({o: "" for o in O_KHACH}, trang_thai=T.GO, nhap=""))
			frappe.db.commit()
		return e.chu
	bg = T.ban_ghi(rv, {"ma": g.dia_diem, "ten_ngan": g.ten_dia_diem})
	if bg and bg["khoa"] == frappe.db.get_value(DT, ten, "khoa"):
		_ghi(bg, luc)
		frappe.db.commit()
	return ""


@frappe.whitelist(methods=["POST"])
def doc_lai():
	"""Nút Đọc lại từ Google. Lần đầu (chưa đọc đủ bao giờ) thì chạy nền vì có thể nhiều trang."""
	_kiem()
	if not da_noi():
		return {"ok": 0, "bao": "Chưa nối Google. Quản trị hệ thống bấm Kết nối Google ở màn này."}
	if not _doc_tt().get("moc"):
		frappe.enqueue("vagabond.danh_gia_google.quet", queue="long", timeout=1200, job_id="vgb-danh-gia-google", deduplicate=True)
		return {"ok": 1, "bao": "Đang đọc đánh giá lần đầu, vài phút nữa sẽ hiện đủ."}
	kq = quet(1)
	if kq.get("bo"):
		return {"ok": 1, "bao": "Hệ thống đang đọc dở, tải lại màn sau ít phút."}
	return {"ok": int(not kq.get("loi")), "bao": kq.get("loi") or "Đã đọc xong từ Google."}


@frappe.whitelist(methods=["POST"])
def soan(ten):
	"""Nút Soạn lại: AI soạn một câu mới, thay câu đang soạn. Không gửi gì lên Google."""
	_kiem()
	from vagabond.hop_thu_tro_ly import AiTamDung

	d = _mot(ten)
	if d.trang_thai == T.GO:
		frappe.throw("Đánh giá này không còn trên Google.")
	# Ghi dấu có người nhận việc TRƯỚC khi AI chạy: lượt nền không gửi câu cũ hay câu mới trong lúc người đang làm.
	frappe.db.sql("update `tab%s` set nhap_boi=%%s where name=%%s and ifnull(nhap_boi,'') in ('', %%s, %%s)" % DT, (T.BAM_SOAN["AI"], d.name) + T.MAY_SOAN)
	frappe.db.commit()
	try:
		chu, boi = _soan(d, "soan_danh_gia")
		boi = T.BAM_SOAN[boi]
	except AiTamDung as e:
		frappe.throw(str(e))
	except Exception:
		frappe.log_error(title="Đánh giá Google: AI soạn câu trả lời", message=frappe.get_traceback())
		frappe.throw("AI chưa soạn được câu này. Bấm Soạn lại sau ít phút hoặc tự gõ câu trả lời.")
	# AI chạy vài giây: trong lúc đó người khác lưu câu khác, trả lời xong hay khách gỡ đánh giá thì giữ bản đó
	# và nói rõ, không trả câu AI như đã lưu. Đọc sau khoá dòng để không lọt lượt lưu cùng lúc.
	nay = frappe.db.get_value(DT, d.name, COT, as_dict=True, for_update=True)
	if any((nay[o] or "") != (d[o] or "") for o in ("nhap", "tra_loi", "trang_thai", "sao", "noi_dung")):
		return {"giu": 1, "bao": "Đánh giá này vừa có thay đổi, câu AI chưa được dùng. Xem câu đang có rồi bấm Soạn lại nếu cần.", "dong": _dong(nay)}
	frappe.db.set_value(DT, d.name, {"nhap": chu, "nhap_boi": boi})
	return {"nhap": chu, "nhap_boi": boi}


@frappe.whitelist(methods=["POST"])
def luu_nhap(ten, chu=""):
	"""Giữ câu đang gõ dở khi đóng khung, mở lại còn nguyên. Chưa gửi lên Google."""
	_kiem()
	d = _mot(ten)
	chu = T.sach_cau(chu)[:T.TRAN_BYTE]
	# Bấm Gửi cũng làm ô gõ mất con trỏ và gọi hàm này: câu đã lên Google rồi thì không giữ thành câu soạn dở nữa.
	# Xoá trắng ô là ý của người gõ, phải lưu được.
	frappe.db.sql("update `tab%s` set nhap=%%s, nhap_boi=%%s where name=%%s and (%%s = '' or ifnull(tra_loi,'') != %%s)" % DT, (chu, _ten_toi(), d.name, chu, chu))
	return {"ok": 1}


def _ten_toi():
	return (frappe.db.get_value("User", frappe.session.user, "full_name") or frappe.session.user)[:140]


@frappe.whitelist(methods=["POST"])
def gui(ten, chu, thay=""):
	"""Gửi câu trả lời lên Google, mọi người đều thấy. thay: câu trả lời trên Google mà người bấm đang nhìn thấy
	(trống là chưa có câu nào). So chữ chứ không so giờ: hai câu có thể lên trong cùng một giây. Trên Google đã có câu khác thì KHÔNG đè, trả da_co để người bấm xem lại."""
	_kiem()
	from vagabond import mxh

	chu = T.sach_cau(chu)
	loi = T.loi_cau(chu)
	if loi:
		frappe.throw(loi)
	_mot(ten)
	try:
		return _gui_len(ten, chu, thay)
	except mxh.LoiDang as e:
		frappe.throw(e.chu)


def _gui_len(ten, chu, thay="", tu_dong=False):
	"""Đường DUY NHẤT đưa câu lên Google. Hỏng thì ném LoiDang. tu_dong: hệ thống tự gửi, xét lại mọi điều kiện
	sau khi khoá dòng; không còn đúng thì trả bo và không gửi."""
	from vagabond import mxh

	# Khoá dòng suốt lượt gửi: hai người bấm cùng lúc thì người sau đọc được câu người trước vừa gửi.
	g = frappe.db.get_value(DT, ten, ["ma_google", "dia_diem", "ten_dia_diem", "nhat_ky", "tra_loi", "trang_thai", "tra_loi_luc", "gui_luc",
		"sao", "noi_dung", "tao_luc", "nhap", "nhap_boi"], as_dict=True, for_update=True)
	if tu_dong and (g.nhap != chu or not T.can_tu_gui(g, _doc_tu_gui())):
		return {"ok": 0, "bo": 1}  # vừa có người gõ, vừa trả lời, hay vừa tắt tự trả lời
	hs = {"ma": g.dia_diem, "ten_ngan": g.ten_dia_diem}
	try:
		tok = _tok()
		if not tok:
			raise mxh.LoiDang("Chưa nối Google. Quản trị hệ thống bấm Kết nối Google ở màn Đánh giá Google.")
		luc = now_datetime()
		rv = _goi("GET", g.ma_google, tok)
		bg = T.ban_ghi(rv, hs)
		if not bg:
			raise mxh.LoiDang("Google chưa trả đủ đánh giá này. Thử lại sau vài phút.")
		if tu_dong and (bg["sao"], bg["noi_dung"]) != (g.sao, g.noi_dung or ""):
			_ghi(bg, luc)  # khách vừa sửa lời: bỏ câu soạn cho lời cũ, lượt sau soạn lại
			return {"ok": 0, "bo": 1}
		co, tt = bg["tra_loi"], bg["trang_thai"]
		if T.google_cu(bg, g, luc):
			co, tt = g.tra_loi, g.trang_thai  # vừa gửi xong, Google còn trả bản trước
		if T.cung_cau(co, chu) and tt != T.TU_CHOI:
			_ghi(bg, luc)
			frappe.db.set_value(DT, ten, "nhap", "")
			return {"ok": 1, "bao": "Câu này đã gửi, đang chờ Google duyệt." if tt == T.CHO else "Câu này đã có trên Google.", "dong": _dong(_mot(ten))}
		if co and not T.cung_cau(co, thay):
			_ghi(bg, luc)
			return {"ok": 0, "da_co": 1, "bao": "Đánh giá này vừa có người trả lời. Xem câu đang có trên Google rồi quyết định có thay không.", "dong": _dong(_mot(ten))}
		try:
			tl = _goi("PUT", g.ma_google + "/reply", tok, than={"comment": chu}, cong_bo=True)
			sau = T.ban_ghi(dict(rv, reviewReply=dict({"comment": chu}, **{k: v for k, v in tl.items() if v})), hs)
		except mxh.LoiDang as e:
			if e.ro:
				raise
			# Mất mạng lúc gửi: hỏi lại Google xem câu đã lên chưa rồi mới kết luận.
			# Lên rồi thì giữ đúng trạng thái Google vừa trả: có thể đang chờ duyệt hay đã bị từ chối.
			sau = T.ban_ghi(_goi("GET", g.ma_google, tok), hs)
			if not sau or not T.cung_cau(sau["tra_loi"], chu):
				raise mxh.LoiDang("Mất kết nối lúc gửi, Google chưa có câu trả lời này. Bấm Gửi lại.")
	except mxh.LoiDang as e:
		if e.ma == 404:
			frappe.db.set_value(DT, ten, dict({o: "" for o in O_KHACH}, trang_thai=T.GO, nhap=""))
			frappe.db.commit()
		raise
	xong = now_datetime()
	ghi = {o: sau[o] for o in O_TRA_LOI}
	ai = T.MAY_GUI if tu_dong else _ten_toi()
	ghi.update({"tra_loi_luc": sau["tra_loi_luc"] or _chu(xong), "nhap": "", "nhap_boi": ai, "nguoi_gui": "" if tu_dong else frappe.session.user, "gui_luc": xong,
		"nhat_ky": "%s%s %s %s: %s" % (g.nhat_ky + "\n" if g.nhat_ky else "", _chu(xong), ai, "sửa câu trả lời" if co else "trả lời", chu)})
	frappe.db.set_value(DT, ten, ghi)
	frappe.db.commit()
	ok, bao = T.ket_qua_gui(ghi["trang_thai"], ghi["ly_do_tu_choi"])
	return {"ok": ok, "bao": bao, "dong": _dong(_mot(ten))}
