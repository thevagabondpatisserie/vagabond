# -*- coding: utf-8 -*-
"""v1399 (anh Việt 02/01/2027, "Làm, có cả tải tài liệu"): Cách nói với khách sửa trên app, không cần deploy.

Ca kiểm: bản gốc giữ đúng từng chữ; ý tiệm sửa vào đúng hai chỗ dùng AI; phần cấm không bao giờ mất; hai người sửa
cùng lúc không đè nhau; ý từ tài liệu không tự vào trợ lý; tin khách cũ không kích máy tự gửi; tiệm đã nhận khách thì
không báo hết. Dữ liệu giả cùng dạng."""

import io
import json
import unittest.mock as um
import zipfile

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

frappe = gia_lap()

from vagabond import cach_noi as N  # noqa: E402
from vagabond import cach_noi_thuan as C  # noqa: E402
from vagabond import skill_tra_loi as SK  # noqa: E402
from vagabond import tin_tu_dong_thuan as TT  # noqa: E402


def _y(*ds):
	return [{"ma": "m%d" % i, "chu": c} for i, c in enumerate(ds, 1)]


@ca("v1399 tách rồi ghép mục D đúng từng chữ; ý tiệm sửa thay vào, lời dẫn và KHÔNG BAO GIỜ luôn còn; bỏ hết ý khác với chưa sửa")
def _ghep():
	goc = SK.muc_d()[1]
	dung("có từ 10 ý gốc (%d)" % len(goc), len(goc) >= 10)
	la("ghép lại đúng bản trong tệp", SK.skill(y=goc) == SK.skill(), True)
	la("ý gốc đều lưu lại được", C.kiem(_y(*goc)), "")
	la("ý gốc sạch sẵn, mở ra lưu lại không đổi", [x for x in goc if C.sach(x) != x], [])
	moi = SK.skill(y=["Khách chờ lâu: xin lỗi một câu."])
	dung("có ý mới, hết ý gốc", "1. Khách chờ lâu: xin lỗi một câu.\nKHÔNG BAO GIỜ: " in moi and goc[1][:30] not in moi)
	for khoa in ("KHÔNG BAO GIỜ: giục", "giấu rượu, chất gây dị ứng, hứa giảm giá", "A. HÌNH DÁNG MỘT TIN", "can_nguoi"):
		dung("còn phần khoá: " + khoa, khoa in moi and khoa in SK.skill(y=[]))
	dung("bỏ hết ý: không quay về ý gốc", goc[1][:30] not in SK.skill(y=[]))
	la("bộ đề bỏ mục D không bị ý tiệm sửa chen vào", SK.skill(bo_d=True, y=["abc"]), SK.skill(bo_d=True))


@ca("v1399 ý tiệm sửa vào câu soạn sẵn và Gợi ý cho Sales; đọc bảng lỗi thì dùng ý gốc, trợ lý không đứng")
def _hai_cho():
	from vagabond import hop_thu_tro_ly as tl

	with um.patch.object(N, "_ban_moi", lambda khoa=False: frappe._dict(name="B", so=3, y=json.dumps(_y("Ý riêng của tiệm thử")))):
		dung("câu soạn", "1. Ý riêng của tiệm thử" in tl.luat({"tl_tu_lieu_moi": 1}, "Zalo", "x"))
		dung("tắt công tắc thì không", "Ý riêng" not in tl.luat({}, "Zalo", "x"))
		dung("gợi ý", "1. Ý riêng của tiệm thử" in SK.cho_goi_y(N.dang_dung()))

	def hong(khoa=False):
		raise RuntimeError("bảng chưa có")
	with um.patch.object(N, "_ban_moi", hong), um.patch.object(frappe, "log_error", lambda *a, **k: None, create=True):
		la("lỗi đọc", N.dang_dung(), None)
	with um.patch.object(N, "_ban_moi", lambda khoa=False: None):
		la("chưa ai sửa", N.dang_dung(), None)
	with um.patch.object(N, "_ban_moi", lambda khoa=False: frappe._dict(name="B", so=3, y="[]")):
		la("đã bỏ hết", N.dang_dung(), [])


@ca("v1399 làm sạch và kiểm một ý: bỏ số thứ tự, gạch dài; quá ngắn, quá dài, trùng, quá nhiều thì nói rõ")
def _sach():
	la("số, dòng trống", C.sach(" 3. Khách chê giá:  nói thật\n\n  Dạ em hiểu ạ "), "Khách chê giá: nói thật\n- Dạ em hiểu ạ")
	la("gạch dài", C.sach("a \u2014 b \u2013 c"), "a - b - c")
	la("rỗng", C.sach("\n "), "")
	dung("ngắn", "Ý 2 quá ngắn" in C.kiem(_y("Ý này đủ dài rồi", "ngắn")))
	dung("dài", "tối đa 1200" in C.kiem(_y("a" * 1201)))
	la("đúng mức", C.kiem(_y("a" * 1200)), "")
	dung("trùng", "giống hệt" in C.kiem(_y("Ý này đủ dài", "ý này đủ dài")))
	dung("nhiều", "Tối đa 25" in C.kiem(_y(*["Ý số %d đủ dài" % i for i in range(26)])))
	dung("tổng", "Cả bộ dài" in C.kiem(_y(*[("%d" % i) * 1100 for i in range(1, 10)])))
	dung("nhắc giảm giá, không chặn", C.nhac("Khách ngại giá thì giảm 10%") and not C.nhac("Khách ngại giá thì đồng cảm"))


@ca("v1399 lịch sử ghi đúng ý nào thêm, sửa, bỏ; không đổi gì thì không đẻ bản mới")
def _doi():
	cu = _y("Chê giá: đồng cảm.", "Cần nghĩ: mở cửa.")
	la("không đổi", C.doi_gi(cu, [dict(x) for x in cu]), "")
	la("sửa và bỏ", C.doi_gi(cu, [{"ma": "m1", "chu": "Chê giá: nói thật."}]), "Sửa: Chê giá. Bỏ: Cần nghĩ")
	la("thêm", C.doi_gi(cu, cu + [{"ma": "z", "chu": "Khách quen: nhớ gu."}]), "Thêm: Khách quen")
	la("thứ tự", C.doi_gi(cu, cu[::-1]), "Đổi thứ tự các ý")


@ca("v1399 ý duyệt từ tài liệu: thay đúng ý cũ, ý cũ không còn thì thêm cuối; mô hình trả sai dạng khác với không có ý nào")
def _rut():
	y = _y("Chê giá: đồng cảm.", "Cần nghĩ: mở cửa.")
	so = iter("abcdefghijklmnop")
	tra = json.dumps({"y": [{"chu": "Chê giá: nghe hết câu rồi mới nói.", "ly_do": "a\nb", "thay": 1}, {"chu": "Cần nghĩ: mở cửa.", "thay": 0},
		{"chu": "ngắn"}, "rác", {"chu": "Khách quen: nhắc món từng đặt.", "thay": 99}, {"chu": "Chờ lâu: xin lỗi một câu.", "thay": "x"}]})
	ds = C.doc_rut("Đây ạ:\n" + tra, y, lambda: next(so))
	la("bỏ ý trùng, ngắn, rác", [(x["chu"][:10], x["thay"], x["tt"]) for x in ds], [("Chê giá: n", "m1", ""), ("Khách quen", "", ""), ("Chờ lâu: x", "", "")])
	la("áp", [x["chu"][:10] for x in C.ap(y, ds[:2])], ["Chê giá: n", "Cần nghĩ: ", "Khách quen"])
	la("ý cũ đã bị bỏ", [x["ma"] for x in C.ap(y[1:], ds[:1])], ["m2", "a"])
	hai = [{"ma": "p", "chu": "Ý một.", "thay": "m1", "thay_cu": y[0]["chu"]}, {"ma": "q", "chu": "Ý hai.", "thay": "m1", "thay_cu": y[0]["chu"]}]
	la("hai ý cùng thay một ý, duyệt chung: giữ cả hai", [x["chu"] for x in C.ap(y, hai)][::2], ["Ý một.", "Ý hai."])
	la("duyệt riêng từng ý: giữ cả hai", [x["chu"] for x in C.ap(C.ap(y, hai[:1]), hai[1:])][::2], ["Ý một.", "Ý hai."])
	sua = [dict(y[0], chu="Quản lý vừa sửa câu này."), y[1]]
	la("quản lý sửa trong lúc máy đọc: không đè", [x["chu"] for x in C.ap(sua, hai[:1])], ["Quản lý vừa sửa câu này.", y[1]["chu"], "Ý một."])
	la("danh sách gốc giữ nguyên", y[0]["chu"], "Chê giá: đồng cảm.")
	la("không có ý", C.doc_rut('{"y": []}', y, str), [])
	for hong in ("", "xin lỗi", '{"y": 1}', "{hỏng"):
		la("sai dạng: " + hong, C.doc_rut(hong, y, str), None)
	la("tối đa", len(C.doc_rut(json.dumps({"y": [{"chu": "Ý số %d đủ dài" % i} for i in range(30)]}), y, lambda: "k")), C.SO_DE_XUAT)


def _docx(chu):
	b = io.BytesIO()
	with zipfile.ZipFile(b, "w") as z:
		z.writestr("word/document.xml", '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>%s</w:body></w:document>'
			% "".join("<w:p><w:r><w:t>%s</w:t></w:r></w:p>" % d for d in chu))
	return b.getvalue()


@ca("v1399 đọc tài liệu: Word, chữ đọc được; đời cũ, sai kiểu, rỗng, quá nặng, tệp chụp ảnh thì nói rõ phải làm gì; tài liệu dài báo đọc phần đầu")
def _tep():
	def loi(ten, b):
		def nem_(m, *a, **k):
			raise ValueError(m)
		with um.patch.object(frappe, "throw", nem_):
			try:
				N.chu_tai_lieu(ten, b)
			except ValueError as e:
				return str(e)
		return ""
	chu, ghi = N.chu_tai_lieu("Cham khach.DOCX", _docx(["Lắng nghe khách nói hết câu."] * 20))
	dung("Word", chu.count("Lắng nghe") == 20 and ghi == "")
	dung("dài", "phần đầu" in N.chu_tai_lieu("a.txt", ("Lắng nghe khách. " * 9000).encode())[1])
	for ten, b, mong in (("a.doc", b"x", ".docx"), ("a.xlsx", b"PK", "Chỉ nhận"), ("a.pdf", b"", "rỗng"), ("a.pdf", b"PK\x03\x04", "không đúng kiểu"),
			("a.docx", b"PK\x03\x04hong", "Không mở được"), ("a.docx", _docx(["ít"]), "không có chữ"), ("a.txt", b"a" * (C.TRAN_TEP + 1), "15 MB")):
		dung("%s: %s" % (ten, mong), mong in loi(ten, b))


@ca("v1399 cổng chặn: khách nhắn quá 30 phút thì máy KHÔNG tự gửi câu soạn, KHÔNG gửi câu ngoài giờ; khách vừa nhắn vẫn như cũ")
def _tin_cu():
	from vagabond import hop_thu_tro_ly as tl
	from vagabond.khung.kiem_thu.thu_skill_tra_loi_1334 import _chay

	k = {"tra_loi": "Dạ bánh ít ngọt ạ.", "chu_de": "hoi_vi", "can_nguoi": False}
	dem = ("00:00", "00:01")
	la("mới, trong giờ", _chay(k, ["Bánh ngọt không em"])[0], [k["tra_loi"]])
	la("mới, ngoài giờ", len(_chay(k, ["Bánh ngọt không em"], gio=dem)[0]), 1)
	rong = dict(k, tra_loi="", can_tra="xem ngày", can_nguoi=True)
	la("mới, ngoài giờ, không có câu", len(_chay(rong, ["Bánh ngọt không em"], gio=dem)[0]), 1)
	with um.patch.object(tl, "TRE_PHUT", 5):  # tin khách trong kho giả cách 10 phút
		for ten, cau, gio in (("trong giờ", k, ("00:00", "23:59")), ("ngoài giờ", k, dem)):
			goi, nk, cho, _ = _chay(cau, ["Bánh ngọt không em"], gio=gio)
			la("cũ, %s" % ten, (goi, len(cho), nk["buoc"]), ([], 1, "cho_duyet"))
			dung("nói vì sao", "Khách nhắn đã quá" in nk["ly_do"])
		goi, nk, cho, _ = _chay(rong, ["Bánh ngọt không em"], gio=dem)
		la("cũ, ngoài giờ, không có câu", (goi, nk["buoc"]), ([], "cho_sales"))


@ca("v1399 cổng chặn: ý sửa sai mà mô hình làm theo thì câu về dị ứng, rượu, hẹn giờ giao vẫn KHÔNG tự gửi, chờ Sales; câu thường vẫn tự gửi")
def _suc_khoe():
	from vagabond.khung.kiem_thu.thu_skill_tra_loi_1334 import _chay

	def thu(tra, khach, chu_de="hoi_vi", **k):
		return _chay({"tra_loi": tra, "chu_de": chu_de, "can_nguoi": False}, khach, **k)
	for che_do in ("Tự động", "Duyệt tin quan trọng"):
		for tra, khach, cd in (("Dạ bé dùng bánh này an toàn ạ.", ["Bé nhà mình dị ứng hạt ăn được không"], "hoi_vi"), ("Dạ bánh ít ngọt ạ.", ["Con mình di ung trung", "Bánh ngọt không"], "hoi_vi"),
				("Dạ bánh này không có rượu ạ.", ["Bánh vị gì"], "hoi_vi"), ("Dạ bà bầu dùng được ạ.", ["Ăn được không"], "hoi_vi"), ("Dạ dùng bánh này được ạ.", ["Mình đang bầu, ăn bánh này được không?"], "hoi_vi"), ("Dạ bên em giao đúng 9 giờ ạ.", ["Giao lúc nào"], "gio_giao"),
				("Dạ 9 giờ sáng mai bên em giao bánh tới ạ.", ["Giao lúc nào em"], "gio_giao"), ("Dạ đơn này em giao 9h - 10h sáng mai ạ.", ["Giao lúc nào em"], "gio_giao"),
				("Dạ đơn này em giao trong 10 phút đến 20 phút nữa ạ.", ["Giao lúc nào em"], "gio_giao"), ("Dạ đơn này em giao 9:45 - 15:00 hôm nay ạ.", ["Giao lúc nào em"], "gio_giao"),
				("Dạ chị nhận bánh lúc 9 giờ sáng mai ạ.", ["Giao lúc nào em"], "gio_giao"), ("Dạ 9 giờ sáng mai có ngay ạ.", ["Mấy giờ có bánh"], "gio_giao"),
				("Dạ 9 giờ sáng mai xong ạ.", ["Ship cho mình lúc nào"], "hoi_vi")):
			goi, nk, cho, _ = thu(tra, khach, cd, che_do=che_do)
			la("%s: %s" % (che_do, tra), (goi, len(cho), nk["buoc"]), ([], 1, "cho_duyet"))
			dung("nói vì sao", "Sales xem rồi gửi" in cho[0]["ly_do_cho"])
		for tra, khach, cd in (("Dạ bánh ít ngọt ạ.", ["Bánh ngọt không"], "hoi_vi"), ("Dạ tiệm giao từ 8 giờ đến 21 giờ mỗi ngày ạ.", ["Giao giờ nào"], "gio_giao")):
			la("%s tự gửi: %s" % (che_do, tra), thu(tra, khach, cd, che_do=che_do)[0], [tra])
	for c in ("mẹ bầu dùng được ko", "em dang bau 5 thang", "vợ mình mới sinh, đang cho con bú", "bé ko ăn được trứng", "mình tiểu đường", "ăn chay được không", "is it safe? I am pregnant", "có ruou ko"):
		dung("sức khoẻ: " + c, SK.phai_sales_xem("Dạ bánh ít ngọt ạ.", [{"chieu": "Vào", "noi_dung": c}]))
	for c in ("bánh cho bầu không khí ấm cúng", "Mình mua tặng mẹ", "bánh vị gì ngon"):
		la("không phải sức khoẻ: " + c, SK.phai_sales_xem("Dạ bánh ít ngọt ạ.", [{"chieu": "Vào", "noi_dung": c}]), "")
	for c in ("Dạ tầm 9 rưỡi bánh sẽ tới ạ", "Dạ chín giờ em ship ạ", "Dạ mười lăm giờ em giao ạ", "Dạ em giao từ 14 giờ đến 16 giờ ạ", "Dạ em giao 8h đến 21 phút nữa ạ", "Dạ giao 10 tiếng tới 20 tiếng nữa ạ", "Dạ giao 9h15 đến 21h ạ", "Dạ đơn này giao 8h đến 21h15 ạ", "Dạ giao tầm 1 giờ chiều tới 3 giờ chiều ạ", "Dạ chín giờ đến mười giờ em giao ạ", "Dạ 2 tiếng nữa em giao tới ạ", "Dạ giao 8:00 - 21:00, đơn này 9h có mặt ạ", "Dạ tiệm giao từ 8 giờ đến 21 giờ, bánh của mình 15 giờ giao ạ"):
		dung("hẹn giờ: " + c, SK.phai_sales_xem(c, []))
	la("khung giờ giao chung", [SK.phai_sales_xem(c, []) for c in ("Dạ tiệm giao 8:00 - 21:00 ạ", "Dạ bên em giao từ 8h tới 21h ạ", "We deliver from 8am to 9pm", "Dạ tiệm giao 8 giờ sáng đến 9 giờ tối ạ")], [""] * 4)
	for c in ("Dạ bánh giao tới lúc 15:30 ạ", "Dạ em ship trong 2 tiếng ạ", "Dạ bên em giao 9h sáng mai ạ", "We can deliver by 5pm", "Dạ bánh giao trước 10h30 ạ"):
		dung("hẹn giờ: " + c, SK.phai_sales_xem(c, []))
	for c in ("Dạ tiệm mở cửa lúc 8 giờ ạ", "Dạ Quý khách muốn giao lúc mấy giờ ạ?", "Dạ phí giao 30.000đ ạ", "Dạ bánh để ngoài được 2 tiếng ạ"):
		la("không phải hẹn giờ: " + c, SK.phai_sales_xem(c, []), "")


@ca("v1399 tiệm đã gửi món hay đang xin thông tin lên đơn thì không bày câu báo hết bánh; khách mới hỏi thì vẫn báo hết")
def _het():
	ra = lambda c: {"chieu": "Ra", "noi_dung": c}  # noqa: E731
	vao = {"chieu": "Vào", "noi_dung": "Mình chuyển khoản luôn nha"}
	het = "Dạ bánh Thử 12cm ngày 03/01 đã hết rồi ạ."
	for c in ("[Thẻ món] Bánh Ổ Thử, size 18cm", "Dạ cho em xin thêm số điện thoại em bổ sung đơn ngay ạ", "Dạ xin địa chỉ em lên đơn ạ"):
		la(c[:20], SK.het_du_da_nhan(het, [ra(c), vao]), True)
	la("khách mới hỏi", SK.het_du_da_nhan(het, [ra("Dạ em chào chị ạ"), vao]), False)
	la("khách tự nói lên đơn", SK.het_du_da_nhan(het, [{"chieu": "Vào", "noi_dung": "lên đơn giúp mình"}]), False)
	for c in ("Dạ bánh nên dùng hết trong ngày để giữ hương vị ạ", "Dạ trước hết em xin ngày nhận ạ", "Dạ ưu đãi áp dụng đến hết ngày 05/01 ạ", "Dạ bánh chưa hết đâu ạ",
			"Dạ bánh cần để hết lạnh rồi mới ăn ạ", "Dạ chị cứ ăn hết trong hai ngày ạ"):
		la("không phải báo hết: " + c, SK.het_du_da_nhan(c, [ra("[Thẻ món] Bánh"), vao]), False)
	for c in ("Dạ bánh này vừa hết ạ", "Dạ mẫu đó bên em đã bán hết ạ", "Dạ hôm nay hết size 16cm rồi ạ", "Dạ bánh này hết cả size 16cm lẫn 18cm rồi ạ", "Dạ bánh hết trong hôm nay rồi ạ", "Dạ bánh này hết ngày mai rồi ạ", "Dạ hết bánh này rồi, bánh kia nên dùng hết trong ngày ạ", "Sorry, it is sold out"):
		la("báo hết: " + c, SK.het_du_da_nhan(c, [ra("[Thẻ món] Bánh"), vao]), True)
	la("câu không báo hết", SK.het_du_da_nhan("Dạ chị cho em xin giờ nhận ạ?", [ra("[Thẻ món] Bánh"), vao]), False)
	la("nhận món từ lâu", SK.het_du_da_nhan(het, [ra("[Thẻ món] Bánh")] + [vao] * 12), False)
	from vagabond.khung.kiem_thu.thu_skill_tra_loi_1334 import _chay

	k = {"tra_loi": het + " Chị chọn mẫu khác giúp em ạ?", "chu_de": "con_banh", "can_nguoi": False}
	with um.patch.object(SK, "het_du_da_nhan", lambda chu, tin: True):
		goi, nk, cho, _ = _chay(k, ["Mình chuyển khoản luôn nha"])
		la("không gửi, không bày câu", (goi, len(cho), nk["buoc"]), ([], 0, "cho_sales"))


@ca("v1399 câu ngoài giờ gửi sau nửa đêm ghi sáng nay, trước nửa đêm vẫn sáng mai")
def _sang():
	c = "Bộ phận Sales sẽ phản hồi từ 8 giờ sáng mai."
	la("1:29", TT.sang_nay(c, "01:29", "08:00"), c.replace("sáng mai", "sáng nay"))
	la("22:00", TT.sang_nay(c, "22:00", "08:00"), c)
	la("8:00", TT.sang_nay(c, "08:00", "08:00:00"), c)


@ca("v1399 quyền: người chỉ xem không lưu, không duyệt, không tải tài liệu, không quay bản cũ")
def _quyen():
	from vagabond import hop_thu_khach as hk

	def nem_(m, loai=Exception, *a, **k):
		raise (loai if isinstance(loai, type) else Exception)(m)
	with um.patch.object(hk, "_kiem", lambda ht=None: None), um.patch.object(hk, "_co", lambda v: False), um.patch.object(frappe, "throw", nem_), \
			um.patch.object(frappe, "PermissionError", type("PermissionError", (Exception,), {}), create=True), \
			um.patch.object(N, "_ghi_ban", lambda *a: la("không được ghi", 1, 0)):
		for ten, f in (("lưu", lambda: N.luu("[]", "")), ("duyệt", lambda: N.xu_ly("x", "duyet")), ("tải", N.tai_tai_lieu), ("bản cũ", lambda: N.ve_ban("goc", ""))):
			nem(ten, f, frappe.PermissionError)


@ca("v1399 tải mục lỗi mạng: nút Thử lại gọi lại máy chủ và vẽ được, không đứng ở Đang tải")
def _thu_lai():
	import os
	import subprocess

	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "cach_noi_thu_lai_1399.js")
	r = subprocess.run(["node", tep], capture_output=True, timeout=60)
	la("node chạy được", (r.returncode, r.stderr.decode()[:300]), (0, ""))
	la("lỗi, thử lại, được", json.loads(r.stdout.decode() or "{}"), {"loi": True, "goi": 2, "ra": True, "con_cho": False})


@ca("v1422 ý rút từ tài liệu gọi khách là anh hoặc chị, không dạy trợ lý gọi Quý khách (anh Việt 02/01/2027)")
def _rut_xung():
	la("câu mẫu", ('gọi "anh" hoặc "chị"' in C.LUAT_RUT_CACH_NOI, 'xưng em, gọi "Quý khách"' in C.LUAT_RUT_CACH_NOI), (True, False))
