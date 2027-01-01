# -*- coding: utf-8 -*-
"""#793 Sức khoẻ hệ thống trên Hôm nay của giám đốc: phần THUẦN (không chạm Frappe).

Anh Việt (issue #793): giám đốc phát hiện sớm việc bị gián đoạn mà không phải mở màn riêng.
Máy tự kiểm nền mỗi 15 phút, chỉ gắn nhãn Mới cho thay đổi cần xử lý, hết lỗi thì tự đóng, thiếu dữ liệu
thì ghi "chưa kiểm được" chứ không tô xanh.

Tệp này quyết định MỌI thứ có thể sai về nghĩa:
- trạng thái của một nguồn (bình thường, lỗi, số liệu cũ, chưa chạy, tắt chủ động, thiếu
  nguồn, thiếu quyền) là bảy trạng thái KHÁC nhau, không gộp;
- gộp một sự cố theo nguồn, phạm vi, nguyên nhân (khoá);
- vòng đời sự cố: mở mới, nặng lên, giữ nguyên, tự đóng khi có bằng chứng phục hồi, tái phát;
- khi nào gắn nhãn Mới (chỉ khi mới, nặng lên hoặc tái phát; chạy lại hay hai tiến trình không báo lại);
- chu kỳ mong đợi của một lịch chạy, để biết tác vụ nền nào đã quá hạn;
- máy kiểm nền có đang chạy không (thời điểm cập nhật trên màn).
"""

import hashlib
import re
from datetime import datetime, timedelta

# Trạng thái của một nguồn kiểm. Chỉ "on" được tô xanh.
ON, LOI, CU, CHUA_CHAY, TAT, THIEU_NGUON, THIEU_QUYEN = "on", "loi", "cu", "chua_chay", "tat", "thieu_nguon", "thieu_quyen"
# v1229 (anh Việt 30/12/2026 "Lại lỗi nữa nè em"): lỗi vẫn được theo dõi nhưng KHÔNG có việc cho người của tiệm.
# KY_THUAT: chỉ kỹ thuật xử được. THEO_DOI: từ lúc cập nhật app chưa lặp lại. Màn gom hai loại này vào một dòng thu gọn.
KY_THUAT, THEO_DOI = "ky_thuat", "theo_doi"
KHONG_CAN_NGUOI = (KY_THUAT, THEO_DOI)
CHU_TT = {
	ON: "Bình thường", LOI: "Đang lỗi", CU: "Số liệu cũ", CHUA_CHAY: "Chưa chạy",
	TAT: "Đang tắt", THIEU_NGUON: "Chưa kiểm được", THIEU_QUYEN: "Không đủ quyền xem",
	KY_THUAT: "Kỹ thuật xử lý", THEO_DOI: "Chưa lặp lại",
}
MAU_TT = {ON: "g", LOI: "r", CU: "y", CHUA_CHAY: "y", TAT: "x", THIEU_NGUON: "x", THIEU_QUYEN: "x", KY_THUAT: "x", THEO_DOI: "x"}

# Mức nặng của sự cố: 1 cần xem, 2 ảnh hưởng một bộ phận, 3 ảnh hưởng bán hàng hoặc tiền.
NHE, VUA, NANG = 1, 2, 3
CHU_MUC = {NHE: "Cần xem", VUA: "Ảnh hưởng bộ phận", NANG: "Ảnh hưởng bán hàng, tiền"}

MO, HET = "Mở", "Đã hết"
CHIP_TONG = {"g": "Bình thường", "y": "Có sự cố", "r": "Sự cố nặng", "x": "Chưa kiểm đủ"}

# Máy kiểm nền chạy mỗi 15 phút. Quá 45 phút không cập nhật là máy kiểm đã ngừng.
CHU_KY_QUET_PHUT = 15
QUET_CU_PHUT = 45

# Nguồn đã nối và nguồn CHƯA nối: màn và PR nói thẳng nguồn nào chưa kiểm được.
NGUON = (
	# ma, ten, bo_phan, mo (khoá vgbGo hoặc "")
	("may_kiem", "Máy kiểm nền", "Hệ thống", ""),
	("hen_gio", "Bộ hẹn giờ của site", "Hệ thống", ""),
	("tac_vu_nen", "Tác vụ nền theo lịch", "Hệ thống", ""),
	("loi_lap", "Lỗi lặp lại trên máy chủ", "Hệ thống", ""),
	("ai", "Dịch vụ AI và trần chi", "Giám đốc", "HNGD"),
	("sao_luu", "Bản sao lưu dữ liệu", "Hệ thống", ""),
	("phuc_hoi_thu", "Phục hồi thử bản sao lưu", "Hệ thống", ""),
	("ton_banh_cu", "Tồn bánh tươi để lâu trong kho", "Kế toán / Thu mua", ""),
)
CHUA_NOI = (
	("email_doi_soat", "Email đối soát đủ theo kỳ, theo cửa hàng", "Kế toán / Thu mua"),
	("gia_von_grab", "Độ phủ giá vốn GrabFood", "Kế toán / Thu mua"),
	("dong_bo_ton_don", "Đồng bộ tồn và đơn (ngoài tác vụ nền)", "Bếp / Kho"),
)
TEN_NGUON = {m: t for m, t, _, _ in NGUON}
BO_PHAN_NGUON = {m: b for m, _, b, _ in NGUON}


def khoa(nguon, pham_vi="", nguyen_nhan=""):
	"""Khoá gộp một sự cố: cùng nguồn, cùng phạm vi, cùng nguyên nhân là MỘT sự cố."""
	tho = "|".join(str(x or "").strip().lower() for x in (nguon, pham_vi, nguyen_nhan))
	return "%s-%s" % (str(nguon or "").strip().lower()[:20], hashlib.sha1(tho.encode("utf-8")).hexdigest()[:16])


def quan_sat(nguon, trang_thai, pham_vi="", nguyen_nhan="", muc=NHE, so=None, anh_huong="",
		hanh_dong="", mo="", thanh_cong=None, chi_tiet=""):
	"""Một kết quả kiểm của một nguồn trong một lượt quét."""
	return {"nguon": nguon, "tt": trang_thai, "pham_vi": pham_vi or "", "nguyen_nhan": nguyen_nhan or "",
		"muc": int(muc or NHE), "so": so, "anh_huong": anh_huong, "hanh_dong": hanh_dong,
		"mo": mo or "", "thanh_cong": thanh_cong, "chi_tiet": chi_tiet,
		"khoa": khoa(nguon, pham_vi, nguyen_nhan)}


def la_su_co(q):
	"""Quan sát nào mở sự cố. Tắt chủ động, thiếu quyền, thiếu nguồn KHÔNG mở sự cố (không có gì
	hỏng để sửa), nhưng cũng không được tính là bình thường trên màn."""
	return q.get("tt") in (LOI, CU, CHUA_CHAY) + KHONG_CAN_NGUOI


_HANG = {LOI: 9, CU: 8, CHUA_CHAY: 7, KY_THUAT: 6, THEO_DOI: 5, THIEU_QUYEN: 4, THIEU_NGUON: 3, TAT: 2, ON: 1}


def tom_nguon(qs):
	"""{nguồn: trạng thái} của một lượt: mỗi nguồn lấy trạng thái xấu nhất trong các quan sát của nó
	(lỗi, cũ, chưa chạy trước; rồi thiếu quyền, thiếu nguồn; rồi tắt; bình thường sau cùng)."""
	ra = {}
	for q in qs or ():
		ng, tt = q.get("nguon"), q.get("tt")
		if ng is None or tt not in _HANG:
			continue
		if ng not in ra or _HANG[tt] > _HANG[ra[ng]]:
			ra[ng] = tt
	return ra


# ------------------------------------------------------------ chu kỳ lịch chạy


def _khoang(truong, toi_da):
	"""Các giá trị của một trường cron ('*', '*/n', 'a,b', 'a-b', số)."""
	ra = set()
	for p in str(truong).split(","):
		buoc = 1
		if "/" in p:
			p, b = p.split("/", 1)
			buoc = int(b)
		if p in ("*", ""):
			a, z = 0, toi_da - 1
		elif "-" in p:
			a, z = (int(x) for x in p.split("-", 1))
		else:
			a = z = int(p)
		ra.update(range(a, z + 1, buoc))
	return sorted(ra)


def chu_ky_phut(tan_suat, cron=""):
	"""Khoảng cách LỚN NHẤT (phút) giữa hai lần chạy liên tiếp của một lịch. None nếu không đọc được.

	Lấy khoảng lớn nhất chứ không trung bình: lịch "8h và 20h" có thể vắng 12 tiếng là bình thường."""
	t = str(tan_suat or "").strip()
	co_dinh = {"All": 4, "Hourly": 60, "Hourly Long": 60, "Hourly Maintenance": 60, "Daily": 1440,
		"Daily Long": 1440, "Daily Maintenance": 1440, "Weekly": 10080, "Weekly Long": 10080,
		"Monthly": 44640, "Monthly Long": 44640, "Yearly": 527040, "Annual": 527040}
	if t in co_dinh:
		return co_dinh[t]
	if t != "Cron":
		return None
	p = str(cron or "").split()
	if len(p) != 5:
		return None
	try:
		phut, gio = _khoang(p[0], 60), _khoang(p[1], 24)
	except ValueError:
		return None
	if p[4] not in ("*", "?") or p[3] not in ("*", "?"):
		return 10080 if p[2] in ("*", "?") else 44640
	if p[2] not in ("*", "?"):
		return 44640
	moc = sorted(g * 60 + m for g in gio for m in phut)
	if not moc:
		return None
	if len(moc) == 1:
		return 1440
	gap = [b - a for a, b in zip(moc, moc[1:])] + [moc[0] + 1440 - moc[-1]]
	return max(gap)


def han_tre(chu_ky):
	"""Quá bao nhiêu phút kể từ lần chạy cuối thì coi là trễ: hai chu kỳ cộng 10 phút chờ hàng đợi."""
	return None if chu_ky is None else 2 * chu_ky + 10


def danh_gia_tac_vu(viec, bay_gio):
	"""viec: {method, frequency, cron_format, stopped, last_execution, creation, loi_cuoi, xong_cuoi}.
	Trả trạng thái của một tác vụ nền. Lỗi chỉ tính khi lần hỏng gần nhất MỚI hơn lần xong gần nhất:
	hỏng một lần rồi chạy lại xong là đã phục hồi."""
	if viec.get("stopped"):
		return TAT
	ck = chu_ky_phut(viec.get("frequency"), viec.get("cron_format"))
	cuoi = viec.get("last_execution")
	if ck is None:
		return THIEU_NGUON
	if not cuoi:
		tao = viec.get("creation")
		if tao and (bay_gio - tao) > timedelta(minutes=han_tre(ck)):
			return CHUA_CHAY
		return THIEU_NGUON
	if (bay_gio - cuoi) > timedelta(minutes=han_tre(ck)):
		return CU
	return LOI if hong_chua_xong(viec) else ON


def hong_chua_xong(viec):
	"""Nhật ký ghi lần hỏng gần nhất mới hơn lần xong gần nhất: bằng chứng hỏng thật."""
	loi, xong = viec.get("loi_cuoi"), viec.get("xong_cuoi")
	return bool(loi and (not xong or xong < loi))


# ------------------------------------------------------------ lỗi lặp


# Tên mô-đun rồi tới ":" "." hay hết; theo sau là khoảng trắng thì chỉ nhận tên có gạch dưới
# ("ban_hang tu ghi so"), để "argument of type ..." không thành nhóm "argument" (v988).
_MO_DUN = re.compile(r"^([a-z][a-z0-9_]{2,40})(?=[:.]|$)|^([a-z][a-z0-9]*_[a-z0-9_]{1,40})(?=\s)")
# Tiêu đề viết chữ thường của các phần cũ: đưa về đúng nhóm thay vì dồn hết vào "khac".
_DAU_NHOM = (("Don web", "don_web"), ("Vagabond: Pancake", "don_web"), ("Vagabond: ZNS", "zalo"),
	("Zalo:", "kenh_zalo"), ("Vagabond: xử HĐĐT", "hddt_cho_xuat"), ("Vagabond: phát hành trong ngày", "hddt_cho_xuat"),
	("Vagabond: phát hành cuối ngày", "hddt_cho_xuat"), ("Vagabond: bù HĐĐT", "hddt_cho_xuat"),
	("Vagabond: không gửi được mã xác thực", "zalo"))
# Tên nghiệp vụ hiện trên màn Hôm nay thay cho mã trơn. Nhóm chưa có tên thì hiện như trước.
TEN_NHOM = {"ban_hang": "Bán hàng, ghi sổ hoá đơn", "don_web": "Đơn web", "zalo": "Tin Zalo cho khách",
	"kenh_zalo": "Tin Zalo nội bộ", "hop_thu_khach": "Madeleine", "pancake_tin": "Tin nhắn qua Pancake",
	"chu_ky_cqt": "Hoá đơn mua, tệp XML", "dung_lai_hddt": "Hoá đơn mua, đọc dòng hàng",
	"hddt_cho_xuat": "Hoá đơn điện tử chờ xuất", "mo_hinh_ai": "Trợ lý AI", "van_don": "Đơn giao hàng",
	"thong_bao": "Thông báo trên điện thoại, máy tính", "zalo_phat_hanh": "Tin phát hành vào nhóm Zalo",
	"frappe": "Máy chủ ERPNext", "khac": "Các phần khác"}


def nhom_loi(tieu_de):
	"""Tên nhóm hiện được của một dòng Error Log, KHÔNG lộ nội dung: chỉ lấy tên mô-đun viết
	thường đứng đầu tiêu đề (vd. "hom_nay_gd: đọc chỉ số hỏng" -> "hom_nay_gd"). Tiêu đề không
	theo dạng đó (có thể chứa tên khách, mã, nội dung thư) thì về nhóm chung."""
	td = str(tieu_de or "").strip()
	for dau, nhom in _DAU_NHOM:
		if td.startswith(dau):
			return nhom
	m = _MO_DUN.match(td)
	return (m.group(1) or m.group(2)) if m else "khac"


# v904: dòng Frappe tự ghi khi site đang cập nhật (bật chế độ bảo trì lúc deploy): mỗi lần
# deploy vài trăm dòng, không có gì hỏng để sửa (site 18/12: 268 dòng lúc deploy v902).
BO_QUA_LOI_LAP = ("Session Stopped",)
# v1061 (anh Việt 25/12/2026 hỏi "Lỗi gì nữa?"): dòng nằm trong Error Log mà không có gì hỏng. Tin tiến độ
# ("Nhật ký:", và "xuất rải" ghi trước v1061), và lời máy từ chối đúng luật khi người dùng bấm.
BO_QUA_DAU = ("Nhật ký:", "Vagabond: xuất rải", "Máy đang tự kéo đơn",
	"frappe.exceptions.PermissionError: Không được phép in tài liệu đã hủy")
NGUONG_LE = 30

# v1061: chuyện gì đang xảy ra và ai làm gì, bằng lời nghiệp vụ, cho các lỗi đã biết.
# (đầu tiêu đề, mức, chuyện, việc cần làm). Việc rỗng: không ai phải làm gì.
CHUYEN_LOI = (
	("Zalo: chưa có nhóm nhận", VUA, "có loại tin nội bộ chưa chọn nhóm Zalo nhận nên không ai nhận được",
		"Quản trị mở Cài đặt lõi và API, mục Nhóm nhận tin, bấm Chọn tin nhận cho đúng nhóm."),
	("kenh_zalo: tin don hang lot tien", NHE, "có tin mang số tiền, máy đã tự bỏ số tiền trước khi gửi", ""),
	("Don web: chua gui duoc su kien Meta", VUA, "đơn web chưa báo được sang Meta nên quảng cáo đếm thiếu đơn, đơn của khách không ảnh hưởng",
		"Quản trị lấy mã Conversions API mới trên Meta, dán vào Cài đặt lõi và API."),
	("Vagabond: Pancake chan the don web", NHE, "Sổ đơn không nhận thẻ của vài đơn web, đơn vẫn vào đủ",
		"Sales xem ghi chú của đơn và gắn tay thẻ còn thiếu."),
	("Vagabond: Pancake tu choi don", NANG, "Sổ đơn từ chối vài đơn web", "Sales kiểm các đơn web mới nhất đã có trong sổ đơn chưa, thiếu thì lên tay."),
	("chu_ky_cqt: M-Invoice từ chối tải XML", NHE, "M-Invoice không cho tải tệp XML của hoá đơn mua, tệp gửi qua email vẫn vào", ""),
	("hop_thu_khach: chưa lấy được tên khách", NHE, "có khách nhắn tin mà chưa lấy được tên, tin nhắn vẫn vào đủ", ""),
	("pancake_tin: chưa lấy được tên khách", NHE, "có khách nhắn tin mà chưa lấy được tên, tin nhắn vẫn vào đủ", ""),
	("doi_chieu_tin:", VUA, "máy đọc lại tin khách trên Facebook, Instagram, Zalo gặp trục trặc, có thể sót tin khách",
		"Sales mở thẳng ứng dụng của kênh xem có tin chưa trả lời; Kỹ thuật đọc nhật ký lỗi để biết kênh nào."),
	("thong_bao: gui that bai", VUA, "có máy của nhân viên không nhận được thông báo của app, các máy khác vẫn nhận",
		"Kỹ thuật đọc nhật ký lỗi để biết máy nào; người dùng máy đó tắt rồi bật lại thông báo ở Cài đặt."),
	("thong_bao: may chu day ban", NHE, "máy chủ thông báo của Apple, Google hoặc Microsoft bận trong chốc lát", ""),
	("zalo_phat_hanh: khong doc duoc ban tin", NHE, "chưa đọc được bản tin cập nhật app để gửi vào nhóm Zalo",
		"Kỹ thuật kiểm bản tin [ĐÃ DEPLOY] của bản đang chạy đã đăng chưa."),
	("van_don: đơn cũ không đọc được từ sổ đơn", NHE, "có đơn quá ngày giao vẫn để mở mà sổ đơn không trả thông tin nữa",
		"Sales mở Vận đơn, xem đơn quá ngày giao còn mở, đơn nào giao xong rồi thì chuyển sang Đã giao."),
	("Zalo giám đốc: chưa", VUA, "có tin Zalo của giám đốc chưa đọc hoặc chưa soạn được, vài phút sau máy thử lại",
		"Giám đốc mở Hôm nay của giám đốc, phần Tin Zalo chờ trả lời, xem câu báo lỗi ở đó."),
	("ban_hang: lech tong don Pancake", VUA, "có đơn lệch tổng tiền với hoá đơn", "Sales mở đơn lệch, sửa lại cho khớp số khách trả."),
	("ban_hang tu ghi so", NANG, "có hoá đơn máy ghi sổ chưa được, nhịp sau máy thử lại",
		"Quản lý điểm bán xem các đơn chưa ghi sổ được trong ngày và bổ sung chỗ thiếu."),
	("Vagabond: phát hành trong ngày", NANG, "có hoá đơn điện tử bị từ chối, nhịp sau máy phát hành lại",
		"Kế toán xem các tờ chưa có số hoá đơn điện tử trong ngày."),
	("Vagabond: phát hành cuối ngày", NANG, "lượt phát hành hoá đơn điện tử cuối ngày còn tờ chưa ra, máy tự bù mỗi giờ",
		"Kế toán xem các tờ chưa có số hoá đơn điện tử."),
	("Vagabond: bù HĐĐT", NANG, "lượt bù hoá đơn điện tử còn tờ chưa ra, giờ sau máy bù tiếp", "Kế toán xem các tờ chưa có số hoá đơn điện tử."),
	("Vagabond: không gửi được mã xác thực", VUA, "có khách không nhận được mã xác thực", "Sales hỗ trợ khách qua chat nếu khách báo."),
	("chi_phi_ai: có lượt gọi chưa ghi vào sổ", VUA, "có lượt gọi AI chưa ghi vào sổ Chi phí AI, tiền AI trên sổ đang thấp hơn thật",
		"Kỹ thuật đọc nhật ký lỗi rồi sửa chỗ ghi sổ; tới lúc đó đối chiếu tiền AI với trang tính tiền của Anthropic."),
	("Vagabond: ZNS khong gui duoc", VUA, "có tin Zalo cho khách không gửi được", "Sales báo khách qua chat nếu khách hỏi."),
)
KHONG_VIEC = "Không ai phải làm gì trên app."
VIEC_KY_THUAT = "Kỹ thuật đọc nhật ký lỗi rồi báo lại, chưa rõ có ảnh hưởng gì không."


def chuyen_loi(tieu_de):
	"""Số thứ tự trong CHUYEN_LOI của một dòng Error Log, None khi chưa biết đó là chuyện gì."""
	td = str(tieu_de or "").strip()
	return next((i for i, c in enumerate(CHUYEN_LOI) if td.startswith(c[0])), None)


def _kieu(tieu_de):
	"""Tiêu đề bỏ số, để cùng một lỗi trên nhiều chứng từ là một kiểu. CHỈ dùng để đếm, không hiện ra màn."""
	return re.sub(r"\d+", "0", str(tieu_de or "").strip())


DAU_THIEU_NHOM = "Zalo: chưa có nhóm nhận"
# v1229: ai phải làm gì là khai rõ theo từng chuyện, không đoán từ câu chữ (Codex #1255). Chuyện có việc cần làm mà không
# khai ở đây thì là việc của NGƯỜI trong tiệm và không tự hết nhờ bản mới.
CHI_KY_THUAT = ("zalo_phat_hanh: khong doc duoc ban tin",)
# Cần người khi còn đang lặp; bản mới lên mà không lặp nữa thì tin đã tới nơi, không ai phải làm gì.
HET_NHO_BAN_MOI = (DAU_THIEU_NHOM, "thong_bao: gui that bai")


def _ten_tin_thieu(x):
	"""v1214: nêu tên từng loại tin chưa có nhóm (tên trong danh mục tin của kenh_zalo), để biết phải chọn nhóm cho tin nào."""
	ds = sorted(x.get("tin") or ())
	return ": " + ", ".join(ds[:6]) + (" và %d loại khác" % (len(ds) - 6) if len(ds) > 6 else "") if ds else ""


def _vo_hai(x):
	"""v1214: mọi dòng của nhóm đều là chuyện đã biết, mức nhẹ và không ai phải làm gì."""
	return bool(x["chuyen"]) and sum(x["chuyen"].values()) == x["so"] and all(CHUYEN_LOI[i][1] == NHE and not CHUYEN_LOI[i][3] for i in x["chuyen"])


def _viec(x):
	"""Các chuyện của một nhóm mà người trong tiệm phải làm gì đó: [bản mới lên mà không lặp nữa thì thôi cần người].
	Chuyện chưa biết là việc của kỹ thuật nên không nằm ở đây."""
	return [CHUYEN_LOI[i][0] in HET_NHO_BAN_MOI for i in x.get("chuyen", {}) if CHUYEN_LOI[i][3] and CHUYEN_LOI[i][0] not in CHI_KY_THUAT]


def cho_ai(x, muc):
	"""v1229: trạng thái của một nhóm lỗi lặp, tức là ai phải làm gì.

	Mức NẶNG (bán hàng, tiền, hoá đơn) luôn là Đang lỗi, kể cả khi vừa cập nhật app: không được giấu.
	Còn việc cho người của tiệm (Sales gắn thẻ, sửa đơn lệch, đối chiếu tiền AI) cũng vậy, vì bản mới không sửa hộ dữ liệu
	đó. Riêng HET_NHO_BAN_MOI (tin chưa có nhóm, máy không nhận thông báo) hết lặp sau cập nhật là thôi nhắc."""
	if muc >= NANG:
		return LOI
	nguoi = _viec(x)
	if any(not thoi for thoi in nguoi):
		return LOI
	if not x.get("sau_ban", True):
		return THEO_DOI
	return LOI if nguoi else KY_THUAT


# Máy cũ còn chạy nốt vài phút sau lúc ghi bản vá: lỗi trong khoảng này vẫn là của bản cũ.
PHUT_DOI_BAN = 10
# Sau khi cập nhật, các lịch chạy dồn lại: trong khoảng này chưa kết luận một lịch là trễ.
PHUT_CHO_LICH = 30


def vua_cap_nhat(moc_ban, bay_gio):
	return bool(moc_ban) and timedelta(0) <= bay_gio - moc_ban <= timedelta(minutes=PHUT_CHO_LICH)


def loi_lap(nhom, x):
	"""(mức, ảnh hưởng, việc cần làm) của một nhóm trong gom_loi_lap, nói rõ từng chuyện và lần gần nhất."""
	biet = sorted(x.get("chuyen", {}).items(), key=lambda p: (-CHUYEN_LOI[p[0]][1], -p[1], p[0]))
	la = x["so"] - sum(n for _, n in biet)
	cau = ["%s%s (%d lần)" % (CHUYEN_LOI[i][2], _ten_tin_thieu(x) if CHUYEN_LOI[i][0] == DAU_THIEU_NHOM else "", n) for i, n in biet]
	viec = []
	for i, _ in biet:
		if CHUYEN_LOI[i][3] and CHUYEN_LOI[i][3] not in viec:
			viec.append(CHUYEN_LOI[i][3])
	muc = max([CHUYEN_LOI[i][1] for i, _ in biet] or [NHE])
	if la:
		cau.append(("%d lỗi lẻ khác nhau, chưa rõ nguyên nhân" if x.get("roi") else "%d lỗi chưa rõ nguyên nhân") % la)
		viec.append(VIEC_KY_THUAT)
		muc = max(muc, muc_loi_lap(la, x.get("gian_la")))
	chu = "; ".join(cau)
	return muc, "%s%s. Lần gần nhất %s." % (chu[:1].upper(), chu[1:], _gio(x.get("cuoi")) or "chưa rõ"), " ".join(viec) or KHONG_VIEC


def gom_loi_lap(dong, nguong=5, moc_ban=None):
	"""dong: [(tieu_de, lan)] của Error Log trong 24 giờ. Trả {nhom: {so, dau, cuoi, gian}} các
	nhóm có từ `nguong` dòng trở lên (lặp lại, không phải một lần lẻ). Bỏ qua BO_QUA_LOI_LAP.

	v904 (Codex #869): nhóm có dòng giãn của loi_gian (một dòng thay cho cả loạt) thì vẫn là lỗi
	lặp dù chưa đủ `nguong` dòng, để sự cố không tự đóng chỉ vì máy ghi thưa lại (gian=True).

	v1061: nhóm chung "khac" chứa lỗi KHÁC nhau của nhiều phần, cộng dồn thì thành "một lỗi lặp 11 lần"
	không có thật. Nhóm này chỉ tính khi một KIỂU lỗi đủ `nguong` dòng, hoặc cả đống từ NGUONG_LE dòng
	(roi=True). chuyen: {số thứ tự trong CHUYEN_LOI: số dòng};
	gian_la: có dòng giãn của lỗi CHƯA có trong CHUYEN_LOI.

	v1214 (anh Việt 29/12/2026 "xử hết lỗi sự cố trong màn"): nhóm chỉ gồm chuyện đã biết là vô hại, không ai phải làm gì
	(M-Invoice không cho tải XML, khách chưa lấy được tên) thì không mở sự cố khi dưới NGUONG_LE dòng: để đó thẻ không bao
	giờ hết và che mất lỗi thật. Từ NGUONG_LE dòng trở lên là bất thường nên vẫn báo. Nhật ký lỗi vẫn còn đủ dòng.

	v1229 moc_ban: lúc cập nhật app gần nhất. sau_ban=True khi còn dòng của bản đang chạy; không biết mốc hay không biết
	giờ của dòng thì coi là của bản đang chạy."""
	from vagabond.loi_gian import la_dong_gian

	g = {}
	for tieu_de, lan in dong or ():
		td = str(tieu_de or "").strip()
		if td in BO_QUA_LOI_LAP or td.startswith(BO_QUA_DAU):
			continue
		n = nhom_loi(tieu_de)
		x = g.setdefault(n, {"so": 0, "dau": lan, "cuoi": lan, "gian": False, "gian_la": False, "roi": False, "chuyen": {}, "kieu": {}, "tin": set(), "sau_ban": False})
		x["so"] += 1
		x["sau_ban"] = x["sau_ban"] or not (moc_ban and lan) or lan > moc_ban + timedelta(minutes=PHUT_DOI_BAN)
		x["gian"] = x["gian"] or la_dong_gian(tieu_de)
		c, k = chuyen_loi(td), _kieu(td)
		if td.startswith(DAU_THIEU_NHOM + " tin "):
			x["tin"].add(td[len(DAU_THIEU_NHOM + " tin "):])
		if c is not None:
			x["chuyen"][c] = x["chuyen"].get(c, 0) + 1
		elif la_dong_gian(tieu_de):
			x["gian_la"] = True
		x["kieu"][k] = x["kieu"].get(k, 0) + 1
		if lan and (x["dau"] is None or lan < x["dau"]):
			x["dau"] = lan
		if lan and (x["cuoi"] is None or lan > x["cuoi"]):
			x["cuoi"] = lan
	x = g.get("khac")
	if x and max(x["kieu"].values()) < nguong:
		x["roi"] = True
		if x["so"] < NGUONG_LE:
			del g["khac"]
	return {k: v for k, v in g.items() if (v["so"] >= nguong or v["gian"]) and not (_vo_hai(v) and v["so"] < NGUONG_LE)}


def muc_loi_lap(so, gian=False):
	"""Mức theo số dòng. Nhóm đã giãn ít dòng mà lỗi vẫn kéo dài: ít nhất Ảnh hưởng bộ phận."""
	m = NANG if so >= 200 else (VUA if so >= 30 else NHE)
	return max(m, VUA) if gian else m


# ------------------------------------------------------------ sao lưu


def danh_gia_sao_luu(lan_cuoi, bay_gio, doc_duoc=True):
	"""Bản sao lưu gần nhất thấy trên máy chủ. Không đọc được thư mục là THIẾU NGUỒN (không xanh);
	quá 26 giờ là CŨ.

	v904: đọc được mà không có tệp nào là TẮT (không kiểm tại chỗ), KHÔNG phải chưa chạy:
	Frappe Cloud chép bản sao lưu ra kho ngoài rồi xoá bản trên máy chủ site (18/12/2026: mục
	Backups có bản thành công mỗi ngày, thư mục site rỗng). Chỉ nhìn được ở Frappe Cloud."""
	if not doc_duoc:
		return THIEU_NGUON
	if not lan_cuoi:
		return TAT
	if bay_gio - lan_cuoi > timedelta(hours=26):
		return CU
	return ON


# v994 (anh Việt 23/12/2026): kho "Pastry - Thành phẩm" treo khoảng 27 triệu bánh tươi
# từ tháng 11 vì từ tháng 12 bánh nhập thẳng kho điểm bán, tồn cũ không ai trừ. Bánh tươi
# không thể nằm kho quá vài ngày: dòng tồn không nhúc nhích quá SO_NGAY_BANH_CU ngày là tồn ảo.
NHOM_BANH_TUOI = ("Bánh lạnh", "Bánh nướng", "Bánh ổ sinh nhật", "Bánh Wholesale")
SO_NGAY_BANH_CU = 7


def danh_gia_ton_banh_cu(dong, bay_gio, so_ngay=SO_NGAY_BANH_CU):
	"""dong: [{"ma", "ten", "kho", "sl", "gt", "cuoi"}] các dòng tồn dương của bánh tươi, cuoi là ngày
	nhập xuất cuối ở kho đó. None là không đọc được (THIẾU NGUỒN, không xanh). Trả một quan sát:
	có dòng để quá so_ngay ngày là LỖI, kèm số dòng, giá trị và các kho."""
	if dong is None:
		return quan_sat("ton_banh_cu", THIEU_NGUON)
	moc = (bay_gio - timedelta(days=so_ngay)).date()
	cu = []
	for d in dong:
		ngay = d.get("cuoi")
		if isinstance(ngay, datetime):
			ngay = ngay.date()
		elif isinstance(ngay, str):
			try:
				ngay = datetime.strptime(ngay[:10], "%Y-%m-%d").date()
			except ValueError:
				ngay = None
		if (d.get("sl") or 0) > 0 and ngay is not None and ngay < moc:
			cu.append(d)
	if not cu:
		return quan_sat("ton_banh_cu", ON)
	gt = sum(float(d.get("gt") or 0) for d in cu)
	kho = sorted({str(d.get("kho") or "").replace(" - TV", "") for d in cu})
	# v1229: nêu tên bánh, số cái, kho để người kiểm kê đi thẳng tới chỗ, không phải mở báo cáo tồn đi tìm.
	theo_mon = {}
	for d in sorted(cu, key=lambda d: (-float(d.get("sl") or 0), str(d.get("kho") or ""))):
		theo_mon.setdefault(d.get("ten") or d.get("ma") or "chưa rõ tên", []).append("%g ở %s" % (float(d["sl"]), str(d.get("kho") or "").replace(" - TV", "")))
	mon = ["%s (%s)" % (t, ", ".join(ds)) for t, ds in list(theo_mon.items())[:3]]
	if len(theo_mon) > 3:
		mon.append("%d món khác" % (len(theo_mon) - 3))
	return quan_sat("ton_banh_cu", LOI, nguyen_nhan="ton_ao", muc=VUA, so=len(cu),
		anh_huong="%d dòng bánh tươi còn tồn quá %d ngày không nhập xuất (khoảng %s đồng) ở %s: "
			"%s. Tồn ảo làm giá trị kho và lãi lỗ sai." % (len(cu), so_ngay, "{:,.0f}".format(gt).replace(",", "."), ", ".join(kho), "; ".join(mon)),
		hanh_dong="Kế toán kiểm kê các kho này, đưa dòng bánh không còn thật về 0 bằng phiếu Kiểm kê; "
			"rồi tìm khâu chuyển kho hay trừ bán bị sót.")


# ------------------------------------------------------------ vòng đời sự cố


def hop_nhat(cu, q, bay_gio):
	"""Gộp quan sát q (đang là sự cố) vào bản ghi sự cố cu (dict hoặc None).

	Trả (bản ghi mới, việc) với việc trong: "mo" (mới), "nang" (nặng lên), "tai_phat",
	"giu" (không đổi gì đáng báo). Hai lượt quét cùng kết quả cho "giu" ở lượt sau."""
	so = q.get("so")
	if cu is None:
		return ({"khoa": q["khoa"], "nguon": q["nguon"], "pham_vi": q["pham_vi"], "nguyen_nhan": q["nguyen_nhan"],
			"trang_thai": MO, "tt": q["tt"], "muc": q["muc"], "muc_da_bao": 0, "can_xem": 0, "so": so, "lan_dau": bay_gio,
			"lan_cuoi": bay_gio, "het_luc": None, "so_lan_tai_phat": 0, "anh_huong": q.get("anh_huong", ""),
			"hanh_dong": q.get("hanh_dong", ""), "mo": q.get("mo", ""), "thanh_cong": q.get("thanh_cong")}, "mo")
	moi = dict(cu)
	moi.update({"tt": q["tt"], "so": so, "lan_cuoi": bay_gio, "anh_huong": q.get("anh_huong", ""),
		"hanh_dong": q.get("hanh_dong", ""), "mo": q.get("mo", ""), "thanh_cong": q.get("thanh_cong") or cu.get("thanh_cong")})
	if cu.get("trang_thai") == HET:
		moi.update({"trang_thai": MO, "het_luc": None, "lan_dau": bay_gio, "muc": q["muc"],
			"so_lan_tai_phat": int(cu.get("so_lan_tai_phat") or 0) + 1})
		return moi, "tai_phat"
	# v1061: mức là mức của lượt này, nhẹ đi thì hạ (trước giữ mức cao nhất, thẻ đỏ mãi). Nặng lại đúng
	# mức đã báo thì nen_bao không báo lần nữa (muc_da_bao).
	moi["muc"] = q["muc"]
	if q["tt"] in KHONG_CAN_NGUOI:
		moi["can_xem"] = 0
	# v1229: từ chỗ không cần ai làm thành cần người làm cũng là nặng lên.
	can_nguoi = cu.get("tt") in KHONG_CAN_NGUOI and q["tt"] not in KHONG_CAN_NGUOI
	return moi, "nang" if can_nguoi or q["muc"] > int(cu.get("muc") or 0) else "giu"


def tu_dong(cu, doc_duoc, bay_gio):
	"""Sự cố đang mở mà lượt này KHÔNG còn thấy khoá của nó. Chỉ đóng khi nguồn của nó lượt này
	đọc được (bằng chứng phục hồi). Nguồn không kiểm được (thiếu nguồn, thiếu quyền, đọc hỏng) thì
	GIỮ mở: không có bằng chứng phục hồi thì không được coi là đã hết."""
	if cu.get("trang_thai") != MO or not doc_duoc:
		return cu, None
	moi = dict(cu)
	moi.update({"trang_thai": HET, "het_luc": bay_gio, "can_xem": 0})
	return moi, "het"


def nguon_doc_duoc(qs_cua_nguon, pham_vi=None):
	"""Các quan sát của MỘT nguồn trong lượt. Đọc được khi có ít nhất một quan sát và không quan sát
	nào là thiếu nguồn hay thiếu quyền. Tắt chủ động là đọc được: nguồn tắt thì sự cố cũ không còn.

	pham_vi (phạm vi của sự cố đang xét đóng): chỉ tính quan sát thiếu nguồn của cả nguồn (phạm vi
	rỗng) và của đúng phạm vi đó. Một tác vụ chưa kiểm được thì sự cố cũ của CHÍNH nó giữ mở, sự cố
	của tác vụ khác đã chạy lại vẫn tự đóng (Codex #798)."""
	ds = list(qs_cua_nguon or ())
	if pham_vi is not None:
		pv = str(pham_vi or "").strip().lower()
		xet = [q for q in ds if str(q.get("pham_vi") or "").strip().lower() in ("", pv)]
	else:
		xet = ds
	return bool(ds) and not any(q.get("tt") in (THIEU_NGUON, THIEU_QUYEN) for q in xet)


def nen_bao(viec, cu=None, moi=None):
	"""Chỉ gắn nhãn Mới (cần giám đốc xem) khi mới phát sinh, nặng lên hoặc tái phát. "giu" và
	"het" không báo. Đã báo đúng mức này rồi (hai tiến trình cùng thấy, tải lại) thì không báo lại."""
	if viec not in ("mo", "nang", "tai_phat") or (moi or {}).get("tt") in KHONG_CAN_NGUOI:
		return False
	# v1229: từ chỗ không cần ai làm thành cần người thì luôn báo, dù mức đó đã báo từ trước (Codex #1255).
	da = int((cu or {}).get("muc_da_bao") or 0) if viec == "nang" and (cu or {}).get("tt") not in KHONG_CAN_NGUOI else 0
	return int((moi or {}).get("muc") or 0) > da


# ------------------------------------------------------------ cho màn


def may_kiem(lan_quet, bay_gio):
	"""Trạng thái của chính máy kiểm nền, đọc từ thời điểm cập nhật lưu trên site."""
	if not lan_quet:
		return CHUA_CHAY
	if bay_gio - lan_quet > timedelta(minutes=QUET_CU_PHUT):
		return CU
	return ON


def _ton(tu, bay_gio):
	if not tu:
		return ""
	p = int((bay_gio - tu).total_seconds() // 60)
	if p < 60:
		return "%d phút" % max(p, 0)
	if p < 1440:
		return "%d giờ" % (p // 60)
	return "%d ngày" % (p // 1440)


def _gio(x):
	return x.strftime("%H:%M %d/%m") if isinstance(x, datetime) else ""


def dong_man(sc, bay_gio):
	"""Một dòng sự cố cho màn: ảnh hưởng, bộ phận, số trường hợp, lần thành công gần nhất, thời
	gian tồn, việc cần làm, màn mở. Không có tên khách, nội dung thư hay log thô."""
	ng = sc.get("nguon")
	ten = (TEN_NHOM.get(sc.get("pham_vi")) if ng == "loi_lap" else None) or TEN_NGUON.get(ng, ng)
	return {"khoa": sc.get("khoa"), "ten": ten, "pham_vi": sc.get("pham_vi") or "",
		"tt": sc.get("tt"), "chu_tt": CHU_TT.get(sc.get("tt"), ""), "muc": int(sc.get("muc") or NHE),
		"chu_muc": CHU_MUC.get(int(sc.get("muc") or NHE), ""), "bo_phan": BO_PHAN_NGUON.get(ng, ""),
		"so": sc.get("so"), "anh_huong": sc.get("anh_huong") or "", "hanh_dong": sc.get("hanh_dong") or "",
		"mo": sc.get("mo") or "", "thanh_cong": _gio(sc.get("thanh_cong")), "ton": _ton(sc.get("lan_dau"), bay_gio),
		"tai_phat": int(sc.get("so_lan_tai_phat") or 0), "moi": 1 if sc.get("can_xem") else 0}


HEN_GIO_TAT = {"khoa": "hen_gio-tat", "nguon": "hen_gio", "tt": LOI, "muc": NANG, "so": 1,
	"anh_huong": "Mọi việc tự động (tin nhắc, đối soát, đồng bộ, máy kiểm này) đang đứng.",
	"hanh_dong": "Báo quản trị bật lại bộ hẹn giờ của site trên Frappe Cloud."}


def cho_man(su_co_mo, nguon_tt, lan_quet, bay_gio, da_dong_24h=0, hen_gio_tat=False, hen_gio_da_xem=None):
	"""Dữ liệu mục Sức khoẻ hệ thống. su_co_mo: các sự cố đang mở; nguon_tt: {nguồn: trạng thái}
	của lượt quét gần nhất. Nặng trước, rồi tồn lâu trước.

	hen_gio_tat: đọc lúc mở màn. Bộ hẹn giờ tắt thì chính máy kiểm cũng không chạy nên không thể
	tự ghi sự cố này: màn dựng dòng đó tại chỗ. hen_gio_da_xem: lúc giám đốc bấm Đã xem khi đang tắt.
	Đã xem SAU lượt quét cuối thì lần tắt này đã xem, bỏ nhãn Mới; bật lại, quét được rồi tắt lần nữa
	thì lượt quét mới hơn lúc xem nên Mới trở lại (Codex #798).

	`tong`: "r" có sự cố nặng hoặc máy kiểm ngừng; "y" có sự cố; "x" các nguồn đã kiểm đều ổn
	nhưng còn nguồn chưa kiểm được; "g" CHỈ khi mọi nguồn đều đã kiểm và bình thường."""
	mk = may_kiem(lan_quet, bay_gio)
	su_co_mo = list(su_co_mo or ())
	if hen_gio_tat:
		da_xem = bool(hen_gio_da_xem) and (not lan_quet or hen_gio_da_xem >= lan_quet)
		su_co_mo.append(dict(HEN_GIO_TAT, lan_dau=lan_quet, can_xem=0 if da_xem else 1))
	xep = sorted(su_co_mo, key=lambda s: (-int(s.get("muc") or NHE), s.get("lan_dau") or bay_gio))
	tat_ca = [dong_man(s, bay_gio) for s in xep]
	ds = [d for d in tat_ca if d["tt"] not in KHONG_CAN_NGUOI]
	ky_thuat = [d for d in tat_ca if d["tt"] in KHONG_CAN_NGUOI]
	nguon_tt = dict(nguon_tt or {})
	chua_kiem = [{"ma": m, "ten": TEN_NGUON.get(m, m), "chu_tt": "Cất ở kho ngoài" if (m, nguon_tt.get(m)) == ("sao_luu", TAT) else CHU_TT.get(nguon_tt.get(m), "Chưa kiểm lượt nào")}
		for m, _, _, _ in NGUON if m != "may_kiem" and nguon_tt.get(m) in (None, THIEU_NGUON, THIEU_QUYEN, TAT)]
	chua_kiem += [{"ma": m, "ten": t, "chu_tt": "Chưa nối nguồn"} for m, t, _ in CHUA_NOI]
	if mk == CU or any(d["muc"] >= NANG for d in ds):
		tong = "r"
	elif mk != ON or ds:
		tong = "y"
	elif chua_kiem:
		tong = "x"
	else:
		tong = "g"
	return {"tong": tong, "may_kiem": mk, "chu_may_kiem": CHU_TT[mk], "lan_quet": _gio(lan_quet),
		"quet_cach": _ton(lan_quet, bay_gio), "su_co": ds, "ky_thuat": ky_thuat, "chua_kiem": chua_kiem, "da_dong_24h": int(da_dong_24h or 0),
		"so_moi": len([d for d in ds if d["moi"]]), "chip": CHIP_TONG[tong]}
