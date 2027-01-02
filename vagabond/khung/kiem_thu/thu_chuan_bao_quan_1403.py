# -*- coding: utf-8 -*-
"""v1403: chuẩn chung bảo quản, hạn dùng, dị ứng cho mọi bánh (anh Việt 02/01/2027).

Giữ các bẫy: thiếu dữ liệu mà lại nói "không có dị ứng"; chuẩn ghi đè phần người đã chọn; trang khách mất lời
dặn có rượu, có cà phê Marketing đã viết; tem 62 mm cắt mất nhóm dị ứng vì chữ trong ngoặc dài."""
from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()
from vagabond import an_toan_mon as A  # noqa: E402
from vagabond import chuan_bao_quan as C  # noqa: E402

DU = {"co": ["gluten", "trung", "sua"], "chua_gan": [], "co_cong_thuc": 1, "la": [{"ten": "Bột mì mẫu"}]}


@ca("v1403: mỗi loại bánh vào đúng dòng chuẩn, hàng không ăn hay hàng mùa cũ thì không đoán")
def _loai():
	for ten, nhom, loai in (
		("Bánh Ổ Mẫu, size 16cm", "Bánh ổ sinh nhật", "lanh"), ("Slice Mẫu Cheesecake", "Bánh lạnh", "lanh"),
		("Bánh Basque 18, Quán Mẫu", "Bánh Wholesale", "lanh"), ("Bánh Mẫu Buche", "Hộp bánh theo mùa", "lanh"),
		("Bánh Croissant Nhân Kem Matcha, Full size", "Bánh nướng", "dong_nhan"), ("Bánh Mì Pate Nấm", "Bánh nướng", "dong_nhan"),
		("Croissant Loaf Lạp xưởng", "Bánh nướng", "dong_nhan"), ("Bánh Plain Croissant, Mini size", "Bánh nướng", "dong"), ("Bánh Triple Chocolatine", "Bánh nướng", "dong"),
		("Bánh Mì Bơ Muối, Bánh 50gr", "Bánh nướng", "nuong"), ("Bánh Canelé", "Bánh khô", "canele"), ("Bánh Palmier, SET 2 cái", "Bánh nướng", "nuong"), ("Bánh Palmier, Hũ 130 gram", "Hộp bánh theo mùa", "kho"),
		("Madeleine Banana", "Bánh khô", "bong_lan"), ("Madeleine Nhân Kem Trứng Muối", "Bánh khô", "dong_nhan"),
		("Biscotti Cocoa, Hũ 200 gr", "Bánh khô", "kho"), ("Cookie Que Phô Mai Custard, Hũ 90 gr", "Bánh khô", "kho"),
		("Bánh Classic Panettone", "Hộp bánh theo mùa", "panettone"), ("Hũ sốt panettone", "Topping cho món bánh", "sot"),
		("Bánh Xoài Me, 35gr", "Hộp bánh theo mùa", "banh_tet"), ("Bánh trung thu Mẫu", "Hộp bánh theo mùa", None),
		("Bánh Mini Panettone, năm 2025", "Hộp bánh theo mùa", None), ("Chọn bánh màu Đỏ, Size 12 cm", "Topping cho món bánh", None),
		("Trà sữa mẫu", "Trà", None)):
		la(ten, C.phan_loai(ten, nhom), loai)


@ca("v1403: mọi dòng chuẩn đều qua được cửa ghi và đủ phần khách cần đọc; đúng số anh Việt chốt 27/12/2026 và 02/01/2027")
def _chuan_hop_le():
	for ma, (ten, khung) in C.CHUAN.items():
		tt = A.chuan_hoa(dict(khung, chuan=1))
		la("%s đủ phần" % ten, (A.thieu_cho_khach(tt, DU), A.thieu(tt, DU["co"], [])), ([], []))
		dung("%s giữ dấu chuẩn" % ten, tt["chuan"] == 1)
	la("số giờ, cách giữ", {k: (C.CHUAN[k][1]["bao_quan"], C.CHUAN[k][1]["chang"]["chinh"] // 24) for k in ("lanh", "dong_nhan", "dong", "canele", "kho")},
		{"lanh": ("mat", 3), "dong_nhan": ("dong", 30), "dong": ("dong", 30), "canele": ("phong", 2), "kho": ("hop_kin", 45)})
	chu = A.chu_bao_quan_khach(A.chuan_hoa(C.CHUAN["dong_nhan"][1]))
	dung("khách đọc cách giữ đông và nướng lại, không bị cắt chữ", chu.startswith("Bảo quản ngăn đông") and "không cấp đông lại." in chu and "tủ mát" not in chu)
	dung("không có dấu khi người tự chọn", "chuan" not in A.chuan_hoa({"moc": "ra_lo"}))


@ca("v1403: công thức đủ nhãn thì theo công thức; thiếu công thức hay thiếu nhãn thì nhận dư, không bao giờ nói không có")
def _di_ung():
	la("đủ nhãn không thêm phần xác nhận", "co_xn" in C.soan("Bánh Ổ Mẫu", "Bánh ổ sinh nhật", DU), False)
	tt = C.soan("Bánh Ổ Mẫu", "Bánh ổ sinh nhật", {"co": [], "chua_gan": [{"ten": "Bánh Ổ Mẫu"}], "la": [], "co_cong_thuc": 0}, "Almond Biscuit, Yogurt Cream")
	la("chưa có công thức: nền bánh cộng thành phần", tt["co_xn"], ["gluten", "trung", "sua", "hanh_nhan"])
	tt = C.soan("Bánh Ổ Mẫu", "Bánh ổ sinh nhật", dict(DU, chua_gan=[{"ten": "Hạt điều rang"}]))
	dung("nguyên liệu mới chưa gắn nhãn vẫn được tính theo tên", "hat_dieu" in tt["co_xn"])
	la("sốt không biết gì thì không đoán", C.soan("Hũ sốt mẫu", "Topping cho món bánh", {"co": [], "chua_gan": [], "la": [], "co_cong_thuc": 0}), None)
	tt = C.soan("Bánh Ổ Mẫu", "Bánh ổ sinh nhật", DU, khai=["oc_cho"], han_khai=24)
	la("người đề xuất khai thì không bỏ sót, hạn lấy số ngắn hơn", (tt["co_xn"], tt["chang"]["chinh"]), (["oc_cho"], 24))
	la("phiếu khai tủ đông, khai nhiệt độ phòng", [C.soan("Bánh Ổ Mẫu", "Bánh ổ sinh nhật", DU, bq_khai=b)["bao_quan"] for b in ("dong", "phong")], ["dong", "mat"])
	tt = A.chuan_hoa(C.soan("Bánh Croissant Mẫu", "Bánh nướng", DU, han_khai=36, bq_khai="mat", moc_khai="hoan_thien"))
	la("người khai đủ số giờ và cách giữ thì theo người, không kéo theo lời dặn tủ đông", (tt["moc"], tt["bao_quan"], tt["chang"]["chinh"], tt["chang"]["trung_bay"], tt["khac"]), ("hoan_thien", "mat", 36, None, {}))
	la("khai mỗi cách giữ thì không lấy 30 ngày đem ra tủ mát", C.soan("Bánh Croissant Mẫu", "Bánh nướng", DU, bq_khai="mat")["bao_quan"], "dong")
	la("phần đề xuất trên phiếu", (C.de_xuat("Bánh Canelé Mẫu", "Bánh khô"), C.de_xuat("Trà mẫu", "Trà")), ({"ten": "Canelé", "moc_han": "ra_lo", "bao_quan": "phong", "han_gio": 48, "chuan": 1}, None))
	la("khai dài hơn chuẩn mà chưa nói cách giữ thì theo chuẩn", C.soan("Bánh Ổ Mẫu", "Bánh ổ sinh nhật", DU, han_khai=96)["chang"]["chinh"], 72)
	tt = C.soan("Bánh Ổ Mẫu", "Bánh ổ sinh nhật", dict(DU, la=[{"ten": "Rượu rum trắng"}, {"ten": "Gelatin bột"}]))
	la("rượu, gelatin theo công thức", tt["an_kieng"], ["ruou", "gelatin"])
	# Công thức duyệt sau có thêm nhóm: món theo chuẩn không quay lại đòi Bếp đối chiếu, khách đọc đủ cả hai.
	t2 = A.chuan_hoa(dict(tt, co_xn=["sua"]))
	la("không đòi Bếp", A.thieu_cho_khach(t2, DU), [])
	la("khách đọc gộp", A.co_cho_khach(t2, DU), ["gluten", "trung", "sua"])
	la("Bếp tự khai thì vẫn đòi đối chiếu", A.thieu_cho_khach(A.chuan_hoa({"moc": "ra_lo", "bao_quan": "phong", "chang": {"chinh": 24}, "co_xn": ["sua"]}), DU), ["đối chiếu dị ứng với công thức"])


@ca("v1403: màn gửi trả nguyên bản chuẩn thì vẫn theo chuẩn; người đổi một ô thì hệ thống thôi ghi đè")
def _nguoi_luu():
	cu = A.chuan_hoa(C.soan("Bánh Ổ Mẫu", "Bánh ổ sinh nhật", dict(DU, co_cong_thuc=0)))
	gui = {k: v for k, v in cu.items() if k != "co_xn"}
	la("lưu không đổi", A.nguoi_luu(cu, gui), cu)
	doi = dict(gui, chang=dict(gui["chang"], chinh=60))
	la("đổi số giờ", ("chuan" in A.nguoi_luu(cu, doi), A.nguoi_luu(cu, doi)["chang"]["chinh"]), (False, 60))
	la("món người đã chọn không được gắn dấu", "chuan" in A.nguoi_luu(A.chuan_hoa({"moc": "ra_lo"}), gui), False)


@ca("v1403: số giờ gõ ở ô cũ trên Desk không bị ghi đè, ô cũ đang giữ lạnh không bị nới ra nhiệt độ phòng (Codex #1481)")
def _o_cu():
	moi = A.chuan_hoa(C.soan("Bánh Ổ Mẫu", "Bánh ổ sinh nhật", DU))
	trong = A.doc_o("")
	la("món trống thì áp", C.chon(trong, moi), moi)
	la("ô cũ đã có 12 giờ", C.chon(dict(trong, chang=dict(trong["chang"], chinh=12)), moi), None)
	la("áp rồi, người gõ 24 giờ trên Desk", C.chon(dict(moi, chang=dict(moi["chang"], chinh=24)), moi), None)
	la("áp rồi, công thức thêm chất", C.chon(dict(moi, an_kieng=[]), dict(moi, an_kieng=["ruou"]))["an_kieng"], ["ruou"])
	t12 = C.chon(dict(moi, chang=dict(moi["chang"], chinh=12)), dict(moi, an_kieng=["ruou"]))
	la("đổi phần khác vẫn giữ 12 giờ đã gõ", (t12["chang"]["chinh"], t12["an_kieng"]), (12, ["ruou"]))
	nuong = A.chuan_hoa(C.soan("Bánh Mì Mẫu", "Bánh nướng", DU))
	la("ô cũ giữ lạnh", C.chon(trong, nuong, A.gia_tri_o_cu("mat"))["bao_quan"], "mat")
	dong = C.chon(trong, nuong, "Freeze")
	la("ô cũ tủ đông, chuẩn nhiệt độ phòng và chuẩn tủ mát", (dong["bao_quan"], C.chon(trong, moi, "Freeze")["bao_quan"]), ("dong", "dong"))
	la("quét lại vẫn tủ đông, không ghi nữa", C.chon(dong, nuong, "Freeze"), None)
	for k, v in {"vet": ["oc_cho"], "khac": {"vet": "Hạt mẫu"}, "khach": ["an_lanh"], "dung": ["hop_nap"], "an_kieng": ["ruou"], "cap_dong_lai": False, "ra_dong_phut": 60, "chang": {"ngoai_tu": 0}}.items():
		la("Bếp lưu dở mục %s thì không ghi đè" % k, C.chon(A.chuan_hoa({k: v}), moi), None)
	la("ô cũ nhiệt độ phòng, chuẩn lạnh", C.chon(trong, moi, A.gia_tri_o_cu("phong"))["bao_quan"], "mat")


@ca("v1403: nhiều size chung một đoạn chữ thì gộp đủ dị ứng, bảo quản theo size khắt khe nhất (góp ý #1481)")
def _gop_size():
	nho = A.chuan_hoa(C.soan("Bánh Mẫu", "Bánh nướng", DU))
	to = dict(A.chuan_hoa(C.soan("Bánh Mẫu", "Bánh ổ sinh nhật", DU)), an_kieng=["ruou"])
	for ds in ([(nho, ["gluten"]), (to, ["gluten", "oc_cho"])], [(to, ["gluten", "oc_cho"]), (nho, ["gluten"])]):
		tt, co = A.gop_size(ds)
		la("gộp", (co, tt["bao_quan"], tt["chang"]["chinh"], tt["an_kieng"]), (["gluten", "oc_cho"], "mat", 24, ["ruou"]))
	dong = dict(to, bao_quan="dong", khac={"vet": "Hạt lupin"})
	for ds in ([(to, ["sua"]), (dong, ["sua"])], [(dong, ["sua"]), (to, ["sua"])]):
		la("size giữ đông thắng, thứ tự nào cũng vậy", A.gop_size(ds)[0]["bao_quan"], "dong")
	dung("lẫn vết gõ ở ô Khác của size không được chọn làm gốc vẫn còn",
		"Hạt lupin" in A.chu_khach(*A.gop_size([(dict(nho, khac={"vet": "Hạt lupin"}), ["sua"]), (to, ["sua"])]))["di_ung"])
	la("ngoài tủ lấy mức ngắn nhất", A.gop_size([(nho, []), (to, [])])[0]["chang"]["ngoai_tu"], 1)
	la("một size chưa biết chắc thì không tuyên bố", A.chu_khach(*A.gop_size([(nho, ["gluten"]), (to, None)]))["di_ung"], "")


@ca("v1403: lá của từng món tách đúng khi đọc chung nhiều công thức, công thức vòng không treo")
def _la():
	ct = {"A": ["S", "BTP"], "BTP": ["TRUNG", "A"], "B": ["BOT"], "R": []}
	la("món A", A.la_cua_cay("A", ct), {"S", "TRUNG"})
	la("món B không lẫn lá của A", A.la_cua_cay("B", ct), {"BOT"})
	la("công thức rỗng, chưa có công thức", (A.la_cua_cay("R", ct), A.la_cua_cay("X", ct)), ({"R"}, {"X"}))


@ca("v1403: chữ dị ứng gộp các loại hạt, tem bỏ phần trong ngoặc")
def _chu():
	la("web", A.chu_di_ung(["gluten", "sua", "hanh_nhan"], C.VET), "Gluten (lúa mì, lúa mạch, yến mạch), Sữa, Hạnh nhân. Có thể lẫn vết: Trứng, Đậu phộng, Đậu nành, Mè (vừng), các loại hạt")
	la("tem", A.chu_di_ung(["gluten", "ho_tran"], ["me"], ngan=True), "Gluten, Hồ trăn. Có thể lẫn vết: Mè")
	la("#1506: tem giữ nguyên văn chữ Khác, kể cả trong ngoặc", A.chu_di_ung(["ho_tran"], ["me"], vet_khac="hỗn hợp hạt (có hạt lupin)", ngan=True),
		"Hồ trăn. Có thể lẫn vết: Mè, hỗn hợp hạt (có hạt lupin)")
	la("hai loại hạt thì vẫn kể tên", A.chu_di_ung([], ["hanh_nhan", "hat_phi"]), "Có thể lẫn vết: Hạnh nhân, Hạt phỉ")


@ca("v1403: trang khách: không mất lời dặn Marketing đã viết, bảo quản luôn khớp tem")
def _web():
	from vagabond.banh_web import chu_an_toan as W
	at = {"di_ung": "Trứng, Sữa. " + A.CAU_RUOU, "bao_quan": "Câu chuẩn.", "chuan": 1}
	la("Marketing trống", W(at, "", ""), ("Trứng, Sữa. " + A.CAU_RUOU, "Câu chuẩn."))
	la("giữ lời dặn, không nói rượu hai lần; bảo quản theo Món cho khớp tem", W(at, "Trứng, sữa. Bánh có rượu và cà phê mẫu.", "Để nhiệt độ phòng 5 ngày."), ("Trứng, Sữa. Bánh có rượu và cà phê mẫu.", "Câu chuẩn."))
	la("lời dặn khác thì vẫn báo rượu", W(at, "Trứng. Có cà phê.", "")[0], "Trứng, Sữa. " + A.CAU_RUOU + " Có cà phê.")
	la("người đã chọn thì theo Món", W(dict(at, chuan=0), "Trứng. Có cà phê.", "Câu Marketing."), (at["di_ung"], "Câu chuẩn."))
	la("chưa có gì thì chữ Marketing", W({}, "Trứng.", "Câu Marketing."), ("Trứng.", "Câu Marketing."))


@ca("v1403 (#1506): chữ dị ứng dài trên tem không bị cắt, quá dài thì in tem phụ")
def _tem_dai():
	import datetime
	import re
	from vagabond import tem_lenh as T

	def tem(chu, n=1):
		return T.html_tem(T.du_lieu_tem({"name": "THU1", "item_name": "Bánh Thử", "_di_ung_tem": chu}, datetime.datetime(2026, 10, 3, 9, 30), "", n))

	def chu_alg(h):
		return re.findall(r'<div class="alg"><b>Dị ứng:</b> ([^<]*)</div>', h)
	dung("khối dị ứng không còn bị chặn chiều cao hay giấu phần tràn", "max-height" not in re.search(r"\.alg \{[^}]*\}", T.CSS).group(0) and "overflow: hidden" not in re.search(r"\.alg \{[^}]*\}", T.CSS).group(0))
	ngan = A.chu_di_ung(A.MA_DI_UNG[:3], A.MA_DI_UNG[3:12], ngan=True)
	la("chữ thường dùng: bố cục cũ", T.bo_tri_di_ung(ngan), ("", ngan, []))
	dai = A.chu_di_ung(A.MA_DI_UNG[:8], A.MA_DI_UNG[8:], vet_khac=("phấn hoa (có hạt lupin), " * 9)[:A.KHAC_TOI_DA].strip(), ngan=True)
	la("nhiều nhóm cộng chữ Khác dài hết cỡ: vẫn một tem", T.bo_tri_di_ung(dai), ("a5", dai, []))
	dung("còn NSX, HSD, mã vạch", all(x in tem(dai) for x in (">NSX<", ">HSD<", 'class="b39s"')))
	qua = " ".join("CHẤT%03d" % i for i in range(120))
	h = tem(qua, 2)
	c = chu_alg(h)
	la("quá dài: tem chính chỉ sang tem phụ, tem phụ đủ từng chữ", (c[0], " ".join(c[1:len(c) // 2])), ("ĐỌC TEM PHỤ DÁN KÈM", qua))
	la("mỗi bánh một bộ tem", (h.count("Tem phụ, dán kèm"), len(c)), (2 * (len(c) // 2 - 1), 2 * (len(c) // 2)))
	la("chữ liền không dấu cách cũng đủ", "".join(T.chia_dong("W" * 200)), "W" * 200)
	la("không có dị ứng thì không có dòng", chu_alg(tem("")), [])
