from vagabond.danh_ba_o import bo_cuc
# -*- coding: utf-8 -*-
"""Kiểm thử nút Lên đơn tặng và các sửa màn Tặng quà khách VIP (v709, #644).

Mọi tên, số điện thoại, địa chỉ ở đây là dữ liệu GIẢ cùng dạng.

Bốn cái bẫy được chốt:
  1. Lên đơn khi phiếu chưa đủ: thiếu ngày giờ, địa chỉ hay khách chưa xác
     nhận mà vẫn ra đơn thì bếp làm bánh cho một cuộc giao không ai hẹn.
  2. Hai đơn cho một phiếu: mất phản hồi của Pancake rồi bấm lại.
  3. Hai chứng từ cho một món quà: vừa đơn Pancake vừa hoá đơn lập tay.
  4. Thêm bước "Khách đã xác nhận" mà chỗ đếm, giao việc vẫn so chuỗi cũ,
     làm phiếu đã xác nhận rơi ngược về "chưa liên hệ".
"""

import json
import os

from vagabond.khung.kiem_thu.nen import ca, gia_lap, la

GOI = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", ".."))
BEP = os.path.join(GOI, "public", "js", "bep")


def _doc(*duong):
	with open(os.path.join(*duong), encoding="utf-8") as f:
		return f.read()


def _phieu(**doi):
	p = {
		"name": "TQV-2026-00001", "dot": "GIANGSINH-2026", "huy": 0,
		"ten_khach": "Anh Giả Định", "tt_tang": "Chua tang", "tt_lien_he": "Khach xac nhan",
		"ngay_giao": "2026-12-16", "khung_gio": "13h - 15h", "nhan_tai_quay": 0,
		"dia_chi": "12 Đường Số Giả, Phường Mẫu, Quận 1", "sdt_nhan": "0900000001",
		"sdt_khach": "", "nguoi_nghe_may": "Trợ lý giả", "ghi_chu_van_chuyen": "Gửi lễ tân",
		"don_pancake": "", "don_trang_thai": "", "hoa_don": "",
		"mon": [{"mon": "BASS-GIA-01", "so_luong": 1}],
	}
	p.update(doi)
	return p


@ca("v709 #644: phiếu đủ điều kiện thì không thiếu gì; thiếu một thứ thì báo đúng thứ đó")
def _thieu():
	gia_lap()
	from vagabond import tang_qua_don as d

	hn = "2026-12-02"
	la("đủ thì rỗng", d.thieu_de_len_don(_phieu(), "Dang chay", hn), [])
	# v714 (anh Việt 04/12/2026): đợt Nháp cũ lên đơn được, chỉ Đã đóng chặn; bỏ bước khách xác nhận.
	la("đợt Nháp cũ vẫn lên đơn được", d.thieu_de_len_don(_phieu(), "Nhap", hn), [])
	la("đợt Đã đóng chặn", d.thieu_de_len_don(_phieu(), "Da dong", hn), ["Đợt đã đóng nên không lên đơn được nữa."])
	la("khách chưa bấm xác nhận vẫn lên đơn được", d.thieu_de_len_don(_phieu(tt_lien_he="Chua lien he"), "Dang chay", hn), [])
	la("thiếu ngày giao", d.thieu_de_len_don(_phieu(ngay_giao=""), "Dang chay", hn), ["Chưa có Ngày giao."])
	la("ngày giao đã qua", d.thieu_de_len_don(_phieu(ngay_giao="2026-12-01"), "Dang chay", hn), ["Ngày giao đã qua. Chọn lại Ngày giao."])
	la("giao đúng hôm nay vẫn được", d.thieu_de_len_don(_phieu(ngay_giao=hn), "Dang chay", hn), [])
	la("khung giờ lạ không nhận", len(d.thieu_de_len_don(_phieu(khung_gio="trước 16g"), "Dang chay", hn)), 1)
	la("địa chỉ quá ngắn", len(d.thieu_de_len_don(_phieu(dia_chi="Q7"), "Dang chay", hn)), 1)
	la("nhận tại quầy thì không cần địa chỉ", d.thieu_de_len_don(_phieu(dia_chi="", nhan_tai_quay=1), "Dang chay", hn), [])
	la("không số nào để gọi", len(d.thieu_de_len_don(_phieu(sdt_nhan=""), "Dang chay", hn)), 1)
	la("chỉ có số khách vẫn gọi được", d.thieu_de_len_don(_phieu(sdt_nhan="", sdt_khach="0900000002"), "Dang chay", hn), [])
	la("món số lượng 0 coi như chưa có món", len(d.thieu_de_len_don(_phieu(mon=[{"mon": "A", "so_luong": 0}]), "Dang chay", hn)), 1)
	la("phiếu trống trong đợt đã đóng báo đủ sáu việc", len(d.thieu_de_len_don({}, "Da dong", hn)), 6)


@ca("v709 #644: phiếu đã huỷ, đã lên đơn, đã có hoá đơn tay hay đã tặng thì dừng ngay, một câu")
def _chan_cung():
	gia_lap()
	from vagabond import tang_qua_don as d

	hn = "2026-12-02"
	la("huỷ", d.thieu_de_len_don(_phieu(huy=1), "Dang chay", hn), ["Phiếu đã huỷ nên không lên đơn được."])
	r = d.thieu_de_len_don(_phieu(don_pancake="90001"), "Dang chay", hn)
	la("đã lên đơn: một câu, có mã đơn", (len(r), "90001" in r[0]), (1, True))
	r = d.thieu_de_len_don(_phieu(hoa_don="HDB-GIA-0001"), "Dang chay", hn)
	la("đã có hoá đơn quà lập tay: không lên đơn", (len(r), "HDB-GIA-0001" in r[0]), (1, True))
	la("đã tặng", len(d.thieu_de_len_don(_phieu(tt_tang="Da tang"), "Dang chay", hn)), 1)


@ca("v709 #644: thân đơn Pancake mang dấu phiếu, đúng người nhận, không phí giao, gộp món trùng")
def _than_don():
	gia_lap()
	from vagabond import tang_qua_don as d

	p = _phieu()
	b = d.than_don(p, [{"variation_id": "uuid-gia-1", "quantity": 2}], "12345", "Giáng sinh 2026",
		loi_chuc="Chúc mừng Giáng sinh", nguon="77", moc_pancake="2026-12-16T06:00:00")
	la("tên và số người nhận", (b["bill_full_name"], b["bill_phone_number"], b["shipping_address"]["phone_number"]),
		("Anh Giả Định", "0900000001", "0900000001"))
	la("địa chỉ gửi cả hai ô", (b["shipping_address"]["address"], b["shipping_address"]["full_address"]),
		(p["dia_chi"], p["dia_chi"]))
	la("dấu phiếu nằm trong ghi chú", d.dau_phieu("TQV-2026-00001") in b["note"], True)
	la("ghi chú có khung giờ và người nghe máy", "13h - 15h" in b["note"] and "Trợ lý giả" in b["note"], True)
	la("lời chúc vào ghi chú in", b["note_print"], "Chúc mừng Giáng sinh")
	la("không thu phí giao", (b["shipping_fee"], b["partner_fee"]), (0, 0))
	la("mốc giao giữ nguyên chuỗi đã đổi", b["estimate_delivery_date"], "2026-12-16T06:00:00")
	la("nguồn đơn là số", b["account"], 77)
	la("món", b["items"], [{"variation_id": "uuid-gia-1", "quantity": 2}])
	q = d.than_don(_phieu(nhan_tai_quay=1), [], "12345", "x")
	la("nhận tại quầy: cờ bật, không địa chỉ", (q["received_at_shop"], q["shipping_address"]["address"]), (True, ""))
	la("thiếu mốc thì không gửi ô ngày", "estimate_delivery_date" in q, False)
	la("mốc giao giờ Việt Nam", d.moc_giao(p), "2026-12-16T13:00")
	la("gộp món trùng mã, bỏ dòng rác", d.gop_mon([{"mon": "A", "so_luong": 1}, {"mon": "B", "so_luong": 2},
		{"mon": "A", "so_luong": 3}, {"mon": "", "so_luong": 1}, {"mon": "C", "so_luong": "x"}]), [("A", 4), ("B", 2)])


@ca("v709 #644: tìm lại đơn theo dấu phiếu, không nhận nhầm phiếu khác và không nhận đơn đã huỷ")
def _tim_don():
	gia_lap()
	from vagabond import tang_qua_don as d

	ds = [
		{"id": 1, "display_id": "90010", "status": 0, "note": "ĐƠN TẶNG " + d.dau_phieu("TQV-2026-000010")},
		{"id": 2, "display_id": "90002", "status": 6, "note": "x " + d.dau_phieu("TQV-2026-00001")},
		{"id": 3, "display_id": "90003", "status": 0, "note": "x " + d.dau_phieu("TQV-2026-00001") + " y"},
		"rác", {"id": 4, "note": None},
	]
	la("đúng phiếu, bỏ đơn huỷ", d.tim_don_cua_phieu(ds, "TQV-2026-00001"), ("3", "90003"))
	la("mã phiếu là tiền tố của mã khác không bị nhận nhầm", d.tim_don_cua_phieu(ds[:1], "TQV-2026-00001"), (None, None))
	la("không có đơn nào", d.tim_don_cua_phieu([], "TQV-2026-00001"), (None, None))
	la("chỉ có đơn huỷ thì coi như chưa có", d.tim_don_cua_phieu(ds[1:2], "TQV-2026-00001"), (None, None))


@ca("v709 #644: đơn huỷ thì phiếu trở về chờ lên đơn; ghi sổ không được đoán là đã tặng")
def _buoc_sau():
	gia_lap()
	from vagabond import tang_qua_don as d

	la("đánh dấu huỷ", d.buoc_sau_don({"vgb_huy": 1, "docstatus": 0}), "huy")
	la("chứng từ huỷ", d.buoc_sau_don({"docstatus": 2}), "huy")
	la("đã ghi sổ không đổi gì", d.buoc_sau_don({"docstatus": 1}), "")
	la("chưa có hoá đơn", d.buoc_sau_don(None), "")


@ca("v709 #644 (sổ mẫu lỗi 4, 12): phiếu đã lên đơn thì khoá ngày, giờ, địa chỉ, món ở MỌI đường ghi; gỡ đơn thì mở lại")
def _khoa_sau_don():
	gia_lap()
	from vagabond import tang_qua_don as d

	cu = _phieu(don_pancake="90003")
	la("không đổi gì thì không chặn", d.doi_sau_len_don(cu, _phieu(don_pancake="90003")), [])
	la("đổi ghi chú, trạng thái vẫn được", d.doi_sau_len_don(cu, _phieu(don_pancake="90003", tt_tang="Da tang", ghi_chu_van_chuyen="x")), [])
	la("đổi ngày và khung giờ", d.doi_sau_len_don(cu, _phieu(don_pancake="90003", ngay_giao="2026-12-17", khung_gio="9h - 11h")), ["Ngày giao", "Khung giờ"])
	la("đổi địa chỉ, cách nhận", d.doi_sau_len_don(cu, _phieu(don_pancake="90003", dia_chi="34 Đường Giả Khác, Quận 3", nhan_tai_quay=1)), ["Cách nhận", "Địa chỉ"])
	la("đổi số lượng món", d.doi_sau_len_don(cu, _phieu(don_pancake="90003", mon=[{"mon": "BASS-GIA-01", "so_luong": 2}])), ["Món quà"])
	la("tách một món thành hai dòng cùng tổng thì không tính là đổi", d.doi_sau_len_don(
		_phieu(don_pancake="90003", mon=[{"mon": "A", "so_luong": 2}]),
		_phieu(don_pancake="90003", mon=[{"mon": "A", "so_luong": 1}, {"mon": "A", "so_luong": 1}])), [])
	la("ngày dạng date và dạng chuỗi coi là một", d.doi_sau_len_don(cu, _phieu(don_pancake="90003", ngay_giao="2026-12-16 00:00:00")), [])
	la("phiếu chưa lên đơn không khoá", d.doi_sau_len_don(_phieu(), _phieu(ngay_giao="2026-12-20")), [])
	la("lần lưu gắn đơn không bị chính nó chặn", d.doi_sau_len_don(_phieu(), _phieu(don_pancake="90003", ngay_giao="2026-12-20")), [])
	la("đơn huỷ, phiếu được gỡ đơn thì sửa lại được", d.doi_sau_len_don(cu, _phieu(don_pancake="", ngay_giao="2026-12-20")), [])
	py = _doc(GOI, "tang_qua.py")
	hook = py[py.index("def truoc_khi_luu(doc"):py.index("def _kiem_mau(")]
	la("khoá nằm trong hook validate của phiếu", "tang_qua_don.chan_sua_sau_don(doc)" in hook, True)
	la("gửi chưa tới một phút thì chưa tìm lại", (d.con_phai_cho(5), d.con_phai_cho(59.9), d.con_phai_cho(60), d.con_phai_cho(None)), (True, True, False, False))
	ham = _doc(GOI, "tang_qua_don.py")
	ham = ham[ham.index("def len_don("):]
	la("len_don hỏi con_phai_cho trước khi tìm trên Pancake", ham.index("con_phai_cho(da_qua)") < ham.index("_tim_tren_pancake(c, k, doc)"), True)


@ca("v709 #644 (sổ mẫu lỗi 1, 4): len_don khoá phiếu trước khi soi, đóng dấu Đang gửi và commit trước khi gọi Pancake")
def _thu_tu_len_don():
	py = _doc(GOI, "tang_qua_don.py")
	ham = py[py.index("def len_don("):py.index("def cap_nhat_tu_don(")]
	khoa = ham.index("for update")
	tim = ham.index("_tim_tren_pancake(c, k, doc)")
	soi = ham.index("thieu = thieu_cua(doc)")
	dau = ham.index("doc.don_trang_thai = TT_DON_DANG_GUI")
	gui = ham.index("don_hang._gui_pancake(")
	la("khoá, tìm lại, soi, đóng dấu, gửi theo đúng thứ tự", khoa < tim < soi < dau < gui, True)
	la("commit giữa đóng dấu và gửi", "frappe.db.commit()" in ham[dau:gui], True)
	la("mất phản hồi thì KHÔNG xoá dấu Đang gửi", ham[ham.index("# cho_doi_soat"):].count("don_trang_thai"), 0)
	la("cửa đổi dữ liệu chỉ nhận POST", py.count('@frappe.whitelist(methods=["POST"])'), 3)


@ca("v709 #644: phiếu đã lên đơn thì hoá đơn quà lập tay bị chặn (không hai chứng từ cho một món quà)")
def _chan_cheo():
	gia_lap()
	from vagabond import qua_tang_hoa_don as q

	nen = {"name": "TQV-2026-00001", "dot": "GIANGSINH-2026", "dot_trang_thai": "Dang chay",
		"khach": "KH-GIA-01", "tt_tang": "Chua tang", "huy": 0, "hoa_don": ""}
	la("phiếu thường vẫn xuất được", q.loi_phieu(dict(nen), "KH-GIA-01"), [])
	r = q.loi_phieu(dict(nen, don_pancake="90003", don_trang_thai="Da len"), "KH-GIA-01")
	la("đã lên đơn: chặn, câu có mã đơn", (len(r), "90003" in r[0]), (1, True))
	la("đang gửi dở cũng chặn", len(q.loi_phieu(dict(nen, don_trang_thai="Dang gui"), "KH-GIA-01")), 1)
	la("_nap_phieu đọc hai ô đơn", '"don_pancake", "don_trang_thai"' in _doc(GOI, "qua_tang_hoa_don.py"), True)


@ca("v709 #644 (sổ mẫu lỗi 3): Khách đã xác nhận tính là đã liên hệ ở MỌI chỗ đếm, lọc, giao việc")
def _da_lien_he():
	gia_lap()
	from vagabond import tang_qua as t

	la("ba nấc", [t.da_lien_he(x) for x in t.TT_LIEN_HE], [False, True, True])
	la("rỗng là chưa", t.da_lien_he(None), False)
	la("mọi mã liên hệ có chữ", sorted(t.TEN_TT_LIEN_HE), sorted(t.TT_LIEN_HE))
	la("mọi mã tặng có chữ", sorted(t.TEN_TT_TANG), sorted(t.TT_TANG))
	la("mọi dịp có chữ", sorted(t.TEN_DIP), sorted(t.DIP))
	py = _doc(GOI, "tang_qua.py")
	la("tang_qua.py không còn chỗ tự so chuỗi Da lien he", py.count('== "Da lien he"') + py.count('!= "Da lien he"'), 0)
	# v839: luật gom việc tặng quà chuyển sang phép thuần viec_tang_qua_thuan.py.
	for tep in ("giao_viec.py", "viec_tang_qua_thuan.py"):
		la(tep + " nhận cả Khach xac nhan", '"Da lien he", "Khach xac nhan"' in _doc(GOI, tep), True)
	dt = json.loads(_doc(GOI, "vagabond", "doctype", "vagabond_tang_qua_vip", "vagabond_tang_qua_vip.json"))
	o = {x["fieldname"]: x for x in dt["fields"]}
	la("ô Select trên doctype khớp danh mục", tuple(o["tt_lien_he"]["options"].split("\n")), t.TT_LIEN_HE)
	la("field_order khớp fields", dt["field_order"], [x["fieldname"] for x in dt["fields"]])
	la("mốc modified đã đẩy", dt["modified"] > "2026-12-01", True)
	la("các ô đơn không chép sang mùa sau", [x for x in ("ngay_giao", "khung_gio", "don_pancake", "don_pancake_id",
		"don_trang_thai", "don_luc", "don_boi") if x not in t.O_KHONG_CHEP or x in t.O_CHEP], [])
	la("màn được ghi ba ô mới, không được ghi ô đơn", (
		[x for x in ("ngay_giao", "khung_gio", "nhan_tai_quay") if x not in t.TRUONG_MAN_GHI],
		[x for x in t.TRUONG_MAN_GHI if x in ("don_pancake", "don_pancake_id", "don_trang_thai", "don_luc", "don_boi", "hoa_don")]), ([], []))


@ca("v709 #644 (sổ mẫu lỗi 6): chip ngày giao đúng ở hôm nay, mép 7 ngày, cuối tháng và cuối năm")
def _ngay_giao():
	gia_lap()
	from vagabond import tang_qua as t

	k = t.khop_ngay_giao
	la("mọi ngày", (k("", "", "2026-12-02"), k("2026-12-20", "", "2026-12-02")), (True, True))
	la("chưa có ngày", (k("", "chua_co", "2026-12-02"), k("2026-12-03", "chua_co", "2026-12-02")), (True, False))
	la("hôm nay", (k("2026-12-02", "hom_nay", "2026-12-02"), k("2026-12-03", "hom_nay", "2026-12-02")), (True, False))
	la("7 ngày: ngày thứ 7 còn, thứ 8 hết, hôm qua không", (k("2026-12-09", "7_ngay", "2026-12-02"),
		k("2026-12-10", "7_ngay", "2026-12-02"), k("2026-12-01", "7_ngay", "2026-12-02")), (True, False, False))
	la("qua cuối năm", k("2027-01-02", "7_ngay", "2026-12-28"), True)
	la("qua 28/02 năm không nhuận", (k("2027-03-03", "7_ngay", "2027-02-24"), k("2027-03-04", "7_ngay", "2027-02-24")), (True, False))
	la("ngày hỏng không làm nổ", k("khong-phai-ngay", "7_ngay", "2026-12-02"), False)
	la("phiếu chưa có ngày không lọt chip hôm nay", k("", "hom_nay", "2026-12-02"), False)


@ca("v709 #644 (sổ mẫu lỗi 3, 14): ngân sách đợt đếm ở MỘT hàm; phiếu huỷ không tính, món chưa có giá được nói ra")
def _tong_dot():
	gia_lap()
	from vagabond import tang_qua as t

	phieu = [{"name": "A", "huy": 0, "don_pancake": "90001"}, {"name": "B", "huy": 0, "don_pancake": ""},
		{"name": "C", "huy": 1, "don_pancake": "90009"}]
	mon = {"A": [{"mon": "M1", "so_luong": 2}], "B": [{"mon": "M1", "so_luong": 1}, {"mon": "M2", "so_luong": 3}],
		"C": [{"mon": "M1", "so_luong": 50}]}
	r = t.tong_dot(phieu, mon, {"M1": 780000})
	la("số bánh bỏ phiếu huỷ", r["so_banh"], 6)
	la("giá trị chỉ tính món có giá", r["gia_tri"], 3 * 780000)
	la("món chưa có giá được đếm", r["thieu_gia"], 1)
	la("đã lên đơn", (r["da_len_don"], r["banh_da_len"], r["gia_tri_da_len"]), (1, 2, 2 * 780000))
	la("theo món", r["theo_mon"], {"M1": 3, "M2": 3})
	la("đợt rỗng", t.tong_dot([], {}, {})["so_banh"], 0)
	py = _doc(GOI, "tang_qua.py")
	la("ds_dot và danh_sach cùng gọi tong_dot", py.count("tong_dot("), 3)
	la("giá 0 trên danh mục coi là chưa có giá, không âm thầm tính 0", 'flt(x.get("standard_rate")) > 0' in py, True)


@ca("v709 #644: mã mẫu lời chúc sinh từ dịp và tên, không dấu; tên trống vẫn ra mã")
def _ma_mau():
	gia_lap()
	from vagabond import tang_qua as t

	la("có dấu và chữ đ", t.ma_mau_moi("Giáng sinh - khách thân Đà Lạt", "Giang sinh"), "LC-GIANGSINH-GIANG-SINH-KHACH-THAN-DA-LAT")
	la("dịp lạ", t.ma_mau_moi("Mẫu 1", "Khong co"), "LC-KHAC-MAU-1")
	la("tên rỗng", t.ma_mau_moi("", "Tet"), "LC-TET-MAU")
	la("tên rất dài bị cắt", len(t.ma_mau_moi("a" * 200, "Tet")) <= 50, True)


@ca("v709 #644: màn Tặng quà khách VIP theo góp ý anh Việt 02/12/2026 (bấm cả thẻ, chữ có dấu, Người phụ trách, thêm mẫu)")
def _man_hinh():
	js = _doc(BEP, "34-crm-tang-qua.js")
	dong = js[js.index("function tqDong(x) {"):js.index("async function tqBamTrangThai(")]
	la("cả thẻ mang data-ma, bấm đâu cũng mở phiếu", 'class="tqr\' + (khongSo ? \' loi\' : \'\') + \'" data-ma="' in dong, True)
	la("thẻ có ảnh món", "anhMon(x.anh_mon)" in dong, True)
	la("hiện tên người, email chỉ là dự phòng", "x.ten_khach_cua || x.khach_cua" in dong, True)
	la("chip trên thẻ lấy chữ từ máy chủ", "h(x.ten_tt_lien_he || '')" in dong and "h(x.ten_tt_tang || '')" in dong, True)
	la("viền đỏ chỉ khi không có số nào để gọi", "var khongSo = !x.co_so_goi;" in dong, True)
	la("đổi tiêu đề khối thành Người phụ trách", ("2. NGƯỜI PHỤ TRÁCH" in js, "2. AI LO" in js), (True, False))
	la("ô trạng thái trong phiếu hiện chữ có dấu", "(dm.ten_tt_tang || {})[p.tt_tang] || p.tt_tang" in js
		and "(dm.ten_tt_lien_he || {})[p.tt_lien_he] || p.tt_lien_he" in js, True)
	la("ô chọn mẫu có dòng Thêm mẫu lời chúc", "label: 'Thêm mẫu lời chúc'" in js and "vagabond.tang_qua.luu_mau" in js, True)
	la("dịp trong ô chọn mẫu có dấu", "(dm.ten_dip || {})[x.dip]" in js, True)
	la("ba bộ lọc: trạng thái, nhóm khách và Của tôi, ngày giao, gom trong hàng chip gọn (v952)",
		"locGon([{ ten: 'Trạng thái', tap: tq.loc === 'tat_ca' ? '' : tq.loc || '', html: chip }, { ten: 'Nhóm khách', tap: tq.nhom || '', html: chipNhom }, { ten: 'Ngày giao', ngay: 1, html: chipNgay }]) + '</div>' + tomTat + otim" in js, True)
	la("nút Lên đơn tặng lưu phiếu trước rồi mới gọi máy chủ", js.index("await tqLuu(p, 0, 1)") < js.index("api('vagabond.tang_qua_don.len_don'"), True)
	la("không ô select, không ô gõ giờ giao tự do", ("<select" in js, "tqGioGiao" in js), (False, False))
	chip = js[js.index("var TQ_CHIP = ["):js.index("function tqCauNganSach(")]
	import re
	la("nhãn chip tối đa 16 ký tự", [x for x in re.findall(r"'([^']*[^\x00-\x7f][^']*)'", chip) if len(x) > 16], [])


@ca("v709 #644: ô Tặng quà khách VIP nằm ở phân hệ Bán hàng, không còn ở Khách hàng & Marketing (anh Việt 02/12/2026)")
def _phan_he():
	js = _doc(BEP, "02-trang-chu.js")
	bh = next(n for n in bo_cuc() if n['k']=='BH')
	khg = next(n for n in bo_cuc() if n['k']=='KHG')
	la('TQV ở keys và đúng một nhóm', int('TQV' in bh['keys']) + sum('TQV' in n['keys'] for n in bh['nhom']), 2)
	la('Khách hàng không còn TQV', 'TQV' in khg['keys'], False)
	la("trang chủ chỉ còn MỘT ô Tặng quà khách VIP", js.count("card('🎁', 'Tặng quà khách VIP'"), 1)
	the = js.index("card('🎁', 'Tặng quà khách VIP'")
	la("ô đứng trong khối Bán hàng của trang chủ", js.index('<div class="sec">Bán hàng</div>') < the
		< js.index("card('🔐', 'Mã OTP quản lý'"), True)


@ca("v710 Codex #645 P1 (sổ mẫu lỗi 4): lần lên đơn trước chưa rõ kết quả thì khoá số điện thoại gọi khi giao và các ô của đơn, để lần bấm sau tìm đúng đơn cũ, không gửi đơn thứ hai")
def _khoa_khi_dang_gui():
	gia_lap()
	from vagabond import tang_qua_don as d

	cu = _phieu(don_trang_thai="Dang gui")
	la("không đổi gì thì không chặn", d.doi_khi_dang_gui(cu, _phieu(don_trang_thai="Dang gui")), [])
	la("đổi số người nhận thay", d.doi_khi_dang_gui(cu, _phieu(don_trang_thai="Dang gui", sdt_nhan="0900000009")), ["Số điện thoại gọi khi giao"])
	la("xoá số người nhận, số gọi rơi về số khách: cũng là đổi",
		d.doi_khi_dang_gui(_phieu(don_trang_thai="Dang gui", sdt_khach="0900000002"), _phieu(don_trang_thai="Dang gui", sdt_nhan="", sdt_khach="0900000002")),
		["Số điện thoại gọi khi giao"])
	la("đổi số khách khi đã có số người nhận: số gọi không đổi nên không chặn",
		d.doi_khi_dang_gui(cu, _phieu(don_trang_thai="Dang gui", sdt_khach="0900000002")), [])
	la("đổi địa chỉ và ngày cũng chặn", d.doi_khi_dang_gui(cu, _phieu(don_trang_thai="Dang gui", dia_chi="34 Đường Giả Khác, Quận 3", ngay_giao="2026-12-17")), ["Ngày giao", "Địa chỉ"])
	la("ghi chú, người nghe máy vẫn sửa được", d.doi_khi_dang_gui(cu, _phieu(don_trang_thai="Dang gui", nguoi_nghe_may="Lễ tân giả")), [])
	la("hệ thống gắn đơn (rời Đang gửi) không bị chính nó chặn", d.doi_khi_dang_gui(cu, _phieu(don_trang_thai="Da len", don_pancake="90003")), [])
	la("Pancake từ chối, hệ thống gỡ dấu: lần lưu đó không chặn, sau đó sửa số được",
		[d.doi_khi_dang_gui(cu, _phieu(don_trang_thai="", sdt_nhan="0900000009")), d.doi_khi_dang_gui(_phieu(), _phieu(sdt_nhan="0900000009"))], [[], []])
	la("phiếu đã có mã đơn thuộc luật khoá sau lên đơn, không thuộc luật này",
		d.doi_khi_dang_gui(_phieu(don_trang_thai="Dang gui", don_pancake="90003"), _phieu(don_trang_thai="Dang gui", don_pancake="90003", sdt_nhan="0900000009")), [])
	py = _doc(GOI, "tang_qua_don.py")
	hook = py[py.index("def chan_sua_sau_don("):py.index("def _hoa_don_nhap(")]
	la("hook validate của phiếu gọi luật này trước luật khoá sau lên đơn",
		0 < hook.index("doi_khi_dang_gui(_phieu_dict(cu), _phieu_dict(doc))") < hook.index("doi_sau_len_don(_phieu_dict(cu), _phieu_dict(doc))"), True)
	la("ô so có đủ hai số điện thoại và trạng thái lên đơn", all('"%s"' % o in py[py.index("def _phieu_dict("):py.index("def _dot(")] for o in ("sdt_nhan", "sdt_khach", "don_trang_thai")), True)


@ca("v710 Codex #645 P2: phiếu đang có hoá đơn quà tặng nháp thì không lên đơn (ô hoá đơn trên phiếu chỉ đóng dấu khi ghi sổ)")
def _chan_hoa_don_nhap():
	gia_lap()
	from vagabond import tang_qua_don as d

	kq = d.thieu_de_len_don(_phieu(hoa_don_nhap="HDB-GIA-0001"), "Dang chay", "2026-12-02")
	la("dừng ngay, một câu, có mã hoá đơn nháp và hai lối gỡ", (len(kq), "HDB-GIA-0001" in kq[0], "xoá hoá đơn" in kq[0] and "ghi sổ" in kq[0]), (1, True, True))
	la("không có hoá đơn nháp thì không chặn", d.thieu_de_len_don(_phieu(hoa_don_nhap=""), "Dang chay", "2026-12-02"), [])
	py = _doc(GOI, "tang_qua_don.py")
	la("cửa lên đơn và màn hình cùng một hàm, hàm đó đọc hoá đơn nháp theo đúng phiếu",
		'p["hoa_don_nhap"] = _hoa_don_nhap(doc.get("name"))' in py[py.index("def thieu_cua("):py.index("def _tim_tren_pancake(")]
		and '{"vgb_phieu_qua": ma_phieu, "docstatus": 0}' in py, True)
	ham = py[py.index("def len_don("):py.index("def _doc_don_pancake(")]
	la("len_don soi sau khi khoá phiếu", ham.index("for update") < ham.index("thieu = thieu_cua(doc)"), True)


@ca("v710 Codex #645 P2 (sổ mẫu lỗi 2, 4): đơn huỷ trên Pancake trước khi giao không có hoá đơn; phiếu chưa có hoá đơn được hỏi thẳng Pancake, có trần mỗi lượt và xoay vòng nên không phiếu nào bị bỏ đói")
def _don_huy_truoc_giao():
	gia_lap()
	from vagabond import lib
	from vagabond import tang_qua_don as d

	la("trạng thái huỷ trùng bảng chung của hệ thống", sorted(d.PANCAKE_HUY), sorted(lib.PANCAKE_BO_QUA))
	la("đơn huỷ, đơn xoá, đơn đang giao, đơn không rõ trạng thái",
		[d.la_don_huy({"status": 6}), d.la_don_huy({"status": "7"}), d.la_don_huy({"status": 2}), d.la_don_huy({}), d.la_don_huy(None)],
		[True, True, False, False, False])
	ph = [{"name": "P%02d" % i, "don_pancake": str(90000 + i), "don_pancake_id": "id-%d" % i} for i in range(1, 41)]
	chon = d.chon_hoi_pancake(ph, {"90002"}, {"P03"})
	la("bỏ phiếu đã có hoá đơn và phiếu vừa hỏi; lấy đủ trần", ([p["name"] for p in chon][:3], len(chon)), (["P01", "P04", "P05"], d.TRAN_HOI_PANCAKE))
	# Xoay vòng: 40 phiếu, mỗi lượt hỏi xong thì đánh dấu, sau vài lượt mọi phiếu đều được hỏi.
	vua, luot = set(), 0
	while luot < 10:
		c = d.chon_hoi_pancake(ph, set(), vua)
		if not c:
			break
		vua.update(p["name"] for p in c)
		luot += 1
	la("40 phiếu được hỏi hết sau 3 lượt", (luot, len(vua)), (3, 40))
	la("phiếu thiếu mã hệ thống Pancake thì không hỏi được, không chiếm chỗ trong trần",
		[p["name"] for p in d.chon_hoi_pancake([{"name": "X", "don_pancake": "1", "don_pancake_id": ""}] + ph[:2], set(), set())], ["P01", "P02"])

	# Chạy thật _hoi_don_huy với Pancake và bộ nhớ đệm giả: đơn hỏi lỗi KHÔNG bị đánh dấu (lượt sau hỏi lại).
	class Dem:
		def __init__(self):
			self.kho = {}

		def get_value(self, k):
			return self.kho.get(k)

		def set_value(self, k, v, expires_in_sec=None):
			self.kho[k] = (v, expires_in_sec)

	dem = Dem()
	goi = []

	def doc_gia(c, k, pid):
		goi.append(pid)
		return {"id-1": {"status": 6}, "id-2": {"status": 2}, "id-3": None}.get(pid, {"status": 1})

	cu = (d.frappe.cache, d._doc_don_pancake, lib.cfg, lib.key)
	d.frappe.cache = lambda: dem
	d._doc_don_pancake = doc_gia
	lib.cfg = lambda: type("C", (), {"pancake_shop_id": "1"})()
	lib.key = lambda c, ten: "khoa-gia"
	try:
		ra1 = d._hoi_don_huy(ph[:4], {"90004"})
		ra2 = d._hoi_don_huy(ph[:4], {"90004"})
	finally:
		d.frappe.cache, d._doc_don_pancake, lib.cfg, lib.key = cu
	la("lượt đầu: hỏi ba phiếu chưa có hoá đơn, thấy P01 đã huỷ", (goi[:3], sorted(ra1)), (["id-1", "id-2", "id-3"], ["P01"]))
	la("lượt sau ngay đó: không hỏi lại ai, kể cả đơn đọc lỗi (đang nghỉ ngắn)", (goi[3:], sorted(ra2)), ([], []))
	la("đơn đọc được nghỉ dài, đơn đọc lỗi nghỉ ngắn hơn để sớm hỏi lại",
		(sorted(v[1] for v in dem.kho.values()), d.NGHI_DOC_LOI_GIAY < d.NGHI_HOI_GIAY), ([d.NGHI_DOC_LOI_GIAY, d.NGHI_HOI_GIAY, d.NGHI_HOI_GIAY], True))
	# Codex #645 P2 vòng 2: 15 đơn đầu đọc lỗi mãi không được chiếm hết lượt; đơn thứ 16 (đã huỷ) phải tới lượt.
	dem2, goi2 = Dem(), []

	def doc_loi(c, k, pid):
		goi2.append(pid)
		return {"status": 6} if pid == "id-16" else None

	cu = (d.frappe.cache, d._doc_don_pancake, lib.cfg, lib.key)
	d.frappe.cache = lambda: dem2
	d._doc_don_pancake = doc_loi
	lib.cfg = lambda: type("C", (), {"pancake_shop_id": "1"})()
	lib.key = lambda c, ten: "khoa-gia"
	try:
		l1 = d._hoi_don_huy(ph[:16], set())
		l2 = d._hoi_don_huy(ph[:16], set())
	finally:
		d.frappe.cache, d._doc_don_pancake, lib.cfg, lib.key = cu
	la("lượt một hỏi 15 đơn đầu (đều lỗi); lượt hai tới đơn thứ 16 và thấy đã huỷ", (len(goi2), goi2[-1], sorted(l1), sorted(l2)), (16, "id-16", [], ["P16"]))
	py = _doc(GOI, "tang_qua_don.py")
	ham = py[py.index("def cap_nhat_tu_don("):]
	la("cap_nhat_tu_don gộp kết quả Pancake, và đọc lại mã đơn SAU khoá trước khi gỡ",
		"huy_pancake = _hoi_don_huy(chua_tang, set(si))" in ham
		and 'if not buoc and p["name"] in huy_pancake:\n\t\t\tbuoc = "huy"' in ham
		and ham.index("for update") < ham.index('str(doc.get("don_pancake") or "") != str(p.get("don_pancake") or "")') < ham.index('doc.don_pancake = ""'), True)
	la("đọc Pancake chỉ bằng GET, không ghi", py[py.index("def _doc_don_pancake("):py.index("def _khoa_vua_hoi(")].count("cua_don.qua(requests).get(") == 1
		and "requests.post" not in py
		# v714: lệnh ghi duy nhất là huỷ đơn khi bấm Huỷ tặng, và đọc lại cho chắc ngay sau đó.
		and py.count("(requests).put(") == 1 and "requests.put(" not in py and py.index("def _huy_don_pancake(") < py.index("(requests).put("), True)


@ca("v710 Codex #645 P1: bấm Kiểm lại và lên đơn tặng với phiếu Đang gửi có số điện thoại mới sửa chưa lưu: KHÔNG lưu, chỉ gọi cửa lên đơn; nút Lên đơn tặng thường lưu trước rồi mới gọi (chạy hàm thật bằng node, hanh_vi/len_don_tang_710.js)")
def _kiem_lai_khong_luu():
	import subprocess

	r = subprocess.run(["node", os.path.join(GOI, "khung", "kiem_thu", "hanh_vi", "len_don_tang_710.js")], capture_output=True)
	la("node chạy được: " + r.stderr.decode("utf-8")[:300], r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8"))
	cua = "api:vagabond.tang_qua_don.len_don:"
	la("Đang gửi, đồng ý: hỏi lại, gọi cửa lên đơn, báo kết quả, vẽ lại phiếu; không lần lưu nào",
		k["dang_gui"]["goi"], ["hoi:Kiểm lại và lên đơn tặng", cua + "TQV-THU-1", "bao:Đã lên đơn 90003", "ve_lai"])
	la("Đang gửi, không đồng ý: không gọi gì thêm", k["dang_gui_khong_dong_y"]["goi"], ["hoi:Kiểm lại và lên đơn tặng"])
	la("Đang gửi, máy chủ báo chờ: báo đúng câu của máy chủ rồi mở lại phiếu, không lưu",
		(k["dang_gui_may_chu_loi"]["goi"], k["dang_gui_may_chu_loi"]["form"]),
		(["hoi:Kiểm lại và lên đơn tặng", cua + "TQV-THU-1", "bao:Chờ một phút", "ve_lai"], {"ma": "TQV-THU-1"}))
	la("phiếu thường: hỏi lại, LƯU trước, rồi mới gọi cửa lên đơn",
		k["thuong"]["goi"], ["hoi:Lên đơn tặng", "luu:0900000001", cua + "TQV-THU-2", "bao:Đã lên đơn 90003", "ve_lai"])
	la("phiếu thường, lưu hỏng: dừng, không lên đơn", k["thuong_luu_hong"]["goi"], ["hoi:Lên đơn tặng", "luu:0900000001"])
	la("phiếu thường, không đồng ý: không lưu, không gọi", k["thuong_khong_dong_y"]["goi"], ["hoi:Lên đơn tặng"])


@ca("v710 Codex #645 P2: chạy cap_nhat_tu_don với sổ giả: đơn huỷ trên Pancake chưa có hoá đơn thì phiếu được gỡ đơn; phiếu đã đổi sang đơn khác trong lúc chờ khoá thì giữ nguyên; phiếu còn đơn sống không đổi")
def _cap_nhat_chay_that():
	gia_lap()
	from vagabond import tang_qua
	from vagabond import tang_qua_don as d

	class Phieu(dict):
		luu = 0

		def __getattr__(self, k):
			return self.get(k)

		def __setattr__(self, k, v):
			if k == "luu":
				dict.__setattr__(self, k, v)
			else:
				self[k] = v

		def save(self, ignore_permissions=False):
			self.luu += 1

	# Bảng phiếu lúc đọc danh sách. P2 đã được gỡ đơn 90002 rồi lên đơn 90009 trước khi tới lượt khoá.
	ds = [{"name": "P1", "don_pancake": "90001", "don_pancake_id": "id-1"},
		{"name": "P2", "don_pancake": "90002", "don_pancake_id": "id-2"},
		{"name": "P3", "don_pancake": "90003", "don_pancake_id": "id-3"},
		{"name": "P4", "don_pancake": "90004", "don_pancake_id": "id-4"}]
	kho = {
		"P1": Phieu(name="P1", don_pancake="90001", don_pancake_id="id-1", don_trang_thai="Da len", tt_tang="Dang xu ly", huy=0, ghi_chu=""),
		"P2": Phieu(name="P2", don_pancake="90009", don_pancake_id="id-9", don_trang_thai="Da len", tt_tang="Dang xu ly", huy=0, ghi_chu=""),
		"P3": Phieu(name="P3", don_pancake="90003", don_pancake_id="id-3", don_trang_thai="Da len", tt_tang="Dang xu ly", huy=0, ghi_chu=""),
		"P4": Phieu(name="P4", don_pancake="90004", don_pancake_id="id-4", don_trang_thai="Da len", tt_tang="Dang xu ly", huy=0, ghi_chu="ghi chú cũ"),
	}
	nhat_ky = []

	def get_all(dt, **kw):
		if dt == d.DT:
			return [dict(x) for x in ds]
		# Hoá đơn: chỉ đơn 90004 đã về app và đã huỷ ở app.
		return [{"custom_pancake_display_id": "90004", "docstatus": 2, "vgb_huy": 0}]

	class Db:
		def sql(self, cau, *a):
			nhat_ky.append("khoa:" + a[0])

		def commit(self):
			nhat_ky.append("commit")

		def get_value(self, dt, ten, truong):
			# v914: đồng bộ đơn hỏi dịp của đợt trước (đợt Món mới không phải đợt tặng); đợt thử là đợt tặng.
			return "Giang sinh" if (dt, ten, truong) == (d.DT_DOT, "DOT-GIA", "dip") else None

	def hoi(phieu, co_hoa_don):
		nhat_ky.append("hoi:" + ",".join(sorted(co_hoa_don)))
		return {"P1", "P2"}  # Pancake báo đơn 90001 và 90002 đã huỷ; P3 còn sống

	cu = (d.frappe.get_all, d.frappe.db, d.frappe.get_doc, d._hoi_don_huy, tang_qua._kiem_quyen)
	d.frappe.get_all, d.frappe.db = get_all, Db()
	d.frappe.get_doc = lambda dt, ten: kho[ten]
	d._hoi_don_huy = hoi
	tang_qua._kiem_quyen = lambda *a: None
	try:
		kq = d.cap_nhat_tu_don("DOT-GIA")
		kq_rong = d.cap_nhat_tu_don("")
	finally:
		d.frappe.get_all, d.frappe.db, d.frappe.get_doc, d._hoi_don_huy, tang_qua._kiem_quyen = cu
	la("hai phiếu được gỡ đơn (P1 theo Pancake, P4 theo hoá đơn huỷ); không có đợt thì không làm gì", (kq, kq_rong), ({"doi": 2, "gan_tang": 0}, {"doi": 0}))
	la("P1: gỡ mã đơn, về Chưa tặng, ghi chú nói đơn nào đã huỷ",
		(kho["P1"]["don_pancake"], kho["P1"]["don_pancake_id"], kho["P1"]["don_trang_thai"], kho["P1"]["tt_tang"], kho["P1"]["ghi_chu"], kho["P1"].luu),
		("", "", "", "Chua tang", "Đơn 90001 đã huỷ, phiếu trở về chờ lên đơn.", 1))
	la("P2 đã sang đơn 90009 trong lúc chờ khoá: giữ nguyên, không lưu", (kho["P2"]["don_pancake"], kho["P2"]["don_trang_thai"], kho["P2"].luu), ("90009", "Da len", 0))
	la("P3 đơn còn sống: giữ nguyên", (kho["P3"]["don_pancake"], kho["P3"].luu), ("90003", 0))
	la("P4: ghi chú cũ được giữ, thêm dòng mới", kho["P4"]["ghi_chu"], "ghi chú cũ\nĐơn 90004 đã huỷ, phiếu trở về chờ lên đơn.")
	la("hỏi Pancake kèm tập đơn đã có hoá đơn; khoá từng phiếu trước khi đọc lại; commit một lần cuối",
		nhat_ky, ["hoi:90004", "khoa:P1", "khoa:P2", "khoa:P4", "commit"])
