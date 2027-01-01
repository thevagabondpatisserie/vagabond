# -*- coding: utf-8 -*-
"""Luật phương thức thanh toán và mã tham chiếu, dùng chung cho MỌI màn.

Anh Việt chốt 26/08/2026:

    *"MỌI MÀN TÍNH TIỀN PHẢI GIỐNG NHAU HẾT, KỂ CẢ SAU NÀY CÓ MỞ THÊM CHI
    NHÁNH MỚI THÌ CHỈ VIỆC BÊ NGUYÊN XI NHƯ VẬY SANG."*

Tệp này chỉ import thư viện chuẩn, không import Frappe. Toàn phép thuần, chạy được trên
máy CI tay không. Mọi màn tính tiền (Sales, quầy D1, quầy NVHTN, và bất kỳ
quầy nào mở sau này) đều đi qua đây, nên sửa luật một chỗ là mọi màn đổi
theo, không màn nào bị bỏ quên.


CÁC LUẬT TRONG TỆP NÀY
======================

**Luật 1: máy không được xoá mã người ta đã gõ.**

Hoá đơn 92561 ngày 26/08/2026. Thu ngân chốt bill với Thẻ ShinhanBank và mã
chuẩn chi 046327, lưu xong. Bill chuyển sang trạng thái đã thu tiền nên phần
thanh toán KHOÁ LẠI, và màn hình không còn vẽ ô nhập mã nữa. Bấm Ghi sổ thì
màn hình đọc ô nhập đó, không thấy nên gửi lên chuỗi RỖNG. Máy nhận chuỗi
rỗng, hiểu là "xoá mã đi", ghi đè mất 046327. Ngay câu lệnh kế tiếp, phép
kiểm ghi sổ đòi mã bắt buộc, không thấy nên chặn:

    "Phương thức Thẻ - ShinhanBank bắt buộc phải có: Số tham chiếu hoặc mã
    chuẩn chi trên bill ShinhanBank"

Trên màn hình thì mã vẫn hiện rành rành. Nhân viên đọc câu báo lỗi đó không
thể nào hiểu nổi, và bill không ghi sổ được.

Đây cùng một họ lỗi với hai chỗ đã vá trước đây trong `ban_hang.py`: nhịp
đồng bộ ghi đè giảm giá từ điểm thành viên, và ghi đè bản dịch Gemini. Cùng
một câu trả lời: **máy không đè lên chữ người thật.** Màn hình không gửi gì
không có nghĩa là người ta muốn xoá.

Chỉ có đúng một trường hợp được xoá mã: khi ĐỔI phương thức thanh toán. Mã
chuẩn chi của máy Shinhan mà để nguyên khi chuyển sang Tiền mặt thì mã đó
trỏ vào một giao dịch không còn liên quan, giữ lại còn hại hơn.


**Luật 2: nguồn đơn chỉ đi được một phương thức thì máy tự chọn.**

Đơn GrabFood thì tiền về từ Grab, đơn ShopeeFood thì tiền về từ Shopee.
Không có lựa chọn nào khác, nên bắt thu ngân bấm chọn là bắt bấm một nút chỉ
có một đáp án - vừa mất thì giờ vừa tạo cơ hội bấm nhầm.

Luật này đã chạy ở quầy D1 và NVHTN từ trước nhưng chưa có ở màn Sales, nên
đơn sàn bên Sales cứ treo "chưa chọn phương thức" cho tới khi có người vào
bấm tay. Đưa về đây thì cả ba nơi tính tiền dùng chung một luật.

Đơn 2874 ngày 25/08 là ca ngược lại: nguồn ShopeeFood mà ai đó đã chọn
"Chuyển khoản". Phép kiểm cũ chặn thẳng và không ai gỡ được ngoài việc vào
sửa tay. Nay máy tự nắn về ShopeeFood. Nắn một lựa chọn KHÔNG HỢP LỆ về lựa
chọn hợp lệ duy nhất không phải là đè lên chữ người thật, vì lựa chọn kia
vốn đã bị chặn, để nguyên thì đơn treo mãi.

Cẩn thận chỗ này: chỉ tự chọn khi nguồn có danh sách phương thức RIÊNG của
nó và danh sách đó còn đúng một cái. Nguồn dùng danh sách chung của quầy thì
tuyệt đối không tự chọn, kể cả khi ai đó tắt bớt phương thức ở màn Cài đặt
làm danh sách chung rút xuống còn một.
"""

import re


def ma_can_ghi(ma_moi, ma_cu, pt_moi, pt_cu):
	"""Mã tham chiếu sẽ ghi vào đơn. THUẦN.

	`ma_moi` là thứ màn hình vừa gửi lên, `ma_cu` là thứ đang nằm trong đơn.

	Trả về chuỗi. Rỗng nghĩa là đơn không còn mã nào.
	"""
	moi = str(ma_moi or "").strip()
	cu = str(ma_cu or "").strip()
	a = str(pt_moi or "").strip()
	b = str(pt_cu or "").strip()
	if a and b and a != b:
		# Đổi phương thức: mã cũ thuộc về phương thức cũ, không mang sang.
		return moi
	if moi:
		return moi
	return cu


def nguon_tu_chon_duoc(co_pt_rieng, ds_pt_hop_le):
	"""Nguồn đơn này có tự suy ra được phương thức không. THUẦN."""
	if not co_pt_rieng:
		return False
	ds = [str(x).strip() for x in (ds_pt_hop_le or []) if str(x).strip()]
	return len(ds) == 1


def pt_theo_nguon(pt_dang_co, ds_pt_hop_le, co_pt_rieng=False):
	"""Phương thức thanh toán sẽ dùng cho đơn. THUẦN.

	Nguồn chỉ đi được một phương thức thì trả về đúng phương thức đó, bất kể
	ô đang để trống hay đang để một lựa chọn khác. Còn lại thì trả về đúng
	thứ đang có, không đoán thêm.
	"""
	ds = [str(x).strip() for x in (ds_pt_hop_le or []) if str(x).strip()]
	if nguon_tu_chon_duoc(co_pt_rieng, ds):
		return ds[0]
	return str(pt_dang_co or "").strip()


def may_da_nan(pt_dang_co, pt_ket_qua):
	"""Máy có nắn lựa chọn của người ta không. THUẦN.

	Dùng để ghi một dòng vào ghi chú đối soát: nắn âm thầm thì kế toán cuối
	tháng thấy con số lạ mà không biết vì sao.
	"""
	cu = str(pt_dang_co or "").strip()
	moi = str(pt_ket_qua or "").strip()
	return bool(cu) and bool(moi) and cu != moi


# ------------------------------------------------ Luật 3: nhắc khi chọn nhầm
#
# Anh Việt 31/12/2026: "thu ngân chọn pttt này nhưng nhập mã code của pttt khác
# thì máy nhận ra luôn rồi cảnh báo có phải nhầm không?"
#
# Chỉ NHẮC, không chặn. Chỗ không phân biệt được (Payoo và Shinhan cùng 6 ký tự)
# thì im, không đoán: nhắc sai vài lần là thu ngân bấm bỏ qua luôn cả lần nhắc đúng.

DAU_ONEPAY = "PL_"
# Mã dài nhất ô nhập nhận; mẫu nào nhận cả mã này lẫn mã 5 ký tự là mẫu chung
# (Payoo), không dùng để đoán mã thuộc phương thức nào.
# Số chữ số của mã gõ trơn. Đọc 45 ngày tới 31/12/2026: mọi đơn GrabFood đúng đều 3 số,
# mọi đơn ShopeeFood 4 số; cả sáu đơn GrabFood mang mã 4 số đều bị huỷ vì nhầm nguồn.
SO_CHU_SO = {"GrabFood": 3, "ShopeeFood": 4}
_THU_CHUNG = ("A1B2C", "A1B2C3D4E5F6G7H8J9K0")


def gon_ma(ma):
	"""Bỏ khoảng trắng, dấu #, viết hoa. THUẦN."""
	return re.sub(r"\s+", "", str(ma or "")).lstrip("#").upper()


def chuan_ma(pt, ma):
	"""Mã như sẽ ghi vào đơn: tự thêm GF-, XSM- cho mã gõ tắt. THUẦN."""
	ma = gon_ma(ma)
	if ma and pt == "GrabFood" and re.match(r"^\d{1,10}$", ma):
		return "GF-" + ma
	if ma and pt == "GreenSM Food" and re.match(r"^[A-Z0-9]{1,12}$", ma) and not ma.startswith("XSM"):
		return "XSM-" + ma
	return ma


def _hop(p, ma):
	"""Mã khớp mẫu khai ở Cài đặt không. Mẫu người gõ sai cú pháp thì coi như không khớp."""
	try:
		return bool(p.get("mau")) and bool(re.match(p["mau"], ma))
	except re.error:
		return False


def _mau_chung(p):
	return all(_hop(p, x) for x in _THU_CHUNG)


def chu_cua_ma(ma, bang):
	"""Phương thức DUY NHẤT mà mã này mang dấu riêng, không có thì rỗng. THUẦN.

	Dấu riêng là tiền tố khai trong mẫu (GF-, GD-, XSM-), PL_ của OnePay, hoặc dãy
	từ 7 chữ số trở lên khớp mẫu chỉ gồm chữ số (BeFood 8 số)."""
	ma = gon_ma(ma)
	ra = []
	for p in bang or []:
		m = re.match(r"^\^([A-Z]{2,6}-)", p.get("mau") or "")
		if (m and ma.startswith(m.group(1)) and _hop(p, ma)) \
				or (p["ten"] == "OnePay" and ma.startswith(DAU_ONEPAY)) \
				or (re.match(r"^\d{7,}$", ma) and re.match(r"^\^\\d\{\d+\}\$$", p.get("mau") or "") and _hop(p, ma)):
			ra.append(p["ten"])
	return ra[0] if len(ra) == 1 else ""


def _duong_doi(pt, nguon, bang_nguon):
	"""Đổi sang phương thức `pt` thì có phải đổi cả nguồn đơn không. THUẦN.

	Trả {"pt", "nguon"}; nguon rỗng là giữ nguồn. None khi không có nguồn nào đi được."""
	theo = {n["v"]: n for n in bang_nguon or []}
	# Cách trả của sàn đi theo đúng nguồn của sàn. Cài đặt có thể bật GrabFood cả cho Tại chỗ,
	# đổi mỗi cách trả thì bill thành đơn Tại chỗ trả bằng GrabFood (thấy trên site 31/12/2026).
	# Nguồn của sàn trùng tên cách trả; Khách sỉ cũng có danh sách riêng nhưng không phải sàn.
	san = theo.get(pt) or {}
	if san.get("rieng") and pt in (san.get("pt") or []):
		return {"pt": pt, "nguon": "" if pt == nguon else pt}
	if pt in ((theo.get(nguon) or {}).get("pt") or []):
		return {"pt": pt, "nguon": ""}
	for n in bang_nguon or []:
		if not n.get("rieng") and pt in (n.get("pt") or []):
			return {"pt": pt, "nguon": n["v"]}
	return None


def nghi_nham(pt, ma, nguon, bang, bang_nguon, ma_bill="", an_ma=0, pt_ck=()):
	"""Mã đã nhập có phải của phương thức hay nguồn khác không. THUẦN.

	bang: [{ten, mau, bat, quay}] các phương thức đang dùng; bang_nguon: [{v, pt, rieng}].
	an_ma: màn đang ẩn ô mã (chọn thẻ, gõ mã, rồi bấm sang cách trả không có ô mã).
	Trả None, hoặc {loai, cau, doi: [{pt, nguon}]}."""
	pt, ma = str(pt or "").strip(), gon_ma(ma)
	theo = {p["ten"]: p for p in bang or []}
	if not pt or not ma or pt not in theo:
		return None
	p = theo[pt]

	def ra(loai, cau, ds):
		doi = [x for x in (_duong_doi(t, nguon, bang_nguon) for t in ds) if x]
		return {"loai": loai, "cau": cau, "doi": doi[:3]}

	la_ck = pt in pt_ck
	if ma_bill and ma == gon_ma(ma_bill):
		if not p.get("bat"):
			return None
		return ra("ma_bill", "Mã %s là mã bill chuyển khoản, không phải mã của %s." % (ma, pt), list(pt_ck)[:1])
	chu = chu_cua_ma(ma, bang)
	if chu == pt:
		return None
	# Dãy số trơn chỉ kết luận khi phương thức đang chọn có mẫu riêng mà mã không khớp
	# thẳng: ô Chuyển khoản, Công nợ được gõ số tham chiếu tự do, Payoo nhận mọi dãy số.
	if chu and (not ma.isdigit() or pt == "Tiền mặt" or (p.get("mau") and not _hop(p, ma))):
		return ra("ma_khac", "Mã %s là mã của %s, nhưng đang chọn %s." % (ma, chu, pt), [chu])
	if pt in SO_CHU_SO and ma.isdigit():
		ds = [t for t, n in SO_CHU_SO.items() if t != pt and t in theo and n == len(ma)]
		if ds:
			return ra("khac_so_chu_so", "Mã %s có %d chữ số, giống mã của %s. Mã %s thường có %d chữ số."
				% (ma, len(ma), ds[0], pt, SO_CHU_SO[pt]), ds)
	if p.get("mau"):
		if _hop(p, chuan_ma(pt, ma)):
			return None
		ds = [x["ten"] for x in bang if x["ten"] != pt and x.get("mau") and not _mau_chung(x)
			and bool(x.get("quay")) == bool(p.get("quay")) and _hop(x, chuan_ma(x["ten"], ma))
			and not (ma.isdigit() and SO_CHU_SO.get(x["ten"], len(ma)) != len(ma))]
		return ra("sai_dang", "Mã %s không đúng dạng mã của %s." % (ma, pt), ds) if ds else None
	if pt == "Tiền mặt" or (la_ck and an_ma):
		# Phải có chữ số: ô này đôi khi được gõ chữ thường làm ghi chú.
		ds = [x["ten"] for x in bang if x.get("bat") and x.get("quay") and _hop(x, ma)] if re.search(r"\d", ma) else []
		if ds:
			ds.sort(key=lambda t: _mau_chung(theo[t]))
			return ra("the_doi_sang", "Đang chọn %s nhưng đã nhập mã %s, giống mã trên bill cà thẻ." % (pt, ma), ds)
	return None


def cung_gio_mon(a, b):
	"""Hai giỏ món giống hệt nhau (mã và số lượng), không kể thứ tự hay tách dòng. THUẦN."""
	def gom(ds):
		ra = {}
		for m in ds or []:
			ma = str((m or {}).get("item_code") or "")
			ra[ma] = round(ra.get(ma, 0) + float((m or {}).get("qty") or 0), 3)
		return ra
	x = gom(a)
	return bool(x) and x == gom(b)
