# -*- coding: utf-8 -*-
"""Giá sỉ ba tầng trên cùng một mã bánh (v890, anh Việt duyệt ảnh 17/12/2026).

Vì sao có tệp này
-----------------
Bánh sỉ chung công thức với bánh lẻ, chỉ khác giá: quán mua nhiều thì giảm
nhiều. Trước v890 mỗi quán chỉ có giá riêng Sales gõ từng món (bảng giá
"Giá sỉ theo khách" của banh_si.py); quán mới xin giá phải chờ Sales nhắn.

Anh Việt chốt 17/12/2026 (thread "Làm giá sỉ ba tầng theo khách"):
  1. Ba tầng trên CÙNG mã món, hệ thống chọn tầng cao nhất quán có:
       giá hợp đồng của quán (Item Price có customer trong "Giá sỉ theo
       khách", như cũ) > bảng giá quán được gán (Sỉ thường, Sỉ lớn...) >
       bảng giá cho quán mới (Sỉ chung, có ba mức số lượng).
  2. Bảng giá có TÊN, quản lý như màn Bảng giá theo điểm bán. Chỉ giám đốc
     sửa bảng. Giá gõ từng món (không phần trăm).
  3. Giá hợp đồng thấp hơn bảng mức sàn (Sỉ lớn) thì KẾ TOÁN duyệt mới áp.
     Giá riêng các quán đang có giữ nguyên, coi như hợp đồng đã duyệt.
  4. Quán bấm Nhận bảng giá trên /banh-si là nhận ngay qua Zalo, Sales
     không phải làm gì. Không bắt nhập mã; một số nhận tối đa 3 lần một ngày.
  5. Mọi lần đổi giá có vết (doctype bật track_changes); đơn đã đặt giữ giá
     cũ (giá nằm trên dòng phiếu đặt).

Mức số lượng tính theo số cái của TỪNG món trong MỘT đơn.

Một nguồn: giá quán trả luôn đọc qua banh_si.gia_cua_khach, hàm đó gọi
`tang_bang` ở đây để lấy hai tầng bảng giá. Không chỗ nào khác tự tính.

Phần THUẦN đứng trước vạch, phần chạm hệ đứng sau.
"""

import hashlib
import math
import re
from datetime import date, timedelta

from vagabond.bo_loc_luu import khop_loc

# ------------------------------------------------------------ phần thuần

DT_BANG = "Vagabond Bang Gia Si"
DT_DONG = "Vagabond Bang Gia Si Dong"
DT_HD = "Vagabond Gia Hop Dong Si"

KIEU_MOT = "Một giá mỗi món"
KIEU_BA = "Ba mức số lượng"
KIEU = (KIEU_MOT, KIEU_BA)

TT_CHO = "Chờ Kế toán duyệt"
TT_DUYET = "Đã duyệt"
TT_TRA = "Trả lại"
TT_HUY = "Đã huỷ"
TRANG_THAI_HD = (TT_CHO, TT_DUYET, TT_TRA, TT_HUY)

# Nguồn giá trên từng món (chip trên màn Giá khách sỉ).
NGUON_HD = "hop_dong"
NGUON_BAC = "bac"
NGUON_CHUNG = "chung"

# Bảng mặc định gieo một lần khi site chưa có bảng nào (giá trống: chưa đổi
# gì cho quán nào tới khi giám đốc gõ giá).
BANG_MAC_DINH = (
	{"ten": "Sỉ chung", "kieu": KIEU_BA, "cho_quan_moi": 1, "la_muc_san": 0},
	{"ten": "Sỉ thường", "kieu": KIEU_MOT, "cho_quan_moi": 0, "la_muc_san": 0},
	{"ten": "Sỉ lớn", "kieu": KIEU_MOT, "cho_quan_moi": 0, "la_muc_san": 1},
)
MUC_2 = 50
MUC_3 = 200
GIA_TOI_DA = 20000000
TEN_TOI_DA = 60
DONG_TOI_DA = 400
GUI_TOI_DA_NGAY = 3
NHAC_TRUOC = 15

# Chỉ giám đốc sửa bảng giá và bậc giá (anh Việt 17/12). System Manager là vai
# quản trị kỹ thuật, giữ để sửa khi có sự cố.
QUYEN_SUA_BANG = ("Giám đốc", "AP Giám đốc", "System Manager")
# Kế toán duyệt giá hợp đồng thấp hơn mức sàn; anh Việt KHÔNG duyệt.
QUYEN_DUYET_HD = ("Accounts Manager", "Accounts User", "AP Kiểm soát (FIN)", "System Manager")
# Ai xem bảng giá sỉ (đọc, không sửa).
QUYEN_XEM_BANG = QUYEN_SUA_BANG + QUYEN_DUYET_HD + ("Sales User", "Sales Manager")

# v1257: hệ thống soát sẵn giá hợp đồng chờ duyệt theo giá vốn. Chỉ đề xuất, Kế toán vẫn
# là người bấm; không chặn nút nào. Giá vốn ở đây là nguyên liệu, chưa có công thợ, điện,
# mặt bằng, giao hàng.
DX_DUYET, DX_XEM, DX_TRA, DX_THIEU = "duyet", "xem", "tra", "thieu"
DX_CHU = {DX_DUYET: "Nên duyệt", DX_XEM: "Cần xem", DX_TRA: "Nên trả lại", DX_THIEU: "Chưa đủ số"}
# Giá vốn dưới mức này trên giá sỉ thường là công thức khai thiếu dòng, không phải lãi cao.
VON_THAP_LA = 8.0
# Hợp đồng không ghi ngày hết hạn thì tính thuế ở mốc này sau ngày áp dụng: hợp đồng ký
# cuối tháng 12 gần như cả đời chịu mức thuế của năm sau.
NGAY_XET_THUE = 30
TRUONG_NGUONG = "gia_si_von_toi_da"
# Anh Việt chọn 30/12/2026. Bản vá v1257_nguong_gia_si đặt một lần; đổi mức thì đổi ở Cài đặt.
NGUONG_DAT_SAN = 40

TIN_HD_CHO = "kt_gia_hd_si_cho"
TIN_HD_KQ = "bh_si_gia_hd"
TIN_HD_HET = "bh_si_hd_het_han"


def so_nguyen(x):
	try:
		return int(round(float(x or 0)))
	except (TypeError, ValueError):
		return 0


def doc_gia(v):
	"""Giá người gõ ("32.000", "32000 đ", 32000) ra số nguyên đồng, None khi trống.
	Chữ lạ, số âm, 0 hay quá trần thì ValueError. THUẦN."""
	if v is None:
		return None
	if isinstance(v, (int, float)):
		g = int(round(v))
	else:
		t = re.sub(r"(vnđ|vnd|đ|₫)$", "", str(v).strip().lower()).strip()
		if not t:
			return None
		t = t.replace(".", "").replace(",", "").replace(" ", "")
		if not t.isdigit():
			raise ValueError("Giá là số tiền đồng, ví dụ 32.000.")
		g = int(t)
	if g <= 0 or g > GIA_TOI_DA:
		raise ValueError("Giá phải lớn hơn 0 và không quá 20.000.000 đ.")
	return g


def ngay(x):
	if not x:
		return None
	if isinstance(x, date):
		return x if not hasattr(x, "date") else x.date()
	try:
		return date.fromisoformat(str(x)[:10])
	except ValueError:
		return None


def muc_cua_dong(kieu, m2, m3, g1, g2=None, g3=None):
	"""Giá một món của một bảng thành danh sách mức [[từ số cái, giá], ...] tăng
	dần. Kiểu một giá chỉ có mức 1. Mức trống thì mức dưới kéo dài. THUẦN."""
	g1 = so_nguyen(g1)
	if g1 <= 0:
		return []
	ra = [[1, g1]]
	if kieu == KIEU_BA:
		for tu, g in ((so_nguyen(m2), so_nguyen(g2)), (so_nguyen(m3), so_nguyen(g3))):
			if tu > 1 and g > 0 and tu > ra[-1][0]:
				ra.append([tu, g])
	return ra


def gia_theo_sl(muc, sl):
	"""Giá một cái khi đặt `sl` cái của món đó trong một đơn: mức có ngưỡng lớn
	nhất không vượt sl. THUẦN."""
	sl = so_nguyen(sl)
	g = 0
	for tu, gia in (muc or []):
		if sl >= tu or not g:
			g = gia
	return g


def cot_gia_cong_khai(muc, ba_muc, m2, m3):
	"""Giá từng cột của trang bảng giá: cột Dưới m2 là giá 1 cái, cột m2 - m3-1 là
	giá khi đặt m2 cái, cột Từ m3 là giá khi đặt m3 cái. Tính bằng gia_theo_sl
	nên món bỏ trống một mức vẫn đúng cột. Bảng một giá chỉ có một cột. THUẦN."""
	if not ba_muc:
		return [gia_theo_sl(muc, 1)]
	return [gia_theo_sl(muc, 1), gia_theo_sl(muc, m2), gia_theo_sl(muc, m3)]


def gia_thap_nhat(muc):
	"""Giá thấp nhất của một món trong một bảng (mức sàn so với giá hợp đồng). THUẦN."""
	ds = [g for _, g in (muc or []) if g > 0]
	return min(ds) if ds else None


def chon_tang(hop_dong, bac, chung):
	"""Gộp ba tầng thành {mã: {muc, gia, nguon}}. Tầng trên thắng: hợp đồng >
	bậc của quán > bảng quán mới. `hop_dong`: {mã: giá}; `bac`, `chung`:
	{mã: muc}. THUẦN."""
	ra = {}
	for ma, muc in (chung or {}).items():
		if muc:
			ra[ma] = {"muc": muc, "gia": muc[0][1], "nguon": NGUON_CHUNG}
	for ma, muc in (bac or {}).items():
		if muc:
			ra[ma] = {"muc": muc, "gia": muc[0][1], "nguon": NGUON_BAC}
	for ma, g in (hop_dong or {}).items():
		g = so_nguyen(g)
		if g > 0:
			ra[ma] = {"muc": [[1, g]], "gia": g, "nguon": NGUON_HD}
	return ra


def can_ke_toan(gia, san):
	"""Giá hợp đồng có phải chờ Kế toán duyệt không: thấp hơn mức sàn của món;
	món chưa có giá ở bảng mức sàn thì không có gì để so, cũng phải duyệt. THUẦN."""
	if san is None or so_nguyen(san) <= 0:
		return True
	return so_nguyen(gia) < so_nguyen(san)


def _so_vn(x):
	return ("%.1f" % x).rstrip("0").rstrip(".").replace(".", ",")


def gia_dat_muc(von, thue, nguong):
	"""Giá sỉ thấp nhất (đã gồm VAT) để giá vốn không quá `nguong` phần trăm giá trước
	thuế, làm tròn lên 500 đồng. THUẦN."""
	if not von or von <= 0 or not nguong or nguong <= 0:
		return None
	return int(math.ceil(round(von * 100.0 / nguong * (1 + thue / 100.0) / 500.0, 6))) * 500


def danh_gia(gia, thue, von, thieu, nguong, gia_le=0, quan_khac=()):
	"""Đề xuất cho MỘT giá hợp đồng chờ duyệt. THUẦN.

	`gia` đã gồm VAT nên phải bỏ thuế rồi mới so với giá vốn. `nguong`: giá vốn tối đa
	trên giá trước thuế, phần trăm; None hay 0 là giám đốc chưa đặt, khi đó chỉ nêu số.
	Trả {muc, chu, ly_do, gia_net, gia_von, ty_le, lai, gia_dat, gia_le, giam_le, quan_khac}."""
	gia, von = so_nguyen(gia), float(von or 0)
	net = gia / (1 + float(thue or 0) / 100.0)
	khac = sorted(so_nguyen(g) for g in quan_khac or [] if so_nguyen(g) > 0)
	ra = {"thue": thue, "gia_net": so_nguyen(net), "gia_von": None, "ty_le": None, "lai": None, "gia_dat": None,
		"gia_le": so_nguyen(gia_le), "giam_le": None, "quan_khac": [khac[0], khac[-1]] if khac else [], "so_quan": len(khac)}
	if ra["gia_le"] > 0:
		ra["giam_le"] = round(100.0 - gia * 100.0 / ra["gia_le"], 1)
	if thieu or von <= 0 or net <= 0:
		muc, ly_do = DX_THIEU, "%s nên chưa so được với giá vốn." % (thieu or "Chưa có giá vốn")
	else:
		tl = round(von * 100.0 / net, 2)  # 33.000 đ bỏ thuế 10% ra 29.999,99: không làm tròn thì đúng mức vẫn bị coi là vượt
		ra.update(gia_von=so_nguyen(von), ty_le=round(tl, 1), lai=so_nguyen(net - von), gia_dat=gia_dat_muc(von, float(thue or 0), nguong))
		if von >= net:
			muc, ly_do = DX_TRA, "Giá xin không đủ bù tiền nguyên liệu."
		elif tl < VON_THAP_LA:
			muc, ly_do = DX_XEM, "Giá vốn thấp khác thường, xem lại công thức có thiếu nguyên liệu không."
		elif not nguong:
			muc, ly_do = DX_XEM, "Chưa đặt mức giá vốn tối đa ở Cài đặt nên hệ thống chỉ nêu số."
		elif tl <= nguong:
			muc, ly_do = DX_DUYET, "Giá vốn trong mức cho phép %s%%." % _so_vn(nguong)
		else:
			muc, ly_do = DX_XEM, "Giá vốn vượt mức cho phép %s%%. Từ %s thì đạt." % (_so_vn(nguong), vnd(ra["gia_dat"]))
	if ra["gia_le"] > 0 and gia > ra["gia_le"]:
		ly_do += " Giá xin cao hơn giá bán lẻ, xem lại số gõ."
		muc = DX_XEM if muc == DX_DUYET else muc
	ra.update(muc=muc, chu=DX_CHU[muc], ly_do=ly_do)
	return ra


def ly_do_tra(dg):
	"""Câu trả lại soạn sẵn cho Kế toán sửa rồi gửi. Sales đọc câu này nên KHÔNG nêu giá
	vốn hay tỉ lệ. THUẦN."""
	if not dg or dg.get("muc") not in (DX_TRA, DX_XEM) or not dg.get("gia_dat") or dg["gia_dat"] <= dg.get("gia", 0):
		return ""
	return "Giá này thấp, thương lượng lại từ %s một cái (đã gồm VAT)." % vnd(dg["gia_dat"])


def kiem_thong_tin_bang(ten, kieu, m2, m3):
	"""Tên, kiểu, hai ngưỡng của một bảng. Trả (ten, kieu, m2, m3). THUẦN."""
	ten = re.sub(r"\s+", " ", str(ten or "")).strip()
	if len(ten) < 2 or len(ten) > TEN_TOI_DA:
		raise ValueError("Tên bảng giá từ 2 tới %d ký tự, ví dụ Sỉ chuỗi khách sạn." % TEN_TOI_DA)
	if kieu not in KIEU:
		raise ValueError("Chọn kiểu giá: Một giá mỗi món hoặc Ba mức số lượng.")
	m2, m3 = so_nguyen(m2) or MUC_2, so_nguyen(m3) or MUC_3
	if kieu == KIEU_BA and not (1 < m2 < m3 <= 100000):
		raise ValueError("Mức 2 phải lớn hơn 1 cái và nhỏ hơn mức 3.")
	return ten, kieu, m2, m3


def kiem_dong(kieu, g1, g2=None, g3=None):
	"""Một dòng giá: mức 1 bắt buộc; kiểu ba mức thì mức sau không cao hơn mức
	trước (mua nhiều giảm nhiều). Trả (g1, g2, g3) đã chuẩn. THUẦN."""
	a = doc_gia(g1)
	if a is None:
		raise ValueError("Gõ giá mức 1.")
	if kieu != KIEU_BA:
		return a, None, None
	b, c = doc_gia(g2), doc_gia(g3)
	if b is not None and b > a:
		raise ValueError("Giá mức 2 không được cao hơn mức 1.")
	if c is not None and c > (b if b is not None else a):
		raise ValueError("Giá mức 3 không được cao hơn mức trước.")
	return a, b, c


def gop_thay_doi(dang, thay_doi, kieu):
	"""Áp danh sách thay đổi màn gửi lên các dòng đang có. `dang`: {mã: (g1, g2,
	g3)}; mỗi thay đổi {ma, g1, g2, g3} hoặc {ma, bo: 1}. Trả (dòng mới {mã:
	(g1, g2, g3)}, số dòng đổi). Mã lỗi nêu tên món. THUẦN."""
	moi = dict(dang or {})
	doi = 0
	for x in thay_doi or []:
		ma = str((x or {}).get("ma") or "").strip()
		if not ma:
			continue
		if x.get("bo"):
			if ma in moi:
				moi.pop(ma)
				doi += 1
			continue
		try:
			g = kiem_dong(kieu, x.get("g1"), x.get("g2"), x.get("g3"))
		except ValueError as e:
			raise ValueError("%s: %s" % (x.get("ten") or ma, e))
		if moi.get(ma) != g:
			moi[ma] = g
			doi += 1
	if len(moi) > DONG_TOI_DA:
		raise ValueError("Một bảng tối đa %d món." % DONG_TOI_DA)
	return moi, doi


def con_gui_duoc(so_lan_hom_nay):
	"""Một số Zalo còn nhận bảng giá tự động hôm nay không. THUẦN."""
	return so_nguyen(so_lan_hom_nay) < GUI_TOI_DA_NGAY


def ma_xem(seed):
	"""Mã khó đoán cho link xem bảng giá trong tin Zalo. THUẦN."""
	return hashlib.sha256(("bsi_bang:" + str(seed)).encode()).hexdigest()[:32]


def ngay_hd(tu, den, hom_nay):
	"""Ngày hiệu lực giá hợp đồng. Trống ngày bắt đầu là hôm nay; ngày kết thúc
	trước ngày bắt đầu hay đã qua thì báo. THUẦN."""
	hn = ngay(hom_nay)
	t = ngay(tu) or hn
	d = ngay(den)
	if t < hn - timedelta(days=1):
		raise ValueError("Ngày áp dụng không được lùi về trước hôm qua: đơn đã đặt giữ giá cũ.")
	if d and d < t:
		raise ValueError("Ngày áp dụng tới phải sau ngày áp dụng từ.")
	return t, d


def tin_hd_cho(khach, mon, gia, san, so_hd, nguoi, dg=None):
	"""Tin Zalo cho Kế toán: giá hợp đồng chờ duyệt. Nhóm kế toán nhận số tiền. THUẦN.

	`dg` (danh_gia) thêm một dòng đề xuất. Giá vốn, tỉ lệ KHÔNG ra tin nhóm: chỉ xem ở app."""
	dong = ["GIÁ HỢP ĐỒNG SỈ CHỜ DUYỆT", "Khách: %s" % khach, "Món: %s" % mon,
		"Giá xin: %s" % vnd(gia), "Mức sàn: %s" % (vnd(san) if san else "món chưa có giá ở bảng mức sàn")]
	if so_hd:
		dong.append("Hợp đồng: %s" % so_hd)
	dong.append("Sales gửi: %s" % nguoi)
	if dg:
		dong.append("Hệ thống đề xuất: %s (giá vốn và lý do xem ở app)" % dg["chu"])
	dong.append("Duyệt hoặc trả lại ở app: Việc cần làm > Giá hợp đồng sỉ.")
	return "\n".join(dong)


def tin_hd_kq(khach, mon, gia, duyet, ly_do=""):
	"""Tin Zalo nhóm Bán hàng: Kế toán duyệt hoặc trả lại. KHÔNG ghi số tiền
	(nhóm Bán hàng không nhận tiền, luật 22/10/2026). THUẦN."""
	dong = ["GIÁ HỢP ĐỒNG SỈ " + ("ĐÃ DUYỆT" if duyet else "BỊ TRẢ LẠI"), "Khách: %s" % khach, "Món: %s" % mon]
	if not duyet and ly_do:
		dong.append("Lý do: %s" % ly_do)
	dong.append("Xem ở app: Đơn hàng và Sales > Khách sỉ web > khách đó.")
	return "\n".join(dong)


def vnd(x):
	return "{:,}".format(so_nguyen(x)).replace(",", ".") + " đ"


# ------------------------------------------------------------- chạm Frappe

import json  # noqa: E402

import frappe  # noqa: E402
from frappe.utils import now_datetime  # noqa: E402

TRUONG_MOI = {
	"Customer": [
		{"fieldname": "vgb_si_bang_gia", "label": "Bảng giá sỉ của quán", "fieldtype": "Link", "options": DT_BANG,
			"insert_after": "vgb_si_sdt",
			"description": "Sales gán. Món chưa có giá hợp đồng thì quán trả giá bảng này. Trống là bảng cho quán mới."},
	],
}


def _vai():
	return set(frappe.get_roles())


def sua_bang_duoc(vai=None):
	return bool(set(QUYEN_SUA_BANG) & (vai if vai is not None else _vai()))


def duyet_hd_duoc(vai=None):
	return bool(set(QUYEN_DUYET_HD) & (vai if vai is not None else _vai()))


def _kiem_xem():
	if not set(QUYEN_XEM_BANG) & _vai():
		frappe.throw("Bảng giá sỉ mở cho giám đốc, Sales và Kế toán.")


def _kiem_sua():
	if not sua_bang_duoc():
		frappe.throw("Chỉ giám đốc sửa bảng giá sỉ.")


def _kiem_duyet():
	if not duyet_hd_duoc():
		frappe.throw("Giá hợp đồng thấp hơn mức sàn do Kế toán duyệt.")


def _hom_nay():
	from vagabond.banh_si import _hom_nay as hn

	return hn()


def dam_bao():
	"""Gieo ba bảng trống một lần khi site chưa có bảng nào (gọi sau migrate)."""
	from vagabond import gieo_mot_lan

	khoa = "vgb_gia_si_gieo_v890"
	if not frappe.db.table_exists(DT_BANG) or gieo_mot_lan.da_qua(khoa, 890):
		return
	if not frappe.db.count(DT_BANG):
		for b in BANG_MAC_DINH:
			frappe.get_doc(dict(b, doctype=DT_BANG, muc_2=MUC_2, muc_3=MUC_3)).insert(ignore_permissions=True)
	gieo_mot_lan.xong(khoa)


def kiem_bang_doc(doc):
	"""validate của Vagabond Bang Gia Si: mọi đường ghi (app, Desk, nhập hàng
	loạt) đi qua đây. Chỉ giám đốc sửa (cả trên Desk). Một bảng quán mới, một
	bảng mức sàn; dòng giá hợp lệ."""
	if not sua_bang_duoc():
		frappe.throw("Chỉ giám đốc sửa bảng giá sỉ. Sales gửi giá hợp đồng ở màn Giá khách sỉ.", frappe.PermissionError)
	try:
		doc.ten, doc.kieu, doc.muc_2, doc.muc_3 = kiem_thong_tin_bang(doc.ten, doc.kieu, doc.muc_2, doc.muc_3)
		thay = []
		for r in doc.get("dong") or []:
			r.gia_1, r.gia_2, r.gia_3 = kiem_dong(doc.kieu, r.gia_1, r.gia_2 or None, r.gia_3 or None)
			if r.mon in thay:
				raise ValueError("Món %s có hai dòng." % (r.ten_mon or r.mon))
			thay.append(r.mon)
	except ValueError as e:
		frappe.throw(str(e))
	if thay:
		ok = set(frappe.get_all("Item", filters={"name": ["in", thay], "is_sales_item": 1, "has_variants": 0},
			pluck="name", limit_page_length=0))
		la = [m for m in thay if m not in ok]
		if la:
			frappe.throw("Món không phải món bán: %s." % ", ".join(la[:5]))
	for o, chu in (("cho_quan_moi", "dùng cho quán mới xin giá"), ("la_muc_san", "là mức sàn giá hợp đồng")):
		if doc.get(o) and not doc.tat:
			khac = frappe.db.get_value(DT_BANG, {o: 1, "tat": 0, "name": ["!=", doc.name or ""]}, "name")
			if khac:
				frappe.throw("Bảng %s đang %s. Tắt ở bảng đó trước." % (khac, chu))


def _muc_bang(ten, hn):
	"""{mã: muc} của một bảng đang hiệu lực ngày hn; bảng tắt, chưa tới ngày thì rỗng."""
	if not ten:
		return {}
	b = frappe.db.get_value(DT_BANG, ten, ["name", "kieu", "muc_2", "muc_3", "ap_tu", "tat"], as_dict=True)
	if not b or b.tat or (ngay(b.ap_tu) and ngay(b.ap_tu) > ngay(hn)):
		return {}
	ra = {}
	for r in frappe.get_all(DT_DONG, filters={"parent": b.name, "parenttype": DT_BANG},
			fields=["mon", "gia_1", "gia_2", "gia_3"], limit_page_length=0):
		m = muc_cua_dong(b.kieu, b.muc_2, b.muc_3, r.gia_1, r.gia_2, r.gia_3)
		if m:
			ra[r.mon] = m
	return ra


def bang_quan_moi():
	return frappe.db.get_value(DT_BANG, {"cho_quan_moi": 1, "tat": 0}, "name") if frappe.db.table_exists(DT_BANG) else None


def bang_muc_san():
	return frappe.db.get_value(DT_BANG, {"la_muc_san": 1, "tat": 0}, "name") if frappe.db.table_exists(DT_BANG) else None


def bac_cua_khach(khach):
	"""Bảng quán được gán, còn dùng được; không thì None (quán trả bảng quán mới)."""
	if not khach or not frappe.db.table_exists(DT_BANG):
		return None
	b = frappe.db.get_value("Customer", khach, "vgb_si_bang_gia")
	if b and frappe.db.get_value(DT_BANG, b, "tat") == 0:
		return b
	return None


def tang_bang(khach, hn):
	"""Hai tầng bảng giá của một khách ngày hn: (tên bậc, {mã: muc}, tên bảng
	quán mới, {mã: muc}). banh_si.gia_cua_khach gộp với giá hợp đồng."""
	if not frappe.db.table_exists(DT_BANG):
		return None, {}, None, {}
	moi = bang_quan_moi()
	bac = bac_cua_khach(khach)
	if bac == moi:
		bac = None
	return bac, _muc_bang(bac, hn), moi, _muc_bang(moi, hn)


def san_cua_mon(ma, hn=None):
	"""Giá mức sàn (bảng la_muc_san) của một món, None khi bảng hay món chưa có."""
	return gia_thap_nhat(_muc_bang(bang_muc_san(), hn or _hom_nay()).get(ma))


def san_tung_mon(hn=None):
	"""{mã: giá mức sàn} mọi món có trong bảng mức sàn, để màn Giá khách sỉ báo
	trước khi Sales gửi. Cùng phép với san_cua_mon (gia_thap_nhat của mức bảng)."""
	san = bang_muc_san()
	if not san:
		return {}
	return {ma: gia_thap_nhat(m) for ma, m in _muc_bang(san, hn or _hom_nay()).items() if gia_thap_nhat(m)}


# ------------------------------------------------------ màn Bảng giá sỉ

def _mon_ban(ds_ma=None):
	loc = {"disabled": 0, "is_sales_item": 1, "has_variants": 0}
	if ds_ma is not None:
		loc["name"] = ["in", list(ds_ma) or ["__"]]
	return frappe.get_all("Item", filters=loc, fields=["name", "item_name", "item_group", "image", "stock_uom"],
		order_by="item_name asc", limit_page_length=0)


@frappe.whitelist()
def ds_bang():
	"""Các bảng giá sỉ, số món, số quán đang gán, quyền sửa của người xem."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("BGSI", _kiem_xem)
	if set(QUYEN_XEM_BANG) & _vai():
		dam_bao()
	rows = frappe.get_all(DT_BANG, fields=["name", "kieu", "cho_quan_moi", "la_muc_san", "ap_tu", "tat", "muc_2",
		"muc_3", "modified", "modified_by"], order_by="cho_quan_moi desc, la_muc_san asc, name asc", limit_page_length=0)
	dem = {r[0]: r[1] for r in frappe.db.sql("""select parent, count(*) from `tab%s` where parenttype=%%s
		group by parent""" % DT_DONG, (DT_BANG,))}
	quan = {r[0]: r[1] for r in frappe.db.sql("""select vgb_si_bang_gia, count(*) from `tabCustomer`
		where ifnull(vgb_si_bang_gia, '') != '' and disabled = 0 group by vgb_si_bang_gia""")}
	for r in rows:
		r["so_mon"] = dem.get(r.name, 0)
		r["so_quan"] = quan.get(r.name, 0)
		r["ap_tu"] = str(r.ap_tu or "")
	return {"rows": rows, "sua": 1 if sua_bang_duoc() else 0, "kieu": list(KIEU)}


def ds_bang_chon():
	"""Bảng đang bật để Sales gán cho quán (chip trên màn Giá khách sỉ)."""
	if not frappe.db.table_exists(DT_BANG):
		return []
	return [{"ten": r.name, "cho_quan_moi": r.cho_quan_moi, "la_muc_san": r.la_muc_san, "kieu": r.kieu}
		for r in frappe.get_all(DT_BANG, filters={"tat": 0}, fields=["name", "kieu", "cho_quan_moi", "la_muc_san"],
			order_by="cho_quan_moi desc, la_muc_san asc, name asc", limit_page_length=0)]


@frappe.whitelist()
def xem_bang(ten):
	"""Một bảng: mọi món bán kèm giá đang có trong bảng (trống là chưa có),
	cùng giá bảng quán mới để so."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("BGSI", _kiem_xem)
	b = frappe.get_doc(DT_BANG, ten)
	dang = {r.mon: r for r in b.dong}
	moi = bang_quan_moi()
	chung = _muc_bang(moi, _hom_nay()) if moi and moi != b.name else {}
	mon = []
	for it in _mon_ban():
		r = dang.get(it.name)
		mon.append({"ma": it.name, "ten": it.item_name, "nhom": it.item_group or "", "anh": it.image or "",
			"g1": so_nguyen(r.gia_1) if r else None, "g2": so_nguyen(r.gia_2) or None if r else None,
			"g3": so_nguyen(r.gia_3) or None if r else None,
			"chung": gia_thap_nhat(chung.get(it.name))})
	return {"bang": {"ten": b.name, "kieu": b.kieu, "cho_quan_moi": b.cho_quan_moi, "la_muc_san": b.la_muc_san,
		"ap_tu": str(b.ap_tu or ""), "tat": b.tat, "muc_2": b.muc_2, "muc_3": b.muc_3, "modified": str(b.modified),
		"so_quan": frappe.db.count("Customer", {"vgb_si_bang_gia": b.name, "disabled": 0}),
		"bang_moi": moi or ""}, "mon": mon, "sua": 1 if sua_bang_duoc() else 0, "lich_su": _lich_su(b.name)}


def _lich_su(ten, gioi_han=8):
	"""Vết đổi giá gần nhất của một bảng (Version của track_changes): ai, lúc nào, món, cũ, mới."""
	ra = []
	for v in frappe.get_all("Version", filters={"ref_doctype": DT_BANG, "docname": ten},
			fields=["owner", "creation", "data"], order_by="creation desc", limit_page_length=gioi_han):
		try:
			d = json.loads(v.data or "{}")
		except ValueError:
			continue
		for row in d.get("row_changed") or []:
			ten_dong = row[2] if len(row) > 2 else ""
			for doi in (row[3] if len(row) > 3 else []):
				ra.append({"ai": v.owner, "luc": str(v.creation)[:16], "mon": ten_dong, "o": doi[0], "cu": doi[1], "moi": doi[2]})
		for row in d.get("added") or []:
			ra.append({"ai": v.owner, "luc": str(v.creation)[:16], "mon": (row[1] or {}).get("mon", ""), "o": "them",
				"cu": None, "moi": (row[1] or {}).get("gia_1")})
		for row in d.get("removed") or []:
			ra.append({"ai": v.owner, "luc": str(v.creation)[:16], "mon": (row[1] or {}).get("mon", ""), "o": "bo",
				"cu": (row[1] or {}).get("gia_1"), "moi": None})
		for doi in d.get("changed") or []:
			ra.append({"ai": v.owner, "luc": str(v.creation)[:16], "mon": "", "o": doi[0], "cu": doi[1], "moi": doi[2]})
	return ra[:20]


@frappe.whitelist(methods=["POST"])
def luu_bang(ten, thay_doi, modified=None):
	"""Giám đốc lưu các giá đã đổi của một bảng. Khoá bảng: hai người lưu cùng
	lúc thì người sau đọc bản mới; màn mở từ trước lúc người khác lưu thì báo
	tải lại thay vì ghi đè."""
	_kiem_sua()
	try:
		ds = json.loads(thay_doi) if isinstance(thay_doi, str) else (thay_doi or [])
	except ValueError:
		frappe.throw("Dữ liệu giá không đọc được. Tải lại màn rồi lưu lại.")
	frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT_BANG, (ten,))
	b = frappe.get_doc(DT_BANG, ten)
	if modified and str(b.modified) != str(modified):
		frappe.throw("Bảng %s vừa được người khác lưu. Tải lại màn để thấy giá mới rồi sửa tiếp." % ten)
	dang = {r.mon: (so_nguyen(r.gia_1), so_nguyen(r.gia_2) or None, so_nguyen(r.gia_3) or None) for r in b.dong}
	try:
		moi, doi = gop_thay_doi(dang, ds, b.kieu)
	except ValueError as e:
		frappe.throw(str(e))
	if not doi:
		return {"ok": 1, "doi": 0}
	ten_mon = {r.mon: r.ten_mon for r in b.dong}
	b.set("dong", [])
	for ma in sorted(moi, key=lambda m: ten_mon.get(m) or m):
		g = moi[ma]
		b.append("dong", {"mon": ma, "gia_1": g[0], "gia_2": g[1], "gia_3": g[2]})
	b.save(ignore_permissions=True)
	frappe.db.commit()
	return {"ok": 1, "doi": doi, "modified": str(b.modified)}


@frappe.whitelist(methods=["POST"])
def tao_bang(ten, kieu, cho_quan_moi=0, chep_tu=None, ap_tu=None, muc_2=None, muc_3=None):
	"""Giám đốc tạo bảng mới, có thể chép giá từ một bảng đang có."""
	_kiem_sua()
	try:
		ten, kieu, m2, m3 = kiem_thong_tin_bang(ten, kieu, muc_2, muc_3)
	except ValueError as e:
		frappe.throw(str(e))
	if frappe.db.exists(DT_BANG, ten):
		frappe.throw("Đã có bảng tên %s. Đặt tên khác." % ten)
	doc = frappe.get_doc({"doctype": DT_BANG, "ten": ten, "kieu": kieu, "cho_quan_moi": 1 if int(cho_quan_moi or 0) else 0,
		"ap_tu": ngay(ap_tu), "muc_2": m2, "muc_3": m3})
	if doc.cho_quan_moi:
		cu = bang_quan_moi()
		if cu:
			frappe.db.set_value(DT_BANG, cu, "cho_quan_moi", 0)
	if chep_tu:
		nguon = frappe.get_doc(DT_BANG, chep_tu)
		for r in nguon.dong:
			g2 = r.gia_2 if kieu == KIEU_BA and nguon.kieu == KIEU_BA else None
			g3 = r.gia_3 if kieu == KIEU_BA and nguon.kieu == KIEU_BA else None
			doc.append("dong", {"mon": r.mon, "gia_1": r.gia_1, "gia_2": g2, "gia_3": g3})
	doc.insert(ignore_permissions=True)
	frappe.db.commit()
	return {"ok": 1, "ten": doc.name}


@frappe.whitelist(methods=["POST"])
def doi_bang(ten, cho_quan_moi=None, la_muc_san=None, tat=None, ap_tu=None, muc_2=None, muc_3=None):
	"""Giám đốc đổi cách dùng một bảng. Chọn bảng này cho quán mới thì bảng cũ
	thôi gửi (chỉ một bảng)."""
	_kiem_sua()
	frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT_BANG, (ten,))
	b = frappe.get_doc(DT_BANG, ten)
	if cho_quan_moi is not None:
		v = 1 if int(cho_quan_moi or 0) else 0
		if v:
			cu = bang_quan_moi()
			if cu and cu != b.name:
				frappe.db.set_value(DT_BANG, cu, "cho_quan_moi", 0)
		b.cho_quan_moi = v
	if la_muc_san is not None:
		v = 1 if int(la_muc_san or 0) else 0
		if v:
			cu = bang_muc_san()
			if cu and cu != b.name:
				frappe.db.set_value(DT_BANG, cu, "la_muc_san", 0)
		b.la_muc_san = v
	if tat is not None:
		b.tat = 1 if int(tat or 0) else 0
	if ap_tu is not None:
		b.ap_tu = ngay(ap_tu)
	if muc_2 is not None:
		b.muc_2 = so_nguyen(muc_2)
	if muc_3 is not None:
		b.muc_3 = so_nguyen(muc_3)
	b.save(ignore_permissions=True)
	frappe.db.commit()
	return {"ok": 1}


COT_EXCEL = ("Mã món", "Tên món", "Nhóm", "Giá mức 1", "Giá mức 2", "Giá mức 3")


@frappe.whitelist()
def xuat_excel_bang(ten):
	"""Tải Excel một bảng: mọi món bán, điền giá rồi nạp lại."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("BGSI", lambda: None)
	import base64

	from frappe.utils.xlsxutils import make_xlsx

	kq = xem_bang(ten)
	ba = kq["bang"]["kieu"] == KIEU_BA
	dong = [list(COT_EXCEL if ba else COT_EXCEL[:4])]
	for m in kq["mon"]:
		dong.append([m["ma"], m["ten"], m["nhom"], m["g1"]] + ([m["g2"], m["g3"]] if ba else []))
	tep = make_xlsx(dong, "Bang gia si")
	return {"ten_file": "bang-gia-si-%s.xlsx" % frappe.scrub(ten), "b64": base64.b64encode(tep.getvalue()).decode()}


def doc_bang_excel(dong, kieu):
	"""Các dòng tệp Excel thành danh sách thay đổi {ma, g1, g2, g3}. Ô giá mức 1
	trống thì bỏ qua (không đổi). THUẦN."""
	if not dong or [str(x or "").strip() for x in dong[0][:4]] != list(COT_EXCEL[:4]):
		raise ValueError("Tệp không đúng mẫu. Tải Excel từ màn Bảng giá sỉ rồi điền.")
	ra = []
	for i, r in enumerate(dong[1:], start=2):
		r = list(r) + [None] * 6
		ma = str(r[0] or "").strip()
		if not ma or r[3] in (None, ""):
			continue
		try:
			g = kiem_dong(kieu, r[3], r[4] if kieu == KIEU_BA else None, r[5] if kieu == KIEU_BA else None)
		except ValueError as e:
			raise ValueError("Dòng %d (%s): %s" % (i, ma, e))
		ra.append({"ma": ma, "g1": g[0], "g2": g[1], "g3": g[2]})
	return ra


@frappe.whitelist(methods=["POST"])
def nap_excel_bang(ten, b64=None):
	"""Đọc tệp Excel, trả các giá để màn hiện thành "đã đổi"; CHƯA lưu."""
	import base64
	import io

	_kiem_sua()
	kieu = frappe.db.get_value(DT_BANG, ten, "kieu")
	if not kieu:
		frappe.throw("Không tìm thấy bảng %s." % ten)
	try:
		from openpyxl import load_workbook

		wb = load_workbook(io.BytesIO(base64.b64decode(b64 or "")), read_only=True, data_only=True)
		dong = [list(r) for r in wb.worksheets[0].iter_rows(values_only=True)]
	except Exception:
		frappe.throw("Không đọc được tệp. Chọn đúng tệp Excel (.xlsx) tải từ màn Bảng giá sỉ.")
	try:
		return {"thay_doi": doc_bang_excel(dong, kieu)}
	except ValueError as e:
		frappe.throw(str(e))


# ------------------------------------------------- bậc giá và giá hợp đồng

@frappe.whitelist(methods=["POST"])
def gan_bac(khach, bang=""):
	"""Sales gán bảng giá cho quán. Trống là bảng quán mới. Ghi vết trên khách."""
	from vagabond.banh_si import _kiem_quyen_sales

	_kiem_quyen_sales()
	if not frappe.db.exists("Customer", khach):
		frappe.throw("Không tìm thấy khách %s." % khach)
	bang = str(bang or "").strip()
	if bang and frappe.db.get_value(DT_BANG, bang, "tat") != 0:
		frappe.throw("Bảng %s không có hoặc đã ngừng dùng." % bang)
	cu = frappe.db.get_value("Customer", khach, "vgb_si_bang_gia") or ""
	if cu == bang:
		return {"ok": 1}
	frappe.db.set_value("Customer", khach, "vgb_si_bang_gia", bang or None)
	frappe.get_doc("Customer", khach).add_comment("Info", "Bảng giá sỉ: %s thành %s" % (cu or "bảng quán mới", bang or "bảng quán mới"))
	frappe.db.commit()
	return {"ok": 1}


def _ghi_gia_hd(khach, ma, gia, tu, den, so_hd=""):
	"""Ghi một giá hợp đồng thành dòng giá riêng (Item Price có customer) của
	bảng "Giá sỉ theo khách". Dòng đang áp bắt đầu trước ngày mới thì khoá hạn
	tới hôm trước; bắt đầu cùng ngày hoặc sau thì sửa tại chỗ (Item Price có vết)."""
	from vagabond import banh_si as bs

	bs.dam_bao()
	mon = frappe.db.get_value("Item", ma, ["name", "stock_uom", "disabled", "is_sales_item", "has_variants"], as_dict=True)
	if not mon or mon.disabled or not mon.is_sales_item or mon.has_variants:
		frappe.throw("Món %s không phải món đang bán." % ma)
	dang = bs.chon_gia([r for r in bs._dong_gia(khach) if r.item_code == ma], tu).get(ma)
	ghi_chu = "Giá hợp đồng khách sỉ%s, đã gồm VAT." % ((" " + so_hd) if so_hd else "")
	if dang and ngay(dang.valid_from) and ngay(dang.valid_from) >= tu:
		ip = frappe.get_doc("Item Price", dang.name)
		ip.price_list_rate = gia
		ip.valid_upto = den
		ip.note = ghi_chu
	else:
		if dang:
			cu = frappe.get_doc("Item Price", dang.name)
			cu.valid_upto = tu - timedelta(days=1)
			cu.flags.ignore_permissions = True
			cu.save(ignore_permissions=True)
		ip = frappe.get_doc({"doctype": "Item Price", "price_list": bs.BANG_GIA, "item_code": ma, "customer": khach,
			"selling": 1, "currency": "VND", "uom": mon.stock_uom, "price_list_rate": gia, "valid_from": tu,
			"valid_upto": den, "note": ghi_chu})
	ip.flags.ignore_permissions = True
	ip.save(ignore_permissions=True)
	return ip.name


def _gui(ma_tin, noi_dung, goi):
	"""Gửi một tin Zalo nội bộ; lỗi kênh chỉ ghi Error Log, không làm hỏng việc duyệt giá."""
	if getattr(frappe.flags, "vagabond_kiem_that", False):
		return
	try:
		from vagabond import kenh_zalo

		tieu_de, dong = kenh_zalo.tach_tin(noi_dung)
		goi(kenh_zalo, tieu_de, dong)
	except Exception as e:
		from vagabond.loi_csdl import chet_giao_dich

		if chet_giao_dich(e):
			raise
		frappe.log_error(frappe.get_traceback(), "gia_si: tin Zalo %s" % ma_tin)


def _bao_hd_cho(noi_dung, name):
	"""Kế toán: có giá hợp đồng thấp hơn mức sàn chờ duyệt."""
	_gui(TIN_HD_CHO, noi_dung, lambda kz, td, d: kz.bao_hoac_ghi_loi("viec", "cong_no", td, d,
		khoa="ghd_cho:%s" % name, nguon=name, ma_tin="kt_gia_hd_si_cho"))


def _bao_hd_kq(noi_dung, name):
	"""Sales: Kế toán đã duyệt hoặc trả lại giá hợp đồng (không mang số tiền)."""
	_gui(TIN_HD_KQ, noi_dung, lambda kz, td, d: kz.bao_hoac_ghi_loi("viec", "don_web", td, d,
		khoa="ghd_kq:%s" % name, nguon=name, ma_tin="bh_si_gia_hd"))


def _bao_hd_het(noi_dung, khoa, khach):
	"""Sales: giá hợp đồng của quán sắp hết hạn."""
	_gui(TIN_HD_HET, noi_dung, lambda kz, td, d: kz.bao_hoac_ghi_loi("viec", "don_web", td, d,
		khoa=khoa, nguon=khach, ma_tin="bh_si_hd_het_han"))


@frappe.whitelist(methods=["POST"])
def gui_gia_hd(khach, ma, gia, so_hd="", tu_ngay=None, den_ngay=None, tep=""):
	"""Sales thêm giá hợp đồng cho một món của quán. Không thấp hơn mức sàn thì
	ghi ngay; thấp hơn thì chờ Kế toán duyệt, quán trả giá bậc tới lúc đó."""
	from vagabond.banh_si import _kiem_quyen_sales

	_kiem_quyen_sales()
	try:
		g = doc_gia(gia)
		if g is None:
			raise ValueError("Gõ giá hợp đồng.")
		tu, den = ngay_hd(tu_ngay, den_ngay, _hom_nay())
	except ValueError as e:
		frappe.throw(str(e))
	if not frappe.db.exists("Customer", khach):
		frappe.throw("Không tìm thấy khách %s." % khach)
	if not frappe.db.exists("Item", {"name": ma, "disabled": 0, "is_sales_item": 1, "has_variants": 0}):
		frappe.throw("Món %s không phải món đang bán." % ma)
	so_hd = re.sub(r"\s+", " ", str(so_hd or "")).strip()[:60]
	# Khoá hàng khách: hai lần bấm gửi cùng lúc thì lần sau thấy phiếu chờ của lần trước.
	frappe.db.sql("select name from `tabCustomer` where name=%s for update", (khach,))
	# v899: món đang ngừng bán cho quán thì phải Bán lại trước (đọc sau khoá hàng khách).
	from vagabond.banh_si import chan_neu_ngung

	chan_neu_ngung(khach, ma)
	cho = frappe.get_all(DT_HD, filters={"khach": khach, "mon": ma, "trang_thai": TT_CHO}, pluck="name")
	for n in cho:
		frappe.db.set_value(DT_HD, n, {"trang_thai": TT_HUY, "ly_do": "Sales gửi giá mới cho món này."})
	san = san_cua_mon(ma)
	doc = frappe.get_doc({"doctype": DT_HD, "khach": khach, "mon": ma, "gia": g, "gia_san": san or 0, "so_hd": so_hd,
		"tep": str(tep or "")[:500], "tu_ngay": tu, "den_ngay": den, "nguoi_gui": frappe.session.user,
		"luc_gui": now_datetime(), "trang_thai": TT_CHO})
	doc.insert(ignore_permissions=True)
	if not can_ke_toan(g, san):
		_ap_hd(doc, "Không thấp hơn mức sàn, ghi ngay.")
		frappe.db.commit()
		return {"ok": 1, "trang_thai": TT_DUYET, "name": doc.name}
	# v1257: soát giá vốn đọc mọi công thức, mất vài giây. Để việc nền làm rồi mới gửi tin,
	# Sales bấm gửi không phải chờ và hàng khách không bị khoá lâu. Tin hỏng thì dòng ở Việc
	# cần làm vẫn còn, vì dòng đó đọc thẳng bảng giá hợp đồng.
	frappe.enqueue("vagabond.gia_si.bao_hd_cho_nen", queue="short", enqueue_after_commit=True, ma_phieu=doc.name)
	frappe.db.commit()
	return {"ok": 1, "trang_thai": TT_CHO, "name": doc.name}


def _nguong_von():
	"""Giá vốn tối đa trên giá sỉ trước thuế (phần trăm). Trống hay ngoài 1 tới 99 là chưa đặt."""
	from vagabond.lib import cfg

	try:
		n = float(cfg().get(TRUONG_NGUONG) or 0)
	except (TypeError, ValueError):
		return None
	return n if 0 < n < 100 else None


def _gia_quan_khac(ds_mon, hn):
	"""{mã: {khách: giá hợp đồng đang áp}} của mọi quán, để so giá xin với quán khác."""
	from vagabond import banh_si as bs

	gom = {}
	for r in bs._dong_gia(None, ds_mon):
		gom.setdefault(r.customer, []).append(r)
	ra = {}
	for kh, rows in gom.items():
		for ma, r in bs.chon_gia(rows, hn).items():
			ra.setdefault(ma, {})[kh] = so_nguyen(r.price_list_rate)
	return ra


def _danh_gia_phieu(rows):
	"""{tên phiếu: danh_gia} cho các phiếu giá hợp đồng. MỘT nguồn cho màn và tin Zalo."""
	from vagabond import gia_von_tam, thue_ban_ra

	if not rows:
		return {}
	hn = ngay(_hom_nay())
	mon = sorted({r.mon for r in rows})
	von, khac, nguong = gia_von_tam.von_va_gia_le(mon), _gia_quan_khac(mon, hn), _nguong_von()
	ra = {}
	for r in rows:
		v = von.get(r.mon) or {}
		tu = max(ngay(r.tu_ngay) or hn, hn)
		thue = thue_ban_ra.muc_theo_ngay(thue_ban_ra.MUC_GIAM, ngay(r.den_ngay) or tu + timedelta(days=NGAY_XET_THUE))
		dg = danh_gia(r.gia, thue, v.get("gia_von"), v.get("thieu") or "", nguong, v.get("gia_le"),
			[g for kh, g in (khac.get(r.mon) or {}).items() if kh != r.khach])
		dg["gia"] = so_nguyen(r.gia)
		dg["ly_do_tra"] = ly_do_tra(dg)
		ra[r.name] = dg
	return ra


def _xem_gia_von():
	return bool(duyet_hd_duoc() or sua_bang_duoc())


def _kiem_xem_gia_von():
	if not _xem_gia_von():
		frappe.throw("Giá vốn chỉ mở cho Kế toán và giám đốc.", frappe.PermissionError)


@frappe.whitelist()
def danh_gia_cho():
	"""Màn Giá hợp đồng sỉ: đề xuất của hệ thống cho mọi giá đang chờ duyệt. Chỉ đọc.

	Có giá vốn nên vai Kế toán hoặc giám đốc là bắt buộc, kể cả khi quyền theo bộ phận
	đã mở màn này cho người khác."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("GHDSI", _kiem_xem_gia_von)
	_kiem_xem_gia_von()
	rows = frappe.get_all(DT_HD, filters={"trang_thai": TT_CHO}, fields=["name", "khach", "mon", "gia", "tu_ngay", "den_ngay"],
		limit_page_length=0)
	return {"dong": _danh_gia_phieu(rows), "nguong": _nguong_von()}


def bao_hd_cho_nen(ma_phieu):
	"""Việc nền: soát giá vốn rồi báo Kế toán. Phiếu đã xử hay đã huỷ thì thôi. Soát hỏng
	thì tin vẫn đi, chỉ thiếu dòng đề xuất."""
	r = frappe.db.get_value(DT_HD, ma_phieu, ["name", "khach", "mon", "gia", "gia_san", "so_hd", "tu_ngay", "den_ngay",
		"trang_thai", "nguoi_gui"], as_dict=True)
	if not r or r.trang_thai != TT_CHO:
		return
	try:
		dg = _danh_gia_phieu([r]).get(r.name)
	except Exception as e:
		from vagabond.loi_csdl import chet_giao_dich

		if chet_giao_dich(e):
			raise
		frappe.log_error(frappe.get_traceback(), "gia_si: soát giá vốn giá hợp đồng")
		dg = None
	ten_khach = frappe.db.get_value("Customer", r.khach, "customer_name") or r.khach
	ten_mon = frappe.db.get_value("Item", r.mon, "item_name") or r.mon
	_bao_hd_cho(tin_hd_cho(ten_khach, ten_mon, r.gia, so_nguyen(r.gia_san) or None, r.so_hd, _ten(r.nguoi_gui), dg), r.name)


def _ap_hd(doc, ghi_chu=""):
	ip = _ghi_gia_hd(doc.khach, doc.mon, so_nguyen(doc.gia), ngay(doc.tu_ngay), ngay(doc.den_ngay), doc.so_hd or "")
	doc.db_set({"trang_thai": TT_DUYET, "nguoi_duyet": frappe.session.user, "luc_duyet": now_datetime(),
		"item_price": ip, "ly_do": ghi_chu or None})


def _doc_khoa(name):
	r = frappe.db.sql("select name, trang_thai from `tab%s` where name=%%s for update" % DT_HD, (name,), as_dict=True)
	if not r:
		frappe.throw("Không tìm thấy giá hợp đồng %s." % name)
	return r[0]


@frappe.whitelist(methods=["POST"])
def duyet_hd(name):
	"""Kế toán duyệt giá hợp đồng: ghi dòng giá riêng, quán trả giá này từ ngày áp dụng."""
	_kiem_duyet()
	r = _doc_khoa(name)
	if r.trang_thai != TT_CHO:
		frappe.throw("Giá này đang %s, không duyệt lại được. Tải lại màn." % r.trang_thai.lower())
	doc = frappe.get_doc(DT_HD, name)
	tu = max(ngay(doc.tu_ngay), ngay(_hom_nay()))
	if ngay(doc.den_ngay) and ngay(doc.den_ngay) < tu:
		frappe.throw("Hợp đồng đã hết hạn ngày %s. Trả lại để Sales gửi giá mới." % ngay(doc.den_ngay).strftime("%d/%m/%Y"))
	doc.tu_ngay = tu
	_ap_hd(doc)
	_bao_hd_kq(tin_hd_kq(doc.ten_khach or doc.khach, doc.ten_mon or doc.mon, doc.gia, True), doc.name)
	frappe.db.commit()
	return {"ok": 1}


@frappe.whitelist(methods=["POST"])
def tra_lai_hd(name, ly_do=""):
	"""Kế toán trả lại giá hợp đồng kèm lý do; quán giữ giá đang trả."""
	_kiem_duyet()
	ly_do = re.sub(r"\s+", " ", str(ly_do or "")).strip()
	if len(ly_do) < 3:
		frappe.throw("Ghi lý do trả lại để Sales biết sửa gì.")
	r = _doc_khoa(name)
	if r.trang_thai != TT_CHO:
		frappe.throw("Giá này đang %s, không trả lại được. Tải lại màn." % r.trang_thai.lower())
	doc = frappe.get_doc(DT_HD, name)
	doc.db_set({"trang_thai": TT_TRA, "nguoi_duyet": frappe.session.user, "luc_duyet": now_datetime(), "ly_do": ly_do[:500]})
	_bao_hd_kq(tin_hd_kq(doc.ten_khach or doc.khach, doc.ten_mon or doc.mon, doc.gia, False, ly_do), doc.name)
	frappe.db.commit()
	return {"ok": 1}


def _ten(user):
	return frappe.db.get_value("User", user, "full_name") or user


@frappe.whitelist()
def ds_hd(trang_thai="", khach="", ky="", tim=""):
	"""Màn Giá hợp đồng chờ duyệt: đếm theo trạng thái, theo quán; lọc khoảng ngày gửi và ô tìm
	(tên món, mã món, tên quán, số hợp đồng, không dấu). Chip đếm theo kết quả tìm."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("GHDSI", _kiem_xem_hd)
	chi_doc = not _co_quyen_xem_hd()
	loc = {}
	hn = ngay(_hom_nay())
	if ky == "thang_nay":
		loc["luc_gui"] = [">=", hn.replace(day=1)]
	elif ky == "thang_truoc":
		dau = hn.replace(day=1)
		loc["luc_gui"] = ["between", [(dau - timedelta(days=1)).replace(day=1), dau - timedelta(days=1)]]
	goc = frappe.get_all(DT_HD, filters=loc, fields=["name", "khach", "ten_khach", "mon", "ten_mon", "gia", "gia_san",
		"so_hd", "tep", "tu_ngay", "den_ngay", "trang_thai", "nguoi_gui", "luc_gui", "nguoi_duyet", "luc_duyet", "ly_do"],
		order_by="luc_gui desc", limit_page_length=0)
	if str(tim or "").strip():
		from vagabond.tim_kiem import khop

		goc = [r for r in goc if khop([r.ten_mon, r.mon, r.ten_khach, r.khach, r.so_hd], tim)]
	dem_tt, dem_kh = {}, {}
	for r in goc:
		dem_tt[r.trang_thai] = dem_tt.get(r.trang_thai, 0) + 1
	theo_tt = [r for r in goc if khop_loc(trang_thai, r.trang_thai)]
	for r in theo_tt:
		dem_kh[r.ten_khach or r.khach] = dem_kh.get(r.ten_khach or r.khach, 0) + 1
	rows = [r for r in theo_tt if khop_loc(khach, r.ten_khach or r.khach)]
	anh = {i.name: i.image or "" for i in frappe.get_all("Item", filters={"name": ["in", list({r.mon for r in rows}) or ["__"]]},
		fields=["name", "image"], limit_page_length=0)}
	for r in rows:
		if chi_doc and r.tep:
			from urllib.parse import quote
			r["tep"] = "/api/method/vagabond.gia_si.tai_tep_hd?name=" + quote(r.name, safe="")
		r["anh"] = anh.get(r.mon, "")
		r["ten_nguoi_gui"] = _ten(r.nguoi_gui) if r.nguoi_gui else ""
		for k in ("tu_ngay", "den_ngay", "luc_gui", "luc_duyet"):
			r[k] = str(r[k] or "")
	return {"rows": rows, "dem_tt": dem_tt, "dem_kh": dem_kh, "tong": len(goc), "trang_thai": list(TRANG_THAI_HD),
		"duyet": 1 if duyet_hd_duoc() else 0}


def hd_cua_khach(khach, gioi_han=30):
	"""Giá hợp đồng gần nhất của một khách cho màn Giá khách sỉ (chờ, trả lại, đã duyệt)."""
	return frappe.get_all(DT_HD, filters={"khach": khach, "trang_thai": ["!=", TT_HUY]},
		fields=["name", "mon", "ten_mon", "gia", "gia_san", "so_hd", "tep", "tu_ngay", "den_ngay", "trang_thai", "ly_do",
			"luc_gui"], order_by="luc_gui desc", limit_page_length=gioi_han)


def viec(vai):
	"""Dòng Việc cần làm cho Kế toán: giá hợp đồng chờ duyệt (lọc ngay trong câu đọc)."""
	if not duyet_hd_duoc(set(vai or ())):
		return []
	from vagabond import viec_tu_dong as vtd

	ra = []
	for r in frappe.get_all(DT_HD, filters={"trang_thai": TT_CHO}, fields=["name", "ten_khach", "khach", "ten_mon",
			"mon", "gia", "luc_gui"], order_by="luc_gui asc", limit_page_length=0):
		ra.append(vtd.dong_viec("gia_hd_si", r.name, TT_CHO, "%s · %s · %s" % (r.ten_khach or r.khach, r.ten_mon or r.mon,
			vnd(r.gia)), str(r.luc_gui or "")[:10], False))
	return ra


def nhac_het_han():
	"""Hằng ngày: giá hợp đồng sắp hết hạn trong 15 ngày tới, báo nhóm Bán hàng
	một lần mỗi hợp đồng để Sales gia hạn; hết hạn thì quán tự về bảng giá được gán."""
	hn = ngay(_hom_nay())
	moc = hn + timedelta(days=NHAC_TRUOC)
	ds = frappe.get_all(DT_HD, filters={"trang_thai": TT_DUYET, "den_ngay": ["between", [hn, moc]]},
		fields=["name", "khach", "ten_khach", "ten_mon", "so_hd", "den_ngay"], limit_page_length=0)
	gom = {}
	for r in ds:
		gom.setdefault((r.khach, r.ten_khach, r.so_hd or "", str(r.den_ngay)), []).append(r.ten_mon)
	for (kh, ten, so_hd, den), mon in gom.items():
		d = ngay(den)
		noi_dung = "\n".join(["GIÁ HỢP ĐỒNG SỈ SẮP HẾT HẠN", "Khách: %s" % (ten or kh),
			"Hết hạn: %s" % d.strftime("%d/%m/%Y")] + (["Hợp đồng: %s" % so_hd] if so_hd else []) +
			["Món: %s" % ", ".join(mon[:10]), "Sau ngày này quán trả giá bảng được gán. Gia hạn ở app: Đơn hàng và Sales > Khách sỉ web."])
		_bao_hd_het(noi_dung, "ghd_het:%s:%s:%s" % (kh, so_hd, den), kh)


# ------------------------------------------------- Nhận bảng giá tự động

def bang_cong_khai(hn=None):
	"""Bảng quán mới đang dùng, dạng trang khách đọc: tên, kiểu, ngưỡng, món có giá."""
	ten = bang_quan_moi()
	if not ten:
		return None
	b = frappe.db.get_value(DT_BANG, ten, ["name", "kieu", "muc_2", "muc_3", "ap_tu"], as_dict=True)
	muc = _muc_bang(ten, hn or _hom_nay())
	if not muc:
		return None
	ba = b.kieu == KIEU_BA
	m2, m3 = so_nguyen(b.muc_2) or MUC_2, so_nguyen(b.muc_3) or MUC_3
	mon = []
	for it in _mon_ban(muc):
		mon.append({"ma": it.name, "ten": it.item_name, "anh": it.image or "", "nhom": it.item_group or "",
			"gia": cot_gia_cong_khai(muc[it.name], ba, m2, m3)})
	mon.sort(key=lambda x: (x["nhom"], x["ten"]))
	cot = [[1, m2 - 1], [m2, m3 - 1], [m3, 0]] if ba else [[1, 0]]
	return {"ten": b.name, "ba_muc": 1 if ba else 0, "cot": cot, "ap_tu": str(b.ap_tu or ""), "mon": mon}


def _so_lan_gui(sdt, hn):
	from vagabond.banh_si import DT_DK

	return frappe.db.count(DT_DK, {"sdt": sdt, "creation": [">=", str(hn)], "gui_bang": ["like", "Đã gửi%"]})


TU_GUI_TAT, TU_GUI_THU, TU_GUI_BAT = "Tắt", "Chỉ gửi số thử", "Bật"


def _duoi_so(s):
	so = re.sub(r"\D", "", str(s or ""))
	return so[-9:] if len(so) >= 9 else ""


def duoc_tu_gui(che_do, sdt, so_thu=""):
	"""v899 (anh Việt 18/12: chưa bật gửi Zalo tự động khi anh chưa duyệt). THUẦN.

	Ô Cài đặt "Tự gửi bảng giá sỉ qua Zalo": Tắt (mặc định, kể cả ô trống hay
	giá trị lạ) thì không gửi; Chỉ gửi số thử thì chỉ gửi khi số quán để lại nằm
	trong ô Số Zalo thử (so 9 số cuối); Bật thì gửi mọi quán."""
	if che_do == TU_GUI_BAT:
		return True
	if che_do == TU_GUI_THU:
		d = _duoi_so(sdt)
		return bool(d) and d in {_duoi_so(x) for x in re.split(r"[,;\n]+", str(so_thu or "")) if x.strip()}
	return False


def gui_bang_gia(dk_name, sdt, ten_quan, ma):
	"""Quán chọn Nhận bảng giá: gửi tin Zalo có link trang bảng giá ngay, không
	qua Sales. Trả (đã gửi, câu kết quả). Không làm hỏng việc đăng ký khi Zalo lỗi."""
	from vagabond.banh_si import DT_DK
	from vagabond.lib import cfg

	if getattr(frappe.flags, "vagabond_kiem_that", False):
		kq = (False, "Chưa gửi: đang chạy kiểm thử")
	elif not bang_cong_khai():
		kq = (False, "Chưa gửi: chưa có bảng giá cho quán mới")
	elif not con_gui_duoc(_so_lan_gui(sdt, ngay(_hom_nay()))):
		kq = (False, "Chưa gửi: số này đã nhận %d lần hôm nay" % GUI_TOI_DA_NGAY)
	elif not duoc_tu_gui(cfg().get("bang_gia_si_tu_gui"), sdt, cfg().get("bang_gia_si_so_thu")):
		kq = (False, "Chưa gửi: chưa bật tự gửi bảng giá sỉ, Sales gửi tay")
	else:
		c = cfg()
		mau = (c.get("zns_template_bang_gia_si") or "").strip()
		if not mau:
			kq = (False, "Chưa gửi: chưa khai mã mẫu Zalo Bảng giá sỉ ở Cài đặt")
		else:
			from vagabond import zalo
			from vagabond.lib import sdt84

			try:
				so84 = sdt84(sdt)
				xong, loi = zalo.gui_tin(c, so84, mau, {"ten_quan": ten_quan[:30], "link": link_xem(ma)},
					dau_vet="vgb-bsi-%s" % dk_name[:12])
				kq = (True, "Đã gửi qua Zalo") if xong else (False, "Chưa gửi: %s" % (loi or "Zalo từ chối")[:100])
			except Exception as e:
				from vagabond.loi_csdl import chet_giao_dich

				if chet_giao_dich(e):
					raise
				frappe.log_error(frappe.get_traceback(), "gia_si: gửi bảng giá Zalo")
				kq = (False, "Chưa gửi: lỗi kết nối Zalo")
	frappe.db.set_value(DT_DK, dk_name, "gui_bang", kq[1], update_modified=False)
	return kq


def link_xem(ma):
	"""Link trang bảng giá trên miền khách (không phải miền app nội bộ)."""
	from vagabond.ten_mien import link_khach

	return "%s?k=%s" % (link_khach("/bang-gia-si"), ma)


def trang_bang_gia(ma):
	"""Dữ liệu trang /bang-gia-si cho link trong tin Zalo. Mã lạ thì None."""
	from vagabond.banh_si import DT_DK

	ma = str(ma or "")
	if not re.fullmatch(r"[a-f0-9]{32}", ma):
		return None
	dk = frappe.db.get_value(DT_DK, {"ma_xem": ma}, ["name", "ten_quan"], as_dict=True)
	if not dk:
		return None
	b = bang_cong_khai()
	return {"ten_quan": dk.ten_quan, "bang": b}


def _co_quyen_xem_hd():
	from vagabond.banh_si import QUYEN_SALES_SI
	return bool(duyet_hd_duoc() or set(QUYEN_SALES_SI) & _vai())


def _kiem_xem_hd():
	if not _co_quyen_xem_hd():
		frappe.throw("Màn này mở cho Kế toán, Sales và giám đốc.")


@frappe.whitelist()
def tai_tep_hd(name):
	"""Cửa tải hẹp: chỉ tệp gắn đúng dòng giá hợp đồng đang đọc."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("GHDSI", _kiem_xem_hd)
	url = frappe.db.get_value(DT_HD, name, "tep")
	if not url or not url.startswith(("/private/files/", "/files/")):
		frappe.throw("Hợp đồng chưa có tệp đính kèm hợp lệ.", frappe.PermissionError)
	file_name = frappe.db.get_value("File", {"file_url": url,
		"attached_to_doctype": DT_HD, "attached_to_name": name}, "name")
	if not file_name:
		frappe.throw("Tệp chưa được gắn đúng hợp đồng.", frappe.PermissionError)
	f = frappe.get_doc("File", file_name)
	if f.attached_to_doctype != DT_HD or f.attached_to_name != name or f.file_url != url:
		frappe.throw("Tệp không thuộc hợp đồng đang xem.", frappe.PermissionError)
	frappe.local.response.filename = f.file_name
	frappe.local.response.filecontent = f.get_content()
	frappe.local.response.type = "download"
	frappe.local.response.display_content_as = "attachment"
