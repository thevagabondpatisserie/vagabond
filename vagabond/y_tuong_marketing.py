"""v954 Ý tưởng bài viết: phần ba của app Marketing (mục Ý tưởng trên màn Kế hoạch marketing).

Ba nguồn: ý theo dịp sắp tới (lịch dịp của ke_hoach_marketing), ý quanh năm theo chủ đề, và ý
Marketing tự lưu. Bấm Viết bài thì tạo bài nháp trong Bài đăng mạng xã hội với ý đã điền sẵn; ý nào
đã viết thì hiện ngày viết gần nhất, tính từ chính các bài đăng, không giữ sổ riêng.
"""

import hashlib

import frappe

from vagabond import ke_hoach_marketing as kh
from vagabond.brief_thiet_ke import ngay

DT = "Vagabond Y Tuong MKT"
SO_DIP = 3

# Quanh năm: (mã, tên nhóm, ((ý, dạng bài, cách làm), ...)).
KHO = (
	("bep", "Hậu trường bếp", (
		("Một ngày của chiếc bánh", "Reels 30 giây", "Quay từ lúc cân bột buổi sáng tới lúc bánh lên kệ, mỗi công đoạn 2 tới 3 giây."),
		("Bàn tay thợ bánh", "Ảnh hoặc Reels", "Quay cận tay đang tỉa kem, cắt lát, rắc trang trí. Không cần lộ mặt."),
		("Lần làm chưa thành", "Threads hoặc nhiều ảnh", "Kể một lần làm hỏng và đã sửa thế nào, để khách thấy sự kỹ lưỡng."),
		("Âm thanh trong bếp", "Reels không lời", "Tiếng dao cắt lớp vỏ giòn, tiếng rót sốt, kèm chữ ngắn trên màn hình."))),
	("nl", "Nguyên liệu", (
		("Một nguyên liệu, một câu chuyện", "5 ảnh", "Chọn nguyên liệu chính của món đang bán, kể nó tới từ đâu và vì sao tiệm chọn."),
		("Từ thô tới thành phẩm", "Reels", "Cảnh đầu là nguyên liệu thô, cảnh cuối là chiếc bánh hoàn chỉnh."),
		("Mùa nào thức nấy", "Bài đầu tháng", "Trái cây đang vào mùa và món của tiệm dùng loại đó."))),
	("banh", "Câu chuyện bánh", (
		("Lát cắt", "Ảnh hoặc Reels", "Cắt bánh chậm, thấy rõ từng lớp, ghi tên từng lớp."),
		("Tên bánh từ đâu ra", "Threads", "Kể nguồn gốc cái tên của một món đang bán."),
		("Ăn thế nào cho ngon", "Nhiều ảnh", "Lấy khỏi tủ trước bao lâu, ăn ở nhiệt độ nào, uống kèm gì."),
		("Hỏi bếp 3 câu", "Video ngắn", "Món khó làm nhất, món thích nhất, món sắp ra."))),
	("khach", "Khách hàng", (
		("Lời khách kể", "Ảnh kèm trích lời", "Xin phép khách trước, đăng ảnh bánh trong buổi tiệc và một câu khách nói."),
		("Một đơn bánh đặc biệt", "Threads", "Kể một đơn đáng nhớ, giấu tên khách: bánh cho ai, dịp gì."),
		("Khách hay hỏi", "Story hỏi đáp", "Gom 5 câu khách hỏi nhiều nhất trong tin nhắn, trả lời từng câu."))),
	("phap", "Bánh Pháp", (
		("Từ điển pâtisserie", "Nhiều ảnh", "Mỗi tuần giải thích một từ: entremet, ganache, sablé, praliné."),
		("Hai món dễ nhầm", "Nhiều ảnh", "Ví dụ macaron và macaroon, mousse và bavarois."),
		("Bánh của ngày lễ Pháp", "Bài theo dịp", "Galette des Rois đầu tháng 1, bûche de Noël tháng 12."))),
	("tiem", "Tiệm, con người", (
		("Góc tiệm", "Ảnh", "Một góc đẹp của tiệm vào giờ nắng đẹp."),
		("Người trong tiệm", "Ảnh kèm 3 câu", "Tên, làm phần nào trong tiệm, món thích nhất. Hỏi ý người đó trước."),
		("Đóng gói một đơn quà", "Reels", "Từ lúc lấy bánh tới lúc buộc nơ, viết thiệp."))),
)

_PHU_NU = ("Chuyện những người phụ nữ làm việc trong tiệm", "Quà cho mẹ, vợ, đồng nghiệp: mỗi người một gợi ý", "Đặt bánh cho cả văn phòng")
THEO_DIP = {
	"Giáng sinh": ("Đếm ngược tới Giáng sinh, mỗi ngày giới thiệu một chiếc bánh", "Gợi ý quà theo người nhận: sếp, bạn thân, gia đình", "Nhắc hạn đặt bánh cuối cùng trước 24/12"),
	"Tết Dương lịch": ("Nhìn lại một năm qua những chiếc bánh đã làm", "Lời cảm ơn khách đã đồng hành trong năm", "Lịch mở cửa và giao hàng dịp nghỉ"),
	"Ông Công Ông Táo": ("Hạn đặt quà Tết cuối cùng và lịch giao", "Gợi ý quà biếu đối tác, khách doanh nghiệp"),
	"Tết Nguyên đán": ("Quay mở hộp quà Tết từng lớp", "Kể ý nghĩa từng món trong hộp quà", "Lịch nghỉ Tết và ngày mở cửa lại"),
	"Vía Thần Tài": ("Bánh cho buổi khai trương, mở hàng đầu năm",),
	"Rằm tháng Giêng": ("Bánh cho bữa họp mặt gia đình đầu năm",),
	"Valentine": ("Gợi ý theo người nhận: mới quen, lâu năm, tự thưởng", "Quay cảnh viết thiệp tay cho đơn đặt", "Bánh cho hai người: cỡ bánh, cách bảo quản, giờ nhận"),
	"Quốc tế Phụ nữ": _PHU_NU,
	"Phụ nữ Việt Nam": _PHU_NU,
	"Ngày của Mẹ": ("Chiếc bánh mẹ hay làm, kể bởi người trong tiệm", "Gợi ý bánh cho bữa cơm gia đình"),
	"Quốc tế Thiếu nhi": ("Bánh cho tiệc của trẻ: ít ngọt, dễ cắt chia",),
	"Trung thu": ("Kể chuyện từng vị bánh trong hộp", "Quà Trung thu cho doanh nghiệp: bảng giá theo số lượng", "Quay cảnh in khuôn, nướng bánh"),
	"Halloween": ("Một món phiên bản Halloween, chỉ bán vài ngày",),
	"Nhà giáo Việt Nam": ("Quà tri ân thầy cô: hộp nhỏ, dễ mang", "Kể về người đã dạy nghề làm bánh cho người trong tiệm"),
}
THEO_LOAI = {
	kh.L_QUA: ("Gợi ý quà theo người nhận", "Quay cảnh đóng gói quà và viết thiệp", "Nhắc hạn đặt cuối trước ngày chính 3 ngày"),
	kh.L_LE: ("Lịch mở cửa và giao hàng dịp nghỉ", "Gợi ý bánh cho buổi tụ họp ngày nghỉ"),
	kh.L_AM: ("Kể ý nghĩa của dịp qua một chiếc bánh", "Gợi ý quà biếu gia đình"),
}


def khoa_y(nhom, ten):
	"""THUẦN: khoá của một ý, theo chữ chứ không theo thứ tự, nên thêm ý mới vào giữa không lệch bài đã viết."""
	return hashlib.sha1(("%s|%s" % (nhom, ten)).encode("utf-8")).hexdigest()[:16]


def y_dip(hom_nay, so=SO_DIP):
	"""THUẦN: ý cho `so` dịp gần nhất, bỏ ngày đôi."""
	ra = []
	for d in kh.cac_dip(hom_nay):
		if d["loai"] == kh.L_DOI or any(x["ten"] == d["ten"] for x in ra):
			continue
		ds = THEO_DIP.get(d["ten"]) or THEO_LOAI[d["loai"]]
		ra.append({"ten": d["ten"], "ngay": d["ngay"], "con": (ngay(d["ngay"]) - ngay(hom_nay)).days,
			"y": [{"k": khoa_y(d["ten"], t), "ten": t, "mo": ""} for t in ds]})
		if len(ra) >= so:
			break
	return ra


def y_quanh_nam():
	"""THUẦN: ý quanh năm theo nhóm."""
	return [{"k": m, "ten": t, "y": [{"k": khoa_y(m, a), "ten": a, "mo": "%s. %s" % (b, c)} for a, b, c in ds]} for m, t, ds in KHO]


def chu_bai(ten, mo="", dip=""):
	"""THUẦN: chữ điền vào ô ý chính của bài."""
	return "%s%s%s" % (dip + ": " if dip else "", ten, "\n" + mo if mo else "")


def tim_y(k):
	"""THUẦN: khoá ra chữ điền sẵn; không có thì rỗng. Ý theo dịp tra ở cả danh sách, không chỉ các dịp
	đang hiện, vì màn mở từ hôm qua có thể còn dịp vừa qua."""
	for g in y_quanh_nam():
		for y in g["y"]:
			if y["k"] == k:
				return chu_bai(y["ten"], y["mo"])
	loai = {t: l for t, l in list(kh.DUONG.values()) + [(t, kh.L_AM) for t in kh.AM.values()] + [("Ngày của Mẹ", kh.L_QUA), ("Ngày của Cha", kh.L_QUA)]}
	for ten, l in loai.items():
		for t in THEO_DIP.get(ten) or THEO_LOAI[l]:
			if khoa_y(ten, t) == k:
				return chu_bai(t, dip=ten)
	return ""


# ------------------------------------------------------------ chạm hệ


def _kiem():
	if not kh._bac()[0]:
		frappe.throw("Mục Ý tưởng dành cho Marketing, quản lý và giám đốc.", frappe.PermissionError)


def _da_viet(cac_khoa):
	"""{khoá ý: ngày viết gần nhất}."""
	if not cac_khoa:
		return {}
	return {r[0]: str(r[1])[:10] for r in frappe.db.sql("select y_tuong, max(creation) from `tabVagabond Bai Dang` where y_tuong in %s group by y_tuong", (tuple(cac_khoa),))}


@frappe.whitelist()
def danh_sach():
	"""Mọi ý cho màn: theo dịp, quanh năm, đã lưu."""
	_kiem()
	from vagabond import brief_thiet_ke as b
	gd = kh._bac()[1]
	dip, nam = y_dip(b._hom_nay()), y_quanh_nam()
	luu = [{"k": r.name, "ten": r.ten, "mo": r.mo or "", "bo": int(gd or r.nguoi_luu == frappe.session.user)} for r in
		frappe.get_all(DT, filters={"da_bo": 0}, fields=["name", "ten", "mo", "nguoi_luu"], order_by="creation desc", limit_page_length=0)]
	from vagabond import de_xuat_tuan
	tuan = de_xuat_tuan.cho_man()
	moi = [y for g in dip + nam for y in g["y"]] + luu + tuan["y"] + tuan["hoi"]
	da = _da_viet([y["k"] for y in moi])
	for y in moi:
		y["viet"] = da.get(y["k"], "")
	return {"dip": dip, "nam": nam, "luu": luu, "tuan": tuan}


@frappe.whitelist()
def luu(ten=None, mo=None, khoa_tao=None):
	"""Lưu một ý của Marketing. Bấm hai lần vẫn một ý (khoa_tao do màn sinh)."""
	_kiem()
	ten, mo = " ".join(str(ten or "").split())[:140], str(mo or "").strip()[:1000]
	khoa_tao = str(khoa_tao or "").strip()[:60]
	if not ten:
		frappe.throw("Ghi ý tưởng trước khi lưu.")
	if len(khoa_tao) < 8:
		frappe.throw("Màn này đã cũ. Tải lại app rồi lưu lại ý tưởng.")
	khoa_tao = "%s:%s" % (frappe.session.user, khoa_tao)
	if not frappe.db.exists(DT, {"khoa_tao": khoa_tao}):
		doc = frappe.get_doc({"doctype": DT, "ten": ten, "mo": mo, "nguoi_luu": frappe.session.user, "da_bo": 0, "khoa_tao": khoa_tao})
		doc.flags.vgb_y_tuong = True
		frappe.db.savepoint("vgb_y_tuong")
		try:
			doc.insert(ignore_permissions=True)
		except (frappe.UniqueValidationError, frappe.DuplicateEntryError):
			frappe.db.rollback(save_point="vgb_y_tuong")
	return danh_sach()


@frappe.whitelist()
def bo(ma=None):
	"""Bỏ một ý đã lưu: người lưu hoặc giám đốc. Bài đã viết từ ý đó giữ nguyên."""
	_kiem()
	doc = frappe.get_doc(DT, ma)
	if not (kh._bac()[1] or doc.nguoi_luu == frappe.session.user):
		frappe.throw("Chỉ người lưu ý này hoặc giám đốc bỏ được.", frappe.PermissionError)
	doc.da_bo = 1
	doc.flags.vgb_y_tuong = True
	doc.save(ignore_permissions=True)
	return danh_sach()


@frappe.whitelist()
def viet_bai(k=None):
	"""Tạo bài nháp từ một ý. Người này còn bài nháp từ đúng ý đó thì mở lại bài đó, không tạo thêm."""
	_kiem()
	from vagabond import bai_dang as bd
	from vagabond import de_xuat_tuan
	k = str(k or "")
	bai_tuan = de_xuat_tuan.viet(k)
	if bai_tuan:
		return bai_tuan
	chu = tim_y(k)
	if not chu:
		r = frappe.db.get_value(DT, {"name": k, "da_bo": 0}, ["ten", "mo"], as_dict=True)
		if not r:
			frappe.throw("Ý tưởng này không còn. Tải lại mục Ý tưởng rồi chọn ý khác.")
		chu = chu_bai(r.ten, r.mo or "")
	# Khoá dòng người dùng: hai lần bấm sát nhau xếp hàng, lần sau thấy bài lần trước vừa tạo.
	frappe.db.sql("select name from `tabUser` where name=%s for update", (frappe.session.user,))
	co = frappe.db.sql("select name from `tabVagabond Bai Dang` where y_tuong=%s and owner=%s and trang_thai=%s order by creation desc limit 1 for update",
		(k, frappe.session.user, bd.TT_NHAP))
	if co:
		return {"bai": co[0][0], "da_co": 1}
	bai = bd.tao()["bai"]
	bai = bd.luu(bai["name"], bai["ban_luu"], {"y_chinh": chu})["bai"]
	frappe.db.set_value(bd.DT, bai["name"], "y_tuong", k, update_modified=False)
	return {"bai": bai["name"], "da_co": 0}
