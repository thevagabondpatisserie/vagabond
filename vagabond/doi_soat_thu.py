# -*- coding: utf-8 -*-
"""v641: đối soát tự động qua hộp thư doisoat@ (anh Việt duyệt 06/11/2026).

Anh Việt 06/11/2026: "anh không muốn tải thủ công lên erp vì có khả năng bị gian
lận". Anh duyệt 8 ảnh mẫu và 10 tin Zalo, chốt hộp thư nhận là
doisoat@thevagabondpatisserie.com trên Mắt Bão, và "tệp tải tay có duyệt, đưa vào
mục việc cần làm của giám đốc là được để anh duyệt, nhưng vẫn ưu tiên luồng tự
động trên hết".

Luồng một thư:
  bộ lọc Roundcube gửi BẢN SAO nguyên vẹn -> hộp doisoat@ -> máy chủ ERP đọc mỗi
  15 phút qua IMAP (chỉ đọc, không đánh dấu, không xoá; v1413: đọc thẳng thêm Gmail
  của tiệm, nơi Shinhan gửi thư gốc) -> lưu nguyên bản .eml chỉ
  đọc -> kiểm chữ ký số DKIM (doi_soat_dkim) -> đối tác đúng tên miền và chữ ký
  hợp lệ thì đọc tệp đính kèm qua ĐÚNG MỘT lối doi_soat_vendor._nhan_byte như tải
  tay -> khớp tiền, nối chứng từ -> xác nhận.

Sáu bước trên app (buoc_nguon) chính là sáu bước của luồng: 1 Nhận thư, 2 Xác
thực, 3 Đọc tệp, 4 Khớp tiền, 5 Nối chứng từ, 6 Xác nhận (v1383: đủ năm bước
thì máy tự xác nhận, kế toán chỉ xem nguồn còn kẹt).

Đường vào của một nguồn (trường duong_vao):
  Từ thư     thư có chữ ký số đúng tên miền đối tác;
  Chờ duyệt  tải tay, hoặc thư đối tác không chữ ký mà Cài đặt cho nhận có duyệt;
  Đã duyệt   giám đốc đã duyệt (người tải không tự duyệt được);
  Từ chối    giám đốc từ chối: dòng thôi tính, giữ để tra;
  (trống)    nguồn tải tay trước bản này: giữ nguyên, không sửa, gọi "Trước khi có thư".
Không có gì ở đây tạo chứng từ kế toán (giữ đúng luật của doi_soat_vendor).

Phần THUẦN đứng trước, phần chạm Frappe đứng sau.
"""

import base64
import hashlib
import json
import re
from datetime import date, datetime, timedelta

DT_THU = "Vagabond Doi Soat Thu"
DT_NGUON = "Vagabond Doi Soat Nguon"
CAI_DAT = "Vagabond Settings"
KENH = "Hộp thư đối soát"
KENH_TAY = ("Tải tay", "Email")
DV_THU, DV_CHO, DV_DA, DV_TU_CHOI = "Từ thư", "Chờ duyệt", "Đã duyệt", "Từ chối"
KQ_XAC_THUC, KQ_CHO, KQ_CHAN, KQ_KHONG_TEP = "Đã xác thực", "Chờ duyệt", "Bị chặn", "Không có tệp"
KQ_LOI = "Lỗi xử lý"
# Codex #544 F1: một thư xử lý lỗi thì giữ mốc ở trước nó để lượt sau thử lại;
# lỗi tới lần thứ SO_THU_LAI thì ghi sổ thư "Lỗi xử lý" (giữ bản gốc) rồi đi tiếp,
# để một thư hỏng không chặn mãi các thư sau.
SO_THU_LAI = 3
# Codex #544 vòng 2: tra khoá chữ ký lỗi tạm (DNS, mạng) thì thử lại tới ngần
# này giờ tính từ lần lỗi đầu, không tính theo số lần (cả hộp thư cùng chờ vì
# mọi thư đều cần tra khoá). Quá hạn mới ghi "Lỗi xử lý" (đọc lại được bằng tay).
GIO_THU_LAI_DNS = 24
DUOI = (".csv", ".txt", ".xlsx", ".xlsm", ".xls", ".pdf", ".zip")
TOI_DA_MOI_LUOT = 40
TOI_DA_BYTE_THU = 30 * 1024 * 1024
HOP = "doisoat@"
DUONG_APP = "/doi-soat-nha-cung-cap"
NGUONG_LECH_MAC_DINH = 1000.0
NGUONG_PHI_MAC_DINH = 0.1
BIEU_NOI_DIA_MAC_DINH = 1.44
SO_LOI_BAO = 2
# v643: hộp thư nội bộ được chuyển tiếp mặc định (anh Việt 07/11/2026 "đồng ý luôn
# thư forward tự động"). Gieo vào Cài đặt một lần; anh sửa trên trang Cài đặt.
NOI_BO_MAC_DINH = ("account@thevagabondpatisserie.com", "thevagabondbakery@gmail.com")
NGUON_NOI_BO = "Chuyển tiếp nội bộ"
# v1413 (anh Việt 02/01/2027 "Đọc luôn từ cái hộp thư gốc"): Shinhan gửi thẳng vào
# Gmail của tiệm, bản chuyển tiếp sang doisoat@ có ngày bị máy chủ từ chối (10 báo
# cáo tháng 12). Máy đọc thẳng Gmail, chỉ tìm thư từ tên miền đối tác tin cậy.
GMAIL_MAC_DINH = NOI_BO_MAC_DINH[1]
GMAIL_MAY, GMAIL_CONG = "imap.gmail.com", 993
GMAIL_SO_NGAY = 45
THANG_IMAP = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")

# Người gửi tin cậy mặc định (tên hiện, tên miền, bắt buộc chữ ký). Gieo vào bảng
# Cài đặt một lần khi bảng còn trống; anh sửa trên app.
NGUOI_GUI_MAC_DINH = (
	("OnePay", "onepay.vn", 1),
	("Payoo", "payoo.com.vn", 1),
	# v651 (anh Việt 12/11/2026): thư Shinhan do BC Card Việt Nam ký (d=bccardvn.com).
	("Shinhan (POS và thẻ tín dụng)", "shinhan.com.vn, bccardvn.com", 1),
	("Grab", "grab.com, grabtaxi.com", 1),
	("ShopeeFood", "shopeefood.vn, shopee.vn", 1),
	("GreenSM (Xanh SM)", "greensm.com, xanhsm.com", 1),
	("Be", "be.com.vn", 1),
	("Meta (biên lai quảng cáo)", "facebookmail.com, facebook.com", 1),
)
# v651 (anh Việt 12/11/2026, hướng B): đối tác ký DKIM hỏng ngay từ phía họ
# (Shinhan: chữ ký bccardvn.com mà thân thư không khớp). Chỉ với các tên miền
# này, máy tin kết quả SPF mà Gmail của tiệm ghi lúc thư vào và google.com niêm
# phong bằng ARC (doi_soat_dkim.kiem_arc). Không mở cho đối tác nào khác.
TIN_ARC_GOOGLE = ("shinhan.com.vn",)
TAN_SUAT = ("Hằng ngày", "Hằng tháng", "Không theo lịch")
# Lịch thư dự kiến mặc định: (nguồn như tên trên báo cáo, tần suất, hạn giờ,
# hạn ngày trong tháng, chỉ ngày làm việc).
LICH_MAC_DINH = (
	("OnePay", "Hằng ngày", 12, 0, 1),
	("Shinhan POS", "Hằng ngày", 12, 0, 1),
	# v678 (anh Việt 20/11/2026): tiệm không dùng Payoo nữa, không chờ thư Payoo.
	("GrabFood", "Hằng ngày", 18, 0, 0),
	("ShopeeFood", "Hằng ngày", 12, 0, 0),
	("Thẻ tín dụng Shinhan", "Hằng tháng", 0, 5, 0),
	("Grab for Business", "Hằng tháng", 0, 5, 0),
	("Xanh SM doanh nghiệp", "Hằng tháng", 0, 5, 0),
	("Be for Business", "Hằng tháng", 0, 5, 0),
)

TEN_BUOC = ("Nhận thư", "Xác thực", "Đọc tệp", "Khớp tiền", "Nối chứng từ", "Xác nhận")
# v1383: nguồn đủ năm bước thì máy tự xác nhận, ghi tên người dùng này.
MAY = "Administrator"
DUONG = (
	("thu", "Từ thư ✓"), ("cho_duyet", "Chờ duyệt"), ("da_duyet", "Tải tay đã duyệt"),
	("tu_choi", "Bị từ chối"), ("cu", "Trước khi có thư"),
)


# ------------------------------------------------------------ THUẦN: tên miền

def xu_ly_loi(lan, dns_tu=None, bay=None):
	"""THUẦN. Thư xử lý lỗi lần thứ `lan`: "thu_lai" (giữ mốc, lượt sau đọc lại)
	hay "ghi_loi" (ghi sổ thư lỗi, đi tiếp).

	dns_tu: lỗi là tra khoá chữ ký lỗi tạm, lỗi đầu tiên lúc dns_tu (chuỗi
	"YYYY-MM-DD HH:MM:SS"); thử lại tới GIO_THU_LAI_DNS giờ, không tính số lần."""
	if dns_tu:
		try:
			dau = datetime.strptime(str(dns_tu)[:19], "%Y-%m-%d %H:%M:%S")
			nay = datetime.strptime(str(bay)[:19], "%Y-%m-%d %H:%M:%S")
		except ValueError:
			return "ghi_loi"
		return "thu_lai" if nay - dau < timedelta(hours=GIO_THU_LAI_DNS) else "ghi_loi"
	return "thu_lai" if int(lan or 0) < SO_THU_LAI else "ghi_loi"


def phai_doc_lai_dns(ket_qua, chu_ky):
	"""THUẦN. Codex #544 vòng 2: thư chưa được nhận là thư có chữ ký đúng mà có
	chữ ký chưa kiểm được vì tra khoá lỗi TẠM thì chưa được kết luận (chặn hay
	chờ duyệt): phải đọc lại khi mạng ổn."""
	return ket_qua != KQ_XAC_THUC and any(c.get("tam") for c in (chu_ky or []))


def danh_hop(may, cong, dia_chi, thu_muc):
	"""THUẦN. Danh tính thư mục đang đọc: máy chủ, cổng, tài khoản, thư mục.
	Codex #544 vòng 3: UIDVALIDITY chỉ có nghĩa TRONG một thư mục của một máy
	chủ; hộp thư khác có thể trùng số. Tên máy chủ, tài khoản không phân biệt
	hoa thường; tên thư mục giữ nguyên (IMAP phân biệt), trừ INBOX."""
	tm = (thu_muc or "").strip() or "INBOX"
	if tm.upper() == "INBOX":
		tm = "INBOX"
	return "%s:%s|%s|%s" % ((may or "").strip().lower().rstrip("."), int(cong or 0) or 993, (dia_chi or "").strip().lower(), tm)


def moc_doc(tt, uv, danh=None):
	"""THUẦN. Mốc đọc (UID cuối, các thư đang thử lại) của thư mục có
	UIDVALIDITY uv. Codex #544 vòng 2: UIDVALIDITY đổi (hộp thư làm lại, chuyển
	máy chủ) thì UID cũ vô nghĩa: mốc về 0, bỏ mọi đếm lỗi cũ; trả thêm
	doi=True để nơi gọi ghi ngay mốc mới TRƯỚC khi đọc thư nào.

	Codex #544 vòng 3: mốc gắn với danh tính thư mục (danh_hop). Quản trị đổi
	máy chủ, tài khoản hay thư mục thì mốc về 0 dù UIDVALIDITY trùng số. Mốc
	cũ chưa ghi danh tính (chưa có) thì nhận danh tính hiện tại, không đọc lại."""
	cung = int(tt.get("uidvalidity") or 0) == int(uv or 0)
	if cung and danh is not None and tt.get("hop") and tt.get("hop") != danh:
		cung = False
	if not cung:
		return dict(uid=0, loi_uid={}, dns_tu={}, doi=True)
	return dict(uid=int(tt.get("uid") or 0), loi_uid=dict(tt.get("loi_uid") or {}), dns_tu=dict(tt.get("dns_tu") or {}),
		doi=False)


def mien_cua(dia_chi):
	"""THUẦN. "OnePay <no-reply@OnePay.vn>" -> "onepay.vn"."""
	s = (dia_chi or "").strip().lower()
	if "<" in s and ">" in s:
		s = s[s.rindex("<") + 1:s.rindex(">")]
	return s.rsplit("@", 1)[-1].strip().rstrip(".") if "@" in s else ""


def tach_mien(s):
	"""THUẦN. "grab.com, Grabtaxi.com; x" -> ["grab.com", "grabtaxi.com", "x"]."""
	return [x.strip().lower().lstrip("@").rstrip(".") for x in re.split(r"[,;\s]+", s or "") if x.strip()]


def thuoc(mien, ds):
	"""THUẦN. mien là ds[i] hoặc tên miền con của ds[i]."""
	mien = (mien or "").lower()
	return bool(mien) and any(mien == x or mien.endswith("." + x) for x in ds if x)


def dong_cua(mien, nguoi_gui):
	"""THUẦN. Dòng người gửi tin cậy ứng với tên miền thư (tên miền dài khớp trước)."""
	cap = [(len(x), d) for d in nguoi_gui for x in d["mien"] if thuoc(mien, [x])]
	return max(cap, key=lambda c: c[0])[1] if cap else None


def tach_dia_chi(s):
	"""THUẦN (v643). Ô Cài đặt nhiều địa chỉ (xuống dòng, dấu phẩy, chấm phẩy,
	có thể kèm tên "Kế toán <a@b>") thành danh sách địa chỉ viết thường."""
	ra = []
	for x in re.split(r"[,;\n]+", s or ""):
		x = x.strip()
		if "<" in x and ">" in x:
			x = x[x.rindex("<") + 1:x.rindex(">")]
		x = x.strip().strip("<>").strip().lower().rstrip(".")
		if re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", x) and x not in ra:
			ra.append(x)
	return ra


def _received(tieu_de):
	return [(re.sub(r"\s+", " ", v.replace("\r\n", " ")).strip()) for t, v in tieu_de if t.lower() == "received"]


def qua_may_chu_dang_nhap(tieu_de, dia_chi):
	"""THUẦN (v643). Thư do chính hộp dia_chi gửi qua máy chủ thư của tiệm CÓ
	đăng nhập (SMTP AUTH), như account@ gửi từ Outlook qua Mắt Bão.

	tieu_de: [(tên, giá trị)] theo thứ tự trong thư (chữ thường hay hoa đều được).
	Chỉ tin các ô Received do máy chủ của tiệm thêm: ô TRÊN CÙNG là của máy chủ
	tiệm (người gửi không viết lên trên được), lấy tên máy ở "by". Đi xuống, bỏ
	qua các chặng nội bộ (with LMTP, with local); chặng SMTP ĐẦU TIÊN gặp được
	là lúc thư vào máy chủ tiệm, phải do đúng máy đó nhận và ghi "with esmtpa"
	hoặc "esmtpsa" (có đăng nhập). Ô Received người gửi tự chèn nằm dưới chặng
	đó nên không đổi được kết luận. Thêm: Return-Path phải đúng dia_chi."""
	rec = _received(tieu_de)
	if not rec:
		return False
	m = re.search(r"\bby ([^\s;()]+)", rec[0], re.I)
	if not m:
		return False
	may = m.group(1).lower().rstrip(".")
	rp = [v for t, v in tieu_de if t.lower() == "return-path"]
	if not rp or tach_dia_chi(rp[0]) != [dia_chi.lower()]:
		return False
	for r in rec:
		w = re.search(r"\bwith ([A-Za-z0-9]+)", r, re.I)
		by = re.search(r"\bby ([^\s;()]+)", r, re.I)
		giao = (w.group(1).lower() if w else "")
		if giao in ("lmtp", "local"):
			continue
		return bool(by) and by.group(1).lower().rstrip(".") == may and giao in ("esmtpa", "esmtpsa")
	return False


def quyet_noi_bo(dia_chi, so_from, chu_ky, dang_nhap):
	"""THUẦN (v643). Thư từ hộp thư nội bộ được chuyển tiếp (Cài đặt).

	Nhận ngay (đường Từ thư, không chờ duyệt, anh Việt 07/11/2026) khi thư đúng
	là của hộp đó: có chữ ký số hợp lệ của chính tên miền địa chỉ (Gmail ký
	gmail.com), hoặc gửi qua máy chủ thư của tiệm có đăng nhập. Không có bằng
	chứng nào thì là thư mạo danh hộp nội bộ: chặn và báo Zalo."""
	ra = dict(ket_qua=KQ_CHAN, nguon=NGUON_NOI_BO, ly_do="", ky_boi="", bao_zalo=0, bat_buoc=1, noi_bo=1)
	if so_from != 1:
		ra["ly_do"] = "Thư có %s địa chỉ người gửi; thư hợp lệ chỉ có đúng một." % so_from
		return ra
	mien = mien_cua(dia_chi)
	sau = (" Tệp chuyển tiếp không còn chữ ký gốc của đối tác; máy nhận vì địa chỉ này nằm trong "
		"Hộp thư nội bộ được chuyển tiếp ở Cài đặt, và vẫn đối chiếu tiền về ngân hàng như thư đối tác.")
	dat = [c for c in chu_ky or [] if c.get("dat") and thuoc(c.get("d"), [mien])]
	if dat:
		ra.update(ket_qua=KQ_XAC_THUC, ky_boi=dat[0]["d"],
			ly_do="Thư chuyển tiếp từ hộp nội bộ %s, chữ ký số %s hợp lệ.%s" % (dia_chi, dat[0]["d"], sau))
		return ra
	if dang_nhap:
		ra.update(ket_qua=KQ_XAC_THUC,
			ly_do="Thư chuyển tiếp từ hộp nội bộ %s, không có chữ ký số nhưng gửi qua máy chủ thư của tiệm có "
			"đăng nhập.%s" % (dia_chi, sau))
		return ra
	ra.update(bao_zalo=1, ly_do="Thư ghi người gửi là hộp nội bộ %s nhưng không có chữ ký số của %s và không gửi qua "
		"máy chủ thư của tiệm có đăng nhập: có thể là thư mạo danh." % (dia_chi, mien))
	return ra


def can_kiem_arc(mien, chu_ky, nguoi_gui):
	"""THUẦN. Thư có cần kiểm chuỗi ARC không: người gửi thuộc đối tác có tên
	miền trong TIN_ARC_GOOGLE và thư chưa có chữ ký hợp lệ của chính đối tác."""
	d = dong_cua(mien, nguoi_gui)
	if not d or not any(thuoc(m, TIN_ARC_GOOGLE) for m in d["mien"]):
		return False
	return not any(c.get("dat") and thuoc(c.get("d"), d["mien"]) for c in chu_ky or [])


def quyet_dinh(mien, so_from, chu_ky, nguoi_gui, arc=None):
	"""THUẦN. Quyết một thư: nhận, chờ duyệt hay chặn.

	chu_ky: kết quả doi_soat_dkim.kiem_thu ([{d, dat, ly_do}]).
	Nhận khi có MỘT chữ ký hợp lệ mà tên miền ký thuộc danh sách tên miền của
	chính đối tác đó (thư From merchant.grab.com ký d=grab.com là hợp lệ; thư
	From onepay.vn mà chỉ có chữ ký của dịch vụ gửi thư hộ thì không)."""
	ra = dict(ket_qua=KQ_CHAN, nguon="", ly_do="", ky_boi="", bao_zalo=0, bat_buoc=1)
	if so_from != 1:
		ra["ly_do"] = "Thư có %s địa chỉ người gửi; thư hợp lệ chỉ có đúng một." % so_from
		return ra
	d = dong_cua(mien, nguoi_gui)
	if not d:
		ra["ly_do"] = "Người gửi (%s) không nằm trong danh sách đối tác tin cậy ở Cài đặt." % (mien or "không rõ")
		return ra
	ra["nguon"], ra["bat_buoc"] = d["ten"], 1 if d.get("bat_buoc") else 0
	dat = [c for c in chu_ky or [] if c.get("dat") and thuoc(c.get("d"), d["mien"])]
	if dat:
		ra.update(ket_qua=KQ_XAC_THUC, ky_boi=dat[0]["d"], ly_do="Chữ ký số %s hợp lệ." % dat[0]["d"])
		if dat[0].get("ghi_chu"):
			ra["ly_do"] += " " + dat[0]["ghi_chu"]
		return ra
	# v651 hướng B: chỉ đối tác trong TIN_ARC_GOOGLE, chỉ khi Gmail ghi SPF đạt cho
	# đúng tên miền người gửi (cũng là tên miền của đối tác) và chuỗi ARC hợp lệ.
	if arc and arc.get("dat") and thuoc(mien, TIN_ARC_GOOGLE) and thuoc(arc.get("spf_mien"), [mien]):
		ra.update(ket_qua=KQ_XAC_THUC, ky_boi="google.com (ARC)", ly_do=(
			"Chữ ký số của %s hỏng từ phía đối tác; Gmail của tiệm xác nhận máy chủ %s được phép gửi "
			"(SPF đạt, chuỗi ARC do google.com ký hợp lệ)." % (d["ten"], arc["spf_mien"])))
		return ra
	cua_minh = [c for c in chu_ky or [] if thuoc(c.get("d"), d["mien"])]
	if cua_minh:
		ly = cua_minh[0].get("ly_do") or "Chữ ký số không hợp lệ."
	elif chu_ky:
		ly = "Thư chỉ có chữ ký của %s, không có chữ ký của %s." % (
			", ".join(sorted({c.get("d") or "?" for c in chu_ky})), d["mien"][0])
	else:
		ly = "Thư không có chữ ký số của %s." % d["mien"][0]
	if d.get("bat_buoc"):
		ra.update(ly_do=ly, bao_zalo=1)
	else:
		ra.update(ket_qua=KQ_CHO, ly_do=ly + " Cài đặt cho nhận thư không chữ ký của %s: chờ Giám đốc duyệt." % d["ten"])
	return ra


# ------------------------------------------------------------ THUẦN: đọc thư

def _phan_tep(msg, vao_long=False):
	"""Các phần lá của thư, KHÔNG đi vào thư lồng (message/rfc822): tệp nằm trong
	thư được chuyển tiếp không còn chữ ký của đối tác. v643: thư từ hộp nội bộ
	được chuyển tiếp (vao_long) thì có đi vào, vì Outlook chuyển tiếp dạng đính
	kèm cả thư gốc."""
	if msg.get_content_maintype() == "message":
		if not vao_long:
			return
		for p in (msg.get_payload() if isinstance(msg.get_payload(), list) else [msg.get_payload()]):
			if hasattr(p, "get_content_maintype"):
				yield from _phan_tep(p, vao_long)
		return
	if msg.is_multipart():
		for p in msg.get_payload():
			yield from _phan_tep(p, vao_long)
	else:
		yield msg


def doc_thu(tho, vao_long=False):
	"""THUẦN. Tách những gì cần từ thư gốc (bytes)."""
	import email
	from email import policy
	from email.utils import getaddresses, parsedate_to_datetime

	msg = email.message_from_bytes(tho, policy=policy.default)
	tu = [str(x) for x in (msg.get_all("From") or [])]
	dia = [a for _n, a in getaddresses(tu) if a]
	try:
		gui = parsedate_to_datetime(str(msg.get("Date") or "")).strftime("%Y-%m-%d %H:%M:%S")
	except Exception:
		gui = ""
	tep, chu, html = [], "", ""
	for p in _phan_tep(msg, vao_long):
		if not p.get_filename() and not html and p.get_content_type() == "text/html":
			try:
				html = p.get_content()
			except Exception:
				html = ""
		ten = p.get_filename()
		if ten and ten.lower().endswith(DUOI):
			b = p.get_payload(decode=True) or b""
			if b:
				tep.append((ten.replace("/", "_").replace("\\", "_")[:140], b))
		elif not chu and p.get_content_type() in ("text/plain", "text/html"):
			try:
				chu = p.get_content()
			except Exception:
				chu = ""
	return dict(nguoi_gui=(tu[0] if tu else "")[:140], dia_chi=dia[0] if len(dia) == 1 else "",
		mien=mien_cua(dia[0]) if len(dia) == 1 else "", so_from=len(dia) if len(tu) <= 1 else len(tu),
		tieu_de=" ".join(str(msg.get("Subject") or "").split())[:140], message_id=str(msg.get("Message-ID") or "")[:140],
		gui_luc=gui, than=re.sub(r"<[^>]+>", " ", chu or "")[:5000], tep=tep, than_html=html or "",
		# v890 Codex #850: trường Date nguyên văn (có múi giờ) cho nơi cần đổi ra giờ Việt Nam.
		gui_goc=str(msg.get("Date") or "")[:80])


TEN_TEP_THAN = "than-thu.html"
# Mẫu báo cáo nằm trong THÂN thư (không có tệp đính kèm). Chỉ các mẫu này mới
# lấy thân thư làm tệp, để thư thường không thành nguồn "mẫu chưa nhận".
MAU_THAN_THU = ("the_shinhan_thu",)


def tep_tu_than(t):
	"""THUẦN (v797). Thư không có tệp đính kèm mà thân thư HTML là báo cáo
	đối tác có mẫu (sao kê thẻ Shinhan) thì trả [(tên, byte)] để nhận như một
	tệp; còn lại trả []."""
	from vagabond import doi_soat_doc as tep_doc
	from vagabond import doi_soat_mau as mau_bc

	if t.get("tep") or not t.get("than_html"):
		return []
	b = t["than_html"].encode("utf-8")
	try:
		ds = tep_doc.doc_tep(TEN_TEP_THAN, b)
	except tep_doc.LoiTep:
		return []
	return [(TEN_TEP_THAN, b)] if any(mau_bc.nhan_dien(x) in MAU_THAN_THU for x in ds) else []


# ------------------------------------------------------------ THUẦN: sáu bước

def duong_vao(n):
	"""THUẦN. Khoá đường vào của một nguồn (xem docstring đầu tệp)."""
	dv, kenh = n.get("duong_vao") or "", n.get("kenh_nhan") or ""
	if dv == DV_CHO:
		return "cho_duyet"
	if dv == DV_TU_CHOI:
		return "tu_choi"
	if kenh == KENH:
		return "thu"
	if dv == DV_DA:
		return "da_duyet"
	return "cu"


def loc_duong(k):
	"""THUẦN. Bộ lọc kiểu Frappe của một chip Đường vào, cùng nghĩa với duong_vao."""
	return {
		"thu": {"kenh_nhan": KENH, "duong_vao": ["in", [DV_THU, DV_DA]]},
		"cho_duyet": {"duong_vao": DV_CHO},
		"da_duyet": {"kenh_nhan": ["in", list(KENH_TAY)], "duong_vao": DV_DA},
		"tu_choi": {"duong_vao": DV_TU_CHOI},
		"cu": {"kenh_nhan": ["in", list(KENH_TAY)], "duong_vao": ["is", "not set"]},
	}.get(k or "", {})


def buoc_nguon(n):
	"""THUẦN. Sáu bước của một nguồn: tt là chuỗi 6 ký tự (x xong, v đang chờ,
	d có sự cố, n chưa tới / chưa áp dụng), hien là bước đang kẹt (1..6, 7 là
	đã hoàn tất), ghi là một dòng nói kẹt gì, nhan là ghi chú từng bước."""
	tt, nhan = [], []
	kenh, dv = n.get("kenh_nhan") or "", n.get("duong_vao") or ""
	# 1. Nhận.
	tt.append("x")
	nhan.append("Từ hộp thư đối soát" if kenh == KENH else ("Tải tay" if kenh == "Tải tay" else "Email cũ (chưa xác thực)"))
	# 2. Xác thực.
	if dv == DV_TU_CHOI:
		tt.append("d"), nhan.append("Giám đốc đã từ chối" + (": " + n["ly_do_duyet"] if n.get("ly_do_duyet") else ""))
	elif dv == DV_CHO:
		tt.append("v"), nhan.append("Thư không chữ ký, chờ Giám đốc duyệt" if kenh == KENH else "Tải tay, chờ Giám đốc duyệt")
	elif dv == DV_DA:
		tt.append("x"), nhan.append("Giám đốc đã duyệt")
	elif kenh == KENH:
		tt.append("x"), nhan.append("Chữ ký số của đối tác hợp lệ")
	else:
		tt.append("n"), nhan.append("Tải tay trước khi có duyệt, chưa xác thực")
	# 3. Đọc tệp.
	st = n.get("trang_thai") or ""
	if st == "Đã nhận":
		tt.append("x"), nhan.append("Đọc đủ dòng, khớp tổng trên tệp")
	elif st == "Lỗi tệp":
		tt.append("d"), nhan.append("Tệp không đọc được")
	else:
		tt.append("d"), nhan.append("Còn dòng hoặc tổng cần xem")
	# 4. Khớp tiền.
	nhom, tien = n.get("nhom") or "", n.get("trang_thai_tien") or ""
	if float(n.get("phi_vuot") or 0) > 0:
		tt.append("d"), nhan.append("Phí thu cao hơn biểu phí hợp đồng")
	elif nhom == "Tiền bán":
		if tien in ("Đã thấy tiền về", "Không áp dụng"):
			tt.append("x"), nhan.append("Tiền về ngân hàng khớp" if tien == "Đã thấy tiền về" else "Không cần khớp tiền")
		elif tien in ("Lệch tiền về", "Chưa thấy tiền về"):
			tt.append("d"), nhan.append(tien)
		elif st != "Đã nhận":
			tt.append("n"), nhan.append("Khớp tiền sau khi đọc đủ dòng")
		else:
			tt.append("v"), nhan.append("Trùng số tiền, kế toán chọn" if tien == "Cần chọn tiền về" else "Chưa đối chiếu tiền về")
	elif nhom == "Thẻ tín dụng":
		ks = n.get("kiem_so_du") or ""
		if ks == "Khớp":
			tt.append("x"), nhan.append("Phương trình dư nợ khớp")
		elif ks == "Lệch":
			tt.append("d"), nhan.append("Phương trình dư nợ lệch")
		else:
			tt.append("v"), nhan.append("Chưa dựng được dư nợ (thiếu sao kê kỳ trước hoặc bảng gõ tay)")
	else:
		tt.append("x"), nhan.append("Không cần khớp tiền")
	# 5. Nối chứng từ.
	chua = int(n.get("so_chua_noi") or 0)
	if chua:
		tt.append("v"), nhan.append("%s/%s dòng đã nối" % (int(n.get("so_da_noi") or 0), int(n.get("so_da_noi") or 0) + chua))
	else:
		tt.append("x"), nhan.append("Đủ chứng từ")
	# 6. Xác nhận: chỉ khi năm bước trước xanh.
	truoc = all(c == "x" for c in tt)
	if n.get("xac_nhan_luc"):
		tt.append("x" if truoc else "d")
		nhan.append((("Máy đã xác nhận, đủ năm bước" if n.get("xac_nhan_boi") == MAY else "Kế toán đã xác nhận") if truoc else "Đã xác nhận nhưng số đổi sau đó, cần xác nhận lại"))
	elif truoc:
		tt.append("v"), nhan.append("Đủ năm bước, máy tự xác nhận trong một giờ")
	else:
		tt.append("n"), nhan.append("Mở khi năm bước trước xanh")
	# Bước đang kẹt: bỏ qua bước 2 xám của nguồn cũ để nguồn cũ vẫn lọc được
	# theo bước 3, 4, 5.
	hien = 7
	for i, c in enumerate(tt):
		if c == "x" or (i == 1 and c == "n"):
			continue
		hien = i + 1
		break
	ghi = "Đã hoàn tất" if hien == 7 else nhan[hien - 1]
	return dict(tt="".join(tt), hien=hien, ghi=ghi, nhan=nhan, xac_nhan_duoc=1 if (truoc and not n.get("xac_nhan_luc")) else 0)


def dem_buoc(rows):
	"""THUẦN. Số nguồn ĐANG KẸT (vàng hoặc đỏ) ở từng bước 1..6."""
	dem = {}
	for r in rows:
		b = buoc_nguon(r)
		if b["hien"] <= 6 and b["tt"][b["hien"] - 1] in ("v", "d"):
			dem[b["hien"]] = dem.get(b["hien"], 0) + 1
	return dem


# ------------------------------------------------------------ THUẦN: thư dự kiến

def _d(x):
	if isinstance(x, datetime):
		return x.date()
	if isinstance(x, date):
		return x
	s = str(x or "")[:10]
	return date.fromisoformat(s) if len(s) == 10 else None


def nghi(d, le=None):
	"""THUẦN (v1383). Ngày ngân hàng và đối tác không làm việc: thứ Bảy, Chủ nhật, ngày lễ."""
	d = _d(d)
	return d.weekday() >= 5 or bool(le and le(d))


def so_ngay_lam_viec(tu, den, le=None):
	"""THUẦN (v1383). Số ngày làm việc SAU ngày tu, tới hết ngày den."""
	tu, den = _d(tu), _d(den)
	return sum(1 for i in range(1, (den - tu).days + 1) if not nghi(tu + timedelta(days=i), le))


# v1383 (anh Việt 01/01/2027 "máy lo hết mấy này đi chứ em"). Đo trên site từ 24/11 tới
# 31/12/2026: GrabFood, ShopeeFood không thiếu ngày nào, thư về muộn nhất 2 ngày; hai lần
# nhắc 12:30 và 18:30 trong ngày toàn báo thư chưa tới giờ gửi hay ngày ngân hàng nghỉ.
TRE_THU = 3      # thư của ngày bán d: nhắc khi đã qua 3 ngày làm việc
TRE_TIEN = 2     # tiền, hay báo cáo của khoản tiền đã về: quá 2 ngày làm việc
NGAY_XET_THU = 14


def thu_qua_han(lich, hom_nay, nguon, ngay_bat, le=None, tien_mo=()):
	"""THUẦN (v1383). Thư đối soát cần NGƯỜI tìm, mỗi thư một dict(khoa, vendor, tai_khoan, viec).

	Đối tác gửi mọi ngày (GrabFood, ShopeeFood): ngày bán nào qua TRE_THU ngày làm việc
	mà chưa có báo cáo. Đối tác chỉ gửi ngày làm việc (OnePay, Shinhan POS) thì ngày không
	có giao dịch sẽ không có thư, nên căn cứ vào TIỀN: tien_mo là [{vendor, ngay, tien}]
	khoản đã về ngân hàng mà chưa báo cáo nào nhận. Đối tác gửi hằng tháng: như thu_thieu.
	Tệp tải tay đang chờ giám đốc duyệt có việc riêng của giám đốc, không nhắc ở đây."""
	hom, bat = _d(hom_nay), _d(ngay_bat)
	if not bat:
		return []
	ra = []
	for l in lich or []:
		v = l.get("vendor") or ""
		if l.get("tan_suat") == "Hằng tháng":
			ra.extend(dict(khoa="thu|" + x["khoa"], vendor=v, tai_khoan="", viec="chưa có báo cáo %s" % _dm(x["ngay"]))
				for x in thu_thieu([l], hom, 24, nguon, bat) if not x.get("cho_duyet"))
			continue
		if l.get("tan_suat") != "Hằng ngày":
			continue
		if l.get("ngay_lam_viec"):
			gom = {}
			for x in tien_mo:
				if x["vendor"] == v and so_ngay_lam_viec(x["ngay"], hom, le) >= TRE_TIEN:
					gom[x["ngay"]] = gom.get(x["ngay"], 0) + int(x["tien"])
			ra.extend(dict(khoa="thu|%s|%s" % (d, v), vendor=v, tai_khoan="", viec="tiền về ngày %s (%s) mà chưa có báo cáo" % (_dm(d), _tien(gom[d])))
				for d in sorted(gom))
			continue
		cua = [x for x in nguon if x.get("vendor") == v]
		gan = hom - timedelta(days=NGAY_XET_THU)
		for tk in sorted({x.get("tai_khoan") or "" for x in cua if (_d(x.get("den_ngay")) or date.min) >= gan}) or [""]:
			for i in range(NGAY_XET_THU, 0, -1):
				d = hom - timedelta(days=i)
				if d < bat or so_ngay_lam_viec(d, hom, le) < TRE_THU:
					continue
				if not any((not tk or (x.get("tai_khoan") or "") == tk) and _phu_ngay(x, d) and (da_co_tep(x) or cho_duyet_tay(x)) for x in cua):
					ra.append(dict(khoa="thu|%s|%s|%s" % (d, v, tk), vendor=v, tai_khoan=tk,
						viec="chưa có báo cáo ngày %s" % _dm(d.isoformat())))
	return ra


def thu_thieu(lich, hom_nay, gio, nguon, ngay_bat, le=None):
	"""THUẦN. Thư dự kiến đã quá hạn mà chưa về qua hộp thư.

	lich: [{vendor, tan_suat, han_gio, han_ngay, ngay_lam_viec}]
	nguon: [{vendor, tai_khoan, tu_ngay, den_ngay, kenh_nhan, duong_vao}] trong 40 ngày.
	ngay_bat: ngày hộp thư bắt đầu đọc được (trước đó không xét).
	Trả [{vendor, tai_khoan, ngay (ISO, ngày giao dịch hay tháng), han, khoa, cho_duyet}].
	Một nguồn có nhiều tài khoản (OnePay thẻ và VietQR) thì xét từng tài khoản đã
	thấy trong 14 ngày qua.

	v797 (12/12/2026): tệp tải tay giám đốc ĐÃ DUYỆT tính là đã có (đúng lời
	nhắc "tải tay tệp gốc, chờ Giám đốc duyệt"); bốn đối tác tháng chưa từng gửi
	thẳng tới hộp thư nên trước đây kế toán tải tay, giám đốc duyệt rồi mà tin
	vẫn báo chưa về mãi. Tệp tải tay còn chờ duyệt vẫn ở danh sách, mang
	cho_duyet=1 để tin và màn hình nói rõ đang chờ giám đốc, không phải chờ kế toán."""
	hom_nay, ngay_bat = _d(hom_nay), _d(ngay_bat)
	if not ngay_bat:
		return []
	ra = []
	for l in lich or []:
		v = l.get("vendor") or ""
		ts = l.get("tan_suat") or ""
		cua = [x for x in nguon if x.get("vendor") == v]
		tu_thu = [x for x in cua if da_co_tep(x)]
		cho = [x for x in cua if cho_duyet_tay(x)]
		if ts == "Hằng ngày":
			han = int(l.get("han_gio") or 12)
			if gio < han:
				continue
			if l.get("ngay_lam_viec") and nghi(hom_nay, le):
				continue
			d = hom_nay - timedelta(days=1)
			if d < ngay_bat:
				continue
			khoa_tk = sorted({x.get("tai_khoan") or "" for x in cua if (_d(x.get("den_ngay")) or date.min) >= hom_nay - timedelta(days=14)}) or [""]
			for tk in khoa_tk:
				co = any((not tk or (x.get("tai_khoan") or "") == tk) and _d(x.get("tu_ngay") or x.get("den_ngay"))
					and _d(x.get("tu_ngay") or x.get("den_ngay")) <= d <= _d(x.get("den_ngay") or x.get("tu_ngay")) for x in tu_thu)
				if not co:
					dang_cho = any((not tk or (x.get("tai_khoan") or "") == tk) and _phu_ngay(x, d) for x in cho)
					ra.append(dict(vendor=v, tai_khoan=tk, ngay=d.isoformat(), han="%02d:00" % han,
						khoa="%s|%s|%s" % (d.isoformat(), v, tk), cho_duyet=1 if dang_cho else 0))
		elif ts == "Hằng tháng":
			han = int(l.get("han_ngay") or 5)
			if hom_nay.day < han:
				continue
			cuoi = hom_nay.replace(day=1) - timedelta(days=1)
			dau = cuoi.replace(day=1)
			if ngay_bat > cuoi:
				continue
			co = any(dau <= (_d(x.get("den_ngay")) or date.min) <= cuoi for x in tu_thu)
			if not co:
				dang_cho = any(dau <= (_d(x.get("den_ngay")) or date.min) <= cuoi for x in cho)
				ra.append(dict(vendor=v, tai_khoan="", ngay=dau.isoformat()[:7], han="ngày %02d" % han,
					khoa="%s|%s|" % (dau.isoformat()[:7], v), cho_duyet=1 if dang_cho else 0))
	return ra


def da_co_tep(n):
	"""THUẦN. Nguồn này có tính là thư dự kiến đã về không: qua hộp thư đối
	soát (như cũ), hoặc tải tay mà giám đốc đã duyệt (v797). Một chỗ cho tin
	nhắc, khối Hộp thư và thẻ Chưa về."""
	return n.get("kenh_nhan") == KENH or n.get("duong_vao") == DV_DA


def cho_duyet_tay(n):
	"""THUẦN. Tải tay (hay email cũ) đang chờ giám đốc duyệt."""
	return n.get("kenh_nhan") != KENH and n.get("duong_vao") == DV_CHO


def _phu_ngay(x, d):
	a = _d(x.get("tu_ngay") or x.get("den_ngay"))
	b = _d(x.get("den_ngay") or x.get("tu_ngay"))
	return bool(a and b and a <= d <= b)


# ------------------------------------------------------------ THUẦN: biểu phí

def so_bieu(v):
	"""THUẦN. "1,44", "1.44%", 1.44 -> 1.44; rỗng hay sai -> 0.0."""
	if v in (None, ""):
		return 0.0
	try:
		return max(0.0, float(str(v).replace("%", "").replace(",", ".").strip()))
	except ValueError:
		return 0.0


def bieu_cho(the, vung, bieu):
	"""THUẦN. Biểu phí hợp đồng của một nhóm giao dịch; 0 là chưa khai (không kiểm)."""
	the, vung = (the or "").upper(), (vung or "").upper()
	if "NAPAS" in the:
		return so_bieu(bieu.get("napas"))
	if vung.startswith("DOMESTIC"):
		return so_bieu(bieu.get("noi_dia"))
	if vung.startswith("INTERNATIONAL"):
		return so_bieu(bieu.get("quoc_te"))
	return 0.0


def phi_vuot(phi_the, bieu, nguong=NGUONG_PHI_MAC_DINH):
	"""THUẦN. Phí thu dư so với biểu phí hợp đồng. Trả (tổng dư, chi tiết)."""
	ct, tong = [], 0
	for g in phi_the or []:
		muc = bieu_cho(g.get("the"), g.get("vung"), bieu)
		if not muc:
			continue
		if float(g.get("mdr") or 0) - muc < nguong - 1e-9:
			continue
		dung = int(round(int(g.get("gop") or 0) * muc / 100.0))
		du = int(g.get("phi") or 0) - dung
		if du <= 0:
			continue
		tong += du
		ct.append(dict(the=g.get("the"), vung=g.get("vung"), mdr=g.get("mdr"), bieu=muc,
			gop=int(g.get("gop") or 0), phi=int(g.get("phi") or 0), du=du))
	return tong, ct


# ------------------------------------------------------------ THUẦN: tin Zalo

def _tien(x):
	from vagabond.tin_tai_chinh import tien
	return tien(x)


def _dm(x):
	s = str(x or "")
	if len(s) == 7:
		return "tháng %s/%s" % (s[5:7], s[:4])
	return "%s/%s" % (s[8:10], s[5:7]) if len(s) >= 10 else s


def _gio(x):
	s = str(x or "")
	return "%s %s" % (s[11:16], _dm(s)) if len(s) >= 16 else _dm(s)


def _vung(v):
	return {"DOMESTIC": "nội địa", "INTERNATIONAL": "quốc tế"}.get((v or "").upper(), (v or "").lower())


def tin_gia_danh(nguon, nguoi_gui, luc, ly_do):
	"""THUẦN. Tin 1: thư giả danh bị chặn."""
	return ("Chặn 1 thư tự xưng %s" % nguon, [
		"Người gửi ghi: %s, %s" % (nguoi_gui, _gio(luc)),
		"%s KHÔNG nhận số liệu." % ly_do,
		"Có thể là thư giả. Đừng mở tệp đính kèm, đừng làm theo nội dung thư."])


def _gon_dong(dong, ten, toi_da=5):
	return dong[:toi_da] + (["và %s %s nữa" % (len(dong) - toi_da, ten)] if len(dong) > toi_da else [])


def gom_thieu_thu(ds):
	"""THUẦN (v1397). Mỗi đối tác một dòng: một báo cáo thì ghi rõ, nhiều thì đếm và ghi từ ngày nào tới ngày nào.
	Trước đó tin kê từng báo cáo, 10 dòng Shinhan giống hệt nhau (anh Việt 02/01/2027)."""
	theo = {}
	for x in ds:
		theo.setdefault(x["vendor"], []).append(x)
	ra = []
	for v, cac in theo.items():
		if len(cac) == 1:
			ra.append("%s: %s" % (v, cac[0]["viec"]))
			continue
		ngay = sorted(m.group() for m in (re.search(r"\d{4}-\d{2}-\d{2}", str(x.get("khoa") or "")) for x in cac) if m)
		ra.append("%s: %s báo cáo%s" % (v, len(cac), ", từ %s tới %s" % (_dm(ngay[0]), _dm(ngay[-1])) if len(ngay) == len(cac) else ""))
	return ra


def tin_thieu_thu(ds):
	"""THUẦN. Tin 2 (v1383): thư đã quá hạn thật, mỗi thư chỉ nhắc một lần."""
	return ("Còn thiếu %s báo cáo của đối tác" % len(ds), _gon_dong(gom_thieu_thu(ds), "đối tác") + [
		"Tìm trong hộp thư của tiệm rồi chuyển tiếp tới %s. Không có thì xin đối tác gửi lại." % HOP])


def tin_hop_thu_loi(tu_luc, ly_do, hop=HOP):
	"""THUẦN. Tin 3: không đọc được hộp thư."""
	return ("ERP không đọc được hộp thư %s từ %s" % (hop, _gio(tu_luc)), [
		"Lý do: %s" % ly_do,
		"Trong lúc này thư đối soát vẫn nằm trong hộp thư, không mất. Giám đốc mở Cài đặt lõi để khai lại mật khẩu."])


def ma_diem_nguon(tai_khoan):
	"""THUẦN (v649). Mã điểm bán của một nguồn đối soát từ tài khoản nguồn
	("GRABFOOD:5-C4E1NPWGG2WZFA" ra "TCV"), đọc từ đúng bảng ánh xạ cửa hàng của
	bộ đọc báo cáo. Không rõ thì "" (OnePay, Payoo một tài khoản cho cả tiệm)."""
	from vagabond import doi_soat_mau as m

	ma = str(tai_khoan or "").split(":", 1)[-1].strip()
	for bang in (m.GRAB_DIEM, m.SHOPEE_DIEM, m.GREENSM_DIEM):
		if ma in bang:
			return bang[ma]
	return ""


def ten_vendor_diem(vendor, ten_diem=""):
	"""THUẦN (v649). "GrabFood Trần Cao Vân": ba cửa hàng Grab cùng ngày gửi ba tin
	giống hệt nhau thì kế toán không biết tin nào của chỗ nào (anh Việt 11/11/2026)."""
	return ("%s %s" % (vendor or "", ten_diem)).strip() if ten_diem else (vendor or "")


def tin_tep_loi(vendor, ky, ly_do):
	"""THUẦN. Tin 4: tệp đối soát từ thư đọc không được.

	v678 (anh Việt 20/11/2026 "sửa luôn mấy cái thông báo Zalo này"): đọc lỗi là
	việc của quản trị hệ thống (sửa mẫu đọc), Kế toán không làm gì được, nên tin
	đi nhóm Hệ thống (ht_ds_tep_loi), không đi nhóm Kế toán nữa."""
	return ("Tệp đối soát %s %s không đọc được" % (vendor, ky), [
		(ly_do or "Tệp lỗi.")[:300],
		"Dòng đọc được đã nhận. Mở nguồn xem chữ gốc của dòng lỗi rồi sửa mẫu đọc; sửa xong bấm Đọc lại."])


def tin_lech_tien(ds):
	"""THUẦN. Tin 5 (v1383): các đợt lệch tiền mà máy đã tìm không ra lý do.
	ds: [{vendor, ky, bao, nhan}]."""
	def mot(x):
		lech = int(x["nhan"]) - int(x["bao"])
		return "%s, %s: %s %s" % (x["vendor"], x["ky"], "thiếu" if lech < 0 else "dư", _tien(abs(lech)))
	return ("Đối tác trả lệch tiền: %s đợt" % len(ds), _gon_dong([mot(x) for x in ds], "đợt") + [
		"Máy đã tìm mà chưa ra lý do. Mở từng đợt xem, rồi hỏi đối tác phần chênh."])


def tin_chua_thay_tien(ds):
	"""THUẦN. Tin 6: đợt đối tác báo đã chuyển mà ngân hàng chưa thấy tiền."""
	return ("Đối tác báo đã chuyển, chưa thấy tiền: %s đợt, %s" % (len(ds), _tien(sum(x["tien"] for x in ds))),
		_gon_dong(["%s, %s: %s" % (x["vendor"], x["ky"], _tien(x["tien"])) for x in ds], "đợt") + ["Xem sao kê, chưa có thì hỏi đối tác."])


def tin_phi_cao(vendor, ky, ct, thang):
	"""THUẦN. Tin 7: phí thu cao hơn biểu phí hợp đồng."""
	dong = ["Thẻ %s %s: thu %s%%, hợp đồng %s%%, dư %s trên %s" % (
		x["the"].title(), _vung(x["vung"]), _so(x["mdr"]), _so(x["bieu"]), _tien(x["du"]), _tien(x["gop"])) for x in ct[:6]]
	dong.append("Tháng này đã dư %s." % _tien(thang))
	return ("%s thu phí cao hơn hợp đồng, %s" % (vendor, ky), dong)


def _so(x):
	s = ("%.3f" % float(x or 0)).rstrip("0").rstrip(".")
	return s.replace(".", ",")


def tin_don_thieu_erp(ds):
	"""THUẦN. Tin 8: giao dịch đối tác đã thu mà ERP chưa có đơn."""
	return ("Đối tác đã thu tiền, app chưa có đơn: %s giao dịch" % len(ds), _gon_dong(["%s %s%s: %s" % (x["vendor"], _dm(x["ngay"]),
		(" " + str(x["gio"])[:5]) if x.get("gio") else "", _tien(x["tien"])) for x in ds], "giao dịch") + [
		"Hỏi cửa hàng đơn của các giờ này, có đơn thì bấm Đối chiếu lại."])


def tin_bill_lech(nhom, ten_diem=None):
	"""THUẦN. v647: bill thu ngân chọn thẻ/sàn mà báo cáo đối tác không khớp.
	nhom: [(tên kênh, ngày, [bill])]. v1397: mọi kênh, mọi ngày chung MỘT tin. Ít bill thì ghi rõ từng bill
	kèm số đối tác ghi (v648, điểm bán so được ngay); nhiều thì mỗi kênh một ngày một dòng."""
	ten_diem = ten_diem or {}
	tong = sum(len(b) for _t, _n, b in nhom)
	if tong <= 5:
		dong = ["%s %s, %s %s: %s, %s%s" % (t, _dm(n), ten_diem.get(x.get("diem"), x.get("diem") or ""), x["name"], _tien(x["tien"]),
			x["trang_thai"].lower(), (", báo cáo ghi %s" % _tien(x["tien_bao_cao"])) if x.get("tien_bao_cao") is not None else "")
			for t, n, b in nhom for x in b]
	else:
		dong = _gon_dong(["%s %s: %s bill, %s" % (t, _dm(n), len(b), _tien(sum(x["tien"] for x in b))) for t, n, b in nhom], "dòng", 6)
	return ("%s bill không khớp báo cáo đối tác" % tong, dong + [
		"Kiểm cách trả và mã chuẩn chi trên bill, sửa xong bấm Đối chiếu lại."])


def tin_tai_tay(nguoi, vendor, ky, so_dong, tien, ly_do, tu_thu=False):
	"""THUẦN. Tin 10: tệp tải tay (hoặc thư không chữ ký) chờ giám đốc duyệt."""
	dau = ("Thư %s không có chữ ký số, chờ Giám đốc duyệt" % vendor) if tu_thu else (
		"%s vừa tải tay 1 tệp đối soát, chờ Giám đốc duyệt" % (nguoi or "Kế toán"))
	return (dau, ["%s %s, %s dòng, %s" % (vendor, ky, so_dong, _tien(tien)),
		"Lý do: %s" % (ly_do or "không ghi")])


# ------------------------------------------------------------ THUẦN: Gmail gốc

def cau_hinh_gmail(ch, dia_chi, mat_khau):
	"""THUẦN. Cấu hình đọc thẳng Gmail của tiệm từ cấu hình chung; chưa khai mật
	khẩu ứng dụng hoặc việc đọc thư đang tắt thì None. Google hiện mật khẩu ứng
	dụng thành bốn cụm cách nhau dấu cách, dán nguyên vẫn dùng được."""
	mk = re.sub(r"\s+", "", mat_khau or "")
	if not (ch.get("bat") and mk):
		return None
	return dict(ch, gmail=1, dia_chi=(dia_chi or "").strip() or GMAIL_MAC_DINH, mat_khau=mk,
		may_chu=GMAIL_MAY, cong=GMAIL_CONG, thu_muc="")


def thu_muc_tat_ca(dong):
	"""THUẦN. Tên thư mục "Tất cả thư" của Gmail từ trả lời lệnh LIST. Nhận bằng cờ
	\\All vì tên đổi theo ngôn ngữ; đọc ở đây để thư đã lưu trữ hay gắn nhãn vẫn
	thấy. Không có cờ thì đọc Hộp thư đến."""
	for d in dong or []:
		d = d.decode("latin-1") if isinstance(d, bytes) else str(d or "")
		m = re.match(r'\s*\(([^)]*)\)\s+(?:"[^"]*"|NIL)\s+(.+?)\s*$', d)
		if m and "\\all" in m.group(1).lower().split():
			return m.group(2).strip('"')
	return "INBOX"


def cau_tim_gmail(cuoi, tu_ngay, nguoi_gui):
	"""THUẦN. Mỗi tên miền đối tác một câu tìm IMAP. Thư riêng của tiệm và khách
	không bao giờ được tải về."""
	d = tu_ngay
	since = "%02d-%s-%04d" % (d.day, THANG_IMAP[d.month - 1], d.year)
	mien = []
	for n in nguoi_gui or []:
		for m in n.get("mien") or []:
			if re.fullmatch(r"[a-z0-9.-]+", m or "") and m not in mien:
				mien.append(m)
	return [("UID", "%d:*" % (int(cuoi or 0) + 1), "SINCE", since, "FROM", '"%s"' % m) for m in mien]


# ------------------------------------------------------------ THUẦN: máy chủ IMAP

def chon_may_chu(dia_chi, may_chu, cong, hop_co):
	"""THUẦN. (máy chủ, cổng). Ô Máy chủ để trống thì lấy máy chủ nhận thư của
	một hộp thư cùng tên miền đã khai trong ERP (erp@, sales@...)."""
	m = (may_chu or "").strip()
	m = re.sub(r"^(imaps?://)", "", m, flags=re.I).strip("/ ")
	if ":" in m and not cong:
		m, c = m.rsplit(":", 1)
		cong = int(c) if c.isdigit() else 0
	cong = int(cong or 0) or 993
	if m:
		return m, cong
	mien = mien_cua(dia_chi)
	for h in hop_co or []:
		if mien and mien_cua(h.get("email_id")) == mien and (h.get("email_server") or "").strip():
			return h["email_server"].strip(), int(h.get("incoming_port") or 0) or cong
	return "", cong


def ly_do_imap(e):
	"""THUẦN. Câu lỗi IMAP viết cho người dùng."""
	s = str(e or "")
	k = s.lower()
	if "authenticationfailed" in k or "login" in k and ("fail" in k or "invalid" in k) or "auth" in k and "fail" in k:
		return "sai mật khẩu hoặc tên đăng nhập hộp thư."
	if "timed out" in k or "timeout" in k:
		return "máy chủ thư không trả lời (quá giờ chờ)."
	if "name or service not known" in k or "nodename" in k or "getaddrinfo" in k:
		return "sai tên máy chủ thư."
	if "quota" in k or "over" in k and "limit" in k:
		return "hộp thư đầy."
	if "select" in k or "mailbox" in k and "exist" in k:
		return "không thấy thư mục cần đọc trong hộp thư."
	return "mất kết nối tới máy chủ thư (%s)." % s[:120]


# ============================================================ PHẦN CHẠM FRAPPE

def _frappe():
	import frappe

	return frappe


def _bang(doc, fn):
	return [r.as_dict() if hasattr(r, "as_dict") else dict(r) for r in (doc.get(fn) or [])]


def cau_hinh():
	"""Cấu hình đọc từ Cài đặt lõi (Vagabond Settings). Bảng trống dùng mặc định."""
	frappe = _frappe()
	s = frappe.get_cached_doc(CAI_DAT)
	ng = [dict(ten=(r.get("ten") or "").strip(), mien=tach_mien(r.get("ten_mien")), bat_buoc=1 if r.get("bat_buoc_chu_ky") else 0)
		for r in _bang(s, "ds_nguoi_gui") if r.get("ten_mien")]
	if not ng:
		ng = [dict(ten=t, mien=tach_mien(m), bat_buoc=b) for t, m, b in NGUOI_GUI_MAC_DINH]
	lich = [dict(vendor=(r.get("nguon") or "").strip(), tan_suat=r.get("tan_suat") or "", han_gio=r.get("han_gio") or 12,
		han_ngay=r.get("han_ngay") or 5, ngay_lam_viec=r.get("ngay_lam_viec") or 0) for r in _bang(s, "ds_lich_thu")
		if r.get("nguon")]
	if not lich:
		lich = [dict(vendor=v, tan_suat=t, han_gio=g, han_ngay=n, ngay_lam_viec=l) for v, t, g, n, l in LICH_MAC_DINH]
	return dict(
		bat=1 if s.get("ds_thu_bat") else 0, dia_chi=(s.get("ds_thu_dia_chi") or "").strip(),
		may_chu=s.get("ds_thu_may_chu") or "", cong=s.get("ds_thu_cong") or 0,
		thu_muc=(s.get("ds_thu_thu_muc") or "").strip() or "INBOX", nguoi_gui=ng, lich=lich,
		noi_bo=tach_dia_chi(s.get("ds_thu_noi_bo")),
		nguong_lech=float(s.get("ds_nguong_lech") or 0) or NGUONG_LECH_MAC_DINH,
		nguong_phi=so_bieu(s.get("ds_nguong_phi")) or NGUONG_PHI_MAC_DINH,
		bieu=dict(noi_dia=s.get("ds_bieu_noi_dia"), quoc_te=s.get("ds_bieu_quoc_te"), napas=s.get("ds_bieu_napas")),
	)


KHOA_TRANG_THAI = "vgb_ds_hop_thu"
KHOA_GMAIL = "vgb_ds_gmail"


def _ch_gmail(ch=None):
	"""Cấu hình đọc Gmail gốc, None khi chưa khai."""
	frappe = _frappe()
	s = frappe.get_doc(CAI_DAT)
	try:
		mk = s.get_password("ds_gmail_mat_khau", raise_exception=False) or ""
	except Exception:
		mk = ""
	return cau_hinh_gmail(ch or cau_hinh(), s.get("ds_gmail_dia_chi"), mk)


def trang_thai(khoa=KHOA_TRANG_THAI):
	frappe = _frappe()
	try:
		return json.loads(frappe.db.get_global(khoa) or "{}")
	except ValueError:
		return {}


def _ghi_trang_thai(khoa=KHOA_TRANG_THAI, **k):
	d = trang_thai(khoa)
	d.update(k)
	from vagabond import ghi_moc

	ghi_moc.ghi(khoa, json.dumps(d, default=str))
	return d


def nang_mac_dinh_v651(nguoi_gui, lich):
	"""THUẦN (Codex #554). Site đã gieo Cài đặt bằng mặc định cũ thì đổi mặc định
	trong mã không có tác dụng (cau_hinh đọc bảng đã lưu). Trả các ô cần nâng
	[(doctype, tên dòng, ô, giá trị)], CHỈ ở dòng còn đúng giá trị mặc định cũ:
	  - Lịch thư GrabFood hằng ngày hạn 12 thành 18;
	  - Người gửi có đúng một tên miền shinhan.com.vn thêm bccardvn.com.
	Dòng quản trị đã tự sửa thì để nguyên."""
	ra = []
	for r in lich or []:
		if ((r.get("nguon") or "").strip() == "GrabFood" and r.get("tan_suat") == "Hằng ngày"
				and int(r.get("han_gio") or 0) == 12):
			ra.append(("Vagabond Doi Soat Lich Thu", r["name"], "han_gio", 18))
	for r in nguoi_gui or []:
		if tach_mien(r.get("ten_mien")) == ["shinhan.com.vn"]:
			ra.append(("Vagabond Doi Soat Nguoi Gui", r["name"], "ten_mien", "shinhan.com.vn, bccardvn.com"))
	return ra


def bo_payoo_v678(lich):
	"""THUẦN (v678). Dòng Lịch thư dự kiến của Payoo cần bỏ: [tên dòng]. Anh Việt
	20/11/2026: tiệm không dùng Payoo nữa, không báo "thư Payoo chưa về" nữa."""
	return [r["name"] for r in lich or [] if (r.get("nguon") or "").strip().lower() == "payoo"]


def _nang_mac_dinh():
	"""after_migrate, MỘT lần cho mỗi bản (cờ vgb_ds_thu_v651, vgb_ds_thu_v678):
	nâng dòng Cài đặt còn mặc định cũ. Quản trị đặt lại giá trị cũ sau đó thì không đè."""
	frappe = _frappe()
	if not frappe.db.get_global("vgb_ds_thu_v678"):
		li = frappe.get_all("Vagabond Doi Soat Lich Thu", filters={"parent": CAI_DAT, "parentfield": "ds_lich_thu"},
			fields=["name", "nguon"])
		for ten in bo_payoo_v678(li):
			frappe.db.delete("Vagabond Doi Soat Lich Thu", {"name": ten})
		frappe.db.set_global("vgb_ds_thu_v678", "1")
		frappe.clear_document_cache(CAI_DAT, CAI_DAT)
	if frappe.db.get_global("vgb_ds_thu_v651"):
		return
	ng = frappe.get_all("Vagabond Doi Soat Nguoi Gui", filters={"parent": CAI_DAT, "parentfield": "ds_nguoi_gui"},
		fields=["name", "ten_mien"])
	li = frappe.get_all("Vagabond Doi Soat Lich Thu", filters={"parent": CAI_DAT, "parentfield": "ds_lich_thu"},
		fields=["name", "nguon", "tan_suat", "han_gio"])
	for dt, ten, o, v in nang_mac_dinh_v651(ng, li):
		frappe.db.set_value(dt, ten, o, v, update_modified=False)
	frappe.db.set_global("vgb_ds_thu_v651", "1")
	frappe.clear_document_cache(CAI_DAT, CAI_DAT)


def gieo_mac_dinh():
	"""after_migrate: gieo bảng Người gửi tin cậy và Lịch thư MỘT lần khi còn
	trống (ghi thẳng dòng con, không lưu cả trang Cài đặt để không chạy kiểm tra
	của các ô khác). Anh đã xoá hết dòng thì không gieo lại."""
	frappe = _frappe()
	gieo_noi_bo()
	try:
		# v642: Cài đặt lõi là doctype Single, KHÔNG có bảng riêng: db.has_column
		# trên nó ném TableMissingError trên ERPNext thật (site 06/11 không gieo
		# được dòng nào). Chỉ hỏi meta và bảng của hai doctype con.
		if not frappe.get_meta(CAI_DAT).has_field("ds_nguoi_gui"):
			return
		if not (frappe.db.table_exists("Vagabond Doi Soat Nguoi Gui") and frappe.db.table_exists("Vagabond Doi Soat Lich Thu")):
			return
		if frappe.db.get_global("vgb_ds_thu_gieo"):
			_nang_mac_dinh()
			return
		for fn, dt, dong in (
			("ds_nguoi_gui", "Vagabond Doi Soat Nguoi Gui",
				[dict(ten=t, ten_mien=m, bat_buoc_chu_ky=b) for t, m, b in NGUOI_GUI_MAC_DINH]),
			("ds_lich_thu", "Vagabond Doi Soat Lich Thu",
				[dict(nguon=v, tan_suat=t, han_gio=g, han_ngay=n, ngay_lam_viec=l) for v, t, g, n, l in LICH_MAC_DINH])):
			if frappe.db.count(dt, {"parent": CAI_DAT, "parentfield": fn}):
				continue
			for i, r in enumerate(dong, 1):
				frappe.get_doc(dict(doctype=dt, parent=CAI_DAT, parenttype=CAI_DAT, parentfield=fn, idx=i, **r)).db_insert()
		frappe.db.set_global("vgb_ds_thu_gieo", "1")
		# Gieo bằng mặc định mới rồi: không cần nâng (Codex #554).
		frappe.db.set_global("vgb_ds_thu_v651", "1")
		frappe.db.set_global("vgb_ds_thu_v678", "1")
		frappe.clear_document_cache(CAI_DAT, CAI_DAT)
	except Exception:
		frappe.log_error(title="Đối soát hộp thư: gieo cài đặt mặc định")


def gieo_noi_bo():
	"""v643: gieo ô Hộp thư nội bộ được chuyển tiếp MỘT lần khi ô còn trống. Anh
	xoá trắng sau đó thì không gieo lại (để trống là không nhận thư chuyển tiếp)."""
	frappe = _frappe()
	try:
		if not frappe.get_meta(CAI_DAT).has_field("ds_thu_noi_bo") or frappe.db.get_global("vgb_ds_noi_bo_gieo"):
			return
		if not (frappe.db.get_single_value(CAI_DAT, "ds_thu_noi_bo") or "").strip():
			frappe.db.set_single_value(CAI_DAT, "ds_thu_noi_bo", "\n".join(NOI_BO_MAC_DINH))
		frappe.db.set_global("vgb_ds_noi_bo_gieo", "1")
		frappe.clear_document_cache(CAI_DAT, CAI_DAT)
	except Exception:
		frappe.log_error(title="Đối soát hộp thư: gieo hộp thư nội bộ")


# ------------------------------------------------------------ đọc hộp thư

def _mat_khau():
	frappe = _frappe()
	try:
		return frappe.get_doc(CAI_DAT).get_password("ds_thu_mat_khau", raise_exception=False) or ""
	except Exception:
		return ""


def _ket_noi(ch):
	import imaplib

	frappe = _frappe()
	hop = frappe.get_all("Email Account", fields=["email_id", "email_server", "incoming_port"], limit_page_length=50)
	may, cong = chon_may_chu(ch["dia_chi"], ch["may_chu"], ch["cong"], hop)
	if not may:
		raise RuntimeError("Chưa khai máy chủ thư (IMAP) cho hộp thư đối soát.")
	mk = ch["mat_khau"] if ch.get("gmail") else _mat_khau()
	if not ch["dia_chi"] or not mk:
		raise RuntimeError("Chưa khai địa chỉ hoặc mật khẩu hộp thư đối soát.")
	m = imaplib.IMAP4_SSL(may, cong, timeout=30)
	m.login(ch["dia_chi"], mk)
	# Codex #544 vòng 3: máy chủ thật đã dùng (kể cả khi lấy từ hộp erp@) làm
	# danh tính của mốc đọc.
	m.vgb_may, m.vgb_cong = may, cong
	return m


def _uid_moi(m, ch, cuoi):
	"""UID các thư mới hơn mốc. doisoat@ đọc mọi thư; Gmail chỉ tìm thư đối tác."""
	if not ch.get("gmail"):
		cau = [("UID %s:*" % (cuoi + 1),)]
	else:
		frappe = _frappe()
		cau = cau_tim_gmail(cuoi, frappe.utils.getdate(frappe.utils.add_days(frappe.utils.nowdate(), -GMAIL_SO_NGAY)),
			ch["nguoi_gui"])
	ra = set()
	for c in cau:
		kq, du = m.uid("search", None, *c)
		if kq != "OK":
			if ch.get("gmail"):
				# Một câu tìm hỏng mà đi tiếp thì mốc vượt qua thư của đối tác đó.
				raise RuntimeError("Gmail không trả kết quả tìm thư (%s)." % kq)
			continue
		ra.update(int(x) for x in ((du or [b""])[0] or b"").split() if int(x) > cuoi)
	return sorted(ra)


LAY_CA_THU = "(BODY.PEEK[])"
LAY_FROM = "(BODY.PEEK[HEADER.FIELDS (FROM)])"


def _phan_fetch(kq, du):
	"""THUẦN. Phần nội dung trong trả lời FETCH; không có thì báo lỗi, không bỏ qua
	im lặng (trước đây thư không lấy được nội dung bị vượt qua)."""
	b = next((x[1] for x in (du or []) if isinstance(x, tuple) and len(x) > 1), None)
	if not b:
		raise RuntimeError("Máy chủ thư không trả nội dung thư (%s)." % kq)
	return b


def la_thu_doi_tac(dau_thu, nguoi_gui):
	"""THUẦN. Tiêu đề From (bytes) có đúng một địa chỉ thuộc tên miền đối tác không.
	Câu tìm FROM của IMAP khớp cả tên hiển thị nên phải xem địa chỉ thật."""
	return bool(dong_cua(doc_thu(dau_thu)["mien"], nguoi_gui))


def _chon_thu_muc(m, thu_muc):
	kq, du = m.select('"%s"' % thu_muc.replace('"', ""), readonly=True)
	if kq != "OK":
		raise RuntimeError("select %s: %s" % (thu_muc, du))
	kq, du = m.response("UIDVALIDITY")
	try:
		return int((du or [b"0"])[0])
	except (TypeError, ValueError):
		return 0


def doc_dinh_ky():
	"""Lịch mỗi 15 phút. Hộp thư chưa bật thì không làm gì."""
	frappe = _frappe()
	ch = cau_hinh()
	if not ch["bat"]:
		return
	frappe.set_user("Administrator")
	doc_tat_ca(ch)


def doc_tat_ca(ch):
	"""doisoat@ trước, Gmail gốc sau. Một hộp lỗi không chặn hộp kia."""
	ra = doc_hop_thu(ch)
	g = _ch_gmail(ch)
	if not g:
		return ra
	rg = doc_hop_thu(g)
	loi = [x for x in (ra.get("loi"), ("Gmail của tiệm: %s" % rg["loi"]) if rg.get("loi") else "") if x]
	kq = dict(so_thu=(ra.get("so_thu") or 0) + (rg.get("so_thu") or 0))
	if loi:
		kq["loi"] = " ".join(loi)
	if ra.get("dang_chay") or rg.get("dang_chay"):
		kq["dang_chay"] = 1
	return kq


def doc_hop_thu(ch=None):
	"""Đọc thư mới (UID lớn hơn lần trước). Một lượt tối đa TOI_DA_MOI_LUOT thư,
	khoá có tên để nút "Đọc hộp thư ngay" và lịch không chạy chồng."""
	frappe = _frappe()
	ch = ch or cau_hinh()
	kh = {"khoa": KHOA_GMAIL} if ch.get("gmail") else {}
	r = frappe.db.sql("select get_lock('vgb_ds_hop_thu', 0)")
	if not r or r[0][0] != 1:
		return dict(so_thu=0, dang_chay=1)
	so = 0
	loi_thu = ""
	try:
		tt = trang_thai(**kh)
		try:
			m = _ket_noi(ch)
			try:
				if ch.get("gmail"):
					ch = dict(ch, thu_muc=thu_muc_tat_ca(m.list()[1]))
				uv = _chon_thu_muc(m, ch["thu_muc"])
				danh = danh_hop(getattr(m, "vgb_may", ""), getattr(m, "vgb_cong", 0), ch.get("dia_chi"), ch["thu_muc"])
				moc = moc_doc(tt, uv, danh)
				cuoi, loi_uid, dns_tu = moc["uid"], moc["loi_uid"], moc["dns_tu"]
				if moc["doi"]:
					# Codex #544 vòng 2, 3: ghi mốc của thư mục mới NGAY, để lượt sau
					# không lấy UID của thư mục cũ áp cho thư mục mới.
					_ghi_trang_thai(**kh, uidvalidity=uv, hop=danh, uid=0, loi_uid={}, dns_tu={})
					frappe.db.commit()
				elif tt.get("hop") != danh:
					_ghi_trang_thai(**kh, hop=danh)
					frappe.db.commit()
				uids = _uid_moi(m, ch, cuoi)
				for uid in uids[:TOI_DA_MOI_LUOT]:
					# Lỗi kết nối khi lấy thư đi ra nhánh lỗi cả lượt (không vượt mốc).
					# Gmail gốc: xem người gửi TRƯỚC; không phải đối tác thì không tải thân,
					# không cất gì. Hỏng ở bước này thì tho còn None, sổ lỗi không có nội dung thư.
					tho = None
					kq, du = m.uid("fetch", str(uid), LAY_FROM if ch.get("gmail") else LAY_CA_THU)
					lay, loi_tu = True, None
					if ch.get("gmail"):
						try:
							lay = la_thu_doi_tac(_phan_fetch(kq, du), ch["nguoi_gui"])
						except Exception as e:
							loi_tu = e
						if lay and not loi_tu:
							# Ngoài try xử lý từng thư: mất mạng lúc tải thân cũng không vượt mốc (Codex #1485).
							kq, du = m.uid("fetch", str(uid), LAY_CA_THU)
					try:
						if loi_tu:
							raise loi_tu
						if lay:
							tho = _phan_fetch(kq, du)
							_xu_ly(tho, uid, ch)
						frappe.db.commit()
					except Exception as e:
						frappe.db.rollback()
						frappe.log_error(title="Đối soát hộp thư: xử lý thư UID %s" % uid)
						from vagabond.doi_soat_dkim import LoiDnsTam

						bay = str(frappe.utils.now_datetime())[:19]
						lan = int(loi_uid.get(str(uid)) or 0) + 1
						dns = isinstance(e, LoiDnsTam)
						if dns:
							dns_tu.setdefault(str(uid), bay)
						if xu_ly_loi(lan, dns_tu.get(str(uid)) if dns else None, bay) == "thu_lai":
							# Codex #544 F1: KHÔNG vượt mốc; dừng lượt, lượt sau đọc lại thư này.
							loi_uid[str(uid)] = lan
							loi_thu = ("Thư UID %s chưa kiểm được chữ ký vì tra khoá lỗi tạm (%s), sẽ thử lại." if dns else
								"Thư UID %s xử lý lỗi lần %s (%s), sẽ thử lại.") % ((uid, str(e)[:120]) if dns else (uid, lan, str(e)[:120]))
							_ghi_trang_thai(**kh, uidvalidity=uv, uid=cuoi, loi_uid=loi_uid, dns_tu=dns_tu, loi=loi_thu)
							frappe.db.commit()
							break
						_ghi_thu_loi(tho or ("X-Vagabond: thu UID %s UIDVALIDITY %s khong lay duoc noi dung\r\n\r\n" % (
							uid, uv)).encode(), uid, ch, str(e)[:500], dns=dns)
					so += 1
					cuoi = uid
					loi_uid.pop(str(uid), None)
					dns_tu.pop(str(uid), None)
					_ghi_trang_thai(**kh, uidvalidity=uv, uid=uid, loi_uid=loi_uid, dns_tu=dns_tu)
					frappe.db.commit()
			finally:
				try:
					m.logout()
				except Exception:
					pass
		except Exception as e:
			frappe.db.rollback()
			_loi_hop_thu(tt, e, **({"ch": ch} if kh else {}))
			return dict(so_thu=so, loi=str(e) if isinstance(e, RuntimeError) else ly_do_imap(e))
		bay = str(frappe.utils.now_datetime())[:19]
		con_loi = trang_thai(**kh).get("loi") if loi_thu else ""
		_ghi_trang_thai(**kh, doc_luc=bay, loi=con_loi or "", so_loi=0, loi_tu="", ngay_bat=tt.get("ngay_bat") or bay[:10])
		frappe.db.commit()
		return dict(so_thu=so)
	finally:
		frappe.db.sql("select release_lock('vgb_ds_hop_thu')")


def _loi_hop_thu(tt, e, ch=None):
	kh = {"khoa": KHOA_GMAIL} if ch else {}
	frappe = _frappe()
	ly = str(e) if isinstance(e, RuntimeError) else ly_do_imap(e)
	so = int(tt.get("so_loi") or 0) + 1
	tu = tt.get("loi_tu") or str(frappe.utils.now_datetime())[:19]
	_ghi_trang_thai(**kh, loi=ly, so_loi=so, loi_tu=tu, loi_luc=str(frappe.utils.now_datetime())[:19])
	if so == SO_LOI_BAO:
		from vagabond import kenh_zalo

		t, d = tin_hop_thu_loi(tu, ly, *(["Gmail %s" % ch["dia_chi"]] if ch else []))
		kenh_zalo.bao_hoac_ghi_loi("canh_bao", "he_thong", t, d, link=_link(), khoa="ds_%s_loi:%s" % ("gmail" if ch else "hop_thu", tu),
			ma_tin="ht_ds_hop_thu_loi")
	frappe.db.commit()


def _link(duong=DUONG_APP):
	from vagabond import lien_ket_app

	return lien_ket_app.link(duong)


def _luu_tep(ten, byte, thu):
	frappe = _frappe()
	f = frappe.get_doc({"doctype": "File", "file_name": ten, "content": byte, "is_private": 1,
		"attached_to_doctype": DT_THU, "attached_to_name": thu})
	f.flags.ignore_permissions = True
	f.insert(ignore_permissions=True)
	return f.file_url


def _luu_tep_an_toan(ten, byte, thu):
	"""Cất tệp; lỗi cất (đuôi tệp bị Cài đặt hệ thống chặn, PDF hỏng) không làm
	mất cả thư: ghi Error Log, trả None, số liệu vẫn đọc từ byte trong bộ nhớ."""
	frappe = _frappe()
	frappe.db.savepoint("ds_luu_tep")
	try:
		return _luu_tep(ten, byte, thu)
	except Exception:
		frappe.db.rollback(save_point="ds_luu_tep")
		frappe.log_error(title="Đối soát hộp thư: chưa cất được tệp %s của thư %s" % (ten, thu))
		return None


def _ly_do_loi(ly, dns=False):
	if dns:
		return "Chưa kiểm được chữ ký số vì tra khoá lỗi suốt %s giờ: %s. Bấm Đọc lại thư khi mạng ổn." % (GIO_THU_LAI_DNS, ly)
	return "Máy xử lý lỗi %s lần: %s. Bấm Đọc lại thư sau khi kỹ thuật sửa." % (SO_THU_LAI, ly)


def _ghi_thu_loi(tho, uid, ch, ly, dns=False):
	"""Codex #544 F1: thư lỗi SO_THU_LAI lần: ghi sổ thư "Lỗi xử lý" kèm bản gốc
	để kỹ thuật đọc lại, rồi mới cho lượt đọc đi tiếp. Ghi hỏng nữa thì chỉ để
	Error Log (không chặn mãi các thư sau)."""
	frappe = _frappe()
	try:
		sha = hashlib.sha256(tho).hexdigest()
		cu = frappe.db.get_value(DT_THU, {"sha256": sha}, "name")
		if cu:
			frappe.db.set_value(DT_THU, cu, {"ket_qua": KQ_LOI, "ly_do": _ly_do_loi(ly, dns)[:1000], "xong": 0},
				update_modified=False)
		else:
			try:
				t = doc_thu(tho)
			except Exception:
				t = dict(nguoi_gui="", mien="", tieu_de="", message_id="")
			from vagabond import doi_soat_vendor as dsv

			thu = frappe.get_doc(dict(doctype=DT_THU, sha256=sha, uid=str(uid), message_id=t.get("message_id") or "",
				nhan_luc=frappe.utils.now_datetime(), nguoi_gui=t.get("nguoi_gui") or "", ten_mien=(t.get("mien") or "")[:140],
				tieu_de=t.get("tieu_de") or "", ket_qua=KQ_LOI, ly_do=_ly_do_loi(ly, dns)[:1000],
				company=dsv._cong_ty()))
			thu.insert(ignore_permissions=True)
			if len(tho) <= TOI_DA_BYTE_THU:
				thu.db_set("tep_goc", _luu_tep_an_toan("thu-%s.eml" % thu.name, tho, thu.name))
		frappe.db.commit()
	except Exception:
		frappe.db.rollback()
		frappe.log_error(title="Đối soát hộp thư: chưa ghi được sổ thư lỗi UID %s" % uid)


def _quyet(tho, t, ch):
	"""(quyết định, chữ ký) cho một thư: đối tác (theo tên miền) trước, rồi hộp
	nội bộ được chuyển tiếp (theo đúng địa chỉ), còn lại là chặn.

	v643: hạn x= của chữ ký so với giờ máy chủ tiệm nhận thư, không phải giờ
	bấm Kiểm lại thư (doi_soat_dkim.luc_nhan)."""
	import time as _time

	from vagabond import doi_soat_dkim

	bay = doi_soat_dkim.luc_nhan(tho)
	bay = min(bay, int(_time.time())) if bay else None
	dong = dong_cua(t["mien"], ch["nguoi_gui"])
	noi_bo = (t.get("dia_chi") or "").lower() in (ch.get("noi_bo") or [])
	chu_ky = doi_soat_dkim.kiem_thu(tho, doi_soat_dkim.lay_khoa_dns, bay) if (dong or noi_bo) and t["so_from"] == 1 else []
	if dong or not noi_bo:
		arc = None
		if t["so_from"] == 1 and can_kiem_arc(t["mien"], chu_ky, ch["nguoi_gui"]):
			arc = doi_soat_dkim.kiem_arc(tho, doi_soat_dkim.lay_khoa_dns)
			# Ghi kèm vào sổ chữ ký để tra lại; tra khoá lỗi tạm thì chưa kết luận
			# (phai_doc_lai_dns đọc cờ tam). d=google.com không thuộc tên miền đối
			# tác nên dòng này không tự làm thư "có chữ ký của đối tác".
			chu_ky = list(chu_ky) + [dict(d=doi_soat_dkim.ARC_TIN, s="arc", dat=bool(arc.get("dat")),
				ly_do=arc.get("ly_do") or ("ARC: SPF đạt cho %s." % arc.get("spf_mien")), tam=bool(arc.get("tam")))]
		return quyet_dinh(t["mien"], t["so_from"], chu_ky, ch["nguoi_gui"], arc), chu_ky
	td = [(a.decode("latin-1"), b.decode("latin-1")) for a, b, _k in doi_soat_dkim.tach_thu(tho)[0]]
	return quyet_noi_bo(t["dia_chi"].lower(), t["so_from"], chu_ky, qua_may_chu_dang_nhap(td, t["dia_chi"])), chu_ky


def _da_co_ban_kia(t):
	"""v1413: cùng một thư vào cả Gmail lẫn doisoat@ thì nhận một lần. Chỉ coi là đã
	có khi bản kia ĐÃ được xác thực và xử lý xong: thư giả mạo mượn mã thư không
	làm mất thư thật."""
	if not (t.get("message_id") and t.get("gui_luc") and t.get("mien")):
		return False
	return bool(_frappe().db.get_value(DT_THU, {"message_id": t["message_id"], "gui_luc": t["gui_luc"],
		"ten_mien": t["mien"][:140], "ket_qua": ["in", [KQ_XAC_THUC, KQ_KHONG_TEP]], "xong": 1}, "name"))


def _xu_ly(tho, uid, ch, kiem_lai=False, giu_xac_thuc=False):
	"""Một thư: ghi sổ thư, lưu bản gốc, kiểm chữ ký, nhận tệp hợp lệ.

	Codex #544 F1: lượt nhận tệp commit giữa chừng (khoá đối chiếu), nên thư lỗi
	giữa chừng có thể đã có dòng sổ thư. Lượt thử lại dùng tiếp dòng đó (chưa
	"xong") thay vì coi là đã xử lý; mọi bước nhận tệp chống trùng theo mã băm."""
	frappe = _frappe()
	from vagabond import doi_soat_dkim
	from vagabond import doi_soat_vendor as dsv

	sha = hashlib.sha256(tho).hexdigest()
	cu = frappe.db.get_value(DT_THU, {"sha256": sha}, ["name", "xong", "tep_goc"], as_dict=True)
	if cu and cu.xong and not kiem_lai:
		return None
	t = doc_thu(tho)
	if ch.get("gmail") and not dong_cua(t["mien"], ch["nguoi_gui"]):
		# Câu tìm FROM của IMAP khớp cả tên hiển thị; không phải đối tác thì không lưu gì.
		return None
	if not kiem_lai and not cu and _da_co_ban_kia(t):
		return None
	if ch.get("gmail") and not (t["tep"] or tep_tu_than(t)):
		# Gmail còn thư quảng cáo, thông báo của chính đối tác: không có tệp hay bảng
		# sao kê thì không cất gì. doisoat@ giữ nguyên luật cũ.
		return None
	qd, chu_ky = _quyet(tho, t, ch)
	if qd.get("noi_bo") and qd["ket_qua"] == KQ_XAC_THUC:
		t = doc_thu(tho, vao_long=True)
	if phai_doc_lai_dns(qd["ket_qua"], chu_ky):
		# Codex #544 vòng 2: chưa kết luận khi tra khoá lỗi tạm; không ghi sổ
		# thư, không đánh dấu xong, để lượt sau (hoặc nút Đọc lại thư) kiểm lại.
		raise doi_soat_dkim.LoiDnsTam("; ".join(c["ly_do"] for c in chu_ky if c.get("tam"))[:300])
	if giu_xac_thuc and qd["ket_qua"] != KQ_XAC_THUC:
		# Đọc lại thư ĐÃ xác thực (để đọc lại tệp sau khi sửa mẫu): đối tác có thể
		# đã đổi khoá DKIM từ đó, kiểm lại không đạt. Không hạ thư thật thành
		# "Bị chặn" và không báo thư giả; dừng trước mọi lần ghi, giữ kết quả cũ.
		frappe.throw("Chữ ký số của thư này nay không kiểm lại được (%s). Máy giữ nguyên kết quả cũ và không đọc lại "
			"tệp; tải tay tệp gốc (chờ Giám đốc duyệt) nếu cần đọc lại." % (qd["ly_do"] or "đối tác có thể đã đổi khoá")[:300],
			title="Không đọc lại được thư")
	cong_ty = dsv._cong_ty()
	truong = dict(sha256=sha, uid=str(uid), message_id=t["message_id"],
		gui_luc=t["gui_luc"] or None, nguoi_gui=t["nguoi_gui"],
		ten_mien=t["mien"][:140], tieu_de=t["tieu_de"], doi_tac=qd["nguon"], ket_qua=qd["ket_qua"],
		ly_do=qd["ly_do"][:1000], chu_ky=json.dumps(chu_ky, ensure_ascii=False)[:2000], ky_boi=qd["ky_boi"],
		so_tep=len(t["tep"]), company=cong_ty)
	if cu:
		thu = frappe.get_doc(DT_THU, cu.name)
		thu.db_set(truong)
	else:
		thu = frappe.get_doc(dict(doctype=DT_THU, nhan_luc=frappe.utils.now_datetime(), **truong))
		thu.insert(ignore_permissions=True)
	if len(tho) <= TOI_DA_BYTE_THU and not (cu and cu.tep_goc):
		thu.db_set("tep_goc", _luu_tep_an_toan("thu-%s.eml" % thu.name, tho, thu.name))
	if qd["ket_qua"] == KQ_CHAN:
		# Gmail đã tự lọc thư giả vào Spam; thư bị chặn ở đây vẫn vào sổ, không nhắn nhóm.
		if qd["bao_zalo"] and not ch.get("gmail"):
			from vagabond import kenh_zalo

			ten_nguon = ("hộp thư nội bộ %s" % t["dia_chi"]) if qd.get("noi_bo") else qd["nguon"]
			tieu, d = tin_gia_danh(ten_nguon, t["dia_chi"] or t["nguoi_gui"], t["gui_luc"] or thu.nhan_luc, qd["ly_do"])
			kenh_zalo.bao_hoac_ghi_loi("canh_bao", "cong_no", tieu, d, link=_link(), khoa="ds_gia_danh:%s" % thu.name,
				ma_tin="kt_ds_thu_gia_danh")
			thu.db_set("bao_zalo", frappe.utils.now_datetime())
		thu.db_set("xong", 1)
		return thu.name
	dv = DV_THU if qd["ket_qua"] == KQ_XAC_THUC else DV_CHO
	them = dict(thu=thu.name, duong_vao=dv)
	if not t["tep"]:
		t["tep"] = tep_tu_than(t)
		if t["tep"]:
			thu.db_set("so_tep", len(t["tep"]))
	ket, sot = [], []
	for ten, byte in t["tep"]:
		url = _luu_tep_an_toan(ten, byte, thu.name)
		bo_qua = []
		ket.extend(dsv._nhan_byte(ten, byte, KENH, file_url=url, chi_mau_quen=True, bo_qua=bo_qua, cong_ty=cong_ty,
			them=them))
		if bo_qua:
			sot.append((ten, byte, url, set(bo_qua)))
	# Giống lối email cũ (Codex #450): thư đã chắc là thư báo cáo thì tệp con
	# chưa có mẫu hay đọc lỗi vẫn hiện ở Cần xử lý; thư quảng cáo thì bỏ qua.
	# v643: thư nội bộ không có tệp đọc được thì không dựng nguồn "thư không tệp"
	# (thư nội bộ không phải thư báo cáo của một đối tác cụ thể).
	la_bao_cao = bool(ket) or (not qd.get("noi_bo") and dsv.thu_co_bao_cao(t["tieu_de"], t["than"]))
	if sot and la_bao_cao:
		for ten, byte, url, ten_bo in sot:
			ket.extend(r for r in dsv._nhan_byte(ten, byte, KENH, file_url=url, doc_lai=False, cong_ty=cong_ty, them=them)
				if r.get("ten_tep") in ten_bo)
	if not ket and la_bao_cao:
		ket.extend(_ghi_thu_khong_tep(thu, t, cong_ty, them))
	ten_nguon = [r["name"] for r in ket if r.get("name")]
	if not ten_nguon:
		thu.db_set({"ket_qua": KQ_KHONG_TEP if qd["ket_qua"] == KQ_XAC_THUC else qd["ket_qua"],
			"ly_do": (qd["ly_do"] + " Thư không có tệp báo cáo đọc được.")[:1000]})
	thu.db_set({"nguon": "\n".join(ten_nguon)[:1000], "xong": 1})
	return thu.name


def _ghi_thu_khong_tep(thu, t, cong_ty, them):
	from vagabond import doi_soat_doc as tep_doc
	from vagabond import doi_soat_khop as khop
	from vagabond import doi_soat_mau as mau_bc
	from vagabond import doi_soat_vendor as dsv

	frappe = _frappe()
	with dsv.khoa_doi_chieu():
		sha = tep_doc.bam(("than-thu:" + thu.sha256).encode("utf-8"))
		if frappe.db.exists(DT_NGUON, {"sha256": sha}):
			return []
		kq = mau_bc.ket_qua("", "", dsv.vendor_theo_thu(t["dia_chi"]) or thu.doi_tac, "")
		kq["loi"].append("Thư báo cáo của đối tác không có tệp đọc được (báo cáo nằm trong thân thư hoặc tệp chưa có mẫu). "
			"Cần viết mẫu đọc mới.")
		tt = dict(ten=(t["tieu_de"] or "Thư đối tác không có tệp")[:140], sha256=sha, loai="")
		return [dsv._ghi_nguon(cong_ty, tt, kq, khop.xem_truoc(kq, cong_ty), KENH, None, None, them=them)]


# ------------------------------------------------------------ sau khi ghi, sau khi đối chiếu

def ky_hien(n):
	a, b = str(n.get("tu_ngay") or "")[:10], str(n.get("den_ngay") or "")[:10]
	if a and b and a != b:
		return "%s-%s" % (_dm(a), _dm(b))
	return ("ngày " + _dm(a or b)) if (a or b) else "chưa rõ kỳ"


def _vendor_kem_diem(vendor, tai_khoan):
	"""Tên đối tác kèm tên điểm bán cho tin Zalo. Đọc tên điểm hỏng thì giữ mã."""
	ma = ma_diem_nguon(tai_khoan)
	if not ma:
		return vendor
	try:
		from vagabond import diem_ban

		ten = diem_ban.ten_diem().get(ma) or ma
	except Exception:
		ten = ma
	return ten_vendor_diem(vendor, ten)


def sau_khi_ghi(name, moi=True):
	"""Gọi từ doi_soat_vendor._ghi_nguon. Không bao giờ làm hỏng lượt nhận."""
	frappe = _frappe()
	try:
		n = frappe.db.get_value(DT_NGUON, name, ["name", "vendor", "tu_ngay", "den_ngay", "so_dong", "thuc_nhan",
			"trang_thai", "ly_do", "kenh_nhan", "duong_vao", "ly_do_tai_tay", "owner", "tai_khoan"], as_dict=True)
		if not n or not moi:
			return
		n.vendor = _vendor_kem_diem(n.vendor, n.tai_khoan)
		from vagabond import kenh_zalo

		if n.duong_vao == DV_CHO:
			ten = frappe.utils.get_fullname(n.owner) if n.kenh_nhan != KENH else ""
			t, d = tin_tai_tay(ten, n.vendor, ky_hien(n), n.so_dong, n.thuc_nhan, n.ly_do_tai_tay or (
				"thư không có chữ ký số" if n.kenh_nhan == KENH else ""), tu_thu=n.kenh_nhan == KENH)
			kenh_zalo.bao_hoac_ghi_loi("viec", "cong_no", t, d, link=_link(), khoa="ds_tai_tay:%s" % name,
				ma_tin="bgd_ds_tai_tay")
		if n.kenh_nhan == KENH and n.trang_thai in ("Lỗi tệp", "Cần xử lý"):
			t, d = tin_tep_loi(n.vendor, ky_hien(n), n.ly_do)
			kenh_zalo.bao_hoac_ghi_loi("canh_bao", "he_thong", t, d, link=_link(), khoa="ds_tep_loi:%s" % name,
				ma_tin="ht_ds_tep_loi")
	except Exception:
		frappe.log_error(title="Đối soát hộp thư: báo sau khi nhận %s" % name)


def sau_doi_chieu(name, tien_cu):
	"""Gọi từ doi_soat_vendor._doi_chieu. Ghi phí vượt biểu, số dư thẻ. v1383: lệch tiền
	không báo ngay nữa (tiền, bill, voucher còn có thể khớp ở lượt sau), để tin 08:30."""
	frappe = _frappe()
	try:
		n = frappe.db.get_value(DT_NGUON, name, ["name", "vendor", "mau", "nhom", "tu_ngay", "den_ngay", "thuc_nhan",
			"trang_thai_tien", "du_lieu", "company", "tai_khoan"], as_dict=True)
		if not n:
			return
		d = json.loads(n.du_lieu or "{}")
		ch = cau_hinh()
		from vagabond import kenh_zalo

		cap = {}
		if n.nhom == "Thẻ tín dụng":
			k = d.get("ky_the") or {}
			cap["kiem_so_du"] = "Khớp" if k.get("du") is True else ("Lệch" if k.get("du") is False else "Gõ tay")
		phi_the = (d.get("them") or {}).get("phi_the")
		if phi_the is not None:
			tong, ct = phi_vuot(phi_the, ch["bieu"], ch["nguong_phi"])
			cu = float(frappe.db.get_value(DT_NGUON, name, "phi_vuot") or 0)
			cap["phi_vuot"] = tong
			if tong and int(tong) != int(cu):
				thang = _phi_vuot_thang(n, tong - cu)
				t, dd = tin_phi_cao(n.vendor, ky_hien(n), ct, thang)
				kenh_zalo.bao_hoac_ghi_loi("canh_bao", "cong_no", t, dd, link=_link(), khoa="ds_phi:%s:%s" % (name, int(tong)),
					ma_tin="kt_ds_phi_cao")
		if cap:
			frappe.db.set_value(DT_NGUON, name, cap, update_modified=False)
	except Exception:
		frappe.log_error(title="Đối soát hộp thư: sau đối chiếu %s" % name)


def _phi_vuot_thang(n, them):
	frappe = _frappe()
	dau = str(n.den_ngay or frappe.utils.nowdate())[:8] + "01"
	r = frappe.db.sql("""select coalesce(sum(phi_vuot),0) from `tab%s` where vendor=%%s and company=%%s
		and den_ngay>=%%s and name!=%%s""" % DT_NGUON, (n.vendor, n.company, dau, n.name))
	return float(r[0][0] or 0) + float(them or 0) + float(frappe.db.get_value(DT_NGUON, n.name, "phi_vuot") or 0)


# ------------------------------------------------------------ duyệt, xác nhận

def _vai():
	return set(_frappe().get_roles())


def la_giam_doc():
	from vagabond.viec_can_lam import la_giam_doc as lg

	return lg(_vai())


TRUONG_DAU_NGUON = ("trang_thai", "duong_vao", "thuc_nhan", "so_dong", "trang_thai_tien", "giao_dich_ngan_hang",
	"kiem_so_du", "phi_vuot")
TRUONG_DAU_DONG = ("name", "trang_thai_khop", "sales_invoice", "purchase_invoice", "van_don", "thuc_nhan", "phi")


def dau_doi_chieu(n, dong):
	"""THUẦN. Codex #544 vòng 4: dấu của kết quả đối chiếu mà kế toán xác nhận:
	trạng thái, tiền, tiền về của nguồn và từng dòng nối với chứng từ nào. Đối
	chiếu lại ra kết quả khác (hoá đơn huỷ rồi nối hoá đơn thay, đổi giao dịch
	tiền về) thì dấu khác, xác nhận cũ hết hiệu lực."""
	lay = n.get if hasattr(n, "get") else (lambda k: getattr(n, k, None))

	def chuan(v):
		if isinstance(v, (int, float)):
			return int(round(float(v)))
		return "" if v is None else str(v)
	nguon = [chuan(lay(k)) for k in TRUONG_DAU_NGUON]
	ds = sorted([chuan((d.get if hasattr(d, "get") else (lambda k, d=d: getattr(d, k, None)))(k)) for k in TRUONG_DAU_DONG]
		for d in (dong or []))
	return hashlib.sha256(json.dumps([nguon, ds], ensure_ascii=False).encode("utf-8")).hexdigest()


def _dau_hien(name):
	frappe = _frappe()
	from vagabond import doi_soat_vendor as dsv

	n = frappe.db.get_value(DT_NGUON, name, list(TRUONG_DAU_NGUON), as_dict=True) or {}
	dong = frappe.get_all(dsv.DT_DONG, filters={"nguon": name}, fields=list(TRUONG_DAU_DONG), limit_page_length=0)
	return dau_doi_chieu(n, dong)


def kiem_xac_nhan(name):
	"""Codex #544 vòng 4: sau mỗi lần đối chiếu hay nối tay, xác nhận của kế toán
	chỉ còn hiệu lực khi kết quả đối chiếu đúng như lúc xác nhận. Khác thì gỡ
	xác nhận (ghi lại một dòng nhận xét trên nguồn để tra), nút Xác nhận mở lại
	khi năm bước xanh. Trả True khi đã gỡ."""
	frappe = _frappe()
	x = frappe.db.get_value(DT_NGUON, name, ["xac_nhan_luc", "xac_nhan_boi", "xac_nhan_dau"], as_dict=True)
	if not x or not x.xac_nhan_luc:
		return False
	if x.xac_nhan_dau and x.xac_nhan_dau == _dau_hien(name):
		return False
	frappe.db.set_value(DT_NGUON, name, {"xac_nhan_luc": None, "xac_nhan_boi": None, "xac_nhan_dau": ""}, update_modified=False)
	try:
		frappe.get_doc(dict(doctype="Comment", comment_type="Info", reference_doctype=DT_NGUON, reference_name=name,
			content="Xác nhận của %s lúc %s hết hiệu lực vì kết quả đối chiếu đã đổi. Đủ năm bước lại thì máy xác nhận lại." % (
				x.xac_nhan_boi or "", str(x.xac_nhan_luc)[:16]))).insert(ignore_permissions=True)
	except Exception:
		frappe.log_error(title="Đối soát: chưa ghi được nhận xét gỡ xác nhận %s" % name)
	return True


def con_cho_duyet(n):
	"""THUẦN. Nguồn còn ở trạng thái giám đốc duyệt hay từ chối được: Chờ duyệt,
	hoặc nguồn cũ chưa có đường vào mà không phải từ hộp thư."""
	lay = n.get if hasattr(n, "get") else (lambda k: getattr(n, k, None))
	if lay("duong_vao") not in (DV_CHO, None, ""):
		return False
	return not (lay("kenh_nhan") == KENH and not lay("duong_vao"))


def _doc_lai_trong_khoa(name):
	"""Codex #544 vòng 3: đọc lại nguồn SAU khi giữ khoá đối chiếu. Lượt đọc
	hộp thư có thể vừa nâng nguồn lên Từ thư (thư có chữ ký về đúng lúc giám
	đốc bấm), nên kết luận đọc trước khi chờ khoá là cũ."""
	frappe = _frappe()
	n = frappe.db.get_value(DT_NGUON, name, ["name", "duong_vao", "kenh_nhan", "thu"], as_dict=True)
	if not n or not con_cho_duyet(n):
		frappe.throw("Nguồn này vừa đổi (có thể thư có chữ ký số của đối tác đã về), không còn chờ duyệt. Tải lại màn hình.")
	return n


def _nguon_cho(name):
	frappe = _frappe()
	from vagabond import doi_soat_vendor as dsv

	dsv._chan()
	n = frappe.db.get_value(DT_NGUON, name, ["name", "company", "owner", "duong_vao", "kenh_nhan", "thu"], as_dict=True)
	if not n:
		frappe.throw("Không thấy nguồn đối soát này. Tải lại màn hình.")
	dsv._chan_cong_ty(n.company)
	return n


def duyet(name):
	frappe = _frappe()
	n = _nguon_cho(name)
	if not la_giam_doc():
		frappe.throw("Chỉ Giám đốc duyệt được tệp tải tay.", frappe.PermissionError)
	if n.owner == frappe.session.user and n.kenh_nhan != KENH:
		frappe.throw("Người tải tệp không tự duyệt được tệp của mình. Nhờ giám đốc còn lại duyệt.", frappe.PermissionError)
	if n.duong_vao not in (DV_CHO, None, ""):
		frappe.throw("Nguồn này không còn chờ duyệt. Tải lại màn hình.")
	if n.kenh_nhan == KENH and not n.duong_vao:
		frappe.throw("Nguồn này đã có chữ ký số của đối tác, không cần duyệt.")
	from vagabond import doi_soat_vendor as dsv

	with dsv.khoa_doi_chieu():
		n = _doc_lai_trong_khoa(name)
		frappe.db.set_value(DT_NGUON, name, {"duong_vao": DV_DA, "duyet_boi": frappe.session.user,
			"duyet_luc": frappe.utils.now_datetime(), "ly_do_duyet": ""}, update_modified=False)
		if n.thu:
			frappe.db.set_value(DT_THU, n.thu, "ket_qua", "Đã duyệt", update_modified=False)
	return dict(ok=1)


def tu_choi(name, ly_do=None):
	frappe = _frappe()
	from vagabond import doi_soat_vendor as dsv

	n = _nguon_cho(name)
	if not la_giam_doc():
		frappe.throw("Chỉ Giám đốc từ chối được tệp tải tay.", frappe.PermissionError)
	ly_do = (ly_do or "").strip()
	if len(ly_do) < 3:
		frappe.throw("Ghi lý do từ chối để người tải biết.")
	if n.duong_vao not in (DV_CHO, None, "") or (n.kenh_nhan == KENH and not n.duong_vao):
		frappe.throw("Nguồn này không còn chờ duyệt. Tải lại màn hình.")
	with dsv.khoa_doi_chieu():
		n = _doc_lai_trong_khoa(name)
		# Dòng của nguồn bị từ chối thôi tính (giữ để tra), để thư thật về sau
		# nhận được đúng các giao dịch đó.
		dsv._bo_dong_cu(name)
		frappe.db.set_value(DT_NGUON, name, {"duong_vao": DV_TU_CHOI, "duyet_boi": frappe.session.user,
			"duyet_luc": frappe.utils.now_datetime(), "ly_do_duyet": ly_do[:500], "so_da_noi": 0, "so_chua_noi": 0,
			"trang_thai_tien": "Không áp dụng", "giao_dich_ngan_hang": ""}, update_modified=False)
		if n.thu:
			frappe.db.set_value(DT_THU, n.thu, "ket_qua", "Từ chối", update_modified=False)
	return dict(ok=1)


def xac_nhan(name):
	frappe = _frappe()
	from vagabond.viec_can_lam import VAI_KE_TOAN

	_nguon_cho(name)
	if not (_vai() & VAI_KE_TOAN) and not la_giam_doc():
		frappe.throw("Chỉ Kế toán xác nhận được nguồn đối soát.", frappe.PermissionError)
	from vagabond import doi_soat_vendor as dsv

	with dsv.khoa_doi_chieu():
		# Codex #544 vòng 3: đọc các bước TRONG khoá, để giám đốc vừa từ chối
		# hay lượt đọc hộp thư vừa ghi lại thì không xác nhận trên số cũ.
		vi = _ghi_xac_nhan(name, frappe.session.user)
		if vi:
			frappe.throw("Chưa xác nhận được: %s." % vi)
	return dict(ok=1)


TRUONG_BUOC = ("kenh_nhan", "duong_vao", "trang_thai", "nhom", "trang_thai_tien", "so_chua_noi", "so_da_noi",
	"kiem_so_du", "phi_vuot", "xac_nhan_luc", "xac_nhan_boi")


def _ghi_xac_nhan(name, boi):
	"""Một chỗ ghi xác nhận cho kế toán bấm và máy tự làm. Gọi TRONG khoá đối chiếu.
	Trả "" khi đã ghi, lý do khi chưa đủ bước."""
	frappe = _frappe()
	b = buoc_nguon(frappe.db.get_value(DT_NGUON, name, list(TRUONG_BUOC), as_dict=True) or {})
	if not b["xac_nhan_duoc"]:
		return b["ghi"]
	frappe.db.set_value(DT_NGUON, name, {"xac_nhan_boi": boi, "xac_nhan_luc": frappe.utils.now_datetime(),
		"xac_nhan_dau": _dau_hien(name)}, update_modified=False)
	return ""


TOI_DA_MAY_XAC_NHAN = 200


def may_xac_nhan(chi=None):
	"""v1383 (anh Việt 01/01/2027): nguồn đủ năm bước xanh (đúng thư, đọc đủ, tiền khớp, đủ
	chứng từ) thì máy tự xác nhận, kế toán khỏi bấm từng nguồn. Xác nhận chỉ là dấu đã đối
	soát xong, không ghi sổ, không tạo chứng từ. Kết quả đổi thì kiem_xac_nhan gỡ như cũ.
	chi: danh sách nguồn (ca bench)."""
	frappe = _frappe()
	from vagabond import doi_soat_vendor as dsv

	loc = {"trang_thai": "Đã nhận", "xac_nhan_luc": ["is", "not set"], "so_chua_noi": 0}
	if chi is not None:
		loc["name"] = ["in", list(chi) or [""]]
	ds = [r.name for r in frappe.get_all(DT_NGUON, filters=loc, fields=["name"] + list(TRUONG_BUOC),
		order_by="den_ngay asc, name asc", limit_page_length=0) if buoc_nguon(r)["xac_nhan_duoc"]][:TOI_DA_MAY_XAC_NHAN]
	so = 0
	for ten in ds:
		with dsv.khoa_doi_chieu():
			so += not _ghi_xac_nhan(ten, MAY)
	return so


def viec_duyet():
	"""Việc cần làm của giám đốc: nguồn chờ duyệt (tải tay, thư không chữ ký)."""
	frappe = _frappe()
	from vagabond import doi_soat_vendor as dsv

	ra = []
	for x in frappe.get_all(DT_NGUON, filters=_pham_vi({"duong_vao": DV_CHO}, dsv._cong_ty_xem()), fields=["name", "vendor", "tu_ngay", "den_ngay",
			"thuc_nhan", "kenh_nhan", "owner", "creation"], order_by="creation asc", limit_page_length=0):
		cho = (frappe.utils.now_datetime() - x.creation).days if x.creation else 0
		ra.append({"loai": "doi_soat_duyet", "ma": x.name, "nhom": "Chờ giám đốc duyệt",
			"phu": "%s · %s · %s" % (x.vendor, ky_hien(x), "thư không chữ ký" if x.kenh_nhan == KENH else
				"tải tay bởi " + (frappe.utils.get_fullname(x.owner) or "")),
			"tien": float(x.thuc_nhan or 0), "ngay": str(x.den_ngay or x.tu_ngay or "")[:10],
			"tt": "tre_hen" if cho > 2 else "cho_duyet"})
	return ra


# ------------------------------------------------------------ màn hình

def _pham_vi(loc, cong_ty):
	"""Codex #544 F2: thêm lọc pháp nhân (danh sách pháp nhân người xem được).
	cong_ty None là lịch chạy ngầm (mọi pháp nhân)."""
	if cong_ty is not None:
		loc = dict(loc, company=["in", list(cong_ty) or [""]])
	return loc


def hop_thu_tom_tat(cong_ty=None):
	"""Khối Hộp thư trên màn chính: trạng thái và đếm hôm nay."""
	frappe = _frappe()
	ch = cau_hinh()
	tt = trang_thai()
	thieu = _thieu_hien(cong_ty)
	hom = frappe.utils.nowdate()
	ve = frappe.db.count(DT_THU, _pham_vi({"nhan_luc": [">=", hom], "ket_qua": ["in", [KQ_XAC_THUC, KQ_CHO, "Đã duyệt"]]}, cong_ty))
	chan = frappe.db.count(DT_THU, _pham_vi({"nhan_luc": [">=", frappe.utils.add_days(hom, -7)],
		"ket_qua": ["in", [KQ_CHAN, KQ_LOI]]}, cong_ty))
	cho = frappe.db.count(DT_NGUON, _pham_vi({"duong_vao": DV_CHO}, cong_ty))
	if not ch["bat"]:
		trang = "tat"
	elif tt.get("loi"):
		trang = "loi"
	elif not tt.get("doc_luc"):
		trang = "chua"
	else:
		trang = "chay"
	return dict(trang=trang, dia_chi=ch["dia_chi"], doc_luc=tt.get("doc_luc") or "", loi=tt.get("loi") or "",
		gmail=_gmail_tom_tat(ch), ve_hom_nay=ve, chua_ve=len(thieu), bi_chan=chan, cho_duyet=cho, thieu=thieu[:20],
		quan_tri=1 if "System Manager" in _vai() else 0, giam_doc=1 if la_giam_doc() else 0)


def _gmail_tom_tat(ch):
	"""Một dòng về Gmail gốc trên khối Hộp thư: chưa nối, lỗi, hay đọc lúc nào."""
	g = _ch_gmail(ch)
	if not g:
		return dict(noi=0, doc_luc="", loi="")
	tt = trang_thai(KHOA_GMAIL)
	return dict(noi=1, doc_luc=tt.get("doc_luc") or "", loi=tt.get("loi") or "")


def _nguon_gan_day(so_ngay=40, cong_ty=None):
	frappe = _frappe()
	return frappe.get_all(DT_NGUON, filters=_pham_vi({"den_ngay": [">=", frappe.utils.add_days(frappe.utils.nowdate(), -so_ngay)],
		"duong_vao": ["!=", DV_TU_CHOI]}, cong_ty), fields=["vendor", "tai_khoan", "tu_ngay", "den_ngay", "kenh_nhan", "duong_vao"],
		limit_page_length=0)


def _thieu_hien(cong_ty=None):
	frappe = _frappe()
	ch = cau_hinh()
	if not ch["bat"]:
		return []
	bay = frappe.utils.now_datetime()
	return thu_thieu(ch["lich"], bay.date(), bay.hour, _nguon_gan_day(cong_ty=cong_ty), trang_thai().get("ngay_bat"), la_le())


def la_le():
	"""Hàm "ngày này có phải ngày lễ không", cùng lịch lễ của Chấm công (tang_ca, Cài đặt)."""
	from vagabond import cham_cong, tang_ca

	cd = cham_cong._cd()
	return lambda d: tang_ca.la_le(d, cd.get("ngay_le"), cd.get("bo_le"))


def ds_thu(loai="chan", cong_ty=None):
	"""Ba thẻ của màn Thư bị chặn / Chưa về / Tải tay, trong phạm vi pháp nhân."""
	frappe = _frappe()
	if loai == "chua_ve":
		return dict(ds=_thieu_hien(cong_ty))
	if loai == "tai_tay":
		return dict(ds=frappe.get_all(DT_NGUON, filters=_pham_vi({"duong_vao": DV_CHO}, cong_ty), fields=["name", "vendor", "tu_ngay",
			"den_ngay", "so_dong", "thuc_nhan", "kenh_nhan", "ly_do_tai_tay", "owner", "creation", "trang_thai",
			"trang_thai_tien", "nhom", "so_chua_noi", "so_da_noi", "duong_vao"], order_by="creation desc", limit_page_length=100))
	return dict(ds=frappe.get_all(DT_THU, filters=_pham_vi({"ket_qua": ["in", [KQ_CHAN, KQ_LOI]], "nhan_luc": [">=", frappe.utils.add_days(
		frappe.utils.nowdate(), -30)]}, cong_ty), fields=["name", "nguoi_gui", "ten_mien", "tieu_de", "nhan_luc", "gui_luc", "doi_tac",
		"ly_do", "so_tep", "bao_zalo", "ket_qua"], order_by="nhan_luc desc", limit_page_length=100))


def thu_goc(name):
	frappe = _frappe()
	url = frappe.db.get_value(DT_THU, name, "tep_goc")
	if not url:
		frappe.throw("Thư này không lưu bản gốc (quá 30 MB).")
	f = frappe.get_doc("File", {"file_url": url, "attached_to_doctype": DT_THU, "attached_to_name": name})
	b = f.get_content()
	b = b if isinstance(b, bytes) else b.encode("utf-8")
	return dict(ten=f.file_name, noi_dung=base64.b64encode(b).decode())


def khop_doc_lai(trang_thai):
	from vagabond import doi_soat_khop

	return doi_soat_khop.doc_lai_duoc(trang_thai)


def doc_lai_thu(name):
	"""Nút "Đọc lại thư" trên thư "Lỗi xử lý" (Codex #544 vòng 2): chạy lại đúng
	đường của lượt đọc hộp thư trên bản gốc .eml đã cất (cùng mã băm nên dùng
	tiếp dòng sổ thư, không tạo bản trùng; tệp đã nhận dừng ở mã băm). Quyền và
	pháp nhân kiểm ở cổng gọi. Khoá chung với lượt đọc hộp thư.

	v643: thư "Bị chặn" cũng kiểm lại được (nút Kiểm lại thư), vì chặn có thể do
	Cài đặt lúc đó (chưa khai hộp nội bộ) hay do lỗi kiểm chữ ký đã sửa (GreenSM
	06/11/2026). Kiểm lại chạy ĐÚNG đường của thư mới: chữ ký, người gửi theo
	Cài đặt hiện tại; vẫn không đạt thì vẫn bị chặn. Thư đã xác thực mà còn
	nguồn đang lỗi hay cần xử lý (mẫu đọc vừa sửa, như ShopeeFood 06/11/2026) thì
	đọc lại được để đọc lại tệp; nguồn đã đúng dừng ở mã băm như cũ."""
	frappe = _frappe()
	from vagabond.doi_soat_dkim import LoiDnsTam

	t = frappe.db.get_value(DT_THU, name, ["name", "ket_qua", "xong", "tep_goc", "uid"], as_dict=True)
	if not t:
		frappe.throw("Không thấy thư này. Tải lại màn hình.")
	if not ((t.ket_qua == KQ_LOI and not t.xong) or t.ket_qua == KQ_CHAN or (t.ket_qua == KQ_XAC_THUC
			and any(khop_doc_lai(x) for x in frappe.get_all(DT_NGUON, filters={"thu": name}, pluck="trang_thai")))):
		frappe.throw("Thư này đã xử lý xong, không cần đọc lại.")
	if not t.tep_goc:
		frappe.throw("Thư này không lưu được bản gốc nên không đọc lại được. Nhờ đối tác gửi lại thư.")
	f = frappe.get_doc("File", {"file_url": t.tep_goc, "attached_to_doctype": DT_THU, "attached_to_name": name})
	tho = f.get_content()
	tho = tho if isinstance(tho, bytes) else tho.encode("utf-8")
	if hashlib.sha256(tho).hexdigest() != frappe.db.get_value(DT_THU, name, "sha256"):
		frappe.throw("Bản gốc của thư này không còn khớp, không đọc lại được. Nhờ đối tác gửi lại thư.")
	r = frappe.db.sql("select get_lock('vgb_ds_hop_thu', 30)")
	if not r or r[0][0] != 1:
		frappe.throw("Máy đang đọc hộp thư. Đợi một phút rồi bấm lại.")
	try:
		try:
			_xu_ly(tho, t.uid, cau_hinh(), kiem_lai=t.ket_qua != KQ_LOI, giu_xac_thuc=t.ket_qua == KQ_XAC_THUC)
			frappe.db.commit()
		except LoiDnsTam:
			frappe.db.rollback()
			frappe.throw("Vẫn chưa tra được khoá chữ ký số của đối tác (mạng hoặc DNS lỗi tạm). Thử lại sau ít phút.")
		except Exception as e:
			if isinstance(e, frappe.ValidationError):
				raise
			frappe.db.rollback()
			frappe.log_error(title="Đối soát hộp thư: đọc lại thư %s" % name)
			frappe.throw("Đọc lại vẫn lỗi: %s. Báo kỹ thuật kèm tên thư %s." % (str(e)[:200], name))
	finally:
		frappe.db.sql("select release_lock('vgb_ds_hop_thu')")
	return frappe.db.get_value(DT_THU, name, ["ket_qua", "ly_do"], as_dict=True)


def can_cu(n):
	"""Khối Căn cứ thư gốc của một nguồn."""
	frappe = _frappe()
	if not n.get("thu"):
		return None
	t = frappe.db.get_value(DT_THU, n["thu"], ["name", "nguoi_gui", "nhan_luc", "gui_luc", "ky_boi", "ket_qua", "ly_do",
		"sha256", "tieu_de"], as_dict=True)
	return dict(t) if t else None


# ------------------------------------------------------------ lịch nhắc

def con_thieu_thu(nguon=None):
	"""DIEU_KIEN "ds_thieu_thu": lúc gửi còn thư nào quá hạn không (tin chờ giờ gom 09:00
	mà thư đã về đủ thì bỏ)."""
	return bool(_thu_qua_han())


# Mẫu nội dung tiền về (doi_soat_khop.MAU_TIEN_VE) của đối tác chỉ gửi báo cáo ngày làm việc.
MAU_TIEN = {"OnePay": "onepay", "Shinhan POS": "shinhan", "Payoo": "payoo"}


def _tien_mo(hom, vendor):
	"""Khoản đối tác đã trả mà chưa nguồn đối soát nào giữ, 30 ngày gần đây (chỉ đọc)."""
	frappe = _frappe()
	from vagabond import doi_soat_khop as khop

	mau = {v: khop.MAU_TIEN_VE[MAU_TIEN[v]] for v in vendor if v in MAU_TIEN}
	if not mau:
		return []
	giu, tu = set(), frappe.utils.add_days(hom, -30)
	for r in frappe.get_all(DT_NGUON, filters={"giao_dich_ngan_hang": ["is", "set"], "den_ngay": [">=", frappe.utils.add_days(hom, -90)]},
			pluck="giao_dich_ngan_hang", limit_page_length=0):
		giu.update(x for x in (r or "").split("\n") if x)
	# Nguồn đang lệch hay chờ chọn đã có báo cáo: khoản của ngày đó không phải thiếu thư.
	co = {(x.vendor, str(x.ngay_tien_ve)) for x in frappe.get_all(DT_NGUON, filters={"vendor": ["in", list(mau)],
		"ngay_tien_ve": [">=", tu], "duong_vao": ["!=", DV_TU_CHOI]}, fields=["vendor", "ngay_tien_ve"], limit_page_length=0)}
	ra = []
	for g in frappe.get_all("Bank Transaction", filters={"docstatus": 1, "deposit": [">", 0], "date": ["between", [tu, hom]]},
			fields=["name", "date", "deposit", "description"], limit_page_length=0):
		for v, m in mau.items():
			if g.name not in giu and (v, str(g.date)) not in co and re.search(m, (g.description or "").lower()):
				ra.append(dict(vendor=v, ngay=str(g.date), tien=int(round(g.deposit or 0))))
	return ra


def _thu_qua_han():
	frappe = _frappe()
	ch = cau_hinh()
	if not ch["bat"]:
		return []
	hom = frappe.utils.nowdate()
	ngay_lv = [l["vendor"] for l in ch["lich"] if l.get("ngay_lam_viec") and l.get("tan_suat") == "Hằng ngày"]
	ds = thu_qua_han(ch["lich"], hom, _nguon_gan_day(), trang_thai().get("ngay_bat"), la_le(), _tien_mo(hom, ngay_lv))
	for x in ds:
		x["vendor"] = _vendor_kem_diem(x["vendor"], x["tai_khoan"])
	return ds


KHOA_DA_NHAC = "vgb_ds_da_nhac"


def loc_chua_nhac(ds, da):
	"""THUẦN (v1383). Việc chưa từng nhắc, theo khoá: mỗi việc lên Zalo đúng một lần,
	sau đó nằm ở màn Đối soát nhà cung cấp và Việc cần làm."""
	return [x for x in ds if x["khoa"] not in da]


def _nhac(ten, doc, gui, ma_tin):
	"""Một mục của tin sáng: đọc, bỏ việc đã nhắc, gửi, nhớ. Lỗi mục này không chặn mục kia.
	Chỉ nhớ khi tin THẬT SỰ nằm trong sổ tin (Zalo hay chuông app): kenh_zalo.bao không ném
	lỗi khi ghi hỏng, nên đọc lại sổ theo dấu của đúng danh sách này (Codex #1458)."""
	frappe = _frappe()
	from vagabond import ghi_moc

	try:
		try:
			da = json.loads(frappe.db.get_default(KHOA_DA_NHAC) or "{}")
		except ValueError:
			da = {}
		da = da if isinstance(da, dict) else {}
		hom = frappe.utils.nowdate()
		ds = loc_chua_nhac(doc(), da)
		if not ds:
			return
		dau = hashlib.sha256("\n".join(sorted(x["khoa"] for x in ds)).encode("utf-8")).hexdigest()[:20]
		gui(ds, dau)
		if not frappe.db.exists("Vagabond Tin Kenh", {"ma_tin": ma_tin, "dau": dau}):
			return
		bo = str(frappe.utils.add_days(hom, -120))
		da = {k: v for k, v in da.items() if str(v) >= bo}
		da.update({x["khoa"]: str(hom) for x in ds})
		ghi_moc.ghi(KHOA_DA_NHAC, json.dumps(da, sort_keys=True, ensure_ascii=False), ghi_moc.MAC_DINH)
	except Exception:
		frappe.log_error(title="Đối soát hộp thư: %s" % ten)


def _tien_chua_ve(hom, le):
	"""Đợt đối tác báo đã chuyển mà quá TRE_TIEN ngày làm việc ngân hàng chưa thấy."""
	frappe = _frappe()
	ra = []
	for x in frappe.get_all(DT_NGUON, filters={"trang_thai_tien": "Chưa thấy tiền về", "duong_vao": ["!=", DV_TU_CHOI],
			"den_ngay": [">=", frappe.utils.add_days(hom, -45)]}, fields=["name", "vendor", "tai_khoan", "tu_ngay", "den_ngay",
			"ngay_tien_ve", "thuc_nhan"], order_by="den_ngay asc, name asc", limit_page_length=0):
		if so_ngay_lam_viec(x.ngay_tien_ve or frappe.utils.add_days(x.den_ngay, 1), hom, le) >= TRE_TIEN:
			ra.append(dict(khoa="tien|" + x.name, vendor=_vendor_kem_diem(x.vendor, x.tai_khoan), ky=ky_hien(x), tien=float(x.thuc_nhan or 0)))
	return ra


def _tien_lech(hom):
	"""Đợt lệch tiền từ ngưỡng trong Cài đặt mà máy không tự giải thích được."""
	frappe = _frappe()
	nguong, ra = cau_hinh()["nguong_lech"], []
	for x in frappe.get_all(DT_NGUON, filters={"trang_thai_tien": "Lệch tiền về", "duong_vao": ["!=", DV_TU_CHOI],
			"den_ngay": [">=", frappe.utils.add_days(hom, -45)]}, fields=["name", "vendor", "tai_khoan", "tu_ngay", "den_ngay", "du_lieu"],
			order_by="den_ngay asc, name asc", limit_page_length=0):
		l = json.loads(x.du_lieu or "{}").get("lech_tien") or {}
		if l and abs(int(l.get("nhan") or 0) - int(l.get("bao") or 0)) >= nguong:
			ra.append(dict(khoa="lech|" + x.name, vendor=_vendor_kem_diem(x.vendor, x.tai_khoan), ky=ky_hien(x), bao=l["bao"], nhan=l["nhan"]))
	return ra


def nhac_sang():
	"""08:30 mỗi sáng, gom vào một tin 09:00 của Kế toán (tin_gop). v1383: chỉ việc máy
	không tự xử được và đã quá hạn thật, mỗi việc nhắc một lần; thay hai lượt nhắc thư
	12:30, 18:30 và tin lệch tiền gửi ngay."""
	frappe = _frappe()
	from vagabond import kenh_zalo, nhip_nhac

	nghi_vp = nhip_nhac.ham_nghi()
	hom = frappe.utils.nowdate()
	if nghi_vp(hom):
		return
	# Những ngày nghỉ vừa qua không có tin: đọc bù từ ngày làm việc gần nhất.
	tu = str(nhip_nhac.ngay_lam_truoc(_d(hom), nghi_vp))

	def gui_thu(ds, dau):
		t, d = tin_thieu_thu(ds)
		kenh_zalo.bao_hoac_ghi_loi("viec", "cong_no", t, d, link=_link(), khoa="ds_thieu:%s:%s" % (hom, dau), dau=dau,
			kiem="ds_thieu_thu", nguon=str(hom), ma_tin="kt_ds_thieu_thu")

	def gui_lech(ds, dau):
		t, d = tin_lech_tien(ds)
		kenh_zalo.bao_hoac_ghi_loi("viec", "cong_no", t, d, link=_link(), khoa="ds_lech:%s:%s" % (hom, dau), dau=dau,
			ma_tin="kt_ds_lech_tien")

	def gui_tien(ds, dau):
		t, d = tin_chua_thay_tien(ds)
		kenh_zalo.bao_hoac_ghi_loi("viec", "cong_no", t, d, link=_link(), khoa="ds_chua_tien:%s:%s" % (hom, dau), dau=dau,
			ma_tin="kt_ds_chua_thay_tien")

	_nhac("nhắc thư chưa về", _thu_qua_han, gui_thu, "kt_ds_thieu_thu")
	_nhac("nhắc lệch tiền", lambda: _tien_lech(hom), gui_lech, "kt_ds_lech_tien")
	_nhac("nhắc tiền chưa về", lambda: _tien_chua_ve(hom, la_le()), gui_tien, "kt_ds_chua_thay_tien")
	try:
		hqua = frappe.utils.add_days(hom, -1)
		ds = [dict(vendor=x.vendor, ngay=str(x.ngay), gio=str(x.gio or ""), tien=float(x.tien_hang or 0))
			for x in frappe.get_all("Vagabond Doi Soat Dong", filters={"ngay": ["between", [tu, hqua]], "nhom": "Tiền bán", "loai": "ban",
				"trang_thai_khop": "Không thấy chứng từ", "nguon": ["is", "set"]},
				fields=["vendor", "ngay", "gio", "tien_hang"], order_by="ngay asc, gio asc", limit_page_length=0)]
		if ds:
			t, d = tin_don_thieu_erp(ds)
			kenh_zalo.bao_hoac_ghi_loi("viec", "cong_no", t, d, link=_link(), khoa="ds_thieu_erp:%s" % hqua,
				ma_tin="kt_ds_don_thieu_erp")
	except Exception:
		frappe.log_error(title="Đối soát hộp thư: nhắc giao dịch chưa có đơn")
	try:
		bao_bill_lech(hom, tu)
	except Exception:
		frappe.log_error(title="Đối soát: nhắc bill không khớp báo cáo đối tác")


def bao_bill_lech(hom, tu):
	"""v647: bill chọn thẻ/sàn mà báo cáo đối tác không có, sai mã hay lệch tiền. v1397: một tin mỗi sáng cho
	mọi kênh, mỗi kênh một ngày chỉ nhắc một lần: báo cáo về muộn thì ngày đó lên ở sáng đủ căn cứ.
	tu: ngày làm việc gần nhất trước hôm nay, xét lùi thêm 6 ngày (ngày thường là 7 ngày qua)."""
	frappe = _frappe()
	from vagabond import diem_ban, doi_soat_khop as khop, doi_soat_vendor as V, kenh_zalo

	def doc():
		ds = V.du_lieu_bill(frappe.utils.add_days(tu, -6), frappe.utils.add_days(hom, -1),
			V.bo_demo(frappe.get_all("Company", pluck="name"), V._cong_ty_demo(),
				frappe.defaults.get_global_default("company")), hom)
		nhom = {}
		for x in ds:
			if x["trang_thai"] in khop.TT_BILL_CAN_XU_LY:
				nhom.setdefault((x["kieu"], str(x["ngay"])), []).append(x)
		return [dict(khoa="bill|%s|%s" % k, kieu=k[0], ngay=k[1], bill=b) for k, b in sorted(nhom.items())]

	def gui(ds, dau):
		t, d = tin_bill_lech([(khop.TEN_KIEU.get(x["kieu"], x["kieu"]), x["ngay"], x["bill"]) for x in ds], diem_ban.ten_diem())
		kenh_zalo.bao_hoac_ghi_loi("viec", "cong_no", t, d, link=_link(), khoa="ds_bill:%s:%s" % (hom, dau), dau=dau,
			ma_tin="kt_ds_bill_lech")

	_nhac("nhắc bill không khớp báo cáo đối tác", doc, gui, "kt_ds_bill_lech")


def thu_ket_noi():
	"""Nút Thử kết nối (quản trị): đăng nhập, mở thư mục, đếm thư. Không đọc thư."""
	frappe = _frappe()
	if "System Manager" not in _vai():
		frappe.throw("Chỉ quản trị thử kết nối hộp thư.", frappe.PermissionError)
	ch = cau_hinh()
	kq = _thu_mot_hop(ch)
	g = _ch_gmail(ch)
	if kq["ok"] and g:
		kg = _thu_mot_hop(g)
		if not kg["ok"]:
			return dict(ok=0, loi="Gmail của tiệm: %s" % kg["loi"])
		kq["so_gmail"] = kg["so_thu"]
	return kq


def _thu_mot_hop(ch):
	try:
		m = _ket_noi(ch)
		try:
			_chon_thu_muc(m, thu_muc_tat_ca(m.list()[1]) if ch.get("gmail") else ch["thu_muc"])
			so = len(_uid_moi(m, ch, 0))
		finally:
			try:
				m.logout()
			except Exception:
				pass
	except Exception as e:
		return dict(ok=0, loi=ly_do_imap(e) if not isinstance(e, RuntimeError) else str(e))
	return dict(ok=1, so_thu=so)
