# -*- coding: utf-8 -*-
"""Bàn giao tài sản cho nhân viên (v889, anh Việt 17/12/2026, gộp vào PR bảo trì #846).

Vì sao có tệp này
-----------------
Anh Việt: "camera giá trị cao phải bàn giao cho nhân viên marketing thì phải làm phiếu, bàn giao
tài sản, cam kết bảo mật... máy tự làm là chính". Ảnh duyệt 5..8 (17/12): dùng chung sổ Thiết bị
và bảo trì, không màn riêng. Kho bấm Bàn giao, người nhận tự bấm Nhận tài sản (đọc cam kết, tích
đồng ý) là ký điện tử, máy tự lập biên bản gửi người nhận và Kế toán. Anh Việt thêm 18:29: bàn
giao xong thì hồ sơ nhân sự của người đó có tài sản đang giữ, liên kết qua lại máy và người.

MỘT nguồn sự thật: ai đang giữ máy nào TÍNH từ các dòng `Vagabond Ban Giao Tai San` (trạng thái
Đang giữ, Chờ nhận), không cất ở dòng máy. Màn máy, hồ sơ nhân sự, phiếu nghỉ việc, Việc cần làm
cùng đọc qua các hàm dưới đây.

Luồng
- Giao (Kho, quản lý, giám đốc; hoặc chính người đang giữ khi chuyển cho người khác): một dòng Chờ
  nhận. Người cũ vẫn chịu trách nhiệm tới khi người mới bấm nhận.
- Nhận: CHỈ tài khoản của nhân viên được giao. Dòng thành Đang giữ, dòng của người cũ (nếu chuyển)
  thành Đã chuyển. Máy lập biên bản, gửi email người nhận và Kế toán.
- Thu về Kho: Kho kiểm món; thiếu món thì Trả thiếu, Kế toán hoặc giám đốc xử lý (Việc cần làm).
  KHÔNG giữ bản chính giấy tờ (Điều 17 Bộ luật Lao động 2019), không giữ lương để ép trả; bồi thường theo
  biên bản, trình tự Điều 129, 130.

Tệp này KHÔNG tạo bút toán nào. Phần THUẦN đứng trước vạch, phần chạm hệ đứng sau.
"""

import datetime
import hashlib
import json
import re
from html import escape

DT = "Vagabond Ban Giao Tai San"
DT_MAY = "Vagabond Thiet Bi"

CHO = "Chờ nhận"
GIU = "Đang giữ"
CHUYEN = "Đã chuyển"
TRA = "Đã trả"
THIEU = "Trả thiếu"
HUY = "Đã huỷ"
TRANG_THAI = (CHO, GIU, CHUYEN, TRA, THIEU, HUY)
MO = (CHO, GIU)
# Màu chip từng dòng (luật màn 2b điều 3).
MAU = {CHO: "w", GIU: "g", CHUYEN: "n", TRA: "n", THIEU: "r", HUY: "n"}

TOI_DA_MON = 20
TOI_DA_CHU_MON = 80
TOI_DA_GHI = 500
HAN_TRA_TOI_DA_NGAY = 3 * 366
NHAC_NHAN_SAU_NGAY = 1

# Tem QR khổ 62mm, cùng cuộn liên tục của máy in nhiệt Brother in tem HACCP ở bếp (tem_lenh.py
# @page 62mm 45mm). Anh Việt 17/12/2026: "dùng mấy cỡ tem của nó cho đỡ phải cài đặt": chỉ đổi
# chiều dài, không đổi cuộn.
CO_TEM = (
	{"k": "to", "ten": "Lớn 62 x 45mm", "rong": 62, "cao": 45, "phu": "Tủ, lò, máy lạnh, máy bếp"},
	{"k": "vua", "ten": "Vừa 62 x 29mm", "rong": 62, "cao": 29, "phu": "Máy pha chế, cân, máy nhỏ"},
	{"k": "nho", "ten": "Nhỏ 62 x 20mm", "rong": 62, "cao": 20, "phu": "Máy ảnh, laptop, micro: dán dưới đáy"},
)
TEM_THEO_NHOM = {"Tủ lạnh, tủ đông": "to", "Máy lạnh": "to", "Lò nướng": "to", "Máy bếp": "to",
	"Pha chế": "vua", "Dụng cụ làm bánh": "vua", "Thiết bị văn phòng": "nho", "Xe giao hàng": "nho", "Khác": "vua"}

PHIEN_BAN_CAM_KET = "v889-1"
CAM_KET = (
	"Dùng đúng việc được giao, giữ gìn, không cho người ngoài mượn, không cầm cố, bán, tự ý sửa.",
	"Hỏng, mất thì báo ngay trên app trong ngày; mất do trộm cắp thì báo công an và nộp giấy xác nhận.",
	"Ảnh, video, dữ liệu làm bằng máy là của công ty; không đăng, không chép cho người ngoài khi chưa được duyệt. "
	"Ảnh khách, đồng nghiệp chỉ dùng đúng việc của công ty.",
	"Trả đủ máy và món kèm khi công ty yêu cầu, khi đổi bộ phận, chậm nhất ngày làm cuối; chép dữ liệu về "
	"kho lưu trữ của công ty rồi mới xoá trên máy.",
	"Làm hỏng, mất thì bồi thường theo Điều 129, 130 Bộ luật Lao động và Nội quy lao động; chiếm giữ trái phép "
	"có thể bị xử lý theo Điều 175 Bộ luật Hình sự.",
)

CAN_CU = (
	"Bộ luật Dân sự số 91/2015/QH13;",
	"Bộ luật Lao động số 45/2019/QH14: Điều 21 (thoả thuận bảo vệ bí mật kinh doanh), Điều 102 (khấu trừ tiền lương), "
	"Điều 118 (nội quy lao động), Điều 125 (sa thải), Điều 129, Điều 130 (bồi thường thiệt hại và trình tự xử lý);",
	"Nghị định số 145/2020/NĐ-CP hướng dẫn Bộ luật Lao động về điều kiện lao động và quan hệ lao động;",
	"Luật Giao dịch điện tử số 20/2023/QH15; Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15;",
	"Nội quy lao động, quy chế quản lý tài sản của Công ty và hợp đồng lao động của Bên nhận.",
)
DIEU = (
	("Điều 2. Trách nhiệm của Bên nhận", (
		"Sử dụng đúng mục đích công việc được giao; giữ gìn, bảo quản; không cho người ngoài mượn, không cầm cố, không bán, "
		"không tự ý sửa chữa.",
		"Mang tài sản ra khỏi nơi làm việc chỉ khi phục vụ công việc; cất vào nơi Công ty quy định nếu có.",
		"Hư hỏng, mất mát: báo ngay trên ứng dụng trong ngày phát hiện; mất do trộm cắp thì báo công an nơi xảy ra và nộp "
		"giấy xác nhận cho Công ty.")),
	("Điều 3. Bảo mật thông tin, dữ liệu", (
		"Ảnh, video, tệp gốc, dữ liệu tạo ra bằng tài sản trong thời gian làm việc thuộc quyền của Công ty. Không đăng tải, "
		"sao chép, chuyển cho bên thứ ba khi chưa được Công ty duyệt.",
		"Hình ảnh khách hàng, nhân viên là dữ liệu cá nhân: chỉ dùng cho mục đích Công ty đã thông báo, theo Luật Bảo vệ dữ "
		"liệu cá nhân.",
		"Khi trả tài sản: chép toàn bộ dữ liệu về kho lưu trữ của Công ty, sau đó xoá trên thiết bị; không giữ bản sao riêng.",
		"Nghĩa vụ bảo mật còn hiệu lực sau khi chấm dứt hợp đồng lao động.")),
	("Điều 4. Bồi thường thiệt hại", (
		"Làm hư hỏng tài sản: bồi thường theo Điều 129 Bộ luật Lao động. Trường hợp do sơ suất, giá trị thiệt hại không quá "
		"10 tháng lương tối thiểu vùng: bồi thường nhiều nhất 3 tháng tiền lương, khấu trừ hằng tháng không quá 30% tiền lương "
		"thực trả tháng đó (Điều 102).",
		"Làm mất tài sản: bồi thường một phần hoặc toàn bộ theo giá thị trường hoặc theo Nội quy lao động.",
		"Không phải bồi thường khi thiệt hại do thiên tai, hoả hoạn, dịch bệnh, sự kiện bất khả kháng mà đã áp dụng mọi biện "
		"pháp cần thiết.",
		"Việc xem xét, quyết định mức bồi thường theo trình tự của Nội quy lao động (Điều 130), có xem xét lỗi, mức thiệt hại "
		"thực tế, hoàn cảnh của Bên nhận. Công ty không giữ bản chính giấy tờ, không giữ lương để ép trả tài sản.")),
	("Điều 5. Xử lý vi phạm", (
		"Vi phạm cam kết này bị xử lý kỷ luật theo Nội quy lao động. Trộm cắp, tham ô, cố ý gây thiệt hại nghiêm trọng tài sản, "
		"tiết lộ bí mật kinh doanh có thể bị sa thải (khoản 1 Điều 125).",
		"Được giao tài sản mà dùng vào mục đích bất hợp pháp, bỏ trốn hoặc cố tình không trả để chiếm đoạt, giá trị từ "
		"4.000.000 đồng trở lên, có thể bị truy cứu trách nhiệm hình sự về tội lạm dụng tín nhiệm chiếm đoạt tài sản (Điều 175 "
		"Bộ luật Hình sự 2015, sửa đổi 2017). Cố ý huỷ hoại tài sản theo Điều 178.",
		"Tiết lộ dữ liệu cá nhân trái phép bị xử lý theo pháp luật về bảo vệ dữ liệu cá nhân.")),
	("Điều 6. Trả lại tài sản", (
		"Bên nhận trả đủ tài sản khi Công ty yêu cầu, khi chuyển bộ phận, hoặc chậm nhất vào ngày làm việc cuối cùng khi chấm "
		"dứt hợp đồng. Kho kiểm món, chụp ảnh, ghi trên ứng dụng. Thiếu, hỏng thì xử lý theo Điều 4.",)),
	("Điều 7. Hiệu lực", (
		"Biên bản lập và xác nhận bằng phương tiện điện tử, có giá trị như văn bản theo Luật Giao dịch điện tử. Mỗi bên có một "
		"bản (gửi email và lưu trên ứng dụng); in ra ký tay khi cần.",)),
)


def _gon(s, dai=None):
	t = " ".join(str(s if s is not None else "").split())
	return t[:dai] if dai else t


def _ngay(v):
	if isinstance(v, datetime.datetime):
		return v.date()
	if isinstance(v, datetime.date):
		return v
	try:
		return datetime.date.fromisoformat(str(v or "").strip()[:10])
	except ValueError:
		return None


def doc_ds(v):
	"""Ô JSON danh sách trên dòng bàn giao (món kèm, món thiếu, nhật ký). Hỏng thì []. THUẦN."""
	if isinstance(v, list):
		return v
	try:
		r = json.loads(v or "[]")
	except (TypeError, ValueError):
		return []
	return r if isinstance(r, list) else []


def chuan_mon(v):
	"""Món kèm Kho gõ: danh sách, hoặc chữ ngăn bằng dấu phẩy, chấm phẩy, xuống dòng. Bỏ trùng, giữ
	thứ tự, tối đa 20 món, mỗi món 80 chữ. THUẦN."""
	if isinstance(v, (list, tuple)):
		tho = [str(x) for x in v]
	else:
		tho = re.split(r"[,;\n]", str(v or ""))
	ra, thay = [], set()
	for x in tho:
		x = _gon(x, TOI_DA_CHU_MON)
		k = x.lower()
		if x and k not in thay:
			thay.add(k)
			ra.append(x)
	return ra[:TOI_DA_MON]


def chuan_giao(d, hom_nay):
	"""Đọc phiếu giao màn gửi lên. Trả (sạch, lỗi). THUẦN."""
	d = d or {}
	loi = []
	nv = _gon(d.get("nhan_vien"), 140)
	if not nv:
		loi.append("Chọn người nhận trong danh sách nhân viên.")
	from vagabond.bao_tri import anh_hop_le
	a1, a2 = _gon(d.get("anh_giao_1"), 300), _gon(d.get("anh_giao_2"), 300)
	if not a1 and a2:
		a1, a2 = a2, ""
	if not a1:
		loi.append("Chụp ít nhất một ảnh tình trạng máy lúc giao.")
	if not anh_hop_le(a1) or not anh_hop_le(a2):
		loi.append("Ảnh phải chụp và tải trong app.")
	han_v = d.get("han_tra")
	han = _ngay(han_v)
	if han_v not in (None, "") and han is None:
		loi.append("Hạn trả không đọc được.")
	elif han is not None:
		hn = _ngay(hom_nay)
		if han < hn:
			loi.append("Hạn trả phải từ hôm nay trở đi.")
		elif (han - hn).days > HAN_TRA_TOI_DA_NGAY:
			loi.append("Hạn trả tối đa 3 năm. Dùng thường xuyên thì để trống.")
	sach = {"nhan_vien": nv, "mon_kem": chuan_mon(d.get("mon_kem")), "anh_giao_1": a1, "anh_giao_2": a2,
		"han_tra": han.isoformat() if han else None,
		# Mã dòng Đang giữ lúc mở màn ("" là máy ở Kho). Không gửi (bản cũ) thì không đối chiếu.
		"tu": None if d.get("tu") is None else _gon(d.get("tu"), 140)}
	return sach, loi


def kiem_giao(dang_mo, nhan_vien):
	"""Máy có giao được cho nhan_vien không. dang_mo: các dòng Chờ nhận, Đang giữ của máy (đã đọc SAU
	khoá dòng máy). Trả (dòng đang giữ sẽ chuyển đi hoặc None, lỗi). THUẦN."""
	for r in dang_mo or []:
		if r.get("trang_thai") == CHO:
			return None, "Máy đang chờ %s bấm nhận. Huỷ lần giao đó trước khi giao người khác." % (r.get("ho_ten") or "người nhận")
	giu = [r for r in (dang_mo or []) if r.get("trang_thai") == GIU]
	if giu and giu[0].get("nhan_vien") == nhan_vien:
		return None, "%s đang giữ máy này rồi." % (giu[0].get("ho_ten") or "Người này")
	return (giu[0] if giu else None), ""


def ket_qua_thu(mon_kem, mon_co):
	"""Thu về Kho: món nào trong món kèm lúc giao không có trong món Kho tích là thiếu. Trả (trạng
	thái, món thiếu). THUẦN."""
	co = set(_gon(x).lower() for x in (mon_co or []))
	thieu = [m for m in (mon_kem or []) if _gon(m).lower() not in co]
	return (THIEU if thieu else TRA), thieu


def ma_kiem(ten, nguoi, luc, bi_mat=""):
	"""Mã kiểm tra in trên biên bản để đối chiếu với app: 8 ký tự từ dòng bàn giao, tài khoản người
	nhận, giờ bấm nhận và khoá riêng của site. THUẦN."""
	h = hashlib.sha256(("%s|%s|%s|%s" % (ten, nguoi, luc, bi_mat)).encode("utf-8")).hexdigest().upper()
	return h[:4] + "-" + h[4:8]


def co_tem_cua(nhom):
	"""Cỡ tem mặc định theo nhóm máy. THUẦN."""
	k = TEM_THEO_NHOM.get(nhom or "", "vua")
	return next(c for c in CO_TEM if c["k"] == k)


def tien(n):
	"""38000000 -> 38.000.000. THUẦN."""
	try:
		return "{:,.0f}".format(float(n or 0)).replace(",", ".")
	except (TypeError, ValueError):
		return "0"


def _dmy(v, gio=False):
	s = str(v or "")
	if len(s) < 10:
		return ""
	r = "%s/%s/%s" % (s[8:10], s[5:7], s[:4])
	return ("%s %s" % (s[11:16], r)) if gio and len(s) >= 16 else r


def bien_ban_html(bg, may, cong_ty):
	"""Biên bản bàn giao tài sản máy tự lập khi người nhận bấm Nhận (ảnh duyệt 8/8, PDF mẫu 17/12).
	bg: dòng bàn giao (dict), may: dòng máy (dict), cong_ty: tên pháp nhân. Mọi chữ đều escape. THUẦN.
	Phông lấy từ nguồn chung phong_chu (đủ dấu tiếng Việt khi in PDF trên máy chủ)."""
	from vagabond.phong_chu import NGAN_XEP
	e = lambda x: escape(str(x if x is not None else ""))
	nhan = str(bg.get("nhan_luc") or "")
	mon = doc_ds(bg.get("mon_kem"))
	ma_seri = " / ".join(x for x in (may.get("name"), may.get("so_seri")) if x)
	dong = ['<tr><td>1</td><td>%s%s</td><td>%s</td><td>1</td><td>%s</td></tr>' % (
		e(may.get("ten_may")), (" (" + e(" ".join(x for x in (may.get("hang"), may.get("model")) if x)) + ")") if (may.get("hang") or may.get("model")) else "",
		e(ma_seri), e(tien(bg.get("gia_tri"))))]
	for i, m in enumerate(mon, 2):
		dong.append('<tr><td>%d</td><td>%s</td><td>kèm máy</td><td>1</td><td></td></tr>' % (i, e(m)))
	dieu = "".join('<h3>%s</h3><ol>%s</ol>' % (e(t), "".join("<li>%s</li>" % e(x) for x in ds)) for t, ds in DIEU)
	han = ("Hạn trả: " + _dmy(bg.get("han_tra")) + ".") if bg.get("han_tra") else "Hạn trả: không hạn, dùng thường xuyên cho công việc."
	ngay = _ngay(nhan) or _ngay(bg.get("giao_luc"))
	ngay_chu = ("ngày %02d tháng %02d năm %d" % (ngay.day, ngay.month, ngay.year)) if ngay else ""
	return (
		'<!doctype html><html><head><meta charset="utf-8"><title>Biên bản bàn giao %s</title><style>'
		'@page{size:A4;margin:16mm 16mm 18mm}body{font-family:%s;font-size:12.5pt;line-height:1.45;color:#000}'
		'.dau{display:flex;justify-content:space-between;text-align:center;font-size:11.5pt}h1{text-align:center;font-size:15pt;margin:14px 0 2px}'
		'.phu{text-align:center;font-style:italic;font-size:11pt;margin-bottom:10px}h3{font-size:12.5pt;margin:12px 0 4px}'
		'table{width:100%%;border-collapse:collapse;font-size:11.5pt}td,th{border:1px solid #000;padding:4px 6px;vertical-align:top}'
		'ol{margin:2px 0 2px 18px;padding:0}.ky{display:flex;justify-content:space-around;text-align:center;margin-top:18px}'
		'.dt{border:1px solid #000;padding:8px 10px;margin-top:12px;font-size:11.5pt}</style></head><body>'
		'<div class="dau"><div><b>%s</b><br>Số: %s</div><div><b>CỘNG HOÀ XÃ HỘI CHỦ NGHĨA VIỆT NAM</b><br><b>Độc lập - Tự do - Hạnh phúc</b>'
		'<br><i>TP. Hồ Chí Minh, %s</i></div></div>'
		'<h1>BIÊN BẢN BÀN GIAO TÀI SẢN<br>VÀ CAM KẾT BẢO QUẢN, BẢO MẬT</h1>'
		'<div class="phu">(máy tự lập từ ứng dụng nội bộ khi người nhận bấm Nhận tài sản)</div>'
		'<h3>Căn cứ</h3><ul>%s</ul>'
		'<h3>Các bên</h3><p>Bên giao: %s, đại diện: %s.<br>Bên nhận: %s, mã nhân viên %s%s.</p>'
		'<h3>Điều 1. Tài sản bàn giao</h3><table><tr><th>STT</th><th>Tên tài sản, phụ kiện</th><th>Mã tem / số seri</th><th>SL</th>'
		'<th>Giá trị (đ)</th></tr>%s<tr><td colspan="4"><b>Tổng giá trị</b> (giá ghi sổ, dùng làm căn cứ khi có thiệt hại)</td>'
		'<td><b>%s</b></td></tr></table><p>Ảnh tình trạng lúc giao lưu kèm biên bản trên ứng dụng. %s</p>%s'
		'<div class="dt"><b>Xác nhận điện tử</b><br>Bên giao: %s, tài khoản %s, gửi lúc %s.<br>Bên nhận: %s, tài khoản %s, bấm '
		'"Nhận tài sản" lúc %s, đã kiểm đủ %d món, đã đồng ý cam kết (phiên bản %s).<br>Mã kiểm tra: <b>%s</b> (đối chiếu trên ứng dụng, '
		'dòng bàn giao %s).</div>'
		'<div class="ky"><div><b>BÊN GIAO</b><br><i>(ký, ghi rõ họ tên nếu in)</i></div><div><b>BÊN NHẬN</b><br><i>(ký, ghi rõ họ tên nếu in)</i>'
		'</div></div></body></html>') % (
		e(bg.get("name")), NGAN_XEP, e(cong_ty), e(bg.get("name")), e(ngay_chu),
		"".join("<li>%s</li>" % e(x) for x in CAN_CU),
		e(cong_ty), e(bg.get("ten_nguoi_giao") or bg.get("nguoi_giao")),
		e(bg.get("ho_ten")), e(bg.get("nhan_vien")),
		(", bộ phận " + e(bg.get("bo_phan"))) if bg.get("bo_phan") else "",
		"".join(dong), e(tien(bg.get("gia_tri"))), e(han), dieu,
		e(bg.get("ten_nguoi_giao") or bg.get("nguoi_giao")), e(bg.get("nguoi_giao")), e(_dmy(bg.get("giao_luc"), True)),
		e(bg.get("ho_ten")), e(bg.get("nguoi_nhan")), e(_dmy(nhan, True)), 1 + len(mon), e(bg.get("phien_ban_cam_ket") or PHIEN_BAN_CAM_KET),
		e(bg.get("ma_kiem")), e(bg.get("name")))


def dong_ra(r):
	"""Một dòng bàn giao cho màn (máy, hồ sơ nhân sự, phiếu nghỉ việc). THUẦN."""
	tt = r.get("trang_thai") or ""
	return {"ma": r.get("name"), "may": r.get("thiet_bi"), "ten_may": r.get("ten_may") or r.get("thiet_bi"),
		"nhan_vien": r.get("nhan_vien") or "", "ho_ten": r.get("ho_ten") or "", "tt": tt, "mau": MAU.get(tt, "n"),
		"mon_kem": doc_ds(r.get("mon_kem")), "mon_thieu": doc_ds(r.get("mon_thieu")), "gia_tri": float(r.get("gia_tri") or 0),
		"giao_luc": str(r.get("giao_luc") or "")[:16], "nhan_luc": str(r.get("nhan_luc") or "")[:16],
		"tra_luc": str(r.get("tra_luc") or "")[:16], "han_tra": str(r.get("han_tra") or "")[:10],
		"ten_nguoi_giao": r.get("ten_nguoi_giao") or "", "anh_giao_1": r.get("anh_giao_1") or "", "anh_giao_2": r.get("anh_giao_2") or "",
		"anh_tra": r.get("anh_tra") or "", "ghi_chu_tra": r.get("ghi_chu_tra") or "",
		"thieu_da_xu_ly": 1 if r.get("thieu_da_xu_ly") else 0, "xu_ly_thieu": r.get("xu_ly_thieu") or "",
		"tu_ban_giao": r.get("tu_ban_giao") or ""}


def gom_theo_may(ds):
	"""{máy: dòng mở} từ các dòng Chờ nhận, Đang giữ. Máy có cả hai (đang chuyển người) thì người
	đang giữ đứng tên, kèm người chờ nhận. THUẦN."""
	ra = {}
	for r in ds or []:
		cu = ra.get(r["thiet_bi"])
		dong = {"ho_ten": r.get("ho_ten") or "", "nhan_vien": r.get("nhan_vien") or "", "trang_thai": r.get("trang_thai")}
		if cu is None:
			ra[r["thiet_bi"]] = dong
		elif r.get("trang_thai") == GIU:
			dong["cho"] = cu.get("ho_ten")
			ra[r["thiet_bi"]] = dong
		else:
			cu["cho"] = dong["ho_ten"]
	return ra


# ------------------------------------------------------------ phần chạm hệ

import frappe  # noqa: E402
from frappe.utils import cint, flt, getdate, now_datetime, nowdate  # noqa: E402

TRUONG = ["name", "thiet_bi", "ten_may", "nhan_vien", "ho_ten", "nguoi_nhan", "trang_thai", "mon_kem", "gia_tri", "anh_giao_1",
	"anh_giao_2", "han_tra", "tu_ban_giao", "nguoi_giao", "ten_nguoi_giao", "giao_luc", "nhan_luc", "phien_ban_cam_ket",
	"ma_kiem", "tra_luc", "nguoi_thu", "mon_thieu", "anh_tra", "ghi_chu_tra", "thieu_da_xu_ly", "xu_ly_thieu"]
VAI_KT_GD = {"Accounts Manager", "AP Kiểm soát (FIN)", "AP Giám đốc", "Giám đốc", "System Manager"}


def _bt():
	from vagabond import bao_tri
	return bao_tri


def _vai():
	return set(frappe.get_roles())


def la_kt_gd(vai=None):
	return bool(VAI_KT_GD & (vai if vai is not None else _vai()))


def _khoa_may(may):
	"""Khoá dòng máy: mọi lần giao, nhận, thu của cùng máy đi nối nhau (luật 1)."""
	if not may or not frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT_MAY, (may,)):
		frappe.throw("Không thấy máy %s." % (may or ""))


def _dang_mo(may):
	return frappe.get_all(DT, filters={"thiet_bi": may, "trang_thai": ["in", list(MO)]}, fields=TRUONG,
		order_by="creation asc", limit_page_length=0)


def _nhan_vien(ma):
	"""Nhân viên còn làm, có tài khoản app (người nhận phải tự bấm Nhận)."""
	from vagabond.ho_so_nhan_su import tai_khoan_nv

	r = frappe.db.get_value("Employee", ma, ["name", "employee_name", "status", "department"], as_dict=True)
	if not r or r.status != "Active":
		frappe.throw("Không thấy nhân viên đang làm %s." % (ma or ""))
	r.tai_khoan = tai_khoan_nv([r.name]).get(r.name)
	if not r.tai_khoan:
		frappe.throw("%s chưa có tài khoản app đang bật nên chưa tự bấm nhận được. Mời tạo tài khoản trước." % r.employee_name)
	return r


def _kiem_nguoi_nhan():
	"""Cửa của người nhận: nhân viên giao hàng, người mới mời là tài khoản web (Website User) vẫn chọn được ở ô
	Người nhận, nên phải bấm nhận và xem được biên bản của mình. Các cửa giao, thu vẫn theo bao_tri."""
	from vagabond.ho_so_nhan_su import nv_cua_tk

	u = frappe.session.user
	if not u or u == "Guest" or not nv_cua_tk(u):
		_bt()._kiem_dang_nhap()


def _nk(doc, viec, ghi=""):
	nk = doc_ds(doc.get("nhat_ky"))
	nk.append({"luc": str(now_datetime())[:19], "nguoi": frappe.session.user, "viec": viec, "ghi_chu": ghi})
	doc.nhat_ky = json.dumps(nk[-50:], ensure_ascii=False)


def _luu(doc):
	doc.flags.vgb_ban_giao = True
	if doc.is_new():
		doc.insert(ignore_permissions=True)
	else:
		doc.save(ignore_permissions=True)


def _doc_khoa(ma):
	"""Dòng bàn giao, khoá dòng máy TRƯỚC rồi mới đọc (luật 1)."""
	may = frappe.db.get_value(DT, ma, "thiet_bi")
	if not may:
		frappe.throw("Không thấy lần bàn giao %s." % (ma or ""))
	_khoa_may(may)
	return frappe.get_doc(DT, ma)


def dang_mo_theo_may(ten_may=None):
	"""{máy: người đang giữ, người chờ nhận} cho danh sách máy (một truy vấn cho cả sổ)."""
	if ten_may is not None and not list(ten_may):
		return {}
	loc = {"trang_thai": ["in", list(MO)]}
	if ten_may is not None:
		loc["thiet_bi"] = ["in", list(ten_may)]
	try:
		ds = frappe.get_all(DT, filters=loc, fields=["thiet_bi", "ho_ten", "nhan_vien", "trang_thai"],
			order_by="creation asc", limit_page_length=0)
	except Exception:
		# Bảng chưa có (site chưa migrate xong): sổ máy vẫn mở được.
		frappe.log_error(frappe.get_traceback(), "tai_san_ban_giao: doc dang mo")
		return {}
	return gom_theo_may(ds)


def _ho_so_cua(nhan_vien):
	"""Mã hồ sơ nhân sự của nhân viên, để màn máy bấm sang hồ sơ người giữ."""
	if not nhan_vien:
		return ""
	from vagabond import ho_so_nhan_su as hs
	return frappe.db.get_value(hs.DT, {"nhan_vien": nhan_vien}, "name", order_by="creation desc") or ""


def cho_chi_tiet_may(may):
	"""Khối Người giữ trên màn chi tiết máy."""
	u = frappe.session.user
	ds = frappe.get_all(DT, filters={"thiet_bi": may}, fields=TRUONG, order_by="creation desc", limit_page_length=12)
	dang = next((r for r in ds if r.trang_thai == GIU), None)
	cho = next((r for r in ds if r.trang_thai == CHO), None)
	sua = _bt().sua_duoc()
	ra = {
		"dang": dict(dong_ra(dang), ho_so=_ho_so_cua(dang.nhan_vien)) if dang else None,
		"cho": dict(dong_ra(cho), ho_so=_ho_so_cua(cho.nhan_vien)) if cho else None,
		"lich_su": [dong_ra(r) for r in ds if r.trang_thai not in MO][:10],
		# Ai bấm được gì: Kho giao, thu; người đang giữ tự chuyển cho người khác.
		"giao_duoc": 1 if (sua or (dang and dang.nguoi_nhan == u)) and not cho else 0,
		"thu_duoc": 1 if sua and dang else 0,
		"huy_duoc": 1 if cho and (sua or cho.nguoi_giao == u) else 0,
		"nhan_duoc": 1 if cho and cho.nguoi_nhan == u else 0,
		"xem_bien_ban": 1 if (sua or la_kt_gd() or (dang and dang.nguoi_nhan == u)) else 0,
		"xu_ly_duoc": 1 if la_kt_gd() else 0,
	}
	return ra


@frappe.whitelist()
def ds_nhan_vien():
	"""Người nhận: nhân viên đang làm có tài khoản app (ô chọn có tìm trên màn Bàn giao). Tài khoản đọc ở hồ sơ
	nhân sự: user_id của Nhân viên cố ý để trống, lọc theo ô đó thì danh sách không có ai (31/12/2026)."""
	from vagabond.ho_so_nhan_su import tai_khoan_nv

	_bt()._kiem_dang_nhap()
	ds = frappe.get_all("Employee", filters={"status": "Active"},
		fields=["name", "employee_name", "department", "designation"], order_by="employee_name asc", limit_page_length=0)
	tk = tai_khoan_nv([r.name for r in ds])
	return [{"ma": r.name, "ten": r.employee_name, "phu": " · ".join(x for x in (
		(r.department or "").split(" - ")[0], r.designation or "") if x)} for r in ds if r.name in tk]


@frappe.whitelist(methods=["POST"])
def ban_giao(may=None, du_lieu=None):
	"""Giao máy cho một nhân viên: tạo dòng Chờ nhận. Kho, quản lý, giám đốc; hoặc người đang giữ
	tự chuyển cho người khác (người mới bấm nhận thì mới đổi người chịu trách nhiệm)."""
	bt = _bt()
	bt._kiem_dang_nhap()
	p, loi = chuan_giao(bt.doc_json(du_lieu), nowdate())
	if loi:
		frappe.throw("Phiếu còn thiếu:<br>" + "<br>".join(loi))
	_khoa_may(may)
	m = frappe.db.get_value(DT_MAY, may, ["name", "ten_may", "ngung", "gia_tri"], as_dict=True)
	if cint(m.ngung):
		frappe.throw("Máy đã ngưng dùng, không giao được.")
	cu, l = kiem_giao(_dang_mo(may), p["nhan_vien"])
	if l:
		frappe.throw(l)
	# Codex #846: màn mở lúc người giữ là X; tới lúc bấm giao người giữ đã đổi thì không giao từ người mới.
	if p["tu"] is not None and p["tu"] != ((cu or {}).get("name") or ""):
		frappe.throw("Người giữ máy vừa đổi trên máy khác. Mở lại máy rồi giao lại.")
	if not bt.sua_duoc() and not (cu and cu.get("nguoi_nhan") == frappe.session.user):
		frappe.throw("Chỉ Kho, quản lý, giám đốc hoặc người đang giữ máy mới giao được.", frappe.PermissionError)
	nv = _nhan_vien(p["nhan_vien"])
	bt._kiem_anh_co([p["anh_giao_1"], p["anh_giao_2"]])
	doc = frappe.new_doc(DT)
	doc.update({"thiet_bi": may, "ten_may": m.ten_may, "nhan_vien": nv.name, "ho_ten": nv.employee_name, "nguoi_nhan": nv.tai_khoan,
		"trang_thai": CHO, "mon_kem": json.dumps(p["mon_kem"], ensure_ascii=False), "gia_tri": flt(m.gia_tri),
		"anh_giao_1": p["anh_giao_1"], "anh_giao_2": p["anh_giao_2"], "han_tra": p["han_tra"],
		"tu_ban_giao": cu.get("name") if cu else None, "nguoi_giao": frappe.session.user,
		"ten_nguoi_giao": bt._ten(frappe.session.user), "giao_luc": now_datetime()})
	_nk(doc, "Giao" if not cu else "Chuyển từ " + (cu.get("ho_ten") or ""))
	_luu(doc)
	return cho_chi_tiet_may(may)


@frappe.whitelist(methods=["POST"])
def huy(ma=None):
	"""Huỷ lần giao chưa ai bấm nhận (giao nhầm người)."""
	_bt()._kiem_dang_nhap()
	doc = _doc_khoa(ma)
	if doc.trang_thai != CHO:
		frappe.throw("Lần giao này đã %s, không huỷ được." % (doc.trang_thai or "").lower())
	if not (_bt().sua_duoc() or doc.nguoi_giao == frappe.session.user):
		frappe.throw("Chỉ Kho hoặc người đã giao mới huỷ được.", frappe.PermissionError)
	doc.trang_thai = HUY
	doc.huy_luc = now_datetime()
	_nk(doc, "Huỷ")
	_luu(doc)
	return cho_chi_tiet_may(doc.thiet_bi)


@frappe.whitelist(methods=["POST"])
def nhan(ma=None, dong_y=None):
	"""Người nhận tự bấm Nhận tài sản: đồng ý cam kết là ký điện tử (Luật Giao dịch điện tử 2023).
	CHỈ đúng tài khoản của nhân viên được giao, kể cả giám đốc không bấm thay được."""
	_kiem_nguoi_nhan()
	if str(dong_y) not in ("1", "true", "True"):
		frappe.throw("Đọc cam kết và tích Tôi đã kiểm đủ và đồng ý trước khi nhận.")
	doc = _doc_khoa(ma)
	u = frappe.session.user
	if doc.nguoi_nhan != u:
		frappe.throw("Chỉ chính người được giao mới bấm nhận được.", frappe.PermissionError)
	if doc.trang_thai != CHO:
		frappe.throw("Lần giao này đã %s." % (doc.trang_thai or "").lower())
	from vagabond.ho_so_nhan_su import nv_cua_tk

	if doc.nhan_vien not in nv_cua_tk(u):
		frappe.throw("Tài khoản này không còn gắn với nhân viên được giao. Báo Kho giao lại.", frappe.PermissionError)
	cu = None
	if doc.tu_ban_giao:
		cu = frappe.get_doc(DT, doc.tu_ban_giao)
		if cu.trang_thai != GIU:
			frappe.throw("Người giữ trước đã trả máy về Kho. Báo Kho giao lại.")
	bay = now_datetime()
	doc.trang_thai = GIU
	doc.nhan_luc = bay
	doc.phien_ban_cam_ket = PHIEN_BAN_CAM_KET
	doc.cam_ket = "\n".join(CAM_KET)
	doc.ma_kiem = ma_kiem(doc.name, u, str(bay)[:19], frappe.local.conf.get("encryption_key") or "")
	_nk(doc, "Nhận", "đồng ý cam kết " + PHIEN_BAN_CAM_KET)
	# Codex #846: chốt biên bản đúng lúc nhận (tên máy, seri, bộ phận lúc ký); xem, in, email về sau
	# đều dùng bản này dù máy được sửa thông tin sau đó.
	doc.bien_ban_html = _bien_ban(frappe._dict(doc.as_dict()))
	_luu(doc)
	if cu:
		cu.trang_thai = CHUYEN
		cu.tra_luc = bay
		_nk(cu, "Chuyển cho " + (doc.ho_ten or ""))
		_luu(cu)
	_gui_bien_ban(doc)
	return cua_toi()


@frappe.whitelist(methods=["POST"])
def thu_ve(may=None, du_lieu=None):
	"""Kho thu máy về: tích món còn đủ, chụp ảnh. Thiếu món thì Trả thiếu, Kế toán hoặc giám đốc xử
	lý. Đang chờ người khác nhận (chuyển dở) thì huỷ luôn lần chuyển đó."""
	bt = _bt()
	bt._kiem_sua()
	d = bt.doc_json(du_lieu)
	anh = _gon(d.get("anh_tra"), 300)
	if not anh or not bt.anh_hop_le(anh):
		frappe.throw("Chụp ảnh máy lúc thu về.")
	_khoa_may(may)
	mo = _dang_mo(may)
	giu = next((r for r in mo if r.trang_thai == GIU), None)
	if not giu:
		frappe.throw("Máy không có ai đang giữ.")
	# Codex #846: món kèm đã kiểm là của lần giao đang mở trên màn; người giữ đổi giữa chừng thì dừng.
	ma = _gon(d.get("ma"), 140)
	if not ma or ma != giu.name:
		frappe.throw("Người giữ máy vừa đổi (%s). Mở lại máy rồi kiểm món lại." % (giu.ho_ten or ""))
	bt._kiem_anh_co([anh])
	doc = frappe.get_doc(DT, giu.name)
	tt, thieu = ket_qua_thu(doc_ds(doc.mon_kem), chuan_mon(d.get("mon_co") or []))
	doc.trang_thai = tt
	doc.tra_luc = now_datetime()
	doc.nguoi_thu = frappe.session.user
	doc.anh_tra = anh
	doc.mon_thieu = json.dumps(thieu, ensure_ascii=False)
	doc.ghi_chu_tra = str(d.get("ghi_chu") or "").strip()[:TOI_DA_GHI]
	_nk(doc, "Thu về Kho", ("thiếu " + ", ".join(thieu)) if thieu else "đủ món")
	_luu(doc)
	for r in mo:
		if r.trang_thai == CHO:
			c = frappe.get_doc(DT, r.name)
			c.trang_thai = HUY
			c.huy_luc = now_datetime()
			_nk(c, "Huỷ", "máy đã thu về Kho")
			_luu(c)
	return cho_chi_tiet_may(may)


@frappe.whitelist(methods=["POST"])
def xu_ly_thieu(ma=None, ghi_chu=None):
	"""Kế toán hoặc giám đốc ghi cách xử lý món thiếu (đã tìm thấy, bồi thường theo biên bản...)."""
	_bt()._kiem_dang_nhap()
	if not la_kt_gd():
		frappe.throw("Chỉ Kế toán hoặc giám đốc xử lý món thiếu.", frappe.PermissionError)
	ghi = str(ghi_chu or "").strip()[:TOI_DA_GHI]
	if len(ghi) < 3:
		frappe.throw("Ghi cách xử lý, ví dụ: đã tìm thấy sạc, Kho nhận lại.")
	doc = _doc_khoa(ma)
	if doc.trang_thai != THIEU or cint(doc.thieu_da_xu_ly):
		frappe.throw("Lần trả này không còn món thiếu chờ xử lý.")
	doc.thieu_da_xu_ly = 1
	doc.xu_ly_thieu = ghi
	_nk(doc, "Xử lý món thiếu", ghi)
	_luu(doc)
	return dong_ra(doc.as_dict())


def cua_nhan_vien(nhan_vien):
	"""Tài sản của một nhân viên (hoặc danh sách mã nhân viên cùng một tài khoản): đang giữ, chờ nhận, đã trả
	(10 lần gần nhất). Hồ sơ nhân sự và phiếu nghỉ việc cùng đọc ở đây."""
	if not nhan_vien:
		return {"dang_giu": [], "cho_nhan": [], "da_tra": [], "tong_gia_tri": 0}
	ma = [nhan_vien] if isinstance(nhan_vien, str) else list(nhan_vien)
	ds = frappe.get_all(DT, filters={"nhan_vien": ["in", ma], "trang_thai": ["!=", HUY]}, fields=TRUONG,
		order_by="creation desc", limit_page_length=0)
	dang = [dong_ra(r) for r in ds if r.trang_thai == GIU]
	return {"dang_giu": dang, "cho_nhan": [dong_ra(r) for r in ds if r.trang_thai == CHO],
		"da_tra": [dong_ra(r) for r in ds if r.trang_thai not in MO][:10],
		"tong_gia_tri": sum(x["gia_tri"] for x in dang)}


def con_giu_theo_nv(ds_nv):
	"""{nhân viên: [{ma, may, ten_may, tt}]} tài sản đang giữ hoặc chờ nhận (phiếu nghỉ việc)."""
	ds_nv = [x for x in (ds_nv or []) if x]
	if not ds_nv:
		return {}
	ra = {}
	for r in frappe.get_all(DT, filters={"nhan_vien": ["in", ds_nv], "trang_thai": ["in", list(MO)]},
			fields=["name", "thiet_bi", "ten_may", "nhan_vien", "trang_thai"], order_by="creation asc", limit_page_length=0):
		ra.setdefault(r.nhan_vien, []).append({"ma": r.name, "may": r.thiet_bi, "ten_may": r.ten_may, "tt": r.trang_thai})
	return ra


@frappe.whitelist()
def cua_toi():
	"""Tài sản của chính người đang đăng nhập, kèm cam kết để bấm nhận."""
	from vagabond.ho_so_nhan_su import nv_cua_tk

	_kiem_nguoi_nhan()
	u = frappe.session.user
	kq = cua_nhan_vien(nv_cua_tk(u))
	# Người nhận đọc hướng dẫn máy trước khi bấm nhận và trong lúc giữ (anh Việt 31/12/2026). Trả máy rồi thì thôi.
	hd = _bt().huong_dan_cua({x["may"] for x in kq["cho_nhan"] + kq["dang_giu"]})
	for x in kq["cho_nhan"] + kq["dang_giu"]:
		x["huong_dan"] = (hd.get(x["may"]) or {}).get("bai") or []
	return dict(kq, cam_ket=list(CAM_KET), phien_ban=PHIEN_BAN_CAM_KET,
		# Màn chi tiết máy chỉ mở cho System User; người nhận là tài khoản web thì nhận xong về hồ sơ của mình.
		xem_may=1 if frappe.db.get_value("User", u, "user_type") == "System User" else 0)


@frappe.whitelist()
def bien_ban(ma=None):
	"""HTML biên bản để xem, in. Người nhận, Kho, Kế toán, giám đốc."""
	_kiem_nguoi_nhan()
	r = frappe.db.get_value(DT, ma, TRUONG, as_dict=True)
	if not r or not r.nhan_luc:
		frappe.throw("Lần bàn giao này chưa có biên bản (người nhận chưa bấm nhận).")
	if not (r.nguoi_nhan == frappe.session.user or _bt().sua_duoc() or la_kt_gd()):
		frappe.throw("Chỉ người nhận, Kho, Kế toán hoặc giám đốc xem được biên bản.", frappe.PermissionError)
	return {"html": frappe.db.get_value(DT, ma, "bien_ban_html") or _bien_ban(r)}


def _bien_ban(r):
	m = frappe.db.get_value(DT_MAY, r.thiet_bi, ["name", "ten_may", "hang", "model", "so_seri"], as_dict=True) or {}
	r = dict(r)
	r["bo_phan"] = (frappe.db.get_value("Employee", r.get("nhan_vien"), "department") or "").split(" - ")[0]
	cong_ty = frappe.defaults.get_global_default("company") or "The Vagabond Pâtisserie"
	return bien_ban_html(r, dict(m), cong_ty)


def _email_ke_toan():
	"""Email Kế toán nhận bản biên bản: người dùng đang bật mang vai Accounts Manager."""
	ds = frappe.get_all("Has Role", filters={"role": "Accounts Manager", "parenttype": "User"}, pluck="parent", limit_page_length=0)
	if not ds:
		return []
	return frappe.get_all("User", filters={"name": ["in", ds], "enabled": 1, "user_type": "System User"}, pluck="email",
		limit_page_length=0)


def _gui_bien_ban(doc):
	"""Gửi biên bản cho người nhận và Kế toán. Lỗi gửi thư không làm hỏng lần nhận (đã ghi sổ)."""
	if frappe.flags.vagabond_kiem_that:
		return
	try:
		nhan = frappe.db.get_value("User", doc.nguoi_nhan, "email")
		gui = sorted(set([x for x in [nhan] + _email_ke_toan() if x]))
		if not gui:
			return
		from vagabond import thu_khung
		tieu = "Biên bản bàn giao tài sản %s - %s" % (doc.ten_may, doc.ho_ten)
		than = thu_khung.doan("%s đã bấm Nhận tài sản trên ứng dụng. Biên bản đính kèm thư này, mở bằng trình duyệt để xem hoặc in." % thu_khung.h(doc.ho_ten or "")) + \
			thu_khung.cap([(k, thu_khung.h(v)) for k, v in (("Tài sản", doc.ten_may), ("Giá trị", thu_khung.tien(doc.gia_tri) + " đ"),
				("Người giao", doc.ten_nguoi_giao or doc.nguoi_giao), ("Lúc nhận", str(doc.nhan_luc or "")[:16]), ("Mã kiểm tra", doc.ma_kiem))])
		frappe.sendmail(recipients=gui, subject=tieu, message=thu_khung.khung(tieu, than, chan="ncc", nhan="Bàn giao tài sản", banner="ban_giao_tai_san"),
			attachments=[{"fname": "bien-ban-%s.html" % doc.name, "fcontent": doc.bien_ban_html or _bien_ban(frappe._dict(doc.as_dict()))}],
			reference_doctype=DT, reference_name=doc.name, now=False)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "tai_san_ban_giao: gui bien ban")


def viec(nguoi, vai):
	"""Việc cần làm loại tai_san: người được giao chưa bấm nhận (quá 1 ngày là trễ); Kế toán, giám đốc
	thấy lần trả thiếu món chưa xử lý."""
	from vagabond import viec_tu_dong as vtd
	ra = []
	hn = getdate(nowdate())
	for r in frappe.get_all(DT, filters={"nguoi_nhan": nguoi, "trang_thai": CHO}, fields=["name", "thiet_bi", "ten_may", "ten_nguoi_giao", "giao_luc"],
			limit_page_length=0):
		tre = (hn - getdate(r.giao_luc)).days >= NHAC_NHAN_SAU_NGAY if r.giao_luc else False
		d = vtd.dong_viec("tai_san", r.name, "Nhận tài sản", "%s giao, bấm Nhận tài sản" % (r.ten_nguoi_giao or "Kho"),
			str(r.giao_luc or "")[:10], tre)
		d["tt"] = "qua_han" if tre else "cho_nhan"
		d["tieu_de"] = r.ten_may
		d["may"] = r.thiet_bi
		ra.append(d)
	if la_kt_gd(vai):
		for r in frappe.get_all(DT, filters={"trang_thai": THIEU, "thieu_da_xu_ly": 0}, fields=["name", "thiet_bi", "ten_may", "ho_ten", "tra_luc",
				"mon_thieu"], limit_page_length=0):
			d = vtd.dong_viec("tai_san", r.name, "Tài sản trả thiếu", "%s trả thiếu: %s" % (r.ho_ten, ", ".join(doc_ds(r.mon_thieu))[:120]),
				str(r.tra_luc or "")[:10], True)
			d["ben_cho"] = "Kế toán"
			d["tieu_de"] = r.ten_may
			d["may"] = r.thiet_bi
			ra.append(d)
	return ra
