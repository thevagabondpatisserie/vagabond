"""Ca kiểm v829 (#760 M06a): lãi GrabFood theo ngày và lãi tăng thêm của quảng cáo.

Anh Việt giao 15/12/2026: máy tự đọc báo cáo Grab từ email, ghép đơn với giá vốn thực
tế ERP, tính lãi tăng thêm sau tài trợ và khi tự trả, không nhập tay. Dữ liệu trong
ca là dữ liệu giả (mã cửa hàng, mã đơn, hoá đơn đều bịa cùng dạng).
"""

import datetime
import json
import re
import unittest.mock as um
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

frappe = gia_lap()
from vagabond import grab_lai as G  # noqa: E402
from vagabond import grab_lai_thuan as T  # noqa: E402

GOC = Path(__file__).resolve().parents[3]
MC = "5-GIAMAU0000TCV"
NG = datetime.date(2027, 1, 5)


def _don(ma, si, thuc_nhan, ngay=NG, khop="Đã nối", **k):
	r = {"nguon": "N1", "merchant": MC, "diem_ban": "TCV", "ngay": ngay.isoformat(), "gio": "12:00:00", "loai": "ban",
		"ma_don": ma, "mo_ta": "GrabFood thẻ/ví", "tien_hang": thuc_nhan + 30000, "giam_gia": 10000, "phi": 40000,
		"dieu_chinh": 0, "thue": 0, "thuc_nhan": thuc_nhan, "trang_thai_khop": khop, "sales_invoice": si}
	r.update(k)
	return r


def _hd(gv, thue=8000, **k):
	h = {"docstatus": 1, "co_hang_kho": 1, "update_stock": 1, "vgb_tru_kho_ban": 1, "vgb_chua_tru_kho": 0, "vgb_tru_bu": "",
		"qua_phieu_giao": 0, "gv_hoa_don": gv, "gv_tru_bu": 0, "gv_tra_hang": 0, "thue": thue}
	h.update(k)
	return h


def _qc(tong, thue, mo_ta, ngay=NG):
	return {"nguon": "N1", "merchant": MC, "diem_ban": "TCV", "ngay": ngay.isoformat(), "gio": "12:04:00", "loai": "phi_ky",
		"ma_don": "", "mo_ta": "Quảng cáo: " + mo_ta, "tien_hang": 0, "giam_gia": 0, "phi": tong, "dieu_chinh": 0,
		"thue": thue, "thuc_nhan": -tong, "trang_thai_khop": "", "sales_invoice": ""}


NGUON = {"N1": {"merchant": MC, "ngay": NG.isoformat(), "ok": True, "ly_do": ""}}


@ca("v829 giá vốn thực tế: chỉ tính khi hoá đơn đã trừ kho đủ; trừ bù, trả hàng; thiếu căn cứ thì không đoán")
def _gv():
	la("trừ kho trên hoá đơn", T.gia_von_hoa_don(_hd(50000)), (50000, ""))
	la("trừ kho một phần rồi trừ bù đủ", T.gia_von_hoa_don(_hd(30000, update_stock=0, vgb_chua_tru_kho=1, vgb_tru_bu="Đủ", gv_tru_bu=20000)), (50000, ""))
	la("trả hàng về kho làm giảm giá vốn", T.gia_von_hoa_don(_hd(50000, gv_tra_hang=20000)), (30000, ""))
	la("hoá đơn chỉ có dịch vụ: giá vốn 0 có căn cứ", T.gia_von_hoa_don(_hd(0, co_hang_kho=0, update_stock=0)), (0, ""))
	la("hoá đơn không hàng kho nhưng có tờ trả hàng nhập kho", T.gia_von_hoa_don(_hd(0, co_hang_kho=0, update_stock=0, gv_tra_hang=5000)), (-5000, ""))
	for ten, h in (("chưa trừ kho đủ", _hd(30000, vgb_chua_tru_kho=1, vgb_tru_bu="Một phần")),
			("không trừ kho", _hd(0, update_stock=0)), ("qua phiếu giao hàng", _hd(0, qua_phieu_giao=1)),
			("đã huỷ", _hd(50000, docstatus=2)), ("không còn trong sổ", None)):
		gv, ly = T.gia_von_hoa_don(h)
		dung("%s: không có giá vốn, có lý do" % ten, gv is None and bool(ly))


@ca("v829 số một ngày: thực nhận - thuế đầu ra - giá vốn; mỗi hoá đơn một lần; điều chỉnh, kênh; quảng cáo theo ngày chạy")
def _ngay():
	dong = [_don("GF-101", "SI-1", 200000), _don("GF-102", "SI-2", 150000), _don("GD-ABC", "SI-3", 100000),
		# Đơn gộp: hai dòng cùng một hoá đơn, giá vốn tính một lần.
		_don("GF-103", "SI-4", 60000), _don("GF-104", "SI-4", 40000),
		{"nguon": "N1", "merchant": MC, "ngay": NG.isoformat(), "loai": "dieu_chinh", "ma_don": "GF-101", "dieu_chinh": -5000},
		# Phí quảng cáo của ngày 04/01 cấn trừ trên báo cáo 05/01 (phí qua ngày).
		_qc(54000, 4000, "Tự động tìm từ khoá - 2027-01-04"), _qc(108000, 8000, "Tự động tìm từ khoá - 2027-01-05")]
	hd = {"SI-1": _hd(80000), "SI-2": _hd(60000), "SI-3": _hd(30000), "SI-4": _hd(35000)}
	so = {(x["merchant"], x["ngay"]): x for x in T.tinh_ngay(dong, hd, NGUON)}
	x = so[(MC, NG)]
	la("trạng thái", (x["trang_thai"], x["ly_do"]), (T.TT_DU, []))
	la("số đơn, kênh", (x["so_don"], x["so_don_giao"], x["so_don_tai_quan"]), (5, 4, 1))
	la("thực nhận các đơn", x["thuc_nhan_don"], 550000)
	la("thuế đầu ra mỗi hoá đơn một lần", x["thue_dau_ra"], 4 * 8000)
	la("giá vốn mỗi hoá đơn một lần", x["gia_von"], 80000 + 60000 + 30000 + 35000)
	la("lãi trước quảng cáo", x["lai_truoc_qc"], 550000 - 32000 - 205000)
	la("điều chỉnh tách riêng, không trộn vào lãi đơn", x["dieu_chinh"], -5000)
	la("doanh thu trước khấu trừ = tiền hàng + giảm giá", x["doanh_thu"], 550000 + 5 * 30000 + 5 * 10000)
	la("quảng cáo ngày chạy 05/01 trước thuế", (x["qc_cp"], x["qc_cp_thue"]), (100000, 8000))
	la("quảng cáo cấn trừ trên báo cáo 05/01 gồm cả phí 04/01", x["qc_can_tru"], 162000)
	la("phí 04/01 về đúng ngày chạy", so[(MC, NG - datetime.timedelta(days=1))]["qc_cp"], 50000)
	la("ngày 04/01 chỉ có phí, chưa có báo cáo: không coi là 0 đơn", so[(MC, NG - datetime.timedelta(days=1))]["trang_thai"], T.TT_THIEU)
	la("ngày chi phí không in thì lấy ngày báo cáo", T.ngay_chi_phi("Quảng cáo: Gói tiêu chuẩn", "2027-01-05"), (NG, False))


@ca("v829 thiếu căn cứ: đơn chưa nối, nối theo tiền, giá vốn chưa đủ, báo cáo chờ duyệt thì Chưa đủ dữ liệu, có lý do, độ phủ")
def _thieu():
	dong = [_don("GF-201", "SI-1", 100000), _don("GF-202", "", 100000, khop="Chưa nối"),
		_don("GF-203", "SI-3", 100000, khop="Nối theo tiền"), _don("GF-204", "SI-4", 100000)]
	hd = {"SI-1": _hd(40000), "SI-3": _hd(40000), "SI-4": _hd(10000, vgb_chua_tru_kho=1, vgb_tru_bu="Một phần")}
	x = T.tinh_ngay(dong, hd, NGUON)[0]
	la("trạng thái", x["trang_thai"], T.TT_CHUA)
	la("độ phủ đối soát", (x["so_don_du"], x["do_phu"]), (1, 25.0))
	la("lãi chỉ gồm đơn đủ căn cứ", x["lai_truoc_qc"], 100000 - 8000 - 40000)
	dung("lý do nêu đơn", any("GF-202" in s for s in x["ly_do"]) and any("GF-204" in s for s in x["ly_do"]))
	x = T.tinh_ngay([_don("GF-1", "SI-1", 1)], {"SI-1": _hd(0)}, {"N1": dict(NGUON["N1"], ok=False, ly_do="Báo cáo tải tay đang chờ giám đốc duyệt.")})[0]
	la("báo cáo chờ duyệt", (x["trang_thai"], x["ly_do"]), (T.TT_CHUA, ["Báo cáo tải tay đang chờ giám đốc duyệt."]))
	nhieu = T.tinh_ngay([_don("GF-%d" % i, "", 1, khop="Chưa nối") for i in range(9)], {}, NGUON)[0]["ly_do"]
	la("gộp thành một ngoại lệ ngắn", (len(nhieu), nhieu[-1]), (4, "Và 6 lý do khác cùng ngày."))


@ca("v829 thiếu báo cáo giữa hai ngày có báo cáo; đầu và cuối khoảng chưa kết luận; ngày lễ đánh dấu")
def _ngay_thieu():
	co = {datetime.date(2027, 1, 1), datetime.date(2027, 1, 2), datetime.date(2027, 1, 5)}
	la("thiếu 03 và 04", T.ngay_thieu(co, datetime.date(2026, 12, 20), datetime.date(2027, 1, 10)),
		[datetime.date(2027, 1, 3), datetime.date(2027, 1, 4)])
	la("chưa có báo cáo nào", T.ngay_thieu(set(), datetime.date(2027, 1, 1), datetime.date(2027, 1, 9)), [])
	x = T.ngay_thieu_bao_cao(MC, datetime.date(2027, 1, 3), {datetime.date(2027, 1, 3)})
	la("ngày thiếu", (x["trang_thai"], x["ngay_loai"], x["so_don"] == 0 and x["trang_thai"] != T.TT_DU), (T.TT_THIEU, True, True))
	y = T.tinh_ngay([_don("GF-1", "SI-1", 1)], {"SI-1": _hd(0)}, NGUON, {NG})[0]
	la("ngày lễ", y["ngay_loai"], True)


@ca("v829 bản sửa, thư đến muộn, giá vốn tính lại: dấu nội dung đổi và có câu lịch sử; số giữ nguyên thì dấu giữ nguyên")
def _dau():
	a = {"trang_thai": T.TT_CHUA, "so_don": 3, "thuc_nhan_don": 300000, "gia_von": 100000, "lai_truoc_qc": 170000, "qc_cp": 0}
	b = dict(a, trang_thai=T.TT_DU, gia_von=120000, lai_truoc_qc=150000)
	dung("dấu đổi khi số đổi", T.dau_van_tay(a) != T.dau_van_tay(b))
	la("dấu giữ khi số giữ", T.dau_van_tay(a), T.dau_van_tay(dict(a)))
	la("câu lịch sử", T.doi_chu(a, b), "Tính lại: Chưa đủ dữ liệu thành Đủ dữ liệu; giá vốn 100.000 thành 120.000; lãi trước quảng cáo 170.000 thành 150.000.")
	nk = ""
	for i in range(35):
		nk = T.them_nhat_ky(nk, "2027-01-05 10:00:00", "lần %d" % i)
	la("lịch sử giữ 30 dòng", (len(json.loads(nk)), json.loads(nk)[0]["viec"]), (30, "lần 5"))


def _ky(so_ngay, so_don, lai_don=45000, qc=0, tt=T.TT_DU, **k):
	x = {"trang_thai": tt, "so_don": so_don, "lai_truoc_qc": so_don * lai_don, "qc_cp": qc, "ngay_loai": False}
	x.update(k)
	return x


def _mau(tang_tong, chay_qc=0, them=None):
	"""Ca nghiệm thu #760: chạy 05-07/01/2027, đối chứng cùng thứ tuần trước và tuần sau
	(29-31/12 và 12-14/01). Nền 30 đơn trong ba ngày; kỳ chạy 30 + tang_tong đơn."""
	chay = [datetime.date(2027, 1, 5) + datetime.timedelta(days=i) for i in range(3)]
	theo = {}
	for i, x in enumerate(chay):
		theo[x] = _ky(1, 10 + (tang_tong // 3) + (1 if i < tang_tong % 3 else 0), qc=chay_qc)
		theo[x - datetime.timedelta(days=7)] = _ky(1, 10)
		theo[x + datetime.timedelta(days=7)] = _ky(1, 10)
	theo.update(them or {})
	return chay, theo


@ca("v829 nghiệm thu #760: 12 đơn quy nguồn, tổng 34 so với nền 30 thì tăng 4: +180.000 sau tài trợ, -30.000 nếu tự trả; hoà vốn 5 đơn")
def _nghiem_thu():
	chay, theo = _mau(4)
	kq = T.danh_gia(chay, theo, chi_phi_goc=210000, tai_tro=210000, don_quy_nguon=12)
	la("số đơn", (kq["so_don_chay"], kq["so_don_nen"], kq["tang_don"]), (34, 30.0, 4.0))
	la("lãi tăng thêm trước quảng cáo", kq["lai_tang_truoc_qc"], 180000)
	la("sau tiền tiệm chịu (tài trợ toàn bộ, tiệm chịu 0)", kq["lai_sau_tiem_chiu"], 180000)
	la("nếu tự trả toàn bộ", kq["lai_neu_tu_tra"], -30000)
	la("hoà vốn", kq["hoa_von_don"], 5)
	la("chi phí mỗi đơn tăng thêm", kq["chi_phi_moi_don_tang"], 52500)
	la("đơn quy nguồn chỉ để hiện, không cộng vào tăng thêm", kq["don_quy_nguon"], 12)
	la("tin cậy", (kq["tin_cay"], kq["ly_do"]), ("Cao", []))
	kq = T.danh_gia(*_mau(6), chi_phi_goc=210000, tai_tro=210000)
	la("tăng 6", (kq["lai_tang_truoc_qc"], kq["lai_sau_tiem_chiu"], kq["lai_neu_tu_tra"]), (270000, 270000, 60000))
	la("hoà vốn cùng số các ngày", T.hoa_von(210000, 45000), 5)
	la("lãi mỗi đơn không dương thì không chia", (T.hoa_von(210000, 0), T.hoa_von(None, 45000)), (None, None))


@ca("v829 lãi tăng thêm: tiệm chịu một phần; chưa có số gốc; gốc lệch tài trợ + tiệm chịu; tăng không dương thì không chia")
def _bien():
	chay, theo = _mau(4, chay_qc=20000)
	kq = T.danh_gia(chay, theo, chi_phi_goc=210000, tai_tro=150000)
	la("sau tiền tiệm chịu 60.000", kq["lai_sau_tiem_chiu"], 120000)
	la("khớp gốc = tài trợ + tiệm chịu, không báo lệch", ("lech_goc" in kq, kq["tin_cay"]), (False, "Cao"))
	kq = T.danh_gia(chay, theo, chi_phi_goc=210000, tai_tro=100000)
	la("lệch gốc hiện riêng", kq["lech_goc"], 50000)
	kq = T.danh_gia(chay, theo)
	la("chưa có số gốc", (kq["lai_neu_tu_tra"], kq["hoa_von_don"]), (None, 2))
	dung("ghi lý do thiếu số gốc", any("chi phí quảng cáo gốc" in s for s in kq["ly_do"]))
	kq = T.danh_gia(*_mau(0), chi_phi_goc=210000)
	la("không tăng: không tính chi phí mỗi đơn tăng thêm", (kq["tang_don"], kq["chi_phi_moi_don_tang"]), (0.0, None))


@ca("v829 đối chứng: chỉ ngày cùng thứ đủ dữ liệu, không quảng cáo, không lễ, ngoài đợt chạy; thiếu thì Chưa đủ dữ liệu, không bịa nền")
def _doi_chung():
	chay, theo = _mau(4)
	a = chay[0]
	theo[a - datetime.timedelta(days=7)] = _ky(1, 50, qc=10000)
	theo[a + datetime.timedelta(days=7)] = _ky(1, 50, tt=T.TT_CHUA)
	theo[a - datetime.timedelta(days=14)] = _ky(1, 10)
	theo[a + datetime.timedelta(days=14)] = _ky(1, 60)
	dc = T.chon_doi_chung(chay, theo, {a + datetime.timedelta(days=14)})
	la("bỏ ngày có quảng cáo, chưa đủ, ngày lễ", dc[a], [a - datetime.timedelta(days=14)])
	kq = T.danh_gia(chay, theo, {a + datetime.timedelta(days=14)}, chi_phi_goc=210000)
	la("một ngày đối chứng thì tin cậy Vừa", kq["tin_cay"], "Vừa")
	_, theo2 = _mau(4)
	theo2[chay[1]] = _ky(1, 14, tt=T.TT_CHUA)
	kq = T.danh_gia(chay, theo2, chi_phi_goc=210000)
	la("ngày chạy chưa đủ dữ liệu", (kq["tin_cay"], "lai_tang_truoc_qc" in kq), ("Chưa đủ dữ liệu", False))
	_, theo3 = _mau(4)
	for lech in (-7, 7):
		theo3.pop(chay[2] + datetime.timedelta(days=lech))
	kq = T.danh_gia(chay, theo3)
	dung("không có đối chứng", kq["tin_cay"] == "Chưa đủ dữ liệu" and any("đối chứng" in s for s in kq["ly_do"]))
	la("đợt chạy theo ngày có quảng cáo, mới nhất trước", T.chuoi_chay({datetime.date(2027, 1, 5), datetime.date(2027, 1, 6),
		datetime.date(2027, 1, 20)}), [(datetime.date(2027, 1, 20), datetime.date(2027, 1, 20)), (datetime.date(2027, 1, 5), datetime.date(2027, 1, 6))])


@ca("v829 lượt nền: hai tiến trình không chạy chồng; chưa có doctype thì bỏ qua; số không đổi thì không ghi")
def _quet():
	with um.patch.object(frappe.db, "get_value", lambda *a, **k: None, create=True):
		la("chưa có doctype", G.quet(), {"bo_qua": "chưa có doctype"})
	with um.patch.object(frappe.db, "get_value", lambda *a, **k: "x", create=True), \
			um.patch.object(frappe.db, "sql", lambda *a, **k: [[0]], create=True):
		la("lượt khác đang chạy", G.quet(), {"bo_qua": "lượt khác đang chạy"})
	x = T.tinh_ngay([_don("GF-1", "SI-1", 100000)], {"SI-1": _hd(40000)}, NGUON)[0]
	gia_tri = {k: x[k] for k in G.COT_SO}
	gia_tri.update(kenh="GrabFood", merchant=MC, diem_ban="TCV", ngay=NG, trang_thai=x["trang_thai"], ly_do="", ngay_loai=0, nguon=json.dumps(["N1"]))
	dau = T.dau_van_tay(gia_tri)
	ghi = []
	with um.patch.object(frappe.db, "get_value", lambda *a, **k: "GLN-1", create=True), \
			um.patch.object(frappe.db, "sql", lambda *a, **k: [frappe._dict(dau=dau, nhat_ky="")], create=True), \
			um.patch.object(frappe.db, "set_value", lambda *a, **k: ghi.append(a), create=True):
		la("số không đổi", G._ghi(x, "2027-01-06 10:27:00"), "")
		la("không ghi", ghi, [])


@ca("v829 chỉ đọc và tính: mô đun không gửi tin, không gọi Grab, không tạo chứng từ")
def _khong_gui():
	for tep in ("grab_lai.py", "grab_lai_thuan.py"):
		ma = (GOC / "vagabond" / tep).read_text(encoding="utf-8").split('"""', 2)[-1]
		for cam in ("requests", "sendmail", "gui_tin", "enqueue", "submit", "Journal Entry", "Payment Entry", "telegram", "zalo"):
			dung("%s không có %s" % (tep, cam), not re.search(r"\b" + re.escape(cam) + r"\b", ma))


@ca("v829 Codex #792: dòng quảng cáo đọc thẳng từ bộ đọc Grab (mẫu NVHTN 10/11): chi phí trước thuế 45.500, thuế 3.639")
def _qc_tu_bo_doc():
	from vagabond import doi_soat_mau as M
	from vagabond.khung.kiem_thu import thu_doi_soat_grab_649 as G649
	kq = M.doc(G649._nvhtn())
	dong = [dict(r, nguon="N1", merchant=MC) for r in kq["dong"]]
	ng = datetime.date(2026, 11, 10)
	nguon = {"N1": {"merchant": MC, "ngay": ng.isoformat(), "ok": True, "ly_do": ""}}
	x = {r["ngay"]: r for r in T.tinh_ngay(dong, {}, nguon)}[ng]
	la("chi phí trước thuế, thuế, cấn trừ", (x["qc_cp"], x["qc_cp_thue"], x["qc_can_tru"]), (45500, 3639, 49139))


@ca("v829 Codex #792: ngày đã lưu mà nguồn nay bị từ chối thì thành Thiếu báo cáo, kể cả ngày đầu, cuối, ngày duy nhất")
def _mat_can_cu():
	tu, den = datetime.date(2027, 1, 1), datetime.date(2027, 1, 31)
	luu = [(MC, datetime.date(2027, 1, 3), T.TT_DU), (MC, datetime.date(2027, 1, 4), T.TT_CHUA),
		(MC, datetime.date(2027, 1, 5), T.TT_THIEU), ("KHAC", datetime.date(2027, 1, 3), T.TT_DU),
		(MC, datetime.date(2026, 12, 20), T.TT_DU)]
	la("ngày mất căn cứ trong cửa sổ, kể cả ngày đang Thiếu báo cáo", T.ngay_mat_can_cu(luu, {(MC, datetime.date(2027, 1, 4))}, tu, den),
		[(MC, datetime.date(2027, 1, 3)), (MC, datetime.date(2027, 1, 5)), ("KHAC", datetime.date(2027, 1, 3))])
	# Codex #794: báo cáo 14 mang phí quảng cáo ngày 13 (chưa có báo cáo ngày 13). Ngày 13 lưu Thiếu báo cáo
	# mà có chi phí; báo cáo 14 bị từ chối thì ngày 13 phải về 0.
	d13, d14 = datetime.date(2027, 1, 13), datetime.date(2027, 1, 14)
	n14 = {"N1": {"merchant": MC, "ngay": d14.isoformat(), "ok": True, "ly_do": ""}}
	truoc = {r["ngay"]: r for r in T.tinh_ngay([_qc(54000, 4000, "Tự động tìm từ khoá - 2027-01-13", ngay=d14)], {}, n14)}
	la("ngày 13 mang chi phí khi chưa có báo cáo", (truoc[d13]["qc_cp"], truoc[d13]["co_bao_cao"]), (50000, False))
	luu2 = [(MC, d13, T.TT_THIEU), (MC, d14, T.TT_DU)]
	la("báo cáo 14 bị từ chối: cả hai ngày ghi lại", T.ngay_mat_can_cu(luu2, set(), tu, den), [(MC, d13), (MC, d14)])
	x = T.ngay_thieu_bao_cao(MC, datetime.date(2027, 1, 3), (), T.LY_HET_HIEU_LUC)
	la("số về 0, có lý do", (x["trang_thai"], x["so_don"], x["thuc_nhan_don"], x["ly_do"]), (T.TT_THIEU, 0, 0, [T.LY_HET_HIEU_LUC]))
	ghi = []
	with um.patch.object(G, "_bay_gio", lambda: datetime.datetime(2027, 1, 20, 10, 0)), \
			um.patch.object(G, "_nguon", lambda tu, den, gh, mau=None: {}), um.patch.object(G, "_dong", lambda n: []), \
			um.patch.object(G, "_hoa_don", lambda ds: {}), um.patch.object(G, "_ngay_le", lambda: set()), \
			um.patch.object(G, "_da_luu", lambda tu, den, gh: [(MC, datetime.date(2027, 1, 18), T.TT_DU)]), \
			um.patch.object(G, "_ghi", lambda x, luc: ghi.append(x) or "doi"):
		G._quet(None)
	la("lượt tính ghi ngày mất căn cứ", [(x["merchant"], x["ngay"], x["trang_thai"], x["so_don"]) for x in ghi],
		[(MC, datetime.date(2027, 1, 18), T.TT_THIEU, 0)])


@ca("v829 doctype Vagabond Grab Lai Ngay: cột màn có trên doctype; khoá duy nhất; Sales không đọc được giá vốn")
def _doctype():
	dt = json.loads((GOC / "vagabond/vagabond/doctype/vagabond_grab_lai_ngay/vagabond_grab_lai_ngay.json").read_text(encoding="utf-8"))
	o = {f["fieldname"]: f for f in dt["fields"]}
	la("cột màn có trên doctype", [c for c in G.COT_MAN if c not in o and c != "name"], [])
	la("khoá duy nhất", o["khoa"].get("unique"), 1)
	vai = sorted(p["role"] for p in dt["permissions"] if p.get("read"))
	la("vai đọc thẳng doctype đều là vai xem màn", [v for v in vai if v not in G.XEM], [])
	dung("Sales không có", "Sales User" not in vai and "Sales User" not in G.XEM)


@ca("v829 màn Lãi GrabFood theo luật 17: lý do dài thu về một dòng đếm số, bấm mới mở (node hanh_vi/grab_ly_do_829.js)")
def _ly_do_gon():
	import subprocess
	r = subprocess.run(["node", str(GOC / "vagabond/khung/kiem_thu/hanh_vi/grab_ly_do_829.js")], capture_output=True, text=True, timeout=120)
	dung("node chạy được: " + (r.stdout[-1500:] + r.stderr[-800:]), r.returncode == 0)
	dung("đủ 5 ca", "5 dat, 0 hong" in r.stdout)
	la("lý do Thiếu báo cáo vẫn hiện thẳng (vừa hai dòng)", len(T.LY_THIEU) <= 84, True)


@ca("v829 Codex #794: chip 7/30/45 ngày lấy đúng số ngày (gồm hôm nay), tổng tiền khớp nhãn")
def _khoang_dung_so_ngay():
	nay = datetime.datetime(2027, 1, 20, 9, 0)
	theo = {}
	for i in range(70):
		x = nay.date() - datetime.timedelta(days=i)
		theo[x] = {"ngay": x, "trang_thai": T.TT_DU, "so_don": 1, "thuc_nhan_don": 100, "gia_von": 40, "lai_truoc_qc": 60, "qc_cp": 0}
	for k in (7, 30, 45):
		with um.patch.object(G, "_bay_gio", lambda: nay), um.patch.object(G, "_ngay_le", lambda: set()), \
				um.patch.object(G, "_theo_ngay", lambda mc, tu, den, chi: {a: dict(b) for a, b in theo.items() if tu <= a <= den}):
			kq = G._lai_grab(MC, k, chi={})
		la("%d ngày: số dòng" % k, len(kq["dong"]), k)
		la("%d ngày: ngày đầu" % k, kq["dong"][-1]["ngay"], (nay.date() - datetime.timedelta(days=k - 1)).isoformat())
		la("%d ngày: tổng đơn" % k, kq["tong"]["so_don"], k)
