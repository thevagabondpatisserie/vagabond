# -*- coding: utf-8 -*-
"""v757 Tin tự động gửi khách trong Chat tư vấn khách: phần THUẦN (không chạm Frappe).

Anh Việt 09/12/2026: gom mọi tin hệ thống gửi khách vào màn Cài đặt trợ lý trả
lời khách, bật tắt từng tin và sửa chữ; xưng khách là anh/chị, không gọi "mình".
Mười tin (anh duyệt chữ 09/12 12:09):
  - ba tin đã có: câu hẹn ngoài giờ, gửi mã QR, gửi link thẻ;
  - sáu tin mới theo sự kiện: xác nhận đơn, đã nhận tiền, đã gọi xe kèm link
    theo dõi, tài xế huỷ, đã giao xong, bánh sẵn sàng tại cửa hàng;
  - mời đánh giá Google là tin RIÊNG do Sales bấm, không gắn vào tin Đã giao
    xong (khách không hài lòng mà bị mời thì nguy, anh chốt 12:08).

Ô máy tự điền viết trong ngoặc vuông, đúng chữ hiện trên màn: [Mã đơn], [Số tiền]...
[anh/chị] điền theo khách (xung_ho). Ô trống lúc gửi thì bỏ ô, dòng chỉ còn nhãn
("Địa chỉ:") thì bỏ cả dòng, để chữ [Địa chỉ] không bao giờ lọt tới khách.
"""

import json
import re

from vagabond import hop_thu_thuan as t
from vagabond.theo_doi_giao_thuan import KENH_HANG_XE

TRAN_CHU = 1000

O_XUNG = "[anh/chị]"
# v930: cách gọi khi chưa rõ khách là anh hay chị.
GOI_KHI_CHUA_RO = "Quý khách"

O_LINK_TT = "[Link thanh toán]"
DONG_LINK_TT = "Thanh toán và theo dõi đơn hàng: " + O_LINK_TT
# v1085: đơn không phải trả qua link (trả lúc nhận, đã trả đủ) vẫn nhận link của đơn để xem trạng thái.
O_LINK_DON = "[Link đơn]"
DONG_LINK_DON = "Theo dõi đơn hàng: " + O_LINK_DON
O_HOAN = "[Hoàn tiền]"


def sang_nay(chu, gio, gio_tu):
	"""THUẦN: câu hẹn ngoài giờ gửi sau nửa đêm, trước giờ làm việc thì "sáng mai" phải là "sáng nay"."""
	return str(chu or "").replace("sáng mai", "sáng nay") if str(gio) < str(gio_tu)[:5] else chu


# v1085 (anh Việt chọn "Đổi cả 13 tin" 27/12/2026): chữ mặc định viết trang trọng, cùng giọng với trang đơn hàng.
# Mã tin, tên, khi nào gửi, kiểu ("tu_dong": máy gửi theo sự kiện, có công tắc;
# "sales": gửi khi Sales bấm nút, chỉ sửa chữ), bật mặc định, ô bắt buộc, ô dùng được, chữ mặc định.
MAU = (
	("hen", "Câu hẹn ngoài giờ",
		"Tự gửi khi khách nhắn ngoài giờ trợ lý làm việc, mỗi khách một lần mỗi ngày.",
		"tu_dong", 1, (), (),
		"Kính chào [anh/chị]. The Vagabond đã nhận được tin nhắn. Hiện đã ngoài giờ làm việc, bộ phận Sales sẽ phản hồi từ 8 giờ sáng mai. Trân trọng cảm ơn [anh/chị]."),
	("qr", "Gửi mã QR chuyển khoản",
		"Gửi khi Sales bấm Gửi QR ở thẻ Tạo đơn.",
		"sales", None, ("[Link QR]",), ("[Mã đơn]", "[Số tiền]", "[Link QR]", "[Hạn link]"),
		"The Vagabond xin gửi [anh/chị] thông tin thanh toán đơn hàng [Mã đơn], số tiền [Số tiền] đ. Vui lòng mở link để thanh toán: [Link QR]\nThời hạn của link: [Hạn link]"),
	("the", "Gửi link thanh toán thẻ",
		"Gửi khi Sales bấm gửi link thẻ ở thẻ Tạo đơn.",
		"sales", None, ("[Link thẻ]",), ("[Mã đơn]", "[Số tiền]", "[Link thẻ]", "[Hạn link]"),
		"The Vagabond xin gửi [anh/chị] link thanh toán bằng thẻ cho đơn hàng [Mã đơn], số tiền [Số tiền] đ: [Link thẻ]\nThời hạn của link: [Hạn link]"),
	("form", "Gửi form đặt bánh",
		"Gửi khi Sales bấm Gửi form trong Madeleine. Bánh Sales đã chọn sẵn, khách điền phần còn lại như đặt trên web. Sales bấm Xác nhận đơn thì khách mới được mời thanh toán.",
		"sales", None, ("[Link form]",), ("[Link form]", "[Hạn link]"),
		"The Vagabond xin gửi [anh/chị] phiếu đặt bánh đã điền sẵn thông tin. Vui lòng mở link, chọn địa chỉ, thời gian nhận và bấm Gửi đơn: [Link form]. Link có hiệu lực trong [Hạn link]."),
	("xac_nhan", "Xác nhận đơn",
		"Tự gửi khi Sales lên đơn thành công. Đơn chuyển khoản có kèm link thanh toán, Sales không cần bấm Gửi QR.",
		"tu_dong", 0, (), ("[Mã đơn]", "[Danh sách món]", "[Cách nhận]", "[Giờ nhận]", "[Ngày nhận]", "[Địa chỉ]",
			"[Tổng tiền]", "[Thanh toán]", "[Cửa hàng]", O_LINK_TT),
		"The Vagabond xin xác nhận đơn hàng [Mã đơn] của [anh/chị]:\n"
		"[Danh sách món]\n"
		"[Cách nhận] lúc [Giờ nhận] ngày [Ngày nhận]\n"
		"Địa chỉ: [Địa chỉ]\n"
		"Tổng tiền: [Tổng tiền] đ ([Thanh toán])\n"
		"Vui lòng kiểm tra thông tin và phản hồi nếu cần điều chỉnh.\n" + DONG_LINK_TT),
	("nhan_tien", "Đã nhận tiền chuyển khoản",
		"Tự gửi khi tiền chuyển khoản về khớp đơn lên từ chat.",
		"tu_dong", 0, (), ("[Mã đơn]", "[Số tiền]", "[Giờ nhận]", "[Ngày nhận]"),
		"The Vagabond đã nhận [Số tiền] đ thanh toán cho đơn hàng [Mã đơn]. Đơn hàng sẽ được chuẩn bị theo lịch hẹn [Giờ nhận] ngày [Ngày nhận]. Trân trọng cảm ơn [anh/chị]."),
	# Anh Việt 28/12/2026: hỏi trước khi giao, link KHÔNG có giá (người nhận có khi là người được tặng).
	("hoi_giao", "Hỏi trước khi giao",
		"Tự gửi trước khung giờ giao 1 tiếng rưỡi cho đơn lên từ chat. Khách bấm nhận đúng giờ, xin đổi hoặc nhờ người khác nhận.",
		"tu_dong", 0, ("[Link xác nhận]",), ("[Mã đơn]", "[Thời gian giao]", "[Link xác nhận]", "[Dặn người nhận]"),
		"Đơn hàng [Mã đơn] của [anh/chị] dự kiến giao [Thời gian giao]. Vui lòng xác nhận thời gian và địa chỉ nhận bánh tại: [Link xác nhận]\n[Dặn người nhận]"),
	("goi_xe", "Đã gọi xe, kèm link theo dõi",
		"Tự gửi khi đơn lên từ chat đi xe hãng: gọi xe Ahamove, GreenSM thành công, hoặc phân công cho BE, Grab, Lalamove.",
		"tu_dong", 0, ("[Link theo dõi]",), ("[Mã đơn]", "[Hãng xe]", "[Link theo dõi]"),
		"Đơn hàng [Mã đơn] đã có tài xế [Hãng xe] nhận giao. [anh/chị] có thể theo dõi đơn hàng tại: [Link theo dõi]. Vui lòng giữ liên lạc qua điện thoại để tài xế giao hàng."),
	("tai_xe_huy", "Tài xế huỷ, đang gọi xe mới",
		"Tự gửi khi Ahamove báo tài xế huỷ chuyến của đơn lên từ chat.",
		"tu_dong", 0, (), ("[Mã đơn]", "[Hãng xe]"),
		"Tài xế vừa huỷ chuyến giao đơn hàng [Mã đơn]. The Vagabond đang sắp xếp tài xế khác và sẽ gửi link theo dõi mới. Kính mong [anh/chị] thông cảm."),
	# v930 (anh Việt 21/12/2026): link theo dõi giao hàng của tiệm
	# delivery.thevagabondpatisserie.com/<mã> gửi khách khi bánh rời tiệm.
	# v1136: câu chữ không nói bánh đã rời tiệm, vì máy tự gửi lúc đơn vừa có người giao, chưa chắc bánh đã đi.
	("dang_giao", "Đã phân công giao, kèm link theo dõi",
		"Tự gửi khi đơn lên từ chat đã phân công cho nhân viên giao hàng của The Vagabond, sớm nhất một tiếng trước khung giờ nhận, hoặc trước giờ hẹn ghi trong ghi chú đơn. "
		"Đơn đi xe hãng dùng tin Đã gọi xe.",
		"tu_dong", 1, ("[Link theo dõi]",), ("[Mã đơn]", "[Giờ nhận]", "[Link theo dõi]"),
		"Đơn hàng [Mã đơn] đã được phân công cho nhân viên giao hàng của The Vagabond.\n"
		"Khung giờ giao: [Giờ nhận]\n"
		"Theo dõi đơn hàng tại: [Link theo dõi]"),
	("sap_toi", "Bánh sắp tới",
		"Tự gửi khi nhân viên giao hàng giao xong điểm trước và đơn này là điểm kế tiếp.",
		"tu_dong", 1, (), ("[Mã đơn]", "[Link theo dõi]"),
		"Đơn hàng [Mã đơn] sắp được giao đến [anh/chị]. Vui lòng giữ liên lạc qua điện thoại. Theo dõi đơn hàng tại: [Link theo dõi]"),
	("giao_xong", "Đã giao xong",
		"Tự gửi khi tài xế hoặc quầy bấm Giao xong trên Vận đơn của đơn lên từ chat.",
		"tu_dong", 0, (), ("[Mã đơn]", "[Link theo dõi]"),
		"Đơn hàng [Mã đơn] đã được giao thành công. Trân trọng cảm ơn [anh/chị] đã lựa chọn The Vagabond. Mọi góp ý xin vui lòng nhắn lại tại đây.\n"
		"Hình ảnh giao hàng: [Link theo dõi]"),
	("san_sang", "Bánh sẵn sàng tại cửa hàng",
		"Tự gửi khi nhân viên giao hàng đưa bánh tới quầy, hoặc tới khung giờ nhận mà đơn đang Chờ khách lấy.",
		"tu_dong", 0, (), ("[Mã đơn]", "[Cửa hàng]", "[Giờ nhận]"),
		"Đơn hàng [Mã đơn] đã sẵn sàng tại [Cửa hàng]. Vui lòng đến nhận trong khung giờ [Giờ nhận] và cung cấp mã đơn tại quầy."),
	# v1149 (anh Việt 28/12/2026): Sales huỷ đơn trong app thì báo khách, xin luôn tài khoản nhận hoàn nếu khách đã trả.
	("huy_don", "Báo đơn đã huỷ",
		"Gửi khi Sales bấm Huỷ đơn và để bật Báo khách. Khách đã trả tiền thì máy thêm câu xin tài khoản nhận hoàn ở ô [Hoàn tiền].",
		"sales", None, (), ("[Mã đơn]", O_HOAN),
		"The Vagabond xin thông báo đơn hàng [Mã đơn] của [anh/chị] đã được huỷ.\n" + O_HOAN + "\nTrân trọng cảm ơn [anh/chị]."),
	("danh_gia", "Mời đánh giá Google",
		"Gửi khi Sales bấm Mời đánh giá trên hội thoại. Không kèm quà: Google cấm đổi quà lấy đánh giá.",
		"sales", None, ("[Link đánh giá]",), ("[Cửa hàng]", "[Link đánh giá]"),
		"Trân trọng cảm ơn [anh/chị] đã lựa chọn The Vagabond. Nếu thuận tiện, kính mời [anh/chị] chia sẻ đánh giá trên Google: [Link đánh giá]. Ý kiến của [anh/chị] giúp The Vagabond phục vụ tốt hơn."),
)
MA = tuple(x[0] for x in MAU)
_THEO_MA = dict((x[0], x) for x in MAU)

# Chữ điền thử ở khung "Khách sẽ thấy" trên màn Cài đặt (dữ liệu giả).
MAU_THU = {
	"[Mã đơn]": "VGB2612D0042", "[Số tiền]": "780.000", "[Tổng tiền]": "1.590.000",
	"[Link QR]": "https://thevagabondpatisserie.com/don-hang/VGB2612D0042-k7m2xq9p", "[Link thẻ]": "https://thevagabondpatisserie.com/tra-the/VGB2612D0042",
	O_LINK_TT: "https://thevagabondpatisserie.com/don-hang/VGB2612D0042-k7m2xq9p",
	"[Danh sách món]": "- 2 x Panettone Classic\n- 1 x Bûche Noël", "[Cách nhận]": "Giao tận nơi", "[Giờ nhận]": "14:00-16:00",
	"[Ngày nhận]": "24/12", "[Địa chỉ]": "12 đường Số 3, phường Bến Thành", "[Thanh toán]": "Chuyển khoản QR",
	"[Cửa hàng]": "The Vagabond Quận 1", "[Hãng xe]": "Ahamove", "[Link theo dõi]": "https://delivery.thevagabondpatisserie.com/VGB2612D0042-k7m2xq9p",
	"[Link đánh giá]": "https://g.page/r/thu/review", "[Thời gian giao]": "khung giờ 14h - 16h, Thứ 5, 24/12",
	"[Link xác nhận]": "https://delivery.thevagabondpatisserie.com/k7m2xq9pab", "[Dặn người nhận]": "",
	O_HOAN: "The Vagabond đã nhận 780.000 đ cho đơn hàng này. Để làm thủ tục hoàn tiền, vui lòng cung cấp tên ngân hàng, số tài khoản và tên chủ tài khoản.",
	"[Link form]": "https://thevagabondpatisserie.com/dat-banh/k7m2xq9p", "[Hạn link]": "24 giờ",
}

_O = re.compile(r"\[([^\[\]\n]{1,30})\]")
_XUNG = re.compile(r"\[(anh|Anh|ANH)/(chị|Chị|CHỊ)\]")


def mau(ma):
	return _THEO_MA.get(ma)


def o_cua(ma):
	"""Ô dùng được trong tin `ma` (kể cả [anh/chị])."""
	m = _THEO_MA[ma]
	return (O_XUNG,) + tuple(m[6])


def doc_cai(v, chu_cu=None):
	"""Ô cài đặt (JSON) -> {"tin": {ma: {"bat", "chu"}}, "link_danh_gia": {cửa hàng: url}}.

	Tin chưa từng lưu thì lấy mặc định. Công tắc đọc bằng `is None` (0 là người dùng
	đã tắt). Chữ rỗng hay hỏng thì về chữ mặc định (cửa lưu không cho lưu chữ rỗng).
	chu_cu: chữ đã sửa trước v757 ở ô riêng (câu hẹn ở ô cau_hen), dùng khi tin chưa lưu chữ ở ô mới."""
	try:
		d = json.loads(v) if isinstance(v, str) and v.strip() else (v if isinstance(v, dict) else {})
	except ValueError:
		d = {}
	if not isinstance(d, dict):
		d = {}
	luu = d.get("tin") if isinstance(d.get("tin"), dict) else {}
	tin = {}
	for m in MAU:
		x = luu.get(m[0]) if isinstance(luu.get(m[0]), dict) else {}
		bat = x.get("bat")
		chu = x.get("chu")
		if not (isinstance(chu, str) and chu.strip()) and m[0] not in luu:
			# Chữ cũ chỉ dùng khi tin chưa từng lưu ở mục mới: lưu chữ mặc định (không ghi
			# khoá chu) thì mặc định thắng (Codex #694).
			chu = (chu_cu or {}).get(m[0])
		tin[m[0]] = {
			"bat": None if m[3] == "sales" else (m[4] if bat is None else (1 if bat else 0)),
			"chu": chu if isinstance(chu, str) and chu.strip() else m[7],
			"da_sua": 1 if isinstance(chu, str) and chu.strip() and chu != m[7] else 0,
		}
	lk = d.get("link_danh_gia") if isinstance(d.get("link_danh_gia"), dict) else {}
	return {"tin": tin, "link_danh_gia": dict((str(k), str(u)) for k, u in lk.items() if isinstance(u, str) and u.strip())}


def kiem_chu(ma, chu):
	"""Câu lỗi của một chữ mẫu, hoặc [] nếu lưu được."""
	m = _THEO_MA.get(ma)
	if not m:
		return ["Tin lạ."]
	chu = str(chu or "")
	loi = []
	if not chu.strip():
		loi.append("Tin %s trống: nhập chữ hoặc bấm Về chữ mặc định." % m[1])
		return loi
	if len(chu) > TRAN_CHU:
		loi.append("Tin %s dài quá %d ký tự." % (m[1], TRAN_CHU))
	duoc = set(o.lower() for o in o_cua(ma))
	la = sorted(set("[%s]" % x for x in _O.findall(chu) if ("[%s]" % x).lower() not in duoc))
	if la:
		loi.append("Tin %s có ô %s mà máy không điền được ở tin này. Chỉ dùng: %s."
			% (m[1], ", ".join(la), ", ".join(o_cua(ma))))
	for o in m[5]:
		if o not in chu:
			loi.append("Tin %s phải có ô %s, không thì khách không nhận được link." % (m[1], o))
	so = t.so_tai_khoan_trong(_O.sub(" ", chu))
	if so:
		loi.append("Tin %s có dãy số %s giống số tài khoản ngân hàng, bỏ dãy số đó đi." % (m[1], so))
	return loi


def kiem_link(url):
	u = str(url or "").strip()
	if not u:
		return ""
	if not re.match(r"^https://[^\s]{6,290}$", u):
		return "Link đánh giá phải bắt đầu bằng https:// và không có khoảng trắng."
	return ""


def kiem_luu(cu, d):
	"""Gộp phần màn hình gửi lên (`d`: {"tin": {ma: {bat, chu}}, "link_danh_gia": {...}})
	vào bản đang lưu `cu` (kết quả doc_cai). Trả (JSON để lưu, danh sách lỗi).
	Chỉ lưu chữ KHÁC chữ mặc định, để sau này đổi chữ mặc định thì tin chưa sửa theo luôn."""
	d = d if isinstance(d, dict) else {}
	loi = []
	tin_moi = d.get("tin") if isinstance(d.get("tin"), dict) else {}
	ra = {}
	for m in MAU:
		x = cu["tin"][m[0]]
		gui = tin_moi.get(m[0]) if isinstance(tin_moi.get(m[0]), dict) else {}
		chu = gui.get("chu") if gui.get("chu") is not None else x["chu"]
		chu = str(chu).replace("\r\n", "\n").strip()
		loi += kiem_chu(m[0], chu)
		dong = {}
		if m[3] != "sales":
			bat = gui.get("bat") if gui.get("bat") is not None else x["bat"]
			dong["bat"] = 1 if bat else 0
		if chu != m[7]:
			dong["chu"] = chu
		ra[m[0]] = dong
	lk = dict(cu.get("link_danh_gia") or {})
	if isinstance(d.get("link_danh_gia"), dict):
		lk = {}
		for k, u in d["link_danh_gia"].items():
			u = str(u or "").strip()
			l = kiem_link(u)
			if l:
				loi.append(l)
			elif u:
				lk[str(k)[:40]] = u
	return json.dumps({"tin": ra, "link_danh_gia": lk}, ensure_ascii=False, sort_keys=True), loi


_ANH_CHI = re.compile(r"\b(?:anh|a)\s*(?:/|\(|,|-|hay|hoặc|và)?\s*(?:chị|c)\b", re.I)
_NHAC_NGUOI = re.compile(r"\b(?:các|mấy|tiếng)\s+(?:anh|chị)\b|\b(?:anh|chị)\s+(?:ấy|tài xế|xế|shipper|giao hàng|nhân viên|kế toán|quản lý|bảo vệ|bếp)\b", re.I)
_DAU_CAU = r"(?:^|[.!?,:\n]\s*|\b[Dd]ạ\s+|\b[Vv]âng\s+)"
_GOI_ANH = re.compile(r"\banh\b|" + _DAU_CAU + r"Anh\b(?=\s*(.?))")
_GOI_CHI = re.compile(r"\bchị\b|" + _DAU_CAU + r"Chị\b")


def xung_theo_sales(tin_sales):
	"""v1093 (anh Việt 27/12/2026). THUẦN: Sales đang gọi khách là "anh" hay "chị" trong các tin đã gửi (mới trước).
	Chỉ đếm tin gọi rõ MỘT cách; bỏ "anh chị", người thứ ba (anh tài xế, chị ấy) và "Anh" viết hoa trước chữ hoa
	khác vì có thể là tên. Bên nhiều tin hơn thắng, bằng nhau thì theo tin mới nhất. Không rõ thì ""."""
	phieu = []
	for x in tin_sales or []:
		s = str(x or "")
		if _ANH_CHI.search(s):
			continue
		s = _NHAC_NGUOI.sub(" ", s)
		anh = any(not (m.group(1) or "").isupper() for m in _GOI_ANH.finditer(s))
		chi = bool(_GOI_CHI.search(s))
		if anh != chi:
			phieu.append("anh" if anh else "chị")
	if not phieu:
		return ""
	a = phieu.count("anh")
	c = len(phieu) - a
	return phieu[0] if a == c else ("anh" if a > c else "chị")


def xung_theo_ten(ten):
	"""v1093. THUẦN: đoán theo tên đủ họ, đệm, tên: đệm Thị là chị, đệm Văn là anh; tên khác không đoán."""
	from vagabond import ten_goi

	co, ten = ten_goi.tach_danh_xung(ten)
	if co or ten_goi.la_ten_cong_ty(ten):
		return co
	dem = ten.lower().split()[1:-1]
	return "chị" if "thị" in dem else "anh" if "văn" in dem else ""


# Khách nhắc người khác hay gọi người trực chat thì không phải tự xưng: "tặng chị gái", "anh trai em", "chị ơi". "Cho chị hỏi" vẫn là tự xưng.
_KHONG_TU_XUNG = re.compile(r" (?:anh[ ]chị|chị[ ]anh|(?:tặng|biếu|mừng) (?:cho )?(?:anh|chị)|(?:anh|chị) (?:gái|trai|ruột|họ|rể|dâu|xã|hai|mình|tôi|em|nhà|ơi|sếp))(?= )")


def xung_ho(chon, gioi_tinh, tin_khach, gioi_tinh_kenh="", tin_sales=None, ten=""):
	"""Gọi khách là "anh", "chị" hay "anh/chị". THUẦN.

	Thứ tự: Sales chọn trên hội thoại, giới tính trên hồ sơ khách, cách Sales đang gọi trong
	cuộc chat (v1093), cách khách tự xưng trong tin (chỉ khi khách chỉ dùng MỘT trong hai chữ),
	giới tính Facebook báo về (v1082), chữ đệm trong tên (v1093), không rõ thì "anh/chị"."""
	c = str(chon or "").strip().lower()
	if c in ("anh", "chị"):
		return c
	g = str(gioi_tinh or "").strip()
	if g == "Male":
		return "anh"
	if g == "Female":
		return "chị"
	s = xung_theo_sales(tin_sales)
	if s:
		return s
	co_anh = co_chi = False
	for x in tin_khach or []:
		# Chỉ nhận chữ có dấu: "chi" không dấu có thể là "chỉ", "chi tiết".
		s = _KHONG_TU_XUNG.sub(" ", " %s " % re.sub(r"[^\w]+", " ", str(x or "").lower()))
		if " chị " in s:
			co_chi = True
		if " anh " in s:
			co_anh = True
	if co_chi and not co_anh:
		return "chị"
	if co_anh and not co_chi:
		return "anh"
	return {"Nam": "anh", "Nữ": "chị"}.get(str(gioi_tinh_kenh or "").strip()) or xung_theo_ten(ten) or "anh/chị"


def _hoa_dau(s):
	return s[:1].upper() + s[1:] if s else s


def dien(chu, gia_tri, xung="anh/chị"):
	"""Điền ô vào chữ mẫu. THUẦN.

	- [anh/chị] thành cách gọi khách ("Quý khách" khi chưa rõ); đầu câu (đầu tin, sau dấu chấm, chấm than, hỏi,
	  hai chấm hay xuống dòng) thì viết hoa.
	- Ô khác lấy trong `gia_tri` ({"[Mã đơn]": "..."}); ô trống thì bỏ ô; dòng chỉ còn
	  nhãn (kết thúc bằng dấu hai chấm) hoặc trống sau khi bỏ ô thì bỏ cả dòng.
	- Ô lạ (không có trong gia_tri) cũng bỏ: chữ trong ngoặc vuông không lọt tới khách."""
	gt = dict((str(k).lower(), "" if v is None else str(v)) for k, v in (gia_tri or {}).items())
	# v930 (anh Việt 21/12/2026): chưa rõ anh hay chị thì gọi "quý khách", không bao
	# giờ ghi "anh/chị" tới khách (thiếu tôn trọng). "anh/chị" chỉ còn là dấu "chưa rõ"
	# bên trong máy (xung_ho trả về, trợ lý dùng để hỏi khách).
	x = xung if xung in ("anh", "chị") else GOI_KHI_CHUA_RO
	ra = []
	for dong in str(chu or "").replace("\r\n", "\n").split("\n"):
		co_trong = [False]

		def thay(m):
			o = m.group(0)
			if o.lower() == O_XUNG:
				return "\x00XUNG\x00"
			v = gt.get(o.lower(), "")
			if not v.strip():
				co_trong[0] = True
				return ""
			return v

		moi = _O.sub(thay, dong)
		if co_trong[0]:
			gon = re.sub(r"\s+", " ", moi.replace("\x00XUNG\x00", x)).strip()
			if not gon or gon.endswith(":") or not re.search(r"\w", gon):
				continue
		moi = re.sub(r"\(\s*\)", "", moi)
		moi = re.sub(r"[ \t]{2,}", " ", moi)
		moi = re.sub(r"[ \t]+([,.!?)])", r"\1", moi).rstrip()
		ra.append(moi)
	s = link_mot_dong("\n".join(ra).strip())
	# Thay [anh/chị] sau cùng, đầu câu viết hoa.
	phan = s.split("\x00XUNG\x00")
	out = phan[0]
	for p in phan[1:]:
		dau_cau = not out.strip() or re.search(r"([.!?:]\s*|\n\s*)$", out) is not None
		out += (_hoa_dau(x) if dau_cau else x) + p
	out = re.sub(r"[ \t]{2,}", " ", out)
	return out.strip()


def link_mot_dong(chu):
	"""v1085 (anh Việt 27/12/2026): đường dẫn đứng riêng một dòng. Nằm cuối câu thì Messenger trên điện thoại cắt
	đuôi, khách thấy đơn nào cũng cùng một link; dấu chấm dính sau cũng có app tính vào đường dẫn. THUẦN."""
	chu = re.sub(r"[ \t]*(https://\S*[^\s.,;:!?)])[.,;:]?[ \t]*", r"\n\1\n", str(chu or ""))
	return re.sub(r"\n{2,}(https://)", r"\n\1", re.sub(r"(https://\S+)\n+", r"\1\n", chu)).strip()


def kem_link(chu):
	"""Chữ tin Xác nhận đơn tiệm đã sửa từ trước không có ô [Link thanh toán]: nối dòng link vào cuối. THUẦN."""
	chu = str(chu or "")
	return chu if O_LINK_TT.lower() in chu.lower() else chu.rstrip() + "\n" + DONG_LINK_TT


def so_tien(v):
	try:
		return "{:,}".format(int(round(float(v or 0)))).replace(",", ".")
	except (TypeError, ValueError):
		return "0"


def ngay_dd_mm(ngay):
	m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", str(ngay or ""))
	return "%s/%s" % (m.group(3), m.group(2)) if m else ""


def gia_tri_don(p, ma_don, tong, ten_cua_hang=""):
	"""Ô của tin Xác nhận đơn và Đã nhận tiền, từ bản nháp đơn của thẻ Tạo đơn. THUẦN."""
	p = p or {}
	mon = []
	for x in p.get("mon") or []:
		try:
			sl = int(x.get("sl") or 0)
		except (TypeError, ValueError):
			sl = 0
		if sl > 0:
			mon.append("- %d x %s" % (sl, str(x.get("ten") or x.get("ma") or "").strip()))
	chuc = " ".join(str(p.get("loi_chuc") or "").split())
	if chuc:
		mon.append("- Lời chúc: " + chuc)  # v1082: khách soát chính tả trước khi tiệm in
	tai_quay = bool(p.get("tai_quay"))
	return {
		"[Mã đơn]": ma_don or "",
		"[Danh sách món]": "\n".join(mon),
		"[Cách nhận]": ("Nhận tại %s" % ten_cua_hang if ten_cua_hang else "Nhận tại cửa hàng") if tai_quay else "Giao tận nơi",
		"[Giờ nhận]": str(p.get("khung_gio") or "").strip(),
		"[Ngày nhận]": ngay_dd_mm(p.get("ngay")),
		"[Địa chỉ]": "" if tai_quay else str(p.get("dia_chi") or "").strip(),
		"[Tổng tiền]": "0" if p.get("thanh_toan") == t.TANG else so_tien(tong),
		"[Thanh toán]": dict((a, b) for a, b, _ in t.THANH_TOAN).get(p.get("thanh_toan"), ""),
		"[Cửa hàng]": ten_cua_hang or "",
	}


# ---------------------------------------------------------------- lưới tự gửi tin giao hàng (v1136)

PHUT_TRUOC_GIAO = 60  # đơn phân công từ hôm trước: tin link theo dõi chờ tới một tiếng trước khung giờ
PHUT_SAU_KHUNG = 60  # quá khung một tiếng thì thôi: bánh thường đã tới, chỉ là chưa ai bấm Giao xong
KHUNG_MAC_DINH = (8, 21)  # đơn không đọc được khung giờ


# "16h", "16g30", "16 giờ 30", "16:30", đầu của "16h-17h" và "16-17h". Không nhận "250gr", "15/1", "1.5h".
RE_GIO_HEN = re.compile(r"(?<!\d:)(?<![\w/.,-])(\d{1,2})(?:\s*(?:giờ|h|g|:)\s*([0-5]\d)?(?!\w)|\s*-\s*\d{1,2}\s*(?:giờ|h|g)(?:[0-5]\d)?(?!\w))", re.I)

# Hạn chót hay khoảng thời gian, không phải giờ hẹn. Giữa chữ hạn chót và giờ có thể có từ đệm: "chậm nhất là lúc 16h", "trước khoảng 16h".
RE_HAN_TRUOC = re.compile(r"(?<!\w)(?:trong|(?:trước|vòng|(?:trễ|chậm|muộn|lâu|tối) (?:nhất|đa)|(?:không|ko|đừng|chớ) (?:quá|trễ hơn|muộn hơn|sau)|hạn(?: chót)?|deadline)(?:[\s:,]+(?:là|lúc|vào|khoảng|tầm|cỡ|chừng|đến|tới|giờ|mốc))*)[\s:,]*$", re.I)
RE_HAN_SAU = re.compile(r"\s*(?:là\s+)?(?:(?:trễ|chậm|muộn) nhất|(?:trở|đổ) (?:lại|về trước|xuống)|là hạn)(?!\w)", re.I)


def gio_hen(vd, khung):
	"""Phút trong ngày của giờ khách hẹn riêng, đọc từ ghi chú Vận đơn, hoặc None. THUẦN.

	Chỉ nhận giờ NẰM TRONG khung giờ nhận: ghi chú còn có giờ khác (giờ tiệc, giờ gọi). Nhiều giờ thì lấy giờ sớm nhất,
	tin thà sớm còn hơn tới sau bánh. "Trước 16h", "Trễ nhất 16:00" là hạn chót, "trong 2h" là bao lâu, không phải giờ hẹn nên bỏ qua."""
	k = t._khung(khung)
	if not k:
		return None
	ra = []
	for o in ("ghi_chu", "ghi_chu_in"):
		chu = str(vd.get(o) or "")
		for m in RE_GIO_HEN.finditer(chu):
			if m.group(0).rstrip().endswith(":") or RE_HAN_TRUOC.search(chu[:m.start()]) or RE_HAN_SAU.match(chu, m.end()):
				continue
			for gio in (int(m.group(1)), int(m.group(1)) + 12):  # "4g chiều" là 16 giờ
				phut = gio * 60 + int(m.group(2) or 0)
				if k[0] * 60 <= phut <= k[1] * 60:
					ra.append(phut)
					break
	return min(ra) if ra else None


def tin_giao_can_gui(vd, khung, bay_gio):
	"""Tin giao hàng mà Vận đơn này đáng được gửi LÚC NÀY, hoặc "". THUẦN.

	Đọc trạng thái Vận đơn, không chờ ai bấm Bắt đầu giao: đo 20 tới 28/12/2026 nhân viên giao hàng chỉ bấm nút đó
	vài giây trước khi bấm Giao xong, còn BE, Grab, Lalamove đặt xe ngoài app nên không có lượt Gọi xe nào."""
	if vd.get("la_dieu_chuyen") or str(vd.get("ngay_giao") or "")[:10] != bay_gio.strftime("%Y-%m-%d"):
		return ""
	tu, den = t._khung(khung) or KHUNG_MAC_DINH
	phut = bay_gio.hour * 60 + bay_gio.minute
	if phut > den * 60 + PHUT_SAU_KHUNG:
		return ""
	tt, diem = vd.get("trang_thai"), vd.get("diem_pickup")
	if tt == "Chờ khách lấy":
		return "san_sang" if diem and phut >= tu * 60 else ""
	if tt != "Đang giao" or diem or phut < tu * 60 - PHUT_TRUOC_GIAO:
		return ""
	if vd.get("kenh") in KENH_HANG_XE:
		return "goi_xe"
	# Nhân viên của tiệm nhận cả chuyến một lúc: khách hẹn 16h không nhận tin từ 13h (anh Việt chọn trên thẻ 01/01/2027).
	hen = gio_hen(vd, khung)
	if hen is not None and phut < hen - PHUT_TRUOC_GIAO:
		return ""
	return "dang_giao" if vd.get("shipper") else ""


# ---------------------------------------------------------------- mời đánh giá Google

TU_KHEN = ("ngon", "ngon qua", "thich lam", "rat thich", "tuyet", "tuyet voi", "hai long", "xuat sac", "dep qua",
	"qua dep", "cam on tiem", "thank", "love", "delicious", "great", "perfect", "yeu", "10 diem", "dinh")
NGAY_KHOA_PHAN_NAN = 7
NGAY_GIUA_HAI_LAN_MOI = 90


def co_phan_nan(ds_chu):
	"""Có tin khiếu nại, đòi hoàn tiền hay huỷ đơn trong các tin này. THUẦN."""
	for x in ds_chu or []:
		n = t.nhom_quan_trong(x, "")
		if "khieu_nai" in n or "hoan_tien" in n:
			return True
	return False


def co_khen(ds_chu):
	for x in ds_chu or []:
		s = t.bo_dau(x)
		if "khong ngon" in s or "chua ngon" in s:
			continue
		if t._co_tu(s, TU_KHEN):
			return True
	return False


def quyet_danh_gia(phan_nan, ngay_tu_lan_moi_truoc, co_link):
	"""(được mời, câu lý do khi không được). THUẦN.
	ngay_tu_lan_moi_truoc: số ngày từ lần mời gần nhất của khách này, None nếu chưa mời."""
	if phan_nan:
		return 0, ("Khách có tin khiếu nại, hoàn tiền hoặc huỷ đơn trong %d ngày qua: chưa mời đánh giá. "
			"Xử lý xong và chờ khách vui lòng đã." % NGAY_KHOA_PHAN_NAN)
	if ngay_tu_lan_moi_truoc is not None and ngay_tu_lan_moi_truoc < NGAY_GIUA_HAI_LAN_MOI:
		return 0, "Khách đã được mời đánh giá %d ngày trước. Mỗi khách mời tối đa một lần mỗi %d ngày." % (
			ngay_tu_lan_moi_truoc, NGAY_GIUA_HAI_LAN_MOI)
	if not co_link:
		return 0, ("Chưa khai link đánh giá Google của cửa hàng nào. Quản lý Sales khai ở Cài đặt trợ lý, "
			"tin Mời đánh giá Google.")
	return 1, ""
