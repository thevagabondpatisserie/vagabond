# -*- coding: utf-8 -*-
"""v1149 Huỷ đơn: phép THUẦN (không chạm Frappe).

Anh Việt 28/12/2026: Sales chưa có nút huỷ đơn trong Chat tư vấn khách, "tính luồng này sao cho máy can thiệp
được nhiều nhất". Ở đây: đọc tin khách để đoán ý huỷ và lý do, đọc tài khoản khách gửi để nhận tiền hoàn,
tính phần tiền khách trả ngoài sao kê, soạn các câu máy kể cho Sales trước khi huỷ.

Máy chỉ gợi ý và điền sẵn. Sales bấm mới huỷ, đơn không tự huỷ (anh chốt 27/12/2026)."""

import re

from vagabond import so_don_erp_thuan as S
from vagabond.hop_thu_thuan import TU_KHOA_TK, _la_so_dien_thoai, bo_dau

# Các cách trả không đi qua sao kê ngân hàng, và cách hoàn. Hoàn "the": trả lại vào chính thẻ, ví đó.
CACH_KHAC = (("charged_by_onepay", "Thẻ OnePay", "the"), ("charged_by_card", "Quẹt thẻ", "the"), ("charged_by_momo", "Ví MoMo", "the"),
	("charged_by_vnpay", "VNPay", "the"), ("charged_by_qrpay", "QR Pay", "the"), ("cash", "Tiền mặt", "tk"),
	("transfer_money", "Chuyển khoản ghi tay, chưa thấy trên sao kê", "tk"))

# ---------------------------------------------------------------- ý huỷ và lý do

# "Huy" không dấu còn là tên người: chỉ nhận khi đi kèm chữ đơn, bánh, giúp... "huỷ", "hủy" có dấu thì nhận luôn.
_HUY_DAU = re.compile(r"\b(huỷ|hủy)\b", re.I)
_HUY_KHONG_DAU = re.compile(r"\bhuy (don|banh|giup|dum|order|dat)\b|\bcancel\b|\b(khong|ko|k|hong) (lay|dat|nhan|mua) (banh |don )?nua\b|\bthoi (khong|ko|k) (lay|dat|mua)\b")
_KHONG_HUY = re.compile(r"\b(dung|khong|ko|k|chua|khoi)( can| muon| phai| co| bi| he)* (huy|cancel)\b|\b(tai xe|shop|tiem|xe) (vua |da |bi )?huy\b|"
	r"\bhuy (hoa don|chuyen|ket ban)\b|\b(chinh sach|quy dinh|dieu kien|phi) (hoan )?huy\b|\b(bi|tu) huy\b")
_LY_DO = (("Trung don", re.compile(r"\b(trung don|dat trung|bi trung|dat (nham )?(2|hai) lan)\b")),
	("Khach dat nham ngay", re.compile(r"\b(nham|sai|lon) (ngay|gio|lich)\b")))


def y_huy(chu):
	"""Tin này có phải khách xin huỷ đơn không."""
	chu = " ".join(str(chu or "").split())
	tho = bo_dau(chu).lower()
	if _KHONG_HUY.search(tho):
		return False
	return bool(_HUY_DAU.search(chu) or _HUY_KHONG_DAU.search(tho))


def doan_ly_do(cac_tin):
	"""(khoá lý do, tin làm căn cứ) theo tin khách, mới trước. Không thấy khách xin huỷ thì ("", "")."""
	for i, chu in enumerate(cac_tin or []):
		if not y_huy(chu):
			continue
		# Lý do hay nằm ở tin liền trước, liền sau câu xin huỷ.
		for gan in [chu] + list(cac_tin[max(0, i - 2):i]) + list(cac_tin[i + 1:i + 3]):
			tho = bo_dau(str(gan or "")).lower()
			for k, mau in _LY_DO:
				if mau.search(tho):
					return k, " ".join(str(chu).split())[:200]
		return "Khach doi y", " ".join(str(chu).split())[:200]
	return "", ""


# ---------------------------------------------------------------- tài khoản khách gửi

_CUM_SO = re.compile(r"(?<![\w.])\d(?:[ .\-]?\d){5,18}(?!\w)")
_NHAN_TEN = re.compile(r"(?:chủ\s*tk|chủ\s*tài\s*khoản|tên\s*tk|tên\s*tài\s*khoản|ctk|tên)\s*[:\-]\s*([^\d\n,;]{4,60})", re.I)
_TIEN = re.compile(r"^\d{1,3}(?:[.]\d{3})+$")


# Chữ đứng ngay trước số cho biết đó là số liên hệ, và chữ cho biết đó là số tài khoản.
_NHAN_DT = re.compile(r"\b(?:sdt|so dt|dt|dien thoai|phone|hotline|zalo|lien he|lien lac|lh|goi|alo)\b")
_NHAN_TK = re.compile(r"\b(?:stk|so tk|so tai khoan|tai khoan|tk)\b")


def _tu(chu):
	return re.findall(r"[a-z0-9]+", bo_dau(chu).lower())


def _so_tk(chu, co_nh, tra_nh):
	"""Số tài khoản trong một tin. Số có nhãn liên hệ đứng trước thì không bao giờ nhận. Số di động chỉ nhận khi
	chữ tài khoản hoặc tên ngân hàng nằm sát chính số đó trong cùng tin (Codex #1148)."""
	tho = " %s " % re.sub(r"[^a-z0-9/]+", " ", bo_dau(chu).lower())
	co_tu = co_nh or any(" %s " % k in tho for k in TU_KHOA_TK)
	if not co_tu:
		return ""
	dt, het = "", 0
	for m in _CUM_SO.finditer(chu):
		cum = m.group(0)
		so = re.sub(r"\D", "", cum)
		truoc = " ".join(_tu(chu[het:m.start()])[-5:])
		het = m.end()
		if _TIEN.match(cum) or re.match(r"^\d{1,2}[.\-]\d{1,2}[.\-]\d{4}$", cum):
			continue
		nhan_tk = [x.end() for x in _NHAN_TK.finditer(truoc)]
		nhan_dt = [x.end() for x in _NHAN_DT.finditer(truoc)]
		if nhan_dt and (not nhan_tk or nhan_dt[-1] > nhan_tk[-1]):
			continue
		if _la_so_dien_thoai(so):
			if not dt and (nhan_tk or _ngan_hang(" ".join(truoc.split()[-3:]), tra_nh) or _ngan_hang(" ".join(_tu(chu[m.end():])[:3]), tra_nh)):
				dt = so
			continue
		return so
	return dt


def _ngan_hang(chu, tra_nh):
	"""Tên ngân hàng chuẩn trong tin: dò cụm 3, 2, 1 từ qua tra_nh (khớp chắc, không đoán)."""
	tu = re.findall(r"[a-z]+", bo_dau(chu).lower())
	for n in (3, 2, 1):
		for i in range(len(tu) - n + 1):
			ten = tra_nh("".join(tu[i:i + n])) if len("".join(tu[i:i + n])) >= 2 else ""
			if ten:
				return ten
	return ""


def _ten_chu(chu):
	m = _NHAN_TEN.search(chu)
	if m:
		return " ".join(m.group(1).split()).upper()[:60]
	# Tên chủ tài khoản hay gõ in hoa: cụm 2 tới 5 từ in hoa, không phải tên ngân hàng.
	for cum in re.findall(r"(?:[^\W\d_]+[ \t]+){1,4}[^\W\d_]+", chu):
		tu = [w for w in cum.split()]
		if len(tu) >= 2 and all(w.isupper() for w in tu) and not re.search(r"\b(BANK|STK|TK|CTK|NGAN HANG|VCB|TCB|ACB|MB|BIDV)\b", bo_dau(cum).upper()):
			return " ".join(tu)[:60]
	return ""


def doc_tai_khoan(tins, tra_nh):
	"""Tài khoản nhận tiền khách vừa gửi. tins: [{chu, luc}] mới trước; tra_nh(cụm không dấu, liền) -> tên ngân hàng chuẩn hoặc "".
	Khách hay tách ba tin (ngân hàng, số, tên) nên tìm phần còn thiếu ở hai tin liền trước, liền sau.
	Trả {so_tk, ngan_hang, ten_tk, luc} hoặc None. Sales vẫn đọc lại trước khi gửi."""
	tins = [x for x in tins or [] if str(x.get("chu") or "").strip()]
	nh = [_ngan_hang(str(x["chu"]), tra_nh) for x in tins]
	for i, x in enumerate(tins):
		gan = [i] + [j for j in (i - 1, i + 1, i - 2, i + 2) if 0 <= j < len(tins)]
		so = _so_tk(str(x["chu"]), any(nh[j] for j in gan), tra_nh)
		if not so:
			continue
		return {"so_tk": so, "ngan_hang": next((nh[j] for j in gan if nh[j]), ""),
			"ten_tk": next((t for t in (_ten_chu(str(tins[j]["chu"])) for j in gan) if t), ""), "luc": str(x.get("luc") or "")[:16]}
	return None


# ---------------------------------------------------------------- tiền khách đã trả

def tra_khac(o, da_nhan=0):
	"""[(tên cách, số, cách hoàn)] phần khách trả mà sao kê không thấy. da_nhan: số sao kê thấy cho đơn.
	Chuyển khoản Sales ghi tay mà sao kê về SAU khi huỷ thì chuyển sang phần sao kê, không tính hai lần."""
	o = o or {}
	them = max(0, S.so(da_nhan) - S.tu_ngan_hang(o))
	ra, da_ke = [], 0
	for k, ten, hoan in CACH_KHAC:
		so = S.so(o.get(k))
		da_ke += so
		if k == "transfer_money":
			tru = min(so, them)
			so, them = so - tru, them - tru
		if so > 0:
			ra.append((ten, int(so), hoan))
	# Đơn web ghi một số trả trước không rõ cách.
	con = S.so(o.get("prepaid")) - S.tu_ngan_hang(o) - da_ke
	con -= min(max(0, con), them)
	if con >= 1:
		ra.append(("Trả trước trên đơn web", int(con), "tk"))
	return ra


def chu_tra_khac(ds):
	return ", ".join("%s %s" % (ten, S.vnd(so)) for ten, so, _h in ds or [])


def can_tai_khoan(da_nhan, khac):
	"""Có cần xin số tài khoản của khách không: trả hết bằng thẻ, ví thì hoàn về chính thẻ đó."""
	return S.so(da_nhan) > 0 or any(h == "tk" for _t, _s, h in khac or [])


def cau_hoan(da_nhan, khac):
	"""Đoạn tiền trong tin báo huỷ gửi khách. Không hứa số hoàn: mức hoàn do giám đốc quyết."""
	tong = int(S.so(da_nhan) + sum(s for _t, s, _h in khac or []))
	if tong <= 0:
		return ""
	if can_tai_khoan(da_nhan, khac):
		return ("The Vagabond đã nhận %s cho đơn hàng này. Để làm thủ tục hoàn tiền, vui lòng cung cấp tên ngân hàng, "
			"số tài khoản và tên chủ tài khoản." % S.vnd(tong))
	return "The Vagabond đã nhận %s cho đơn hàng này. Khoản hoàn sẽ được chuyển về đúng thẻ hoặc ví đã thanh toán." % S.vnd(tong)


# ---------------------------------------------------------------- câu kể cho Sales

def viec_may(x):
	"""Các việc máy làm khi bấm Huỷ. x: {link, qr, banh, van_don, chuyen, diem, bep}. Chỉ kể việc có thật với đơn này."""
	ra = []
	if x.get("qr"):
		ra.append("Khoá link thanh toán và mã QR để khách không trả nhầm.")
	if x.get("banh"):
		ra.append("Trả bánh của đơn về Kiểm bánh để bán cho khách khác.")
	if x.get("van_don"):
		ra.append("Huỷ vận đơn" + (", gỡ khỏi chuyến giao." if x.get("chuyen") else "."))
	if x.get("diem"):
		ra.append("Trả lại điểm thành viên khách đã dùng cho đơn.")
	if x.get("bep"):
		ra.append("Báo Bếp trên Zalo: đơn đã vào yêu cầu sản xuất nay huỷ.")
	if x.get("khac"):
		ra.append("Báo Kế toán hoàn phần khách trả bằng %s." % x["khac"])
	return ra


def cau_khoa(tt, vd, hoa_don):
	"""Vì sao chưa huỷ được và làm gì tiếp; rỗng là huỷ được."""
	if tt in S.DA_HUY:
		return "Đơn này đã huỷ rồi."
	if hoa_don:
		return "Đơn đã ghi sổ hoá đơn nên không huỷ được nữa. Khách trả bánh thì làm phiếu hoàn tiền từ hoá đơn ở màn Doanh thu."
	if vd == "Đã giao" or tt == S.TT_DA_NHAN:
		return "Đơn đã giao xong nên không huỷ được. Khách trả bánh thì làm phiếu hoàn tiền từ hoá đơn ở màn Doanh thu."
	if vd == "Đang giao" or tt >= S.TT_DA_GUI:
		return "Bánh đang trên đường giao. Gọi nhân viên giao hàng hoặc tài xế quay về, ghi Không giao được ở Vận đơn, rồi huỷ đơn."
	return ""
