# -*- coding: utf-8 -*-
"""#420 v579: phần thuần của đối soát vendor: xem trước, nối hoá đơn, tiền về.

Ba lớp không gộp làm một (thiết kế đã duyệt 03/10/2026):
  đủ nguồn   tệp đọc đủ dòng, khớp tổng in trên tệp (xem_truoc)
  khớp tiền  tiền vendor trả đã thấy trên sao kê ngân hàng (khop_ngan_hang)
  đủ chứng từ từng đơn của vendor đã nối đúng hoá đơn bán / chuyến đã nối
             hoá đơn mua (khop_hoa_don)
Anh Việt 06/10/2026 chốt: kế toán bấm nhận thì CHỈ LƯU VÀ ĐỐI CHIẾU. Không
lập phiếu, không bút toán phí. Mọi hàm ở đây chỉ trả kết quả để hiển thị.
"""

# phần thuần
import hashlib
import json
import re
from datetime import date
from itertools import combinations

from vagabond.doi_soat_nguon import LoiNguon, chuan_dong
from vagabond.ma_don_chat import MAU_SO_DON

NHOM_TEN = {"ban": "Tiền bán", "chuyen": "Chuyến đi", "the": "Thẻ tín dụng", "tong_hop": "Tổng hợp"}
TEN_NHOM = {v: k for k, v in NHOM_TEN.items()}


def _bam(du_lieu):
	return hashlib.sha256(json.dumps(du_lieu, ensure_ascii=False, sort_keys=True,
		separators=(",", ":")).encode("utf-8")).hexdigest()


def khoa(cong_ty, vendor, tai_khoan, ma_su_kien):
	"""Cùng công thức với doi_soat_nguon.chuan_dong để hai lớp không lệch nhau."""
	return _bam(dict(cong_ty=cong_ty, vendor=vendor, merchant=tai_khoan, tien_te="VND", ma_su_kien=ma_su_kien))


# Codex #450: mọi trường làm đổi kết quả đối chiếu (số hoá đơn, chuyến giao hàng,
# ngày tiền về, thuế) đều nằm trong dấu nội dung; vendor sửa một trong số đó thì
# là "nội dung khác", không bị coi là trùng rồi bỏ qua.
_TRUONG_NOI_DUNG = ("ma_su_kien", "loai", "ngay", "ma_don", "ma_can_cu", "tien_hang", "giam_gia", "phi",
	"dieu_chinh", "thuc_nhan", "hoa_don", "giao_hang", "ngay_tien_ve", "thue", "mo_ta")
# Codex #450 vòng 13: mo_ta mang phân loại thanh toán (Grab "tiền mặt" hay
# "thẻ/ví"), _tien_ve đọc nó để chặn tự nhận tiền về. Vendor sửa phân loại mà
# dấu không đổi thì bản sửa bị coi là trùng, giữ dòng cũ sai.


CAN_DOC_LAI = ("Lỗi tệp", "Cần xử lý")


def doc_lai_duoc(trang_thai):
	"""Codex #446 H4: tải lại đúng tệp đã nhận thì dừng ở mã băm, TRỪ nguồn
	đang lỗi hoặc cần xử lý: cho đọc lại để gỡ được sau khi sửa mẫu."""
	return trang_thai in CAN_DOC_LAI


def dau_noi_dung(dong):
	# giao_hang: False và thiếu khoá là như nhau, để dòng cũ không chuyến giao hàng
	# không đổi dấu chỉ vì bộ đọc thêm khoá.
	return _bam({k: (bool(dong.get(k)) if k == "giao_hang" else dong.get(k, "")) for k in _TRUONG_NOI_DUNG})


def xem_truoc(kq, cong_ty, da_nhan=None):
	"""Phân mọi dòng của một tệp thành mới / đã có / lỗi. Không ghi gì.

	da_nhan là {khoá: dấu nội dung} máy chủ đọc từ cơ sở dữ liệu. Dòng tiền
	bán còn đi qua hợp đồng chuan_dong của Codex (#422) để giữ đúng các luật
	đã review: phương trình tiền, dấu bán/hoàn, căn cứ điều chỉnh, trong kỳ.
	Một mã sự kiện xuất hiện hai lần trong cùng tệp thì cả nhóm thành lỗi.
	"""
	da_nhan = dict(da_nhan or {})
	vendor, tk = kq["vendor"], kq["tai_khoan"]
	nguon_codex = dict(cong_ty=cong_ty, vendor=vendor, merchant=tk or "-", tien_te="VND",
		tu_ngay=kq["tu_ngay"], den_ngay=kq["den_ngay"], dinh_dang="chuan")
	dem = {}
	for d in kq["dong"]:
		dem[d["ma_su_kien"]] = dem.get(d["ma_su_kien"], 0) + 1
	ra = []
	for vi_tri, d in enumerate(kq["dong"], 1):
		d = dict(d)
		d["khoa"] = khoa(cong_ty, vendor, tk or "-", d["ma_su_kien"])
		d["dau_noi_dung"] = dau_noi_dung(d)
		try:
			if not d["ma_su_kien"]:
				raise LoiNguon("Thiếu mã sự kiện.")
			if not tk:
				# Codex #446 F3: khoá sự kiện gồm tài khoản nguồn. Chưa rõ tài
				# khoản (một tệp lẫn nhiều tài khoản) mà vẫn ghi thì lúc tải lại
				# tệp đã tách, cùng sự kiện ra khoá khác và bị nhận hai lần.
				raise LoiNguon("Chưa xác định tài khoản nguồn của tệp; tách tệp theo tài khoản rồi tải lại.")
			if dem[d["ma_su_kien"]] > 1:
				raise LoiNguon("Mã sự kiện lặp trong cùng tệp; giữ cả nhóm để kế toán xem.")
			if kq["nhom"] == "ban":
				chuan_dong(nguon_codex, dict(cong_ty=cong_ty, vendor=vendor, merchant=tk or "-", tien_te="VND",
					ma_su_kien=d["ma_su_kien"], ma_don=d["ma_don"] or d["ma_su_kien"], loai=d["loai"],
					ngay=d["ngay"], tien_hang=d["tien_hang"], phi=d["phi"], dieu_chinh=d["dieu_chinh"],
					thuc_nhan=d["thuc_nhan"], ma_can_cu=d.get("ma_can_cu") or None))
			elif d["loai"] in ("dieu_chinh", "phi", "lai", "phi_quan_ly") and not d.get("ma_can_cu"):
				raise LoiNguon("Dòng %s thiếu căn cứ; giữ để kế toán xem." % d["loai"])
			if d["khoa"] in da_nhan:
				if da_nhan[d["khoa"]] != d["dau_noi_dung"]:
					# Codex #450 vòng 14: vendor sửa sự kiện đã nhận (ví dụ Grab đổi
					# thẻ/ví thành tiền mặt). Giữ là dòng lỗi, đánh dấu xung_dot để
					# lưu bản sửa cho kế toán chọn dùng (dung_ban_sua).
					ra.append(dict(vi_tri=vi_tri, trang_thai="loi", dong=d, xung_dot=1,
						ly_do="Sự kiện đã nhận trước đó nhưng nội dung khác; xem bản sửa để chọn dùng."))
					continue
				ra.append(dict(vi_tri=vi_tri, trang_thai="trung", dong=d))
			else:
				ra.append(dict(vi_tri=vi_tri, trang_thai="moi", dong=d))
		except LoiNguon as e:
			ra.append(dict(vi_tri=vi_tri, trang_thai="loi", dong=d, ly_do=str(e)))
	for l in kq["dong_loi"]:
		ra.append(dict(vi_tri=l["vi_tri"], trang_thai="loi", ly_do=l["ly_do"], dong=None, tho=l.get("tho") or []))
	tong = {k: sum(x["dong"][k] for x in ra if x["dong"] and x["trang_thai"] != "loi")
		for k in ("tien_hang", "phi", "thuc_nhan")}
	so = {t: sum(1 for x in ra if x["trang_thai"] == t) for t in ("moi", "trung", "loi")}
	loi = list(kq["loi"])
	if not kq["mau"]:
		trang_thai = "Lỗi tệp"
	elif loi or so["loi"]:
		trang_thai = "Cần xử lý"
	else:
		trang_thai = "Đã nhận"
	return dict(dong=ra, so=so, tong=tong, trang_thai=trang_thai, loi=loi, canh_bao=list(kq["canh_bao"]))


# ------------------------------------------------------------ nối hoá đơn bán

def _so(s):
	return re.sub(r"\D", "", s or "")


def _ma_khop(kieu, ma_nguon, ma_hd):
	"""Mã của vendor (trên báo cáo) có trùng mã thu ngân gõ trên hoá đơn không.

	Mỗi nguồn một luật vì thu ngân chỉ gõ phần ngắn (pt_thanh_toan.MAC_DINH):
	GrabFood GF-<số>, ShopeeFood 4 số cuối, Xanh SM XSM-<mã rút gọn>, Payoo số
	tham chiếu trên bill, Shinhan mã chuẩn chi 6 ký tự.
	"""
	a = (ma_nguon or "").upper().replace(" ", "")
	b = (ma_hd or "").upper().replace(" ", "")
	if not a or not b:
		return False
	if kieu == "grab":
		if "," in a:
			# v651: đơn gộp in hai mã trên một dòng ("GF-736,GF-755"); hoá đơn gõ mã nào cũng khớp.
			return any(_ma_khop(kieu, x, b) for x in a.split(",") if x)
		pa, pb = a[:3], b[:3]
		if pa != pb:
			return False
		ra, rb = a[3:], b[3:]
		# PDF có khi thêm "F" cuối mã (GF-398F); thu ngân gõ 398.
		return ra == rb or (ra.rstrip("F") == rb.rstrip("F") and ra.rstrip("F") != "")
	if kieu == "shopee":
		sa, sb = _so(a), _so(b)
		return len(sb) >= 4 and sa.endswith(sb)
	if kieu == "greensm":
		return _so(b.replace("XSM-", "")) == _so(a) and _so(a) != "" or b.replace("XSM-", "") == a
	if kieu == "befood":
		# v765: thu ngân gõ đủ 8 số mã đơn beFood (pt_thanh_toan.MAC_DINH).
		return _so(a) != "" and _so(a) == _so(b)
	if kieu == "payoo":
		return a == b or (len(b) >= 4 and a.endswith(b))
	if kieu == "shinhan":
		return a == b.lstrip("'")
	if kieu == "onepay":
		# v655: mã OnePay S<shop>O<số đơn Pancake>T<giờ>; hoá đơn mang số đơn
		# Pancake (so_don_pancake). Chỉ so số đơn, không so mã nguyên.
		# v740: lượt nối dùng so_don_dong_onepay (đọc cả số đơn của đơn web).
		so = so_don_onepay(a)
		return bool(so) and so == _so(b)
	return False


def so_don_onepay(ma):
	"""Số đơn Pancake trong mã giao dịch OnePay. THUẦN, một nguồn.

	Mã thật: "S67355O97528T113544" là shop 67355, đơn 97528, giờ 11:35:44.
	Chịu chữ thường, khoảng trắng; mã không theo dạng này trả rỗng (khi đó
	dòng chỉ nối theo tiền)."""
	m = re.match(r"^S\d+O(\d+)T\d*$", re.sub(r"\s+", "", str(ma or "")).upper())
	return m.group(1).lstrip("0") if m and m.group(1).strip("0") else ""


# v740 (Loan Anh 08/12/2026, đơn Pancake 99272): khách trả thẻ OnePay ngay
# trên web thì bảng kê OnePay mang MÃ ĐƠN WEB (DW261209108-1: mã Don Web bỏ
# gạch, sau gạch là lần trả), không mang S<shop>O<số đơn>T. Máy chủ đọc số
# đơn Pancake của đơn web (Vagabond Don Web.pancake_display_id) gắn vào ô
# "so_don_web" của dòng (doi_soat_vendor.gan_so_don_web).
RE_MA_DON_WEB_ONEPAY = re.compile(r"^(DW[0-9]{9}|WO[0-9]{11})-[0-9]{1,3}$")


def ma_don_web_onepay(ma):
	"""Mã đơn web (DW261209108) trong mã giao dịch OnePay DW261209108-1; mã
	khác dạng thì rỗng. THUẦN."""
	m = RE_MA_DON_WEB_ONEPAY.match(re.sub(r"\s+", "", str(ma or "")).upper())
	return m.group(1) if m else ""


def so_don_dong_onepay(d):
	"""Số đơn Pancake của MỘT dòng bảng kê OnePay. THUẦN, MỘT nguồn cho đối
	soát (nối hoá đơn) và Chuyển lại tiền dư (v740): mã S<shop>O<số>T của link
	Pancake, không có thì số đơn Pancake của đơn web máy chủ đã gắn (so_don_web).
	Không có cả hai thì rỗng (dòng chỉ nối theo tiền)."""
	return so_don_onepay(d.get("ma_tham_chieu")) or so_don_pancake(ma_so_don_onepay(d.get("ma_tham_chieu"))) or so_don_pancake(d.get("so_don_web"))


RE_MA_SO_DON_ONEPAY = re.compile(r"^(%s)-[0-9]{1,3}$" % MAU_SO_DON)
RE_SO_CUA_VGB = re.compile(r"^([0-9]{2}(?:0[1-9]|1[0-2]))([0-9]{4,6})$")


def ma_so_don_onepay(ma):
	"""v1085: mã đơn của sổ đơn ERP (VGB2612E0001) trong mã giao dịch OnePay VGB2612E0001-1. THUẦN."""
	m = RE_MA_SO_DON_ONEPAY.match(re.sub(r"\s+", "", str(ma or "")).upper())
	return m.group(1) if m else ""


def cac_dang_so_don(so):
	"""Mọi cách ghi một số đơn: chỉ chữ số (26120001, dạng đối soát dùng) và mã sổ đơn ERP (VGB2612E0001). Số đơn Pancake
	có sáu chữ số nên không lẫn. THUẦN."""
	x = str(so or "").strip().upper()
	if re.fullmatch(MAU_SO_DON, x):
		return [so_don_pancake(x), x]
	m = RE_SO_CUA_VGB.match(x)
	return [x, "VGB%sE%s" % m.groups()] if m else [x] if x else []


def so_don_pancake(ma_don=None, ghi_chu=None):
	"""Số đơn Pancake của một hoá đơn bán. THUẦN, MỘT nguồn cho mọi chỗ cần
	(đối soát OnePay). Ưu tiên ô số đơn hiển thị (custom_pancake_display_id);
	hoá đơn cũ hay nhập tay không có ô đó thì đọc từ ghi chú
	"Pancake #97528 - Mr.Phong - 0903...". Không có thì rỗng."""
	so = re.sub(r"\D", "", str(ma_don or ""))
	if so.strip("0"):
		return so.lstrip("0")
	m = re.search(r"pancake\s*#\s*(\d+)", str(ghi_chu or ""), re.I)
	return m.group(1).lstrip("0") if m and m.group(1).strip("0") else ""


KIEU_THEO_MAU = {"grabfood": "grab", "shopeefood": "shopee", "greensm_ngon": "greensm", "befood": "befood",
	"payoo_the": "payoo", "payoo_qr": "payoo", "shinhan_ngay": "shinhan", "shinhan_thang": "shinhan",
	"onepay_ngay": "onepay", "onepay_thang": "onepay"}

# Số ngày lệch tối đa giữa ngày trên báo cáo vendor và ngày hoá đơn.
LECH_NGAY = {"grab": 0, "shopee": 0, "greensm": 0, "befood": 0, "payoo": 1, "shinhan": 1, "onepay": 3}
# v655: nối THEO MÃ được nới khoảng ngày (có mã thì không sợ nhầm). OnePay:
# khách trả trước, đơn nhận vài ngày tới vài tuần sau mới có hoá đơn.
LECH_NGAY_MA = {"onepay": 45}


def cua_so_ngay(kieu):
	"""Số ngày lệch lớn nhất để đọc ứng viên cho kiểu này (cả hai lượt nối). THUẦN."""
	return max(LECH_NGAY.get(kieu, 0), LECH_NGAY_MA.get(kieu, 0))


def ma_rieng_cua_dong(kieu, d):
	"""Dòng đối tác mang mã riêng đủ để nối theo mã không (OnePay: tách được số
	đơn Pancake). Dòng có mã riêng KHÔNG được nối theo tiền vào hoá đơn của đơn
	KHÁC (đơn 97533 không được lấy hoá đơn của đơn 97553 dù cùng 905.237 đ). THUẦN."""
	if kieu == "onepay":
		return so_don_dong_onepay(d)
	return ""


def tien_so_sanh(kieu, dong):
	"""Tiền trên hoá đơn tương ứng với dòng vendor: sàn thì trị giá trước
	khuyến mại quán chịu (hoá đơn ghi giá menu), cổng thẻ thì số quẹt."""
	if kieu in SAN:
		return dong["tien_hang"] + dong["giam_gia"]
	return dong["tien_hang"]


# v765: beFood là sàn như ShopeeFood (bill ghi giá menu, giá đã giảm hoặc thực nhận).
SAN = ("grab", "shopee", "greensm", "befood")


def cung_tien(kieu, d, u):
	"""Bill u và dòng đối tác d có cùng tiền không. THUẦN. MỘT NGUỒN cho mọi phép
	so tiền giữa bill và báo cáo đối tác (nối theo mã, nối theo tiền, ứng viên chờ
	chọn, xác nhận còn đúng, màn Bill chưa khớp đối tác).

	Cổng thẻ: số quẹt bằng tiền bill. Sàn (v648, đo trên site 11/11/2026, 860 dòng
	Lệch tiền GrabFood, ShopeeFood, Xanh SM từ 01/10): bill sàn ghi theo một trong
	ba cách, cách nào khớp cũng là cùng tiền:
	  - giá menu, không giảm: tiền bill = tiền hàng + giảm giá của báo cáo;
	  - ghi khuyến mại lên bill: tổng TRƯỚC giảm của bill (tien_goc) = tiền hàng +
	    giảm giá, và GrabFood thì tiền bill sau giảm = tiền hàng;
	  - ghi thực nhận (ShopeeFood, Xanh SM trừ cả phí sàn): tiền bill = thực nhận.
	Số 0 không bao giờ là bằng chứng cùng tiền ở các cách so phụ."""
	if _la_gd(kieu, d, u):
		return _cung_tien_gd(d, u)
	g = tien_so_sanh(kieu, d)
	tien = u.get("tien")
	if tien == g:
		return True
	if kieu not in SAN:
		return False
	tg = u.get("tien_goc")
	if tg and tg == g:
		return True
	if not tien:
		return False
	return tien == int(d.get("tien_hang") or 0) or tien == int(d.get("thuc_nhan") or 0)


# v678 (anh Việt chốt 20/11/2026, phương án A): bill Grab Dine-Out (mã GD-) từ
# ngày này phải giảm ĐÚNG phần tiệm chịu mà báo cáo Grab ghi ở cột khuyến mãi
# (voucher 200.000 đ: 40.000 đ, 300.000 đ: 60.000 đ). Bill trước ngày này giữ
# luật cũ, không đổi trạng thái dòng đã đối chiếu.
NGAY_GRAB_TIEM_CHIU = "2026-11-21"


def _la_gd(kieu, d, u):
	return (kieu == "grab" and str(d.get("ma_tham_chieu") or "").upper().startswith("GD-")
		and str(u.get("ngay") or "") >= NGAY_GRAB_TIEM_CHIU and u.get("tien_goc") is not None)


def _cung_tien_gd(d, u):
	"""THUẦN (v678). Phép so tiền của bill Grab Dine-Out từ NGAY_GRAB_TIEM_CHIU:
	bill phải giảm ĐÚNG phần tiệm chịu (cột khuyến mãi của báo cáo) VÀ cùng tiền.
	Grab tính đủ giá voucher khi bill thấp hơn giá voucher (bill 195.000 đ dùng
	voucher 200.000 đ, trị giá Grab ghi 200.000 đ): giảm đúng mà tổng bill thấp
	hơn trị giá thì vẫn cùng tiền, nhưng chỉ với bill mang mã GD- (không nối
	theo tiền vào bill khác)."""
	tg, tien = int(u["tien_goc"]), int(u.get("tien") or 0)
	if tg - tien != int(d.get("giam_gia") or 0):
		return False
	gop = tien_so_sanh("grab", d)
	if tien == int(d.get("tien_hang") or 0) or tg == gop:
		return True
	return tg < gop and any(str(m or "").upper().startswith("GD-") for m in u.get("ma") or [])


def ghi_chu_gd(d, u):
	"""THUẦN (v678). Ghi chú cho dòng Grab Dine-Out đã nối theo mã: lệch phần
	tiệm chịu, hay Grab trả thêm vì bill thấp hơn giá voucher. "" khi không có gì."""
	tg, tien = int(u["tien_goc"]), int(u.get("tien") or 0)
	giam, chiu, gop = tg - tien, int(d.get("giam_gia") or 0), tien_so_sanh("grab", d)
	if giam != chiu:
		return "Voucher Grab Dine-Out: bill giảm %s, Grab báo tiệm chịu %s; chọn đúng loại voucher." % (_vn(giam), _vn(chiu))
	if tg < gop:
		return "Bill %s thấp hơn giá voucher; Grab tính %s, trả thêm %s." % (_vn(tg), _vn(gop), _vn(gop - tg))
	return ""


def _lech_ngay(a, b):
	return abs(date.fromisoformat(a).toordinal() - date.fromisoformat(b).toordinal())


def khoa_ung_vien(u):
	"""Khoá một đối một của ứng viên đối soát. THUẦN. Ứng viên thường là cả tờ
	hoá đơn (khoá = tên hoá đơn); lần cà thẻ thu nợ tại quầy (v808, #761) là
	MỘT GIAO DỊCH trên tờ đó (khoá = phiếu thu), nên một tờ cà hai lần nối được
	hai dòng báo cáo thẻ mà vẫn trỏ về đúng hoá đơn."""
	return (u or {}).get("pe") or (u or {}).get("name") or ""


def khoa_dong(dong):
	"""Khoá ứng viên mà một dòng đối soát đã nối (cùng quy ước khoa_ung_vien). THUẦN."""
	def doc(k):
		return dong.get(k) if isinstance(dong, dict) else getattr(dong, k, None)

	if not dong:
		return ""
	return doc("payment_entry") or doc("sales_invoice") or ""


def nguon_trung_noi(dong, cac_dong, kieu, kieu_cua):
	"""Nguồn của dòng KHÁC đã giữ cùng khoá nối (phiếu thu, không có thì hoá đơn)
	cùng kiểu kênh; không có thì None. THUẦN. Dùng ở bước kế toán xác nhận nối
	theo tiền, cùng khoá với bộ khớp (v808: hai lần cà cùng bill là hai phiếu)."""
	k = khoa_dong(dong)
	return next((khoa_get(r, "nguon") for r in cac_dong
		if khoa_dong(r) == k and kieu_cua(khoa_get(r, "nguon")) == kieu), None)


def khoa_get(r, ten):
	return r.get(ten) if isinstance(r, dict) else getattr(r, ten, None)


def ghi_chu_chua_hoa_don(so_don, hd=None, so_dong=1):
	"""Ghi chú của dòng OnePay có số đơn mà không nối được hoá đơn bán. THUẦN.
	v839 (chị Dung 16/12/2026, anh Việt chốt: máy tự lên hoá đơn, không bắt
	Sales). Máy kéo đơn Pancake thành hoá đơn nháp vào NGÀY GIAO
	(ban_hang.dong_bo_doanh_so_tu_dong) và tự ghi sổ cuối ngày
	(tu_ghi_so_cuoi_ngay); đơn trả trước OnePay thường trả trước ngày giao nhiều
	hôm. Chỉ nói "kế toán không cần làm gì" khi đã biết dòng đang chờ thật:
	hd là {name, docstatus} của hoá đơn bán (nháp hay đã ghi sổ) mang số đơn
	đó, so_dong là số dòng bán của nguồn mang cùng số đơn.
	Codex #811: hoá đơn đã ghi sổ mà không nối được (đã nối dòng khác, khác
	phương thức, ngoài khoảng ngày) hay nhiều giao dịch cùng một đơn thì câu
	trung tính, mời kế toán xem lại; không hứa máy tự nối."""
	if so_dong > 1:
		return ("Đơn #%s có %d giao dịch OnePay trong tệp, mỗi hoá đơn chỉ nối một dòng. "
			"Kế toán xem lại dòng này (trả hai lần hay tiền thêm)." % (so_don, so_dong))
	if hd and hd.get("docstatus") == 1:
		return ("Đơn #%s đã có hoá đơn %s nhưng không nối được với dòng này (đã nối dòng khác, khác "
			"phương thức hoặc ngoài khoảng ngày). Kế toán xem lại." % (so_don, hd.get("name")))
	if hd:
		return ("Đơn #%s đã có hoá đơn nháp %s. Máy tự ghi sổ hoá đơn cuối ngày giao rồi tự nối "
			"dòng này. Kế toán không cần làm gì." % (so_don, hd.get("name")))
	return ("Đơn #%s chưa có hoá đơn nào. Đơn chưa giao thì máy tự lập hoá đơn vào ngày giao, ghi sổ "
		"cuối ngày rồi tự nối dòng này, kế toán không cần làm gì. Đã quá ngày giao mà dòng vẫn ở đây thì "
		"báo kỹ thuật." % so_don)


def khop_hoa_don(kieu, dong_ds, ung_vien, hd_theo_so=None):
	"""Nối từng dòng bán của vendor với một hoá đơn bán, một đối một.

	ung_vien: [{name, ngay, tien, ma: [mã tham chiếu trên hoá đơn]}], máy chủ
	đã lọc đúng nguồn/phương thức và khoảng ngày. Trả {chỉ số dòng: kết quả}.
	Lượt 1 nối theo mã (cùng tiền là Đã nối, khác tiền là Lệch tiền). Lượt 2
	chỉ cho dòng chưa nối: nối theo tiền khi đúng một hoá đơn còn trống cùng
	tiền trong khoảng ngày; hai hoá đơn trở lên là Nhiều chứng từ. Không bao
	giờ nối một hoá đơn cho hai dòng.
	hd_theo_so: {số đơn: {name, docstatus}} hoá đơn bán mang số đơn, để ghi chú
	dòng không nối được (v839).
	"""
	kq = {}
	da_dung = set()
	ban = [(i, d) for i, d in enumerate(dong_ds) if d["loai"] in ("ban", "hoan")]
	cho_lech = LECH_NGAY.get(kieu, 0)
	for i, d in enumerate(dong_ds):
		if d["loai"] not in ("ban", "hoan"):
			kq[i] = dict(trang_thai="Không áp dụng", hoa_don="", ghi_chu="")
	cho_ma = max(cho_lech, LECH_NGAY_MA.get(kieu, 0))
	for i, d in ban:
		if kieu == "onepay" and not ma_rieng_cua_dong(kieu, d):
			continue
		tien = tien_so_sanh(kieu, d)
		hop = [u for u in ung_vien if khoa_ung_vien(u) not in da_dung and _hop_ma(kieu, d, u, cho_ma)]
		if len(hop) > 1:
			dung_tien = [u for u in hop if cung_tien(kieu, d, u)]
			hop = dung_tien if len(dung_tien) == 1 else hop
		if len(hop) == 1:
			u = hop[0]
			da_dung.add(khoa_ung_vien(u))
			gd = ghi_chu_gd(d, u) if _la_gd(kieu, d, u) else ""
			if cung_tien(kieu, d, u):
				kq[i] = dict(trang_thai="Đã nối", hoa_don=u["name"], pe=u.get("pe") or "", ghi_chu=gd)
			else:
				kq[i] = dict(trang_thai="Lệch tiền", hoa_don=u["name"], pe=u.get("pe") or "",
					ghi_chu=gd or "Hoá đơn %s, báo cáo %s." % (_vn(u["tien"]), _vn(tien)))
		elif len(hop) > 1:
			kq[i] = dict(trang_thai="Nhiều chứng từ", hoa_don="",
				ghi_chu="Trùng mã: " + ", ".join(u["name"] for u in hop[:5]))
	for i, d in ban:
		if i in kq:
			continue
		hop = [u for u in ung_vien if khoa_ung_vien(u) not in da_dung and _hop_tien(kieu, d, u, cho_lech)]
		if len(hop) == 1:
			da_dung.add(khoa_ung_vien(hop[0]))
			kq[i] = dict(trang_thai="Nối theo tiền", hoa_don=hop[0]["name"], pe=hop[0].get("pe") or "",
				ghi_chu="Không có mã chung; chỉ khớp số tiền và ngày, kế toán xem lại.")
		elif len(hop) > 1:
			kq[i] = dict(trang_thai="Nhiều chứng từ", hoa_don="",
				ghi_chu="Cùng tiền, cùng ngày: " + ", ".join(u["name"] for u in hop[:5]))
		elif ma_rieng_cua_dong(kieu, d):
			so = ma_rieng_cua_dong(kieu, d)
			kq[i] = dict(trang_thai="Không thấy chứng từ", hoa_don="",
				ghi_chu=ghi_chu_chua_hoa_don(so, (hd_theo_so or {}).get(so),
					sum(1 for _j, x in ban if x["loai"] == d["loai"] and ma_rieng_cua_dong(kieu, x) == so)))
		else:
			kq[i] = dict(trang_thai="Không thấy chứng từ", hoa_don="",
				ghi_chu="Không có hoá đơn bán cùng mã hoặc cùng tiền trong khoảng ngày.")
	return kq


def _hop_ma(kieu, d, u, cho_lech):
	"""Bill u là ứng viên theo MÃ của dòng đối tác d (lượt 1 của khop_hoa_don)."""
	if _lech_ngay(u["ngay"], d["ngay"]) > cho_lech:
		return False
	if kieu == "onepay":
		# v740: số đơn của dòng đọc một nguồn (so_don_dong_onepay), cả dòng đơn web.
		so = so_don_dong_onepay(d)
		return bool(so) and any(so == _so(m) for m in u["ma"])
	return any(_ma_khop(kieu, d["ma_tham_chieu"], m) for m in u["ma"])


def _hop_tien(kieu, d, u, cho_lech):
	"""Bill u là ứng viên theo TIỀN của dòng đối tác d (lượt 2 của khop_hoa_don).
	v655: dòng có mã riêng (OnePay có số đơn) chỉ được nối theo tiền vào bill
	KHÔNG mang mã của đơn nào (bill nhập tay); bill đã mang số đơn khác là của
	đơn khác."""
	if ma_rieng_cua_dong(kieu, d) and u.get("so_don"):
		return False
	return cung_tien(kieu, d, u) and _lech_ngay(u["ngay"], d["ngay"]) <= cho_lech and _cung_tien_to(d, u)


def la_ung_vien(kieu, d, u):
	"""Codex #550: bill u có thể là bill của dòng đối tác d chưa phân định
	("Nhiều chứng từ") không. Cùng hai luật nối của chiều xuôi, một nguồn. THUẦN."""
	cho = LECH_NGAY.get(kieu, 0)
	return _hop_ma(kieu, d, u, max(cho, LECH_NGAY_MA.get(kieu, 0))) or _hop_tien(kieu, d, u, cho)


def _cung_tien_to(d, u):
	"""Ứng viên có tiền tố mã riêng (Grab: GF- giao hàng, GD- Dine-Out) thì
	chỉ nối theo tiền với dòng cùng tiền tố. Không có tiền tố thì không chặn."""
	tt = u.get("tien_to") or ""
	ma = (d.get("ma_tham_chieu") or "").upper()
	return not tt or not ma or ma.startswith(tt)


def _vn(n):
	return "{:,}".format(int(n)).replace(",", ".")


# ------------------------------------------------------------ tiền về ngân hàng

# Mẫu nội dung giao dịch tiền về của từng nguồn, rút từ sao kê MB thật
# (06/10/2026): "PVS1447922 OnePay tam ung VAGABOND QT ...", "Payoo TT TD
# ngay 02.10 04.10.2026.VAGABOND TONG", "Grab TT 118203316 ... Tran Cao Van",
# "SHOPEEPAY CHUYEN TIEN ... ShopeeFood thanh toan tu dong 04 10 2026".
MAU_TIEN_VE = {
	"onepay": r"onepay tam ung",
	"payoo": r"payoo tt",
	"grabfood": r"^grab tt",
	"shopeefood": r"shopeefood thanh toan",
	"greensm_ngon": r"xanh ?sm|gsm|green ?sm",
	# v765: "<mã> beFood thanh toan ky 05112026 06112026".
	"befood": r"befood",
	# v1383: "Shinhan thanh toan cho MID <số> ngay DD/MM/YYYY", mỗi MID (máy thẻ) một khoản.
	"shinhan": r"shinhan thanh toan cho mid",
}


# v647 (10/11/2026): DẤU CỦA KỲ trong nội dung chuyển khoản. Nguyên lý chung cho
# mọi nguồn: tiền về chỉ là ứng viên của báo cáo khi nội dung chuyển khoản không
# mâu thuẫn với báo cáo; giao dịch mang dấu của kỳ khác (ngày khác, mã đợt trả
# khác, cửa hàng khác) không bao giờ là ứng viên, kể cả trùng số tiền. Dấu rút
# từ sao kê MB thật (06/10/2026) và đặc tả nguồn (docs/doi-soat-vendor/schema/
# dac-ta-10-nguon.md):
#   ShopeeFood "ShopeeFood thanh toan tu dong 08 11 2026"          ngày của kỳ
#   Payoo      "Payoo TT TD ngay 02.10 04.10.2026.VAGABOND TONG"  kỳ từ, đến
#   OnePay     "PVS1365757 OnePay tam ung VAGABOND QT 17h 28 07 26 den 17h 29 07 26"
#              mã đợt trả PVS (thông báo tạm ứng in cùng mã) và khung giờ kỳ
#   GrabFood   "Grab TT 118203316 Tran Cao Van"                   cửa hàng
#   Xanh SM    chưa có mẫu, theo luật "không dấu" (chỉ lệch khi đúng một ứng viên).
def _nam(y):
	y = int(y)
	return y + 2000 if y < 100 else y


def _ngay_iso(y, m, d):
	try:
		return date(_nam(y), int(m), int(d)).isoformat()
	except ValueError:
		return None


# v765 (Codex #701): nội dung CÓ ghi kỳ nhưng ngày không tồn tại hay khoảng đảo
# là dấu sai, khác với nội dung không ghi kỳ. Bộ đọc kỳ trả KY_SAI; thuoc_ky coi
# giao dịch đó không thuộc báo cáo nào (không tự nhận, không đoán).
KY_SAI = "ky_sai"


def _ky_shopee(nd):
	r = re.search(r"thanh toan tu dong\s+(\d{1,2})[ ./-]+(\d{1,2})[ ./-]+(\d{4})", nd)
	if not r:
		return None
	n = _ngay_iso(r.group(3), r.group(2), r.group(1))
	return (n, n) if n else KY_SAI


def _ky_payoo(nd):
	r = re.search(r"ngay\s*(\d{1,2})[./](\d{1,2})(?:[./]\d{2,4})?[\s./-]+(?:den\s*)?(\d{1,2})[./](\d{1,2})[./](\d{4})", nd)
	if r:
		den = _ngay_iso(r.group(5), r.group(4), r.group(3))
		if not den:
			return KY_SAI
		y = int(r.group(5)) - (1 if int(r.group(2)) > int(r.group(4)) else 0)
		tu = _ngay_iso(y, r.group(2), r.group(1))
		return (tu, den) if tu and tu <= den else KY_SAI
	r = re.search(r"ngay\s*(\d{1,2})[./](\d{1,2})[./](\d{4})", nd)
	if not r:
		return None
	n = _ngay_iso(r.group(3), r.group(2), r.group(1))
	return (n, n) if n else KY_SAI


# Một kỳ OnePay dài nhất (cuối tuần, nghỉ lễ) khi nội dung bị cắt mất phần "den".
ONEPAY_KY_TOI_DA = 4


def _ky_onepay(nd):
	g = r"(\d{1,2})h\d{0,2}\s+(\d{1,2})[ ./-](\d{1,2})[ ./-](\d{2,4})"
	r = re.search(g + r"(?:\s*den\s*" + g + ")?", nd)
	if not r:
		return None
	tu = _ngay_iso(r.group(4), r.group(3), r.group(2))
	if not tu:
		return KY_SAI
	den = _ngay_iso(r.group(8), r.group(7), r.group(6)) if r.group(5) else None
	if r.group(5) and not den:
		return KY_SAI
	if not den:
		den = date.fromordinal(date.fromisoformat(tu).toordinal() + ONEPAY_KY_TOI_DA).isoformat()
	return (tu, den) if tu <= den else KY_SAI


def _ky_befood(nd):
	"""v765: "befood thanh toan ky 05112026 06112026" (ngày liền tám số, từ rồi đến)."""
	r = re.search(r"befood thanh toan ky\s+(\d{2})(\d{2})(\d{4})(?:\s+(\d{2})(\d{2})(\d{4}))?", nd)
	if not r:
		return None
	tu = _ngay_iso(r.group(3), r.group(2), r.group(1))
	den = _ngay_iso(r.group(6), r.group(5), r.group(4)) if r.group(4) else tu
	return (tu, den) if tu and den and tu <= den else KY_SAI


def _ky_shinhan(nd):
	"""v1383: "shinhan thanh toan cho mid 123 ngay 31/12/2026". Ngày là NGÀY TRẢ
	TIỀN, không phải ngày quẹt thẻ: nơi gọi đưa ngày tiền về của báo cáo làm kỳ."""
	r = re.search(r"cho mid\s*\d+\s*ngay\s*(\d{1,2})[./](\d{1,2})[./](\d{4})", nd)
	if not r:
		return None
	n = _ngay_iso(r.group(3), r.group(2), r.group(1))
	return (n, n) if n else KY_SAI


KY_NOI_DUNG = {"shopeefood": _ky_shopee, "payoo": _ky_payoo, "onepay": _ky_onepay, "befood": _ky_befood,
	"shinhan": _ky_shinhan}

# Cửa hàng GrabFood: tài khoản nguồn "GRABFOOD:<mã cửa hàng>" và chữ tên cửa
# hàng có thể hiện trong nội dung chuyển khoản (đã bỏ dấu, chữ thường).
GRAB_CUA_HANG = {"5-C4E1NPWGG2WZFA": ("tran cao van",),
	"5-C4E1NPWGMGBGNX": ("delivery kitchen", "nguyen van troi"),
	"5-C8BKA3MZMEW1CA": ("nha van hoa", "thanh nien")}


def _bo_dau(s):
	import unicodedata
	s = unicodedata.normalize("NFD", str(s or "").lower().replace("đ", "d"))
	return re.sub(r"\s+", " ", "".join(c for c in s if unicodedata.category(c) != "Mn"))


def _ky_doc(mau, mo_ta):
	"""(từ, đến), KY_SAI hoặc None. THUẦN, một chỗ gọi bộ đọc kỳ."""
	f = KY_NOI_DUNG.get(nhom_tien_ve(mau))
	return f(_bo_dau(mo_ta)) if f else None


def khoang_ky_noi_dung(mau, mo_ta):
	"""(từ, đến) của kỳ ghi trong nội dung chuyển khoản, hoặc None (kể cả kỳ sai). THUẦN."""
	k = _ky_doc(mau, mo_ta)
	return None if k == KY_SAI else k


def ky_sai_noi_dung(mau, mo_ta):
	"""v765: nội dung có ghi kỳ mà ngày không tồn tại hay khoảng đảo. THUẦN."""
	return _ky_doc(mau, mo_ta) == KY_SAI


def ngay_ky_noi_dung(mau, mo_ta):
	"""Ngày đầu kỳ ghi trong nội dung chuyển khoản ("YYYY-MM-DD") hoặc None. THUẦN."""
	k = khoang_ky_noi_dung(mau, mo_ta)
	return k[0] if k else None


def ma_chuyen_noi_dung(mo_ta):
	"""Mã đợt trả OnePay (PVS + số) trong nội dung, hoặc "". THUẦN."""
	r = re.search(r"pvs\d{5,10}", _bo_dau(mo_ta))
	return r.group(0).upper() if r else ""


def mid_noi_dung(mo_ta):
	"""v1383: số máy thẻ (MID) Shinhan ghi trong nội dung chuyển khoản, hoặc "". THUẦN."""
	r = re.search(r"cho mid\s*(\d+)", _bo_dau(mo_ta))
	return r.group(1) if r else ""


def cua_hang_noi_dung(mo_ta):
	"""Mã cửa hàng GrabFood mà nội dung chuyển khoản gọi tên, hoặc "". THUẦN."""
	nd = _bo_dau(mo_ta)
	thay = [ma for ma, chu in GRAB_CUA_HANG.items() if any(c in nd for c in chu)]
	return thay[0] if len(thay) == 1 else ""


def thuoc_ky(mau, mo_ta, ky=None, ma_chuyen="", tai_khoan=""):
	"""Giao dịch có thuộc báo cáo này không, theo dấu trong nội dung. THUẦN.

	True: dấu khớp (đúng mã đợt trả, hoặc khoảng ngày của nội dung và kỳ báo cáo
	lồng nhau). False: dấu của kỳ khác, không bao giờ là ứng viên. None: nội dung
	không có dấu đủ để biết (theo luật cũ: chỉ lệch khi đúng một ứng viên)."""
	nhom = nhom_tien_ve(mau)
	if nhom == "onepay" and ma_chuyen:
		ma = ma_chuyen_noi_dung(mo_ta)
		if ma:
			return ma == str(ma_chuyen).upper()
	if nhom == "shinhan" and ma_chuyen and mid_noi_dung(mo_ta) not in str(ma_chuyen).split(","):
		# ma_chuyen của Shinhan là các MID có trong báo cáo, cách nhau dấu phẩy.
		return False
	if nhom == "grabfood":
		ch = cua_hang_noi_dung(mo_ta)
		cua_ta = str(tai_khoan or "").split(":", 1)[-1]
		if ch and cua_ta in GRAB_CUA_HANG and ch != cua_ta:
			return False
	if ky_sai_noi_dung(mau, mo_ta):
		# v765 (Codex #701): kỳ ghi sai thì không phải "không ghi kỳ"; không tự nhận.
		return False
	k = khoang_ky_noi_dung(mau, mo_ta)
	if not k or not (ky and ky[0] and ky[1]):
		return None
	a, b = str(ky[0])[:10], str(ky[1])[:10]
	return (k[0] <= a and b <= k[1]) or (a <= k[0] and k[1] <= b)


def nhom_tien_ve(mau):
	if mau.startswith("onepay"):
		return "onepay"
	if mau.startswith("payoo"):
		return "payoo"
	if mau.startswith("shinhan"):
		return "shinhan"
	return mau


# Trạng thái tiền về còn chờ kế toán xem (đếm ở thẻ Việc cần làm, lọc Chờ tiền về).
CHO_TIEN_VE = ("Chưa thấy tiền về", "Lệch tiền về", "Cần chọn tiền về")
# Khoá lọc gộp cả ba trạng thái chờ (thẻ Việc cần làm và chip "Chờ tiền về").
NHOM_CHO_TIEN = "Chờ tiền về"
# Dòng của bản đọc cũ đã được bản đọc lại thay (giữ làm vết, không tính nữa).
DA_THAY = "Đã thay"
# Codex #450: chỉ "Đã nối" mới là đủ chứng từ. "Nối theo tiền" là GỢI Ý, còn
# chờ kế toán xác nhận nên vẫn tính là chưa nối. Một nguồn cho đếm và lọc.
DA_NOI = ("Đã nối",)
KHONG_TINH_CHUA_NOI = ("Đã nối", "Không áp dụng")
# Trạng thái GIỮ hoá đơn (nguồn khác không được dùng lại): nối theo mã hoặc đã
# xác nhận. Gợi ý "Nối theo tiền" chưa xác nhận không giữ, để dòng mang đúng
# mã của hoá đơn đó (ở nguồn khác) vẫn nối được.
GIU_HOA_DON = ("Đã nối", "Lệch tiền")
# Mã số thuế người bán của từng nguồn chuyến đi: hoá đơn mua chỉ tìm trong nhà
# cung cấp mang đúng mã này (số và ký hiệu hoá đơn không duy nhất giữa người bán).
MST_NCC = {"be": "0108269207", "xanh_taxi": "0110269067", "grab_business": "0312650437",
	"grab_business_cu": "0312650437"}


def o_so_hoa_don_mua(co_custom_hddt_so):
	"""Ô giữ số hoá đơn trên Hoá đơn mua. THUẦN. v797: hoá đơn mua lên từ hoá
	đơn đầu vào ghi số ở bill_no (Số hoá đơn nhà cung cấp); chỉ dùng
	custom_hddt_so khi site có ô đó trên hoá đơn mua."""
	return "custom_hddt_so" if co_custom_hddt_so else "bill_no"


def so_hoa_don_bien_the(so):
	"""Các cách ghi cùng một số hoá đơn: nguyên văn, bỏ số 0 đầu, đệm đủ 8 số
	(hoá đơn điện tử in số 8 chữ số). THUẦN, không trùng lặp, giữ thứ tự."""
	so = str(so or "").strip()
	gon = so.lstrip("0")
	ra = []
	for x in (so, gon, gon.zfill(8) if gon.isdigit() else ""):
		if x and x not in ra:
			ra.append(x)
	return ra or [""]


def loc_nam_ky_hieu(ung, ky_hieu):
	"""Số hoá đơn lặp lại mỗi năm. THUẦN. Ký hiệu hoá đơn điện tử dạng
	1C26TNA: hai chữ số sau chữ cái là năm (26 = 2026). Chỉ giữ hoá đơn có
	ngày ghi sổ đúng năm đó, kể cả khi chỉ tìm thấy một hoá đơn (Codex #745:
	hoá đơn năm nay chưa về thì không nối nhầm hoá đơn cùng số năm trước)."""
	m = re.match(r"^\d?[A-Z](\d{2})", str(ky_hieu or "").strip().upper())
	if not m:
		return ung
	nam = "20" + m.group(1)
	return [u for u in ung if str(u.get("posting_date") or "")[:4] in ("", nam)]


def chon_hoa_don_ky(pi, tong):
	"""Hoá đơn mua cả kỳ của nguồn Be, Xanh SM. THUẦN.

	Trả (danh sách tên, gop). Ưu tiên hoá đơn đúng tổng tiền (gop=False, có
	thể nhiều tên thì để kế toán chọn). Không có thì tìm MỘT ngày có từ hai
	hoá đơn trở lên cộng đúng tổng (gop=True); hai ngày cùng cộng đúng thì
	không đoán, trả rỗng."""
	def dong(x):
		return int(round(float(x or 0)))
	tong = dong(tong)
	if not tong:
		return [], False
	mot = [p["name"] for p in pi if dong(p.get("grand_total")) == tong]
	if mot:
		return mot, False
	ngay = {}
	for p in pi:
		ngay.setdefault(str(p.get("posting_date") or ""), []).append(p)
	hop = [sorted(x["name"] for x in ds) for d, ds in sorted(ngay.items())
		if d and len(ds) > 1 and sum(dong(x.get("grand_total")) for x in ds) == tong]
	return (hop[0], True) if len(hop) == 1 else ([], False)


def chung_tu_chuyen(giao_hang, hoa_don_nguon, van_don, purchase_invoice, ky=None):
	"""Trạng thái nối của một dòng chuyến đi. THUẦN.

	Codex #450: chuyến giao hàng cần vận đơn; chuyến có số hoá đơn riêng
	(ký hiệu#số) cần hoá đơn mua; nguồn xuất MỘT hoá đơn cả kỳ (Be, Xanh SM)
	thì mọi chuyến cần hoá đơn kỳ đó. ky=None là nguồn không có hoá đơn kỳ,
	còn lại là dict(pi=tên hoá đơn kỳ hoặc None, nhieu=[các hoá đơn cùng tiền]).
	Chỉ "Đã nối" khi ĐỦ mọi chứng từ cần có; thiếu thì nói rõ thiếu gì.
	Trả (trạng thái, ghi chú)."""
	can = []
	if hoa_don_nguon and "#" in hoa_don_nguon:
		can.append(("purchase_invoice", "hoá đơn mua " + hoa_don_nguon.replace("#", " số ")))
	pi_ky = (ky or {}).get("pi")
	if ky is not None:
		can.append(("ky", "hoá đơn mua cả kỳ"))
	# v797: Sales đặt xe giao hàng ngoài app nên phần lớn chuyến không có vận
	# đơn. Chuyến đã có hoá đơn mua làm chứng từ thì vận đơn chỉ ghi chú, không
	# chặn; chuyến không có hoá đơn mua nào để bám thì vẫn cần vận đơn.
	bo_van_don = bool(giao_hang) and bool(can) and not van_don
	if giao_hang and not can:
		can.append(("van_don", "vận đơn"))
	co = {"van_don": van_don, "purchase_invoice": purchase_invoice, "ky": pi_ky}
	da_co = ", ".join(x for x in (("Vận đơn " + van_don) if van_don else "",
		("Hoá đơn mua " + purchase_invoice) if purchase_invoice else "",
		("Hoá đơn mua cả kỳ " + pi_ky) if pi_ky else "") if x)
	thieu = [ten for k, ten in can if not co[k]]
	if can:
		if not thieu:
			return "Đã nối", da_co + ("; chuyến giao hàng chưa có vận đơn trong app." if bo_van_don else "")
		if ky is not None and not pi_ky and len((ky or {}).get("nhieu") or []) > 1:
			return "Nhiều chứng từ", ((da_co + "; ") if da_co else "") + "nhiều hoá đơn mua cùng tổng tiền kỳ: " + \
				", ".join(ky["nhieu"][:5]) + "."
		return "Không thấy chứng từ", ((da_co + "; ") if da_co else "") + "thiếu " + ", ".join(thieu) + "."
	if van_don or purchase_invoice:
		return "Đã nối", da_co
	return "Chưa nối", ""


def xac_nhan_con_dung(kieu, dong, ung_vien):
	"""Dòng kế toán đã xác nhận còn đúng không. THUẦN. Codex #450: hoá đơn
	phải còn trong ứng viên hợp lệ (đã ghi sổ, chưa huỷ, đúng pháp nhân, trong
	khoảng ngày bán) và còn đúng số tiền đối chiếu như lúc xác nhận."""
	k = khoa_dong(dong)
	u = next((u for u in ung_vien if khoa_ung_vien(u) == k and u["name"] == dong.get("sales_invoice")), None)
	return bool(u) and cung_tien(kieu, dong, u)
# Chỉ trạng thái này mới GIỮ giao dịch: giao dịch gợi ý của "Lệch tiền về" không
# chặn nguồn khác dùng đúng số tiền đó.
GIU_GIAO_DICH = "Đã thấy tiền về"


def ly_do_khong_tu_nhan(mau, co_tien_mat=False, bi_thay=False):
	"""Vì sao KHÔNG được tự nhận một giao dịch cùng số tiền. THUẦN. Rỗng là được.

	Codex #450: nguồn không có mẫu nội dung chuyển khoản thì mọi tiền vào cùng
	số đều thành ứng viên.
	v1383: báo cáo GrabFood có đơn tiền mặt thì TỰ NHẬN được. Trước đây chặn vì
	chưa rõ Grab có trừ tiền tài xế thu hộ không; 5 báo cáo thật tháng 12/2026 đều
	về đúng bằng tổng, tức Grab không trừ. Số khác tổng thì vẫn ra lệch như thường."""
	if not MAU_TIEN_VE.get(nhom_tien_ve(mau), ""):
		return "nguồn này không có nội dung chuyển khoản để nhận diện"
	if bi_thay:
		# Codex #450 vòng 14: kế toán đã dùng bản sửa của vendor cho một dòng
		# của báo cáo này, tổng thực nhận cũ không còn là căn cứ chắc.
		return "có dòng đã được thay bằng bản sửa của vendor"
	return ""


TRUONG_BAN_SUA = ("ma_su_kien", "ngay", "gio", "ngay_tien_ve", "loai", "merchant", "diem_ban", "ma_don",
	"ma_tham_chieu", "ma_can_cu", "hoa_don", "mo_ta", "nguoi", "giao_hang", "tien_hang", "giam_gia", "phi",
	"dieu_chinh", "thue", "thuc_nhan", "khoa", "dau_noi_dung")
TOI_DA_BAN_SUA = 300


def ban_sua(xt, nhom, vendor, tai_khoan):
	"""Codex #450 vòng 14: các dòng vendor sửa sự kiện đã nhận, lưu đủ để kế
	toán bấm "Dùng bản sửa" về sau. THUẦN."""
	return [dict(khoa=x["dong"]["khoa"], vi_tri=x["vi_tri"], nhom=nhom, vendor=vendor, tai_khoan=tai_khoan,
		dong={k: x["dong"].get(k) for k in TRUONG_BAN_SUA}) for x in xt["dong"] if x.get("xung_dot")][:TOI_DA_BAN_SUA]


def tong_duy_nhat(dong, trung, ten):
	"""Tổng thực nhận của một tập nguồn, mỗi sự kiện một lần. THUẦN, cùng nghĩa
	với câu SQL doi_soat_vendor._tong_duy_nhat (ca kiểm khung dùng làm chuẩn).

	dong: [(nguon, khoa, tien)] dòng đang hiệu lực (mỗi khoá đúng một dòng).
	trung: [(nguon, khoa, tien)] sự kiện một nguồn có trong báo cáo nhưng đã
	nhận ở nguồn khác (Codex #450 vòng 14: giữ quan hệ nguồn với sự kiện).
	Sự kiện có dòng thuộc tập thì lấy tiền của dòng; không thì lấy theo trung."""
	ten = set(ten)
	co = {k: t for n, k, t in dong if n in ten}
	them = {}
	for n, k, t in trung:
		if n in ten and k not in co:
			them[k] = max(them.get(k, t), t)
	return float(sum(co.values()) + sum(them.values()))


def _ung_vien_tien_ve(mau, ngay_tu, ngay_den, giao_dich, da_dung=(), ky=None, ma_chuyen="", tai_khoan=""):
	"""THUẦN. Một nguồn cho luật "giao dịch nào có thể là tiền của đợt này":
	đúng khoảng ngày, chưa nguồn khác giữ, nội dung đúng mẫu đối tác, không mang
	dấu kỳ khác (v647). Trả (đúng kỳ, không ghi kỳ, mẫu nội dung). Máy tự khớp
	(khop_ngan_hang) và kế toán chọn tay (ung_vien_chon) cùng đọc ở đây, để tập
	kế toán được chọn không bao giờ rộng hơn tập máy đã xét."""
	mau_nd = MAU_TIEN_VE.get(nhom_tien_ve(mau), "")
	cung = [g for g in giao_dich if g["name"] not in da_dung and ngay_tu <= g["ngay"] <= ngay_den
		and (not mau_nd or re.search(mau_nd, (g["mo_ta"] or "").lower()))]
	dung_ky, khong_ngay = [], []
	for g in cung:
		t = thuoc_ky(mau, g["mo_ta"], ky, ma_chuyen, tai_khoan)
		if t is True:
			dung_ky.append(g)
		elif t is None:
			khong_ngay.append(g)
	return dung_ky, khong_ngay, mau_nd


def gop_khoan(cac):
	"""THUẦN (v1383). Nhiều khoản Shinhan của một đợt thành MỘT lựa chọn: kế toán bấm
	một lần, nguồn giữ đủ các giao dịch trong ten."""
	if len(cac) == 1:
		return cac[0]
	ten = [g["name"] for g in cac]
	return dict(name=", ".join(ten), ten=ten, ngay=cac[0]["ngay"], tien=sum(g["tien"] for g in cac),
		mo_ta="%s khoản cộng lại: %s. %s" % (len(cac), ", ".join(_vn(g["tien"]) for g in cac), cac[0]["mo_ta"] or ""))


def ung_vien_chon(mau, can_ve, ngay_tu, ngay_den, giao_dich, da_dung=(), ky=None, ma_chuyen="", tai_khoan=""):
	"""THUẦN. Giao dịch kế toán được chọn cho nguồn "Cần chọn tiền về" (v673,
	chị Dung 18/11/2026: "trùng tiền thì mình làm gì tiếp"). Đúng các giao dịch
	máy đã nêu trong ghi chú: cùng số tiền nếu có; không có thì mọi giao dịch
	đúng mẫu nội dung của đối tác. Nguồn không có mẫu nội dung (Shinhan) chỉ
	được chọn giao dịch cùng số, vì mọi tiền vào khác số đều là ứng viên."""
	dung_ky, khong_ngay, mau_nd = _ung_vien_tien_ve(mau, ngay_tu, ngay_den, giao_dich, da_dung, ky,
		ma_chuyen, tai_khoan)
	cung = dung_ky + khong_ngay
	dung = [g for g in cung if g["tien"] == can_ve]
	if dung:
		return dung
	if nhom_tien_ve(mau) == "shinhan":
		# v1383: một đợt Shinhan gồm nhiều khoản, chọn một khoản khác số là sai; các khoản
		# cộng đúng báo cáo thì chọn cả tổ hợp.
		return [gop_khoan(dung_ky)] if dung_ky and sum(g["tien"] for g in dung_ky) == can_ve else []
	return (dung_ky or khong_ngay) if mau_nd else []


def con_hop_le(mau, gd_ten, ngay_tu, ngay_den, giao_dich, da_dung=(), ky=None, ma_chuyen="", tai_khoan=""):
	"""THUẦN. Giao dịch kế toán đã chọn còn dùng được không: vẫn qua đủ luật
	ứng viên (đúng ngày, chưa nguồn khác giữ, đúng mẫu, không mang dấu kỳ
	khác). Trả giao dịch hoặc None. Không đòi cùng số tiền: kế toán có thể đã
	chọn khoản khác số để báo lệch với đối tác."""
	dung_ky, khong_ngay, _m = _ung_vien_tien_ve(mau, ngay_tu, ngay_den, giao_dich, da_dung, ky,
		ma_chuyen, tai_khoan)
	ten = [x for x in str(gd_ten or "").split(", ") if x]
	co = [g for g in dung_ky + khong_ngay if g["name"] in ten]
	return gop_khoan(co) if co and len(co) == len(ten) else None


def ket_qua_chon(can_ve, gd):
	"""THUẦN. Kế toán đã chọn giao dịch gd cho nguồn. Cùng số: Đã thấy tiền về;
	khác số: Lệch tiền về để hỏi đối tác phần chênh. Cả hai đều GIỮ giao dịch
	(nguồn khác không lấy được nữa) vì đó là quyết định của kế toán, không phải
	gợi ý của máy. Trả (trạng thái, ghi chú)."""
	if gd["tien"] == can_ve:
		return "Đã thấy tiền về", "Kế toán chọn giao dịch %s, %s đồng." % (gd["name"], _vn(gd["tien"]))
	return "Lệch tiền về", "Kế toán chọn giao dịch %s (%s), báo cáo %s (lệch %s); hỏi đối tác phần chênh." % (
		gd["name"], _vn(gd["tien"]), _vn(can_ve), _vn(gd["tien"] - can_ve))


def _khop_shinhan(can_ve, dung_ky, ly_do_tay, ky, ma_chuyen):
	"""THUẦN (v1383). Shinhan trả mỗi MID một khoản riêng cùng ngày, báo cáo thì
	gộp mọi MID: cộng các khoản đúng ngày trả rồi so với báo cáo (42 trên 42 báo cáo
	thật từ 15/09/2026 bằng nhau từng đồng). Thiếu khoản của một MID là CHỜ, đủ MID
	mà khác số mới là lệch. Tổng đúng mà còn thiếu MID thì máy không tự nhận, kế toán
	xem sao kê (Codex #1458)."""
	tong = sum(g["tien"] for g in dung_ky)
	ten = [g["name"] for g in dung_ky]
	ve = {mid_noi_dung(g["mo_ta"]) for g in dung_ky}
	con_cho = [m for m in str(ma_chuyen or "").split(",") if m and m not in ve]
	if dung_ky and tong == can_ve:
		if con_cho and not ly_do_tay:
			ly_do_tay = "chưa thấy khoản của %s máy thẻ khác trong báo cáo" % len(con_cho)
		if ly_do_tay:
			return "Cần chọn tiền về", [], "Có %s khoản cộng đúng %s đồng nhưng %s; kế toán xem sao kê rồi xác nhận." % (
				len(ten), _vn(can_ve), ly_do_tay)
		return GIU_GIAO_DICH, ten, "Shinhan trả %s khoản theo từng máy thẻ, cộng đúng %s đồng." % (len(ten), _vn(can_ve)) \
			if len(ten) > 1 else ""
	if dung_ky and ma_chuyen and not con_cho:
		return "Lệch tiền về", ten, "Shinhan trả %s khoản cộng %s, báo cáo %s (lệch %s)." % (
			len(ten), _vn(tong), _vn(can_ve), _vn(tong - can_ve))
	return "Chưa thấy tiền về", [], "Chưa thấy đủ tiền Shinhan trả%s: đã về %s trên %s đồng." % (
		" ngày %s" % _ky_chu(ky) if ky else "", _vn(tong), _vn(can_ve))


# v1383: khách quét voucher GrabFood Dine-Out, thu ngân làm lại trong ít phút.
GD_LAM_LAI_PHUT = 15


def _giay(gio):
	try:
		a = str(gio).split(":")
		return int(a[0]) * 3600 + int(a[1]) * 60 + (int(float(a[2])) if len(a) > 2 else 0)
	except (ValueError, IndexError):
		return None


def giai_thich_voucher(can_ve, giao_dich, dong, ngay_ve=""):
	"""THUẦN (v1383). Tiền GrabFood về thiếu có đúng bằng lượt voucher Dine-Out bị
	làm lại không.

	Bốn lần lệch thật (22/11, 23/12, 29/12, 31/12/2026) và một lần lẫn khoản bồi hoàn
	(13/12) cùng một mẫu: báo cáo có hai lượt voucher (mã GD-) cách nhau 3 tới 6 phút,
	lượt sau có bill, lượt trước không có bill, và tiền Grab chuyển thiếu đúng thực
	nhận của lượt không bill. Chỉ nhận khi đủ cả ba dấu và chỉ có MỘT cách giải thích;
	còn lại vẫn là lệch để người xem.

	dong: [{name, ma, gio, nhan, bill, trong}] các dòng bán của báo cáo, trong là
	dòng máy không thấy chứng từ. Trả (giao dịch, [dòng]) hoặc None."""
	gd = [d for d in dong if str(d.get("ma") or "").upper().startswith("GD-") and _giay(d.get("gio")) is not None]
	lai = [d for d in gd if d.get("trong") and not d.get("bill") and int(d.get("nhan") or 0) > 0
		and any(x.get("bill") and 0 < _giay(x["gio"]) - _giay(d["gio"]) <= GD_LAM_LAI_PHUT * 60 for x in gd)]
	if not lai or len(lai) > 8:
		return None
	ra = []
	for g in giao_dich:
		if ngay_ve and g["ngay"] != ngay_ve:
			continue
		thieu = can_ve - g["tien"]
		if thieu <= 0:
			continue
		for n in range(1, len(lai) + 1):
			ra.extend((g, list(b)) for b in combinations(lai, n) if sum(int(d["nhan"]) for d in b) == thieu)
	return ra[0] if len(ra) == 1 else None


def khop_ngan_hang(mau, can_ve, ngay_tu, ngay_den, giao_dich, da_dung=(), ly_do_tay="", ky=None,
		ma_chuyen="", tai_khoan="", ngay_ve=""):
	"""Tìm giao dịch tiền vào đúng số tiền vendor phải trả.

	giao_dich: [{name, ngay, tien, mo_ta}] tiền VÀO trong khoảng ngày máy chủ
	đã lọc. ky: (tu_ngay, den_ngay) của báo cáo. Chỉ đọc; không gạch, không giữ
	giao dịch (đối chiếu chứ không ghi sổ). Trả (trạng thái, [tên giao dịch], ghi chú).

	v647 (10/11/2026, ShopeeFood báo lệch sai): giao dịch mang dấu của kỳ khác
	(thuoc_ky: ngày kỳ, mã đợt trả OnePay ma_chuyen, cửa hàng Grab theo
	tai_khoan) không là ứng viên, kể cả trùng số tiền. Chưa có tiền đúng kỳ là
	CHỜ, không phải lệch.
	"Lệch tiền về" chỉ khi có đúng một ứng viên; nhiều ứng viên thì kế toán chọn.
	ngay_ve (v1383): ngày Grab báo sẽ chuyển. Nội dung Grab không ghi ngày kỳ, mà
	tiền luôn về đúng ngày báo (138 trên 138 lần), nên khoản khác số của ngày khác là
	tiền của báo cáo khác: không lấy làm "gần nhất" để báo lệch.
	"""
	if can_ve <= 0:
		return "Không áp dụng", [], "Không có tiền vendor phải trả trong tệp này."
	dung_ky, khong_ngay, mau_nd = _ung_vien_tien_ve(mau, ngay_tu, ngay_den, giao_dich, da_dung, ky,
		ma_chuyen, tai_khoan)
	if nhom_tien_ve(mau) == "shinhan":
		return _khop_shinhan(can_ve, dung_ky, ly_do_tay, ky, ma_chuyen)
	cung = dung_ky + khong_ngay
	dung = [g for g in cung if g["tien"] == can_ve]
	if len(dung) == 1:
		if ly_do_tay:
			return "Cần chọn tiền về", [], "Có giao dịch %s cùng %s đồng nhưng %s; kế toán xem sao kê rồi xác nhận." % (
				dung[0]["name"], _vn(can_ve), ly_do_tay)
		return "Đã thấy tiền về", [dung[0]["name"]], ""
	if len(dung) > 1:
		# Codex #450: nhiều giao dịch cùng số tiền thì KHÔNG tự chọn. Chọn bừa
		# (nhất là Shinhan không có mẫu nội dung) sẽ gắn nhầm tiền của khoản
		# khác và chặn nguồn đúng dùng giao dịch đó về sau.
		return "Cần chọn tiền về", [], "Có %s giao dịch cùng %s đồng (%s); máy không tự chọn. Xem sao kê để biết giao dịch nào của đợt này." % (
			len(dung), _vn(can_ve), ", ".join(g["name"] for g in dung[:10]))
	uv = dung_ky or khong_ngay
	if ngay_ve and mau == "grabfood":
		uv = [g for g in uv if g["ngay"] == ngay_ve]
	if uv and mau_nd:
		if len(uv) == 1:
			gan = uv[0]
			return "Lệch tiền về", [gan["name"]], "Gần nhất %s (%s), báo cáo %s (lệch %s)." % (
				gan["name"], _vn(gan["tien"]), _vn(can_ve), _vn(gan["tien"] - can_ve))
		return "Cần chọn tiền về", [], "Có %s giao dịch của %s khác số %s đồng (%s); máy không đoán khoản nào của đợt này." % (
			len(uv), "đúng kỳ" if dung_ky else "nguồn này", _vn(can_ve), ", ".join(g["name"] for g in uv[:10]))
	return "Chưa thấy tiền về", [], "Chưa thấy giao dịch %s đồng%s từ %s đến %s." % (
		_vn(can_ve), (" ghi ngày %s" % _ky_chu(ky)) if ky and KY_NOI_DUNG.get(nhom_tien_ve(mau)) else "", ngay_tu, ngay_den)


def _ky_chu(ky):
	a, b = _ngay_chu(ky[0]), _ngay_chu(ky[1])
	return a if a == b else "%s đến %s" % (a, b)


def _ngay_chu(x):
	x = str(x or "")
	return "%s/%s" % (x[8:10], x[5:7]) if len(x) >= 10 else x


# ------------------------------------------------------------ thẻ tín dụng

def ky_the(hien_tai, truoc):
	"""Dựng phương trình số dư thẻ: đầu kỳ + phát sinh + phí - đã trả = cuối kỳ.

	Sao kê Shinhan không in đầu kỳ và khoản đã trả. Đầu kỳ = "Đến hạn thanh
	toán" của sao kê kỳ trước; đã trả = đầu kỳ - "Khoản tiền chưa thanh toán
	tháng trước". Thiếu sao kê kỳ trước thì nói rõ, không đặt đầu kỳ bằng 0.
	"""
	t = hien_tai or {}
	if t and "den_han" not in t:
		# #457: sao kê gõ tay từ ảnh chỉ có Spend, Fees, Billing; không có ô
		# Đến hạn và Chưa thanh toán nên không dựng được phương trình số dư.
		return dict(du=None, ghi_chu="Sao kê gõ tay không có ô Đến hạn thanh toán và Chưa thanh toán tháng trước; "
			"chỉ kiểm được tổng phát sinh, chưa dựng được số dư thẻ. Cần PDF gốc để khớp số dư.",
			cuoi_ky=t.get("billing"), phat_sinh=t.get("spend") or 0, phi=t.get("fees") or 0)
	if not truoc:
		return dict(du=False, ghi_chu="Chưa có sao kê kỳ trước; tải sao kê kỳ trước để dựng đầu kỳ.",
			cuoi_ky=t.get("den_han"))
	dau_ky = truoc.get("den_han") or 0
	da_tra = dau_ky - (t.get("chua_tra_truoc") or 0)
	cuoi = dau_ky + (t.get("spend") or 0) + (t.get("fees") or 0) + (t.get("phi_cham") or 0) - da_tra
	return dict(du=cuoi == t.get("den_han"), dau_ky=dau_ky, da_tra=da_tra, phat_sinh=t.get("spend") or 0,
		phi=(t.get("fees") or 0) + (t.get("phi_cham") or 0), cuoi_ky=t.get("den_han"),
		ghi_chu="" if cuoi == t.get("den_han") else "Phương trình số dư thẻ lệch %s." % _vn(cuoi - (t.get("den_han") or 0)))


NGAY_CHUNG_KY = 20


def ban_pdf_cung_ky(tu, den, ung_vien, the=None, toi_thieu=NGAY_CHUNG_KY):
	"""THUẦN (v878, anh Việt 16/12/2026). Bảng gõ tay không có ô Đến hạn nên không
	dựng được dư nợ; dư nợ của kỳ đó kiểm ở bản sao kê gốc (PDF hay thân thư) cùng
	kỳ. Chọn bản gốc trùng khoảng ngày nhiều nhất (ít nhất toi_thieu ngày) đã dựng
	được phương trình (du không None). ung_vien: [{name, tu_ngay, den_ngay, ky_the, the}].
	the: bốn số cuối các thẻ của bảng gõ tay; bản gốc phải cùng ít nhất một thẻ,
	thiếu căn cước thẻ ở bên nào thì không mượn (Codex #811: công ty nhiều thẻ)."""
	from datetime import date as _d

	def ngay(x):
		return x if isinstance(x, _d) else _d.fromisoformat(str(x)[:10])

	a, b = ngay(tu), ngay(den)
	tot, chon = 0, None
	for u in ung_vien or []:
		kt = u.get("ky_the") or {}
		if not (set(the or ()) & set(u.get("the") or ())):
			continue
		if kt.get("du") is None or (kt.get("du") is False and "dau_ky" not in kt):
			# Bản gốc chưa dựng được (gõ tay, hay thiếu sao kê kỳ trước): không mượn.
			continue
		chung = (min(b, ngay(u["den_ngay"])) - max(a, ngay(u["tu_ngay"]))).days + 1
		if chung >= toi_thieu and chung > tot:
			tot, chon = chung, u
	return chon


def ky_the_theo_ban_goc(go_tay, ban):
	"""THUẦN. Kết quả dư nợ của bảng gõ tay mượn TRỌN phương trình của bản gốc cùng
	kỳ (đầu kỳ, phát sinh, phí, đã trả, cuối kỳ cùng một nguồn, Codex #834); số của
	bảng gõ tay giữ riêng ở go_tay để không ghép lẫn hai nguồn."""
	kt = ban.get("ky_the") or {}
	ra = {k: kt.get(k) for k in ("du", "dau_ky", "da_tra", "phat_sinh", "phi", "cuoi_ky") if k in kt}
	ra["ban_goc"] = ban["name"]
	ra["go_tay"] = {k: v for k, v in (go_tay or {}).items() if k != "ghi_chu"}
	ra["ghi_chu"] = ("Bảng gõ tay không có ô Đến hạn; dư nợ kiểm theo bản sao kê gốc cùng kỳ %s: %s" % (
		ban["name"], "khớp." if kt.get("du") else (kt.get("ghi_chu") or "lệch.")))
	return ra


def can_noi_lai(r):
	"""THUẦN. Nguồn cần lượt đối chiếu lại mỗi giờ: còn dòng chưa nối, hay (thẻ tín
	dụng) chưa có kết quả kiểm dư nợ, để bảng gõ tay nhận kết quả bản gốc đến sau
	(Codex #811)."""
	def lay(k):
		return r.get(k) if hasattr(r, "get") else getattr(r, k, None)

	if int(lay("so_chua_noi") or 0) > 0:
		return True
	return lay("nhom") == "Thẻ tín dụng" and (lay("kiem_so_du") or "") not in ("Khớp", "Lệch")


# ------------------------------------------------------------ từng bill thu ngân bấm -> báo cáo đối tác
# v647 (anh Việt 10/11/2026): "máy lôi từng giao dịch trong bảng của các bên ra
# và tự đối soát với từng hoá đơn điểm bán bấm cho khách". Chiều xuôi (dòng báo
# cáo đối tác tìm bill) là khop_hoa_don. Đây là chiều NGƯỢC: mỗi bill thu ngân
# chọn Shinhan POS, Payoo, Grab... phải có dòng tương ứng trong báo cáo đối tác
# của ngày đó. Không có, sai mã chuẩn chi, hay lệch tiền thì báo người sửa.
# Một nguồn: kết quả nối của chiều xuôi (Vagabond Doi Soat Dong.sales_invoice)
# là căn cứ duy nhất; ở đây không tự dò lại.

TT_BILL_KHOP = "Khớp"
TT_BILL_LECH = "Lệch tiền"
TT_BILL_SAI_MA = "Sai mã"
TT_BILL_KHONG_CO = "Không có trên báo cáo"
TT_BILL_CHO_CHON = "Chờ kế toán chọn"
TT_BILL_CHO_BC = "Chờ báo cáo"
# Bill cần người xử lý (thẻ trên màn, tin Zalo 08:30).
TT_BILL_CAN_XU_LY = (TT_BILL_LECH, TT_BILL_SAI_MA, TT_BILL_KHONG_CO)
# Đối tác gửi MỘT báo cáo cho mọi điểm bán (tài khoản tổng): có báo cáo của
# ngày là phủ mọi điểm. Đối tác còn lại gửi theo từng cửa hàng.
KIEU_PHU_MOI_DIEM = ("payoo", "shinhan")
TEN_KIEU = {"payoo": "Thẻ Payoo", "shinhan": "Thẻ Shinhan POS", "grab": "GrabFood", "shopee": "ShopeeFood",
	"greensm": "Xanh SM Ngon", "befood": "beFood"}


def _cong_ngay(d, n):
	return date.fromordinal(date.fromisoformat(str(d)[:10]).toordinal() + n).isoformat()


def phu_bill(kieu, ngay, diem, phu, hom_nay, diem_doi_tac=None):
	"""Báo cáo đối tác đã về đủ để kết luận về bill ngày `ngay` chưa. THUẦN.

	phu: tập (kieu, ngày, điểm) có báo cáo đã nhận; điểm "*" là báo cáo phủ mọi
	điểm. Đối tác có độ lệch ngày (LECH_NGAY: thẻ quẹt đêm vào lô hôm sau) cần
	cả báo cáo các ngày sau đó, trừ khi đã quá 3 ngày (ngày không giao dịch thì
	đối tác không gửi tệp).
	diem_doi_tac: {kieu: tập điểm có cửa hàng riêng bên đối tác}, lấy từ danh mục
	ánh xạ cửa hàng (doi_soat_mau). Codex #550: điểm trong danh mục thì chỉ báo
	cáo của chính cửa hàng đó mới đủ, không suy từ báo cáo tình cờ đã nhận."""
	danh_muc = set((diem_doi_tac or {}).get(kieu) or ())

	def co(d):
		if (kieu, d, "*") in phu or (kieu, d, diem) in phu:
			return True
		# Bill mang điểm mà đối tác không có cửa hàng riêng (đơn sàn ghi điểm
		# Sales...) thì có báo cáo của bất kỳ cửa hàng nào trong ngày là đủ.
		biet = danh_muc | {x[2] for x in phu if x[0] == kieu}
		return diem not in biet and any(x[0] == kieu and x[1] == d for x in phu)
	if not co(ngay):
		return False
	for i in range(1, LECH_NGAY.get(kieu, 0) + 1):
		d = _cong_ngay(ngay, i)
		if not co(d) and d > _cong_ngay(hom_nay, -3):
			return False
	return True


def doi_chieu_bill(bill, noi, phu, cho_chon=(), hom_nay=None, diem_doi_tac=None):
	"""Kết luận cho từng bill đã chọn phương thức thẻ/sàn. THUẦN.

	bill: [{name, kieu, ngay, tien, tien_goc, ma, diem}]; noi: {(name, kieu): dòng đối tác đã
	nối {trang_thai_khop, tien, ma, vendor, tien_hang, giam_gia, thuc_nhan}}; phu: xem phu_bill; cho_chon: các dòng
	đối tác "Nhiều chứng từ" chưa ai chọn [{kieu, ngay, ma_tham_chieu, tien_hang,
	giam_gia}]; Codex #550: chỉ bill là ứng viên của một dòng đó (la_ung_vien)
	mới chờ chọn, bill khác trong ngày vẫn kết luận bình thường.
	diem_doi_tac: danh mục cửa hàng riêng của từng đối tác, xem phu_bill.
	Trả cùng thứ tự, thêm trang_thai và ghi_chu."""
	ra = []
	hom_nay = hom_nay or date.today().isoformat()
	for b in bill:
		x = dict(b)
		d = noi.get((khoa_ung_vien(b), b["kieu"]))
		ten = TEN_KIEU.get(b["kieu"], b["kieu"])
		if d and d.get("trang_thai_khop") == "Đã nối":
			x.update(trang_thai=TT_BILL_KHOP, ghi_chu="")
		elif d and d.get("trang_thai_khop") == "Lệch tiền" and "tien_hang" in d and cung_tien(b["kieu"], d, b):
			# v648: dòng ghi Lệch tiền theo phép so trước v648 (bill sàn ghi khuyến mại
			# hoặc thực nhận) mà phép so hiện hành thấy cùng tiền.
			x.update(trang_thai=TT_BILL_KHOP, ghi_chu="Cùng tiền theo cách so mới; báo cáo %s còn ghi Lệch tiền tới khi "
				"bấm Đối chiếu lại nguồn." % ten)
		elif d and d.get("trang_thai_khop") == "Lệch tiền":
			goc = b.get("tien_goc")
			x.update(trang_thai=TT_BILL_LECH, tien_bao_cao=int(d.get("tien") or 0), ghi_chu="Bill %s%s, báo cáo %s ghi %s." % (
				_vn(b["tien"]), (" (trước giảm %s)" % _vn(goc)) if goc and goc != b["tien"] else "", ten, _vn(d.get("tien") or 0)))
		elif d and d.get("trang_thai_khop") == "Nối theo tiền":
			x.update(trang_thai=TT_BILL_SAI_MA, ghi_chu="Báo cáo %s có giao dịch cùng tiền nhưng mã %s, bill ghi %s." % (
				ten, d.get("ma") or "trống", (", ".join(m for m in b.get("ma") or [] if m)) or "trống"))
		elif not phu_bill(b["kieu"], b["ngay"], b.get("diem") or "", phu, hom_nay, diem_doi_tac):
			x.update(trang_thai=TT_BILL_CHO_BC, ghi_chu="Chưa nhận đủ báo cáo %s của ngày này." % ten)
		elif any(d2.get("kieu") == b["kieu"] and la_ung_vien(b["kieu"], d2, b) for d2 in cho_chon):
			x.update(trang_thai=TT_BILL_CHO_CHON, ghi_chu="Báo cáo %s ngày này còn giao dịch trùng mã hoặc trùng tiền "
				"chờ kế toán chọn bill." % ten)
		else:
			x.update(trang_thai=TT_BILL_KHONG_CO, ghi_chu="Báo cáo %s không có giao dịch nào của bill này (mã %s, %s đ). "
				"Thu ngân kiểm lại phương thức và mã đã nhập." % (
				ten, (", ".join(m for m in b.get("ma") or [] if m)) or "trống", _vn(b["tien"])))
		ra.append(x)
	return ra
