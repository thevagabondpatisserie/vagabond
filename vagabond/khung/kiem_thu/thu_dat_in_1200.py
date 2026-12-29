"""v1200 Đặt in: phép thuần và màn /bep chạy thật trong node (dữ liệu giả)."""
import json
import os
import subprocess

from vagabond import brief_thiet_ke as B
from vagabond import dat_in as D
from vagabond.khung.kiem_thu.nen import ca, dung, la


def _b(tt="", **x):
	return dict({"loai": B.L_BAO_BI, "trang_thai": B.TT_XONG, "in_tt": tt, "nguoi_lam": "ds", "don_mua": ""}, **x)


@ca("v1200 ai làm được gì ở từng bước in; designer không có nút duyệt giá")
def _quyen():
	def q(tt, user="ds", soan=0, tm=0, gd=0, **x):
		return sorted(k for k, v in D.quyen(_b(tt, **x), user, soan, tm, gd).items() if v)
	la("designer chờ báo giá", q(D.IN_BG), ["them_gia"])
	la("designer chờ duyệt giá", q(D.IN_DG), ["them_gia"])
	la("designer giá đã duyệt", q(D.IN_OK), ["da_dat", "doi_gia"])
	la("Thu mua chờ duyệt giá", q(D.IN_DG, "tm", tm=1), ["duyet_gia", "khong_in", "them_gia"])
	la("Thu mua giá đã duyệt", q(D.IN_OK, "tm", tm=1), ["da_dat", "doi_gia", "don_mua", "khong_in"])
	la("đã có đơn mua thì thôi soạn", "don_mua" in q(D.IN_OK, "tm", tm=1, don_mua="PO-GIA"), False)
	la("Marketing không duyệt giá", q(D.IN_DG, "mkt", soan=1), ["khong_in", "them_gia"])
	la("giám đốc duyệt giá", "duyet_gia" in q(D.IN_DG, "gd", gd=1), True)
	la("đã đặt in chỉ còn in lại", q(D.IN_XONG, "mkt", soan=1), ["in_lai"])
	la("người ngoài không làm được gì", [q(t, "khac") for t in D.IN_TT], [[]] * 5)
	la("brief đã duyệt trước bản này", D.buoc(_b(None)), D.IN_BG)
	for x in ({"loai": B.L_MXH}, {"trang_thai": B.TT_DUYET}, {"trang_thai": B.TT_HUY}):
		la("không có bước in", (D.buoc(_b(D.IN_DG, **x)), q(D.IN_DG, "gd", gd=1, soan=1, tm=1, **x)), ("", []))


@ca("v1200 Thu mua xem mọi brief in, không xem brief mạng xã hội, chỉ sửa brief in do mình lập")
def _xem():
	def q(loai, giao="mkt", tt=B.TT_LAM):
		r = B.quyen({"trang_thai": tt, "nguoi_lam": "ds", "nguoi_giao": giao, "loai": loai}, "tm", 0, 0, 0, tm=True)
		return sorted(k for k, v in r.items() if v)
	la("mạng xã hội, video", (q(B.L_MXH, "tm"), q(B.L_VIDEO)), ([], []))
	la("in ấn người khác giao", q(B.L_IN), ["xem"])
	la("in ấn mình giao", q(B.L_IN, "tm"), ["huy", "sua", "xem"])
	la("Thu mua không duyệt mẫu", q(B.L_IN, "tm", B.TT_DUYET), ["huy", "xem"])


@ca("v1200 báo giá: số tiền, số lượng, so lần trước, hoá đơn khớp")
def _so():
	la("đủ", D.chuan_gia({"ten_nha_in": " In  Mẫu ", "tong": "6.960.000", "so_luong": "1.000", "ngay_giao": "2027-01-05"}),
		({"nha_in": None, "ten_nha_in": "In Mẫu", "so_luong": 1000.0, "tong": 6960000.0, "ngay_giao": "2027-01-05", "ghi_chu": ""}, ""))
	loi = [D.chuan_gia(x)[1] for x in ({"tong": 1}, {"nha_in": "A"}, {"nha_in": "A", "tong": 0}, {"nha_in": "A", "tong": -5}, {"nha_in": "A", "tong": 10 ** 12}, {"nha_in": "A", "tong": 5, "so_luong": "abc"}, None)]
	la("câu thiếu", [x[:10] for x in loi], ["Chọn nhà i", "Ghi tổng t", "Ghi tổng t", "Ghi tổng t", "Ghi tổng t", "Số lượng i", "Chọn nhà i"])
	la("số lượng 0 là không ghi", D.chuan_gia({"nha_in": "A", "tong": 5, "so_luong": 0})[1], "")
	la("đơn giá", (D.don_gia(6960000, 1000), D.don_gia(5, 0), D.don_gia(0, 5)), (6960, 0, 0))
	la("so lần trước", (D.so_lan_truoc(6960, 5180), D.so_lan_truoc(5180, 5180), D.so_lan_truoc(90, 100), D.so_lan_truoc(5, 0)), (34.4, 0.0, -10.0, None))
	hd = [{"name": "A", "tong": 100000}, {"name": "B", "tong": 200000}]
	la("khớp đúng một tờ", [x["name"] for x in D.khop_hoa_don(hd, 100001)], ["A"])
	la("hai tờ cùng tiền thì không đoán", D.khop_hoa_don(hd + [{"name": "C", "tong": 100000}], 100000), [])


@ca("v1200 bản đọc báo giá rút về đúng ô, chỗ máy tự cộng có câu nhắc")
def _doc():
	mot = {"ncc": "NCC1", "ten_ncc": "In Mẫu", "tong_doc": 1080000, "ngay_can": "2027-01-05", "thue": "8%", "mon": [{"viet": "Hộp", "sl": 100, "gia": 10000, "ma": "M1"}]}
	r = D.gon_doc(mot)
	la("một dòng", (r["nha_in"], r["so_luong"], r["tong"], r["ma_hang"], r["nhac"]), ("NCC1", 100, 1080000, "M1", []))
	r = D.gon_doc(dict(mot, tong_doc=None))
	la("không ghi tổng: cộng cả thuế, có nhắc", (r["tong"], len(r["nhac"])), (1080000, 1))
	la("giá đã gồm thuế thì không cộng nữa", D.gon_doc(dict(mot, tong_doc=None, gom=1))["tong"], 1000000)
	r = D.gon_doc(dict(mot, tong_doc=None, thue="Chưa chọn", ncc="", ten_ncc="", ncc_viet="In Lạ", mon=mot["mon"] * 2))
	la("hai dòng, chưa rõ thuế, nhà lạ", (r["tong"], r["so_luong"], r["ma_hang"], r["ten_nha_in"], len(r["nhac"]), "chưa có thuế" in r["nhac"][0]), (2000000, 0, "", "In Lạ", 3, True))
	la("rỗng", D.gon_doc(None)["tong"], 0)


@ca("v1200 màn Đặt in chạy thật: ghi báo giá, máy đọc không thay chữ đã gõ, duyệt, trả giá, in lại, soạn đơn mua")
def _man():
	goc = os.path.dirname(os.path.abspath(__file__))
	r = subprocess.run(["node", os.path.join(goc, "hanh_vi", "dat_in_1200.js")], capture_output=True, timeout=60)
	la("node chạy được: " + r.stderr.decode("utf-8")[-600:], r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8"))
	la("so lần trước", k["lech"], ["cao hơn lần trước 34,4%", "thấp hơn lần trước 5%", "bằng lần trước", ""])
	la("designer: có Ghi báo giá, không có Duyệt giá", k["ds"], [True, False, False])
	la("gửi báo giá đúng số, đúng bản, bấm hai lần một lượt", k["gui"], {"so": 1, "ban_luu": 5, "tep": "F1", "du": {"nha_in": "NCC-MAU", "ten_nha_in": "", "so_luong": 1000, "tong": 7000000, "ngay_giao": "2027-01-05", "ghi_chu": "", "ma_hang": "M1"}})
	la("gửi hỏng thì số đã gõ còn nguyên", k["con"], "7000000")
	la("Thu mua: một báo giá thì duyệt thẳng", k["duyet"], {"ma": "BTK-1", "ban_luu": 5, "dong": "G1"})
	la("hỏi trước khi duyệt có phần trăm", "cao hơn lần trước 34,4%" in k["hoi"], True)
	la("nhiều báo giá thì chọn nhà", k["duyet2"], "G2")
	la("chưa đồng ý kèm lý do", k["che"], "cao quá")
	la("Gửi nhà in điền sẵn chất liệu và lưu ý của brief", k["gui_mo"], ["1.000 hộp", "cán mờ"])
	la("thiếu chất liệu thì không gửi, gửi hỏng không mất chữ", (k["gui_thieu"], k["gui_giu"]), (0, {"cl": "giấy 300, 1.000 hộp", "qc": "cán mờ, bế"}))
	la("xong thì chép ngay lời nhắn có link", k["gui_xong"], [{"ma": "BTK-1", "ban_luu": 5, "chat_lieu": "giấy 300, 1.000 hộp", "loi": "cán mờ, bế"},
		["The Vagabond nhờ báo giá in: Hộp mẫu.\nQuy cách, file in và chỗ gửi giá ở link này:\nhttps://s.example/bao-gia-in/k7"], False, True])
	la("in lại mẫu của đơn khách thì hỏi đơn lần này, không mang đơn cũ", k["in_lai_khach"], [["In cho đơn khách", "EV-MOI", "500 thiệp"], ["Tiệm dùng", "", "500 thiệp"]])
	la("in lại gửi hỏng rồi gửi lại cùng một khoá", k["in_lai"], [2, True, "2.000 hộp"])
	la("soạn đơn mua mang mã brief", k["don"], ["/private/files/bg.pdf", "BTK-1"])
	la("lưu đơn gửi kèm brief", k["don_luu"], "BTK-1")
	la("form của Thu mua chỉ có hai loại in", k["loai_tm"], ["Bao bì", "In ấn"])
	la("in ấn thiếu In cho ai, thiếu file in", k["thieu"], ["In cho ai", "File in"])
	dung("đơn khách có câu nhắc hoá đơn", k["nhac_khach"])
	la("brief mạng xã hội không có khối Đặt in", k["mxh"], False)


@ca("v1200 link gửi nhà in: chỉ đúng tên miền supplier và đúng dạng mã, trang chỉ có ô được phép, chữ gõ vào không thành mã chạy")
def _link_nha_in():
	from vagabond import brief_thiet_ke as B, dat_in as D, ten_mien as M, trang_nha_in_thuan as T
	ma, S = "k7m2xq9pabcd", M.MIEN_NCC
	la("đường của link", [T.tach_duong(x) for x in ("/bao-gia-in/" + ma, "bao-gia-in/%s/2/" % ma, "/bao-gia-in/", "/bao-gia-in/ngan", "/bao-gia-in/%s/../x" % ma, "/bao-gia-in/%s/a" % ma, "/x/bao-gia-in/" + ma)],
		[(ma, None), (ma, 2), None, None, None, None, None])
	la("supplier cho qua link và cửa gửi giá", [M.chuyen_mien_ns(S, x) for x in ("/bao-gia-in/" + ma, "/bao-gia-in/%s/1" % ma, "/api/method/vagabond.trang_nha_in.gui_gia")], [""] * 3)
	la("đường khác vẫn về trang chính", [M.chuyen_mien_ns(S, x) for x in ("/bao-gia-in", "/bao-gia-in/sai", "/api/method/vagabond.dat_in.them_gia", "/app")] + [M.chuyen_mien_ns(S, "/bao-gia-in/" + ma, "login"), M.chuyen_mien_ns(M.MIEN_NS, "/bao-gia-in/" + ma)], ["/"] * 6)
	d = {"ten": "Túi <b>mẫu</b> {{THAN}}", "loai": B.L_IN, "trang_thai": B.TT_XONG, "in_tt": D.IN_DG, "co_khac": "A5", "chat_lieu": "giấy 300", "link_loi": "cán mờ<script>", "han": "2027-01-10", "vong": 2,
		"link_ma": ma, "link_het": "2027-01-20 10:00:00", "muc_dich": "BIMAT-mục đích", "don_khach": "BIMAT-đơn", "luu_y": "BIMAT-lưu ý", "chu_bat_buoc": "BIMAT-chữ", "nguoi_lam": "BIMAT@x.invalid", "in_ly_do": "BIMAT-lý do",
		"bao_gia": [{"ten_nha_in": "BIMAT nhà khác", "tong": 987654}],
		"tep": [{"vong": 0, "ten_tep": "BIMAT-mau.png", "file_url": "/private/files/a.png"}, {"vong": 1, "ten_tep": "BIMAT-cu.png", "file_url": "/private/files/b.png"},
			{"vong": 2, "ten_tep": "in\"x.pdf", "file_url": "/private/files/BIMAT.pdf"}, {"vong": 2, "ten_tep": "xem.png", "file_url": "/private/files/BIMAT.png"}, {"vong": 2, "link": "javascript:alert(1)"}, {"vong": 2, "link": "https://drive.example/a"}]}
	x = T.cong_khai(d)
	la("đúng các ô công khai", sorted(x), ["chat_lieu", "han", "kho", "loai", "loi", "ma", "nhan", "ten", "tep"])
	la("chỉ tệp bản đã duyệt, giữ số thứ tự để tải đúng tệp, bỏ link lạ", [(t["so"], t["anh"], t["link"]) for t in x["tep"]], [(1, False, ""), (2, True, ""), (4, False, "https://drive.example/a")])
	h = T.dung_html(x)
	la("không lộ gì ngoài các ô đó", [k for k in ("BIMAT", "987654", "/private/") if k in h], [])
	la("chữ gõ vào được thoát hết", [k for k in ("<b>mẫu", "mờ<script>", 'in"x') if k in h], [])
	la("có đủ thứ nhà in cần", [k for k in ("A5", "giấy 300", "cán mờ", "10/01/2027", "/bao-gia-in/%s/1" % ma, "/bao-gia-in/%s/2" % ma, 'id="tong"') if k not in h], [])
	mo = lambda **k: T.con_mo(dict(d, **k), "2026-12-30 09:00:00")
	la("còn mở", (mo(), mo(in_tt=D.IN_OK), mo(in_tt=D.IN_XONG)), (True, True, True))
	la("thôi mở: hết hạn, đã tắt, không in, brief huỷ", (mo(link_het="2026-12-30 08:59:59"), mo(link_het=None), mo(link_ma=""), mo(in_tt=D.IN_THOI), mo(trang_thai=B.TT_HUY)), (False,) * 5)
	la("chỉ nhận giá trước khi duyệt", [T.nhan_gia(dict(d, in_tt=t)) for t in D.IN_TT], [True, True, False, False, False])
	la("đã chọn giá thì bỏ ô gửi", 'id="tong"' in T.dung_html(T.cong_khai(dict(d, in_tt=D.IN_OK))), False)
	la("link hỏng nói rõ cách lấy link mới", "nhận link mới" in T.dung_html(None), True)
	la("tên tệp tải xuống sạch", T.ten_tep_an_toan('a"\r\nX: 1/b.pdf'), "a X: 1 b.pdf")


@ca("v1200 cửa đọc chuẩn: người chỉ có vai Thu mua đọc brief Bao bì, In ấn và brief của chính mình; người khác theo vai như cũ")
def _cua_doc():
	from unittest import mock

	from vagabond import brief_thiet_ke as B

	def doc(vai, loai, lam="ds"):
		with mock.patch.object(B, "_vai", lambda user=None: set(vai)):
			return B.co_quyen_doc({"loai": loai, "nguoi_lam": lam}, user="tm")
	for vai in (["Thu mua"], ["Purchase User"], ["Purchase Manager", "Employee"]):
		la("%s" % vai, [doc(vai, x) for x in B.LOAI], [x in B.LOAI_IN for x in B.LOAI])
	la("brief giao cho chính mình", doc(["Thu mua"], B.L_MXH, "tm"), True)
	la("kiêm Marketing, giám đốc, quản trị, hay không phải Thu mua thì hook không thu hẹp",
		[doc(v, B.L_MXH) for v in (["Thu mua", "Marketing"], ["Thu mua", "Giám đốc"], ["Purchase User", "System Manager"], ["Employee"])], [True] * 4)
