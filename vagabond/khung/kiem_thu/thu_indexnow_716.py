# -*- coding: utf-8 -*-
"""v716 (anh Việt 04/12/2026): IndexNow cho Bing và bộ tự kiểm SEO.

Ca chốt:
  - chỉ gửi URL công khai có trong sơ đồ trang; không bao giờ gửi /app, /desk, /bep, /login;
  - đổi gì thì gửi đúng trang liên quan; công tắc tắt thì không xếp hàng, không gửi;
  - site thử chỉ ghi log "chạy thử", không gọi ra ngoài; gửi lỗi không làm hỏng việc lưu;
  - khoá đúng dạng của chuẩn IndexNow; tệp khoá chỉ trả đúng khoá đang lưu;
  - bộ tự kiểm SEO: phép đọc trang, bắt lỗi, so mốc (chạy bằng node, hanh_vi/kiem_seo_716.js).
"""
import json
import subprocess
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import indexnow as n  # noqa: E402

GOC = Path(__file__).resolve().parents[3]
SO_DO = ["/", "/dat-truoc", "/in-season", "/uu-dai", "/tuyen-dung", "/dat-ban", "/mon/classic-panettone", "/mon/GIA002"]


@ca("v716 IndexNow: chỉ URL trong sơ đồ trang, bỏ khu nội bộ, bỏ trùng, bỏ chuỗi hỏi; gói gửi đúng chuẩn")
def _loc():
	la("lọc", n.loc_url(["/in-season", "/in-season?x=1", "https://thevagabondpatisserie.com/mon/classic-panettone/", "/app/vagabond-settings", "/login", "/bep", "/desk",
		"/khong-co-trong-so-do", "//evil.example/x", "https://evil.example/in-season", "", None, "/"], SO_DO),
		["https://thevagabondpatisserie.com/in-season", "https://thevagabondpatisserie.com/mon/classic-panettone", "https://thevagabondpatisserie.com"])
	la("khu nội bộ bị loại kể cả khi ai đó lỡ đưa vào sơ đồ trang", n.loc_url(["/app", "/app/x", "/login", "/bep", "/desk", "/api/method/x", "/web_moi/banh"],
		["/app", "/app/x", "/login", "/bep", "/desk", "/api/method/x", "/web_moi/banh"]), [])
	g = n.goi_gui("khoa-thu-12345678", ["https://thevagabondpatisserie.com/in-season"])
	la("gói gửi", g, {"host": "thevagabondpatisserie.com", "key": "khoa-thu-12345678", "keyLocation": "https://thevagabondpatisserie.com/khoa-thu-12345678.txt",
		"urlList": ["https://thevagabondpatisserie.com/in-season"]})
	la("trần 10.000 URL một lần", len(n.goi_gui("k" * 8, ["u"] * 10050)["urlList"]), 10000)
	dung("điểm gửi", n.DIEM_GUI == "https://api.indexnow.org/indexnow")


@ca("v716 IndexNow: đổi gì gửi trang đó; khoá đúng dạng; câu kết quả cho người đọc")
def _viec():
	mon = ["/mon/classic-panettone", "/mon/GIA002"]
	la("lưu Biên tập web của một bánh", n.duong_theo_viec("banh", mon, ["/mon/classic-panettone", "/mon/GIA002"]), ["/mon/classic-panettone", "/mon/GIA002", "/in-season"])
	la("đổi Mùa vụ", n.duong_theo_viec("mua", mon), ["/in-season"] + mon)
	la("đổi ưu đãi, tuyển dụng", [n.duong_theo_viec("uu_dai"), n.duong_theo_viec("tuyen_dung"), n.duong_theo_viec("la")], [["/uu-dai"], ["/tuyen-dung"], []])
	la("khoá", [n.khoa_hop_le(x) for x in ("a" * 8, "a" * 7, "abc-DEF-0123456789", "co dau cach", "khoá-có-dấu", "", None, "a" * 129, "../../etc/passwd")],
		[True, False, True, False, False, False, False, False, False])
	k = n.tao_khoa()
	dung("khoá tự sinh 32 ký tự hex, hợp lệ", len(k) == 32 and n.khoa_hop_le(k) and n.tao_khoa() != k)
	la("dòng Lần gửi gần nhất", n.dong_ket_qua("04/12/2026 13:20", 12, n.dien_giai(200)), "04/12/2026 13:20 · 12 URL · Bing đã nhận")
	la("mã lỗi của Bing", [n.dien_giai(x) for x in (202, 403, 422, 429, 500)], ["Bing đã nhận, đang kiểm khoá", "Bing từ chối: khoá không khớp tệp khoá trên web",
		"Bing từ chối: URL không thuộc tên miền hoặc khoá sai", "Bing báo gửi quá dày, thử lại sau", "Bing trả mã 500"])


class _Kho:
	def __init__(self):
		self.d = {}

	def sadd(self, k, *v):
		self.d.setdefault(k, set()).update(v)

	def smembers(self, k):
		return set(self.d.get(k) or ())

	def delete_value(self, k):
		self.d.pop(k, None)

	def srem(self, k, *v):
		self.d.setdefault(k, set()).difference_update(v)
		if not self.d[k]:
			self.d.pop(k)


def _voi(bat, khoa, that, ham):
	"""Chạy ham với Cài đặt, hàng chờ, sơ đồ trang giả; đếm số lần gọi ra ngoài và Error Log."""
	import sys
	import types
	import frappe
	kho, goi, loi, ghi = _Kho(), [], [], []
	cu = {k: getattr(n, k) for k in ("_cai_dat", "la_site_that", "duong_so_do", "_ghi_lan_gui")}
	cu_f = {k: getattr(frappe, k, None) for k in ("cache", "log_error", "logger")}
	gia = types.ModuleType("requests")

	def post(url, **kw):
		goi.append((url, json.loads(kw["data"])))
		if khoa == "khoa-lam-bing-loi":
			raise RuntimeError("mạng hỏng")
		return types.SimpleNamespace(status_code=200, text="")
	gia.post = post
	cu_rq = sys.modules.get("requests")
	sys.modules["requests"] = gia
	n._cai_dat = lambda: {"bat": bat, "khoa": khoa}
	n.la_site_that = lambda: that
	n.duong_so_do = lambda: list(SO_DO)
	n._ghi_lan_gui = ghi.append
	frappe.cache = lambda: kho
	frappe.log_error = lambda **kw: loi.append(kw.get("title"))
	frappe.logger = lambda *a, **k: types.SimpleNamespace(info=lambda *a, **k: None)
	try:
		return ham(), goi, loi, ghi, kho
	finally:
		for k, v in cu.items():
			setattr(n, k, v)
		for k, v in cu_f.items():
			setattr(frappe, k, v)
		if cu_rq is None:
			sys.modules.pop("requests", None)
		else:
			sys.modules["requests"] = cu_rq


@ca("v716 IndexNow: tắt thì không xếp hàng, không gửi; site thử chỉ chạy thử; site thật gửi đúng một lần; lỗi mạng không ném ra")
def _gui():
	kq, goi, loi, ghi, kho = _voi(0, "khoa-thu-12345678", True, lambda: (n.xep_hang(["/in-season"]), n.gui_hang_cho()))
	la("công tắc tắt", (kq, goi, kho.d), ((0, None), [], {}))
	kq, goi, loi, ghi, kho = _voi(1, "khoa-thu-12345678", False, lambda: (n.xep_hang(["/in-season", "/app/x", "/uu-dai?a=1"]), n.gui_hang_cho()))
	dung("site thử: không gọi ra ngoài, ghi rõ chạy thử, vẫn liệt kê URL sẽ gửi", goi == [] and kq[1]["that"] == 0 and "chạy thử" in kq[1]["ket_qua"]
		and kq[1]["urls"] == ["https://thevagabondpatisserie.com/in-season", "https://thevagabondpatisserie.com/uu-dai"] and "chạy thử" in ghi[0])
	la("gửi xong hàng chờ trống", kho.d, {})
	kq, goi, loi, ghi, kho = _voi(1, "khoa-thu-12345678", True, lambda: (n.xep_hang(["/in-season", "/login", "/mon/GIA002"]), n.gui_hang_cho(), n.gui_hang_cho()))
	la("site thật: một lần gọi, đúng điểm gửi, đúng URL, không có /login", [(u, g["urlList"]) for u, g in goi],
		[("https://api.indexnow.org/indexnow", ["https://thevagabondpatisserie.com/in-season", "https://thevagabondpatisserie.com/mon/GIA002"])])
	dung("kết quả và dòng Lần gửi gần nhất; nhịp sau không gửi lại", kq[1]["ket_qua"] == "Bing đã nhận" and ghi[0].endswith("2 URL · Bing đã nhận") and kq[2] is None)
	kq, goi, loi, ghi, kho = _voi(1, "khoa-lam-bing-loi", True, lambda: n.gui(["/in-season"]))
	dung("mạng hỏng: không ném lỗi, có Error Log, dòng kết quả nói gửi lỗi", kq["ket_qua"] == "Gửi lỗi, xem Nhật ký lỗi" and loi == ["IndexNow: gửi lên Bing bị lỗi"])
	kq, goi, loi, ghi, kho = _voi(1, "ngan", True, lambda: n.gui(["/in-season"]))
	dung("khoá sai dạng: không gửi", goi == [] and "chưa có khoá" in kq["ket_qua"])
	kq, goi, loi, ghi, kho = _voi(1, "khoa-thu-12345678", True, lambda: n.gui(["/app", "/khong-co"]))
	dung("không có URL hợp lệ: không gọi ra ngoài", goi == [] and kq["so"] == 0)


@ca("v716 IndexNow: nối vào Cài đặt, lịch 10 phút, các chỗ đổi nội dung, tệp khoá; bộ tự kiểm SEO nối vào CI")
def _noi():
	dt = json.loads((GOC / "vagabond/vagabond/doctype/vagabond_settings/vagabond_settings.json").read_text())
	f = {x["fieldname"]: x for x in dt["fields"]}
	la("ô ở Cài đặt", [(k, f[k]["fieldtype"], f[k]["label"]) for k in ("sec_indexnow", "indexnow_bat", "indexnow_khoa", "indexnow_tao_khoa", "indexnow_gui_het", "indexnow_lan_gui")],
		[("sec_indexnow", "Section Break", "IndexNow cho Bing"), ("indexnow_bat", "Check", "Bật IndexNow cho Bing"), ("indexnow_khoa", "Data", "Khoá IndexNow"),
			("indexnow_tao_khoa", "Button", "Tạo khoá IndexNow"), ("indexnow_gui_het", "Button", "Gửi toàn bộ sitemap cho Bing"), ("indexnow_lan_gui", "Data", "Lần gửi gần nhất")])
	dung("mặc định tắt; dòng lần gửi chỉ đọc; chỉ Quản trị hệ thống sửa Cài đặt", f["indexnow_bat"]["default"] == "0" and f["indexnow_lan_gui"].get("read_only") == 1
		and [p["role"] for p in dt["permissions"]] == ["System Manager"])
	fo = dt["field_order"]
	loai = {x["fieldname"]: x["fieldtype"] for x in dt["fields"]}
	tab = [x for x in fo[:fo.index("sec_indexnow")] if loai[x] == "Tab Break"][-1]
	la("nằm trong tab Web & quảng cáo", f[tab]["label"], "Web & quảng cáo")
	hooks = (GOC / "vagabond/hooks.py").read_text()
	dung("nhịp 10 phút và ba loại chứng từ", '"*/10 * * * *", []).append("vagabond.indexnow.gui_hang_cho")' in hooks and all(x in hooks for x in (
		'("Vagabond Mua Vu", "vagabond.indexnow.khi_doi_mua")', '("Vagabond CTKM", "vagabond.indexnow.khi_doi_uu_dai")', '("Vagabond Vi Tri Tuyen", "vagabond.indexnow.khi_doi_tuyen_dung")')))
	dung("tệp khoá /<khoá>.txt", '{"from_route": "/<vgb_khoa>.txt", "to_route": "vgb-indexnow.txt"}' in hooks and (GOC / "vagabond/www/vgb-indexnow.txt").read_text() == "{{ khoa }}"
		and "ten != khoa" in (GOC / "vagabond/www/vgb_indexnow.py").read_text() and "raise frappe.PageDoesNotExistError" in (GOC / "vagabond/www/vgb_indexnow.py").read_text())
	dung("lưu thẻ Bánh thì báo Bing sau khi đã lưu", 'bg.save()\n\t# v716' in (GOC / "vagabond/banh_web.py").read_text() and 'indexnow.bao_doi("banh", khoa)' in (GOC / "vagabond/banh_web.py").read_text())
	js = (GOC / "vagabond/vagabond/doctype/vagabond_settings/vagabond_settings.js").read_text()
	dung("hai nút gọi đúng hàm máy chủ, hỏi lại trước khi gửi", "method: 'vagabond.indexnow.tao_khoa_moi'" in js and "method: 'vagabond.indexnow.gui_toan_bo'" in js and "frappe.confirm('Gửi toàn bộ trang" in js)
	src = (GOC / "vagabond/indexnow.py").read_text()
	dung("hai hàm mở ra ngoài đều kiểm vai Quản trị hệ thống", src.count("_chi_quan_tri()") >= 3 and src.count('@frappe.whitelist(methods=["POST"])') == 2)
	dung("không nạp requests lúc nạp mô đun (máy CI không có)", "\nimport requests" not in src and "\t\timport requests\n" in src)
	ci = (GOC / "vagabond/khung/staging/chay_web_ci.sh").read_text()
	dung("job bench chạy bộ tự kiểm SEO trên site preview với tệp mốc, gửi thử IndexNow, chụp Cài đặt", "node cong_cu/kiem_seo.cjs --goc http://127.0.0.1:8000 --che-do pr --moc cong_cu/seo/moc_preview.json" in ci
		and "vagabond.khung.staging.seo_ci" in ci and "chup_indexnow.cjs" in ci)
	ngay = (GOC / ".github/workflows/seo-hang-ngay.yml").read_text()
	dung("mỗi sáng chạy trên site thật; lỗi mới thì Telegram kỹ thuật báo", "cron: '40 23 * * *'" in ngay and "--goc https://thevagabondpatisserie.com --che-do ngay" in ngay
		and "Tu kiem SEO hang ngay" in (GOC / ".github/workflows/telegram.yml").read_text())


@ca("v716 bộ tự kiểm SEO: đọc trang như máy, bắt từng loại lỗi, robots.txt, so mốc (node, hanh_vi/kiem_seo_716.js)")
def _seo():
	r = subprocess.run(["node", str(GOC / "vagabond/khung/kiem_thu/hanh_vi/kiem_seo_716.js")], capture_output=True, text=True, timeout=120)
	la("bộ ca node đạt hết", (r.returncode, "12 ca dat, 0 ca hong" in r.stdout), (0, True))


@ca("v716 IndexNow hàng chờ (Codex #653): trang được xếp trong lúc đang gửi vẫn còn cho nhịp sau, không bị xoá mất")
def _hang_cho_nguyen_tu():
	def chay():
		n.xep_hang(["/in-season"])
		kho = __import__("frappe").cache()
		doc_cu = kho.smembers

		def smembers_roi_co_nguoi_luu(k):
			ra = doc_cu(k)
			kho.sadd(k, "/tuyen-dung")  # người dùng lưu đúng lúc nhịp nền vừa đọc hàng chờ
			return ra
		kho.smembers = smembers_roi_co_nguoi_luu
		kq = n.gui_hang_cho()
		kho.smembers = doc_cu
		return kq
	kq, goi, loi, ghi, kho = _voi(1, "khoa-thu-12345678", True, chay)
	la("lần này gửi đúng trang đã đọc", [g["urlList"] for _u, g in goi], [["https://thevagabondpatisserie.com/in-season"]])
	la("trang xếp trong lúc gửi còn trong hàng chờ", kho.d.get(n.KHOA_HANG_CHO), {"/tuyen-dung"})


def _gm_gia(link):
	import types
	return types.SimpleNamespace(mon_dua_google=lambda lam_moi=False: [{"ma": "KT716-L", "the": "banh-kiem", "duong": link, "gia": 2},
		{"ma": "KT716-N", "the": "banh-kiem", "duong": "", "gia": 1}], duong_cua=__import__("vagabond.google_merchant", fromlist=["x"]).duong_cua, KHOA_DEM="vgb_google_merchant")


@ca("v716 IndexNow đổi đường link bánh (Codex #653): hàng chờ giữ khoá bánh, lúc gửi mới đọc link nên Bing nhận link MỚI; lưu bánh thì bỏ bộ nhớ 10 phút của danh sách bánh")
def _link_moi():
	import sys
	import vagabond
	cu, cu_attr = sys.modules.get("vagabond.google_merchant"), getattr(vagabond, "google_merchant", None)

	def dat(gm):
		sys.modules["vagabond.google_merchant"] = gm
		vagabond.google_merchant = gm

	def chay():
		dat(_gm_gia("link-cu"))
		n.duong_so_do = lambda: list(SO_DO) + ["/mon/link-cu", "/mon/KT716-N"]
		kho = __import__("frappe").cache()
		kho.sadd("vgb_google_merchant", "giu-cho")
		n.bao_doi("banh", "banh-kiem")
		da_bo = "vgb_google_merchant" not in kho.d
		dat(_gm_gia("link-moi"))
		n.duong_so_do = lambda: list(SO_DO) + ["/mon/link-moi", "/mon/KT716-N"]
		return da_bo, n.gui_hang_cho()
	try:
		kq, goi, loi, ghi, kho = _voi(1, "khoa-thu-12345678", True, chay)
	finally:
		if cu is None:
			sys.modules.pop("vagabond.google_merchant", None)
		else:
			sys.modules["vagabond.google_merchant"] = cu
		if cu_attr is not None:
			vagabond.google_merchant = cu_attr
	dung("lưu bánh bỏ bộ nhớ danh sách bánh để trang /mon và sơ đồ trang thấy link mới", kq[0])
	la("gửi link mới, cả size phụ, và /in-season; không gửi link cũ", [g["urlList"] for _u, g in goi],
		[["https://thevagabondpatisserie.com/in-season", "https://thevagabondpatisserie.com/mon/KT716-N", "https://thevagabondpatisserie.com/mon/link-moi"]])
	la("không có Error Log", loi, [])


@ca("v716 IndexNow tắt (Codex #653, cùng loại): đổi Mùa vụ, lưu bánh không đọc danh sách bánh, không đụng bộ nhớ, không ghi lỗi")
def _tat_khong_doc():
	def doc_so_do():
		raise AssertionError("IndexNow tắt mà vẫn đọc sơ đồ trang")

	def chay():
		n.duong_so_do = doc_so_do
		return n.bao_doi("mua"), n.bao_doi("banh", "banh-kiem"), n.bao_doi("uu_dai")
	kq, goi, loi, ghi, kho = _voi(0, "", True, chay)
	la("không xếp gì, không lỗi, không đụng bộ nhớ", (kq, loi, kho.d), ((0, 0, 0), [], {}))


@ca("v716 IndexNow đổi Mùa vụ (Codex #653 vòng 3): hàng chờ giữ dấu Mùa vụ, lúc gửi mới đọc các trang /mon nên bánh vừa thêm vào mùa cũng được báo; bỏ bộ nhớ danh sách bánh")
def _mua_doc_luc_gui():
	so_do = {"v": list(SO_DO) + ["/mon/banh-cu"]}

	def chay():
		n.duong_so_do = lambda: list(so_do["v"])
		kho = __import__("frappe").cache()
		kho.sadd("vgb_google_merchant", "giu-cho")
		n.bao_doi("mua")
		da_bo = "vgb_google_merchant" not in kho.d
		so_do["v"] = list(SO_DO) + ["/mon/banh-cu", "/mon/banh-moi-them"]  # Marketing vừa thêm bánh vào mùa
		return da_bo, n.gui_hang_cho()
	kq, goi, loi, ghi, kho = _voi(1, "khoa-thu-12345678", True, chay)
	dung("đổi Mùa vụ bỏ bộ nhớ danh sách bánh", kq[0])
	la("gửi /in-season và mọi trang /mon lúc gửi, có bánh mới thêm", [g["urlList"] for _u, g in goi], [["https://thevagabondpatisserie.com/in-season",
		"https://thevagabondpatisserie.com/mon/GIA002", "https://thevagabondpatisserie.com/mon/banh-cu", "https://thevagabondpatisserie.com/mon/banh-moi-them",
		"https://thevagabondpatisserie.com/mon/classic-panettone"]])
