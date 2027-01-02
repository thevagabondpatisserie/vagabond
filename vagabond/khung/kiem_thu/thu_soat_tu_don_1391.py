# -*- coding: utf-8 -*-
"""v1401: soát đơn sót hoá đơn đi từ ĐƠN và từ TIỀN (anh Việt 02/01/2027 "soát mấy lần rồi mà vẫn sót").

Chạy phép thuần thật của soat_tu_don và màn thật. Trên site: kiem_that/thu_soat_tu_don_1391.py.
Bẫy: đơn đã giao chưa có tờ nào không hiện; có cửa sổ ngày trượt nên đơn cũ rơi mất; tờ nháp của đợt chạy thử bị đưa
vào; đơn đã huỷ bị kêu; soát hỏng mà tin im; dấu đã soát che luôn đơn đổi số tiền."""
import ast
import json
import subprocess
from pathlib import Path
from unittest.mock import patch

import frappe
from vagabond import don_chua_ghi, soat_tu_don as S, viec_ke_toan, xuat_khong_chan
from vagabond.khung.kiem_thu.nen import ca, dung, la

NAY = "2027-01-02"


def _don(ma, **kw):
	return dict(dict(name=ma, trang_thai=1, giao_luc="2026-10-05 10:00:00", creation="2026-10-01", ten_khach="Khách Giả", sdt="0900000001", phai_tra=500000, da_tra=0), **kw)


@ca("v1401 sổ đơn: qua ngày giao mà chưa có tờ nào thì hiện, đơn ba tháng trước vẫn hiện; huỷ, 0 đồng, đã có tờ, chưa tới ngày thì không")
def _so_don():
	def loai(d, co=(), tien=None):
		r = S.tu_so_don([d], set(co), tien or {}, NAY)
		return r[0]["loai"] if r else None
	for nhan, kq, mong in (("đã giao", loai(_don("A", trang_thai=3)), "giao_chua_hd"), ("đã thu ghi trên đơn", loai(_don("A", da_tra=500000)), "thu_chua_giao"),
			("đã thu chỉ thấy ở sao kê", loai(_don("A"), tien={"A": 1000}), "thu_chua_giao"), ("chưa giao chưa thu", loai(_don("A")), "qua_ngay"),
			("huỷ", loai(_don("A", trang_thai=6)), None), ("đã xoá", loai(_don("A", trang_thai=7)), None), ("0 đồng", loai(_don("A", phai_tra=0)), None),
			("đã có tờ", loai(_don("A"), co=["A"]), None), ("giao hôm nay", loai(_don("A", giao_luc=NAY + " 08:00")), None),
			("giao hôm qua", loai(_don("A", giao_luc="2027-01-01 23:59")), "qua_ngay"), ("trước mốc", loai(_don("A", giao_luc="2026-07-31")), None),
			("đúng mốc", loai(_don("A", giao_luc="2026-08-01")), "qua_ngay"), ("không có giờ giao thì theo ngày lập", loai(_don("A", giao_luc=None)), "qua_ngay")):
		la(nhan, kq, mong)
	la("không trần số đơn", len(S.tu_so_don([_don("D%d" % i) for i in range(1234)], set(), {}, NAY)), 1234)


@ca("v1401 đơn sỉ, thiết kế riêng, hợp đồng: qua ngày mà chưa có hoá đơn thì hiện; đã đóng, đã huỷ, đã gắn hoá đơn thì không")
def _dat():
	p = lambda **k: dict(dict(name="SO1", ma="BSI1", customer_name="Quán Giả", delivery_date="2026-12-01", grand_total=1000, status="To Deliver"), **k)
	for nhan, d, co, mong in (("đơn sỉ", p(), set(), 1), ("đã có hoá đơn", p(), {"BSI1"}, 0), ("đã đóng", p(status="Closed"), set(), 0), ("chưa tới ngày", p(delivery_date=NAY), set(), 0)):
		la(nhan, len(S.tu_phieu_dat([d], co, NAY)), mong)
	h = lambda **k: dict(dict(name="HD1", ten_khach="Công ty Giả", trang_thai="Đã ký", ngay_su_kien="2026-12-18", gia_tri=5), **k)
	for nhan, d, co, mong in (("hợp đồng", h(), set(), 1), ("huỷ", h(trang_thai="Huỷ"), set(), 0), ("đã gắn hoá đơn", h(), {"HD1"}, 0), ("chưa diễn ra", h(ngay_su_kien="2027-02-01"), set(), 0)):
		la(nhan, len(S.tu_hop_dong([d], co, NAY)), mong)


@ca("v1401 hoá đơn: nháp ngoài tầm danh sách cũ và tờ ghi sổ chưa có số hoá đơn điện tử thì hiện; đợt chép Fabi, chạy thử thì không")
def _hoa_don():
	def co(**k):
		r = S.tu_hoa_don([dict(dict(name="H", docstatus=0, posting_date="2026-12-30", grand_total=9, vgb_quay="TCV", custom_hddt_so=""), **k)], NAY, "2026-12-19", {"TCV", "NVHTN"})
		return r[0]["loai"] if r else None
	for nhan, k, mong in (("nháp trong 14 ngày: danh sách cũ đã có", {}, None), ("nháp quá 14 ngày", dict(posting_date="2026-11-01"), "nhap"), ("phiếu tạm tính bỏ quên", dict(vgb_tam_tinh=1), "nhap"),
			("quầy không bật tự ghi", dict(vgb_quay="SUKIEN"), "nhap"), ("đơn Sales không mã đơn", dict(vgb_quay=""), "nhap"), ("nháp tháng 8 chép Fabi", dict(posting_date="2026-08-20"), None),
			("chạy thử tháng 9", dict(vgb_quay="NVHTN", posting_date="2026-09-20"), None), ("sau chạy thử", dict(vgb_quay="NVHTN", posting_date="2026-10-01"), "nhap"),
			("đã huỷ", dict(vgb_huy=1, posting_date="2026-11-01"), None), ("hôm nay", dict(posting_date=NAY, vgb_tam_tinh=1), None), ("ghi sổ chưa có số", dict(docstatus=1), "chua_hddt"),
			("ghi sổ đã có số", dict(docstatus=1, custom_hddt_so="12"), None), ("phiếu trả", dict(docstatus=1, is_return=1), None)):
		la(nhan, co(**k), mong)


@ca("v1401 tiền về mang mã không còn chủ thì hiện; một mã còn chủ là đủ; đọc được mã đơn, mã bill, mã số đơn cũ")
def _tien():
	g = lambda ma, ngay="2026-12-01": dict(name="GD", date=ngay, deposit=96000, ma=S.ma_trong(ma))
	la("mã bill mất", [(r["loai"], r["hien"]) for r in S.tu_tien([g("CK TCVAAAAA cam on")], set(), NAY)], [("tien_mat_bill", "TCVAAAAA")])
	la("hai mã, một còn", S.tu_tien([g("TCVAAAAA TCVCCCCC")], {"TCVCCCCC"}, NAY), [])
	la("không mã", S.tu_tien([g("chuyen tien")], set(), NAY), [])
	la("tiền hôm nay chờ tới mai", S.tu_tien([g("TCVAAAAA", NAY)], set(), NAY), [])
	dung("mã số đơn cũ", S.ma_trong("S12O345T") == {"345"})


@ca("v1401 tờ máy xuất lúc hết ngày còn thiếu gì thì hiện kèm điều thiếu, kể cả tờ hôm nay; bổ sung xong hoặc tiền đã về thì tự rời danh sách")
def _thieu():
	def con(tien=None, **k):
		r = dict(dict(name="H1", posting_date=NAY, grand_total=100, outstanding_amount=100, customer="LE", vgb_thieu_khi_ghi="chua_pt,chua_ve_tien", vgb_ma_tham_chieu="TCVAAAAA"), **k)
		return [x["thieu"] for x in S.tu_thieu([r], "LE", tien or {})]
	la("thiếu cả hai", con(), [xuat_khong_chan.cau(["chua_pt", "chua_ve_tien"])])
	la("tiền đã về", con({"TCVAAAAA": 100}), [xuat_khong_chan.cau(["chua_pt"])])
	la("đã chọn cách trả và tiền đã về", con({"TCVAAAAA": 100}, vgb_pt_thanh_toan="Chuyển khoản"), [])
	la("đã thu hết", con(outstanding_amount=0), [])


@ca("v1401 dấu đã soát chỉ còn giá trị khi tình trạng và số tiền y như lúc soát; gợi ý bill chỉ nhắc, không tự bỏ đơn")
def _dau():
	r = S.tu_so_don([_don("A", trang_thai=3)], set(), {}, NAY)
	dau = lambda **k: {"don:A": dict(dict(loai="giao_chua_hd", tien=500000, ly_do="đã có bill", nguoi="x"), **k)}
	la("đã soát", [len(x) for x in S.tach_da_soat(r, dau())], [0, 1])
	la("đổi tiền thì hiện lại", [len(x) for x in S.tach_da_soat(r, dau(tien=400000))], [1, 0])
	la("đổi tình trạng thì hiện lại", [len(x) for x in S.tach_da_soat(r, dau(loai="qua_ngay"))], [1, 0])
	g = S.gan_goi_y(r, [dict(name="B1", grand_total=500000, remarks="Bill - Khách - 0900 000 001")])
	la("gợi ý, đơn vẫn nằm lại", (len(g), g[0].get("goi_y")), (1, "B1"))


@ca("v1401 máy tự xử: đơn đã giao thì lập, bill quầy nháp cũ thì ghi sổ, không thấy tiền vẫn đi; chưa giao, không giao được, đã huỷ, trùng, tạm tính, tặng chưa duyệt thì để người kèm câu vì sao")
def _viec_may():
	cay = ast.parse((Path(S.__file__).parent / "ban_hang.py").read_text(encoding="utf-8"))
	tt = next(ast.literal_eval(n.value) for n in cay.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "TT_DOANH_SO")
	la("một nghĩa Đã giao với doanh số", set(S.DA_GIAO), tt)
	don = lambda **k: dict(dict(nhom="don", loai="giao_chua_hd", ma="A", tt_don=3), **k)
	hd = lambda **k: dict(dict(nhom="hd", loai="nhap", ma="H", quay="TCV", don=""), **k)
	sales = lambda **k: hd(quay="", don="B", **k)
	for nhan, r, mong, chu in (("đã giao", don(), "lap", ""), ("chưa thấy tiền vẫn lập", don(da_thu=0), "lap", ""), ("trạng thái đã thu tiền", don(tt_don=16), "lap", ""),
			("đơn quên bấm, vận đơn Đã giao", don(tt_don=1, loai="thu_chua_giao", van_don=["Đã giao"]), "lap", ""),
			("giao hỏng rồi giao lại được", don(van_don=["Không giao được", "Đã giao"]), "lap", ""),
			("không giao được dù đơn ghi đã nhận", don(van_don=["Không giao được"]), "", "hoàn tiền"), ("chưa giao", don(tt_don=1, loai="thu_chua_giao", van_don=["Chờ giao"]), "", "Chưa có dấu Đã giao"),
			("có bill trùng", don(goi_y="B1"), "", "B1"), ("tờ cũ đã huỷ", don(to_huy="HD9"), "", "HD9"), ("nháp quầy", hd(), "ghi", ""), ("quầy không bật", hd(quay="SUKIEN"), "", "không bật"), ("tạm tính", hd(tam_tinh=1), "", "tạm tính"),
			("tặng chưa duyệt", hd(tang_cho=1), "", "tặng"), ("nháp không đơn không quầy", hd(quay=""), "", "không gắn đơn"), ("nháp Sales đã giao", sales(tt_don=3), "ghi", ""),
			("nháp Sales không giao được", sales(tt_don=3, van_don=["Không giao được"]), "", "hoàn tiền"), ("nháp Sales đơn đã huỷ", sales(tt_don=6), "", "đã huỷ"), ("nháp Sales chưa giao", sales(tt_don=1), "", "Chưa có dấu"),
			("tiền về không bill", dict(nhom="tien", loai="tien_mat_bill", ma="G"), "", ""), ("hợp đồng", dict(nhom="hop_dong", loai="hop_dong", ma="X"), "", ""), ("đã ghi sổ", hd(loai="chua_hddt"), "", "")):
		viec, cau = S.viec_may(r, {"TCV"})
		la(nhan, viec, mong)
		dung(nhan + ": câu vì sao", chu in cau and bool(cau) == bool(chu))
	tang = lambda **k: S.tu_hoa_don([dict(dict(name="H", docstatus=0, posting_date="2026-10-30", grand_total=9, vgb_quay="TCV", vgb_pt_thanh_toan="Hàng tặng"), **k)], NAY, "2026-12-19", {"TCV"})[0]["tang_cho"]
	la("đơn tặng chờ, đã duyệt", (tang(), tang(vgb_tang_duyet="Đã duyệt"), tang(vgb_pt_thanh_toan="Tiền mặt")), (1, 0, 0))


@ca("v1401 máy tự xử (Codex #1489): 45 đơn cũ không lập được không chắn đơn sau; đủ trần tờ lập được thì dừng; khoá bận thì để mai; hỏng thì trả rỗng")
def _tran():
	import types

	import vagabond

	class H(dict):
		__getattr__ = dict.get

	def chay(hong, tot, ban=False, no=False):
		thu, co = [], []
		con = [dict(khoa="don:" + m, nhom="don", loai="giao_chua_hd", ma=m, ngay="2026-10-01", tien=1, may="lap") for m in hong + tot]
		con.append(dict(khoa="hd:NHAP", nhom="hd", loai="nhap", ma="NHAP", ngay="2026-09-02", tien=7, may="ghi", hien="N"))

		def dong_bo(im_lang=False, don_san=None):
			if no:
				raise ValueError("hỏng")
			if ban:
				thu.append("bận")
				return {"bo_qua": "bận"}
			thu.extend(o["id"] for o, _n in don_san)
			co.extend(o["id"] for o, _n in don_san if o["id"] in tot)
			return {"loi": []}
		doc = lambda dt, loc, cot: [H(name="HD-" + m, grand_total=1) for m in loc[0][2] if m in co]
		with patch.object(S, "ket_qua", lambda chi=None: (con, [])), patch.object(S, "gan_viec_may", lambda c: c), patch.object(S, "_doc", doc), \
				patch.multiple(vagabond, create=True, ban_hang=types.SimpleNamespace(_dong_bo_doanh_so=dong_bo), cua_don=types.SimpleNamespace(doc=lambda m: {"id": m})), \
				patch.multiple(frappe, create=True, _dict=H, log_error=lambda *a, **k: None, get_traceback=lambda: "", db=types.SimpleNamespace(rollback=lambda: None),
					utils=types.SimpleNamespace(getdate=lambda x: x), cache=lambda: types.SimpleNamespace(delete_value=lambda k: None)):
			return S.tu_xu(40), thu
	hong = ["A%03d" % i for i in range(45)]
	ra, thu = chay(hong, ["B1"])
	la("đơn sau 45 đơn hỏng vẫn được lập, tờ nháp cũ vẫn đi", sorted(ra), ["HD-B1", "NHAP"])
	ra, thu = chay([], ["C%03d" % i for i in range(130)])
	la("đủ trần thì dừng", (len(ra), len(thu)), (41, 40))
	ra, thu = chay(["A1", "A2"], ["C%03d" % i for i in range(130)])
	la("lô hỏng một phần: bù đúng số thiếu, không lập dư", (len(ra), len(thu)), (41, 42))
	ra, thu = chay([], ["D%03d" % i for i in range(90)], ban=True)
	la("khoá bận thì hỏi một lần rồi để mai", (sorted(ra), thu), (["NHAP"], ["bận"]))
	la("hỏng", chay([], ["B1"], no=True)[0], {})


@ca("v1401 đơn cũ có mã nội bộ khác mã khách cầm: tờ mang mã nội bộ cũng tính là đã có hoá đơn")
def _ba_o_ma():
	to = {"custom_pancake_id": "90001", "custom_pancake_display_id": "WOO1", "vgb_ma_tham_chieu": "FT1"}
	with patch.object(S, "_doc", lambda dt, loc, cot: [to] if to[loc[0][0]] in loc[0][2] else []):
		for nhan, ma, mong in (("mã nội bộ", "90001", {"90001"}), ("mã khách cầm", "WOO1", {"WOO1"}), ("mã thu tiền", "FT1", {"FT1"}), ("lạ", "90002", set())):
			la(nhan, S._chu_hoa_don({ma}), mong)


@ca("v1401 tin 23:55: nối dòng đơn sót vào tin cũ, không còn việc khác thì thành tin riêng, không sót thì im; soát hỏng thì nói ra")
def _tin():
	r = S.tu_so_don([_don("A", trang_thai=3), _don("B")], set(), {}, NAY)
	sot = S.soan_tin(r, lambda n: "%d" % n)
	la("tổng", sot[0], "Ngoài danh sách trên còn 2 đơn sót hoá đơn, 1000000 đ:")
	la("im", S.soan_tin([], str), [])
	nhom = don_chua_ghi.chia([])
	t = don_chua_ghi.soan_tin_toi(nhom, {}, sot=sot)
	dung("tin riêng", t[1][0].startswith("Còn 2 đơn sót") and len(t[1]) == len(sot))
	la("không có gì", don_chua_ghi.soan_tin_toi(nhom, {}), None)

	def no(*a):
		raise RuntimeError("hỏng")
	with patch.object(S, "ket_qua", no), patch.object(frappe, "log_error", lambda *a, **k: None, create=True), patch.object(frappe, "get_traceback", lambda: "", create=True):
		dung("nói là chưa soát được", "chưa soát được" in S.dong_tin()[0])
	la("Việc cần làm một dòng", [(d["so"], d["mo"]) for d in viec_ke_toan.gom_don_sot(r)], [(2, "don_sot")])


@ca("v1401 soát chỉ đọc: tệp không có lệnh ghi nào ngoài dấu đã soát; chỉ Kế toán đánh dấu, phải có lý do")
def _chi_doc():
	nguon = Path(S.__file__).read_text(encoding="utf-8")
	truoc = nguon.split("def _ghi_dau(")[0]
	for lenh in (".insert(", ".save(", ".submit(", ".cancel(", "db.set_value(", "db.set_single_value(", "delete_doc(", "db.sql(", "db.commit("):
		dung("phần soát không có " + lenh, lenh not in truoc)

	def nem(cau, *a, **k):
		raise ValueError(cau)
	with patch.multiple(frappe, create=True, throw=nem, PermissionError=ValueError, get_roles=lambda *a: ["Sales User"]):
		try:
			S.danh_dau("don:A", "lý do đủ dài")
			dung("phải chặn", False)
		except ValueError as e:
			dung("Sales không đánh dấu", "Kế toán" in str(e))
		try:
			S._ghi_dau("don:A", "ok")
			dung("phải chặn", False)
		except ValueError as e:
			dung("lý do quá ngắn", "vì sao" in str(e))


@ca("v1415 (Codex #1510) phiếu đặt mang theo loại để màn mở đúng chỗ")
def _loai_phieu_dat():
	d = {"name": "SO-GIA", "ma": "SI-GIA", "delivery_date": "2026-12-01", "grand_total": 5, "status": "To Deliver and Bill"}
	la("loại, phiếu", [(r["kieu"], r["mo"], r["ma"]) for r in S.tu_phieu_dat([dict(d, kieu="si"), d], set(), NAY)], [("si", "SO-GIA", "SI-GIA"), ("", "SO-GIA", "SI-GIA")])


@ca("v1401 màn Đơn còn treo, phần Sót hoá đơn: link tin mở đúng phần, lọc, mở đơn, đánh dấu gửi đúng khoá; người không có quyền không thấy nút")
def _man():
	r = subprocess.run(["node", str(Path(__file__).parent / "hanh_vi" / "soat_tu_don_1391.js")], capture_output=True, text=True, timeout=120)
	la("chạy được", (r.returncode, r.stderr[-600:]), (0, ""))
	k = json.loads(r.stdout)
	la("gọi đúng cửa", k["goi"], "vagabond.soat_tu_don.danh_sach")
	la("đủ dòng, cũ nhất trước", k["dong"], ["#CU1", "#VGBTEST1", "#TCVAAAAA"])
	dung("có lý do, việc cần làm, gợi ý", all(x in k["chu"] for x in ("Đã giao, chưa có hoá đơn", "Việc A", "HDB-GIA-1", "đã 89 ngày")))
	dung("nói rõ máy tự làm gì, vì sao để lại", "Máy tự xuất hoá đơn lúc 21:35" in k["chu"] and "Vì sao để lại" in k["chu"] and "Việc B" not in k["chu"] and "Việc C" not in k["chu"])
	dung("chữ khách nhập được giữ nguyên chữ, không thành thẻ", k["the_la"] == 0)
	la("lọc lý do", k["loc"], ["#TCVAAAAA"])
	la("nguồn: chọn nhiều, loại trừ, nguồn không còn", (k["nhieu"], k["tru"], len(k["la"])), (["#CU1", "#TCVAAAAA"], ["#VGBTEST1", "#TCVAAAAA"], 3))
	la("mở đơn đặt", k["mo_don"], "VGBTEST1")
	la("v1415 dòng phiếu đặt mở đúng màn, đúng phiếu", k["dat"], ["si scrDonSiWebCt SO-GIA", "tkr scrDonDatTruocCt SO-GIA", "cht scrSoDonDatTruoc MA-GIA"])
	la("đánh dấu", k["dau"], {"khoa": "don:VGBTEST1", "ly_do": "Đã có ở bill HDB-GIA-1", "bo": 0})
	la("gỡ dấu", k["go"], {"khoa": "don:XONG", "ly_do": "", "bo": 1})
	la("không quyền", k["khong_quyen"], 0)
