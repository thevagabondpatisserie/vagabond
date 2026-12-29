# -*- coding: utf-8 -*-
"""Trợ lý hướng dẫn dùng app, nút nổi trong app Bếp.

Anh Việt chốt 26/08/2026, ba quyết định vận hành:

  1. Mở cho cấp QUẢN LÝ dùng và thử trước, chưa mở đại trà.
  2. Làm luôn giai đoạn 2: đấu mô hình ngôn ngữ dựa trên sổ tay tri thức,
     chấp nhận chi phí để nhân viên hỏi được bằng lời tự nhiên.
  3. Giai đoạn 3 tạm KHÔNG: trợ lý chưa được đọc dữ liệu thật của tiệm.

Ba yêu cầu kiến trúc kèm theo:

  - Trợ lý xưng "Hệ thống", giọng ngắn gọn, khách quan, chuyên nghiệp.
  - Dưới mỗi câu trả lời có nút báo không hữu ích, cắm cờ vào nhật ký.
  - Nhiệt độ mô hình để mức thấp nhất, chống bịa.


VÌ SAO KHÔNG "THAY MẶT ANH VIỆT"
================================

Ý ban đầu là trợ lý trả lời thay mặt chủ tiệm. Đã xin đổi và anh Việt đồng
ý. Trả lời sai về CÁCH DÙNG một màn hình thì người ta thử lại là biết. Trả
lời sai về CHÍNH SÁCH mà lại mang danh chủ tiệm thì cả tiệm làm theo như thể
đã được duyệt, và không ai biết cho tới lúc mất tiền.

Nên vai của trợ lý là hướng dẫn dùng app. Gặp câu cần quyết thì trả lời rằng
việc đó do anh Việt quyết, rồi dừng. Luật này nằm trong `LUAT` bên dưới chứ
không nằm ở lời dặn miệng.


BA CÁI CHẶN, VÀ VÌ SAO GIỮ CẢ BA
================================

**Chặn một: không có công cụ ghi.** Tệp này không gọi một hàm ghi nào của
nghiệp vụ. Trợ lý không sửa được đơn, không ghi sổ, không đổi giá. Kể cả khi
mô hình bị dụ, nó cũng không có tay để làm.

**Chặn hai: hạn mức lượt.** Mỗi người mỗi ngày và cả tiệm mỗi tháng. Một
vòng lặp hỏng ở máy khách có thể gọi hàng nghìn lượt trong một đêm, và hoá
đơn chỉ lộ ra vào cuối tháng.

**Chặn ba: nhật ký đủ câu hỏi và câu trả lời.** Không có nhật ký thì không
ai biết trợ lý đang dạy nhân viên điều gì. Nút báo không hữu ích cắm cờ vào
đúng dòng nhật ký đó.


HAI BƯỚC TỪ v951 (anh Việt chọn 22/12/2026, quản lý dùng thử trước)
==================================================================

Bước một, mô hình rẻ đọc mục lục sổ tay rồi chọn mục và màn liên quan. Bước
hai, mô hình chính trả lời theo thân các mục đó. Sổ tay không có thì được GỢI
Ý, có nhãn riêng, chỉ nhắc màn và nút có thật; việc tiền, kho, phân quyền,
chính sách thì không gợi ý. Không có mục lẫn màn nào làm gốc thì vẫn KHÔNG gọi
mô hình trả lời: gọi mà không đưa tư liệu là mời nó bịa. Phép giữ các điều này
nằm ở `tro_ly_ai_thuan.py`, không trông vào lời dặn mô hình.
"""

import time

import frappe
import requests
from frappe.utils import add_days, cint, nowdate

from vagabond import mo_hinh_ai, tro_ly_ai_thuan, tro_ly_so_tay, tro_ly_loi
from vagabond.lib import cfg, key
from vagabond.vai_cua_hang import VAI_QLCH

NHAT_KY = "Vagabond Nhat Ky Tro Ly"

# Giai doan 1: chi cap quan ly. Anh Viet chot 26/08/2026 la thu truoc roi
# moi mo dai tra, sau khi doc nhat ky xem tro ly noi gi voi nhan vien.
QUYEN_HOI = {"System Manager", "Giám đốc", "AP Giám đốc", "Accounts Manager",
	"Manufacturing Manager", "Purchase Manager", "Sales Manager",
	"Item Manager", VAI_QLCH}

API = "https://api.anthropic.com/v1/messages"
BAN_API = "2023-06-01"
# Ten mo hinh mac dinh gom mot nguon o mo_hinh_ai.py (v745).
MO_HINH_MAC_DINH = mo_hinh_ai.MO_HINH_MAC_DINH

# Nhiet do THAP NHAT. Anh Viet chot 26/08/2026 de chong bia. Muc 0 nghia la
# cung mot cau hoi thi cung mot cau tra loi, va mo hinh bam sat tu lieu thay
# vi tu nghi ra cach dien dat moi.
NHIET_DO = 0

# Tran do dai. Cau hoi dai qua thuong la ai do dan nguyen mot man hinh vao.
DAI_CAU_HOI = 600
DAI_TRA_LOI = 900
# Cho mo hinh lau hon TIMEOUT chung (12 giay, danh cho API ngan cua
# Pancake, SePay...). Cau tra loi 900 token tren tu lieu 9000 ky tu that su
# mat 10 toi 25 giay. Duoi tran 120 giay cua may chu web.
CHO_MO_HINH = 50
# Bước chọn mục chỉ trả về vài mã nên chờ ngắn. Hai bước cộng lại phải dưới 60 giây: app tự huỷ lời gọi ở
# giây thứ 60 (API_HAN_GIO trong bep/00-nen.js), quá đó là câu trả lời có cũng không tới người hỏi.
CHO_CHON_MUC = 15
CHO_CA_HAI = 54
DAI_CHON_MUC = 300
CAU_CHUA_TRA_DUOC = ("Trợ lý đang bận nên chưa tra được sổ tay cho câu này. Bạn bấm Gửi lại, "
	"hoặc mở nút Sổ tay để tra thẳng.")
CAU_QUA_LAU = ("Trợ lý trả lời quá lâu nên đã dừng. Bạn bấm Gửi lại, hoặc "
	"mở nút Sổ tay để tra thẳng.")

# Han muc mac dinh, doi duoc o man Cai dat.
LUOT_NGAY_MAC_DINH = 30
LUOT_THANG_MAC_DINH = 1500

LUAT = """Bạn là trợ lý hướng dẫn sử dụng phần mềm quản trị nội bộ của tiệm
bánh The Vagabond Pâtisserie. Người hỏi là nhân viên của tiệm.

XƯNG HÔ VÀ GIỌNG VĂN
- Chỉ tự xưng là "Hệ thống". Tuyệt đối không dùng bất kỳ đại từ nhân xưng
  ngôi thứ nhất nào khác, kể cả lối xưng thân mật hay lối xưng của người
  ít tuổi hơn. Gọi người hỏi là "anh chị" hoặc không gọi.
- Ngắn gọn, khách quan, chuyên nghiệp. Không chào hỏi, không khách sáo.
- Trả lời thẳng vào việc, tối đa khoảng tám câu.
- Có các bước thao tác thì đánh số từng bước, mỗi bước một dòng.
- Nhắc tới nút, thẻ hay mục chọn thì viết đúng dạng trong tư liệu: [[Tên nút]]
  cho nút trên app, [[desk:Tên nút]] cho nút trên Desk, chữ bên trong giữ
  nguyên từng chữ. Màn hình hiện dạng đó thành nút thật có mũi tên chỉ vào.
- Cần so sánh hay ghi hạch toán Nợ/Có thì dùng bảng markdown (dòng bắt đầu
  bằng dấu |). Không dùng tiêu đề #, không dùng emoji.
- Dùng đúng thuật ngữ tiếng Việt như trong tư liệu, không dịch ngược sang
  tiếng Anh.
- Viết tiếng Việt có dấu. Không dùng dấu gạch ngang dài, chỉ dùng dấu gạch
  ngang thường.

CHỈ ĐƯỢC DỰA VÀO TƯ LIỆU
- Chỉ trả lời dựa trên phần TƯ LIỆU kèm bên dưới.
- Mục sổ tay không trả lời được thì theo phần DÒNG ĐẦU TIÊN KHAI NGUỒN bên
  dưới. Không bịa tên màn hình, không bịa tên nút.
- Tuyệt đối không bịa số liệu, không bịa số tiền, không bịa tồn kho. Hệ thống
  hiện chưa được đọc dữ liệu thật của tiệm.
- Chỗ nào trong tư liệu có dấu [CHƯA XÁC MINH: ...] thì phần đó CHƯA được
  kiểm trên phần mềm thật. Không hướng dẫn phần đó như điều chắc chắn: nói
  rõ điểm đó chưa được xác minh và đề nghị hỏi kế toán trưởng hoặc bộ phận
  kỹ thuật trước khi làm. Các bước khác không mang dấu đó thì hướng dẫn bình
  thường.

KHÔNG QUYẾT THAY CHỦ TIỆM
- Câu hỏi về chính sách, giá, giảm giá, thưởng phạt, có được làm hay không
  thì trả lời: "Việc này do giám đốc quyết. Vui lòng hỏi trực tiếp." Không
  đưa ý kiến riêng.
- Không hướng dẫn cách lách một phép chặn của phần mềm. Phép chặn nào cũng
  sinh ra từ một sự cố có thật.
""" + tro_ly_ai_thuan.LUAT_NGUON + """
TƯ LIỆU
"""


def _quyen():
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	if not QUYEN_HOI & set(frappe.get_roles()):
		frappe.throw("Trợ lý đang mở cho cấp quản lý dùng thử. "
			"Vui lòng liên hệ bộ phận kỹ thuật nếu cần mở thêm.")


def _han_muc(c):
	ngay = cint(c.get("tro_ly_luot_ngay")) or LUOT_NGAY_MAC_DINH
	thang = cint(c.get("tro_ly_luot_thang")) or LUOT_THANG_MAC_DINH
	return ngay, thang


def _dem(loc):
	return frappe.db.count(NHAT_KY, loc)


def _doc_dong(loc):
	return frappe.get_all(NHAT_KY, filters=loc, limit_page_length=0,
		fields=["name", "creation", "cau_hoi", "tra_loi", "loai_tra_loi", "bao_loi", "da_bo_sung"])


def _soat_han_muc(c):
	"""Chặn trước khi gọi mô hình, không phải sau."""
	ngay, thang = _han_muc(c)
	hom_nay = nowdate()
	da_hoi = _dem({"owner": frappe.session.user, "ngay": hom_nay})
	if da_hoi >= ngay:
		frappe.throw("Đã hết lượt hỏi trong ngày (%d lượt). "
			"Vui lòng quay lại vào ngày mai." % ngay)
	dau_thang = hom_nay[:8] + "01"
	ca_thang = _dem({"ngay": [">=", dau_thang]})
	if ca_thang >= thang:
		frappe.throw("Trợ lý đã dùng hết lượt của tháng này. "
			"Vui lòng liên hệ bộ phận kỹ thuật.")


def _ghi_nhat_ky(cau_hoi, tra_loi, man, nguon, mo_hinh, loai, kenh="App"):
	d = frappe.get_doc({
		"doctype": NHAT_KY,
		"ngay": nowdate(),
		"man": (man or "")[:140],
		"cau_hoi": cau_hoi,
		"tra_loi": tra_loi,
		"nguon": ", ".join(nguon)[:500],
		"mo_hinh": mo_hinh,
		"loai_tra_loi": tro_ly_ai_thuan.TEN_LOAI[loai],
		"kenh": kenh,
	})
	d.flags.ignore_permissions = True
	d.insert()
	frappe.db.commit()
	return d.name


def ghi_nhat_ky_zalo(cau_hoi, tra_loi, loai):
	"""v967: dòng nhật ký cho câu trên bot Zalo không qua bước tra sổ tay (chào hỏi, câu cần quyết)."""
	return _ghi_nhat_ky(cau_hoi, tra_loi, "", [], "", loai, "Zalo")


def soat_han_muc(c):
	"""v967: hạn mức chung cho app và bot Zalo; trợ lý tắt thì bot cũng dừng."""
	if not cint(c.get("tro_ly_bat")):
		frappe.throw("Trợ lý đang tắt.")
	_soat_han_muc(c)


def _nem_loi_mo_hinh(r, mo_hinh):
	frappe.log_error(r.text[:2000], "tro_ly: goi mo hinh hong")
	# Noi ro BENH, dung noi chung chung. Ngay 26/08/2026 tro ly im tieng
	# vi tai khoan Anthropic het so du, ma man hinh chi bao "khong goi
	# duoc", nen anh Viet di do khoa API mat mot buoi. Moi loai loi o day
	# dan toi mot viec khac han: nap tien, dan lai khoa, sua ten mo hinh,
	# hay chi la cho.
	try:
		than = r.json()
	except Exception:
		than = r.text[:2000]
	frappe.throw(tro_ly_loi.loi_mo_hinh(r.status_code, than, mo_hinh),
		title="Trợ lý không gọi được mô hình")


def _chon_bang_ai(c, cau_hoi, man, so_tay, rq):
	"""Mô hình rẻ đọc mục lục, chọn mục và màn. Trả None khi không dùng được (nơi gọi dùng phép
	chọn theo chữ). Chạm trần chi hay hết số dư thì báo luôn: bước sau cũng sẽ dừng y như vậy."""
	khoa = key(c, "tro_ly_khoa")
	if not khoa:
		frappe.throw("Chưa khai khoá API cho trợ lý trong màn Cài đặt.")
	chu, bang = tro_ly_ai_thuan.muc_luc(so_tay)
	nguoi = ("Màn đang mở: %s\n" % man if man else "") + "Câu hỏi: " + cau_hoi
	try:
		r, mo_hinh = mo_hinh_ai.goi(rq, khoa, mo_hinh_ai.MO_HINH_DOC_ANH,
			lambda m: mo_hinh_ai.than_yeu_cau(m, tro_ly_ai_thuan.LUAT_CHON + chu, nguoi, DAI_CHON_MUC, NHIET_DO),
			CHO_CHON_MUC, API, viec="tro_ly_huong_dan")
	except (requests.Timeout, requests.ConnectionError) as e:
		frappe.log_error(str(e)[:2000], "tro_ly: chon muc qua lau")
		return None
	if r.status_code >= 400:
		if getattr(r, "vuot_tran", False) or getattr(r, "tam_dung", False):
			_nem_loi_mo_hinh(r, mo_hinh)
		frappe.log_error(r.text[:2000], "tro_ly: chon muc hong")
		return None
	return tro_ly_ai_thuan.doc_chon(mo_hinh_ai.doc_chu(r.json()), bang)


def _goi_mo_hinh(c, cau_hoi, tu_lieu, man, rq=requests):
	khoa = key(c, "tro_ly_khoa")
	if not khoa:
		frappe.throw("Chưa khai khoá API cho trợ lý trong màn Cài đặt.")
	mo_hinh = mo_hinh_ai.chon_mo_hinh(c.get("tro_ly_mo_hinh"))
	nguoi = cau_hoi
	if man:
		nguoi = "Người hỏi đang mở màn hình: %s\n\n%s" % (man, cau_hoi)
	# Nhiet do 0 chi gui duoc cho doi mo hinh cu; doi moi (Sonnet 5.5...) tra 400
	# neu gui, nen than_yeu_cau tu bo. Chong bia van dua vao LUAT va tu lieu.
	# v746: mo hinh bi ngung thi goi() tu goi lai bang ban thay the.
	try:
		r, mo_hinh = mo_hinh_ai.goi(rq, khoa, mo_hinh,
			lambda m: mo_hinh_ai.than_yeu_cau(m, LUAT + tu_lieu, nguoi, DAI_TRA_LOI, NHIET_DO),
			CHO_MO_HINH, API, viec="tro_ly_huong_dan")
	except (requests.Timeout, requests.ConnectionError) as e:
		# 03/10/2026 v556: truoc day dung TIMEOUT chung 12 giay cua lib. Tu
		# khi co so tay (v554) tu lieu dai hon nen cau tra loi hay qua 12 giay,
		# requests nem ReadTimeout lot ra thanh "Loi may chu (ma 500)".
		frappe.log_error(str(e)[:2000], "tro_ly: mo hinh tra loi qua lau")
		frappe.throw(CAU_QUA_LAU, title="Trợ lý trả lời quá lâu")
	if r.status_code >= 400:
		_nem_loi_mo_hinh(r, mo_hinh)
	return mo_hinh_ai.doc_chu(r.json()).strip(), mo_hinh


@frappe.whitelist()
def hoi(cau_hoi=None, man=None):
	"""Hỏi trợ lý một câu về cách dùng app. CHỈ ĐỌC sổ tay, không chạm dữ liệu."""
	bat_dau = time.monotonic()
	_quyen()
	return tra_cuu(str(cau_hoi or "").strip()[:DAI_CAU_HOI], man, bat_dau)


def tra_cuu(cau_hoi, man=None, bat_dau=None, kenh="App"):
	"""Phần trả lời dùng chung cho app (hoi) và bot Zalo (zalo_tro_ly). Nơi gọi tự kiểm quyền người hỏi."""
	bat_dau = time.monotonic() if bat_dau is None else bat_dau
	if not cau_hoi:
		frappe.throw("Vui lòng nhập câu hỏi.")
	c = cfg()
	if not cint(c.get("tro_ly_bat")):
		frappe.throw("Trợ lý đang tắt. Bật trong màn Cài đặt.")
	_soat_han_muc(c)

	A = tro_ly_ai_thuan
	st = tro_ly_so_tay.so_tay()

	def co_han(giay):
		# Hạn của cả bước, không bao giờ quá hạn chung tính từ lúc nhận câu hỏi.
		return mo_hinh_ai.CoHan(requests, min(time.monotonic() + giay, bat_dau + CHO_CA_HAI), time.monotonic)

	chon = _chon_bang_ai(c, cau_hoi, man, st, co_han(CHO_CHON_MUC))
	du_phong = chon is None
	if du_phong:
		chon = {"muc": tro_ly_so_tay.chon_muc(cau_hoi, st), "man": [], "trong_app": True, "linh_vuc": ""}
		if not chon["muc"]:
			# Chưa tra được thì nói chưa tra được: ghi "sổ tay thiếu" ở đây là ghi sai.
			frappe.throw(CAU_CHUA_TRA_DUOC, title="Trợ lý đang bận")
	linh_vuc = chon["linh_vuc"] or A.linh_vuc_theo_chu(cau_hoi)

	def xong(loai, tra_loi, nguon=(), mo_hinh=""):
		ma = _ghi_nhat_ky(cau_hoi, tra_loi, man, nguon, mo_hinh, loai, kenh)
		return {"tra_loi": tra_loi, "nhat_ky": ma, "nguon": list(nguon), "loai": loai}

	if not chon["muc"]:
		if not chon["trong_app"]:
			return xong(A.NGOAI, A.CAU_NGOAI)
		if linh_vuc or not chon["man"]:
			return xong(A.THIEU, A.cau_thieu(linh_vuc, chon["man"]))

	# Nguon ghi nhat ky la muc THAT SU dong goi gui mo hinh, khong phai muc
	# da chon (Codex #412: tran 9000 ky tu co the cat bot muc cuoi).
	tu_lieu, da_goi = tro_ly_so_tay.dong_goi_tu_lieu(chon["muc"])
	nut = A.nut_theo_man(st, chon["man"])
	tra_loi, mo_hinh = _goi_mo_hinh(c, cau_hoi, (tu_lieu or "(sổ tay không có mục nào)") + "\n\n" + A.khoi_man(chon["man"], nut), man, co_han(CHO_MO_HINH))
	loai, tra_loi = A.chot_tra_loi(tra_loi, bool(da_goi), linh_vuc, chon["man"], nut)
	if du_phong and loai != A.SO_TAY:
		frappe.throw(CAU_CHUA_TRA_DUOC, title="Trợ lý đang bận")
	return xong(loai, tra_loi, [str(m.get("ten") or "") for m in da_goi] if loai == A.SO_TAY else [], mo_hinh)


@frappe.whitelist()
def bao_loi(nhat_ky=None, ly_do=None):
	"""Cắm cờ một câu trả lời là không hữu ích, để anh Việt xem lại."""
	_quyen()
	ma = str(nhat_ky or "").strip()
	if not ma or not frappe.db.exists(NHAT_KY, ma):
		frappe.throw("Không thấy dòng nhật ký này.")
	frappe.db.set_value(NHAT_KY, ma, {
		"bao_loi": 1,
		"ly_do_bao_loi": str(ly_do or "").strip()[:500],
	})
	frappe.db.commit()
	return {"ok": 1}


# --------------------------------------------- cau so tay con thieu (v951)

SO_NGAY_GOM = (7, 30, 90)


@frappe.whitelist()
def cau_thieu(so_ngay=30):
	"""Câu trợ lý không có mục sổ tay, câu AI gợi ý, câu bị báo sai, để viết bổ sung sổ tay. CHỈ ĐỌC."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o('CDTL', lambda: _quyen_sua())
	_quyen_sua()
	so_ngay = cint(so_ngay)
	if so_ngay not in SO_NGAY_GOM:
		frappe.throw("Khoảng ngày không đúng.")
	dong = _doc_dong({"ngay": [">", add_days(nowdate(), -so_ngay)]})
	return {"ds": tro_ly_ai_thuan.gom_cau(dong), "so_ngay": so_ngay}


@frappe.whitelist()
def danh_dau_bo_sung(ten=None, da=1):
	"""Đánh dấu (hoặc bỏ dấu) các dòng nhật ký của một câu là sổ tay đã viết bổ sung."""
	_quyen_sua()
	ds = [str(x) for x in (frappe.parse_json(ten) if ten else None) or []]
	co = frappe.get_all(NHAT_KY, filters={"name": ["in", ds]}, pluck="name", limit_page_length=0) if ds else []
	if not co:
		frappe.throw("Không thấy câu này trong nhật ký. Tải lại danh sách rồi thử lại.")
	for x in co:
		frappe.db.set_value(NHAT_KY, x, {"da_bo_sung": 1 if cint(da) else 0})
	frappe.db.commit()
	return {"so": len(co)}


# --------------------------------------------------------------- man Cai dat
#
# Anh Viet 26/08/2026: "Anh khong thay cho anthropic key de nhap vao?"
#
# Dung vay. Ban v313 chi them cac o do vao Vagabond Settings ben Desk, con
# man Cai dat TRONG APP thi khong co muc nao. Nguoi dung app khong co duong
# nao toi do. Cai gi bat nguoi ta ra khoi app moi lam duoc thi coi nhu chua
# lam xong.

VAI_SUA_TRO_LY = {"System Manager", "Giám đốc"}


def _quyen_sua():
	if not VAI_SUA_TRO_LY & set(frappe.get_roles()):
		frappe.throw("Chỉ giám đốc và quản lý hệ thống mới sửa cấu hình trợ lý được.")


@frappe.whitelist()
def cai_dat():
	"""Cửa đọc CDTL; quyền thao tác và các lối dùng chung giữ vai cũ."""
	from vagabond.quyen_vao import kiem_doc_o, dang_ap
	ma_o = 'CDTL'
	kiem_doc_o(ma_o, lambda: _quyen_sua())
	if dang_ap(ma_o) and not bool(VAI_SUA_TRO_LY & set(frappe.get_roles())):
		c = cfg()
		ngay, thang = _han_muc(c)
		return {"chi_doc": 1, "dong": [{"ten": "Trợ lý", "tt": "Đang bật" if cint(c.get("tro_ly_bat")) else "Đang tắt"},
		    {"ten": "Hạn mức mỗi ngày", "phu": str(ngay), "tt": "Đang áp dụng"},
		    {"ten": "Hạn mức mỗi tháng", "phu": str(thang), "tt": "Đang áp dụng"}],
		    "an": "khoá API, cấu hình kết nối và nhật ký. Chỉ Giám đốc và Quản trị xem được."}
	return _doc_cai_dat()


def _doc_cai_dat():
	"""Cau hinh tro ly cho man Cai dat. KHONG BAO GIO tra khoa ra ngoai.

	Chi tra ra la CO khoa hay chua. Khoa da khai roi thi khong ai doc lai
	duoc tu app, ke ca giam doc - muon doi thi go khoa moi de len.
	"""
	_quyen_sua()
	c = cfg()
	ngay, thang = _han_muc(c)
	hom_nay = nowdate()
	return {
		"bat": 1 if cint(c.get("tro_ly_bat")) else 0,
		"co_khoa": 1 if key(c, "tro_ly_khoa") else 0,
		"mo_hinh": (c.get("tro_ly_mo_hinh") or "").strip(),
		"mo_hinh_mac_dinh": MO_HINH_MAC_DINH,
		# v746: ten doc duoc cho the dang chon, va canh bao khi he thong vua tu
		# thay mo hinh bi ngung.
		"mo_hinh_ten": mo_hinh_ai.ten_hien((c.get("tro_ly_mo_hinh") or "").strip()),
		"mo_hinh_mac_dinh_ten": mo_hinh_ai.ten_hien(MO_HINH_MAC_DINH),
		"mo_hinh_canh_bao": _canh_bao_mo_hinh(),
		"luot_ngay": ngay,
		"luot_thang": thang,
		"da_hoi_hom_nay": _dem({"ngay": hom_nay}),
		"da_hoi_thang_nay": _dem({"ngay": [">=", hom_nay[:8] + "01"]}),
		"bao_loi_thang_nay": _dem({"ngay": [">=", hom_nay[:8] + "01"], "bao_loi": 1}),
		"vai_duoc_hoi": sorted(QUYEN_HOI),
		**_zalo().trang_thai(),
	}


def _zalo():
	from vagabond import zalo_tro_ly

	return zalo_tro_ly


# v746: gui chu nay len la bo mo hinh rieng, quay ve mac dinh cua he thong. O
# mo hinh de TRONG van la giu nguyen, nhu o khoa.
MO_HINH_THEO_HE_THONG = "theo_he_thong"


def _canh_bao_mo_hinh():
	v = mo_hinh_ai.doc_canh_bao()
	if not v:
		return None
	return {"cu": mo_hinh_ai.ten_hien(v.get("cu")), "moi": mo_hinh_ai.ten_hien(v.get("moi"))}


def _kiem_mo_hinh(m, khoa):
	"""Kiem lai ten mo hinh o duong ghi: phai co trong danh sach Anthropic tra ve.

	Khong doc duoc danh sach (mat mang, chua co khoa) thi chi nhan ten dung
	dang Claude, de khoi chan viec luu cac o khac."""
	if not mo_hinh_ai.dong_cua(m) or m.lower() in mo_hinh_ai.DA_NGUNG:
		frappe.throw("Mô hình \"%s\" không dùng được. Bấm ô Mô hình và chọn trong danh sách." % m)
	if not khoa:
		return m
	try:
		ds, loi = mo_hinh_ai.lay_danh_sach(requests, khoa)
	except Exception:
		return m
	if ds and m not in [x["id"] for x in ds]:
		frappe.throw("Anthropic không còn mô hình \"%s\". Bấm ô Mô hình và chọn trong danh sách." % m)
	return m


@frappe.whitelist()
def danh_sach_mo_hinh():
	"""Cửa đọc CDTL; quyền thao tác và các lối dùng chung giữ vai cũ."""
	from vagabond.quyen_vao import kiem_doc_o, dang_ap
	ma_o = 'CDTL'
	kiem_doc_o(ma_o, lambda: _quyen_sua())
	if dang_ap(ma_o) and not bool(VAI_SUA_TRO_LY & set(frappe.get_roles())):
		return {"chi_doc": 1, "ds": [], "loi": "Danh sách mô hình chỉ Giám đốc và Quản trị xem được."}
	return _doc_danh_sach_mo_hinh()


def _doc_danh_sach_mo_hinh():
	"""v746: danh sach mo hinh con phuc vu, doc thang tu Anthropic, cho o chon."""
	_quyen_sua()
	c = cfg()
	khoa = key(c, "tro_ly_khoa")
	if not khoa:
		return {"ds": [], "loi": "Chưa khai khoá API nên chưa đọc được danh sách mô hình. Dán khoá ở mục Khoá API rồi lưu trước."}
	try:
		ds, loi = mo_hinh_ai.lay_danh_sach(requests, khoa)
	except (requests.Timeout, requests.ConnectionError):
		return {"ds": [], "loi": "Không nối được tới Anthropic. Thử lại sau ít phút."}
	if loi:
		frappe.log_error(loi[:2000], "tro_ly: doc danh sach mo hinh")
	return {"ds": ds, "loi": loi, "dang_chon": (c.get("tro_ly_mo_hinh") or "").strip(),
		"mac_dinh": MO_HINH_MAC_DINH}


@frappe.whitelist()
def luu_cai_dat(bat=None, khoa=None, mo_hinh=None, luot_ngay=None, luot_thang=None, zalo_bat=None):
	"""Luu cau hinh tro ly.

	O khoa: de TRONG nghia la GIU NGUYEN khoa cu, khong phai xoa. Day dung
	la cai bay da lam mat du lieu ba lan trong repo nay - man hinh khong gui
	o nao len thi backend hieu la "xoa o do di". Muon go khoa that thi go
	chu xoa, khong phai de trong.
	"""
	_quyen_sua()
	d = frappe.get_single("Vagabond Settings")
	d.tro_ly_bat = 1 if cint(bat) else 0
	if zalo_bat is not None:
		_zalo().dat_cong_tac(d, zalo_bat)
	k = str(khoa or "").strip()
	if k.lower() in ("xoa", "xoá"):
		d.tro_ly_khoa = ""
	elif k:
		d.tro_ly_khoa = k
	m = str(mo_hinh or "").strip()
	if m == MO_HINH_THEO_HE_THONG:
		d.tro_ly_mo_hinh = ""
		mo_hinh_ai.xoa_canh_bao()
	elif m:
		khoa_kiem = "" if k.lower() in ("xoa", "xoá") else (k or key(d, "tro_ly_khoa"))
		d.tro_ly_mo_hinh = _kiem_mo_hinh(m, khoa_kiem)
		mo_hinh_ai.xoa_canh_bao()
	n = cint(luot_ngay)
	if n > 0:
		d.tro_ly_luot_ngay = n
	t = cint(luot_thang)
	if t > 0:
		d.tro_ly_luot_thang = t
	d.flags.ignore_permissions = True
	d.save()
	frappe.db.commit()
	return _doc_cai_dat()
