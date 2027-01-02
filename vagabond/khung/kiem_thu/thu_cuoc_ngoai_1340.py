"""v1360: ghi cuốc xe đặt ở app của hãng. Anh Việt 01/01/2027: Be, Grab không gọi xe từ hệ thống được, Green đặt trên
app mới áp được mã giảm giá, một cuốc hay nối nhiều điểm. Dữ liệu trong ca là GIẢ."""

import random

from vagabond import cuoc_ngoai as cn, greensm, link_chuyen as lc
from vagabond.khung.kiem_thu.nen import ca, dung, la


def _nem(ham, chu):
	try:
		ham()
	except ValueError as e:
		return dung("câu báo có '%s': %s" % (chu, e), chu in str(e))
	dung("phải báo lỗi: " + chu, False)


@ca("v1360 chia cước: cộng lại luôn đúng bằng cước thật; đủ km thì theo km, thiếu một đơn là chia đều")
def _():
	la("chia đều, phần lẻ không rơi mất", cn.chia_cuoc(100000, [0, 0, 0]), [33334, 33333, 33333])
	la("theo km", cn.chia_cuoc(60000, [1, 2, 3]), [10000, 20000, 30000])
	la("thiếu km một đơn: chia đều, không đơn nào gánh 0 đồng", cn.chia_cuoc(60000, [1, 0, 3]), [20000, 20000, 20000])
	la("cước 0 đồng", cn.chia_cuoc(0, [1, 2]), [0, 0])
	la("một đơn", cn.chia_cuoc(35150, [0]), [35150])
	la("không đơn", cn.chia_cuoc(5, []), [])
	r = random.Random(1340)
	for _i in range(500):
		tong, km = r.randint(0, 900000), [r.choice([0, round(r.uniform(0.1, 30), 2)]) for _k in range(r.randint(1, 9))]
		ra = cn.chia_cuoc(tong, km)
		if sum(ra) != tong or min(ra) < 0:
			dung("tổng lệch %s %s %s" % (tong, km, ra), False)
	dung("500 lượt ngẫu nhiên đều khớp", True)


@ca("v1360 số tiền, mã, km đọc từ ảnh: trống khác 0, chữ lạ không thành số")
def _():
	la("tiền", [cn.so_tien(v) for v in ("35.150 đ", "35,150", 0, "0", "", None, "abc", -5, True, 1.5, "99999999999")],
		[35150, 35150, 0, 0, None, None, None, None, None, None, None])
	la("mã", [cn.chuan_ma(v) for v in (" #a-9aa 99x ", "0123456789", None)], ["A-9AA99X", "0123456789", ""])
	la("km", [cn.so_km(v) for v in ("3,5 km", 2, None, -1, 999)], [3.5, 2.0, 0.0, 0.0, 0.0])


DON = [
	{"name": "V1", "ma_don": "VGB2701E0001", "khach": "Khách Một", "sdt": "0900000001", "dia_chi": "12 Đường Hoa Mẫu, Phường 2, Quận Thử"},
	{"name": "V2", "ma_don": "VGB2701E0002", "khach": "Khách Hai", "sdt": "0900000002", "dia_chi": "45/6 Lê Ví Dụ, P. Bến Thử, Q1"},
	{"name": "V3", "ma_don": "VGB2701E0003", "khach": "Khách Ba", "sdt": "0900000003", "dia_chi": "12 Nguyễn Thử Nghiệm, Quận 3"},
]


def _d(**k):
	return dict({"ten": "", "sdt": "", "dia_chi": "", "ghi_chu": "", "km": 0.0}, **k)


@ca("v1360 dò điểm giao ra đơn: theo địa chỉ, số điện thoại, mã đơn; cùng số nhà khác đường thì không nhận")
def _():
	la("cùng nơi, viết khác", cn.giong_dia_chi("45/6 Đ. Lê Ví Dụ, Phường Bến Thử, TP. Hồ Chí Minh", DON[1]["dia_chi"]), True)
	la("cùng số nhà khác đường", cn.giong_dia_chi(DON[0]["dia_chi"], DON[2]["dia_chi"]), False)
	la("hẻm khác số", cn.giong_dia_chi("45 Lê Ví Dụ", DON[1]["dia_chi"]), False)
	la("thiếu số nhà", cn.giong_dia_chi("Lê Ví Dụ", "Lê Ví Dụ"), False)
	kq = cn.khop_diem([_d(dia_chi="45/6 Lê Ví Dụ, Quận 1", km=2.0), _d(sdt="+84900000003"), _d(ghi_chu="Mã VGB2701E0001"), _d(dia_chi="99 Chỗ Lạ")], DON, "V1")
	la("đúng đơn", [x["don"] for x in kq], [["V2"], ["V3"], ["V1"], []])
	kq = cn.khop_diem([_d(ten="Khách Hai"), _d(dia_chi="12 Nguyễn Thử Nghiệm")], DON, "V1")
	la("chỉ trùng tên: để người chọn", (kq[0]["don"], kq[0]["gan"]), ([], ["V2"]))
	kq = cn.khop_diem([_d(dia_chi="99 Chỗ Lạ")], DON, "V1")
	la("cuốc một điểm là đơn đang mở, báo địa chỉ khác", (kq[0]["don"], kq[0].get("khac")), (["V1"], 1))
	hai = DON + [dict(DON[1], name="V4", ma_don="VGB2701E0004", sdt="0900000009")]
	la("hai đơn cùng địa chỉ, một điểm dừng", cn.khop_diem([_d(dia_chi="45/6 Lê Ví Dụ"), _d()], hai, "V1")[0]["don"], ["V2", "V4"])
	la("một đơn không nằm ở hai điểm", [x["don"] for x in cn.khop_diem([_d(sdt="0900000001"), _d(sdt="0900000001")], DON, "V1")], [["V1"], []])


@ca("v1360 câu trả lời của AI: tự suy cước sau giảm, bỏ hãng lạ, ảnh khác thì None")
def _():
	kq = cn.doc_tra_loi({"la_cuoc": True, "hang": "GreenSM", "ma": "01k ab", "ma_giam": "TET<b>", "truoc_giam": "45.150", "giam": 10000, "thuc_tra": None,
		"diem_giao": [{"dia_chi": "12 Đường Hoa Mẫu", "km": "3,2"}, "rác"]})
	la("số", (kq["hang"], kq["ma"], kq["giam"], kq["tra"], len(kq["diem"]), kq["diem"][0]["km"]), ("GreenSM", "01KAB", 10000, 35150, 1, 3.2))
	la("suy số giảm", cn.doc_tra_loi({"truoc_giam": 45000, "thuc_tra": 30000})["giam"], 15000)
	la("hãng lạ", cn.doc_tra_loi({"hang": "Uber"})["hang"], "")
	la("ảnh khác", [cn.doc_tra_loi(v) for v in ({"la_cuoc": False}, None, [1])], [None, None, None])


@ca("v1360 phiếu màn gửi lên: đơn đang mở luôn có mặt, không lặp, số sai thì báo, ảnh lạ thì bỏ")
def _():
	y = cn.doc_yeu_cau({"kenh": "BE", "ma": "0123", "tra": "", "don": [{"name": "V2", "km": 2}, {"name": "V1", "km": 3}, {"name": "V2"}], "anh": ["/private/files/a.jpg", "https://la.vn/x"]}, "V1")
	la("đơn", y["don"], [{"name": "V1", "km": 3.0}, {"name": "V2", "km": 2.0}])
	la("chưa biết cước, ảnh", (y["tra"], y["anh"]), (None, ["/private/files/a.jpg"]))
	la("cuốc mới", [cn.doc_yeu_cau({"kenh": "BE", "cuoc_moi": v}, "V1")["cuoc_moi"] for v in (1, None, "x")], [1, 0, 0])
	la("0 đồng là số thật", cn.doc_yeu_cau({"kenh": "BE", "tra": 0}, "V1")["tra"], 0)
	_nem(lambda: cn.doc_yeu_cau({"kenh": "Uber"}, "V1"), "Chọn hãng")
	_nem(lambda: cn.doc_yeu_cau({"kenh": "BE", "tra": "-5"}, "V1"), "Cước thực trả")
	_nem(lambda: cn.doc_yeu_cau("hỏng", "V1"), "bấm Lưu lại")


def _c(ten, ma="", kenh="GreenSM", ngay="2027-01-02", tong=35150, so=1):
	return {"don": ["%s-%d" % (ten, i) for i in range(so)], "ma_don": ["M%s%d" % (ten, i) for i in range(so)], "ma": ma, "kenh": kenh, "ngay": ngay, "tong": tong}


def _s(ten, ma, ngay="2027-01-02", tien=35150, loai="chuyen", ma_don=""):
	return {"name": ten, "ma_su_kien": ma, "ma_don": ma_don or ma, "ngay": ngay, "thuc_nhan": tien, "loai": loai}


@ca("v1360 nối sao kê: theo mã trước, rồi theo ngày và tiền; hai cuốc cùng tiền cùng ngày thì không đoán")
def _():
	def kq(dong, cuoc, hang="GreenSM"):
		return {k: (v[0]["don"][0], v[1]) for k, v in cn.khop_cuoc(dong, cuoc, hang).items()}
	la("mã viết khác gạch, khác hoa", kq([_s("d1", "a-9AA99A")], [_c("A", "A9AA99A")]), {"d1": ("A-0", "ma")})
	la("app chỉ hiện phần đuôi", kq([_s("d1", "01KABCDEF123456")], [_c("A", "EF123456", tong=None)]), {"d1": ("A-0", "ma")})
	la("đuôi ngắn hơn 6 thì không", kq([_s("d1", "01KABCDEF12345", tien=1)], [_c("A", "12345")]), {})
	la("theo tiền", kq([_s("d1", "X1")], [_c("A", tong=35000)]), {"d1": ("A-0", "tien")})
	la("khác ngày, khác hãng, chưa ghi cước: không nối", kq([_s("d1", "X1")], [_c("A", ngay="2027-01-03"), _c("B", kenh="BE"), _c("C", tong=None)]), {})
	la("hai cuốc cùng tiền: không đoán", kq([_s("d1", "X1")], [_c("A"), _c("B")]), {})
	la("hai dòng cùng tiền: không đoán", kq([_s("d1", "X1"), _s("d2", "X2")], [_c("A")]), {})
	la("cuốc đã nối theo mã thì không tranh lượt tiền", kq([_s("d1", "X1"), _s("d2", "X2")], [_c("A", "X1"), _c("B")]), {"d1": ("A-0", "ma"), "d2": ("B-0", "tien")})
	la("dòng điều chỉnh cùng mã về cùng cuốc", kq([_s("d1", "X1"), _s("d2", "X1:2027", tien=-500, loai="dieu_chinh", ma_don="X1")], [_c("A", "X1")]), {"d1": ("A-0", "ma"), "d2": ("A-0", "ma")})
	la("dòng điều chỉnh không nối theo tiền", kq([_s("d1", "X9", loai="dieu_chinh")], [_c("A")]), {})


@ca("v1360 ghi chú cạnh dòng sao kê: báo lệch cước, kể đơn đi chung")
def _():
	dung("lệch", "LỆCH CƯỚC: đơn ghi 35.150 đ, sao kê 45.150 đ." in cn.ghi_chu_cuoc(_s("d", "X", tien=45150), _c("A", "X"), "ma"))
	la("khớp thì im", cn.ghi_chu_cuoc(_s("d", "X"), _c("A", "X"), "ma"), "")
	dung("nhiều đơn", cn.ghi_chu_cuoc(_s("d", "X"), _c("A", "X", so=3), "ma") == "Cuốc chở 3 đơn: MA0, MA1, MA2.")
	dung("chưa ghi cước", "chưa ghi cước" in cn.ghi_chu_cuoc(_s("d", "X"), _c("A", "X", tong=None), "ma"))


@ca("v1360 gom đơn thành cuốc: đi chung một nhóm, cước lấy cả cuốc; gọi từ hệ thống thì mỗi đơn một cuốc")
def _():
	ds = [{"name": "V2", "kenh": "BE", "ngay_giao": "2027-01-02", "booking_id": "1", "cuoc_ngoai": "n", "cuoc_tong": 50000, "cuoc_da_ghi": 1, "phi_giao": 25000},
		{"name": "V1", "kenh": "BE", "ngay_giao": "2027-01-02", "booking_id": "1", "cuoc_ngoai": "n", "cuoc_tong": 50000, "cuoc_da_ghi": 1, "phi_giao": 25000},
		{"name": "V3", "kenh": "GreenSM", "ngay_giao": "2027-01-02", "booking_id": "G", "phi_giao": 40000},
		{"name": "V4", "kenh": "Grab", "ngay_giao": "2027-01-02", "booking_id": "", "cuoc_ngoai": "m", "cuoc_tong": 0, "cuoc_da_ghi": 0, "phi_giao": 9}]
	la("ba cuốc", [(c["don"], c["tong"]) for c in cn.gom_nhom(ds)], [(["V1", "V2"], 50000), (["V3"], 40000), (["V4"], None)])


@ca("v1360 hãng trong cuoc_ngoai trùng danh sách hãng của Vận đơn")
def _():
	from vagabond import van_don

	la("cùng danh sách", set(cn.HANG), set(van_don.KENH_NGOAI))


@ca("v1360 màn gọi Green: tên dịch vụ thêm là tiếng Việt, không hiện door_2_door; dịch vụ thu hộ vẫn ẩn")
def _():
	g = greensm.dich_vu_gon({"data": [{"service": {"id": 1}, "addons": [{"id": 10, "name": "door_2_door"}, {"id": 4, "name": "remain_cod", "display_name": "Ứng tiền"},
		{"id": 11, "name": "x_y", "display_name": "Hàng giá trị cao"}, {"id": 12, "name": "new_thing"}]}]})
	la("tên", [a["ten"] for a in g[0]["addon"]], ["Giao tận tay", "Hàng giá trị cao", "New thing"])


@ca("v1360 chia lại khi một đơn rời cuốc: đơn đã đối soát giữ nguyên tiền, phần còn lại vẫn khớp cước thật")
def _():
	don = lambda n, km, phi=0, khoa=0: {"name": n, "km": km, "phi": phi, "khoa": khoa}
	la("không đơn nào khoá", cn.chia_phan_con(90000, [don("A", 1), don("B", 2)]), {"A": 30000, "B": 60000})
	la("một đơn khoá", cn.chia_phan_con(90000, [don("A", 1, 30000, 1), don("B", 2), don("C", 2)]), {"B": 30000, "C": 30000})
	la("khoá hết thì không đổi gì", cn.chia_phan_con(90000, [don("A", 1, 30000, 1)]), {})
	la("phần khoá đã vượt cước: không ra số âm", cn.chia_phan_con(20000, [don("A", 1, 30000, 1), don("B", 2)]), {"B": 0})


@ca("v1360 câu chia sẻ chuyến: lấy đúng link và hãng, chỉ nhận https, không nhận link của mình, mã phải có chữ số")
def _():
	t = lambda c: tuple(cn.tach_link(c)[k] for k in ("link", "hang", "ma"))
	la("link trần", t("https://track.xanhsm.com/abc?x=1"), ("https://track.xanhsm.com/abc?x=1", "GreenSM", ""))
	la("cả câu, có mã", t("Theo dõi chuyến tại https://a.be.com.vn/t/9. Mã chuyến: GIA-123456"), ("https://a.be.com.vn/t/9", "BE", "GIA-123456"))
	la("miền giả đuôi hãng không nhận là hãng", t("https://be.com.vn.gia.example/x"), ("https://be.com.vn.gia.example/x", "", ""))
	la("bỏ", [t(x)[0] for x in ("http://be.com.vn/x", "javascript:alert(1)", "https://a@be.com.vn/x", "https://app.thevagabondpatisserie.com/x", "https://[sai", "", None)], [""] * 7)
	la("chữ thường không thành mã", t("Mã đơn: khongcoso")[2], "")
	_nem(lambda: cn.doc_yeu_cau({"kenh": "BE", "link": "abc"}, "A"), "Chưa nhận ra link")
	la("trống là bỏ link", cn.doc_yeu_cau({"kenh": "BE", "link": " "}, "A")["link"], "")


@ca("v1360 dấu của cả cuốc: thêm đơn, đổi tiền, mã, link, ảnh đều đổi dấu; thứ tự và kiểu số không đổi dấu")
def _():
	d = lambda n, **k: dict({"name": n, "cuoc_ngoai": "n", "booking_id": "1", "cuoc_tong": 50000, "cuoc_da_ghi": 1, "phi_giao": 25000}, **k)
	goc = cn.dau_cuoc([d("A"), d("B")])
	la("thứ tự, kiểu số, ô trống", cn.dau_cuoc([d("B", cuoc_tong=50000.0, tracking_url=None), d("A", ma_giam_gia="")]), goc)
	khac = [cn.dau_cuoc([d("A"), d("B"), d("C")]), cn.dau_cuoc([d("A")])] + [cn.dau_cuoc([d("A"), d("B", **k)]) for k in (
		{"phi_giao": 1}, {"cuoc_tong": 0}, {"cuoc_da_ghi": 0}, {"booking_id": "2"}, {"tracking_url": "x"}, {"anh_cuoc": "x"}, {"cuoc_km": 1}, {"cuoc_ngoai": "m"}, {"diem_lay": "x"}, {"cuoc_giam": 1}, {"ma_giam_gia": "x"}, {"kenh": "BE"})]
	la("mỗi thay đổi một dấu khác", len(set(khac + [goc])), 15)
	cau = cn.cau_da_doi([d("A", ma_don="D1"), d("C", ma_don="D3")], ["A"])
	dung("nói rõ đơn sắp bị bỏ", "gồm đơn D1, D3" in cau and "bỏ đơn D3 khỏi cuốc" in cau and "50.000 đ" in cau)
	dung("không bỏ đơn nào thì không nói", "bỏ đơn" not in cn.cau_da_doi([d("A")], ["A"]))


def _chuyen(diem, **them):
	return dict({"id": "GIA0000000001", "status": "IN PROCESS", "distance": 6, "fee": {"display": 50000, "total_pay": 42000}, "path": [
		dict({"type": t, "name": n, "address": o, "address_note": "", "latitude": la_, "longitude": 106.0}) for t, n, o, la_ in diem]}, **them)


@ca("v1360 đọc link GreenSM: mã, cước, điểm lấy, từng điểm giao, km chia theo chặng; thiếu toạ độ thì để trống; dữ liệu lạ thì None")
def _():
	D = [("PICK UP", "Bếp", "1 Bếp Giả", 10.0), ("DROP OFF", "Khách A", "1 Đường Giả", 10.1), ("DROP OFF", "Khách B", "2 Đường Giả", 10.3)]
	r = cn.doc_tra_loi(lc.doc_chuyen(_chuyen(D)))
	la("mã, cước, hãng", (r["hang"], r["ma"], r["tra"], r["giam"], r["da_huy"], r["diem_lay"]), ("GreenSM", "GIA0000000001", 42000, None, 0, "1 Bếp Giả"))
	la("điểm giao và km", [(d["ten"], d["dia_chi"], d["km"]) for d in r["diem"]], [("Khách A", "1 Đường Giả", 2.0), ("Khách B", "2 Đường Giả", 4.0)])
	la("một điểm: cả quãng đường", cn.doc_tra_loi(lc.doc_chuyen(_chuyen(D[:2])))["diem"][0]["km"], 6.0)
	la("thiếu toạ độ: không đoán km", [d["km"] for d in cn.doc_tra_loi(lc.doc_chuyen(_chuyen([D[0], D[1], ("DROP OFF", "B", "2 Đường Giả", None)])))["diem"]], [cn.so_km(None)] * 2)
	la("chuyến đã huỷ", cn.doc_tra_loi(lc.doc_chuyen(_chuyen(D, status="CANCELLED")))["da_huy"], 1)
	la("cước 0 đồng khác chưa có cước", [cn.doc_tra_loi(lc.doc_chuyen(_chuyen(D, fee=f)))["tra"] for f in ({"total_pay": 0}, {}, None)], [0, None, None])
	la("dữ liệu lạ", [lc.doc_chuyen(x) for x in (None, [], {}, {"id": "<b>"}, _chuyen([]), _chuyen(D[:1]))], [None] * 6)


@ca("v1360 chỉ gọi đúng địa chỉ của GreenSM: link miền khác, mã lạ, http, tên miền giả thì KHÔNG gọi ra ngoài")
def _():
	la("đúng link", lc.ma_chia_se("https://tracking.greensm.com/Gia123?x=1"), "Gia123")
	G = "https://tracking.greensm.com/"
	for duoi in ("vnm-vi/Gia123", "vnm-en/Gia123", "vnm-vi/Gia123/", "vnm-vi/Gia123?x=1", "vnm-vi/Gia123#a", "Gia123", "Gia123/"):
		la("nhận %s" % duoi, lc.ma_chia_se(G + duoi), "Gia123")
	tin = cn.tach_link("Tài xế: Tên Giả\nPhương tiện: Xe giả, 59X1-000.00\nĐường dẫn: %svnm-vi/Gia123" % G)
	la("dán cả tin app chia sẻ", (tin["link"], tin["hang"], tin["ma"], lc.ma_chia_se(tin["link"])), (G + "vnm-vi/Gia123", "GreenSM", "", "Gia123"))
	goi, cu = [], lc._goi
	lc._goi = lambda d: goi.append(d)
	try:
		for u in ("", None, "http://tracking.greensm.com/Gia123", "https://tracking.greensm.com.la.example/Gia123", "https://la.example/tracking.greensm.com/Gia123", "https://a@tracking.greensm.com/Gia123",
				"https://tracking.greensm.com/../Gia123", "https://tracking.greensm.com/Gia123/locations", "https://tracking.greensm.com/Gia%2F12", 
				G + "vnm-vi/", G + "vnm-vi/vnm-vi/Gia123", G + "abc/Gia123", G + "vnm-vi/../Gia123", G + "vnm-vi/Gia123/them", "https://tracking.greensm.com.la.example/vnm-vi/Gia123", "http://tracking.greensm.com/vnm-vi/Gia123",
				"https://gia.be.com.vn/t/1"):
			la("không đọc %s" % u, (lc.chuyen(u), lc.vi_tri(u)), (None, None))
		la("không lần nào gọi ra ngoài", goi, [])
	finally:
		lc._goi = cu


@ca("v1360 vị trí tài xế: lấy lần mới nhất, đổi sang giờ Việt Nam; quá 10 phút thì bỏ; hai trang của khách cùng một ô bản đồ")
def _():
	import datetime as dt

	from vagabond import theo_doi_giao_thuan as G, trang_don_thuan as TD

	v = lc.doc_vi_tri({"locations": [{"lat": 10.5, "lng": 106.5, "time": "2027-01-01T04:00:00Z"}, {"lat": 10.61234567, "lng": 106.6, "time": "2027-01-01T04:05:00.123Z"}, {"lat": 0, "lng": 0, "time": "2027-01-01T04:09:00Z"}, {"lat": 10, "lng": 106, "time": "la"}]})
	la("mới nhất, giờ VN", v, {"lat": 10.61234567, "lng": 106.6, "luc": dt.datetime(2027, 1, 1, 11, 5)})
	la("không có", [lc.doc_vi_tri(x) for x in (None, {}, {"locations": []}, {"locations": "x"})], [None] * 4)
	vd = {"trang_thai": "Đang giao", "kenh": "GreenSM", "tracking_url": "https://hang.vi-du.test/x", "ngay_giao": dt.date(2027, 1, 1)}
	nay = dt.datetime(2027, 1, 1, 11, 10)
	mong = {"lat": 10.61235, "lng": 106.6, "luc": "11:05"}
	a = TD.dung_hanh({"da_tra": 1, "ngay": "2027-01-01"}, vd, nay, vi_tri_xe=v)["the"]
	b = G.dung_trang(vd, [], nay, "", v)["the"]
	la("cùng bản đồ", (a["ban_do"], b["ban_do"]), (mong, mong))
	la("vẫn còn nút của hãng", (a["link"], b["link"]), (vd["tracking_url"],) * 2)
	tre = nay + dt.timedelta(minutes=6)
	dung("cũ thì bỏ", "ban_do" not in TD.dung_hanh({"da_tra": 1, "ngay": "2027-01-01"}, vd, tre, vi_tri_xe=v)["the"] and "ban_do" not in G.dung_trang(vd, [], tre, "", v)["the"])
	xong = dict(vd, trang_thai="Đã giao", giao_luc=nay)
	dung("đã giao thì không còn bản đồ", not TD.dung_hanh({"da_tra": 1, "ngay": "2027-01-01"}, xong, nay, vi_tri_xe=v)["the"] and not G.dung_trang(xong, [], nay, "", v)["the"])


@ca("v1360 nhiều khách cùng mở: một lần hỏi hãng; hãng không trả lời thì nghỉ rồi mới hỏi lại; bộ nhớ đệm hỏng vẫn mở được trang")
def _():
	import types

	import frappe

	kho, goi, han = {}, [], []
	dem = types.SimpleNamespace(get_value=kho.get, set_value=lambda k, v, expires_in_sec=None: (kho.__setitem__(k, v), han.append(expires_in_sec)))
	cu, cu_dem, tra = lc._goi, getattr(frappe, "cache", None), [{"locations": [{"lat": 10.5, "lng": 106.5, "time": "2027-01-01T04:00:00Z"}]}]
	lc._goi, frappe.cache = (lambda d: goi.append(d) or tra[0]), (lambda: dem)
	try:
		u = "https://tracking.greensm.com/Gia123"
		la("hai lượt như nhau", lc.vi_tri(u), lc.vi_tri(u))
		la("một lần hỏi, đúng địa chỉ", goi, ["/location-handler/v1/public/driver/shared_order/Gia123/locations"])
		kho.clear(); goi.clear(); tra[0] = None
		la("không trả lời", (lc.vi_tri(u), lc.vi_tri(u), len(goi)), (None, None, 1))
		la("thời gian giữ", han, [lc.GIAY_CO, lc.GIAY_KHONG])
		kho.update({"vgb_vi_tri_xe:Gia123": "hong"})
		la("đệm hỏng", lc.vi_tri(u), None)
	finally:
		lc._goi, frappe.cache = cu, cu_dem


@ca("v1360 cước giảm hết còn 0 đồng vẫn nối được sao kê theo ngày và tiền; chưa ghi cước, sao kê trống tiền thì KHÔNG nối; hai cuốc 0 đồng thì không đoán")
def _():
	d = {"name": "D1", "loai": "chuyen", "ngay": "2027-01-01", "thuc_nhan": 0}
	c = {"don": ["A"], "ma_don": ["A"], "ma": "", "kenh": "GreenSM", "ngay": "2027-01-01", "tong": 0.0}
	noi = lambda dong, cuoc: {k: v[1] for k, v in cn.khop_cuoc(dong, cuoc, "GreenSM").items()}  # noqa: E731
	la("0 đồng", noi([d], [c]), {"D1": "tien"})
	la("chưa ghi cước", noi([d], [dict(c, tong=None)]), {})
	la("sao kê trống tiền", noi([dict(d, thuc_nhan=None)], [c]), {})
	la("hai cuốc", noi([d], [c, dict(c, don=["B"])]), {})
	la("không kêu lệch", cn.ghi_chu_cuoc(d, c, "ma"), "")


@ca("v1360 hai đường gần giống tên, cùng số nhà: KHÔNG tự ghép vào cuốc, chỉ gợi ý; viết khác mà cùng đường thì vẫn nhận")
def _():
	def g(a, b):
		return cn.giong_dia_chi(a, b), cn.giong_dia_chi(b, a)
	for a, b in (("12 Nguyễn Thị Minh Khai", "12 Nguyễn Thị Thập"), ("12 Nguyễn Văn Cừ, Phường 1", "12 Nguyễn Văn Linh, Phường 1"), ("12 Lê Văn Sỹ", "12 Lê Văn"), ("12 Đường số 7", "12 Đường số 9"),
			("12 Trần Hưng Đạo", "12 Trần Hưng"), ("Tầng 5, 12 Lê Lợi", "Tầng 5, 14 Lê Lợi"), ("Tầng 5", "Tầng 5")):
		la("khác nơi: %s | %s" % (a, b), g(a, b), (False, False))
	for a, b in (("12 Nguyễn Thị Minh Khai, P. Bến Thử, Q.1", "12 Đ. Nguyễn Thị Minh Khai Phường Bến Thử"), ("12 Đường số 7, Quận 2", "12 Đường Số 7"), ("Tầng 5, 12 Lê Lợi, Q1", "12 Lê Lợi"), ("Tầng 5 12 Lê Lợi", "12 Lê Lợi"),
			("12 Lê Lợi P3 Q1", "12 lê lợi"), ("12 Thành Thái, Quận 10", "12 Thành Thái Thành phố Hồ Chí Minh"), ("1 / 2 Lê Lợi", "1/2 Lê Lợi")):
		la("cùng nơi: %s | %s" % (a, b), g(a, b), (True, True))
	don = [dict(DON[0], name="A", dia_chi="12 Nguyễn Thị Minh Khai"), dict(DON[1], name="B", dia_chi="12 Nguyễn Thị Thập")]
	la("điểm của A không kéo B", [(x["don"], x["gan"]) for x in cn.khop_diem([_d(dia_chi="12 Nguyễn Thị Minh Khai"), _d(dia_chi="12 Nguyễn Thị Định")], don, "A")], [(["A"], []), ([], ["B"])])


@ca("v1360 một mã cuốc gõ khác dấu gạch là một cuốc, cùng luật với lúc nối sao kê; mã toàn dấu thì như để trống, KHÔNG dính đơn nào")
def _():
	import inspect
	import types

	kho = [types.SimpleNamespace(name=t, booking_id=m, khoa_cuoc=k) for t, m, k in (("A", "GIA-123456", "GIA123456"), ("B", "GIA123456", "GIA123456"), ("CU", "GIA.123456", ""), ("TRONG", "", ""), ("K", "GIA-999", "GIA999"))]
	hoi = []

	def sql(cau, v, as_dict=False):
		hoi.append(cau)
		o = "khoa_cuoc" if "where khoa_cuoc = %s" in cau else "booking_id"
		return [d for d in kho if getattr(d, o) == v[0]]
	cu = cn.frappe.db
	cn.frappe.db = types.SimpleNamespace(sql=sql)
	try:
		la("gõ khác dấu", [[d.name for d in cn.cung_ma(m)] for m in ("GIA123456", "GIA-123.456", "GIA.123456", "GIA888", "", "-.-")], [["A", "B"], ["A", "B"], ["A", "B", "CU"], [], [], []])
		la("chưa khoá khi chỉ xem", [c for c in hoi if "for update" in c], [])
		del hoi[:]
		cn.cung_ma("GIA1", khoa=True)
		la("khoá cả hai lượt đọc", [c.endswith("for update") for c in hoi], [True, True])
	finally:
		cn.frappe.db = cu
	la("mã toàn dấu", [cn.chuan_ma(m) for m in ("-", "#./", "gia-1")], ["", "", "GIA-1"])
	la("lưu cuốc không tự so mã kiểu khác", ["booking_id = %s" in inspect.getsource(cn.luu), "booking_id == y" in inspect.getsource(cn.luu)], [False, False])


@ca("v1364 dán nhầm link của khách khác: mọi điểm ra đơn mà không có đơn đang mở thì báo đúng đơn; còn điểm chưa rõ, hoặc có đơn đang mở, thì KHÔNG báo nhầm")
def _():
	def lac(*diem, chinh="V1"):
		return cn.lac_don(cn.khop_diem(list(diem), DON, chinh), chinh)
	hai, mot = _d(dia_chi="45/6 Lê Ví Dụ, Quận 1"), _d(sdt="0900000001")
	la("chuyến của V2, mở V1", lac(hai), ["V2"])
	la("mở đúng V2", lac(hai, chinh="V2"), [])
	la("đi chung cả hai", lac(mot, hai), [])
	la("hai điểm đều của khách khác", lac(hai, _d(sdt="0900000003")), ["V2", "V3"])
	la("còn một điểm lạ: chưa kết luận", lac(hai, _d(dia_chi="99 Chỗ Lạ")), [])
	la("một điểm lạ là đơn đang mở", lac(_d(dia_chi="99 Chỗ Lạ")), [])
	la("không có điểm nào", lac(), [])


@ca("v1364 cuốc một điểm, địa chỉ khác đơn: giống tên hay số nhà thì chỉ nhắc, không giống gì thì hỏi lại, kèm đơn gần giống để nhân viên nhìn ra")
def _():
	def x(**k):
		r = cn.khop_diem([_d(**k)], DON, "V1")[0]
		return r["don"], r.get("khac"), r.get("hoi"), r["gan"]
	la("lạ hẳn", x(dia_chi="99 Chỗ Lạ"), (["V1"], 1, 1, []))
	la("trùng tên khách", x(dia_chi="99 Chỗ Lạ", ten=DON[0]["khach"]), (["V1"], 1, 0, []))
	la("giống tên khách khác", x(dia_chi="99 Chỗ Lạ", ten="Khách Hai"), (["V1"], 1, 1, ["V2"]))
	la("không có địa chỉ: không hỏi", x(), (["V1"], 0, 0, []))
	la("khớp hẳn: không có cờ", x(dia_chi=DON[0]["dia_chi"])[:3], (["V1"], None, None))
	la("số điện thoại trên ảnh đi theo", cn.khop_diem([_d(sdt="0900000001")], DON, "V1")[0]["sdt"], "0900000001")
