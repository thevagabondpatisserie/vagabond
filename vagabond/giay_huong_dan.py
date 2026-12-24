"""Tờ giấy Hướng dẫn chế biến: bếp ghi tay MỘT LẦN cho mỗi món, chụp cả hai mặt, máy nhập Nháp.

Anh Việt 22 và 23/12/2026: in ra cho bếp ghi luôn, ghi theo mẻ lớn bếp làm thật, siết chặt
hơn bản vẽ đầu. Luật ghi chặt nằm ở docs/nghiep-vu/to-giay-huong-dan-che-bien.md.

Ô chọn trên tờ lấy thẳng từ danh mục an_toan_mon.danh_muc() nên luôn trùng màn Hướng dẫn chế
biến. Mỗi chặng hạn dùng có ô "Không áp dụng" riêng: app phân biệt 0 (Không áp dụng) với chưa
chọn, tờ giấy cũng phải phân biệt, ô trống nghĩa là bếp chưa trả lời.

Tệp này THUẦN (không chạm Frappe). Đọc hệ thống ở giay_bep.py. Ca kiểm thu_to_huong_dan_989.py.
"""
from vagabond.an_toan_mon import danh_muc
from vagabond.giay_bep_thuan import _CSS_DEN_TRANG, _GOI_IN, e, so_vn, ten_dong_in, ten_gon

# Mặt 1 vừa 12 dòng nguyên liệu, trong đó luôn chừa 2 dòng ghi thêm.
DONG_MAT_1 = 12
DONG_THEM = 2
DONG_NOI = 28
BUOC_MAT_2 = 9
BUOC_NOI = 16
# Hai chặng viết số giờ kèm số ngày: đọc nhầm một chữ số trong ảnh là lệch nhau ngay.
CHANG_HAI_LAN = ("chinh", "dong", "sau_ra_dong")
TIEU_CHI_NHIN = 5
# Tên song ngữ dài hơn mức này thì xuống hai dòng: thu chữ để vẫn vừa một dòng kẻ, mặt 1 không tràn trang.
TEN_MOT_DONG = 38

_CSS = """
@page { size: A4; margin: 9mm 11mm; }
* { box-sizing: border-box; }
body { font-family: "Be Vietnam Pro", "Noto Sans", Arial, sans-serif; color: #1d2324; margin: 0; font-size: 9.6pt; line-height: 1.3; }
.mat { page-break-after: always; } .mat:last-child { page-break-after: auto; }
.dau { display: flex; justify-content: space-between; align-items: center; gap: 10px; border-bottom: 2.5px solid #1d2324; padding-bottom: 4px; }
.dau h1 { font-size: 14pt; margin: 0; line-height: 1.15; } .dau h1.dai { font-size: 10.6pt; line-height: 1.05; }
.dau .nho { font-size: 8.6pt; color: #4a5455; margin-top: 2px; }
.mato { flex: none; font-family: "DejaVu Sans Mono", monospace; font-size: 15pt; font-weight: 700; border: 2px solid #1d2324; padding: 1px 9px; border-radius: 4px; }
.luat { margin: 5px 0; padding: 4px 8px; border: 1.5px solid #1d2324; border-radius: 5px; font-size: 8.8pt; line-height: 1.35; }
table { border-collapse: collapse; width: 100%; }
td, th { border: 1.1px solid #1d2324; padding: 0 6px; text-align: left; vertical-align: middle; }
th { font-size: 8.8pt; padding: 2px 6px; }
td.n { font-weight: 600; } td.n small { display: block; font-weight: 400; font-size: 8pt; color: #4a5455; line-height: 1.15; }
h2 { font-size: 10.8pt; margin: 7px 0 2px; } h2 span { font-weight: 400; font-size: 8.6pt; color: #4a5455; }
.nl td { height: 22px; } .nl td.stt { width: 6%; text-align: center; font-weight: 700; }
.nl td.cu { width: 17%; text-align: right; color: #4a5455; } .nl td.can { width: 21%; }
.nl td.dai, .nl td.dai small { font-size: 7.8pt; line-height: 1; }
.han td { height: 24px; } .buoc td { height: 41px; } .buoc td.stt { width: 5%; text-align: center; font-weight: 700; }
.thong td { height: 25px; }
.o { display: inline-block; white-space: nowrap; margin: 2px 9px 2px 0; }
.o i { display: inline-block; width: 12px; height: 12px; border: 1.4px solid #1d2324; margin-right: 4px; vertical-align: -2px; }
.k { display: inline-block; border-bottom: 1.1px solid #1d2324; height: 16px; vertical-align: bottom; }
.d { margin-top: 1px; } .chan { margin-top: 6px; display: flex; gap: 12px; }
.chan div { flex: 1; border: 1.2px solid #1d2324; height: 42px; padding: 3px 7px; font-size: 8.6pt; color: #4a5455; }
small.note { display: block; font-size: 8pt; line-height: 1.1; color: #4a5455; }
"""


def _o(ten):
	return '<span class="o"><i></i>%s</span>' % e(ten)


def _gach(mm):
	return '<span class="k" style="width:%dmm"></span>' % mm


def _o_khac(mm):
	"""Ô Khác liền chỗ ghi, không rớt dòng tách nhau."""
	return '<span class="o"><i></i>Khác: %s</span>' % _gach(mm)


def don_vi(dvt):
	"""Tên đơn vị in trong ô: Gram thành gram, còn lại giữ chữ thường. THUẦN."""
	return str(dvt or "").strip().lower() or "gram"


def so_mat_noi(so_dong):
	"""Số mặt nguyên liệu nối thêm, đủ chỗ cho mọi dòng công thức và DONG_THEM dòng ghi tay. THUẦN."""
	con = int(so_dong or 0) + DONG_THEM - DONG_MAT_1
	return 0 if con <= 0 else -(-con // DONG_NOI)


def _dau(m, mat, so_mat):
	"""Đầu mọi mặt mang cùng tên món, mã, số công thức: chụp rời vẫn ghép đúng món."""
	trong = not m.get("ma")
	ten = "HƯỚNG DẪN CHẾ BIẾN" + ("" if trong else ": " + e(ten_gon(m.get("ten"))))
	dong = "Mặt %d trên %d. " % (mat, so_mat)
	if trong:
		dong += "Tên món " + _gach(70) + " Mã " + _gach(28)
	else:
		dong += "Công thức %s. Chụp đủ các mặt gửi quản lý." % e(m.get("bom") or "chưa có")
	dai = ' class="dai"' if len(ten_gon(m.get("ten"))) > TEN_MOT_DONG else ""
	return '<div class="dau"><div><h1%s>%s</h1><div class="nho">%s</div></div>%s</div>' % (
		dai, ten, dong, "" if trong else '<span class="mato">%s</span>' % e(m["ma"]))


def _dong_nl(m, tu, den, tong):
	"""Các dòng nguyên liệu từ tu tới trước den, rồi dòng trống tới đủ tong; số thứ tự liền nhau."""
	cac = m.get("dong") or []
	ten = ten_dong_in(cac)
	ra = []
	for i in range(tu, tu + tong):
		if i < den:
			d = cac[i]
			ma = d.get("ma") or ""
			dv = don_vi(d.get("dvt"))
			note = (d.get("note") or "").strip()
			dai = len(ten[i]) + (12 if ma.startswith("BTP") else 0) > TEN_MOT_DONG
			ra.append('<tr><td class="stt">%d</td><td%s>%s%s</td><td class="cu">%s %s</td><td class="can"><span class="dvr">%s</span></td><td>%s</td></tr>' % (
				i + 1, ' class="dai"' if dai else "", e(ten[i]), " <small>(%s)</small>" % e(ma) if ma.startswith("BTP") else "",
				so_vn(d.get("sl")), e(dv), e(dv), '<small class="note">%s</small>' % e(note) if note else ""))
		else:
			ra.append('<tr class="them"><td class="stt">%d</td><td></td><td class="cu"></td><td class="can"><span class="dvr">gram</span></td><td></td></tr>' % (i + 1))
	return "".join(ra)


def _bang_nl(m, tu, den, tong):
	me = "%s %s" % (so_vn(m.get("me")), e(don_vi(m.get("dvt")))) if m.get("ma") else _gach(16)
	return ('<table class="nl"><tr><th>Số</th><th>Nguyên liệu<small>thiếu thì ghi thêm dòng trống, đủ tên</small></th>'
		'<th>Công thức<small>cho %s</small></th><th>★ Cân cho mẻ lớn<small>số cân thật lúc lấy ra</small></th>'
		'<th>Ghi chú<small>hàng thay, tách từ</small></th></tr>%s</table>') % (me, _dong_nl(m, tu, den, tong))


def _bang_buoc(tu, so):
	dong = "".join('<tr><td class="stt">%d</td><td></td><td></td><td></td><td></td><td></td></tr>' % i for i in range(tu, tu + so))
	return ('<table class="buoc"><tr><th>#</th><th style="width:14%%">★ Cho vào<small>số nguyên liệu</small></th>'
		'<th>★ Làm gì<small>máy, tốc độ, thao tác</small></th><th style="width:9%%">★ Phút</th><th style="width:11%%">★ Nhiệt độ<small>°C</small></th>'
		'<th style="width:24%%">★ Xong khi<small>nhìn, sờ, đo thấy gì</small></th></tr>%s</table>') % dong


def _han(dm):
	dong = ""
	for c in dm["chang"]:
		chinh = c["ma"] == "chinh"
		hai = "bằng %s ngày %s giờ" % (_gach(9), _gach(9)) if c["ma"] in CHANG_HAI_LAN else ""
		# Chặng chính bắt buộc có số (an_toan_mon từ chối 0) nên không in ô Không áp dụng.
		khac = "" if chinh else _o("Không áp dụng") + (_o(c["chu_am"]) if c["chu_am"] else "")
		dong += '<tr><td class="n" style="width:36%%">%s%s</td><td style="width:16%%"%s>%s giờ</td><td>%s%s</td></tr>' % (
			"★ " if chinh else "", e(c["ten"]), ' class="vang"' if chinh else "", _gach(14), hai + ("&nbsp;&nbsp; " if hai and khac else ""), khac)
	return '<table class="han">%s</table>' % dong


def _mat_1(m, dm, so_mat):
	dv = don_vi(m.get("dvt"))
	theo_cai = bool(m.get("ma")) and dv != "gram"
	me = ('<table class="thong"><tr><td class="n" style="width:21%%">★ Tổng lấy ra</td><td style="width:27%%"><span class="dvr">gram</span></td>'
		'<td class="n" style="width:24%%">★ Phần bỏ đi<small>không có thì ghi 0</small></td><td><span class="dvr">gram</span></td></tr>'
		'<tr><td class="n">★ Phần dùng được</td><td class="vang"><span class="dvr">gram</span></td>'
		'<td class="n">%sRa bao nhiêu<small>số cái và size, khuôn</small></td><td%s><span class="dvr">%s</span></td></tr></table>') % (
			"★ " if theo_cai else "", ' class="vang"' if theo_cai else "", e(dv) if theo_cai else "cái")
	nhom = lambda k: "".join(_o(x["ten"]) for x in dm[k])
	return '<div class="mat">%s%s<h2>1. Một mẻ lớn <span>cỡ mẻ bếp làm thật hằng ngày</span></h2>%s<h2>2. Nguyên liệu cho mẻ lớn</h2>%s%s%s</div>' % (
		_dau(m, 1, so_mat),
		'<div class="luat"><b>Ô trống là chưa ghi, tờ sẽ trả lại.</b> Không dùng thì đánh dấu Không áp dụng, Không có, hoặc gạch ngang "-". '
		'Sửa số: gạch ngang số cũ, ghi số mới bên cạnh, ký tắt. Ô ★ bắt buộc.</div>',
		me, _bang_nl(m, 0, min(len(m.get("dong") or []), DONG_MAT_1), DONG_MAT_1),
		'<h2>3. Hạn dùng <span>ghi SỐ GIỜ. Có trữ đông thì phải ghi sau rã đông</span></h2>'
		'<div class="d"><b>★ Tính từ lúc (chọn một):</b> %s%s</div>%s' % (nhom("moc"), _o_khac(22), _han(dm)),
		'<h2>4. Bảo quản</h2><div class="d"><b>★ Để ở (chọn một):</b> %s%s</div>' % (nhom("bao_quan"), _o_khac(24)) +
		'<div class="d"><b>★ Cách đựng:</b> %s%s</div>' % (nhom("dung"), _o("Không có")) +
		'<div class="d"><b>★ Rã đông:</b> %s%s trong %s phút &nbsp; <b>★ Cấp đông lại:</b> %s%s</div>' % (
			_o("Không cần"), nhom("ra_dong_o"), _gach(13), _o("Được"), _o("Không được")) +
		'<div class="d"><b>★ Dặn khách:</b> %s%s</div>' % (nhom("khach"), _o("Không có")) +
		'<h2>5. Lẫn vết và lưu ý <span>chỉ đánh dấu thứ KHÔNG có trong món nhưng chung bàn, chung máy. Dị ứng của nguyên liệu máy tự suy</span></h2>'
		'<div class="d"><b>★ Có thể lẫn:</b> %s%s</div><div class="d"><b>★ Lưu ý:</b> %s%s</div>' % (
			"".join(_o(x["ten"].split(" (")[0]) for x in dm["di_ung"]), _o("Không có"), nhom("an_kieng"), _o("Không có")))


def _mat_2(m, dm, so_mat):
	do = "".join('<tr><td class="n" style="width:38%%">%s<small>%s</small></td><td style="width:38%%">từ %s đến %s</td><td>%s</td></tr>' % (
		e(x["ten"]), e(x["cho"]), _gach(16), _gach(16), e(x["dvt"])) for x in dm["so_do"])
	nhin = "".join('<tr><td style="width:38%"></td><td></td></tr>' for _ in range(TIEU_CHI_NHIN))
	return ('<div class="mat">%s<h2>6. Các bước làm <span>mỗi nguyên liệu ở mục 2 phải nằm trong ít nhất một bước; ô không có thì gạch "-"</span></h2>%s'
		'<div class="d" style="margin-top:5px"><b>★ Cả mẻ:</b> chuẩn bị %s phút, làm %s phút, nghỉ, ủ, đông %s phút</div>'
		'<div class="d"><b>★ Dụng cụ:</b> %s</div>'
		'<h2>7. Đạt khi đo <span>★ ghi ít nhất một dòng ở mục 7 hoặc 8</span></h2><table class="han">%s</table>'
		'<h2>8. Đạt khi nhìn, nếm <span>vd %s</span></h2><table class="han"><tr><th>Xem gì</th><th>Thế nào là đạt</th></tr>%s</table>'
		'<div class="d" style="margin-top:4px"><b>★ Không đạt thì:</b> %s</div>'
		'<div class="chan"><div>★ Người ghi: họ tên, ngày, ký</div><div>★ Bếp trưởng kiểm: họ tên, ngày, ký</div></div></div>') % (
			_dau(m, 2, so_mat), _bang_buoc(1, BUOC_MAT_2), _gach(15), _gach(15), _gach(15), _gach(150), do,
			e(", ".join(t.lower() for t in dm["tieu_chi"][:5])), nhin, "".join(_o(x) for x in dm["xu_ly"]))


def cac_mat(m, dm=None):
	"""Các mặt của một món. Luôn là số chẵn để in hai mặt không dính sang món sau. THUẦN."""
	dm = dm or danh_muc()
	n = len(m.get("dong") or [])
	so_noi = so_mat_noi(n)
	# Mỗi mặt nguyên liệu nối đi kèm một mặt bước nối: tờ thứ hai cũng đủ hai mặt.
	so_mat = 2 + 2 * so_noi
	ra = [_mat_1(m, dm, so_mat), _mat_2(m, dm, so_mat)]
	for k in range(so_noi):
		tu = DONG_MAT_1 + k * DONG_NOI
		ra.append('<div class="mat">%s<h2>2. Nguyên liệu cho mẻ lớn, tiếp theo</h2>%s</div>' % (
			_dau(m, 3 + 2 * k, so_mat), _bang_nl(m, tu, min(n, tu + DONG_NOI), DONG_NOI)))
		ra.append('<div class="mat">%s<h2>6. Các bước làm, tiếp theo</h2>%s</div>' % (
			_dau(m, 4 + 2 * k, so_mat), _bang_buoc(BUOC_MAT_2 + 1 + k * BUOC_NOI, BUOC_NOI)))
	return ra


def html_huong_dan(cac_mon):
	"""Tờ Hướng dẫn chế biến của các món, in một lần. Món không có ma là tờ trống. THUẦN."""
	than = "".join("".join(cac_mat(m)) for m in cac_mon)
	return ('<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>Tờ Hướng dẫn chế biến</title>'
		'<style>%s%s</style></head><body>%s%s</body></html>') % (_CSS, _CSS_DEN_TRANG, than, _GOI_IN)
