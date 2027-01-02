"""v1377: công nợ phải thu xem theo công ty (mã số thuế) cho kế toán, khách lẻ một dòng.

Kế toán xin 01/01/2027, anh Việt chọn "Thêm bản xem theo công ty": cùng những hoá đơn
với bản theo người đặt, cùng số còn phải đòi, chỉ gom khác. Không đổi sổ 131.
Dữ liệu bịa, mã số thuế bịa.
"""

from unittest import mock

from vagabond.khung.kiem_thu.nen import ca, dung, la, gia_lap

fr = gia_lap()

from vagabond import gom_phap_nhan as gpn  # noqa: E402
from vagabond.khung.kiem_thu.thu_cong_no_571 import Doi, _nap_cong_no  # noqa: E402

cn = _nap_cong_no()
A, B = "0100000001", "0100000002"


def _hd(name, tien, mst="", ten="", khach="K1", ten_khach="Người Một", ngay="2026-12-01", **k):
	return dict({"name": name, "tien": tien, "mst": mst, "ten_xhd": ten, "khach": khach, "ten_khach": ten_khach, "ngay": ngay, "hddt_so": "", "phieu": ""}, **k)


HD = [
	_hd("H1", 100, A, "Công ty TNHH Mẫu A"),
	_hd("H2", 200, "010 000 0001", "Người Hai", "K2", "Người Hai", "2026-12-05", phieu="P1", hddt_so="777"),
	_hd("H3", 900, B, "CÔNG TY CỔ PHẦN MẪU B", "K1", "Người Một", "2027-01-02"),
	_hd("H4", 5000, "", "Bán cho người tiêu dùng", "K1", "Người Một", "2026-12-31"),
	_hd("H5", 50, "không có", "Người Ba", "K3", "Người Ba"),
	_hd("H6", 7, "12345", "Công ty Gõ Sai", "K4", "Người Bốn"),
]


@ca("v1377 gom theo mã số thuế: hai người đặt cùng công ty một dòng, mọi tờ không mã một dòng Khách lẻ đứng cuối")
def _gom():
	ds, tong, loc = gpn.gom_theo_mst(HD)
	la("các dòng", [(v["mst"], v["ten"], v["so_hd"], v["tien"]) for v in ds], [
		(B, "CÔNG TY CỔ PHẦN MẪU B", 1, 900.0), (A, "Công ty TNHH Mẫu A", 2, 300.0), ("", "Khách lẻ", 3, 5057.0)])
	la("người đặt vẫn thấy", ds[1]["nguoi"], ["Người Một", "Người Hai"])
	la("phần đã gom", ds[1]["tien_gom"], 200.0)
	la("tổng", (tong, loc), (6257.0, 6257.0))
	la("mã gõ sai dạng có cờ, không có mã thì không", [(d["name"], d["mst_sai"]) for d in ds[2]["hd"]], [("H5", 0), ("H6", 1), ("H4", 0)])
	dung("không sửa dữ liệu đưa vào", HD[1]["mst"] == "010 000 0001")


@ca("v1377 tên công ty: có loại hình pháp lý thắng tên người dù tên người nhiều hơn; không có thì tên gặp nhiều nhất")
def _ten():
	la("tên pháp nhân", gpn.ten_phap_nhan(["Người A", "HỘ KINH DOANH MẪU", "Người A"]), "HỘ KINH DOANH MẪU")
	la("chỉ có loại hình thì không tính là tên", gpn.ten_phap_nhan(["Công ty TNHH", "Mẫu Cà Phê"]), "Mẫu Cà Phê")
	la("nhiều nhất", gpn.ten_phap_nhan(["Một", "Hai", "Một"]), "Một")
	la("trống", gpn.ten_phap_nhan(["", None]), "")
	la("mã có mà không tên: lấy người đặt", gpn.gom_theo_mst([_hd("X", 1, A)])[0][0]["ten"], "Người Một")


@ca("v1377 tìm và lọc ngày: theo ngày hoá đơn, hai đầu tính; tổng thật không teo theo bộ lọc")
def _loc():
	ds, tong, loc = gpn.gom_theo_mst(HD, "", None, "2026-12-31")
	la("tới 31/12 bỏ tờ 02/01", (sorted(d["name"] for v in ds for d in v["hd"]), tong, loc), (["H1", "H2", "H4", "H5", "H6"], 6257.0, 5357.0))
	la("tìm tên công ty ra cả tờ ghi tên người", [d["name"] for v in gpn.gom_theo_mst(HD, "mau a")[0] for d in v["hd"]], ["H1", "H2"])
	la("tìm mã số thuế", [v["mst"] for v in gpn.gom_theo_mst(HD, B)[0]], [B])
	la("tìm người đặt: chỉ tờ của người đó", [(v["mst"], v["tien"]) for v in gpn.gom_theo_mst(HD, "nguoi hai")[0]], [(A, 200.0)])
	la("tìm số hoá đơn điện tử", [d["name"] for v in gpn.gom_theo_mst(HD, "777")[0] for d in v["hd"]], ["H2"])
	gan = [_hd("HDB-261230-000044", 1, khach="KL000001"), _hd("HDB-261230-000045", 2, A, khach="KL000044")]
	la("gõ nguyên số hoá đơn chỉ ra đúng tờ đó, không lẫn mã khách trùng số", [d["name"] for v in gpn.gom_theo_mst(gan, "HDB-261230-000044")[0] for d in v["hd"]], ["HDB-261230-000044"])
	la("không khớp", gpn.gom_theo_mst(HD, "zzzz")[0], [])


TO = {
	"T1": Doi(name="T1", customer="K1", customer_name="Người Một", posting_date="2026-12-01", grand_total=1000.0, outstanding_amount=1000.0, vgb_pt_thanh_toan="Công nợ"),
	"T2": Doi(name="T2", customer="K1", customer_name="Người Một", posting_date="2026-12-02", grand_total=500.0, outstanding_amount=500.0, vgb_pt_thanh_toan="Công nợ"),
	"T3": Doi(name="T3", customer="K2", customer_name="Người Hai", posting_date="2026-12-03", grand_total=300.0, outstanding_amount=300.0, vgb_pt_thanh_toan="Công nợ"),
}
MUA = {"T1": (A, "Công ty TNHH Mẫu A", "101"), "T2": ("", "Bán cho người tiêu dùng", "102"), "T3": (A, "Công ty TNHH Mẫu A", "")}


KHOAN = []


def _chay(f):
	"""Chạy thật ds_khach_no, xuat_no; chỉ thay cửa quyền và cửa đọc bảng. T3 đã nằm trong phiếu P9."""
	from vagabond import quyen_vao
	from vagabond import thu_tien as tt
	goi = []

	def doc(dt, filters=None, **k):
		goi.append(filters)
		return [Doi(name=n, vgb_xhd_mst=MUA[n][0], vgb_xhd_ten=MUA[n][1], custom_hddt_so=MUA[n][2]) for n in filters["name"][1]]

	def tinh(rows, *a, **k):
		for r in rows:
			r["con_no"] = r["outstanding_amount"] - (400.0 if r["name"] == "T1" else 0)
			r["con_doi"], r["da_ve"] = r["con_no"], 0.0
		return rows, {"so_hd": 0, "tien": 0.0}, set()

	with mock.patch.object(quyen_vao, "kiem_doc_o", lambda *a, **k: goi.append("quyen")), mock.patch.object(cn, "_cong_ty_doc_cn", lambda: None), \
			mock.patch.object(cn, "_hd_no_tho", lambda *a: [Doi(r) for r in TO.values()]), mock.patch.object(cn, "_hd_da_gom", lambda: {"T3"}), \
			mock.patch.object(cn, "_phieu_giu_hd", lambda ds: {"T3": "P9"}), mock.patch.object(cn, "_tien_chua_tru", lambda ct: list(KHOAN)), mock.patch.object(cn, "tinh_con_doi", tinh), \
			mock.patch.object(fr, "get_all", doc), mock.patch.object(cn, "nowdate", lambda: "2027-01-01"):
		return f(), goi, tt


@ca("v1377 cửa màn Công nợ: hai cách xem cùng một tổng, tờ đã gom vẫn nằm trong bản theo công ty và ghi mã phiếu")
def _cua():
	cu, goi, _t = _chay(lambda: cn.ds_khach_no())
	dung("cách xem cũ không có khoá mới, không đọc thêm bảng nào", "cong_ty" not in cu and goi == ["quyen"])
	kq, goi, _t = _chay(lambda: cn.ds_khach_no(xem="cong_ty"))
	la("qua cửa quyền trước", goi[0], "quyen")
	la("thẻ tổng trên đầu như cũ", (kq["tong"], kq["so_khach_tat_ca"]), (cu["tong"], cu["so_khach_tat_ca"]))
	c = kq["cong_ty"]
	la("theo công ty", [(v["mst"], v["tien"], v["tien_gom"]) for v in c["ds"]], [(A, 900.0, 300.0), ("", 500.0, 0)])
	la("tổng bằng tổng nợ kể cả phiếu", (c["tong"], c["tong_loc"]), (kq["tong_ca_phieu"], cu["tong_ca_phieu"]))
	la("phiếu đang giữ", [(d["name"], d["phieu"]) for d in c["ds"][0]["hd"]], [("T1", ""), ("T3", "P9")])
	kq, _g, _t = _chay(lambda: cn.ds_khach_no(tim="nguoi hai", xem="cong_ty", ky="tuy_chon", den="2026-12-31"))
	la("đang tìm: thẻ trên đầu giữ tổng thật", (kq["tong"], kq["cong_ty"]["tong_loc"], kq["cong_ty"]["dang_loc"]), (cu["tong"], 300.0, 1))


@ca("v1377 Excel theo công ty: trang một theo mã số thuế, trang hai từng hoá đơn, hai trang cùng tổng; bản cũ giữ nguyên một trang")
def _excel():
	ra, _g, _t = _chay(lambda: cn.xuat_no(xem="cong_ty"))
	ten, cot, bang, them = ra
	from vagabond.khung.cong_cu_ds import dung_bang
	la("trang một", dung_bang(cot, bang)[1:], [
		[A, "Công ty TNHH Mẫu A", "Người Một, Người Hai", 2, "01/12/2026", 1300, 400, 0, 900, 0],
		["", "Khách lẻ", "1 người đặt", 1, "02/12/2026", 500, 0, 0, 500, 0]])
	_ten, cot2, tung = them[0]
	b = dung_bang(cot2, tung)
	la("trang hai, tờ đầu", b[1], [A, "Công ty TNHH Mẫu A", "Người Một", "T1", "101", "01/12/2026", 1000, 400, 0, 600, "", ""])
	la("đủ tờ, cùng tổng", (len(tung), sum(x["tien"] for x in tung)), (3, sum(x["tien"] for x in bang)))
	cu, _g, _t = _chay(lambda: cn.xuat_no())
	la("bản theo người đặt", (len(cu), cu[0], [x["name"] for x in cu[2]]), (3, "Cong-no-phai-thu", ["T1", "T2"]))



CT = [
	{"ma": "PKT-2", "loai": "Journal Entry", "ngay": "2026-12-24", "tien": 600.0, "mst": "010 000 0001"},
	{"ma": "PT-1", "loai": "Payment Entry", "ngay": "2026-12-03", "tien": 250.0, "mst": A},
	{"ma": "PKT-3", "loai": "Journal Entry", "ngay": "2026-12-05", "tien": 99.0, "mst": ""},
	{"ma": "PKT-4", "loai": "Journal Entry", "ngay": "2026-12-05", "tien": 88.0, "mst": "0100000009"},
]


@ca("v1395 tiền đã trả chưa trừ: lên đúng dòng công ty theo mã số thuế, KHÔNG bớt số nợ, không rơi vào Khách lẻ")
def _chua_tru():
	ds, tong, _l = gpn.gom_theo_mst(HD)
	no = [(v["mst"], v["tien"]) for v in ds]
	la("tổng chỉ của công ty đang hiện", gpn.gan_chua_tru(ds, CT), 850.0)
	la("từng dòng", [(v["mst"], v["chua_tru"], [k["ma"] for k in v["khoan_chua_tru"]]) for v in ds], [(B, 0, []), (A, 850.0, ["PKT-2", "PT-1"]), ("", 0, [])])
	la("số nợ giữ nguyên", ([(v["mst"], v["tien"]) for v in ds], tong), (no, 6257.0))


@ca("v1395 cửa màn và Excel: có khoản chưa trừ thì thêm cột có số và trang thứ ba; không có thì vẫn hai trang")
def _chua_tru_cua():
	from vagabond.khung.cong_cu_ds import dung_bang
	KHOAN[:] = CT
	try:
		kq, _g, _t = _chay(lambda: cn.ds_khach_no(xem="cong_ty"))
		ra, _g, _t = _chay(lambda: cn.xuat_no(xem="cong_ty"))
	finally:
		KHOAN[:] = []
	c = kq["cong_ty"]
	la("màn", (c["chua_tru"], c["ds"][0]["chua_tru"], c["tong"]), (850.0, 850.0, kq["tong_ca_phieu"]))
	la("cột cuối trang một", [r[-1] for r in dung_bang(ra[1], ra[2])], ["Đã trả, chưa trừ vào hoá đơn (đ)", 850, 0])
	la("trang ba", dung_bang(*ra[3][1][1:])[1:], [[A, "Công ty TNHH Mẫu A", "24/12/2026", "PKT-2", 600], [A, "Công ty TNHH Mẫu A", "03/12/2026", "PT-1", 250]])
	la("không có khoản nào: hai trang", len(_chay(lambda: cn.xuat_no(xem="cong_ty"))[0][3]), 1)
