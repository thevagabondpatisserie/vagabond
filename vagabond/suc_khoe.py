# -*- coding: utf-8 -*-
"""#793 Sức khoẻ hệ thống: phần chạm Frappe. Mọi phép quyết định nằm ở suc_khoe_thuan.py.

Lịch 15 phút `quet()` chạy cả khi không ai mở app: đọc các nguồn đã nối, gộp sự cố theo khoá
(nguồn, phạm vi, nguyên nhân), tự đóng khi nguồn trả bình thường, ghi thời điểm quét. Hai lượt
chồng nhau: lượt sau thấy khoá thì bỏ. Chỉ ĐỌC các nguồn; chỉ GHI bảng sự cố của chính nó.

Không gửi tin nào (Zalo, email, điện thoại). Sự cố mới, nặng lên hoặc tái phát chỉ được gắn nhãn
Mới trên màn Hôm nay của giám đốc, tới khi giám đốc bấm Đã xem. Không tự sửa, không tự phục hồi gì.
"""

import json
import os
from datetime import datetime

import frappe

from vagabond import suc_khoe_thuan as T

DT = "Vagabond Su Co He Thong"
KHOA_QUET = "vgb_suc_khoe_quet"
G_LAN_QUET = "vgb_suc_khoe_lan_quet"
G_NGUON = "vgb_suc_khoe_nguon"
VAI_XEM = frozenset(["Giám đốc", "AP Giám đốc", "System Manager"])


def _bay_gio():
	return frappe.utils.now_datetime()


def _dt(x):
	if not x:
		return None
	if isinstance(x, datetime):
		return x
	try:
		return frappe.utils.get_datetime(x)
	except Exception:
		return None


# ------------------------------------------------------------ các nguồn


def _nguon_hen_gio(bay_gio):
	try:
		from frappe.utils.scheduler import is_scheduler_disabled
		tat = is_scheduler_disabled()
	except Exception:
		return [T.quan_sat("hen_gio", T.THIEU_NGUON)]
	if tat:
		return [T.quan_sat("hen_gio", T.LOI, nguyen_nhan="tat", muc=T.NANG, so=1,
			anh_huong="Mọi việc tự động (tin nhắc, đối soát, đồng bộ) đứng.",
			hanh_dong="Báo quản trị bật lại bộ hẹn giờ trên Frappe Cloud.")]
	return [T.quan_sat("hen_gio", T.ON)]


def _nguon_tac_vu(bay_gio, viec=None):
	"""Tác vụ nền của app vagabond. viec (ca kiểm) thay cho bảng Scheduled Job Type thật."""
	if viec is None:
		try:
			viec = frappe.get_all("Scheduled Job Type", filters={"method": ["like", "vagabond.%"]},
				fields=["name", "method", "frequency", "cron_format", "stopped", "last_execution", "creation"])
		except frappe.PermissionError:
			return [T.quan_sat("tac_vu_nen", T.THIEU_QUYEN)]
		except Exception:
			return [T.quan_sat("tac_vu_nen", T.THIEU_NGUON)]
		loi = {}
		try:
			for r in frappe.db.sql("""select scheduled_job_type, status, max(creation) from `tabScheduled Job Log`
					where creation >= %s group by scheduled_job_type, status""", (frappe.utils.add_to_date(bay_gio, hours=-24),)):
				loi.setdefault(r[0], {})[r[1]] = r[2]
		except Exception:
			loi = {}
		for v in viec:
			x = loi.get(v.get("name"), {})
			v["loi_cuoi"] = _dt(x.get("Failed"))
			v["xong_cuoi"] = _dt(x.get("Complete"))
	ra, hong = [], 0
	for v in viec:
		v["last_execution"] = _dt(v.get("last_execution"))
		v["creation"] = _dt(v.get("creation"))
		tt = T.danh_gia_tac_vu(v, bay_gio)
		if not T.la_su_co({"tt": tt}):
			continue
		hong += 1
		ten = str(v.get("method") or "").replace("vagabond.", "", 1)
		ra.append(T.quan_sat("tac_vu_nen", tt, pham_vi=ten, nguyen_nhan=tt, muc=T.VUA, so=1,
			anh_huong="Một việc tự động %s." % ("đang lỗi" if tt == T.LOI else ("chưa chạy lần nào" if tt == T.CHUA_CHAY else "không chạy đúng lịch")),
			hanh_dong="Báo kỹ thuật xem lần chạy cuối của việc này trên Desk (Scheduled Job Log).",
			thanh_cong=v.get("xong_cuoi") or (v["last_execution"] if tt != T.LOI else None)))
	if not hong:
		ra.append(T.quan_sat("tac_vu_nen", T.ON if viec else T.THIEU_NGUON))
	return ra


def _nguon_loi_lap(bay_gio, dong=None):
	if dong is None:
		try:
			dong = frappe.db.sql("select method, creation from `tabError Log` where creation >= %s order by creation desc limit 5000",
				(frappe.utils.add_to_date(bay_gio, hours=-24),))
		except Exception:
			return [T.quan_sat("loi_lap", T.THIEU_NGUON)]
	nhom = T.gom_loi_lap([(r[0], _dt(r[1])) for r in dong])
	if not nhom:
		return [T.quan_sat("loi_lap", T.ON)]
	return [T.quan_sat("loi_lap", T.LOI, pham_vi=n, nguyen_nhan=n, muc=T.muc_loi_lap(x["so"]), so=x["so"],
		anh_huong="Một lỗi lặp %d lần trong 24 giờ." % x["so"],
		hanh_dong="Báo kỹ thuật đọc Error Log theo mã bên dưới; không xoá log.") for n, x in sorted(nhom.items())]


def _nguon_ai(bay_gio, tom_tat=None):
	if tom_tat is None:
		try:
			from vagabond import chi_phi_ai
			tom_tat = chi_phi_ai.tom_tat_hom_nay()
		except Exception:
			return [T.quan_sat("ai", T.THIEU_NGUON)]
	if not tom_tat.get("bat"):
		return [T.quan_sat("ai", T.TAT)]
	phan_tram = tom_tat.get("phan_tram")
	if phan_tram is None:
		return [T.quan_sat("ai", T.THIEU_NGUON)]
	if phan_tram >= 100:
		return [T.quan_sat("ai", T.LOI, nguyen_nhan="het_tran", muc=T.VUA, so=1,
			anh_huong="Đã chạm trần chi AI hôm nay: trợ lý, soạn chữ, gợi ý tạm dừng.",
			hanh_dong="Nâng trần ở mục Chi phí AI nếu cần chạy tiếp.", mo="HNGD")]
	return [T.quan_sat("ai", T.ON)]


def _thu_muc_sao_luu():
	return frappe.get_site_path("private", "backups")


def _nguon_sao_luu(bay_gio, cac_tep=None):
	doc_duoc = True
	if cac_tep is None:
		try:
			tm = _thu_muc_sao_luu()
			cac_tep = [datetime.fromtimestamp(os.path.getmtime(os.path.join(tm, t)))
				for t in os.listdir(tm) if t.endswith((".sql.gz", ".sql"))]
		except Exception:
			doc_duoc, cac_tep = False, []
	cuoi = max(cac_tep) if cac_tep else None
	tt = T.danh_gia_sao_luu(cuoi, bay_gio, doc_duoc)
	ra = [T.quan_sat("sao_luu", tt, nguyen_nhan=tt, muc=T.NHE, so=1 if T.la_su_co({"tt": tt}) else None,
		anh_huong="Chưa thấy bản sao lưu dữ liệu trong 26 giờ qua trên máy chủ site." if tt != T.ON else "",
		hanh_dong="Kiểm mục Backups của site trên Frappe Cloud (bản có thể chỉ nằm ở kho ngoài).", thanh_cong=cuoi)]
	# Bản sao lưu thành công KHÁC đã phục hồi thử: chưa có nguồn ghi lần phục hồi thử (#411).
	ra.append(T.quan_sat("phuc_hoi_thu", T.THIEU_NGUON))
	return ra


def doc_nguon(bay_gio, gia=None):
	"""Mọi quan sát của một lượt. gia (ca kiểm): {nguồn: dữ liệu giả} thay cho đọc site."""
	gia = gia or {}
	ra = []
	ra += gia["hen_gio"] if "hen_gio" in gia else _nguon_hen_gio(bay_gio)
	ra += _nguon_tac_vu(bay_gio, gia.get("tac_vu"))
	ra += _nguon_loi_lap(bay_gio, gia.get("loi"))
	ra += _nguon_ai(bay_gio, gia.get("ai"))
	ra += _nguon_sao_luu(bay_gio, gia.get("sao_luu"))
	return ra


# ------------------------------------------------------------ bảng sự cố


O_BANG = ("khoa", "nguon", "pham_vi", "nguyen_nhan", "trang_thai", "tt", "muc", "muc_da_bao", "can_xem", "so", "lan_dau",
	"lan_cuoi", "het_luc", "so_lan_tai_phat", "anh_huong", "hanh_dong", "mo", "thanh_cong")


def _doc_sc(khoa):
	r = frappe.db.sql("select name, %s from `tab%s` where khoa=%%s for update" % (", ".join("`%s`" % o for o in O_BANG), DT),
		(khoa,), as_dict=True)
	return r[0] if r else None


def _ghi_sc(name, d, lich_su):
	gt = {o: d.get(o) for o in O_BANG if o != "khoa"}
	if name:
		cu = frappe.db.get_value(DT, name, "lich_su") or "[]"
		try:
			ls = json.loads(cu)
		except ValueError:
			ls = []
		if lich_su:
			ls = (ls + [lich_su])[-30:]
		gt["lich_su"] = json.dumps(ls, ensure_ascii=False, default=str)
		frappe.db.set_value(DT, name, gt, update_modified=True)
		return name
	doc = frappe.get_doc(dict(gt, doctype=DT, khoa=d["khoa"], lich_su=json.dumps([lich_su] if lich_su else [], ensure_ascii=False, default=str)))
	doc.flags.vgb_suc_khoe = True
	doc.insert(ignore_permissions=True)
	return doc.name


def ap_luot(qs, bay_gio, chi_ten=None):
	"""Áp một lượt quan sát vào bảng sự cố. Trả số sự cố {mo, nang, tai_phat, het, giu, moi} và
	`ten`: các bản ghi lượt này đã ghi.

	chi_ten (ca kiểm): chỉ xét tự đóng trong các bản ghi này, để ca không đóng sự cố thật."""
	kq = {"mo": 0, "nang": 0, "tai_phat": 0, "het": 0, "giu": 0, "moi": 0, "ten": []}
	theo_nguon = {}
	for q in qs:
		theo_nguon.setdefault(q["nguon"], []).append(q)
	da_thay = set()
	for q in qs:
		if not T.la_su_co(q) or q["khoa"] in da_thay:
			continue
		da_thay.add(q["khoa"])
		cu = _doc_sc(q["khoa"])
		moi, viec = T.hop_nhat(cu, q, bay_gio)
		if T.nen_bao(viec, cu, moi):
			moi["muc_da_bao"] = moi["muc"]
			moi["can_xem"] = 1
			kq["moi"] += 1
		kq["ten"].append(_ghi_sc(cu and cu["name"], moi, {"luc": bay_gio, "viec": viec, "so": q.get("so"), "muc": moi["muc"]} if viec != "giu" else None))
		kq[viec] += 1
	# Tự đóng: sự cố đang mở mà lượt này không còn thấy khoá đó, và nguồn của nó đọc được.
	loc = {"trang_thai": T.MO}
	if chi_ten is not None:
		loc["name"] = ["in", list(chi_ten) or ["~khong-co~"]]
	for sc in frappe.get_all(DT, filters=loc, fields=["name", "khoa", "nguon"], limit_page_length=0):
		if sc.khoa in da_thay:
			continue
		cu = _doc_sc(sc.khoa)
		moi, viec = T.tu_dong(cu, T.nguon_doc_duoc(theo_nguon.get(sc.nguon)), bay_gio)
		if viec == "het":
			kq["ten"].append(_ghi_sc(cu["name"], moi, {"luc": bay_gio, "viec": "het"}))
			kq["het"] += 1
	return kq


def quet(gia=None, bay_gio=None):
	"""Lịch 15 phút. gia, bay_gio: của ca kiểm (nguồn giả, giờ giả)."""
	if not frappe.db.get_value("DocType", DT, "name"):
		return {"bo": "chưa có doctype"}
	if not frappe.db.sql("select get_lock(%s, 0)", KHOA_QUET)[0][0]:
		return {"bo": "lượt khác đang quét"}
	try:
		bay_gio = bay_gio or _bay_gio()
		qs = doc_nguon(bay_gio, gia)
		kq = ap_luot(qs, bay_gio)
		tt = T.tom_nguon(qs)
		frappe.db.set_global(G_NGUON, json.dumps(tt))
		frappe.db.set_global(G_LAN_QUET, str(bay_gio)[:19])
		kq["nguon"] = tt
		return kq
	finally:
		frappe.db.sql("select release_lock(%s)", KHOA_QUET)


# ------------------------------------------------------------ cho màn


def cho_man(bay_gio=None):
	"""Mục Sức khoẻ hệ thống của màn Hôm nay (hom_nay_gd.tong_hop đã kiểm vai)."""
	bay_gio = bay_gio or _bay_gio()
	if not frappe.db.get_value("DocType", DT, "name"):
		return T.cho_man([], {}, None, bay_gio)
	mo = frappe.get_all(DT, filters={"trang_thai": T.MO}, fields=list(O_BANG), order_by="muc desc, lan_dau asc", limit_page_length=0)
	dong24 = frappe.db.count(DT, {"trang_thai": T.HET, "het_luc": [">=", frappe.utils.add_to_date(bay_gio, hours=-24)]})
	try:
		tt = json.loads(frappe.db.get_global(G_NGUON) or "{}")
	except ValueError:
		tt = {}
	for r in mo:
		for o in ("lan_dau", "lan_cuoi", "het_luc", "thanh_cong"):
			r[o] = _dt(r.get(o))
	hg = _nguon_hen_gio(bay_gio)[0]["tt"]
	kq = T.cho_man(mo, tt, _dt(frappe.db.get_global(G_LAN_QUET)), bay_gio, dong24, hen_gio_tat=(hg == T.LOI))
	return kq


@frappe.whitelist(methods=["POST"])
def da_xem():
	"""Giám đốc bấm Đã xem: bỏ nhãn Mới của mọi sự cố đang mở. Sự cố vẫn mở tới khi tự hết."""
	if not (set(frappe.get_roles()) & VAI_XEM):
		frappe.throw("Chỉ Giám đốc, AP Giám đốc xem được Sức khoẻ hệ thống.", frappe.PermissionError)
	if frappe.db.get_value("DocType", DT, "name"):
		frappe.db.sql("update `tab%s` set can_xem=0 where trang_thai=%%s and can_xem=1" % DT, (T.MO,))
	return cho_man()
