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
	la("designer chờ báo giá", q(D.IN_BG), ["sua_mau", "them_gia"])
	la("designer chờ duyệt giá", q(D.IN_DG), ["sua_mau", "them_gia"])
	la("designer giá đã duyệt", q(D.IN_OK), ["da_dat", "doi_gia", "sua_mau"])
	la("Thu mua chờ duyệt giá", q(D.IN_DG, "tm", tm=1), ["duyet_gia", "khong_in", "sua_mau", "them_gia"])
	la("Thu mua giá đã duyệt", q(D.IN_OK, "tm", tm=1), ["da_dat", "doi_gia", "don_mua", "khong_in", "sua_mau"])
	la("đã có đơn mua thì thôi soạn", "don_mua" in q(D.IN_OK, "tm", tm=1, don_mua="PO-GIA"), False)
	la("Marketing không duyệt giá", q(D.IN_DG, "mkt", soan=1), ["khong_in", "sua_mau", "them_gia"])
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


@ca("v1304 đơn mua soạn sẵn từ giá đã duyệt: đơn giá đã gồm thuế, ngày giao đã qua thì lấy ngày mặc định, thiếu số lượng thì nhắc")
def _soan_san():
	ncc = {"ma": "N1", "ten": "In A", "viet": "In A", "chon": []}
	r = {"so_luong": 1000, "tong": 5000000, "ngay_giao": "2027-01-05"}
	s = lambda r, hang=None: D.ban_soan(r, "Decal mẫu", hang, [{"ma": "X", "ten": "x"}], ncc, "8%", "", "2026-12-31", "2027-01-07")  # noqa: E731
	d = s(r, {"ma": "HI1", "ten": "Decal", "dvt": "Cái", "dvts": ["Cái"], "nhac_dvt": ""})
	la("đủ ô", (d["ncc"], d["ngay_can"], d["gom"], d["tong_doc"], d["thue"], d["thue_chac"]), ("N1", "2027-01-05", 1, 5000000.0, "8%", 1))
	la("dòng hàng", [d["mon"][0][k] for k in ("viet", "ma", "sl", "gia", "nhac")], ["Decal mẫu", "HI1", 1000.0, 5000.0, []])
	la("ngày giao đã qua, chưa ghi", [s(dict(r, ngay_giao=x))["ngay_can"] for x in ("2026-12-30", "2026-12-31", None)], ["2027-01-07", "2026-12-31", "2027-01-07"])
	k = s(dict(r, so_luong=0))["mon"][0]
	la("không ghi số lượng", (k["sl"], k["gia"], len(k["nhac"]), k["ma"]), (1, 5000000.0, 1, ""))


@ca("v1304 bản soạn đơn mang dấu báo giá đã duyệt: đổi giá, số lượng, nhà in, tờ báo giá hay mẫu thì khác dấu")
def _nguon():
	doc, r = {"ten": "Hộp mẫu", "loai": "In ấn", "vong": 1, "dung_cho": "Tiệm dùng"}, {"name": "G1", "nha_in": "N1", "so_luong": 1000, "tong": 5000000, "file_url": "/a"}
	n = D.dau_nguon(doc, r)
	la("cùng nguồn thì cùng dấu, kiểu số khác vẫn vậy", D.dau_nguon(dict(doc, ban_luu=9), dict(r, tong=5000000.0, ly_do="x")), n)
	la("nguồn đổi thì khác dấu", [k for k in ({"name": "G2"}, {"nha_in": "N2"}, {"so_luong": 900}, {"tong": 4000000}, {"file_url": "/b"}) if D.dau_nguon(doc, dict(r, **k)) == n], [])
	la("mẫu, mục đích đổi thì khác dấu", [k for k in ({"vong": 2}, {"dung_cho": "In để tặng"}) if D.dau_nguon(dict(doc, **k), r) == n], [])
	la("không còn giá đã duyệt", D.dau_nguon(doc, None), "")


@ca("v1304 in để tặng: brief nhận lựa chọn mới; tài khoản Kế toán đã khai thì giữ; đơn lẫn hàng tồn kho thì vẫn phải nhận")
def _in_tang():
	from vagabond import brief_thiet_ke as B, in_tang as T, ma_trung
	la("ba lựa chọn một nguồn", set(B.CHO_AI), set(D.DUNG_CHO))
	la("brief giữ In để tặng, bỏ đơn khách", [B.chuan({"loai": "In ấn", "dung_cho": x, "don_khach": "EV"})[k] for x, k in ((D.TANG, "dung_cho"), (D.TANG, "don_khach"), ("lạ", "dung_cho"))], [D.TANG, "", ""])
	tk = {"A": "6418 - A", "B": "6418 - B", "C": None}
	la("chỉ thêm chỗ trống", T.con_thieu([{"company": "A", "expense_account": "6417 - A"}, {"company": "B", "expense_account": ""}], tk), [("B", "6418 - B")])
	la("chạy lại không đổi", T.con_thieu([{"company": "A", "expense_account": "x"}, {"company": "B", "expense_account": "y"}], tk), [])
	la("đơn toàn hàng tặng", [T.tat_ca_khong_kho(x) for x in ([T.MA], [T.MA, "HI1"], [])], [True, False, False])
	la("mã cố định, không bị luật tên mã chặn", ma_trung.la_ma_he_thong(T.MA), True)


@ca("v1304 tổng đơn lệch vì làm tròn đơn giá thì vẫn khớp, lệch thật thì vẫn báo")
def _lam_tron():
	from vagabond import bao_gia_mua as bg
	mon, dong = [{"gia": 333.3333, "sl": 3000}], [{"rate": 333}]
	t = bg.lech_tron(mon, dong)
	la("phần làm tròn", 999 < t < 1001, True)
	la("999 đ là làm tròn, 5.000 đ là lệch", (bg.so_tong(999000, 1000000, t)["khop"], bg.so_tong(995000, 1000000, t)["khop"]), (1, 0))
	la("đơn giá chẵn thì vẫn chỉ cho 1 đ", bg.so_tong(1000005, 1000000, bg.lech_tron([{"gia": 1000, "sl": 1000}], [{"rate": 1000}]))["khop"], 0)


@ca("v1304 decal chỉ gần giống decal, tem, nhãn; không ra muỗng hay cây cạo")
def _decal():
	from vagabond import soat_gia_in as S
	ds = [{"ma": x, "ten": x, "ngay": ""} for x in ("Muỗng nhựa sữa", "Cây cạo bột nhựa", "Decal nhựa sữa A5", "Decal trong logo")]
	la("đúng loại", [x["ma"] for x in S.gan_giong("Decal nhựa sữa", "", ds)], ["Decal nhựa sữa A5"])


def _g(dg, sl=1000, nha="In A", ngay="2026-10-05", **x):
	return dict({"nha_in": nha, "ma_nha": "", "so_luong": sl, "tong": dg * sl, "don_gia": dg if sl else 0, "ngay": ngay}, **x)


@ca("v1304 soát báo giá in: đúng điểm bất thường, mốc thương lượng chỉ lấy giá có thật với số lượng không nhiều hơn hẳn")
def _soat():
	from vagabond import soat_gia_in as S
	HN = "2026-12-31"

	def s(g, ls=(), khac=(), **k):
		r = S.soat(g, list(ls), khac, k.get("yc", ""), k.get("han", ""), HN)
		return "".join(d["muc"] for d in r["dau"]), " ".join(d["chu"] for d in r["dau"]), r["muc_tieu"]
	m, c, t = s(_g(6960), [_g(5180)])
	la("cao hơn lần trước, cùng số lượng", (m, "34,4%" in c, "05/10/2026" in c, t), ("r", True, True, {"don_gia": 5180, "tong": 5180000, "bot": 1780000, "vi": "lan_truoc"}))
	la("ngang giá, cao dưới 5%, thấp hơn chút: không có gì đáng nói", [s(_g(x), [_g(5180)])[::2] for x in (5180, 5400, 4000)], [("", None)] * 3)
	m, c, t = s(_g(6960, 400), [_g(5180, 1000)])
	la("in ít hơn hẳn: nhắc nhẹ, không lấy giá in nhiều làm mốc", (m, "in ít hơn (400 so với 1.000 cái)" in c, t), ("w", True, None))
	m, c, t = s(_g(51800), [_g(5180)])
	la("gấp mười: nghi ghi nhầm, không đề nghị mức", (m, "gấp 10 lần" in c, t), ("r", True, None))
	la("thấp hơn một nửa: hỏi lại quy cách", (s(_g(2000), [_g(5180)])[0], "chất liệu" in s(_g(2000), [_g(5180)])[1]), ("w", True))
	m, c, t = s(_g(6000), [_g(5900, nha="In B"), _g(5000, ngay="2026-05-01"), _g(4500, ngay="2024-01-01"), _g(4000, 5000, ngay="2026-06-01")])
	la("chính nhà này từng lấy rẻ hơn; giá quá hai năm và giá in gấp năm lần không làm mốc", (m, "Chính nhà in này từng lấy 5.000 đ" in c, t["don_gia"], t["vi"]), ("r", True, 5000, "nha_nay"))
	m, c, t = s(_g(6000), [_g(5900, nha="In B"), _g(5200, nha="In C", ngay="2026-05-01")])
	la("nhà khác từng rẻ hơn", (m, t["vi"], "In C" in c), ("w", "tung_dat", True))
	m, c, t = s(_g(6000), (), [_g(5000, nha="In B", ngay="")])
	la("nhà khác đang báo rẻ hơn", (m, t["vi"], t["bot"]), ("w", "bao_gia_khac", 1000000))
	la("nhà khác rẻ vì in nhiều hơn hẳn thì thôi", s(_g(6000), (), [_g(5000, 3000, "In B")])[::2], ("", None))
	la("chưa có gì để so", "hỏi thêm một nhà in" in s(_g(6000))[1], True)
	la("thiếu số lượng", "không ghi số lượng" in s(_g(6000, 0, tong=5), [_g(5180)])[1], True)
	du = [_g(6000, nha="In B")]
	la("số lượng lệch yêu cầu; nhiều mẫu cùng số thì không lệch", [s(_g(6000, x), (), du, yc="giấy 300, 1.000 hộp")[0] for x in (1000, 6000, 1500, 500)], ["", "", "w", "w"])
	la("đọc số lượng", [S.so_yeu_cau(x) for x in ("6x12cm, sl:200 mỗi file", "decal sữa", "Tổng 300 bộ, giấy từ 300 gsm", "100 hộp, 200 túi", "")], [200, None, 300, None, None])
	la("ghi chú chưa gồm", [s(_g(6000, ghi_chu=x), (), du)[0] for x in ("Chưa gồm phí giao", "giá chưa VAT", "không bao gồm khuôn bế", "đã gồm thuế, giao tận nơi", "")], ["w", "w", "w", "", ""])
	la("hẹn giao trễ", [s(_g(6000, ngay_giao=x), (), du, han="2027-01-10")[0] for x in ("2027-01-11", "2027-01-10", "")], ["w", "", ""])
	la("điểm nặng đứng đầu, vào tin báo", S.cau_tin(S.soat(_g(6960, ghi_chu="chưa gồm phí giao"), [_g(5180)], (), "", "", HN))[:25], "Đơn giá cao hơn lần trước")
	la("không có gì thì tin không thêm chữ", S.cau_tin({"dau": []}), "")
	dau = [d for g, ls, khac in ((_g(6960, ghi_chu="chưa gồm phí giao", ngay_giao="2027-02-01"), [_g(5180), _g(4000, ngay="2026-05-01")], [_g(4500, nha="In B")]), (_g(51800), [_g(5180)], ()), (_g(2000), [_g(5180)], ()), (_g(5000), [], ()))
		for d in S.soat(g, ls, khac, "in 700 cái", "2027-01-10", HN)["dau"]]
	la("điểm nào cũng có câu tóm tắt ngắn, vừa một dòng trên điện thoại", ([d["ngan"] for d in dau if not 5 < len(d["ngan"]) <= 32], len(dau) > 6), ([], True))


@ca("v1304 đổi mẫu thì mọi giá của mẫu cũ thôi dùng, kể cả Không chọn và Chưa đồng ý")
def _mau_cu():
	from types import SimpleNamespace as N
	from vagabond import dat_in as D
	ds = [N(trang_thai=t, ly_do=l) for t, l in ((D.BG_CHO, ""), (D.BG_DUYET, None), (D.BG_KHONG, ""), (D.BG_CHE, "Giá cao"), (D.BG_THAY, "Nhà in gửi lại"))]
	D.het_mau_cu(ds, "Kích thước A4")
	la("trạng thái", {x.trang_thai for x in ds}, {D.BG_THAY})
	la("lý do cũ còn đọc được", [x.ly_do for x in ds], ["Mẫu đã đổi: Kích thước A4"] * 3 + ["%s: Giá cao; Mẫu đã đổi: Kích thước A4" % D.BG_CHE, "Nhà in gửi lại"])


@ca("v1304 hàng gần giống: phải cùng loại vật, cùng kích thước dù ghi cm hay mm, hoặc chung từ riêng")
def _gan():
	from vagabond import soat_gia_in as S
	ds = [{"ten": "Túi Giấy Kraft Trắng 2 Bánh 280x230x125 mm, Kraft trắng 180gsm", "ngay": "2026-03-01"}, {"ten": "Túi Giấy Kraft Trắng 1 Bánh 280x140x125 mm", "ngay": "2026-04-01"},
		{"ten": "Hộp Bánh 280x230x125 mm", "ngay": "2026-05-01"}, {"ten": "Nhãn bánh nhẹ", "kho": "6x12cm", "ngay": "2026-06-01"}, {"ten": "Tem niêm phong", "kho": "120 x 60 mm", "ngay": "2026-07-01"}]
	ten = lambda *a: [x["ten"][:18] for x in S.gan_giong(*a)]
	la("kích thước", S.kich_thuoc("6x12cm; 280 x 230 x 125 mm; 24 x 9,5 x 28 cm"), [(60, 120), (125, 230, 280), (95, 240, 280)])
	la("đúng cỡ đứng đầu, không lẫn hộp với túi", ten("Túi giấy 2 bánh", "Hộp 28 x 23 x 12.5 cm", ds), ["Túi Giấy Kraft Trắ"])
	la("nhãn và tem là một loại", ten("in nhãn bánh nhẹ", "6x12cm, sl:200 mỗi file", ds), ["Nhãn bánh nhẹ", "Tem niêm phong"])
	la("không rõ loại vật, không có gì chung thì không đoán", (ten("Voucher xuân", "A5", ds), ten("Hộp trà", "9 x 9 x 9 cm", ds)), ([], []))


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
	LOI = "The Vagabond nhờ báo giá in: Hộp mẫu.\nQuy cách, file in và chỗ gửi giá ở link này:\nhttps://s.example/bao-gia-in/k7"
	la("xong thì chép ngay lời nhắn có link", k["gui_xong"], [{"ma": "BTK-1", "ban_luu": 5, "chat_lieu": "giấy 300, 1.000 hộp", "loi": "cán mờ, bế"},
		[LOI], False, True])
	la("Đổi file, kích thước gửi đúng bản, câu hỏi nói link giữ nguyên", (k["sua_mau"], "Link đã gửi nhà in giữ nguyên" in k["sua_hoi"], "Báo giá theo mẫu cũ thôi dùng" in k["sua_hoi"]),
		({"ly_do": "20 x 12 cm", "ma": "BTK-1", "ban_luu": 5}, True, True))
	la("đang sửa mẫu: người giao tự sửa yêu cầu, designer được nhắc nhờ người giao; không ghi là bị trả lại", k["sua_man"], [[True, False, False], [False, True, False]])
	la("ghi rõ ai duyệt giá, Kế toán chỉ thanh toán", k["ai_duyet"], [[True, False, True], [False, True, True]])
	la("soát giá: có điểm đỏ, mức nên đề nghị, lịch sử; designer không thấy", k["soat"], [[True, True, True, True], [False] * 4])
	la("tóm tắt một dòng, chi tiết thu gọn, danh sách để đọc nằm dưới hàng nút", k["soat_gon"], [True] * 3)
	la("lời thương lượng không nêu tên nhà khác", k["tra_gia"], "The Vagabond đã nhận báo giá Hộp mẫu: 1.000 cái, tổng 6.960.000 đ, tức 6.960 đ một cái.\nThe Vagabond đang có mức giá khác cho cùng quy cách là 5.180 đ một cái.\nNhờ Quý đơn vị xem lại giúp mức tổng 5.180.000 đ, đã gồm thuế. Trân trọng cảm ơn.")
	la("chọn hàng gần giống để so giá", k["gan_ma"], {"ma": "BTK-1", "ban_luu": 5, "ma_hang": "BP-1"})
	la("soát hỏng vẫn duyệt được", k["soat_loi"], [True, True])
	la("máy không có bảng chia sẻ thì không hiện nút, nút chép vẫn còn", k["share_khong"], [False, True])
	la("Chia sẻ link đưa đúng lời nhắn; người dùng đóng bảng thì thôi, hỏng thì chép", k["share"], [[LOI], [LOI, LOI], [LOI, LOI, LOI], [0, 0, 1]])
	la("in lại mẫu của đơn khách thì hỏi đơn lần này, không mang đơn cũ", k["in_lai_khach"], [["In cho đơn khách", "EV-MOI", "500 thiệp"], ["Tiệm dùng", "", "500 thiệp"]])
	la("in lại gửi hỏng rồi gửi lại cùng một khoá", k["in_lai"], [2, True, "2.000 hộp"])
	la("Soạn đơn mua mở thẳng bản soạn từ giá đã duyệt, không đọc lại tờ giấy", k["don"], [1, 0, "BTK-1"])
	la("chưa có mã thì mở màn danh mục điền sẵn", k["don_tao_ma"], ["Văn phòng phẩm", "nvl", "Hộp mẫu", "A5", True])
	la("tạo mã xong quay lại đơn với mã mới", k["don_ma_moi"], ["VVPP-MOI", True, None])
	la("thêm mặt hàng: dòng trống, chưa có giá", k["don_them"], [2, 1, None])
	la("bản soạn cất tạm còn nhớ việc in", k["don_nhap"], ["BTK-1", 1, True])
	la("một lần bấm: lưu kèm brief, máy chủ tự lấy tệp, xác nhận luôn, không hỏi thêm", k["don_luu"], ["BTK-1", [], ["PO-GIA"], 0])
	la("mọi đường lưu đều gửi dấu báo giá, kể cả sau khi đọc từng dòng, cất rồi mở lại", k["don_nguon"], ["NG1", "NG1", "NG1", "NG1"])
	la("duyệt giá xong mở đơn cho Thu mua, giám đốc thì không", k["duyet_mo"], [[1, True], [0, False]])
	la("mục đích in trên đơn mua, hoá đơn", k["vin"], ["", True])
	la("Lưu nháp chỉ lưu, không xác nhận", k["don_chi_nhap"], [2, 1])
	la("nút Hàng để tặng chỉ hiện khi chưa có mã và có mã chung; chọn rồi thì nói không nhập kho", (k["tang"], k["la_tang"]), ([True] * 4, [True, False, False]))
	la("lệch do làm tròn đơn giá thì nói rõ", k["tron"], [True, False])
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
	la("đúng các ô công khai", sorted(x), ["chat_lieu", "dau", "han", "kho", "loai", "loi", "ma", "nhan", "ten", "tep"])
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
	s = dict(d, trang_thai=B.TT_SUA, in_tt=D.IN_BG)
	la("đang sửa mẫu: link còn mở ở mọi bước sửa, chỉ hiện tên, không phát tệp cũ, không nhận giá",
		([mo(trang_thai=t, in_tt=D.IN_BG) for t in B.TT_MO], T.cong_khai(s), T.tep_in(s), T.nhan_gia(s)), ([True] * len(B.TT_MO), {"ten": d["ten"], "sua": 1}, [], False))
	h = T.dung_html(T.cong_khai(s))
	la("trang nói đang cập nhật, không còn quy cách hay ô gửi giá", (T.CAU_SUA in h, [k for k in ("A5", "giấy 300", 'id="tong"', "BIMAT", "<b>mẫu") if k in h]), (True, []))
	la("brief chưa duyệt mẫu lần nào thì không mở", mo(trang_thai=B.TT_SUA, in_tt=""), False)
	la("dấu trang đổi khi đổi file, kích thước, chất liệu, lưu ý; giữ nguyên khi chỉ có báo giá hay gia hạn", [T.dau_trang(dict(d, **k)) == x["dau"] for k in
		({"vong": 3}, {"co_khac": "A4"}, {"chat_lieu": "giấy 250"}, {"link_loi": ""}, {"in_tt": D.IN_BG, "link_het": "2027-02-01", "ban_luu": 9})], [False] * 4 + [True])
	la("trang mang đúng dấu", 'data-ban="%s"' % x["dau"] in T.dung_html(x), True)
	import re
	tep = lambda **k: re.findall(r'(?:href|src)="(/bao-gia-in/[^"]+)"', T.dung_html(T.cong_khai(dict(d, **k))))  # noqa: E731
	cu, moi = tep(), tep(vong=3, tep=[dict(t, vong=3) for t in d["tep"]])
	la("đổi mẫu thì mọi địa chỉ tệp trên trang đổi theo, không lấy lại file cũ trình duyệt đang giữ", (len(set(cu)), len(set(moi)) >= 2, set(cu) & set(moi)), (2, True, set()))
	la("chưa đổi mẫu thì địa chỉ giữ nguyên, máy chủ vẫn đọc đúng tệp", (tep(link_het="2027-02-01") == cu, T.tach_duong(cu[0].split("?")[0])), (True, (ma, 1)))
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
