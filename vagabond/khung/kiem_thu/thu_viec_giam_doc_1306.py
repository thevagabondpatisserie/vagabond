"""Ca kiểm v1310: khối Anh cần quyết trên Hôm nay của giám đốc chỉ giữ việc tới lượt giám đốc, mỗi việc kèm đề xuất.

Anh Việt 31/12/2026: "Quyết gì mà lắm thế dài quá. Kế toán duyệt mà cũng báo anh làm gì", "Màn này bắt đầu lắm việc rồi
mà không có đề xuất hành động". Dữ liệu trong ca là dữ liệu giả.
"""

import subprocess
import types
import unittest.mock as um
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

frappe = gia_lap()
if not hasattr(frappe.utils, "get_url"):
	frappe.utils.get_url = lambda *a, **k: "https://vagabond.test"
from vagabond import ho_so_tt as hs  # noqa: E402
from vagabond import hom_nay_gd as G  # noqa: E402
from vagabond import hom_nay_gd_thuan as H  # noqa: E402
from vagabond import nhac_duyet_ns as nd  # noqa: E402
from vagabond import so_xe as sx  # noqa: E402
from vagabond import viec_can_lam as vcl  # noqa: E402

GOC = Path(__file__).resolve().parents[3]


def _hs(ma, ngay="2026-12-20", **k):
	return dict({"loai": "ho_so_tt", "phieu_chi": 0, "ma": ma, "phu": "NCC " + ma, "nhom": "Chờ giám đốc", "ngay": ngay, "tien": 1000, "nhan_tt": "Chờ duyệt", "mau": "#000"}, **k)


def _ra(ma, muc, *cau, ky=1):
	return {"ma": ma, "muc": muc, "ly": [{"muc": muc, "cau": c} for c in cau], "ky_duoc": ky}


@ca("v1310 bước hồ sơ thanh toán: chỉ bước chờ giám đốc và bản nháp của chính người xem là việc của giám đốc")
def _buoc():
	la("từng bước", [vcl.ben_cho_ho_so(t, "tm@example.test", "gd@example.test") for t in (hs.TT_NHAP, hs.TT_CHO_FIN, hs.TT_CHO_GD, hs.TT_DA_DUYET)],
		["Thu mua", "Kế toán", "", "Kế toán"])
	la("nháp của chính mình", vcl.ben_cho_ho_so(hs.TT_NHAP, "gd@example.test", "gd@example.test"), "")
	la("nháp không rõ người lập", vcl.ben_cho_ho_so(hs.TT_NHAP, "", ""), "Thu mua")


@ca("v1310 khối Anh cần quyết: việc của Kế toán, Thu mua không vào danh sách, chỉ đếm một dòng; việc không ghi bên chờ thì giữ lại")
def _luot():
	c = H.cho_anh([_hs("A", ben_cho="Kế toán"), _hs("B", ben_cho="Kế toán"), {"loai": "du_chi", "ma": "C", "ben_cho": "Thu mua"},
		{"loai": "loai_la", "ma": "D", "ngay": "2026-12-01"}, {"loai": "bai_dang", "ma": "E", "ngay": "2026-12-02", "ben_cho": ""}], [])
	la("còn hai việc", [(x["ma"], x["de_xuat"]) for x in c["ds"]], [("D", H.NEN_LAM_CHUNG), ("E", H.NEN_LAM["bai_dang"])])
	la("đếm bên khác, nhiều trước", (c["tong"], c["khac"], c["khac_ai"]), (2, 3, ["Kế toán", "Thu mua"]))
	la("không có gì", H.cho_anh([], [], {}), {"ds": [], "tong": 0, "hien": 5, "khac": 0, "khac_ai": []})


@ca("v1310 hồ sơ thanh toán: nhóm duyệt được gom một dòng, hồ sơ vướng đứng riêng kèm lý do, hồ sơ mình không được ký thì không bắt mình quyết")
def _ho_so():
	ds = [_hs("D1"), _hs("D2"), _hs("X1", "2026-12-10"), _hs("K1", "2026-12-25"), _hs("N1"), _hs("P1", phieu_chi=1, ngay="2026-12-01")]
	ra = [_ra("D1", "Dat"), _ra("D2", "Dat"), _ra("X1", "Can xem", "Trùng số tiền.", "Giá cao hơn lần trước."), _ra("K1", "Bi chan", "Thiếu hoá đơn."), _ra("N1", "Dat", ky=0)]
	c = H.cho_anh(ds, ra)
	la("thứ tự: gom, chưa nên duyệt, cần xem, việc khác", [(x.get("kieu") or x["ma"], x["nhan_tt"]) for x in c["ds"]],
		[("ra", "Nên duyệt"), ("K1", "Chưa nên duyệt"), ("X1", "Cần xem"), ("P1", "Chờ duyệt")])
	la("dòng gom", (c["ds"][0]["so"], c["ds"][0]["tien"], c["ds"][0]["phu"]), (2, 2000.0, "2 hồ sơ thanh toán duyệt được"))
	la("lý do", [x["de_xuat"] for x in c["ds"][1:]], ["Nên trả lại. Thiếu hoá đơn.", "Xem trước khi duyệt. Trùng số tiền. Còn 1 điểm nữa.", H.NEN_LAM["tra_truoc"]])
	la("hồ sơ chờ giám đốc khác", (c["khac"], c["khac_ai"]), (1, ["Giám đốc khác"]))
	mot = H.cho_anh([_hs("D1")], [_ra("D1", "Dat")])["ds"]
	la("một hồ sơ thì để nguyên dòng, mở đúng hồ sơ", (mot[0]["ma"], mot[0].get("kieu"), mot[0]["nhan_tt"]), ("D1", None, "Nên duyệt"))
	for nhan, r in (("rà hỏng", None), ("kết quả rà thiếu hồ sơ", [])):
		h = H.cho_anh([_hs("D1"), _hs("D2")], r)["ds"]
		la(nhan + ": không giấu, không bảo duyệt", [(x["ma"], x["de_xuat"]) for x in h], [(m, "Chưa rà được hồ sơ này. Mở hồ sơ xem trước khi duyệt.") for m in ("D1", "D2")])


@ca("v1310 đơn nhân sự: chỉ đếm đơn chính giám đốc phải duyệt; đếm hỏng thì giữ dòng; dòng của riêng mình không đụng")
def _don_ns():
	d = {"loai": "yeu_cau_ns", "ma": "nghi", "mo": "duyet", "phu": "3 đơn"}
	rieng = {"loai": "yeu_cau_ns", "ma": "x", "mo": "cua_toi"}
	la("không đơn nào của mình", H.cho_anh([d], [], {})["khac_ai"], ["Quản lý bộ phận"])
	la("có một đơn", H.cho_anh([d], [], {"nghi": 1})["ds"][0]["phu"], "1 đơn")
	la("đọc hỏng", H.cho_anh([d], [], None)["ds"][0]["phu"], "3 đơn")
	la("dòng riêng", len(H.cho_anh([rieng], [], {})["ds"]), 1)


@ca("v1310 cửa ngõ: danh sách, kết quả rà và số đơn nhân sự đi đúng chỗ; chỗ nào hỏng thì khối vẫn hiện")
def _cua():
	from vagabond import ra_app
	ds = [_hs("D1"), _hs("D2"), {"loai": "yeu_cau_ns", "ma": "nghi", "mo": "duyet", "phu": "3 đơn", "ngay": ""}]
	frappe.PermissionError = type("PermissionError", (Exception,), {})
	frappe.local.message_log = []

	def hong(*a, **k):
		raise RuntimeError("x")
	with um.patch.object(vcl, "danh_sach", lambda: {"ds": ds}), um.patch.object(ra_app, "ds", lambda: {"rows": [_ra("D1", "Dat"), _ra("D2", "Dat")]}), \
			um.patch.object(nd, "dem_cua_toi", lambda: {}):
		c = G._cho_anh()
		la("đủ", ([x.get("kieu") for x in c["ds"]], c["khac"]), (["ra"], 1))
	with um.patch.object(vcl, "danh_sach", lambda: {"ds": ds}), um.patch.object(ra_app, "ds", hong), um.patch.object(nd, "dem_cua_toi", hong):
		la("rà và đếm đều hỏng, không bảo duyệt", [(x["ma"], x["de_xuat"][:10]) for x in G._cho_anh()["ds"]], [("D1", "Chưa rà đượ"[:10]), ("D2", "Chưa rà đượ"[:10]), ("nghi", "Mở danh sách"[:10])])
	with um.patch.object(vcl, "danh_sach", hong):
		la("danh sách hỏng", G._cho_anh()["loi"], 1)
	with um.patch.object(vcl, "danh_sach", lambda: {"ds": [_hs("A", ben_cho="Kế toán")]}), um.patch.object(ra_app, "ds", hong), um.patch.object(G, "_im_lang", wraps=G._im_lang) as im:
		G._cho_anh()
		la("không hồ sơ nào chờ mình thì không rà", im.call_count, 1)


@ca("v1310 Codex #1363: 70 phiếu cũ của bên khác không đẩy phiếu chờ giám đốc ra ngoài danh sách (dự chi, hồ sơ thanh toán, nộp quỹ, hàng tặng)")
def _khong_cat():
	from vagabond import du_chi as dc
	from vagabond import hang_tang as ht
	vtd = types.SimpleNamespace(dong_viec=lambda loai, ma, nhom, phu, ngay, tre: {"loai": loai, "ma": ma, "ngay": str(ngay)})
	gd = "gd@example.test"

	def bang(khac, cua, cot):
		rows = [frappe._dict(dict(cot, name="K%02d" % i, **khac)) for i in range(70)] + [frappe._dict(dict(cot, name="GD", **cua))]
		return lambda dt, *a, limit_page_length=20, **k: rows[:limit_page_length or None]
	ngay = {"ngay_dot": "2026-12-10", "tong_tra": 1, "tong_gia_han": 0, "ngay": "2026-12-10", "han_tra_som_nhat": "2026-12-10", "tong_tien": 1, "con_lai": 1, "creation": "2026-12-10 08:00:00"}
	vai = {"AP Giám đốc", "Accounts Manager", "System Manager"}
	nguon = (("dự chi", bang({"trang_thai": dc.TT_CHO_FIN}, {"trang_thai": dc.TT_CHO_GD}, ngay), lambda: dc.viec(vai)),
		("hồ sơ", bang({"trang_thai": hs.TT_DA_DUYET}, {"trang_thai": hs.TT_CHO_GD}, ngay), lambda: vcl._viec_ho_so_tt(vai)),
		("nộp quỹ", bang({"nguoi_nhan_du_kien": "x@example.test"}, {"nguoi_nhan_du_kien": gd}, ngay), lambda: vcl._viec_nop_quy(vai)))
	import vagabond
	with um.patch.dict("sys.modules", {"vagabond.viec_tu_dong": vtd}), um.patch.object(vagabond, "viec_tu_dong", vtd, create=True), \
			um.patch.object(vcl, "_viec_tra_truoc", lambda v: []), um.patch.object(vcl, "_viec_lo_thieu_unc", lambda: []), um.patch.object(frappe.session, "user", gd):
		for ten, doc, ham in nguon:
			with um.patch.object(frappe, "get_all", doc, create=True):
				c = H.cho_anh(ham(), [])
			la(ten, ([x["ma"] for x in c["ds"]], c["khac"]), (["GD"], 70))
	with um.patch.object(ht, "don_cho_giam_doc", lambda cot: [frappe._dict(ngay, name="T%02d" % i) for i in range(70)]), um.patch.object(ht, "cho_bao_lau", lambda *a: (1, 0)):
		la("hàng tặng đếm đủ", H.cho_anh(vcl._viec_hang_tang(vai), [])["tong"], 70)
	ql = [frappe._dict(ngay, name=n, vgb_tang_ql_tt=t, vgb_tang_ql=u) for n, t, u in (("A", ht.QL_CHO, "ql@example.test"), ("B", ht.QL_CHO, gd), ("C", ht.QL_DUYET, "ql@example.test"), ("D", None, None))]
	with um.patch.object(ht, "don_cho_giam_doc", lambda cot: ql), um.patch.object(ht, "cho_bao_lau", lambda *a: (1, 0)), um.patch.object(frappe.session, "user", gd):
		c = H.cho_anh(vcl._viec_hang_tang(vai), [])
	la("đơn tặng còn chờ quản lý tại quầy chưa phải việc của giám đốc", ([x["ma"] for x in c["ds"]], c["khac_ai"]), (["B", "C", "D"], ["Quản lý tại quầy"]))


@ca("v1381 khoản khai chi phí xe chờ duyệt là việc của Kế toán: giám đốc không thấy trong Anh cần quyết, Kế toán vẫn thấy; câu Nên làm đúng từng việc của xe")
def _khoan_xe():
	def canh_bao(ds):
		for r in ds:
			r.update({"ten_nguoi": "Người khai", "canh_bao": ["Có thể khai hai lần, giống khoản CPVD-GIA-01."] if r["name"] == "CPVD-GIA-02" else []})
	khoan = [frappe._dict(name="CPVD-GIA-%02d" % i, shipper="nv@example.test", ngay="2026-12-31", loai="Xăng xe", so_tien=50000, xe="") for i in (1, 2)]
	muc = [{"k": k, "ten": k, "tt": sx.QUA, "cau": "", "han": "2026-12-30"} for k in ("nhot", "bao_hiem", "kiem_dinh")]
	han = {"XE-GIA": {"muc": muc, "moc": [(sx.ngay("2026-01-01"), 100)], "xe": {}}}
	with um.patch.object(sx, "ds_xe", lambda: {"XE-GIA": {}}), um.patch.object(sx, "nguoi_giu", lambda ds: {"XE-GIA": {"user": "giu@example.test"}}), \
			um.patch.object(sx, "han_ca_doi", lambda *a: han), um.patch.object(sx, "ten_xe", lambda x: "Xe giả"), um.patch.object(sx, "nowdate", lambda: "2027-01-01"), \
			um.patch.object(sx, "cho_man_chi_phi", canh_bao), um.patch.object(frappe, "get_all", lambda *a, **k: [frappe._dict(x) for x in khoan]):
		kt, giu = sx.viec("kt@example.test", {"Accounts User"}), sx.viec("giu@example.test", set())
	la("chỉ khoản có cảnh báo, chờ Kế toán", [(x["ma"], x["muc"], x.get("ben_cho")) for x in kt], [("CPVD-GIA-02", "duyet", "Kế toán")])
	c = H.cho_anh(kt, [])
	la("giám đốc không phải quyết", (c["tong"], c["khac"], c["khac_ai"]), (0, 1, ["Kế toán"]))
	with um.patch.object(vcl, "la_giam_doc", lambda vai: False):
		la("Kế toán vẫn thấy trong Việc cần làm", [x["ma"] for x in vcl.tach_cho_giam_doc(kt, {"Accounts User"})[0]], ["CPVD-GIA-02"])
	cau = {x["muc"]: x["de_xuat"] for x in H.cho_anh(giu, [])["ds"]}
	la("việc của người giữ xe", sorted(cau), ["bao_hiem", "kiem_dinh", "km", "nhot"])
	la("mỗi việc một câu, việc không có câu riêng thì theo loại", (len(set(cau.values())), cau["nhot"]), (4, H.NEN_LAM["xe_giao"]))
	dung("khoản khai thì xem rồi duyệt, không bảo mang xe đi làm", "duyệt" in H.nen_lam(kt[0]) and "Mang xe" not in H.nen_lam(kt[0]))


@ca("v1310 bộ phận: mọi con số vàng, đỏ đều có câu nên làm gì; xanh và chưa đọc được thì không")
def _bo_phan():
	ma = {x[0] for x in H.CHI_SO} | {"viec_ca", "kiem_banh"}
	la("đủ câu cho mọi mã", sorted(ma - set(H.DE_XUAT_BP)), [])
	bp = H.bo_phan({"chat": 6, "don_treo": 0, "dat_ban": None}, H.viec_ca(1, 2))
	la("câu theo màu", [(d["ma"], bool(d["de_xuat"])) for b in bp for d in b["dong"]], [("chat", True), ("don_treo", False), ("dat_ban", False), ("viec_ca", True)])
	cau = list(H.DE_XUAT_BP.values()) + list(H.NEN_LAM.values()) + list(H.NEN_LAM_MUC.values()) + [H.NEN_LAM_CHUNG]
	la("câu ngắn, đọc một hơi", [x for x in cau if len(x) > 125 or not x.endswith(".")], [])
	thay = {x[0] for x in vcl.LOAI_PHIEU if vcl.thay_duoc(x[0], {"Giám đốc"}) or vcl.thay_duoc(x[0], {"AP Giám đốc"})} | set(vcl.VIEC_HE_TRONG)
	la("mọi loại việc giám đốc thấy được đều có câu riêng", sorted(thay - set(H.NEN_LAM) - {"ho_so_tt"}), [])


@ca("v1310 màn thật trong node: 5 dòng rồi Xem N việc còn lại, bấm nhóm mở Rà hồ sơ, bấm dòng mở đúng phiếu, ô Chờ anh cuộn tới khối (hanh_vi/hngd_can_quyet_1306.js)")
def _man():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/hngd_can_quyet_1306.js"], cwd=GOC, capture_output=True, timeout=120)
	dung("ca node đạt: " + (r.stdout + r.stderr).decode("utf-8")[-900:] * (r.returncode != 0), r.returncode == 0)
