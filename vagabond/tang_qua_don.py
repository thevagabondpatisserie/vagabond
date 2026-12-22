# -*- coding: utf-8 -*-
"""Nút "Lên đơn tặng": từ một phiếu tặng quà ra một đơn giao trên Pancake.

Anh Việt đặt bài 02/12/2026 (#644), nguyên văn:

    "quy trình phải là nhân viên liên hệ khách, xác nhận ngày giờ tặng bánh,
    khách confirm, phải làm thêm nút Lên đơn tặng, lên đơn trên Pancake, tự
    trừ bánh trên bảng kiểm bánh hoặc lên thành kế hoạch sản xuất cho đủ hàng
    (sản xuất chung với hàng bán)"

Vì sao đi qua Pancake chứ không lập thẳng hoá đơn trên app
----------------------------------------------------------
Bảng kiểm bánh, kế hoạch sản xuất và vận đơn của tiệm đều đọc đơn Pancake.
Đơn tặng nằm ngoài Pancake thì bếp không thấy, bánh không được trừ, và ngày
giao quà trùng ngày cao điểm là thiếu hàng bán. Lên đơn ở Pancake thì đơn
tặng đi CHUNG một đường với đơn bán, không ai phải nhớ cộng tay.

Ba hàng rào của tệp này
-----------------------
1. ĐỦ ĐIỀU KIỆN MỚI LÊN ĐƠN. `thieu_de_len_don` trả hết mọi chỗ thiếu trong
   một lần, để người trực sửa một lượt chứ không sửa xong cái này mới lòi ra
   cái kia. Màn hình dùng đúng danh sách này để tô nút, máy chủ soi lại một
   lần nữa SAU khi khoá phiếu.

2. MỘT PHIẾU MỘT ĐƠN. Trước khi gọi Pancake, phiếu được đóng dấu "Đang gửi"
   và commit. Pancake nhận đơn mà phản hồi rơi giữa đường thì dấu đó còn
   nguyên: lần bấm sau KHÔNG gửi lại, mà đi tìm đơn theo mã phiếu nằm trong
   ghi chú. Tìm thấy thì gắn vào, tìm không thấy mới cho gửi lại.

3. KHÔNG HAI CHỨNG TỪ CHO MỘT MÓN QUÀ. Phiếu đã có hoá đơn quà lập tay thì
   không lên đơn; phiếu đã lên đơn thì `qua_tang_hoa_don.loi_phieu` chặn
   hoá đơn lập tay. Nút "Xuất hoá đơn quà tặng" vẫn giữ (anh Việt 02/12/2026:
   tặng lẻ hằng ngày vẫn cần), chỉ là hai đường không chạy trên cùng một phiếu.

Đơn về app theo nhịp đồng bộ thường lệ. Phương thức Hàng tặng và việc giám
đốc duyệt vẫn đi theo `hang_tang.py`, tệp này KHÔNG đụng đường ghi sổ.
"""

import re

from vagabond import cua_don, phuong_giao

# ------------------------------------------------------------ phần thuần

TT_DON_DANG_GUI = "Dang gui"
TT_DON_DA_LEN = "Da len"
TT_DON = ("", TT_DON_DANG_GUI, TT_DON_DA_LEN)

TT_DOT_CHAY = "Dang chay"
TT_DOT_DONG = "Da dong"
TT_XAC_NHAN = "Khach xac nhan"
TT_DA_TANG = "Da tang"
TT_DANG_XU_LY = "Dang xu ly"
TT_CHUA_TANG = "Chua tang"

# Khung giờ giao, cùng dạng chữ với trang đặt bánh (`don_web.khung_gio`):
# khung hai tiếng, ghi "13h - 15h". Sáu khung nên màn hình dùng hàng chip.
GIO_BAT_DAU = (9, 11, 13, 15, 17, 19)


def ten_khung(gio):
	return "%dh - %dh" % (int(gio), int(gio) + 2)


KHUNG_GIO = tuple(ten_khung(g) for g in GIO_BAT_DAU)

DIA_CHI_TOI_THIEU = 8


def so_goi(p):
	"""Số shipper gọi: số người nhận thay nếu có, không thì số của khách. THUẦN."""
	p = p or {}
	return str(p.get("sdt_nhan") or p.get("sdt_khach") or "").strip()


def ngay_iso(v):
	"""'2026-12-16' từ ngày dạng chuỗi hay date; không đọc được thì ''. THUẦN."""
	m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", str(v or ""))
	return m.group(0) if m else ""


def dot_dang_chay(tt):
	"""Đợt còn cho lên đơn, xuất quà không. THUẦN. MỘT nguồn cho mọi nơi.

	v714 (anh Việt 04/12/2026): "cứ tạo thì đợt nó sẽ lên luôn". Đợt mở ra là
	chạy, chỉ đợt Đã đóng mới dừng. Đợt cũ còn ghi Nháp tính như Đang chạy.
	"""
	return str(tt or "").strip() != TT_DOT_DONG


DIP_KHONG_TANG = ("Mon moi",)


def dot_la_tang(dip):
	"""Đợt này có phải đợt TẶNG không. THUẦN.

	v914 (Codex #875 P1): đợt Món mới là Sales chào khách mua, khách trả tiền. Đơn của khách phải đi luồng đơn
	bán, giữ công nợ phải thu. Ba đường của đơn tặng (nút Lên đơn tặng, gắn Hàng tặng cho hoá đơn nháp khi đơn
	về, hoá đơn quà tặng tay) đều hỏi hàm này, để không đường nào gạt tiền khách mua sang chi phí biếu tặng.
	"""
	return str(dip or "").strip() not in DIP_KHONG_TANG


LOI_KHONG_TANG = ("Phiếu %s thuộc đợt Món mới: khách mua, không phải quà tặng. Lên đơn bán cho khách ở "
	"Chat tư vấn khách (thẻ Tạo đơn), không lên đơn tặng.")


def dia_chi_giao(p):
	"""Địa chỉ gửi Pancake: ô địa chỉ, nối tên phường nếu đã chọn. THUẦN.

	Cùng luật nối phường với trang đặt bánh (`phuong_giao.dia_chi_co_phuong`).
	"""
	p = p or {}
	dc = str(p.get("dia_chi") or "").strip()
	ph = phuong_giao.tim(p.get("phuong"))
	return phuong_giao.dia_chi_co_phuong(dc, ph) if ph else dc


def thieu_de_len_don(p, dot_trang_thai, hom_nay):
	"""Phiếu còn thiếu gì thì chưa lên đơn được. THUẦN. Rỗng là đủ.

	`p` là tự điển các ô của phiếu, `hom_nay` dạng 'YYYY-MM-DD'.
	"""
	p = p or {}
	ra = []
	if int(p.get("huy") or 0):
		return ["Phiếu đã huỷ nên không lên đơn được."]
	if str(p.get("don_pancake") or "").strip():
		return ["Phiếu này đã lên đơn %s rồi. Một phiếu chỉ lên một đơn."
			% p.get("don_pancake")]
	if str(p.get("hoa_don") or "").strip():
		return ["Phiếu này đã xuất hoá đơn quà tặng %s nên không lên đơn nữa, "
			"tránh hai chứng từ cho một món quà." % p.get("hoa_don")]
	# Codex #645 P2: ô hoa_don trên phiếu chỉ được đóng dấu lúc hoá đơn GHI SỔ. Hoá đơn quà tặng còn nháp
	# thì ô đó rỗng, phiếu vẫn lên đơn được, rồi chính hoá đơn nháp kia không lưu, không ghi sổ được nữa.
	if str(p.get("hoa_don_nhap") or "").strip():
		return ["Phiếu này đang có hoá đơn quà tặng nháp %s. Một món quà chỉ đi một đường: xoá hoá đơn "
			"nháp đó rồi lên đơn, hoặc ghi sổ hoá đơn đó và không lên đơn." % p.get("hoa_don_nhap")]
	if str(p.get("tt_tang") or "") == TT_DA_TANG:
		return ["Phiếu đang ở trạng thái Đã tặng nên không lên đơn được."]

	# v714 (anh Việt 04/12/2026): bỏ bước xác nhận đợt và bước xác nhận khách. Bấm lên đơn là khách đã
	# chốt; lên đơn xong phiếu tự ghi Khách đã xác nhận (`_gan_don`).
	if not dot_dang_chay(dot_trang_thai):
		ra.append("Đợt đã đóng nên không lên đơn được nữa.")
	ngay = ngay_iso(p.get("ngay_giao"))
	if not ngay:
		ra.append("Chưa có Ngày giao.")
	elif ngay_iso(hom_nay) and ngay < ngay_iso(hom_nay):
		ra.append("Ngày giao đã qua. Chọn lại Ngày giao.")
	if str(p.get("khung_gio") or "").strip() not in KHUNG_GIO:
		ra.append("Chưa chọn Khung giờ.")
	# Soát ô địa chỉ, không soát chuỗi đã nối phường: chọn phường mà quên số nhà vẫn là thiếu địa chỉ.
	if not int(p.get("nhan_tai_quay") or 0) and len(str(p.get("dia_chi") or "").strip()) < DIA_CHI_TOI_THIEU:
		ra.append("Chưa có Địa chỉ giao. Khách ghé lấy thì bật Nhận tại quầy.")
	if not so_goi(p):
		ra.append("Chưa có số điện thoại nào để gọi khi giao.")
	if not [m for m in (p.get("mon") or []) if (m or {}).get("mon") and int((m or {}).get("so_luong") or 0) > 0]:
		ra.append("Chưa có món quà.")
	return ra


def gop_mon(mon):
	"""[{mon, so_luong}] gộp theo mã, giữ thứ tự gặp đầu. THUẦN."""
	gom, thu_tu = {}, []
	for m in (mon or []):
		ma = str((m or {}).get("mon") or "").strip()
		try:
			sl = int((m or {}).get("so_luong") or 0)
		except (TypeError, ValueError):
			sl = 0
		if not ma or sl < 1:
			continue
		if ma not in gom:
			thu_tu.append(ma)
		gom[ma] = gom.get(ma, 0) + sl
	return [(ma, gom[ma]) for ma in thu_tu]


def dau_phieu(ma_phieu):
	"""Dấu nhận diện nằm trong ghi chú đơn. THUẦN.

	Đây là thứ lần bấm sau dùng để tìm lại đơn khi phản hồi của Pancake bị
	mất, nên phải là MỘT hàm cho cả chỗ viết lẫn chỗ tìm.
	"""
	return "[Phiếu tặng %s]" % str(ma_phieu or "").strip()


def ghi_chu_don(p, ten_dot):
	"""Ghi chú nội bộ của đơn trên Pancake. THUẦN."""
	p = p or {}
	dong = [
		"ĐƠN TẶNG KHÁCH VIP, không thu tiền. %s" % dau_phieu(p.get("name")),
		"Đợt: %s" % (ten_dot or p.get("dot") or ""),
		"Khung giờ giao: %s" % (p.get("khung_gio") or ""),
	]
	if int(p.get("nhan_tai_quay") or 0):
		dong.append("Khách ghé lấy tại quầy.")
	if str(p.get("nguoi_nghe_may") or "").strip():
		dong.append("Người nghe máy: %s" % p.get("nguoi_nghe_may"))
	if str(p.get("ghi_chu_van_chuyen") or "").strip():
		dong.append("Giao hàng: %s" % str(p.get("ghi_chu_van_chuyen")).strip())
	return "\n".join(dong)


def moc_giao(p):
	"""'2026-12-16T13:00' giờ Việt Nam từ Ngày giao và Khung giờ; thiếu ngày thì ''. THUẦN."""
	p = p or {}
	ngay = ngay_iso(p.get("ngay_giao"))
	if not ngay:
		return ""
	m = re.match(r"^(\d{1,2})h", str(p.get("khung_gio") or ""))
	return "%sT%02d:00" % (ngay, int(m.group(1)) if m else 0)


def than_don(p, hang, shop_id, ten_dot, loi_chuc="", nguon="", moc_pancake=None):
	"""Thân đơn gửi Pancake. THUẦN.

	`hang` là [{variation_id (UUID đã đổi), quantity}]. Không gửi phí giao:
	quà tặng khách không trả đồng nào, Sales đặt xe như đơn thường.
	`moc_pancake` là mốc giao ĐÃ đổi sang cách Pancake đọc (don_hang._ngay_pancake
	của `moc_giao`), vì Pancake đọc chuỗi giờ như UTC.
	"""
	p = p or {}
	ten = str(p.get("ten_khach") or "").strip()
	sdt = so_goi(p)
	tai_quay = bool(int(p.get("nhan_tai_quay") or 0))
	dia_chi = "" if tai_quay else dia_chi_giao(p)
	body = {
		"shop_id": int(shop_id),
		"bill_full_name": ten,
		"bill_phone_number": sdt,
		"shipping_address": {
			"full_name": ten,
			"phone_number": sdt,
			"address": dia_chi,
			"full_address": dia_chi,
		},
		"items": [{"variation_id": h["variation_id"], "quantity": int(h["quantity"])} for h in (hang or [])],
		"note": ghi_chu_don(p, ten_dot),
		"note_print": str(loi_chuc or "").strip(),
		"partner_fee": 0,
		"shipping_fee": 0,
		"received_at_shop": tai_quay,
		"status": 0,
	}
	if moc_pancake:
		body["estimate_delivery_date"] = moc_pancake
	nguon = str(nguon or "").strip()
	if nguon:
		try:
			body["account"] = int(nguon)
		except ValueError:
			body["account_name"] = nguon
	return body


def tim_don_cua_phieu(ds_don, ma_phieu):
	"""Trong các đơn Pancake đọc về, đơn nào mang dấu của phiếu này. THUẦN.

	Trả (pancake_id, display_id) của đơn KHÔNG bị huỷ đầu tiên, không có thì
	(None, None). Đơn huỷ (status 6, 7) không tính: phiếu được lên đơn lại.
	"""
	dau = dau_phieu(ma_phieu)
	for d in (ds_don or []):
		if not isinstance(d, dict) or dau not in str(d.get("note") or ""):
			continue
		try:
			tt = int(d.get("status") or 0)
		except (TypeError, ValueError):
			tt = 0
		if tt in (6, 7):
			continue
		ma = d.get("id") or d.get("system_id")
		if ma:
			return str(ma), str(d.get("display_id") or ma)
	return None, None


# Sau khi gửi mà chưa rõ kết quả, chờ ít nhất chừng này giây rồi mới tìm lại:
# đơn vừa tạo có thể chưa hiện trong kết quả tìm của Pancake, tìm sớm quá sẽ
# kết luận nhầm là chưa có đơn và gửi thêm đơn thứ hai.
CHO_TIM_GIAY = 60

# Ô KHOÁ sau khi đã lên đơn. Đơn trên Pancake không tự đổi theo phiếu, nên sửa
# các ô này trên phiếu là phiếu nói một đằng, đơn giao một nẻo.
O_KHOA_SAU_DON = (
	("ngay_giao", "Ngày giao"), ("khung_gio", "Khung giờ"),
	("nhan_tai_quay", "Cách nhận"), ("dia_chi", "Địa chỉ"), ("mon", "Món quà"),
	# v715 (Codex #650 P2): phường nối vào địa chỉ gửi Pancake (`dia_chi_giao`), nên khoá cùng địa chỉ.
	("phuong", "Phường giao"),
)


def con_phai_cho(giay_da_qua):
	"""Lần gửi trước còn quá mới để tìm lại chưa. THUẦN. None coi như đã lâu."""
	if giay_da_qua is None:
		return False
	return float(giay_da_qua) < CHO_TIM_GIAY


def doi_sau_len_don(cu, moi):
	"""Tên các ô khoá bị đổi giữa bản cũ và bản mới của một phiếu ĐÃ lên đơn. THUẦN.

	Hai tự điển cùng dạng `_phieu_dict`. Phiếu chưa lên đơn, hay vừa được gỡ
	đơn (đơn huỷ), thì không khoá gì.
	"""
	cu, moi = cu or {}, moi or {}
	don = str(cu.get("don_pancake") or "").strip()
	if not don or str(moi.get("don_pancake") or "").strip() != don:
		return []
	return _o_khoa_doi(cu, moi)


def _o_khoa_doi(cu, moi):
	"""Nhãn các ô trong O_KHOA_SAU_DON khác nhau giữa hai bản của phiếu. THUẦN."""
	ra = []
	for o, nhan in O_KHOA_SAU_DON:
		if o == "mon":
			a, b = gop_mon(cu.get("mon")), gop_mon(moi.get("mon"))
		elif o == "nhan_tai_quay":
			a, b = int(cu.get(o) or 0), int(moi.get(o) or 0)
		elif o == "ngay_giao":
			a, b = ngay_iso(cu.get(o)), ngay_iso(moi.get(o))
		else:
			a, b = str(cu.get(o) or "").strip(), str(moi.get(o) or "").strip()
		if a != b:
			ra.append(nhan)
	return ra


def doi_khi_dang_gui(cu, moi):
	"""Tên các ô bị đổi trong lúc lần lên đơn trước CHƯA RÕ kết quả. THUẦN. (Codex #645 P1)

	Phiếu ở Đang gửi, chưa có mã đơn: Pancake có thể đã nhận đơn với dữ liệu của lần gửi đó. Lần bấm sau
	tìm lại đơn bằng số điện thoại gọi khi giao; số bị đổi thì tìm không ra đơn cũ và hệ thống gửi thêm
	đơn thứ hai. Nên khoá số điện thoại cùng các ô đã khoá sau lên đơn, tới khi lần bấm sau kết luận xong
	(gắn được đơn, hoặc Pancake từ chối, hoặc tìm không thấy và gửi lại). Chính hệ thống đổi trạng thái
	lên đơn (rời Đang gửi) thì không khoá.
	"""
	cu, moi = cu or {}, moi or {}
	if str(cu.get("don_trang_thai") or "") != TT_DON_DANG_GUI or str(cu.get("don_pancake") or "").strip():
		return []
	if str(moi.get("don_trang_thai") or "") != TT_DON_DANG_GUI:
		return []
	ra = _o_khoa_doi(cu, moi)
	if so_goi(cu) != so_goi(moi):
		ra.append("Số điện thoại gọi khi giao")
	return ra


# Trạng thái đơn Pancake coi là đã huỷ (6 huỷ, 7 xoá), cùng nghĩa với lib.PANCAKE_BO_QUA. Ca kiểm chốt trùng.
PANCAKE_HUY = (6, 7)

# Mỗi lần mở danh sách chỉ hỏi Pancake tối đa chừng này đơn, và không hỏi lại một đơn trong chừng này giây.
TRAN_HOI_PANCAKE = 15
NGHI_HOI_GIAY = 600
# Đơn đọc LỖI nghỉ ngắn hơn: đủ để nhường lượt cho phiếu phía sau, mà vẫn sớm được hỏi lại (Codex #645 P2).
NGHI_DOC_LOI_GIAY = 120


def la_don_huy(don):
	"""Đơn Pancake đọc về có phải đơn đã huỷ không. THUẦN. Không đọc được trạng thái thì coi là chưa huỷ."""
	try:
		return int((don or {}).get("status")) in PANCAKE_HUY
	except (TypeError, ValueError):
		return False


def chon_hoi_pancake(phieu, co_hoa_don, vua_hoi, tran=TRAN_HOI_PANCAKE):
	"""Phiếu nào cần hỏi thẳng Pancake xem đơn đã huỷ chưa. THUẦN. (Codex #645 P2)

	Đơn chỉ về thành hoá đơn trên app khi đã giao, nên đơn bị huỷ TRƯỚC khi giao không có hoá đơn nào để
	nhận biết. Hỏi Pancake cho các phiếu đã lên đơn mà chưa có hoá đơn. `vua_hoi` là tập mã phiếu mới hỏi
	gần đây (bỏ qua); lấy tối đa `tran` phiếu theo thứ tự đưa vào, phần còn lại tới lượt ở lần mở sau,
	nên phiếu hỏi không được không chặn phiếu khác.
	"""
	ra = []
	for p in (phieu or []):
		don = str(p.get("don_pancake") or "").strip()
		if not don or not str(p.get("don_pancake_id") or "").strip():
			continue
		if don in (co_hoa_don or ()) or p.get("name") in (vua_hoi or ()):
			continue
		ra.append(p)
		if len(ra) >= int(tran):
			break
	return ra


def buoc_sau_don(si):
	"""Hoá đơn của đơn tặng nói gì về phiếu. THUẦN.

	`si` là tự điển {docstatus, vgb_huy}. Trả một trong:
	  "huy"  đơn đã huỷ, phiếu trở về chờ lên đơn;
	  ""     chưa có gì đổi.

	Hoá đơn trên app chưa giữ dấu "đã giao" của Pancake, nên bước Đã tặng vẫn
	là một lần bấm của người trực trên danh sách. Không đoán từ ghi sổ: ghi sổ
	là việc của kế toán, không nói bánh đã tới tay khách hay chưa.
	"""
	si = si or {}
	if int(si.get("vgb_huy") or 0) or int(si.get("docstatus") or 0) == 2:
		return "huy"
	return ""


# v714 (anh Việt 04/12/2026): "chip đã nhận, đồng bộ tự động từ bên màn vận đơn sang, khi giao thành công".
VD_DA_GIAO = "Đã giao"


def da_nhan(van_don_tt):
	"""Vận đơn của đơn tặng đã giao xong chưa. THUẦN. Đúng chữ trạng thái của màn Vận đơn."""
	return str(van_don_tt or "").strip() == VD_DA_GIAO


# Lý do chọn sẵn của đường Hàng tặng (`hang_tang.LY_DO_SAN`) cho quà đợt: "Quà lễ, Tết, Trung thu cho
# khách thân thiết". Phần điền thêm mang mã phiếu tặng làm bằng chứng cho người duyệt.
MA_LY_DO_TANG = "V2"


def ly_do_them(ma_phieu, ten_khach):
	"""Phần điền thêm của lý do Hàng tặng: phiếu tặng quà và người nhận. THUẦN."""
	ten = " ".join(str(ten_khach or "").split())
	return ("Phiếu tặng quà %s%s" % (str(ma_phieu or "").strip(), (", " + ten) if ten else "")).strip()


def loi_huy_tang(p, vd_tt="", co_hoa_don=""):
	"""Câu chặn nút Huỷ tặng, rỗng là huỷ được. THUẦN.

	`vd_tt` trạng thái vận đơn của đơn tặng, `co_hoa_don` tên hoá đơn bán đã về app (nếu có).
	"""
	p = p or {}
	if int(p.get("huy") or 0):
		return "Phiếu này đã huỷ rồi."
	if str(p.get("tt_tang") or "") == TT_DA_TANG or da_nhan(vd_tt):
		return "Khách đã nhận quà nên không huỷ tặng được nữa."
	if str(co_hoa_don or "").strip():
		return ("Đơn tặng đã về thành hoá đơn %s. Huỷ hoá đơn đó ở màn Bán hàng trước, phiếu sẽ tự trở về "
			"chờ lên đơn." % co_hoa_don)
	if str(p.get("don_trang_thai") or "") == TT_DON_DANG_GUI and not str(p.get("don_pancake") or "").strip():
		return ("Lần lên đơn trước chưa rõ Pancake đã nhận hay chưa. Mở phiếu, bấm Kiểm lại và lên đơn tặng "
			"cho rõ rồi mới huỷ.")
	return ""


# ------------------------------------------------------- phần cần Frappe

import frappe
from frappe.utils import cint, get_datetime, now_datetime, nowdate

DT = "Vagabond Tang Qua VIP"
DT_DOT = "Vagabond Dot Tang Qua"


def _phieu_dict(doc):
	d = {k: doc.get(k) for k in (
		"name", "dot", "huy", "ten_khach", "tt_tang", "tt_lien_he",
		"ngay_giao", "khung_gio", "nhan_tai_quay", "dia_chi",
		"sdt_nhan", "sdt_khach", "nguoi_nghe_may", "ghi_chu_van_chuyen",
		"don_pancake", "don_trang_thai", "hoa_don", "phuong",
	)}
	d["ngay_giao"] = str(d.get("ngay_giao") or "")
	d["mon"] = [{"mon": m.get("mon"), "so_luong": m.get("so_luong")} for m in (doc.get("mon") or [])]
	return d


def _dot(ma_dot):
	return frappe.db.get_value(DT_DOT, ma_dot, ["ten_dot", "trang_thai_dot"], as_dict=True) or {}


def _dip_dot(ma_dot):
	return (frappe.db.get_value(DT_DOT, ma_dot, "dip") or "") if ma_dot else ""


def chan_sua_sau_don(doc):
	"""Gọi từ hook validate của phiếu: đã lên đơn thì không đổi ngày, giờ, địa chỉ, món.

	Đặt ở validate để MỌI đường ghi đều qua (màn app, Desk, nhập hàng loạt).
	"""
	cu = doc.get_doc_before_save() if hasattr(doc, "get_doc_before_save") else None
	if not cu:
		return
	doi = doi_khi_dang_gui(_phieu_dict(cu), _phieu_dict(doc))
	if doi:
		frappe.throw(
			"Lần lên đơn trước chưa rõ Pancake đã nhận hay chưa nên chưa sửa được: %s. Mở lại phiếu, bấm "
			"Kiểm lại và lên đơn tặng (sau lần gửi ít nhất một phút), xong rồi sửa." % ", ".join(doi),
			title="Đang chờ kết quả lên đơn")
	doi = doi_sau_len_don(_phieu_dict(cu), _phieu_dict(doc))
	if doi:
		frappe.throw(
			"Phiếu đã lên đơn %s nên không sửa được: %s. Sửa thẳng trên đơn ở "
			"Pancake; cần đổi hẳn thì huỷ đơn bên bán hàng, phiếu sẽ trở về chờ lên đơn."
			% (doc.get("don_pancake"), ", ".join(doi)),
			title="Phiếu đã lên đơn")


def _hoa_don_nhap(ma_phieu):
	"""Tên hoá đơn quà tặng còn NHÁP gắn với phiếu, không có thì ''."""
	if not ma_phieu:
		return ""
	return frappe.db.get_value("Sales Invoice", {"vgb_phieu_qua": ma_phieu, "docstatus": 0}, "name") or ""


def thieu_cua(doc):
	"""Danh sách chỗ thiếu của một phiếu, cho cả màn hình lẫn cửa lên đơn."""
	p = _phieu_dict(doc)
	p["hoa_don_nhap"] = _hoa_don_nhap(doc.get("name"))
	return thieu_de_len_don(p, _dot(doc.get("dot")).get("trang_thai_dot"), nowdate())


def _tim_tren_pancake(c, k, doc):
	"""Tìm đơn mang dấu của phiếu bằng số điện thoại người nhận. Lỗi mạng thì ném."""
	import requests

	from vagabond.lib import PANCAKE, TIMEOUT

	r = cua_don.qua(requests).get(
		"%s/shops/%s/orders" % (PANCAKE, c.pancake_shop_id),
		params={"api_key": k, "search": so_goi(_phieu_dict(doc)), "page_size": 100},
		timeout=TIMEOUT,
	)
	if r.status_code != 200:
		frappe.throw(
			"Chưa đọc được Pancake để kiểm đơn của phiếu này (mã %s). Chờ một "
			"phút rồi bấm lại, hệ thống chưa gửi đơn nào thêm." % r.status_code)
	du = r.json() or {}
	return tim_don_cua_phieu(du.get("data") or [], doc.name)


def _gan_don(doc, pancake_id, display_id):
	doc.don_pancake = display_id
	doc.don_pancake_id = pancake_id
	doc.don_trang_thai = TT_DON_DA_LEN
	doc.don_luc = now_datetime()
	doc.don_boi = frappe.session.user
	if (doc.tt_tang or "") == TT_CHUA_TANG:
		doc.tt_tang = TT_DANG_XU_LY
	# v714: lên đơn tức là khách đã chốt ngày giờ (anh Việt 04/12/2026, bỏ bước bấm xác nhận riêng).
	doc.tt_lien_he = TT_XAC_NHAN
	doc.save(ignore_permissions=True)
	frappe.db.commit()


@frappe.whitelist(methods=["POST"])
def len_don(ma=None):
	"""Lên đơn tặng cho MỘT phiếu. Bấm lại nhiều lần vẫn chỉ ra một đơn."""
	from vagabond import don_hang, don_web, tang_qua
	from vagabond.lib import cfg, key

	tang_qua._kiem_quyen("lên đơn tặng")
	ma = str(ma or "").strip()
	if not ma or not frappe.db.exists(DT, ma):
		frappe.throw("Không tìm thấy phiếu tặng quà %s." % ma)
	# v914: đợt Món mới là đơn bán, chặn trước mọi bước gửi Pancake (đợt của phiếu không đổi sau khi tạo).
	if not dot_la_tang(_dip_dot(frappe.db.get_value(DT, ma, "dot"))):
		frappe.throw(LOI_KHONG_TANG % ma, title="Đợt Món mới")

	c = cfg()
	k = key(c, "pancake_api_key")
	if not k or not c.pancake_shop_id:
		frappe.throw("Chưa điền khoá Pancake trong Cài đặt nên chưa lên đơn được. Báo quản trị hệ thống.")

	# Khoá phiếu rồi mới đọc trạng thái: hai người bấm cùng lúc thì người sau
	# chờ ở đây, và đọc thấy dấu của người trước.
	frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT, ma)
	doc = frappe.get_doc(DT, ma)

	if (doc.get("don_trang_thai") or "") == TT_DON_DANG_GUI and not (doc.get("don_pancake") or ""):
		# Lần trước đã gửi mà chưa rõ kết quả. Tìm trước, không gửi lại.
		da_qua = None
		if doc.get("don_luc"):
			da_qua = (now_datetime() - get_datetime(doc.don_luc)).total_seconds()
		if con_phai_cho(da_qua):
			frappe.throw(
				"Lần gửi trước mới cách đây chưa tới một phút, Pancake có thể chưa "
				"hiện đơn. Chờ một phút rồi bấm lại.", title="Chờ một phút")
		pid, did = _tim_tren_pancake(c, k, doc)
		if pid:
			_gan_don(doc, pid, did)
			return {"ok": 1, "ma_don": did, "tim_lai": 1,
				"loi_nhan": "Lần gửi trước đã vào Pancake, đơn %s. Hệ thống đã gắn vào phiếu." % did}
		doc.don_trang_thai = ""

	thieu = thieu_cua(doc)
	if thieu:
		frappe.throw("<br>".join("- " + x for x in thieu), title="Chưa lên đơn được")

	hang = []
	for ma_mon, sl in gop_mon(_phieu_dict(doc)["mon"]):
		vid = don_hang._uuid_tu_ma(c, k, ma_mon)
		if not vid:
			frappe.throw(
				"Món %s chưa có trên Pancake nên chưa lên đơn được. Mở Danh mục, "
				"đẩy món sang Pancake rồi bấm lại." % ma_mon)
		hang.append({"variation_id": vid, "quantity": sl})

	body = than_don(
		_phieu_dict(doc), hang, c.pancake_shop_id, _dot(doc.dot).get("ten_dot"),
		loi_chuc=tang_qua.loi_chuc_in(doc.as_dict()),
		nguon=c.get("pancake_order_source_id"),
		moc_pancake=don_hang._ngay_pancake(moc_giao(_phieu_dict(doc))))

	# Đóng dấu và commit TRƯỚC khi gọi ra ngoài. Mất phản hồi thì dấu còn.
	doc.don_trang_thai = TT_DON_DANG_GUI
	doc.don_luc = now_datetime()
	doc.don_boi = frappe.session.user
	doc.save(ignore_permissions=True)
	frappe.db.commit()

	ma_http, du_lieu, loi_mang = don_hang._gui_pancake(c.pancake_shop_id, k, body, "don tang %s" % ma)
	kq = don_web.phan_loai_pancake(ma_http, du_lieu, loi_mang)

	doc = frappe.get_doc(DT, ma)
	if kq["ket_qua"] == "da_nhan":
		_gan_don(doc, kq["pancake_id"], kq["pancake_display_id"])
		return {"ok": 1, "ma_don": kq["pancake_display_id"],
			"loi_nhan": cua_don.chu("Đã lên đơn %s trên Pancake. Đơn về app theo nhịp đồng bộ, "
				"hệ thống tự gắn Hàng tặng và gửi giám đốc duyệt.", kq["pancake_display_id"]) % kq["pancake_display_id"]}
	if kq["ket_qua"] == "tu_choi":
		doc.don_trang_thai = ""
		doc.save(ignore_permissions=True)
		frappe.db.commit()
		if cua_don.bat():
			frappe.throw("%s Chưa có đơn nào được tạo." % ((du_lieu or {}).get("message") or "ERP không nhận đơn này."), title="Chưa lên được đơn")
		frappe.throw(
			"Pancake không nhận đơn này (mã %s). Chưa có đơn nào được tạo. Kiểm "
			"lại địa chỉ, số điện thoại rồi bấm lại; vẫn lỗi thì báo quản trị hệ thống." % ma_http,
			title="Chưa lên được đơn")
	# cho_doi_soat: giữ dấu Đang gửi.
	return {"ok": 0, "cho": 1,
		"loi_nhan": "Chưa rõ đơn đã được nhận hay chưa. Chờ một phút rồi bấm "
			"Lên đơn tặng lần nữa: hệ thống sẽ tìm đơn trước, không tạo đơn thứ hai."}


def _doc_don_pancake(c, k, pid):
	"""Đọc một đơn Pancake theo mã hệ thống. Lỗi mạng hay mã khác 200 thì trả None (lần sau hỏi lại)."""
	import requests

	from vagabond.lib import PANCAKE, TIMEOUT

	try:
		r = cua_don.qua(requests).get("%s/shops/%s/orders/%s" % (PANCAKE, c.pancake_shop_id, pid), params={"api_key": k}, timeout=TIMEOUT)
		if r.status_code != 200:
			return None
		return (r.json() or {}).get("data") or None
	except Exception:
		return None


def _khoa_vua_hoi(ma_phieu):
	return "vgb_tang_qua_hoi_pancake:%s" % ma_phieu


def _hoi_don_huy(phieu, co_hoa_don):
	"""Tập mã phiếu có đơn đã huỷ trên Pancake, hỏi cho phiếu đã lên đơn mà chưa có hoá đơn.

	Chỉ ĐỌC Pancake. Mỗi lần tối đa TRAN_HOI_PANCAKE đơn và dừng sau khoảng 8 giây; đơn đã hỏi được đánh
	dấu trong bộ nhớ đệm NGHI_HOI_GIAY giây (đơn đọc lỗi: NGHI_DOC_LOI_GIAY giây) để lần mở sau hỏi tới các đơn
	còn lại. Thiếu khoá Pancake thì
	bỏ qua, không báo lỗi: màn danh sách vẫn mở bình thường.
	"""
	import time

	from vagabond.lib import cfg, key

	c = cfg()
	k = key(c, "pancake_api_key")
	if not k or not c.pancake_shop_id:
		return set()
	dem = frappe.cache()
	vua_hoi = set(p["name"] for p in phieu if dem.get_value(_khoa_vua_hoi(p["name"])))
	ra, bat_dau = set(), time.monotonic()
	for p in chon_hoi_pancake(phieu, co_hoa_don, vua_hoi):
		if time.monotonic() - bat_dau > 8:
			break
		don = _doc_don_pancake(c, k, p["don_pancake_id"])
		# Đọc lỗi cũng đánh dấu, với hạn ngắn: không thì 15 đơn đầu đọc lỗi mãi sẽ chiếm hết mọi lượt.
		dem.set_value(_khoa_vua_hoi(p["name"]), 1, expires_in_sec=NGHI_HOI_GIAY if don is not None else NGHI_DOC_LOI_GIAY)
		if don is None:
			continue
		if la_don_huy(don):
			ra.add(p["name"])
	return ra


@frappe.whitelist(methods=["POST"])
def cap_nhat_tu_don(dot=None):
	"""Màn danh sách gọi khi mở: cập nhật phiếu của MỘT đợt theo đơn, vận đơn và hoá đơn."""
	from vagabond import tang_qua

	tang_qua._kiem_quyen()
	ma_dot = str(dot or "").strip()
	if not ma_dot:
		return {"doi": 0}
	return _cap_nhat_dot(ma_dot)


def dong_bo_moi_gio():
	"""Lịch mỗi giờ: cập nhật mọi đợt còn chạy, để chip Đã nhận và Hàng tặng không phải chờ ai mở màn."""
	for d in frappe.get_all(DT_DOT, filters={"trang_thai_dot": ["!=", TT_DOT_DONG]}, pluck="name"):
		try:
			_cap_nhat_dot(d)
		except Exception:
			frappe.db.rollback()
			frappe.log_error(title="Vagabond: cập nhật đơn tặng theo giờ lỗi", message=frappe.get_traceback())


def _cap_nhat_dot(ma_dot):
	"""Ba việc cho các phiếu đã lên đơn trong đợt, đọc SAU khoá từng phiếu:

	1. Đơn huỷ (hoá đơn huỷ, hoặc Pancake báo huỷ khi chưa có hoá đơn): phiếu trở về chờ lên đơn.
	2. Vận đơn Đã giao: phiếu sang Đã tặng, chip Đã nhận (anh Việt 04/12/2026).
	3. Hoá đơn nháp của đơn tặng chưa mang Hàng tặng: gắn Hàng tặng, lý do mang mã phiếu, để vào hàng
	   chờ giám đốc duyệt. KHÔNG ghi sổ ở đây: ghi sổ và hoá đơn điện tử chỉ chạy sau khi giám đốc bấm
	   Duyệt (`hang_tang.duyet`), như mọi đơn Hàng tặng.

	v914: đợt Món mới không phải đợt tặng, bỏ qua cả đợt: không gắn Hàng tặng cho hoá đơn của khách mua.
	"""
	if not dot_la_tang(_dip_dot(ma_dot)):
		return {"doi": 0, "gan_tang": 0}
	phieu = frappe.get_all(
		DT, filters={"dot": ma_dot, "huy": 0, "don_trang_thai": TT_DON_DA_LEN},
		fields=["name", "ten_khach", "tt_tang", "don_pancake", "don_pancake_id"],
		order_by="don_luc asc", limit_page_length=0)
	ma_don = [p["don_pancake"] for p in phieu if p.get("don_pancake")]
	if not ma_don:
		return {"doi": 0, "gan_tang": 0}
	si = {}
	for s in frappe.get_all(
		"Sales Invoice", filters={"custom_pancake_display_id": ["in", ma_don]},
		fields=["name", "custom_pancake_display_id", "docstatus", "vgb_huy", "vgb_pt_thanh_toan"],
		order_by="docstatus asc", limit_page_length=0):
		k = str(s["custom_pancake_display_id"])
		# Một đơn có thể có tờ huỷ cũ và tờ mới: giữ tờ còn sống.
		if k not in si or buoc_sau_don(si[k]) == "huy":
			si[k] = s
	pid = [p["don_pancake_id"] for p in phieu if p.get("don_pancake_id")]
	vd = {}
	if pid:
		for v in frappe.get_all("Van Don", filters={"pancake_id": ["in", pid]},
				fields=["pancake_id", "trang_thai"], limit_page_length=0):
			k = str(v.get("pancake_id") or "")
			if k and (da_nhan(v.get("trang_thai")) or k not in vd):
				vd[k] = v.get("trang_thai")
	chua_tang = [p for p in phieu if (p.get("tt_tang") or "") != TT_DA_TANG]
	huy_pancake = _hoi_don_huy(chua_tang, set(si))
	doi = gan = 0
	for p in phieu:
		s = si.get(str(p.get("don_pancake") or ""))
		buoc = buoc_sau_don(s)
		if not buoc and p["name"] in huy_pancake:
			buoc = "huy"
		nhan = da_nhan(vd.get(str(p.get("don_pancake_id") or "")))
		can_tang = bool(s) and not buoc and int(s.get("docstatus") or 0) == 0 \
			and str(s.get("vgb_pt_thanh_toan") or "") != "Hàng tặng"
		da_tang = (p.get("tt_tang") or "") == TT_DA_TANG
		# Phiếu đã nhận thì đơn huỷ không kéo lùi: khỏi khoá, khỏi đọc lại.
		if not (buoc == "huy" and not da_tang) and not (nhan and not da_tang) and not can_tang:
			continue
		frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT, p["name"])
		doc = frappe.get_doc(DT, p["name"])
		if (doc.get("don_trang_thai") or "") != TT_DON_DA_LEN or cint(doc.huy):
			continue
		# Đọc lại SAU khoá: phiếu đã được gỡ đơn rồi lên đơn khác trong lúc chờ thì kết luận trên thuộc đơn cũ.
		if str(doc.get("don_pancake") or "") != str(p.get("don_pancake") or ""):
			continue
		if buoc == "huy":
			if (doc.tt_tang or "") == TT_DA_TANG:
				continue
			doc.ghi_chu = ((doc.ghi_chu or "") + "\nĐơn %s đã huỷ, phiếu trở về chờ lên đơn." % doc.don_pancake).strip()
			doc.don_pancake = ""
			doc.don_pancake_id = ""
			doc.don_trang_thai = ""
			doc.tt_tang = TT_CHUA_TANG
			doc.save(ignore_permissions=True)
			doi += 1
			continue
		if nhan and (doc.tt_tang or "") != TT_DA_TANG:
			doc.tt_tang = TT_DA_TANG
			doc.save(ignore_permissions=True)
			doi += 1
		if can_tang and _gan_hang_tang(s["name"], doc):
			gan += 1
	if doi or gan:
		frappe.db.commit()
	return {"doi": doi, "gan_tang": gan}


def _gan_hang_tang(ten_si, doc):
	"""Gắn Hàng tặng cho hoá đơn nháp của đơn tặng. Lỗi thì ghi nhật ký và để Sales chọn tay như cũ.

	Lùi về điểm lưu riêng khi lỗi để phần cập nhật phiếu trước đó không mất theo.
	"""
	from vagabond import hang_tang

	frappe.db.savepoint("vgb_gan_tang")
	try:
		si = frappe.get_doc("Sales Invoice", ten_si)
		frappe.db.sql("select name from `tabSales Invoice` where name=%s for update", ten_si)
		si.reload()
		if cint(si.docstatus) != 0 or cint(si.get("vgb_huy")) or hang_tang.la_don_tang(si):
			return False
		hang_tang.dat_hang_tang(si, MA_LY_DO_TANG, ly_do_them(doc.name, doc.ten_khach))
		return True
	except Exception:
		frappe.db.rollback(save_point="vgb_gan_tang")
		frappe.log_error(title="Vagabond: tự gắn Hàng tặng cho đơn tặng lỗi",
			message="Phiếu %s, hoá đơn %s\n%s" % (doc.name, ten_si, frappe.get_traceback()))
		return False


@frappe.whitelist(methods=["POST"])
def huy_tang(ma=None, ly_do=None):
	"""Nút Huỷ tặng trên danh sách. Phiếu đã lên đơn mà khách chưa nhận thì huỷ luôn đơn trên Pancake.

	Thứ tự: khoá phiếu, soát điều kiện, huỷ đơn Pancake và ĐỌC LẠI cho chắc đơn đã huỷ, rồi mới đánh dấu
	phiếu huỷ. Pancake không nhận lệnh huỷ thì phiếu giữ nguyên, câu lỗi nói làm gì tiếp.
	"""
	from vagabond import tang_qua

	tang_qua._kiem_quyen("huỷ tặng")
	ma = str(ma or "").strip()
	ly_do = " ".join(str(ly_do or "").split())
	if len(ly_do) < 3:
		frappe.throw("Ghi lý do huỷ tặng, ví dụ: khách đi nước ngoài, khách từ chối quà.", title="Chưa huỷ")
	if not ma or not frappe.db.exists(DT, ma):
		frappe.throw("Không tìm thấy phiếu tặng quà %s." % ma)
	frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT, ma)
	doc = frappe.get_doc(DT, ma)
	pid = str(doc.get("don_pancake_id") or "").strip()
	vd_tt = frappe.db.get_value("Van Don", {"pancake_id": pid}, "trang_thai") if pid else ""
	co_hd = ""
	if doc.get("don_pancake"):
		co_hd = frappe.db.get_value("Sales Invoice", {
			"custom_pancake_display_id": doc.don_pancake, "docstatus": ["<", 2], "vgb_huy": 0}, "name") or ""
	loi = loi_huy_tang(_phieu_dict(doc), vd_tt, co_hd)
	if loi:
		frappe.throw(loi, title="Chưa huỷ tặng")
	da_huy_don = ""
	if pid:
		_huy_don_pancake(pid, doc.get("don_pancake"))
		da_huy_don = doc.get("don_pancake")
		doc.don_pancake = ""
		doc.don_pancake_id = ""
		doc.don_trang_thai = ""
	doc.huy = 1
	doc.ly_do_huy = ly_do
	if da_huy_don:
		doc.ghi_chu = ((doc.ghi_chu or "") + "\nĐã huỷ đơn %s trên Pancake khi huỷ tặng." % da_huy_don).strip()
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	return {"ok": 1, "loi_nhan": ("Đã huỷ tặng và huỷ đơn %s trên Pancake." % da_huy_don) if da_huy_don
		else "Đã huỷ tặng."}


def _huy_don_pancake(pid, ma_hien):
	"""Đổi đơn sang Đã huỷ trên Pancake rồi đọc lại. Không chắc đã huỷ thì ném lỗi, phiếu giữ nguyên."""
	import requests

	from vagabond.lib import PANCAKE, TIMEOUT, cfg, key

	c = cfg()
	k = key(c, "pancake_api_key")
	if not k or not c.pancake_shop_id:
		frappe.throw("Chưa điền khoá Pancake trong Cài đặt nên chưa huỷ được đơn. Báo quản trị hệ thống.")
	don = _doc_don_pancake(c, k, pid)
	if don is not None and la_don_huy(don):
		return
	try:
		r = cua_don.qua(requests).put("%s/shops/%s/orders/%s" % (PANCAKE, c.pancake_shop_id, pid), params={"api_key": k},
			json={"status": PANCAKE_HUY[0]}, timeout=TIMEOUT)
		ma_http = r.status_code
	except Exception:
		ma_http = 0
	don = _doc_don_pancake(c, k, pid)
	if don is None or not la_don_huy(don):
		frappe.throw(cua_don.chu(
			"Chưa huỷ được đơn %s trên Pancake (mã %s). Phiếu vẫn giữ nguyên. Huỷ đơn đó trên Pancake rồi "
			"bấm Huỷ tặng lại.", pid) % (ma_hien or pid, ma_http or "mạng"), title="Chưa huỷ tặng")
