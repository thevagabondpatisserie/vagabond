# -*- coding: utf-8 -*-
"""IndexNow cho Bing (anh Việt 04/12/2026): báo ngay cho Bing khi một trang khách đổi nội
dung, thay vì chờ Bing tự ghé.

Cách chạy:
  - Khoá IndexNow lưu ở Cài đặt Vagabond (tab Web & quảng cáo). Khoá là CÔNG KHAI theo
    chuẩn IndexNow (không phải mật khẩu): máy chủ phát nó tại /<khoá>.txt để Bing đối
    chiếu rằng người gửi đúng là chủ tên miền.
  - Lưu Biên tập web của một bánh, đổi Mùa vụ, đổi chương trình khuyến mãi, đổi vị trí
    tuyển dụng thì các trang liên quan được XẾP HÀNG (bo_doi). Nhịp nền 10 phút một lần
    gửi cả hàng lên api.indexnow.org, khớp bộ đệm 10 phút của trang /mon để Bing tới đọc
    lúc nội dung đã mới.
  - Chỉ gửi URL công khai có trong sơ đồ trang (/sitemap.xml). Không bao giờ gửi /app,
    /desk, /bep, /login hay bất kỳ đường nào ngoài sơ đồ.
  - Site thử (tên miền chính chưa trỏ về, hoặc site .localhost) KHÔNG gửi thật vì khoá
    gắn với tên miền thật: chỉ ghi log "chạy thử" kèm danh sách URL sẽ gửi.
  - Gửi lỗi thì ghi Error Log và dòng "Lần gửi gần nhất", không bao giờ làm hỏng việc
    lưu của người dùng.
"""
import json
import re

import frappe

DIEM_GUI = "https://api.indexnow.org/indexnow"
MIEN = "thevagabondpatisserie.com"
GOC = "https://" + MIEN
KHOA_HANG_CHO = "vgb_indexnow_cho"
TOI_DA_MOT_LAN = 10000  # trần của chuẩn IndexNow cho một lần gửi
CAM = ("/app", "/desk", "/bep", "/login", "/api", "/web_moi", "/files", "/private")
RE_KHOA = re.compile(r"^[A-Za-z0-9-]{8,128}$")
HET_GIO = 15


# ---------------------------------------------------------------- phép thuần
def khoa_hop_le(khoa):
	"""THUẦN: khoá IndexNow gồm 8 tới 128 ký tự chữ, số, gạch ngang (chuẩn IndexNow)."""
	return bool(RE_KHOA.match(str(khoa or "")))


def tao_khoa(ngau_nhien=None):
	"""Khoá mới 32 ký tự hex."""
	import secrets

	return (ngau_nhien or secrets.token_hex)(16)


def chuan_duong(duong):
	"""THUẦN: đường dẫn trong site, bỏ chuỗi hỏi, dấu thăng và tên miền của tiệm; "" nếu không hợp lệ."""
	d = str(duong or "").strip()
	for dau in (GOC, "http://" + MIEN):
		if d.startswith(dau):
			d = d[len(dau):] or "/"
	if not d.startswith("/") or d.startswith("//"):
		return ""
	d = d.split("#")[0].split("?")[0]
	return d if d == "/" else d.rstrip("/")


def loc_url(ds, trong_so_do):
	"""THUẦN: chỉ giữ đường có trong sơ đồ trang và không thuộc khu nội bộ; bỏ trùng, giữ thứ tự.
	Trả danh sách URL đầy đủ trên tên miền của tiệm."""
	so_do = set(chuan_duong(x) for x in trong_so_do or ())
	ra, da = [], set()
	for x in ds or ():
		d = chuan_duong(x)
		if not d or d in da or d not in so_do:
			continue
		if any(d == c or d.startswith(c + "/") for c in CAM):
			continue
		da.add(d)
		ra.append(GOC + ("" if d == "/" else d))
	return ra


def goi_gui(khoa, urls):
	"""THUẦN: thân yêu cầu gửi lên IndexNow."""
	return {"host": MIEN, "key": khoa, "keyLocation": "%s/%s.txt" % (GOC, khoa), "urlList": list(urls)[:TOI_DA_MOT_LAN]}


def dong_ket_qua(luc, so_url, ket_qua):
	"""THUẦN: dòng "Lần gửi gần nhất" hiện ở Cài đặt."""
	return "%s · %d URL · %s" % (luc, so_url, ket_qua)


def dien_giai(ma):
	"""THUẦN: mã trả về của IndexNow thành câu cho người đọc."""
	return {200: "Bing đã nhận", 202: "Bing đã nhận, đang kiểm khoá", 400: "Bing từ chối: yêu cầu sai dạng",
		403: "Bing từ chối: khoá không khớp tệp khoá trên web", 422: "Bing từ chối: URL không thuộc tên miền hoặc khoá sai",
		429: "Bing báo gửi quá dày, thử lại sau"}.get(ma, "Bing trả mã %s" % ma)


def duong_theo_viec(viec, mon=(), cua_banh=()):
	"""THUẦN: các đường cần báo Bing cho một loại thay đổi. mon là các đường /mon của sơ đồ trang.
	  banh: lưu Biên tập web của một bánh (cua_banh là các trang /mon của bánh đó, mỗi size một trang);
	  mua: đổi Mùa vụ; uu_dai, tuyen_dung: đổi chương trình khuyến mãi, vị trí tuyển;
	  tat_ca: gửi toàn bộ sơ đồ trang."""
	if viec == "banh":
		return list(cua_banh) + ["/in-season"]
	if viec == "mua":
		return ["/in-season"] + list(mon)
	if viec == "uu_dai":
		return ["/uu-dai"]
	if viec == "tuyen_dung":
		return ["/tuyen-dung"]
	return []


# ---------------------------------------------------------------- phần chạm hệ
def _cai_dat():
	try:
		s = frappe.get_cached_doc("Vagabond Settings")
		return {"bat": int(s.get("indexnow_bat") or 0), "khoa": (s.get("indexnow_khoa") or "").strip()}
	except Exception:
		return {"bat": 0, "khoa": ""}


def la_site_that():
	"""Chỉ site thật mới gửi lên Bing: tên miền chính đã trỏ về hệ thống (công tắc "Dùng tên
	miền chính cho web khách" bật) và không phải site thử .localhost."""
	try:
		from vagabond.ten_mien import cong_tac_mien_chinh

		site = str(getattr(frappe.local, "site", "") or "")
		return bool(cong_tac_mien_chinh()) and not site.endswith("localhost") and not frappe.conf.get("developer_mode")
	except Exception:
		return False


def duong_so_do():
	"""Mọi đường trong sơ đồ trang (cùng nguồn với /sitemap.xml)."""
	import frappe
	from vagabond import so_do_web

	try:
		from vagabond import google_merchant

		mon = so_do_web.trang_mon(google_merchant.mon_dua_google())
	except Exception:
		frappe.log_error(title="IndexNow: không đọc được danh sách bánh của sơ đồ trang", message=frappe.get_traceback())
		mon = ()
	# v728: trang một bánh, một ưu đãi, một vị trí tuyển cũng nằm trong sơ đồ trang.
	try:
		from vagabond import in_san_web

		chi_tiet = so_do_web.trang_chi_tiet(in_san_web.duong_chi_tiet_that())
	except Exception:
		chi_tiet = ()
	# v728: trang Blog và từng bài đã đăng.
	try:
		from vagabond import blog

		bai = so_do_web.trang_blog(blog.duong_so_do())
	except Exception:
		bai = ()
	return [x[0] for x in tuple(so_do_web.TRANG_CONG_KHAI) + tuple(mon) + tuple(chi_tiet) + tuple(bai)]


def xep_hang(ds, banh=(), mua=False):
	"""Xếp các đường (và khoá thẻ Bánh, đọc ra đường lúc gửi) vào hàng chờ. Không bao giờ ném lỗi ra nơi gọi."""
	try:
		if not _cai_dat()["bat"]:
			return 0
		ds = [d for d in (chuan_duong(x) for x in ds or ()) if d] + [DAU_BANH + str(k) for k in banh or () if k] + ([DAU_MUA] if mua else [])
		if ds:
			frappe.cache().sadd(KHOA_HANG_CHO, *ds)
		return len(ds)
	except Exception:
		try:
			frappe.log_error(title="IndexNow: không xếp được trang vào hàng chờ", message=frappe.get_traceback())
		except Exception:
			pass
		return 0


DAU_BANH = "@banh:"
DAU_MUA = "@mua"


def tach_hang_cho(cho):
	"""THUẦN: hàng chờ gồm đường trang, mục "@banh:<khoá thẻ Bánh>" và dấu "@mua" (Mùa vụ vừa đổi:
	lúc gửi đọc mọi trang /mon). Trả (đường, khoá bánh, có dấu Mùa vụ)."""
	duong, banh, mua = [], [], False
	for x in cho or ():
		x = str(x or "")
		if x == DAU_MUA:
			mua = True
		elif x.startswith(DAU_BANH):
			if x[len(DAU_BANH):]:
				banh.append(x[len(DAU_BANH):])
		elif x:
			duong.append(x)
	return duong, banh, mua


def duong_cua_banh(ds_mon, khoa_banh):
	"""THUẦN: các trang /mon của một thẻ Bánh (mỗi size một trang) trong danh sách bánh đưa lên Google."""
	from vagabond.google_merchant import duong_cua

	return [duong_cua(m, "") for m in ds_mon or [] if m.get("the") == khoa_banh]


def bao_doi(viec, khoa_banh=""):
	"""Một nội dung vừa đổi: xếp các trang liên quan vào hàng chờ.

	IndexNow tắt thì về ngay, không đọc gì (Codex #653: trước đây đổi Mùa vụ vẫn đọc cả danh
	sách bánh dù công tắc tắt). Lưu một bánh thì hàng chờ giữ KHOÁ bánh, không giữ đường: đường
	/mon đọc lúc gửi (Codex #653: Marketing vừa đổi đường link thì bộ nhớ 10 phút của danh sách
	bánh còn link cũ). Bộ nhớ đó cũng bỏ luôn để trang /mon và sơ đồ trang thấy link mới."""
	try:
		if not _cai_dat()["bat"]:
			return 0
		if viec in ("banh", "mua"):
			if viec == "banh" and not khoa_banh:
				return 0
			from vagabond import google_merchant as gm

			try:
				frappe.cache().delete_value(gm.KHOA_DEM)
			except Exception:
				pass
			# Codex #653 vòng 3: đổi Mùa vụ cũng không chốt đường /mon lúc xếp (bánh vừa thêm vào mùa
			# chưa có trong bộ nhớ cũ); xếp dấu "@mua", lúc gửi mới đọc mọi trang /mon.
			if viec == "mua":
				return xep_hang(["/in-season"], mua=True)
			return xep_hang(["/in-season"], banh=[khoa_banh])
		return xep_hang(duong_theo_viec(viec))
	except Exception:
		try:
			frappe.log_error(title="IndexNow: không xếp được trang vừa đổi", message=frappe.get_traceback())
		except Exception:
			pass
		return 0


def khi_doi_mua(doc=None, method=None):
	bao_doi("mua")


def khi_doi_uu_dai(doc=None, method=None):
	bao_doi("uu_dai")


def khi_doi_tuyen_dung(doc=None, method=None):
	bao_doi("tuyen_dung")


def _ghi_lan_gui(dong):
	try:
		frappe.db.set_single_value("Vagabond Settings", "indexnow_lan_gui", dong[:240], update_modified=False)
		frappe.clear_document_cache("Vagabond Settings", "Vagabond Settings")
	except Exception:
		pass


def _luc():
	"""Giờ của tiệm (múi giờ của site), dạng 04/12/2026 13:20."""
	try:
		return frappe.utils.now_datetime().strftime("%d/%m/%Y %H:%M")
	except Exception:
		import datetime

		return datetime.datetime.now().strftime("%d/%m/%Y %H:%M")


def gui(ds):
	"""Gửi một danh sách đường lên IndexNow. Trả {so, ket_qua, that, urls}. Site thử chỉ ghi
	log "chạy thử". Lỗi thì ghi Error Log, không ném ra."""
	cd = _cai_dat()
	urls = loc_url(ds, duong_so_do())
	luc = _luc()
	if not urls:
		return {"so": 0, "ket_qua": "Không có trang nào trong sơ đồ trang để gửi", "that": 0, "urls": []}
	if not khoa_hop_le(cd["khoa"]):
		kq = "Chưa gửi: chưa có khoá IndexNow hợp lệ ở Cài đặt Vagabond"
		_ghi_lan_gui(dong_ket_qua(luc, len(urls), kq))
		return {"so": len(urls), "ket_qua": kq, "that": 0, "urls": urls}
	if not la_site_that():
		kq = "chạy thử, không gửi (site thử)"
		frappe.logger("vgb_indexnow").info("IndexNow chạy thử: %d URL sẽ gửi: %s" % (len(urls), ", ".join(urls)))
		print("IndexNow chạy thử: %d URL sẽ gửi:\n  %s" % (len(urls), "\n  ".join(urls)))
		_ghi_lan_gui(dong_ket_qua(luc, len(urls), kq))
		return {"so": len(urls), "ket_qua": kq, "that": 0, "urls": urls}
	try:
		import requests

		r = requests.post(DIEM_GUI, data=json.dumps(goi_gui(cd["khoa"], urls)), timeout=HET_GIO,
			headers={"Content-Type": "application/json; charset=utf-8"})
		kq = dien_giai(r.status_code)
		if r.status_code not in (200, 202):
			frappe.log_error(title="IndexNow: Bing không nhận danh sách trang", message="Mã %s\n%s\n%s" % (r.status_code, (r.text or "")[:500], "\n".join(urls[:50])))
	except Exception:
		kq = "Gửi lỗi, xem Nhật ký lỗi"
		frappe.log_error(title="IndexNow: gửi lên Bing bị lỗi", message=frappe.get_traceback())
	_ghi_lan_gui(dong_ket_qua(luc, len(urls), kq))
	return {"so": len(urls), "ket_qua": kq, "that": 1, "urls": urls}


def gui_hang_cho():
	"""Nhịp nền 10 phút: gửi các trang đang chờ. Tắt công tắc thì bỏ hàng chờ."""
	try:
		tho = list(frappe.cache().smembers(KHOA_HANG_CHO) or ())
		if not tho:
			return None
		# Codex #653: chỉ bỏ đúng các mục vừa đọc (srem), không xoá cả khoá. Trang được xếp
		# trong lúc đang gửi vẫn ở lại cho nhịp sau.
		frappe.cache().srem(KHOA_HANG_CHO, *tho)
		if not _cai_dat()["bat"]:
			return None
		duong, banh, mua = tach_hang_cho(x.decode() if isinstance(x, bytes) else str(x) for x in tho)
		so_do = None
		if mua:
			so_do = duong_so_do()
			duong += [d for d in so_do if d.startswith("/mon/")]
		# v728: đổi ưu đãi, vị trí tuyển, một bánh thì gửi kèm các trang chi tiết cùng loại.
		dau = [x + "/" for x in ("/uu-dai", "/tuyen-dung") if x in duong] + (["/banh/"] if banh else [])
		if dau:
			so_do = so_do if so_do is not None else duong_so_do()
			duong += [d for d in so_do if any(d.startswith(x) for x in dau)]
		if banh:
			from vagabond import google_merchant as gm

			ds_mon = gm.mon_dua_google()
			for k in banh:
				duong += duong_cua_banh(ds_mon, k)
		return gui(sorted(set(duong)))
	except Exception:
		frappe.log_error(title="IndexNow: nhịp gửi hàng chờ bị lỗi", message=frappe.get_traceback())
		return None


def _chi_quan_tri():
	if "System Manager" not in frappe.get_roles():
		frappe.throw("Chỉ Quản trị hệ thống được dùng nút này.", frappe.PermissionError)


@frappe.whitelist(methods=["POST"])
def gui_toan_bo():
	"""Nút "Gửi toàn bộ sitemap cho Bing" ở Cài đặt Vagabond."""
	_chi_quan_tri()
	if not _cai_dat()["bat"]:
		frappe.throw("IndexNow đang tắt. Tích ô Bật IndexNow cho Bing, bấm Lưu rồi gửi lại.")
	return gui(duong_so_do())


@frappe.whitelist(methods=["POST"])
def tao_khoa_moi():
	"""Nút "Tạo khoá IndexNow" ở Cài đặt Vagabond: sinh khoá mới và lưu vào ô khoá."""
	_chi_quan_tri()
	khoa = tao_khoa()
	frappe.db.set_single_value("Vagabond Settings", "indexnow_khoa", khoa)
	frappe.clear_document_cache("Vagabond Settings", "Vagabond Settings")
	return {"khoa": khoa, "tep": "%s/%s.txt" % (GOC, khoa)}


def kiem_khoa(doc=None, method=None):
	"""validate của Cài đặt Vagabond: khoá gõ tay phải đúng dạng của chuẩn IndexNow."""
	khoa = (doc.get("indexnow_khoa") or "").strip() if doc else ""
	if khoa and not khoa_hop_le(khoa):
		frappe.throw("Khoá IndexNow chỉ gồm chữ, số và gạch ngang, dài 8 tới 128 ký tự. Bấm Tạo khoá IndexNow để máy tự sinh.")
	if doc and doc.get("indexnow_bat") and not khoa:
		frappe.throw("Bật IndexNow cần có khoá. Bấm Tạo khoá IndexNow trước.")
