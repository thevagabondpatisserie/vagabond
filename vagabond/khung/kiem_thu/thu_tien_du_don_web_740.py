"""v740 Chuyển lại tiền dư và Đối soát cho khoản OnePay trả ngay trên web.

Loan Anh 08/12/2026: đơn Pancake đặt từ web, khách trả thẻ OnePay ngay trên
web nhiều hơn tổng đơn (đổi size sau). Bảng kê OnePay mang MÃ ĐƠN WEB
(DW...-1), không mang S<shop>O<số đơn>T, nên màn Chuyển lại tiền dư báo
"chưa có trong bảng kê" và Đối soát để "Không thấy chứng từ".

Dữ liệu giả cùng dạng (không chép số thật từ site): đơn 90001, đơn web
DW-2612-00001, khách trả 1.154.000 đ, đơn còn 934.000 đ.
"""

from types import SimpleNamespace
from unittest.mock import patch

from vagabond import doi_soat_khop as K
from vagabond import doi_soat_vendor as V
from vagabond import hoan_tien as ht
from vagabond.khung.kiem_thu.nen import ca, dung, la

SI = "HDB-261206-000001"
DONG_WEB = dict(name="w1", ma_tham_chieu="DW261200001-1", tien_hang=1154000, sales_invoice="", ngay="2026-12-05",
	trang_thai_khop="Không thấy chứng từ", nguon="NG-1")


class _D(dict):
	__getattr__ = dict.get


def _d(ma, tien, ngay="2026-12-05", so_don_web=None):
	d = dict(loai="ban", ngay=ngay, ma_tham_chieu=ma, tien_hang=tien, giam_gia=0, thuc_nhan=tien)
	if so_don_web is not None:
		d["so_don_web"] = so_don_web
	return d


def _uv(name, so_don, tien, ngay="2026-12-06"):
	return dict(name=name, ngay=ngay, tien=tien, ma=[""] + ([so_don] if so_don else []), so_don=so_don, tien_to="")


@ca("v740 THUẦN mã OnePay của đơn web: DW + 9 số hoặc WO + 11 số, gạch, số lần trả; dạng khác thì rỗng")
def _():
	la("đơn đặt bánh web", K.ma_don_web_onepay("DW261200001-1"), "DW261200001")
	la("chữ thường, khoảng trắng, lần 12", K.ma_don_web_onepay(" dw261200001-12 "), "DW261200001")
	la("đơn giao của quầy", K.ma_don_web_onepay("WO26120800001-2"), "WO26120800001")
	la("dạng khác", [K.ma_don_web_onepay(x) for x in ("DW261200001", "S67355O90001T1", "DNTT000000001-1",
		"DW2612000011-1", "", None)], ["", "", "", "", "", ""])


@ca("v740 THUẦN số đơn của một dòng bảng kê: mã link Pancake trước, không có thì số đơn của đơn web máy chủ đã gắn")
def _():
	la("link Pancake", K.so_don_dong_onepay(dict(ma_tham_chieu="S67355O90002T101010")), "90002")
	la("đơn web đã gắn số", K.so_don_dong_onepay(dict(ma_tham_chieu="DW261200001-1", so_don_web="90001")), "90001")
	la("đơn web chưa có mã Pancake", K.so_don_dong_onepay(dict(ma_tham_chieu="DW261200001-1", so_don_web="")), "")
	la("chưa gắn", K.so_don_dong_onepay(dict(ma_tham_chieu="DW261200001-1")), "")


@ca("v740 Đối soát: khoản thẻ trên web của đơn 90001 nối đúng hoá đơn của 90001 (Lệch tiền vì khách trả dư), không nối theo tiền vào hoá đơn đơn khác cùng số tiền")
def _():
	uv = [_uv("HDB-A", "90001", 934000), _uv("HDB-B", "90009", 1154000, ngay="2026-12-05")]
	kq = K.khop_hoa_don("onepay", [_d("DW261200001-1", 1154000, so_don_web="90001")], uv)
	la("nối hoá đơn của đơn 90001", (kq[0]["trang_thai"], kq[0]["hoa_don"]), ("Lệch tiền", "HDB-A"))
	kq = K.khop_hoa_don("onepay", [_d("DW261200001-1", 1154000, so_don_web="90001")], [uv[1]])
	la("hoá đơn 90001 chưa có: chờ, không lấy hoá đơn 90009", (kq[0]["trang_thai"], kq[0]["hoa_don"]),
		("Không thấy chứng từ", ""))
	dung("ghi chú nói đơn nào", "#90001" in kq[0]["ghi_chu"])
	kq = K.khop_hoa_don("onepay", [_d("DW261200001-1", 1154000, so_don_web="")], [uv[1]])
	la("đơn web chưa có mã Pancake: vẫn nối theo tiền như trước", (kq[0]["trang_thai"], kq[0]["hoa_don"]),
		("Nối theo tiền", "HDB-B"))
	la("la_ung_vien cùng luật", (K.la_ung_vien("onepay", _d("DW261200001-1", 1154000, so_don_web="90001"), uv[0]),
		K.la_ung_vien("onepay", _d("DW261200001-1", 1154000, so_don_web="90001"), uv[1])), (True, False))


@ca("v740 Chuyển lại tiền dư: khoản thẻ trên web 1.154.000 của đơn 90001 tính vào tiền khách đã trả, dư 220.000; dòng đã nối hoá đơn khác thì không")
def _():
	d = dict(DONG_WEB, so_don_web="90001")
	tong, ma = ht.tien_onepay_cua_don(["90001"], [d], SI)
	la("tổng", (tong, ma), (1154000, ["DW261200001-1"]))
	la("phần dư", ht.tran_tien_du(tong, 934000)[:2], (True, 220000))
	la("đơn web của đơn khác không tính", ht.tien_onepay_cua_don(["90002"], [d], SI)[0], 0)
	la("đã nối hoá đơn khác không tính", ht.tien_onepay_cua_don(["90001"], [dict(d, sales_invoice="HDB-KHAC")], SI)[0], 0)
	la("gợi ý đơn cũ đọc được khoản đơn web", [(g["so"], g["tien"]) for g in
		ht.chon_goi_y([d], ["90001"], "90005", 934000, "2026-11-01")], [("90001", 1154000)])


def _fr(don_web, dong):
	"""Frappe giả chung cho hoan_tien và doi_soat_vendor: lọc ĐÚNG như bảng thật."""
	hoi = {"dong": [], "don_web": []}

	def get_all(dt, filters=None, fields=None, pluck=None, **k):
		if dt == "Vagabond Don Web":
			hoi["don_web"].append(filters)
			ra = []
			for r in don_web:
				ok = all((r.get(f) in v[1]) if isinstance(v, list) else r.get(f) == v for f, v in filters.items())
				if ok:
					ra.append(_D(r))
			return [r[pluck] for r in ra] if pluck else ra
		if dt == "Vagabond Doi Soat Nguon":
			return []
		hoi["dong"].append(dict(filters))
		ra = []
		for r in dong:
			f = filters
			if "sales_invoice" in f and r.get("sales_invoice") != f["sales_invoice"]:
				continue
			mtc = f.get("ma_tham_chieu")
			if mtc:
				mau = mtc[1]
				if mau.startswith("%"):
					if mau.strip("%") not in r["ma_tham_chieu"]:
						continue
				elif not r["ma_tham_chieu"].startswith(mau.rstrip("%")):
					continue
			ra.append(_D(r))
		return ra

	fr = SimpleNamespace(get_all=get_all, db=SimpleNamespace(exists=lambda *a, **k: True),
		log_error=lambda *a, **k: None, get_traceback=lambda: "")
	return fr, hoi


@ca("v740 đọc bảng kê cho hoá đơn của đơn 90001: tìm thêm theo mã đơn web DW261200001-, gắn số đơn, tính đủ 1.154.000; đơn web khác số không lẫn vào")
def _():
	don_web = [dict(name="DW-2612-00001", pancake_display_id="90001"), dict(name="DW-2612-00002", pancake_display_id="90002")]
	dong = [DONG_WEB, dict(DONG_WEB, name="w2", ma_tham_chieu="DW261200002-1", tien_hang=500000),
		dict(DONG_WEB, name="w3", ma_tham_chieu="DW2612000011-1", tien_hang=700000)]
	fr, hoi = _fr(don_web, dong)
	with patch.object(ht, "frappe", fr), patch.object(V, "frappe", fr):
		ra = ht._dong_onepay(["90001"], SI)
		tong, ma = ht.tien_onepay_cua_don(["90001"], ra, SI)
	la("đọc đúng dòng", [(r["name"], r.get("so_don_web")) for r in ra], [("w1", "90001")])
	la("tổng", (tong, ma), (1154000, ["DW261200001-1"]))
	dung("hỏi theo mã đơn web", any((f.get("ma_tham_chieu") or [None, ""])[1] == "DW261200001-%" for f in hoi["dong"]))
	dung("mọi câu đọc lấy cả mua và hoàn", all(f.get("loai") == ["in", ["ban", "hoan"]] for f in hoi["dong"]))


@ca("v740 gắn số đơn web theo lô 500: 1.200 dòng đọc đủ; đơn web không có hoặc chưa có mã Pancake thì để rỗng")
def _():
	don_web = [dict(name="DW-2612-%05d" % i, pancake_display_id=str(91000 + i)) for i in range(1, 1201)]
	don_web.append(dict(name="WO-261208-00001", pancake_display_id=""))
	dong = [dict(ma_tham_chieu="DW2612%05d-1" % i) for i in range(1, 1201)]
	dong += [dict(ma_tham_chieu="WO26120800001-1"), dict(ma_tham_chieu="DW261299999-1"), dict(ma_tham_chieu="S67355O90002T1")]
	fr, hoi = _fr(don_web, [])
	with patch.object(V, "frappe", fr):
		V.gan_so_don_web(dong)
	la("đủ 1.200 dòng", sum(1 for d in dong[:1200] if d.get("so_don_web") == str(91000 + int(d["ma_tham_chieu"][6:11]))), 1200)
	la("số lượt đọc", len(hoi["don_web"]), 3)
	la("đơn quầy, đơn web không có, link Pancake", [d.get("so_don_web") for d in dong[1200:]], ["", None, None])
	la("số đơn đọc ra", [K.so_don_dong_onepay(d) for d in dong[1200:]], ["", "", "90002"])


@ca("v740 Đối soát chạy thật lượt nối của nguồn OnePay: khoản thẻ trên web của đơn 90001 nối hoá đơn của 90001, không nối theo tiền vào hoá đơn đơn khác cùng tiền")
def _():
	dong = [_D(name="R1", loai="ban", ngay="2026-12-05", ma_tham_chieu="DW261200001-1", tien_hang=1154000, giam_gia=0,
		thuc_nhan=0, trang_thai_khop="Không thấy chứng từ", sales_invoice=None, xac_nhan_boi=None)]
	uv = [dict(name="HDB-A", ngay="2026-12-06", tien=934000, ma=["", "90001"], so_don="90001", tien_to=""),
		dict(name="HDB-B", ngay="2026-12-05", tien=1154000, ma=["", "90009"], so_don="90009", tien_to="")]
	ghi = {}
	fr, _h = _fr([dict(name="DW-2612-00001", pancake_display_id="90001")], [])
	goc = fr.get_all
	fr.get_all = lambda dt, filters=None, **k: goc(dt, filters, **k) if dt == "Vagabond Don Web" else []
	fr.utils = SimpleNamespace(add_days=lambda d, n: d)
	fr.db.set_value = lambda dt, n, v, **k: ghi.__setitem__(n, v)
	# v839: lượt nối đọc thêm hoá đơn nháp theo số đơn để ghi chú (site giả không có ô số đơn).
	fr.get_meta = lambda dt: SimpleNamespace(has_field=lambda f: False)
	with patch.object(V, "frappe", fr), patch.object(V, "_ung_vien_hd", lambda *a: [dict(u) for u in uv]):
		V._noi_hoa_don_ban(SimpleNamespace(mau="onepay_ngay", company="CT", name="N1"), dong)
	la("nối hoá đơn của đơn 90001", (ghi["R1"]["trang_thai_khop"], ghi["R1"]["sales_invoice"]), ("Lệch tiền", "HDB-A"))


@ca("Codex #677 vòng 1 (P2): chiều đối chiếu ngược bill -> báo cáo đối tác không đọc kênh OnePay, nên danh sách chờ chọn không có dòng OnePay; thêm OnePay vào thì phải gắn số đơn web cho danh sách đó (ca này đỏ để nhắc)")
def _():
	dung("KIEU_BILL không có onepay: " + ", ".join(V.KIEU_BILL), "onepay" not in V.KIEU_BILL)
