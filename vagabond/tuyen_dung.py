# -*- coding: utf-8 -*-
"""Phân hệ Tuyển dụng (v622).

Anh Việt 30/10/2026, sau bản đề xuất đối chiếu Greenhouse, Workstream, Base,
MISA AMIS (project doc de-xuat-phan-he-tuyen-dung-30-10-2026):

  1. Làm ngay trong app Vagabond, không cài HRMS.
  2. Mọi quản lý bộ phận xem hồ sơ ứng viên và chốt nhận người.
  3. (TopCV: soạn email hỏi, kết nối API làm sau khi TopCV trả lời.)
  4. Ứng viên BẮT BUỘC tích đồng ý lưu hồ sơ khi nộp.
  5. Buổi làm thử ở bếp và quầy CÓ trả công.
  6. Mục Tuyển dụng trên web lấy thẳng từ app: bật, tắt vị trí trên app là web
     đổi theo, giống ưu đãi (v589). Ứng viên bấm "Ứng tuyển" mở form /ung-tuyen
     ghi thẳng vào app, không còn mở email.

Bài học gốc của lao động theo ca (Workstream, HigherMe): người tốt nộp nhiều nơi
cùng lúc, ai gọi lại trước thì giữ được người. Nên phân hệ đo và báo đúng một
thứ trước tiên: hồ sơ nào quá 24 giờ chưa ai liên hệ.

Dữ liệu cá nhân (Luật Bảo vệ dữ liệu cá nhân 2025, hiệu lực 01/01/2026): chỉ
hỏi thông tin phục vụ tuyển dụng; hết hạn lưu đã ghi trong câu đồng ý thì máy
xoá thông tin cá nhân của người KHÔNG được nhận, giữ lại dòng trống tên để
thống kê theo kênh (QT-20: không xoá cứng dòng nghiệp vụ).
"""

# ------------------------------------------------------------------ phần thuần

import json
import re
from datetime import datetime, timedelta
from urllib.parse import quote

VT = "Vagabond Vi Tri Tuyen"
UV = "Vagabond Ung Vien"

HINH_THUC = ("Toàn thời gian", "Bán thời gian", "Thời vụ", "Thực tập")
CA_RANH = ("Sáng", "Chiều", "Tối", "Cuối tuần", "Linh hoạt")
NGUON = ("Web Vagabond", "QR tại cửa hàng", "TopCV", "Trang việc làm khác", "Facebook, Zalo",
	"Người quen giới thiệu", "Đến trực tiếp")
NGUON_WEB = ("Web Vagabond", "QR tại cửa hàng")

# Trạng thái một lượt ứng tuyển. Mã lưu chính là chữ hiển thị.
MOI, LIEN_HE, HEN_PV, LAM_THU, DE_NGHI, NHAN_VIEC, DUNG = (
	"Mới nhận", "Đã liên hệ", "Hẹn phỏng vấn", "Làm thử", "Đề nghị nhận việc", "Đã nhận việc", "Dừng")
TRANG_THAI = (MOI, LIEN_HE, HEN_PV, LAM_THU, DE_NGHI, NHAN_VIEC, DUNG)
# Trạng thái cần ngày giờ hẹn (ứng viên phải biết tới lúc nào).
CAN_HEN = (HEN_PV, LAM_THU)
# Thanh tiến độ 4 bước (anh Việt 30/10/2026: "tuyển dụng là một quá trình, cần
# thanh tiến độ 1-2-3-4"). Đây là NGUỒN DUY NHẤT gom trạng thái vào bước; app
# nhận qua tong_quan (khoá "buoc"), không tự chia lại.
BUOC = (("Liên hệ", (MOI, LIEN_HE)), ("Phỏng vấn", (HEN_PV,)), ("Làm thử", (LAM_THU,)),
	("Nhận việc", (DE_NGHI, NHAN_VIEC)))
# v631 (anh Việt 02/11/2026, duyệt mẫu "Loại ứng viên"): hồ sơ Dừng hiện trên app là
# "Đã loại"; giá trị lưu vẫn là "Dừng" để hồ sơ cũ và báo cáo không đổi. Lý do bắt
# buộc chọn một; "Khác" thì phải ghi thêm.
TEN_DUNG = "Đã loại"
LY_DO_DUNG = ("Thiếu kinh nghiệm", "Lương mong muốn cao", "Ca làm không khớp", "Ở xa",
	"Không liên lạc được", "Ứng viên rút", "Không đạt làm thử", "Khác")
LY_DO_KHAC = "Khác"
VONG = ("Phỏng vấn", "Làm thử")
KET_LUAN = ("Nên nhận", "Cân nhắc", "Không nên nhận")

GIO_GOI_LAI = 24
LO_NHAC = 200
TRANG_NHAC_TOI_DA = 25
# Tin Zalo tuyển dụng chép tên, số ứng viên vào sổ tin (Vagabond Tin Kenh.noi_dung);
# hết hạn lưu thì xoá luôn bản chép đó (Codex #518).
MA_TIN_TUYEN_DUNG = ("ns_ung_vien_moi", "ns_ung_vien_qua_han", "bgd_ung_vien_qua_han")
# v817: hồ sơ chưa ai gọi quá 3 ngày thì lên giám đốc (bậc nhắc anh Việt chốt 14/12/2026).
GIO_LEN_GIAM_DOC = 72
CAU_TIN_DA_XOA = "Tin tuyển dụng: đã xoá thông tin ứng viên theo hạn lưu hồ sơ."
THANG_LUU = 12
# Tiêu chí mặc định khi vị trí chưa khai, theo nhóm việc. Anh Việt sửa ở màn vị trí.
TIEU_CHI_MAC_DINH = ("Thái độ, giao tiếp", "Nhanh nhẹn, chịu được giờ cao điểm",
	"Ca rảnh khớp lịch tiệm", "Vệ sinh, an toàn thực phẩm")
TOI_DA_TIEU_CHI = 8

# v625 (anh Việt 31/10/2026, "em tự thêm là được"): CV được gửi sang dịch vụ AI để
# đọc và tóm tắt, nên câu đồng ý nói rõ việc đó và nói rõ AI không quyết thay người.
CAU_DONG_Y = ("Tôi đồng ý để Công ty TNHH Patisserie Vagabond dùng thông tin trên cho việc tuyển dụng "
	"và lưu hồ sơ trong %d tháng để liên hệ khi có vị trí phù hợp. Tôi đồng ý để CV và câu trả lời được gửi "
	"qua dịch vụ AI (Anthropic) để đọc và tóm tắt cho người tuyển dụng; quyết định nhận người do quản lý "
	"Vagabond đưa ra sau phỏng vấn. Tôi có thể yêu cầu xoá hồ sơ bất cứ lúc nào." % THANG_LUU)


class LoiNhap(ValueError):
	"""Dữ liệu người dùng gửi lên không hợp lệ; câu lỗi đọc được, nói việc làm tiếp."""


# Liên hệ ứng viên ngay từ app, như chăm sóc khách hàng (anh Việt 30/10/2026,
# chọn "mẫu tin + nhật ký"): quản lý gọi, nhắn Zalo hoặc SMS từ điện thoại của
# mình với tin soạn sẵn; mỗi lần liên hệ ghi vào nhật ký hồ sơ. Không tốn phí
# tin, không cần Zalo duyệt mẫu. Đây là NGUỒN DUY NHẤT của mẫu tin và kết quả
# cuộc gọi: app nhận qua tong_quan, chỉ điền chỗ trống.
HOTLINE = "0931 224 334"
KENH_LIEN_HE = ("Gọi", "Zalo", "SMS")
# (giá trị lưu, một dòng giải thích hiện dưới nút)
KET_QUA_GOI = (
	("Nghe máy", "Đã nói chuyện với ứng viên, hồ sơ chuyển sang Đã liên hệ."),
	("Hẹn gọi lại", "Ứng viên bận, hẹn gọi lại sau, hồ sơ chuyển sang Đã liên hệ."),
	("Không nghe máy", "Hồ sơ giữ Mới nhận, nhật ký ghi thêm một lần gọi."),
	("Sai số", "Số không liên lạc được. Không tìm được số khác thì bấm Loại, chọn Không liên lạc được."),
)
CHUYEN_SAU_GOI = ("Nghe máy", "Hẹn gọi lại")
CHO_TRONG = ("ten", "vi_tri", "gio", "noi_lam", "cong", "hotline")
# (mã, tên nút, một dòng giải thích, nội dung có chỗ trống {ten} {vi_tri} {gio} {noi_lam} {cong} {hotline})
MAU_TIN = (
	("da_nhan", "Đã nhận hồ sơ", "Báo đã nhận hồ sơ, quản lý sẽ gọi hẹn lịch.",
		"Chào {ten}, The Vagabond Pâtisserie đã nhận hồ sơ ứng tuyển vị trí {vi_tri} của bạn. "
		"Quản lý sẽ gọi bạn để hẹn lịch phỏng vấn trong 1 đến 2 ngày tới. Cần hỏi thêm, bạn gọi {hotline} nhé."),
	("hen_pv", "Hẹn phỏng vấn", "Gửi giờ và nơi phỏng vấn đã hẹn.",
		"Chào {ten}, The Vagabond Pâtisserie hẹn bạn phỏng vấn vị trí {vi_tri} lúc {gio} tại {noi_lam}. "
		"Bạn trả lời tin này để xác nhận giúp mình nhé. Cần đổi lịch, bạn gọi {hotline}."),
	("lam_thu", "Hẹn làm thử", "Gửi giờ, nơi làm thử và công buổi làm thử.",
		"Chào {ten}, mời bạn làm thử vị trí {vi_tri} lúc {gio} tại {noi_lam}. Buổi làm thử có trả công {cong}. "
		"Bạn tới sớm 10 phút nhé. Cần đổi lịch, bạn gọi {hotline}."),
	("nhan_viec", "Mời nhận việc", "Báo ứng viên đạt, quản lý sẽ gọi chốt ngày bắt đầu.",
		"Chào {ten}, chúc mừng bạn đã đạt vị trí {vi_tri} tại The Vagabond Pâtisserie. Quản lý sẽ gọi bạn "
		"để thống nhất ngày bắt đầu và giấy tờ cần mang. Cần hỏi thêm, bạn gọi {hotline}."),
	("cam_on", "Cảm ơn, chưa phù hợp", "Báo lịch sự khi lần này chưa nhận.",
		"Chào {ten}, cảm ơn bạn đã dành thời gian ứng tuyển vị trí {vi_tri} tại The Vagabond Pâtisserie. "
		"Lần này chúng mình chưa thể mời bạn tiếp. Khi có vị trí phù hợp, chúng mình sẽ liên hệ lại bạn."),
)
# Mẫu gợi ý sẵn theo trạng thái hồ sơ (quản lý vẫn đổi được).
MAU_THEO_TRANG_THAI = {"Mới nhận": "da_nhan", "Đã liên hệ": "da_nhan", "Hẹn phỏng vấn": "hen_pv",
	"Làm thử": "lam_thu", "Đề nghị nhận việc": "nhan_viec", "Đã nhận việc": "nhan_viec", "Dừng": "cam_on"}


def chuan_sdt(s):
	"""THUẦN: '+84 909.123.456' -> '0909123456'. '' nếu không phải số di động VN."""
	x = re.sub(r"[\s.()+-]", "", str(s or ""))
	if x.startswith("84"):
		x = "0" + x[2:]
	return x if re.fullmatch(r"0[35789]\d{8}", x) else ""


def _chu(v, toi_da, ten):
	v = re.sub(r"[ \t]+", " ", str(v or "")).strip()
	if len(v) > toi_da:
		raise LoiNhap("%s tối đa %s ký tự." % (ten, "{:,}".format(toi_da).replace(",", ".")))
	return v


def chuan_ca(ds):
	"""THUẦN: danh sách ca rảnh -> chuỗi gọn theo đúng thứ tự CA_RANH. Bỏ giá trị lạ."""
	if isinstance(ds, str):
		ds = [x.strip() for x in ds.split(",")]
	chon = set(ds or [])
	return ", ".join(c for c in CA_RANH if c in chon)


def chuan_ho_so(du_lieu, vi_tri_mo, nguon_mac_dinh="Web Vagabond"):
	"""THUẦN: dữ liệu form ứng tuyển -> dict sạch để ghi.

	vi_tri_mo: tập tên các vị trí đang nhận hồ sơ. Ứng viên chỉ nộp được vào
	vị trí đang mở; vị trí vừa tắt thì báo để chọn vị trí khác.
	Bắt buộc tích đồng ý (anh Việt 30/10/2026: bắt ứng viên tích giữ hồ sơ)."""
	if isinstance(du_lieu, str):
		if len(du_lieu) > 8000:
			raise LoiNhap("Hồ sơ quá dài. Rút ngắn phần giới thiệu rồi gửi lại.")
		try:
			du_lieu = json.loads(du_lieu)
		except ValueError:
			raise LoiNhap("Không đọc được hồ sơ. Tải lại trang rồi gửi lại.")
	if not isinstance(du_lieu, dict):
		raise LoiNhap("Không đọc được hồ sơ. Tải lại trang rồi gửi lại.")
	vt = str(du_lieu.get("vi_tri") or "").strip()
	if not vt or vt not in set(vi_tri_mo or ()):
		raise LoiNhap("Vị trí này đã ngừng nhận hồ sơ. Chọn một vị trí khác đang tuyển.")
	ten = _chu(du_lieu.get("ho_ten"), 120, "Họ tên")
	if len(ten) < 2:
		raise LoiNhap("Điền họ tên của bạn.")
	sdt = chuan_sdt(du_lieu.get("sdt"))
	if not sdt:
		raise LoiNhap("Điền số điện thoại di động Việt Nam, ví dụ 0909 123 456.")
	email = _chu(du_lieu.get("email"), 140, "Email")
	if email and not re.fullmatch(r"[^\s@<>]+@[^\s@<>]+\.[^\s@<>]{2,}", email):
		raise LoiNhap("Kiểm tra lại email, ví dụ ten@gmail.com, hoặc để trống.")
	cv = _chu(du_lieu.get("lien_ket_cv"), 500, "Đường dẫn CV")
	if cv and not re.fullmatch(r"https://[^\s<>\"']+", cv):
		raise LoiNhap("Đường dẫn CV phải bắt đầu bằng https://, ví dụ link Google Drive hoặc TopCV.")
	nguon = str(du_lieu.get("nguon") or nguon_mac_dinh).strip()
	if nguon not in NGUON:
		nguon = nguon_mac_dinh
	if not du_lieu.get("dong_y") in (True, 1, "1", "true"):
		raise LoiNhap("Tích ô đồng ý lưu hồ sơ để gửi. Chúng tôi chỉ dùng thông tin này cho việc tuyển dụng.")
	return {
		"vi_tri": vt, "ho_ten": ten, "sdt": sdt, "email": email,
		"khu_vuc": _chu(du_lieu.get("khu_vuc"), 120, "Khu vực đang ở"),
		"ca_ranh": chuan_ca(du_lieu.get("ca_ranh")),
		"kinh_nghiem": _chu(du_lieu.get("kinh_nghiem"), 1500, "Kinh nghiệm"),
		"gioi_thieu": _chu(du_lieu.get("gioi_thieu"), 1500, "Lời nhắn"),
		"lien_ket_cv": cv, "nguon": nguon,
		"nguoi_gioi_thieu": _chu(du_lieu.get("nguoi_gioi_thieu"), 120, "Người giới thiệu"),
		"dong_y": 1,
	}


def chuan_ho_so_moi(du_lieu, vi_tri_mo, form, co_cv, hom_nay):
	"""THUẦN (v625): hồ sơ từ form dựng theo câu hỏi -> (dict ghi hồ sơ, các dòng trả lời).

	Vị trí phải đang mở; bắt tích đồng ý (câu đồng ý nói rõ CV đi qua AI); câu trả
	lời đi qua tuyen_dung_form.chuan_tra_loi với ĐÚNG phép chuẩn số điện thoại
	của phân hệ."""
	from vagabond import tuyen_dung_form as tf
	vt = str(du_lieu.get("vi_tri") or "").strip()
	if not vt or vt not in set(vi_tri_mo or ()):
		raise LoiNhap("Vị trí này đã ngừng nhận hồ sơ. Chọn một vị trí khác đang tuyển.")
	if not du_lieu.get("dong_y") in (True, 1, "1", "true"):
		raise LoiNhap("Tích ô đồng ý lưu hồ sơ để gửi. Chúng tôi chỉ dùng thông tin này cho việc tuyển dụng.")
	try:
		cot, dong = tf.chuan_tra_loi(form, vt, du_lieu.get("tra_loi"), hom_nay, chuan_sdt, co_cv)
	except tf.LoiNhap as e:
		raise LoiNhap(str(e))
	nguon = "QR tại cửa hàng" if du_lieu.get("nguon") == "QR tại cửa hàng" else "Web Vagabond"
	nd = {"vi_tri": vt, "nguon": nguon, "dong_y": 1, "email": "", "nguoi_gioi_thieu": "", "gioi_thieu": ""}
	for k, v in cot.items():
		nd[k] = v
	# Ô cũ dài 120 ký tự; câu chữ ngắn của form cho 300, cắt cho vừa ô.
	nd["ho_ten"] = str(nd["ho_ten"])[:120]
	nd["nguoi_gioi_thieu"] = str(nd.get("nguoi_gioi_thieu") or "")[:120]
	return nd, dong


def han_luu(luc, thang=THANG_LUU):
	"""THUẦN: ngày hết hạn lưu hồ sơ, tính từ lúc đồng ý (cộng tròn tháng, ngày 31 lùi về cuối tháng)."""
	d = luc.date() if isinstance(luc, datetime) else luc
	m = d.month - 1 + int(thang)
	nam, thang_moi = d.year + m // 12, m % 12 + 1
	for ngay in (d.day, 30, 29, 28):
		try:
			return d.replace(year=nam, month=thang_moi, day=ngay)
		except ValueError:
			continue


def con_mo(vt, hom_nay):
	"""THUẦN: vị trí còn nhận hồ sơ không (bật Đang tuyển và chưa qua hạn)."""
	if not int(vt.get("dang_tuyen") or 0):
		return False
	kt = str(vt.get("ket_thuc") or "")[:10]
	return not (kt and kt < str(hom_nay)[:10])


def the_web(vt, hom_nay):
	"""THUẦN: một vị trí trên app -> một thẻ tuyển dụng đúng định dạng trang khách
	(chuyen-muc.js và web Vue cùng đọc). None khi vị trí không được hiện.

	v625: thêm phần cho thẻ ảnh và trang chi tiết (anh Việt chọn phương án A):
	lương tách riêng (đầy đủ và gọn), mô tả chia mục, yêu cầu tách "chúng tôi
	cần" và "quyền lợi", ảnh theo bộ phận, nhãn Tuyển gấp."""
	from vagabond import tuyen_dung_form as tf
	if not con_mo(vt, hom_nay):
		return None
	yc = [x.strip() for x in str(vt.get("yeu_cau") or "").splitlines() if x.strip()]
	if str(vt.get("muc_luong") or "").strip():
		yc.insert(0, "Mức lương: " + str(vt["muc_luong"]).strip())
	nhom = str(vt.get("ten_bo_phan") or "").strip() or "Cửa hàng"
	luong, con = tf.tach_luong(vt.get("muc_luong"), vt.get("yeu_cau"))
	can, quyen_loi = tf.chia_yeu_cau(con)
	anh = str(vt.get("anh_web") or "").strip()
	if not anh_web_hop_le(anh):
		anh = tf.anh_theo_nhom(nhom, vt.get("tieu_de"))
	return {
		"ma": str(vt.get("name")),
		"luong": luong, "luong_gon": tf.luong_gon(luong),
		"tuyen_gap": 1 if int(vt.get("tuyen_gap") or 0) else 0,
		"anh_the": anh,
		"muc": tf.chia_noi_dung(vt.get("noi_dung")),
		"can": can, "quyen_loi": quyen_loi,
		"id": "erp-td-" + str(vt.get("name")),
		"loai": "tuyen_dung", "vi_tri": "tuyen_dung", "hien": True, "nguon": "erp",
		"tieu_de": vt.get("tieu_de") or vt.get("name"),
		"noi_dung": str(vt.get("noi_dung") or "").strip(),
		"yeu_cau": "\n".join(yc),
		"noi_lam": str(vt.get("noi_lam") or "").strip(),
		"hinh_thuc": vt.get("hinh_thuc") or "",
		"ket_thuc": str(vt.get("ket_thuc") or "")[:10],
		"nhom": nhom,
		"anh": "", "email": "",
		"lien_ket": "/ung-tuyen?vt=" + str(vt.get("name")),
		"nut": "Ứng tuyển vị trí này",
	}


def anh_web_hop_le(u):
	"""THUẦN: ảnh thẻ web chỉ nhận ảnh công khai trong website (/files/, /assets/vagabond/)
	hoặc https; không nhận ảnh riêng tư hay đường dẫn lạ."""
	u = str(u or "").strip()
	if not u or len(u) > 300 or re.search(r"[\s\\\"'<>]", u):
		return False
	if u.startswith("/private/") or ".." in u or u.lower().split("?")[0].endswith(".svg"):
		return False
	return bool(re.match(r"(?:/files/|/assets/vagabond/|https://[^/@\s]+/)", u))


def trang_thai_web(vt, hom_nay):
	"""THUẦN: câu trạng thái của vị trí cho trình biên tập web và màn app."""
	if not int(vt.get("dang_tuyen") or 0):
		return "Đang tắt trên app, khách không thấy"
	if not con_mo(vt, hom_nay):
		return "Đã hết hạn nhận hồ sơ, khách không thấy"
	return "Khách đang thấy"


def tieu_chi_cua(vt):
	"""THUẦN: danh sách tiêu chí chấm của một vị trí (mỗi dòng một tiêu chí)."""
	ds = []
	for x in str((vt or {}).get("tieu_chi") or "").splitlines():
		x = x.strip(" -\t")
		if x and x not in ds:
			ds.append(x[:80])
	return ds[:TOI_DA_TIEU_CHI] or list(TIEU_CHI_MAC_DINH)


def chuan_vi_tri(du_lieu):
	"""THUẦN: form vị trí trên app -> dict sạch."""
	if isinstance(du_lieu, str):
		du_lieu = json.loads(du_lieu or "{}")
	if not isinstance(du_lieu, dict):
		raise LoiNhap("Không đọc được vị trí. Tải lại màn rồi lưu lại.")
	ten = _chu(du_lieu.get("tieu_de"), 140, "Tên vị trí")
	if len(ten) < 3:
		raise LoiNhap("Điền tên vị trí, ví dụ Thu ngân ca tối hoặc Phụ bếp Pastry.")
	ht = str(du_lieu.get("hinh_thuc") or HINH_THUC[0])
	if ht not in HINH_THUC:
		raise LoiNhap("Chọn hình thức làm việc trong danh sách.")
	kt = str(du_lieu.get("ket_thuc") or "").strip()[:10]
	if kt:
		try:
			datetime.strptime(kt, "%Y-%m-%d")
		except ValueError:
			raise LoiNhap("Hạn nhận hồ sơ không hợp lệ. Chọn lại ngày hoặc để trống.")
	try:
		so = du_lieu.get("so_can")
		so_can = 1 if so is None or str(so).strip() == "" else int(so)
		cong = int(float(str(du_lieu.get("cong_lam_thu") or 0).replace(".", "").replace(",", "")))
		gio = float(str(du_lieu.get("gio_lam_thu") or 0).replace(",", "."))
	except (TypeError, ValueError):
		raise LoiNhap("Số người cần, giờ làm thử và tiền công làm thử phải là số.")
	if not 1 <= so_can <= 50:
		raise LoiNhap("Số người cần từ 1 đến 50.")
	if cong < 0 or gio < 0 or gio > 12:
		raise LoiNhap("Giờ làm thử từ 0 đến 12, tiền công không âm.")
	tc = tieu_chi_cua({"tieu_chi": du_lieu.get("tieu_chi")}) if str(du_lieu.get("tieu_chi") or "").strip() else []
	return {
		"tieu_de": ten,
		"bo_phan": str(du_lieu.get("bo_phan") or "").strip(),
		"noi_lam": _chu(du_lieu.get("noi_lam"), 140, "Nơi làm"),
		"hinh_thuc": ht, "so_can": so_can,
		"dang_tuyen": 1 if du_lieu.get("dang_tuyen") in (True, 1, "1", "true") else 0,
		"ket_thuc": kt or None,
		"noi_dung": _chu(du_lieu.get("noi_dung"), 2000, "Mô tả công việc"),
		"yeu_cau": "\n".join(x.strip() for x in str(du_lieu.get("yeu_cau") or "").splitlines() if x.strip())[:3000],
		"muc_luong": _chu(du_lieu.get("muc_luong"), 140, "Mức lương"),
		"tuyen_gap": 1 if du_lieu.get("tuyen_gap") in (True, 1, "1", "true") else 0,
		"anh_web": _anh_web(du_lieu.get("anh_web")),
		"tieu_chi": "\n".join(tc),
		"cong_lam_thu": cong, "gio_lam_thu": gio,
	}


def _anh_web(u):
	u = str(u or "").strip()
	if u and not anh_web_hop_le(u):
		raise LoiNhap("Ảnh trên web phải là ảnh công khai của website. Chọn một ảnh có sẵn, tải ảnh lên hoặc để trống.")
	return u


def kiem_chuyen(cu, moi, lich_hen=None, ly_do=None):
	"""THUẦN: câu lỗi nếu không chuyển được trạng thái, '' nếu được.

	Quản lý được đi tới và lùi (hẹn lại, gọi lại), trừ hai điều: người đã nhận
	việc không quay lại vòng tuyển; dừng thì phải có lý do; hẹn thì phải có giờ."""
	if moi not in TRANG_THAI:
		return "Chọn trạng thái trong danh sách."
	if cu == NHAN_VIEC and moi != NHAN_VIEC:
		return "Ứng viên đã nhận việc. Có thay đổi thì ghi chú, không đưa lại về vòng tuyển."
	if moi in CAN_HEN and not lich_hen:
		return "Chọn ngày giờ hẹn %s để ứng viên biết lúc nào tới." % ("phỏng vấn" if moi == HEN_PV else "làm thử")
	if moi == DUNG and len(re.sub(r"\s+", " ", str(ly_do or "")).strip()) < 3:
		return "Chọn lý do loại để sau này còn biết vì sao."
	return ""


def cau_ly_do_loai(ly_do, ghi_them=None):
	"""THUẦN: (câu lý do lưu trên hồ sơ, câu lỗi) cho nút Loại.

	Lý do phải là một trong LY_DO_DUNG. "Khác" thì phải ghi thêm ít nhất 3 chữ;
	lý do khác mà có ghi thêm thì nối sau dấu chấm. Câu lưu tối đa 140 ký tự."""
	ly_do = re.sub(r"\s+", " ", str(ly_do or "")).strip()
	ghi = re.sub(r"\s+", " ", str(ghi_them or "")).strip()
	if ly_do not in LY_DO_DUNG:
		return "", "Chọn một lý do loại trong danh sách."
	if ly_do == LY_DO_KHAC:
		if len(ghi) < 3:
			return "", "Lý do Khác: ghi thêm vài chữ để sau này còn biết vì sao."
		return ghi[:140], ""
	return (ly_do + (". " + ghi if ghi else ""))[:140], ""


def link_ho_so(name):
	"""THUẦN: đường mở thẳng trang chi tiết một hồ sơ trên app (tin Zalo, nút chia sẻ)."""
	return "/tuyen-dung?mo=" + quote(str(name or ""), safe="")


def so_buoc(trang_thai):
	"""THUẦN: bước 1 đến 4 của một trạng thái; 0 nếu không thuộc bước nào (Dừng)."""
	for i, (_ten, ds) in enumerate(BUOC):
		if trang_thai in ds:
			return i + 1
	return 0


def buoc_cua(row):
	"""THUẦN: vị trí của hồ sơ trên thanh tiến độ.

	so: bước đang ở (1 đến 4). xong: đã nhận việc, cả bốn bước xong. dung: dừng ở
	bước so (lấy từ trạng thái ngay trước khi dừng, ô dung_tu; hồ sơ cũ chưa có ô
	này thì coi như dừng ở bước 1)."""
	tt = row.get("trang_thai")
	if tt == DUNG:
		return {"so": so_buoc(row.get("dung_tu")) or 1, "xong": 0, "dung": 1}
	return {"so": so_buoc(tt) or 1, "xong": 1 if tt == NHAN_VIEC else 0, "dung": 0}


def buoc_app():
	"""Bốn bước cho app vẽ thanh tiến độ và xếp lựa chọn Cập nhật theo bước."""
	return [{"so": i + 1, "ten": ten, "tt": list(ds)} for i, (ten, ds) in enumerate(BUOC)]


def qua_han_goi(row, bay_gio, gio=GIO_GOI_LAI):
	"""THUẦN: hồ sơ còn Mới nhận, CHƯA AI liên hệ lần nào, mà đã nộp quá `gio` giờ.

	Đã gọi mà ứng viên không nghe máy thì hồ sơ vẫn Mới nhận nhưng đã có người
	gọi (lien_he_luc), không nhắc "chưa ai gọi" nữa."""
	if row.get("trang_thai") != MOI or row.get("lien_he_luc"):
		return False
	luc = row.get("creation")
	if isinstance(luc, str):
		try:
			luc = datetime.strptime(luc[:19], "%Y-%m-%d %H:%M:%S")
		except ValueError:
			return False
	return bool(luc) and luc <= bay_gio - timedelta(hours=gio)


def kiem_lien_he(kenh, ket_qua=None, mau=None):
	"""THUẦN: câu lỗi nếu một lần liên hệ ghi không hợp lệ, '' nếu được."""
	if kenh not in KENH_LIEN_HE:
		return "Chọn cách liên hệ: Gọi, Zalo hoặc SMS."
	if kenh == "Gọi" and ket_qua not in [k for k, _p in KET_QUA_GOI]:
		return "Chọn kết quả cuộc gọi."
	if mau and mau not in [m[0] for m in MAU_TIN]:
		return "Mẫu tin không có trong danh sách. Tải lại màn rồi chọn lại."
	return ""


def sau_lien_he(trang_thai, kenh, ket_qua=None):
	"""THUẦN: trạng thái hồ sơ sau một lần liên hệ.

	Chỉ đẩy Mới nhận sang Đã liên hệ, khi chắc ứng viên đã nhận được: nghe máy,
	hẹn gọi lại, hoặc quản lý đã gửi tin. Gọi không nghe hay sai số thì giữ
	nguyên. Hồ sơ đã ở vòng sau không bị kéo lùi."""
	if trang_thai != MOI:
		return trang_thai
	if kenh == "Gọi" and ket_qua not in CHUYEN_SAU_GOI:
		return MOI
	return LIEN_HE


def cau_lien_he(kenh, ket_qua=None, mau=None):
	"""THUẦN: một dòng nhật ký, ví dụ 'Gọi: Không nghe máy', 'Nhắn Zalo mẫu Hẹn phỏng vấn'."""
	if kenh == "Gọi":
		return "Gọi: %s" % ket_qua
	ten = dict((m[0], m[1]) for m in MAU_TIN).get(mau or "")
	return "Nhắn %s%s" % (kenh, " mẫu " + ten if ten else "")


def mau_tin_app():
	"""THUẦN: mẫu tin và kết quả cuộc gọi gửi cho app (app chỉ điền chỗ trống)."""
	return {
		"mau_tin": [{"k": m[0], "ten": m[1], "p": m[2], "noi_dung": m[3]} for m in MAU_TIN],
		"mau_theo_trang_thai": dict(MAU_THEO_TRANG_THAI),
		"ket_qua_goi": [{"k": k, "p": p} for k, p in KET_QUA_GOI],
		"hotline": HOTLINE,
	}


def diem_tb(diem):
	"""THUẦN: điểm trung bình (1 tới 4) của một phiếu chấm, bỏ ô chưa chấm."""
	so = []
	for v in (diem or {}).values():
		try:
			n = int(v)
		except (TypeError, ValueError):
			continue
		if 1 <= n <= 4:
			so.append(n)
	return round(sum(so) / len(so), 2) if so else 0


def chuan_phieu_cham(tieu_chi, diem, ket_luan, vong):
	"""THUẦN: kiểm một phiếu chấm. Trả dict điểm theo đúng danh sách tiêu chí."""
	if vong not in VONG:
		raise LoiNhap("Chọn vòng chấm: Phỏng vấn hay Làm thử.")
	if ket_luan not in KET_LUAN:
		raise LoiNhap("Chọn kết luận: Nên nhận, Cân nhắc hay Không nên nhận.")
	if isinstance(diem, str):
		diem = json.loads(diem or "{}")
	ra = {}
	for t in tieu_chi:
		v = (diem or {}).get(t)
		try:
			v = int(v)
		except (TypeError, ValueError):
			v = 0
		if not 1 <= v <= 4:
			raise LoiNhap("Chấm đủ các tiêu chí (1 đến 4 điểm), còn thiếu: %s." % t)
		ra[t] = v
	return ra


def an_danh(row):
	"""THUẦN: giá trị ghi đè khi hết hạn lưu. Giữ vị trí, nguồn, trạng thái, ngày
	để thống kê kênh; xoá mọi thông tin nhận ra được người."""
	return {
		"ho_ten": "Hồ sơ đã xoá theo hạn lưu", "sdt": "", "email": "", "khu_vuc": "",
		"kinh_nghiem": "", "gioi_thieu": "", "lien_ket_cv": "", "nguoi_gioi_thieu": "",
		"ca_ranh": "", "nhat_ky": "", "ly_do_dung": "", "da_an_danh": 1,
		# v625: CV, ảnh chân dung, sinh nhật, lương mong muốn và mọi chữ AI rút từ CV.
		"sinh_nhat": None, "luong_mong_muon": 0, "tep_cv": "", "anh_dai_dien": "", "ai_tom_tat": "",
		"ai_ket_qua": "", "ai_loi": "",
	}


def kiem_an_danh(row, cu_da_an_danh=0):
	"""THUẦN: hồ sơ đã xoá thông tin theo hạn thì không đường nào (Desk, API) được
	ghi lại thông tin nhận ra được người, cũng không mở lại cờ đã xoá (Codex #518
	vòng 3: các lượt xoá sau bỏ qua hồ sơ có cờ, thông tin ghi lại sẽ nằm mãi).

	Trả câu lỗi, '' nếu được lưu. Ô không phải thông tin cá nhân (trạng thái, vị
	trí, nguồn) vẫn sửa được."""
	if int(cu_da_an_danh or 0) and not int(row.get("da_an_danh") or 0):
		return "Hồ sơ này đã xoá thông tin theo hạn lưu, không mở lại được."
	if not int(row.get("da_an_danh") or 0):
		return ""
	khac = [k for k, v in an_danh({}).items() if k != "da_an_danh" and str(row.get(k) or "") != str(v or "")]
	if khac or any(str((d or {}).get("nhan_xet") or "").strip() for d in (row.get("danh_gia") or [])) \
			or any(str((d or {}).get("tra_loi") or "").strip() for d in (row.get("tra_loi") or [])):
		return "Hồ sơ này đã xoá thông tin theo hạn lưu, không ghi lại thông tin cá nhân được."
	return ""


def kiem_luu_tru(row, bay_gio):
	"""THUẦN: mọi đường tạo, sửa hồ sơ (app, web, Desk, API) phải có đồng ý lưu và
	hạn lưu, không thì nhịp xoá theo hạn không bao giờ chọn tới (Codex #518).

	Trả (câu lỗi, các ô cần điền thêm). Hồ sơ đã xoá thông tin thì bỏ qua."""
	if int(row.get("da_an_danh") or 0):
		return "", {}
	if not int(row.get("dong_y") or 0):
		return ("Hồ sơ ứng viên phải có xác nhận ứng viên đồng ý lưu hồ sơ. Thêm hồ sơ ở app: "
			"Nhân sự, Tuyển dụng, Thêm hồ sơ."), {}
	them = {}
	luc = row.get("dong_y_luc") or bay_gio
	if not row.get("dong_y_luc"):
		them["dong_y_luc"] = luc
	if not row.get("han_luu"):
		if isinstance(luc, str):
			try:
				luc = datetime.strptime(luc[:19], "%Y-%m-%d %H:%M:%S")
			except ValueError:
				luc = bay_gio
		them["han_luu"] = str(han_luu(luc))
	return "", them


def can_xoa(row, hom_nay):
	"""THUẦN: hồ sơ đã tới hạn xoá chưa. Người đã nhận việc chuyển sang hồ sơ
	nhân viên nên không xoá ở đây."""
	if int(row.get("da_an_danh") or 0) or row.get("trang_thai") == NHAN_VIEC:
		return False
	h = str(row.get("han_luu") or "")[:10]
	return bool(h) and h < str(hom_nay)[:10]


def tom_tat(rows, hom_nay, bay_gio):
	"""THUẦN: ba con số đầu màn: mới chưa gọi (và số quá 24 giờ), hẹn hôm nay,
	công làm thử chưa trả."""
	# "Chưa gọi": Mới nhận và chưa ai liên hệ lần nào (cùng điều kiện ô trang chủ).
	moi = [r for r in rows if r.get("trang_thai") == MOI and not r.get("lien_he_luc")]
	return {
		"moi": len(moi),
		"qua_han": len([r for r in moi if qua_han_goi(r, bay_gio)]),
		"hen_hom_nay": len([r for r in rows if r.get("trang_thai") in CAN_HEN
			and str(r.get("lich_hen") or "")[:10] == str(hom_nay)[:10]]),
		"cong_chua_tra": len([r for r in rows if float(r.get("tien_cong_thu") or 0) > 0
			and not int(r.get("da_tra_cong") or 0)]),
	}


def soan_tin_moi(r):
	"""THUẦN: (tiêu đề, dòng) tin Zalo khi có hồ sơ mới."""
	dong = ["%s · %s" % (r.get("ho_ten"), r.get("sdt")),
		"Vị trí: %s" % (r.get("ten_vi_tri") or r.get("vi_tri"))]
	phu = [x for x in (r.get("ca_ranh") and "Ca rảnh: " + r["ca_ranh"], r.get("khu_vuc") and "Ở " + r["khu_vuc"]) if x]
	if phu:
		dong.append(" · ".join(phu))
	dong.append("Nguồn: %s%s" % (r.get("nguon") or "Web Vagabond",
		(", giới thiệu bởi " + r["nguoi_gioi_thieu"]) if r.get("nguoi_gioi_thieu") else ""))
	dong.append("Gọi lại trong %d giờ, rồi cập nhật trên app: Nhân sự, Tuyển dụng." % GIO_GOI_LAI)
	return "Hồ sơ ứng tuyển mới", dong


def soan_tin_qua_han(r, bay_gio):
	"""THUẦN: (tiêu đề, dòng) tin nhắc hồ sơ quá 24 giờ chưa liên hệ."""
	luc = r.get("creation")
	if isinstance(luc, str):
		luc = datetime.strptime(luc[:19], "%Y-%m-%d %H:%M:%S")
	gio = int((bay_gio - luc).total_seconds() // 3600) if luc else GIO_GOI_LAI
	return "Hồ sơ quá %d giờ chưa ai gọi" % GIO_GOI_LAI, [
		"%s · %s" % (r.get("ho_ten"), r.get("sdt")),
		"Vị trí: %s · nộp cách đây %d giờ" % (r.get("ten_vi_tri") or r.get("vi_tri"), gio),
		"Người tốt nộp nhiều nơi cùng lúc. Gọi ngay rồi bấm Cập nhật trên app.",
	]


def soan_tin_len_giam_doc(r, bay_gio):
	"""THUẦN (rà #779): (tiêu đề, dòng) tin bậc giám đốc khi hồ sơ quá 72 giờ chưa ai gọi.

	Chỉ việc, vị trí, thời gian chờ. KHÔNG họ tên, số điện thoại hay thông tin liên hệ:
	tin đã nằm trong Zalo thì quyền mở app không bảo vệ được nữa. Ai cần gọi thì mở
	link hồ sơ (có kiểm quyền)."""
	luc = r.get("creation")
	if isinstance(luc, str):
		luc = datetime.strptime(luc[:19], "%Y-%m-%d %H:%M:%S")
	gio = int((bay_gio - luc).total_seconds() // 3600) if luc else GIO_LEN_GIAM_DOC
	return "Hồ sơ quá %d ngày chưa ai gọi" % (GIO_LEN_GIAM_DOC // 24), [
		"Vị trí: %s · đã chờ %d giờ" % (r.get("ten_vi_tri") or r.get("vi_tri") or "chưa ghi", gio),
		"Bộ phận tuyển dụng chưa liên hệ. Nhắc người phụ trách gọi ngay, hoặc chuyển hồ sơ sang Dừng nếu không cần.",
	]


# ------------------------------------------------------------------ chạm Frappe

import frappe  # noqa: E402

try:
	from frappe.rate_limiter import rate_limit
except Exception:  # bản Frappe giả của ca kiểm
	def rate_limit(**k):
		return lambda f: f

# Anh Việt 30/10/2026: "tất cả các bạn quản lý bộ phận". Lấy đúng các vai của
# những gói chức vụ bậc quản lý trong nguoi_dung.GOI (Quản lý cửa hàng, Quản lý
# sản xuất, Kho, Thu mua, Kế toán, Giám đốc), cộng vai riêng "VGB - Tuyển dụng"
# để anh gán thêm người khác mà không phải cho cả gói quản lý.
VAI_TUYEN_DUNG = "VGB - Tuyển dụng"
QUYEN_TUYEN_DUNG = (
	"System Manager", "Giám đốc", "AP Giám đốc",
	"VGB - Quản lý cửa hàng", "Manufacturing Manager", "Stock Manager",
	"Purchase Manager", "Thu mua", "Accounts Manager", VAI_TUYEN_DUNG,
)


def co_quyen():
	return bool(set(QUYEN_TUYEN_DUNG) & set(frappe.get_roles()))


def _kiem_quyen():
	if not co_quyen():
		frappe.throw("Phân hệ Tuyển dụng chỉ mở cho quản lý các bộ phận và giám đốc. Cần dùng thì báo quản trị hệ thống "
			"gán chức vụ VGB - Tuyển dụng trong màn Quản lý người dùng.", frappe.PermissionError)


def _hom_nay():
	return str(frappe.utils.nowdate())


def _ten_bo_phan(bp):
	from vagabond.bo_phan_nguoi import ten_ngan_bo_phan
	return ten_ngan_bo_phan(bp)


TRUONG_VT = ["name", "tieu_de", "bo_phan", "noi_lam", "hinh_thuc", "so_can", "dang_tuyen", "ket_thuc",
	"noi_dung", "yeu_cau", "muc_luong", "tieu_chi", "cong_lam_thu", "gio_lam_thu", "modified", "tuyen_gap", "anh_web"]


def _ds_vi_tri():
	rows = frappe.get_all(VT, fields=TRUONG_VT, order_by="dang_tuyen desc, modified desc", limit_page_length=200)
	for r in rows:
		r["ten_bo_phan"] = _ten_bo_phan(r.get("bo_phan"))
		r["ket_thuc"] = str(r.get("ket_thuc") or "")
	return rows


def the_web_dang_hien():
	"""Các thẻ tuyển dụng trang khách đang hiện (noi_dung_web.cong_khai gọi)."""
	hn = _hom_nay()
	return [t for t in (the_web(r, hn) for r in _ds_vi_tri()) if t]


def ds_web_bien_tap():
	"""Cho trình biên tập web: mọi vị trí kèm trạng thái, chỉ xem."""
	hn = _hom_nay()
	ra = []
	for r in _ds_vi_tri():
		the = the_web(dict(r, dang_tuyen=1, ket_thuc=""), hn)
		the["ket_thuc"] = r.get("ket_thuc") or ""
		thay = the_web(r, hn) is not None
		# v630: anh_web là ảnh đã chọn (trống: web tự chọn theo bộ phận), anh_the là ảnh khách thấy.
		ra.append(dict(the, ma_vi_tri=r["name"], khach_thay=1 if thay else 0, trang_thai_erp=trang_thai_web(r, hn),
			anh_web=str(r.get("anh_web") or "").strip()))
	return ra


def _noi_lam_mau():
	"""Nơi làm gợi ý: các điểm bán có quầy, cộng xưởng sản xuất."""
	ra = []
	try:
		from vagabond import diem_ban
		for d in diem_ban.ds(chi_bat=True):
			if d.get("quay") and d.get("ten") and d["ten"] not in ra:
				ra.append(d["ten"])
	except Exception:
		frappe.log_error(frappe.get_traceback(), "tuyen_dung: doc diem ban")
	ra.append("Xưởng sản xuất Tân Bình")
	return ra


# ------------------------------------------------------------------ trang khách


def noi_dung_cong_khai():
	"""Bản nội dung web đã xuất bản (nơi trình biên tập lưu câu hỏi ứng tuyển)."""
	from vagabond import noi_dung_web
	return noi_dung_web._ban_cong_khai()


@frappe.whitelist(allow_guest=True)
def vi_tri_cong_khai():
	"""Trang /ung-tuyen: vị trí đang nhận hồ sơ, câu hỏi (Minh Vũ sửa trong trình
	biên tập web) và câu đồng ý. Không trả dữ liệu ứng viên."""
	from vagabond import tuyen_dung_form
	form = tuyen_dung_form.form_hien(noi_dung_cong_khai())
	return {"vi_tri": the_web_dang_hien(), "ca_ranh": list(CA_RANH), "cau_dong_y": CAU_DONG_Y,
		"thang_luu": THANG_LUU, "cau_hoi": form["cau_hoi"], "phuc_loi": form["phuc_loi"],
		"gioi_thieu": form["gioi_thieu"], "buoc": tuyen_dung_form.BUOC, "cv_toi_da_mb": CV_TOI_DA // (1024 * 1024)}


# ------------------------------------------------------------------ tệp CV (v625)

CV_TOI_DA = 8 * 1024 * 1024
KHOA_CV = "vgb_cv_tam:"
GIU_CV_TAM = 6 * 3600


def _luu_tep_cv(du_lieu, ten_goc=""):
	"""Lưu một tệp CV riêng tư (File is_private). Trả File. Tên tệp do máy chủ đặt
	để tên người gửi không thành đường dẫn. Chỉ nhận PDF, JPEG, PNG (đọc byte đầu)."""
	from frappe.utils.file_manager import save_file
	from vagabond.tuyen_dung_ai import loai_tep
	if not du_lieu:
		frappe.throw("Chọn tệp CV (PDF hoặc ảnh) để tải lên.")
	if len(du_lieu) > CV_TOI_DA:
		frappe.throw("Tệp CV lớn hơn %d MB. Chọn tệp nhỏ hơn hoặc chụp ảnh CV." % (CV_TOI_DA // (1024 * 1024)))
	kieu = loai_tep(du_lieu)
	if not kieu:
		frappe.throw("Chỉ nhận CV dạng PDF, JPG hoặc PNG.")
	duoi = {"application/pdf": "pdf", "image/jpeg": "jpg", "image/png": "png"}[kieu]
	if duoi != "pdf":
		from io import BytesIO
		from PIL import Image
		try:
			with Image.open(BytesIO(du_lieu)) as a:
				if a.width * a.height > 40000000:
					raise ValueError("ảnh quá lớn")
				a.verify()
		except Exception:
			frappe.throw("Không đọc được ảnh CV. Chụp lại hoặc chọn tệp PDF.")
	return save_file("cv-" + frappe.generate_hash(length=16) + "." + duoi, du_lieu, None, None, is_private=1)


def _doc_tep_gui_len():
	tep = frappe.request.files.get("tep") if getattr(frappe, "request", None) else None
	if not tep:
		frappe.throw("Chọn tệp CV (PDF hoặc ảnh) để tải lên.")
	return tep.stream.read(CV_TOI_DA + 1), re.sub(r"[^\w .-]", "", str(tep.filename or ""))[:80]


@frappe.whitelist(methods=["POST"], allow_guest=True)
@rate_limit(limit=10, seconds=600)
def tai_cv():
	"""Bước 2 của form: ứng viên chọn CV là tải lên ngay, nhận một mã tạm. Gửi hồ sơ
	kèm mã đó thì máy gắn tệp vào hồ sơ. Tệp không ai nhận sau một ngày bị xoá."""
	du_lieu, ten = _doc_tep_gui_len()
	f = _luu_tep_cv(du_lieu, ten)
	ma = frappe.generate_hash(length=24)
	frappe.cache().set_value(KHOA_CV + ma, f.name, expires_in_sec=GIU_CV_TAM)
	return {"ok": 1, "ma_cv": ma, "ten": ten or "CV", "kb": int(len(du_lieu) / 1024)}


def _nhan_cv(ma_cv):
	"""Mã tạm -> tên File còn chưa gắn hồ sơ nào. Sai mã hay quá hạn thì báo tải lại."""
	if not ma_cv:
		return None
	if not re.fullmatch(r"[a-z0-9]{24}", str(ma_cv)):
		frappe.throw("Tệp CV không hợp lệ. Tải CV lên lại rồi gửi.")
	ten = frappe.cache().get_value(KHOA_CV + ma_cv)
	if not ten or not frappe.db.exists("File", ten):
		frappe.throw("Tệp CV đã hết hạn chờ. Tải CV lên lại rồi gửi.")
	return ten


def _gan_cv(ten_file, ten_uv):
	frappe.db.set_value("File", ten_file, {"attached_to_doctype": UV, "attached_to_name": ten_uv,
		"attached_to_field": "tep_cv"}, update_modified=False)
	return frappe.db.get_value("File", ten_file, "file_url")


def _bam(chuoi):
	import hashlib
	return hashlib.sha256(chuoi.encode()).hexdigest()


@frappe.whitelist(methods=["POST"], allow_guest=True)
@rate_limit(limit=5, seconds=600)
def ung_tuyen(du_lieu, ma_lan_gui):
	"""Ứng viên gửi hồ sơ từ /ung-tuyen. Gửi lại cùng mã thì trả kết quả cũ, không
	tạo hồ sơ thứ hai (mất mạng giữa chừng, bấm Gửi lại) - khuôn dat_ban.gui."""
	if not isinstance(ma_lan_gui, str) or not re.fullmatch(r"[a-f0-9-]{36}", ma_lan_gui):
		frappe.throw("Tải lại trang để bắt đầu nộp hồ sơ.")
	try:
		raw = json.loads(du_lieu) if isinstance(du_lieu, str) else du_lieu
		chuoi = json.dumps(raw, sort_keys=True, ensure_ascii=False)
		if not isinstance(raw, dict) or len(chuoi) > 20000:
			raise ValueError("Hồ sơ quá dài hoặc không hợp lệ.")
	except (TypeError, ValueError) as e:
		frappe.throw(str(e))
	# Ô bẫy: người thật không thấy ô này, máy tự điền thì bỏ qua im lặng.
	if str(raw.get("web") or "").strip():
		return {"ok": 1, "ma": "OK"}
	khoa = _bam(ma_lan_gui)
	cu = frappe.db.get_value(UV, {"bam_lan_gui": khoa}, ["name", "bam_noi_dung"], as_dict=True)
	if cu:
		if cu.bam_noi_dung != _bam(chuoi):
			frappe.throw("Hồ sơ trước đã được nhận. Tải lại trang nếu muốn nộp vị trí khác.")
		return {"ok": 1, "ma": cu.name}
	hn = _hom_nay()
	mo = [r["name"] for r in _ds_vi_tri() if con_mo(r, hn)]
	ten_cv = None
	try:
		if isinstance(raw.get("tra_loi"), dict):
			# v625: form dựng từ câu hỏi của trình biên tập.
			ten_cv = _nhan_cv(raw.get("ma_cv"))
			nd, dong = chuan_ho_so_moi(raw, mo, _form_hien(), ten_cv is not None, frappe.utils.getdate(hn))
			if ten_cv:
				nd["tep_cv"] = frappe.db.get_value("File", ten_cv, "file_url")
		else:
			nd, dong = chuan_ho_so(raw, mo, "QR tại cửa hàng" if raw.get("nguon") == "QR tại cửa hàng" else "Web Vagabond"), []
	except LoiNhap as e:
		frappe.throw(str(e))
	luc = frappe.utils.now_datetime()
	d = frappe.get_doc(dict(nd, doctype=UV, trang_thai=MOI, dong_y_luc=luc, han_luu=str(han_luu(luc)),
		bam_lan_gui=khoa, bam_noi_dung=_bam(chuoi), tra_loi=dong))
	moc = "ung_tuyen_" + frappe.generate_hash(length=10)
	frappe.db.savepoint(moc)
	so_tb = len(frappe.local.message_log or [])
	try:
		d.insert(ignore_permissions=True)
	except frappe.DuplicateEntryError:
		frappe.db.rollback(save_point=moc)
		cu = frappe.db.get_value(UV, {"bam_lan_gui": khoa}, ["name", "bam_noi_dung"], as_dict=True, for_update=True)
		if not cu:
			raise
		del frappe.local.message_log[so_tb:]
		if cu.bam_noi_dung != _bam(chuoi):
			frappe.throw("Hồ sơ trước đã được nhận. Tải lại trang nếu muốn nộp vị trí khác.")
		return {"ok": 1, "ma": cu.name}
	if ten_cv:
		_gan_cv(ten_cv, d.name)
		frappe.cache().delete_value(KHOA_CV + raw.get("ma_cv"))
	return {"ok": 1, "ma": d.name}


def _form_hien():
	from vagabond import tuyen_dung_form
	return tuyen_dung_form.form_hien(noi_dung_cong_khai())


def bao_moi(doc, method=None):
	"""Hook sau khi tạo hồ sơ: báo nhóm Zalo nhận tin Tuyển dụng. Lỗi Zalo không
	làm mất hồ sơ (kenh_zalo ghi sổ trong giao dịch, gửi sau commit)."""
	if getattr(frappe.flags, "vagabond_kiem_that", False):
		return
	from vagabond import kenh_zalo
	try:
		tieu_de, dong = soan_tin_moi(doc.as_dict())
	except Exception:
		frappe.log_error(title="Tuyển dụng: chưa soạn được tin Zalo", message="Hồ sơ %s." % doc.name)
		return
	kenh_zalo.bao_hoac_ghi_loi("viec", "tuyen_dung", tieu_de, dong, link=frappe.utils.get_url(link_ho_so(doc.name)),
		khoa="ung-vien:%s" % doc.name, kiem="ung_vien_moi", nguon=doc.name, ma_tin="ns_ung_vien_moi")


def con_moi_nhan(ten):
	"""Tin việc hỏi lại ngay trước khi gửi: hồ sơ còn chưa ai liên hệ không
	(còn Mới nhận và chưa ai gọi hay nhắn lần nào)."""
	r = frappe.db.get_value(UV, ten, ["trang_thai", "lien_he_luc"], as_dict=True) or {}
	return r.get("trang_thai") == MOI and not r.get("lien_he_luc")


def nhac_qua_han():
	"""Mỗi giờ: hồ sơ còn Mới nhận quá 24 giờ, mỗi hồ sơ một tin (khoá chống trùng)."""
	try:
		from vagabond import kenh_zalo
		bay_gio = frappe.utils.now_datetime()
		# Codex #518: lọc "chưa ai liên hệ" NGAY trong câu hỏi, trước khi cắt trang,
		# và đọc hết các trang. Lọc sau khi cắt thì 200 hồ sơ đã gọi mà không nghe máy
		# (vẫn Mới nhận) chiếm hết lô, người chưa ai gọi phía sau không bao giờ được nhắc.
		rows = []
		for trang in range(TRANG_NHAC_TOI_DA):
			lo = frappe.get_all(UV, filters={"trang_thai": MOI, "da_an_danh": 0, "lien_he_luc": ["is", "not set"],
				"creation": ["<=", bay_gio - timedelta(hours=GIO_GOI_LAI)]},
				fields=["name", "ho_ten", "sdt", "vi_tri", "ten_vi_tri", "creation", "trang_thai", "lien_he_luc"],
				order_by="creation asc", limit_start=trang * LO_NHAC, limit_page_length=LO_NHAC)
			rows.extend(lo)
			if len(lo) < LO_NHAC:
				break
		for r in rows:
			if not qua_han_goi(r, bay_gio):
				continue
			tieu_de, dong = soan_tin_qua_han(r, bay_gio)
			kenh_zalo.bao("viec", "tuyen_dung", tieu_de, dong, link=frappe.utils.get_url(link_ho_so(r["name"])),
				khoa="ung-vien-qua-han:%s" % r["name"], kiem="ung_vien_moi", nguon=r["name"],
				ma_tin="ns_ung_vien_qua_han")
			# v817 bậc nhắc (anh Việt chốt 14/12/2026): 3 ngày chưa ai gọi thì lên giám đốc,
			# cùng việc, khoá riêng một lần, kiểm lại hồ sơ còn Mới nhận trước khi gửi.
			# Rà #779: chỉ tới nhóm đã tích rõ tin này (kenh_zalo.CHI_KHI_TICH), không mang
			# thông tin liên hệ; chưa nhóm nào chọn thì không gửi, hồ sơ vẫn ở màn Ứng viên.
			if qua_han_goi(r, bay_gio, GIO_LEN_GIAM_DOC):
				td_gd, dong_gd = soan_tin_len_giam_doc(r, bay_gio)
				kenh_zalo.bao("viec", "tuyen_dung", td_gd, dong_gd,
					link=frappe.utils.get_url(link_ho_so(r["name"])), khoa="ung-vien-qua-han-gd:%s" % r["name"],
					kiem="ung_vien_moi", nguon=r["name"], ma_tin="bgd_ung_vien_qua_han")
	except Exception:
		frappe.log_error(frappe.get_traceback(), "tuyen_dung: nhac qua han")


def xoa_het_han():
	"""Hằng đêm: xoá thông tin cá nhân của hồ sơ không được nhận đã qua hạn lưu.
	Không xoá dòng (QT-20), chỉ ghi đè các ô nhận ra được người."""
	try:
		hn = _hom_nay()
		rows = frappe.get_all(UV, filters={"da_an_danh": 0, "han_luu": ["<", hn], "trang_thai": ["!=", NHAN_VIEC]},
			fields=["name", "trang_thai", "han_luu", "da_an_danh"], limit_page_length=500)
		for r in rows:
			# Khoá và đọc lại ngay trước khi xoá (Codex #518): quản lý có thể vừa
			# chốt Đã nhận việc sau khi nhịp đêm chọn lô; xét theo bản cũ là xoá
			# mất thông tin người vừa được nhận.
			moi = frappe.db.get_value(UV, r["name"], ["name", "trang_thai", "han_luu", "da_an_danh"],
				as_dict=True, for_update=True)
			if not moi or not can_xoa(moi, hn):
				continue
			frappe.db.set_value(UV, r["name"], an_danh(moi), update_modified=False)
			# v699: phiếu onboard chưa được Phòng Nhân sự duyệt có lương và thông tin cá
			# nhân chép từ hồ sơ này, xoá cùng lúc.
			from vagabond import onboard
			onboard.xoa_theo_ung_vien(r["name"])
			# v625: câu trả lời trong form và tệp CV (cả tệp trên đĩa).
			frappe.db.delete("Vagabond Ung Vien Tra Loi", {"parent": r["name"], "parenttype": UV})
			for f in frappe.get_all("File", filters={"attached_to_doctype": UV, "attached_to_name": r["name"]}, pluck="name"):
				frappe.delete_doc("File", f, ignore_permissions=True, force=True)
			# Bảng chấm giữ điểm số nhưng bỏ nhận xét chữ (có thể nhắc tên, đời tư).
			frappe.db.sql("update `tabVagabond Ung Vien Danh Gia` set nhan_xet='' where parent=%s", r["name"])
			# Doctype đã tắt lưu lịch sử sửa (track_changes 0); bản ghi lịch sử nào
			# còn sót (ai đó bật lại) cũng chứa bản cũ của tên, số, nên bỏ luôn.
			frappe.db.delete("Version", {"ref_doctype": UV, "docname": r["name"]})
			# Tin Zalo báo hồ sơ mới, nhắc quá hạn chép tên và số vào sổ tin: xoá bản chép.
			frappe.db.sql("update `tabVagabond Tin Kenh` set noi_dung=%s where nguon=%s and ma_tin in %s",
				(CAU_TIN_DA_XOA, r["name"], MA_TIN_TUYEN_DUNG))
	except Exception:
		frappe.log_error(frappe.get_traceback(), "tuyen_dung: xoa het han")
	xoa_cv_mo_coi()


def xoa_cv_mo_coi():
	"""v625: CV tải lên mà ứng viên không bấm Gửi (không gắn hồ sơ nào) quá một ngày
	thì xoá, kể cả tệp trên đĩa. Chỉ đụng tệp do form ứng tuyển tạo (tên cv-...)."""
	try:
		moc = frappe.utils.add_days(frappe.utils.now_datetime(), -1)
		for f in frappe.get_all("File", filters={"is_private": 1, "file_url": ["like", "/private/files/cv-%"],
				"attached_to_name": ["is", "not set"], "creation": ["<", moc]}, pluck="name", limit_page_length=500):
			frappe.delete_doc("File", f, ignore_permissions=True, force=True)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "tuyen_dung: xoa cv mo coi")


# ------------------------------------------------------------------ màn app


TRUONG_UV = ["name", "vi_tri", "ten_vi_tri", "ho_ten", "sdt", "email", "khu_vuc", "ca_ranh", "kinh_nghiem",
	"gioi_thieu", "lien_ket_cv", "nguon", "nguoi_gioi_thieu", "trang_thai", "ly_do_dung", "lich_hen",
	"lien_he_luc", "dung_tu", "nhat_ky", "xu_ly_boi", "xu_ly_luc", "gio_lam_thu", "tien_cong_thu", "da_tra_cong",
	"tra_cong_boi", "tra_cong_luc", "han_luu", "creation", "da_an_danh",
	"sinh_nhat", "luong_mong_muon", "tep_cv", "ai_trang_thai", "ai_diem", "ai_tom_tat", "ai_loi", "ai_luc"]


@frappe.whitelist()
def tong_quan():
	"""Dữ liệu màn Tuyển dụng: vị trí, hồ sơ 120 ngày gần nhất (kèm hồ sơ cũ còn
	đang xử lý), số đầu màn."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("TD", _kiem_quyen)
	if not co_quyen():
		return _tong_quan_chi_doc()
	return _doc_tong_quan()


def _tong_quan_chi_doc():
	"""Hồ sơ có vị trí thuộc bộ phận cùng công ty; không đọc CV hay đánh giá."""
	from vagabond.ncc import _cong_ty_doc
	from vagabond.bo_phan_chung import ma_cong_ty
	bp = ma_cong_ty(cong_ty=_cong_ty_doc())
	vt = frappe.get_all(VT, filters={"bo_phan": ["in", bp or [""]]},
		fields=["name", "tieu_de", "bo_phan", "dang_tuyen"], limit_page_length=0)
	ten = {v["name"]: v for v in vt}
	loc = {"vi_tri": ["in", list(ten) or [""]], "da_an_danh": 0}
	truong = ["name", "ho_ten", "vi_tri", "trang_thai", "creation"]
	moc = str((frappe.utils.now_datetime() - timedelta(days=120)).date())
	rows = frappe.get_all(UV, filters=loc, or_filters={"creation": [">=", moc],
		"trang_thai": ["in", [MOI, LIEN_HE, HEN_PV, LAM_THU, DE_NGHI]]},
		fields=truong, order_by="creation desc", limit_page_length=500)
	co = {r["name"] for r in rows}
	rows += [r for r in frappe.get_all(UV, filters=dict(loc, tien_cong_thu=[">", 0], da_tra_cong=0),
		fields=truong, order_by="creation desc", limit_page_length=500) if r["name"] not in co]
	return {"chi_doc": 1, "rows": [{"name": r["name"], "ho_ten": r.get("ho_ten"),
		"ten_vi_tri": ten[r["vi_tri"]].get("tieu_de"), "bo_phan": ten[r["vi_tri"]].get("bo_phan"),
		"trang_thai": r.get("trang_thai"), "creation": str(r.get("creation") or "")} for r in rows]}


@frappe.whitelist()
def bo_phan_onboard():
	"""Bộ chọn nhận việc giữ vai cũ, không phụ thuộc ô Tuyển dụng."""
	_kiem_quyen()
	return _bo_phan_tuyen_dung()


def _bo_phan_tuyen_dung():
	return [{"k": d["name"], "ten": _ten_bo_phan(d["name"])} for d in frappe.get_all("Department",
		filters={"disabled": 0, "is_group": 0}, fields=["name"], order_by="name", limit_page_length=100)
		if d["name"] != "All Departments"]


def _doc_tong_quan():
	hn = _hom_nay()
	bay_gio = frappe.utils.now_datetime()
	vt = _ds_vi_tri()
	moc = str((bay_gio - timedelta(days=120)).date())
	rows = frappe.get_all(UV, filters={"da_an_danh": 0}, or_filters={"creation": [">=", moc],
		"trang_thai": ["in", [MOI, LIEN_HE, HEN_PV, LAM_THU, DE_NGHI]]},
		fields=TRUONG_UV, order_by="creation desc", limit_page_length=500)
	# Codex #518 vòng 4: còn nợ công làm thử thì luôn hiện, dù hồ sơ cũ hơn 120 ngày
	# hay đã Dừng, Đã nhận việc; không thì số "Công chưa trả" và nút ghi đã trả mất.
	co = {r["name"] for r in rows}
	rows += [r for r in frappe.get_all(UV, filters={"da_an_danh": 0, "tien_cong_thu": [">", 0], "da_tra_cong": 0},
		fields=TRUONG_UV, order_by="creation desc", limit_page_length=500) if r["name"] not in co]
	ten_cham, ten_tl = {}, {}
	if rows:
		# v625: câu trả lời trong form, đọc một lượt cho mọi hồ sơ trên màn.
		for t in frappe.get_all("Vagabond Ung Vien Tra Loi", filters={"parent": ["in", [r["name"] for r in rows]],
				"parenttype": UV}, fields=["parent", "ma", "cau_hoi", "tra_loi", "idx"], order_by="idx asc", limit_page_length=0):
			ten_tl.setdefault(t["parent"], []).append({"ma": t["ma"], "cau_hoi": t["cau_hoi"], "tra_loi": t["tra_loi"]})
		co_anh = set(frappe.get_all(UV, filters={"name": ["in", [r["name"] for r in rows]], "anh_dai_dien": ["is", "set"]},
			pluck="name", limit_page_length=0))
	else:
		co_anh = set()
	if rows:
		for c in frappe.get_all("Vagabond Ung Vien Danh Gia", filters={"parent": ["in", [r["name"] for r in rows]],
				"parenttype": UV}, fields=["parent", "vong", "nguoi", "luc", "diem", "diem_tb", "ket_luan", "nhan_xet"],
				order_by="luc asc", limit_page_length=0):
			c["luc"] = str(c.get("luc") or "")
			ten_cham.setdefault(c["parent"], []).append(c)
	dem_sdt = {}
	for r in rows:
		dem_sdt[r["sdt"]] = dem_sdt.get(r["sdt"], 0) + 1
	for r in rows:
		r["creation"] = str(r.get("creation") or "")
		r["lich_hen"] = str(r.get("lich_hen") or "")
		r["lien_he_luc"] = str(r.get("lien_he_luc") or "")
		r["xu_ly_luc"] = str(r.get("xu_ly_luc") or "")
		r["tra_cong_luc"] = str(r.get("tra_cong_luc") or "")
		r["han_luu"] = str(r.get("han_luu") or "")
		r["qua_han"] = 1 if qua_han_goi(r, bay_gio) else 0
		r["lan_nop"] = dem_sdt.get(r["sdt"], 1)
		r["cham"] = ten_cham.get(r["name"], [])
		r["buoc"] = buoc_cua(r)
		r["tra_loi"] = ten_tl.get(r["name"], [])
		r["co_anh"] = 1 if r["name"] in co_anh else 0
		r["co_cv"] = 1 if r.get("tep_cv") else 0
		r.pop("tep_cv", None)
		r["sinh_nhat"] = str(r.get("sinh_nhat") or "")
		r["ai_luc"] = str(r.get("ai_luc") or "")
		r["ai_nhan"] = tuyen_dung_ai.nhan_diem(r.get("ai_diem")) if r.get("ai_trang_thai") == tuyen_dung_ai.TT_XONG else ""
	# v699 (nhân sự đợt 1a, #632): nhãn onboard trên từng dòng, đọc một lượt.
	from vagabond import onboard
	nhan_ob = onboard.nhan_theo_ung_vien(rows)
	for r in rows:
		r["onboard"] = nhan_ob.get(r["name"])
	so_hs = {}
	for r in rows:
		so_hs[r["vi_tri"]] = so_hs.get(r["vi_tri"], 0) + 1
	for v in vt:
		v["so_ho_so"] = so_hs.get(v["name"], 0)
		v["trang_thai_web"] = trang_thai_web(v, hn)
		v["khach_thay"] = 1 if con_mo(v, hn) else 0
		v["ds_tieu_chi"] = tieu_chi_cua(v)
	bo_phan = _bo_phan_tuyen_dung()
	kq = {
		"vi_tri": vt, "rows": rows, "hom_nay": hn, "bay_gio": str(bay_gio)[:19],
		"tom_tat": tom_tat(rows, hn, bay_gio), "nguon": list(NGUON), "ly_do_dung": list(LY_DO_DUNG),
		"ten_dung": TEN_DUNG, "ly_do_khac": LY_DO_KHAC,
		"hinh_thuc": list(HINH_THUC), "ca_ranh": list(CA_RANH), "noi_lam": _noi_lam_mau(),
		"bo_phan": bo_phan, "tieu_chi_mac_dinh": list(TIEU_CHI_MAC_DINH), "cau_dong_y": CAU_DONG_Y,
		"gio_goi_lai": GIO_GOI_LAI, "thang_luu": THANG_LUU, "link_ung_tuyen": _link_ung_tuyen(),
		"buoc": buoc_app(),
		"anh_web_chon": [{"url": u, "ten": t, "mo": m} for u, t, m in tuyen_dung_form.ANH_CHON],
	}
	kq.update(mau_tin_app())
	return kq


from vagabond import tuyen_dung_ai, tuyen_dung_form  # noqa: E402


def _uv_xem(name):
	_kiem_quyen()
	r = frappe.db.get_value(UV, name, ["name", "da_an_danh", "tep_cv", "anh_dai_dien", "ai_ket_qua", "ai_trang_thai",
		"ai_loi", "ai_luc", "ho_ten", "vi_tri"], as_dict=True)
	if not r:
		frappe.throw("Không tìm thấy hồ sơ.")
	if int(r.da_an_danh or 0):
		frappe.throw("Hồ sơ này đã xoá thông tin theo hạn lưu.")
	return r


def _tra_tep(ten_tep, noi_dung, kieu):
	frappe.local.response.filename = ten_tep
	frappe.local.response.filecontent = noi_dung
	frappe.local.response.content_type = kieu
	frappe.local.response.type = "download"
	frappe.local.response.display_content_as = "inline"


@frappe.whitelist()
def xem_cv(name):
	"""Mở tệp CV ngay trong trình duyệt (riêng tư: chỉ quyền Tuyển dụng)."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("TD", lambda: None)
	r = _uv_xem(name)
	if not r.tep_cv:
		frappe.throw("Hồ sơ này chưa có tệp CV.")
	du_lieu = tuyen_dung_ai._tep(r.tep_cv)
	if not du_lieu:
		frappe.throw("Không còn tệp CV trên máy chủ.")
	kieu = tuyen_dung_ai.loai_tep(du_lieu) or "application/octet-stream"
	_tra_tep("CV-%s.%s" % (name, {"application/pdf": "pdf", "image/png": "png"}.get(kieu, "jpg")), du_lieu, kieu)


@frappe.whitelist()
def anh_ung_vien(name):
	"""Ảnh chân dung nhỏ AI cắt từ CV, cho thẻ ứng viên."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("TD", lambda: None)
	import base64
	r = _uv_xem(name)
	s = str(r.anh_dai_dien or "")
	if not s.startswith("data:image/jpeg;base64,"):
		frappe.throw("Hồ sơ này chưa có ảnh.")
	_tra_tep("anh-%s.jpg" % name, base64.b64decode(s.split(",", 1)[1]), "image/jpeg")


@frappe.whitelist()
def ho_so_ai(name):
	"""Bảng Hồ sơ AI: điểm từng tiêu chí, thông tin rút từ CV, câu nên hỏi."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("TD", lambda: None)
	r = _uv_xem(name)
	try:
		kq = json.loads(r.ai_ket_qua) if r.ai_ket_qua else None
	except ValueError:
		kq = None
	if kq:
		kq.pop("anh", None)
	return {"name": r.name, "trang_thai": r.ai_trang_thai or "", "loi": r.ai_loi or "", "luc": str(r.ai_luc or ""),
		"kq": kq, "co_cv": 1 if r.tep_cv else 0, "co_anh": 1 if r.anh_dai_dien else 0}


@frappe.whitelist(methods=["POST"])
@rate_limit(limit=30, seconds=3600)
def cham_lai(name):
	"""Nút Chấm lại: xếp lại việc đọc hồ sơ (sau khi tải CV mới, đổi mô tả vị trí)."""
	_uv_xem(name)
	tuyen_dung_ai.xep(name)
	return {"ok": 1, "ai_trang_thai": tuyen_dung_ai.TT_DANG}


@frappe.whitelist(methods=["POST"])
def tai_cv_app(name):
	"""Quản lý tải CV cho hồ sơ thêm tay (TopCV, người quen gửi). Tải xong AI đọc lại."""
	r = _uv_xem(name)
	du_lieu, ten = _doc_tep_gui_len()
	f = _luu_tep_cv(du_lieu, ten)
	cu = frappe.get_all("File", filters={"attached_to_doctype": UV, "attached_to_name": name,
		"attached_to_field": "tep_cv"}, pluck="name")
	url = _gan_cv(f.name, name)
	doc = frappe.get_doc(UV, name, for_update=True)
	doc.tep_cv = url
	doc.anh_dai_dien = ""
	_ghi_vet(doc, "Tải CV lên (%s)" % (ten or "tệp"))
	doc.flags.ignore_permissions = True
	doc.save()
	for x in cu:
		frappe.delete_doc("File", x, ignore_permissions=True, force=True)
	tuyen_dung_ai.xep(name)
	return {"ok": 1, "ai_trang_thai": tuyen_dung_ai.TT_DANG, "ten": r.ho_ten}


def _link_ung_tuyen():
	"""Địa chỉ form ứng tuyển trên miền khách (mã QR in ra giấy phải là miền khách,
	không phải miền app nội bộ, xem ten_mien.link_khach)."""
	try:
		from vagabond.ten_mien import link_khach
		return link_khach("/ung-tuyen")
	except Exception:
		return frappe.utils.get_url("/ung-tuyen")


@frappe.whitelist()
def dem_cho_goi():
	"""Số trên ô Tuyển dụng ở trang chủ: hồ sơ mới chưa ai liên hệ."""
	if not co_quyen():
		return {"so": 0}
	return {"so": frappe.db.count(UV, {"trang_thai": MOI, "da_an_danh": 0, "lien_he_luc": ["is", "not set"]})}


def _ai():
	return frappe.utils.get_fullname(frappe.session.user) or frappe.session.user


def _ghi_vet(doc, cau):
	luc = frappe.utils.now_datetime()
	doc.nhat_ky = ((doc.nhat_ky or "").strip() + "\n%s %s: %s" % (luc.strftime("%H:%M %d/%m"), _ai(), cau)).strip()[-6000:]
	doc.xu_ly_boi = _ai()
	doc.xu_ly_luc = luc


@frappe.whitelist(methods=["POST"])
def luu_vi_tri(du_lieu, name=None):
	"""Tạo hoặc sửa một vị trí. Bật Đang tuyển là web hiện ngay."""
	_kiem_quyen()
	try:
		nd = chuan_vi_tri(du_lieu)
	except (LoiNhap, ValueError) as e:
		frappe.throw(str(e))
	if nd["bo_phan"] and not frappe.db.exists("Department", nd["bo_phan"]):
		frappe.throw("Bộ phận này không có trong danh mục. Chọn lại bộ phận.")
	if name:
		doc = frappe.get_doc(VT, name, for_update=True)
		doc.update(nd)
	else:
		doc = frappe.get_doc(dict(nd, doctype=VT))
	doc.flags.ignore_permissions = True
	doc.save() if name else doc.insert()
	return {"ok": 1, "name": doc.name}


def dat_anh_web(name, anh):
	"""v630: chỉ đổi ô ảnh trên web của một vị trí (trình biên tập web gọi sau
	khi đã kiểm quyền Marketing). Cùng luật ảnh với form sửa vị trí."""
	try:
		anh = _anh_web(anh)
	except LoiNhap as e:
		frappe.throw(str(e))
	if not name or not frappe.db.exists(VT, name):
		frappe.throw("Không tìm thấy vị trí này. Tải lại trang rồi thử lại.")
	doc = frappe.get_doc(VT, name, for_update=True)
	if (doc.anh_web or "") != anh:
		doc.anh_web = anh
		doc.flags.ignore_permissions = True
		doc.save()
	return anh


@frappe.whitelist(methods=["POST"])
def tai_anh_web():
	"""v630: tải ảnh thẻ web ngay ở màn sửa vị trí. Cùng một cửa kiểm ảnh với
	trình biên tập web (noi_dung_web.luu_anh_cong_khai)."""
	_kiem_quyen()
	from vagabond import noi_dung_web
	return noi_dung_web.luu_anh_cong_khai()


@frappe.whitelist(methods=["POST"])
def bat_tat_vi_tri(name, bat):
	"""Công tắc Đang tuyển trên màn danh sách vị trí. Web đổi theo ngay."""
	_kiem_quyen()
	bat = 1 if str(bat) in ("1", "true", "True") else 0
	doc = frappe.get_doc(VT, name, for_update=True)
	if int(doc.dang_tuyen or 0) != bat:
		doc.dang_tuyen = bat
		doc.flags.ignore_permissions = True
		doc.save()
	return {"ok": 1, "dang_tuyen": bat, "trang_thai_web": trang_thai_web(doc.as_dict(), _hom_nay())}


@frappe.whitelist(methods=["POST"])
def them_ho_so(du_lieu):
	"""Quản lý thêm tay hồ sơ đến từ TopCV, trang việc làm khác, người quen, đến
	trực tiếp. Vẫn bắt xác nhận ứng viên đã đồng ý lưu hồ sơ."""
	_kiem_quyen()
	raw = json.loads(du_lieu) if isinstance(du_lieu, str) else du_lieu
	try:
		vt_co = [r["name"] for r in _ds_vi_tri()]
		nd = chuan_ho_so(raw, vt_co, "Đến trực tiếp")
	except LoiNhap as e:
		frappe.throw(str(e).replace("Tích ô đồng ý lưu hồ sơ để gửi. Chúng tôi chỉ dùng thông tin này cho việc tuyển dụng.",
			"Hỏi ứng viên đã đồng ý lưu hồ sơ chưa, rồi bật ô xác nhận."))
	luc = frappe.utils.now_datetime()
	doc = frappe.get_doc(dict(nd, doctype=UV, trang_thai=MOI, dong_y_luc=luc, han_luu=str(han_luu(luc))))
	_ghi_vet(doc, "Thêm hồ sơ tay, nguồn %s" % nd["nguon"])
	doc.insert(ignore_permissions=True)
	return {"ok": 1, "name": doc.name}


@frappe.whitelist(methods=["POST"])
def cap_nhat(name, trang_thai, lich_hen=None, ly_do=None, ghi_chu=None):
	"""Đổi trạng thái một hồ sơ, ghi vết ai làm lúc nào."""
	_kiem_quyen()
	doc = frappe.get_doc(UV, name, for_update=True)
	if int(doc.da_an_danh or 0):
		frappe.throw("Hồ sơ này đã xoá thông tin theo hạn lưu, không cập nhật được nữa.")
	lich_hen = str(lich_hen or "").strip().replace("T", " ")[:16] or None
	if lich_hen:
		try:
			datetime.strptime(lich_hen, "%Y-%m-%d %H:%M")
		except ValueError:
			frappe.throw("Ngày giờ hẹn không hợp lệ. Chọn lại ngày và giờ.")
	loi = kiem_chuyen(doc.trang_thai, trang_thai, lich_hen, ly_do)
	if loi:
		frappe.throw(loi)
	cu = doc.trang_thai
	ghi = re.sub(r"\s+", " ", str(ghi_chu or "")).strip()[:500]
	cau = cu + " -> " + trang_thai if cu != trang_thai else trang_thai
	if trang_thai in CAN_HEN:
		doc.lich_hen = lich_hen + ":00"
		cau += ", hẹn " + datetime.strptime(lich_hen, "%Y-%m-%d %H:%M").strftime("%H:%M %d/%m")
	if trang_thai == DUNG:
		doc.ly_do_dung = re.sub(r"\s+", " ", str(ly_do)).strip()[:140]
		cau += " (" + doc.ly_do_dung + ")"
		if cu != DUNG:
			# Thanh tiến độ cần biết dừng ở bước nào; bấm Dừng lần nữa không đổi.
			doc.dung_tu = cu
	else:
		doc.ly_do_dung = ""
		doc.dung_tu = ""
	if cu == MOI and trang_thai != MOI and not doc.lien_he_luc:
		doc.lien_he_luc = frappe.utils.now_datetime()
	if ghi:
		cau += ". " + ghi
	doc.trang_thai = trang_thai
	_ghi_vet(doc, cau)
	doc.flags.ignore_permissions = True
	doc.save()
	return {"ok": 1, "trang_thai": doc.trang_thai}


@frappe.whitelist(methods=["POST"])
def loai(name, ly_do, ghi_them=None, cam_on=0):
	"""Nút Loại (v631): chuyển hồ sơ sang Dừng (app hiện "Đã loại") với lý do bắt
	buộc. cam_on=1 nghĩa là quản lý đã chép tin cảm ơn và mở Zalo ngay trong lượt
	bấm (trình duyệt chỉ cho mở Zalo trong lượt bấm), máy ghi nhật ký lần nhắn đó.
	Hồ sơ không bị xoá; Cập nhật trên trang chi tiết mở lại được."""
	cau, loi = cau_ly_do_loai(ly_do, ghi_them)
	if loi:
		frappe.throw(loi)
	kq = cap_nhat(name, DUNG, ly_do=cau)
	if frappe.utils.cint(cam_on):
		kq = ghi_lien_he(name, "Zalo", mau="cam_on")
	return kq


@frappe.whitelist(methods=["POST"])
def ghi_lien_he(name, kenh, ket_qua=None, mau=None):
	"""Ghi một lần gọi, nhắn Zalo hoặc SMS vào nhật ký hồ sơ (anh Việt 30/10/2026).

	Gửi tin thì máy không biết ứng viên đã đọc chưa; ghi đúng việc quản lý đã
	làm: đã mở Zalo hoặc SMS với mẫu nào. Lần liên hệ đầu tiên đặt lien_he_luc,
	từ đó hồ sơ không còn bị nhắc "chưa ai gọi"."""
	_kiem_quyen()
	ket_qua = str(ket_qua or "").strip() or None
	mau = str(mau or "").strip() or None
	loi = kiem_lien_he(kenh, ket_qua, mau)
	if loi:
		frappe.throw(loi)
	doc = frappe.get_doc(UV, name, for_update=True)
	if int(doc.da_an_danh or 0):
		frappe.throw("Hồ sơ này đã xoá thông tin theo hạn lưu, không liên hệ được nữa.")
	cu = doc.trang_thai
	moi = sau_lien_he(cu, kenh, ket_qua)
	cau = cau_lien_he(kenh, ket_qua, mau)
	if moi != cu:
		cau += ", " + cu + " -> " + moi
		doc.trang_thai = moi
	if not doc.lien_he_luc:
		doc.lien_he_luc = frappe.utils.now_datetime()
	_ghi_vet(doc, cau)
	doc.flags.ignore_permissions = True
	doc.save()
	return {"ok": 1, "trang_thai": doc.trang_thai}


@frappe.whitelist(methods=["POST"])
def cham(name, vong, diem, ket_luan, nhan_xet=None):
	"""Nộp một phiếu chấm (mỗi người phỏng vấn một phiếu). Thêm dòng, không dựng
	lại bảng (bài học v619: dựng lại bảng con làm lịch sử sửa phình)."""
	_kiem_quyen()
	doc = frappe.get_doc(UV, name, for_update=True)
	if int(doc.da_an_danh or 0):
		# Codex #518: phiếu chấm mở từ trước khi nhịp đêm xoá theo hạn; lưu vào là
		# đưa lại nhận xét nhận ra được người, và các lượt xoá sau bỏ qua hồ sơ này.
		frappe.throw("Hồ sơ này đã xoá thông tin theo hạn lưu, không chấm thêm được.")
	vt = frappe.db.get_value(VT, doc.vi_tri, ["tieu_chi"], as_dict=True) or {}
	try:
		d = chuan_phieu_cham(tieu_chi_cua(vt), diem, ket_luan, vong)
	except (LoiNhap, ValueError) as e:
		frappe.throw(str(e))
	doc.append("danh_gia", {"vong": vong, "nguoi": _ai(), "luc": frappe.utils.now_datetime(),
		"diem": json.dumps(d, ensure_ascii=False), "diem_tb": diem_tb(d), "ket_luan": ket_luan,
		"nhan_xet": re.sub(r"\s+", " ", str(nhan_xet or "")).strip()[:1000]})
	_ghi_vet(doc, "Chấm %s: %s, điểm %s" % (vong.lower(), ket_luan, diem_tb(d)))
	doc.flags.ignore_permissions = True
	doc.save()
	return {"ok": 1, "diem_tb": diem_tb(d)}


@frappe.whitelist(methods=["POST"])
def ghi_cong_thu(name, gio, tien, da_tra=0):
	"""Ghi công buổi làm thử (anh Việt 30/10/2026: làm thử có trả công) và đánh
	dấu đã trả. Tiền thật trả tại quầy hoặc chuyển khoản; ở đây ghi để không sót."""
	_kiem_quyen()
	try:
		gio = float(str(gio or 0).replace(",", "."))
		tien = int(float(str(tien or 0).replace(".", "").replace(",", "")))
	except (TypeError, ValueError):
		frappe.throw("Giờ làm thử và tiền công phải là số.")
	if not 0 < gio <= 12 or tien <= 0:
		frappe.throw("Ghi số giờ làm thử (tối đa 12) và tiền công lớn hơn 0.")
	doc = frappe.get_doc(UV, name, for_update=True)
	if int(doc.da_tra_cong or 0):
		frappe.throw("Công làm thử của hồ sơ này đã ghi là đã trả lúc %s." % str(doc.tra_cong_luc or "")[:16])
	doc.gio_lam_thu = gio
	doc.tien_cong_thu = tien
	cau = "Công làm thử %s giờ, %s đ" % (("%g" % gio).replace(".", ","), "{:,}".format(tien).replace(",", "."))
	if str(da_tra) in ("1", "true", "True"):
		doc.da_tra_cong = 1
		doc.tra_cong_boi = _ai()
		doc.tra_cong_luc = frappe.utils.now_datetime()
		cau += ", đã trả"
	_ghi_vet(doc, cau)
	doc.flags.ignore_permissions = True
	doc.save()
	return {"ok": 1}
