"""v957 Tăng ca: chấm ra trễ thì app hỏi, người ở lại tự gửi, đúng người duyệt, vào tệp tính lương.

Anh Việt chốt 22/12/2026:
- tới 20 giờ mỗi tháng: người phụ trách duyệt; trên 20 tới 40 giờ: Kế toán duyệt; quá 40 giờ: không gửi được;
- giám đốc không phải duyệt, nên không có trong Việc cần làm của giám đốc.
Kèm trần 200 giờ mỗi năm. Hệ số 1,5 ngày thường, 2 ngày làm thứ bảy trong tuần, 3 ngày lễ.
Giờ tăng ca chỉ tính khi ĐÃ DUYỆT, không vượt số phút thật sự ở lại, và đi riêng với công của ca. Yêu cầu là một
dòng "Vagabond Yeu Cau Nhan Su" loại tang_ca, dùng chung ô Duyệt, nhật ký và phép chặn khoá kỳ. Mặc định TẮT.
"""

import datetime

import frappe

from vagabond import cham_cong as cc

LOAI = "tang_ca"
BUOC_PHUT = 15
TRE_TU = 30            # ra trễ từ 30 phút mới hỏi
PHU_TRACH_GIO, THANG_GIO, NAM_GIO = 20, 40, 200
HE_SO = (1.5, 2.0, 3.0)
# Ngày nghỉ lễ hưởng nguyên lương. Cố định theo ngày dương: (tháng-ngày, tên, áp dụng từ năm).
# 24/11: Nghị quyết 28/2026/QH16. 27/7: luật sửa đổi Bộ luật Lao động thông qua 21/11/2026, hiệu lực 01/03/2027.
LE_CO_DINH = (("01-01", "Tết Dương lịch", 0), ("04-30", "Ngày Chiến thắng", 0), ("05-01", "Quốc tế Lao động", 0), ("07-27", "Thương binh, liệt sĩ", 2027),
	("09-02", "Quốc khánh", 0), ("11-24", "Ngày Văn hóa Việt Nam", 2026))
# Đổi theo từng năm: Tết âm, Giỗ Tổ và ngày thứ hai của Quốc khánh. 2027: Thông báo 11483/TB-BNV ngày 09/10/2026, hai
# ngày trước và ba ngày sau Giao thừa; 09/02 và 10/02 là nghỉ bù của công chức nên không ở đây. Có thông báo năm mới thì thêm năm.
LE_THEO_NAM = {
	2026: tuple(("02-%d" % d, "Tết Nguyên đán") for d in range(16, 21)) + (("04-26", "Giỗ Tổ Hùng Vương"), ("09-01", "Quốc khánh")),
	2027: tuple(("02-0%d" % d, "Tết Nguyên đán") for d in range(4, 9)) + (("04-16", "Giỗ Tổ Hùng Vương"), ("09-03", "Quốc khánh")),
}
SO_NGAY_HOI = 7
CA_DAI_PHUT = 240      # làm thêm quá chừng này trong một ngày thì thẻ duyệt nhắc


# ------------------------------------------------------------- thuần

def phut_o_lai(r, cd):
	"""THUẦN: số phút ở lại sau giờ hết ca, theo giờ đang dùng để tính công (giờ sửa nếu có). Ca phát sinh không
	có giờ hết ca nên không có tăng ca. Mỗi ca tối đa cc.TC_CA_PHUT. Khoảng vắng sau giờ hết ca không tính."""
	if int(r.get("phat_sinh") or 0):
		return 0
	_bd, kt = cc.khung_ca(r.get("ngay"), r.get("gio_vao"), r.get("gio_ra"))
	vao, ra = cc.gio_dung(r, cd)
	if not kt or not vao or not ra or ra <= kt:
		return 0
	tu = max(kt, vao)  # vào sau giờ hết ca thì chỉ tính từ lúc vào (Codex 955)
	if ra <= tu:
		return 0
	return min(cc.TC_CA_PHUT, max(0, int((ra - tu).total_seconds() // 60) - cc.phut_vang(r, tu, ra)))


def lam_tron(phut):
	"""THUẦN: tròn xuống bội số 15 phút."""
	return int(phut or 0) // BUOC_PHUT * BUOC_PHUT


def cap_duyet(da, phut):
	"""THUẦN: 1 người phụ trách, 2 Kế toán, 0 là quá mức tháng. da: số phút khác trong tháng."""
	tong = int(da or 0) + int(phut or 0)
	return 1 if tong <= PHU_TRACH_GIO * 60 else 2 if tong <= THANG_GIO * 60 else 0


def con_xin(thang, nam):
	"""THUẦN: số phút còn gửi được, theo mức tháng và mức năm."""
	return max(0, min(THANG_GIO * 60 - int(thang or 0), NAM_GIO * 60 - int(nam or 0)))


def le_cua_nam(nam):
	"""THUẦN: ngày lễ có sẵn của một năm, theo thứ tự: [{ngay, ten}]."""
	n = int(nam)
	ds = [(md, ten) for md, ten, tu in LE_CO_DINH if n >= tu] + list(LE_THEO_NAM.get(n, ()))
	return [{"ngay": "%d-%s" % (n, md), "ten": ten} for md, ten in sorted(ds)]


def la_le(ngay, them=None, bo=None):
	"""THUẦN: ngày này có phải ngày lễ không. them, bo: ngày thêm và ngày đã bỏ trong Cài đặt (ngay_le, bo_le);
	ngày nằm ở cả hai (tự thêm trước, sau này mới có sẵn) thì theo lần bỏ."""
	d = cc.ngay(ngay)
	return str(d) not in (bo or []) and (str(d) in (them or []) or any(x["ngay"] == str(d) for x in le_cua_nam(d.year)))


def le_cho_man(hom_nay):
	"""THUẦN: ngày lễ có sẵn của năm nay và năm sau cho màn Cài đặt. du=0: năm đó chưa có Tết, Giỗ Tổ."""
	n = cc.ngay(hom_nay).year
	return [{"nam": x, "du": 1 if x in LE_THEO_NAM else 0, "ds": le_cua_nam(x)} for x in (n, n + 1)]


def he_so_ngay(ngay, le, so_ngay_truoc, bo=None):
	"""THUẦN: hệ số của một ngày. le, bo: ngày lễ thêm và bỏ trong Cài đặt; so_ngay_truoc: số ngày khác đã làm
	trong tuần trước ngày này (đủ 6 ngày thì hôm nay là ngày nghỉ hằng tuần)."""
	if la_le(ngay, le, bo):
		return 3.0
	return 2.0 if so_ngay_truoc >= 6 else 1.5


def chu_phut(p):
	"""THUẦN: 90 thành "1 giờ 30 phút"."""
	g, d = divmod(int(p or 0), 60)
	return " ".join(x for x in ("%d giờ" % g if g else "", "%d phút" % d if d else "") if x) or "0 phút"


def loi_gui(phut, o_lai, thang, nam, ly_do):
	"""THUẦN: vì sao không gửi được; rỗng là gửi được."""
	try:
		p = int(phut)
	except (TypeError, ValueError):
		return "Chọn số phút làm thêm."
	if o_lai < TRE_TU:
		return "Chỉ gửi tăng ca khi ra ca trễ từ %d phút." % TRE_TU
	if p < BUOC_PHUT or p % BUOC_PHUT:
		return "Số phút làm thêm tính theo bước %d phút." % BUOC_PHUT
	if p > lam_tron(o_lai):
		return "Ca này ở lại %s, không gửi nhiều hơn được." % chu_phut(o_lai)
	if p > con_xin(thang, nam):
		nam_het = NAM_GIO * 60 - nam < THANG_GIO * 60 - thang
		return "%s đã có %s tăng ca, thêm %s là quá mức %d giờ. Hỏi Kế toán." % (
			"Năm nay" if nam_het else "Tháng này", chu_phut(nam if nam_het else thang), chu_phut(p), NAM_GIO if nam_het else THANG_GIO)
	if not str(ly_do or "").strip():
		return "Ghi lý do."
	return ""


def tinh(r, cd, duyet, quy=None):
	"""THUẦN: phần tăng ca của một dòng công. duyet: {"phut", "he_so"} đã duyệt. Giờ bị sửa ngắn lại sau khi duyệt
	thì chỉ còn phần thật sự ở lại. quy: quỹ tăng ca cả ngày (may_duyet_ns.quy_ngay), áp khi lịch ngày đó đủ 8 tiếng."""
	p = min(int((duyet or {}).get("phut") or 0), phut_o_lai(r, cd))
	if quy and quy["du"]:
		p = min(p, lam_tron(quy["phut"].get(r.get("name"))))
	return {"tc_phut": p, "tc_he_so": float(duyet.get("he_so") or HE_SO[0])} if p else {}


# ------------------------------------------------------------- đọc

def _ds_dung(nv, ngay, bo=None, cho=True, khoa=False):
	"""Các đơn tăng ca trong năm kèm số phút đang được tính: đơn đã duyệt đọc lại đúng số của bảng công, không đọc số lưu trong
	đơn, để giờ một ca bị sửa sau khi duyệt thì mức tháng, mức năm cũng đổi theo."""
	from vagabond import may_duyet_ns
	from vagabond import yeu_cau_ns as yc
	d, cd = cc.ngay(ngay), cc._cd()
	tt = (yc.DA_DUYET,) + (yc.DANG_CHO if cho else ())
	ds = frappe.db.sql("select name, ngay, so_phut, lich_ca, trang_thai from `tab" + yc.DT + "` where nhan_vien=%s and loai=%s and trang_thai in %s and ngay between %s and %s" + (" for update" if khoa else ""),
		(nv, LOAI, tt, datetime.date(d.year, 1, 1), datetime.date(d.year, 12, 31)), as_dict=True)
	ds = [r for r in ds if r.name != bo]
	that = [r for r in ds if r.trang_thai == yc.DA_DUYET and r.lich_ca and may_duyet_ns.ap_dung(cd, r.ngay)]
	if that:
		cong = {r.name: t.get("tc_phut") or 0 for r, t in cc.tinh_nhieu(cc.dong_lich({"name": ["in", [r.lich_ca for r in that]]}), cd)}
		for r in that:
			r.so_phut = cong.get(r.lich_ca, 0)
	return ds


def _da_dung(nv, ngay, bo=None, cho=True, khoa=False):
	"""(phút trong tháng, phút trong năm) của tăng ca đã duyệt, và đang chờ nếu cho. Đường ghi gọi với khoa=True SAU
	khi khoá người: đọc có khoá mới thấy yêu cầu lượt trước vừa ghi. Màn chỉ xem thì không khoá."""
	d, ds = cc.ngay(ngay), _ds_dung(nv, ngay, bo, cho, khoa)
	return sum(int(r.so_phut or 0) for r in ds if str(r.ngay)[:7] == str(d)[:7]), sum(int(r.so_phut or 0) for r in ds)


def _khoa_nguoi(nv):
	frappe.db.sql("select name from `tabEmployee` where name=%s for update", nv)


def khoa_truoc(ma):
	"""Khoá người TRƯỚC dòng yêu cầu, cùng thứ tự với gui: gửi và duyệt cùng lúc không khoá vòng nhau."""
	from vagabond import yeu_cau_ns as yc
	nv = frappe.db.get_value(yc.DT, {"name": ma or "", "loai": LOAI}, "nhan_vien")
	if nv:
		_khoa_nguoi(nv)


def _he_so(nv, ngay, cd):
	d = cc.ngay(ngay)
	bd = cc.dau_tuan(d)
	ds = cc.dong_lich({"nhan_vien": nv, "ngay": ["between", [bd, d]], "trang_thai": cc.DA_GUI})
	return he_so_ngay(d, cd.get("ngay_le"), len({str(r.ngay) for r in ds if cc.ngay(r.ngay) < d and cc.gio_dung(r, cd)[0]}), cd.get("bo_le"))


def _ky_khoa(ngay):
	return bool(frappe.db.get_value(cc.DT_KY, {"thang": str(ngay)[:7], "khoa": 1}, "name"))


def cho_man(hs, gan, cd):
	"""Phần tăng ca của màn Chấm công. gan: các ca 7 ngày gần đây. ds: ca ra trễ chưa gửi (khong=1 là đã bấm Không
	làm thêm); gui: {mã ca: câu} của ca đã gửi; bị từ chối thì có ở cả hai để gửi lại. Tắt thì None."""
	if not cd.get("tang_ca"):
		return None
	from vagabond import yeu_cau_ns as yc
	tre = [(r, phut_o_lai(r, cd)) for r in gan if r.trang_thai == cc.DA_GUI]
	tre = [(r, p) for r, p in tre if p >= TRE_TU]
	da, lai = {}, set()
	for y in frappe.get_all(yc.DT, filters={"lich_ca": ["in", [r.name for r, _p in tre] or [""]], "loai": LOAI, "trang_thai": ["!=", yc.DA_HUY]},
			fields=["lich_ca", "so_phut", "trang_thai"], order_by="creation asc", limit_page_length=0):
		da[y.lich_ca] = "Tăng ca %s: %s" % (chu_phut(y.so_phut), y.trang_thai.lower())
		# Lần gửi mới nhất bị từ chối thì gửi lại được, nhưng không bật thẻ hỏi lần nữa.
		(lai.add if y.trang_thai == yc.TU_CHOI else lai.discard)(y.lich_ca)
	ds = [{"ma": r.name, "ten_ngay": cc.ten_ngay(r.ngay, cc._hom_nay()), "ten_ca": r.ten_ca or "", "het": r.gio_ra, "ra": cc.gio_dang_dung(r)[1], "phut": lam_tron(p),
		"con": lam_tron(con_xin(*_da_dung(hs.nhan_vien, r.ngay))), "khong": 1 if r.name in lai else int(r.get("khong_tc") or 0)}
		for r, p in tre if (r.name not in da or r.name in lai) and not _ky_khoa(r.ngay)]
	return {"ds": ds, "gui": da}


def _ca_cua_toi(ma):
	hs = cc.toi()
	if not hs:
		frappe.throw("Tài khoản chưa nối với hồ sơ nhân viên. Báo Kế toán.")
	cd = cc._cd()
	if not cd.get("tang_ca"):
		frappe.throw("Gửi tăng ca đang tắt trong Cài đặt nhân sự.")
	_khoa_nguoi(hs.nhan_vien)
	r = cc.dong_lich({"name": ma or ""})
	if not r or r[0].nhan_vien != hs.nhan_vien or r[0].trang_thai != cc.DA_GUI:
		frappe.throw("Không thấy ca của bạn.", frappe.PermissionError)
	return hs, cd, r[0]


@frappe.whitelist(methods=["POST"])
def gui(lich_ca=None, so_phut=None, ly_do=None):
	"""Nhân viên gửi tăng ca của một ca đã chấm ra trễ. Khoá người rồi mới cộng giờ tháng, giờ năm."""
	return _gui(*_ca_cua_toi(lich_ca), so_phut, ly_do)


def _gui(hs, cd, r, so_phut, ly_do):
	"""Một đường ghi cho nút Gửi tăng ca và cho câu "tôi làm thêm" lúc Ra ca. Người đã được khoá."""
	from vagabond import yeu_cau_ns as yc
	if _ky_khoa(r.ngay):
		frappe.throw("Kỳ công của tháng này đã khoá. Hỏi Kế toán.")
	if frappe.db.sql("select name from `tab" + yc.DT + "` where lich_ca=%s and loai=%s and trang_thai not in %s for update", (r.name, LOAI, (yc.DA_HUY, yc.TU_CHOI))):
		frappe.throw("Ca này đã gửi tăng ca rồi.")
	thang, nam = _da_dung(hs.nhan_vien, r.ngay, khoa=True)
	loi = loi_gui(so_phut, phut_o_lai(r, cd), thang, nam, ly_do)
	if loi:
		frappe.throw(loi)
	from vagabond import may_duyet_ns as md
	da_ngay = sum(int(x.so_phut or 0) for x in _ds_dung(hs.nhan_vien, r.ngay, khoa=True) if cc.ngay(x.ngay) == cc.ngay(r.ngay))
	viec, p, cau = md.xet_tang_ca(r, int(so_phut), da_ngay, thang, cd)
	cap = cap_duyet(thang, p)
	doc = yc._tao(md.ghi({"loai": LOAI, "nhan_vien": hs.nhan_vien, "ho_ten": hs.ho_ten, "bo_phan": r.bo_phan or hs.bo_phan, "diem": r.diem or "", "lich_ca": r.name, "ngay": r.ngay,
		"so_phut": p, "he_so": _he_so(hs.nhan_vien, r.ngay, cd), "gio_ra": cc.gio_dang_dung(r)[1], "ly_do": str(ly_do).strip()[:500], "nguoi_gui": frappe.session.user,
		"cap_can": cap, "trang_thai": yc.CHO_CAP_2 if cap == 2 else yc.CHO_DUYET}, viec, cau))
	yc._nk(doc, "Gửi yêu cầu", "Xin %s" % chu_phut(so_phut) if p != int(so_phut) else "")
	md.nhat_ky(doc, viec, cau)
	doc.save(ignore_permissions=True)
	nd = "Kế toán" if cap == 2 else "người phụ trách"
	return {"ma": doc.name, "nguoi_duyet": nd, "viec": viec, "phut": p, "cau": cau if viec == md.TRA else
		"Đã duyệt tăng ca %s." % chu_phut(p) if viec == md.DUYET else "Đã gửi tăng ca %s, chờ %s duyệt." % (chu_phut(p), nd)}


@frappe.whitelist(methods=["POST"])
def khong(lich_ca=None):
	"""Không làm thêm: thôi hỏi ca này. Đổi ý thì vẫn gửi được ở mục Gần đây."""
	_hs, _cd, r = _ca_cua_toi(lich_ca)
	frappe.db.set_value(cc.DT_LICH, r.name, "khong_tc", 1, update_modified=False)
	return {"ok": 1}


def khi_duyet(doc, moi):
	"""Gọi trong yeu_cau_ns.xu_ly lúc bấm Duyệt: tính lại mức SAU khi khoá người. Người phụ trách duyệt mà tháng đã quá
	20 giờ thì chuyển Kế toán; Kế toán tự bấm thì duyệt luôn, không phải bấm hai lần. Trả trạng thái mới."""
	from vagabond import yeu_cau_ns as yc
	cd = cc._cd()
	_khoa_nguoi(doc.nhan_vien)
	if _ky_khoa(doc.ngay):
		frappe.throw("Kỳ công của tháng này đã khoá. Kế toán mở kỳ rồi mới duyệt được.")
	r = cc.dong_lich({"name": doc.lich_ca or ""})
	o_lai = lam_tron(phut_o_lai(r[0], cd)) if r and r[0].trang_thai == cc.DA_GUI else 0
	if o_lai < int(doc.so_phut or 0):
		frappe.throw("Giờ chấm ra của ca đã đổi, nay chỉ ở lại %s. Từ chối để nhân viên gửi lại." % chu_phut(o_lai))
	from vagabond import may_duyet_ns
	tran, quy = may_duyet_ns.tran_tang_ca(r[0], cd)
	if tran is not None and lam_tron(tran) < int(doc.so_phut or 0):
		frappe.throw("Cả ngày làm thật %s nên ca này tăng ca được %s. Từ chối, hoặc sửa giờ chấm trước nếu giờ sai." % (chu_phut(quy["lam"]), chu_phut(lam_tron(tran))))
	thang, nam = _da_dung(doc.nhan_vien, doc.ngay, bo=doc.name, cho=False, khoa=True)
	cap = cap_duyet(thang, doc.so_phut)
	if not cap or nam + int(doc.so_phut) > NAM_GIO * 60:
		frappe.throw("Duyệt thêm là quá mức %s. Từ chối yêu cầu này." % ("%d giờ một tháng" % THANG_GIO if not cap else "%d giờ một năm" % NAM_GIO))
	doc.he_so = _he_so(doc.nhan_vien, doc.ngay, cd)
	if doc.trang_thai == yc.CHO_DUYET and cap == 2 and not set(cc._vai()) & yc.VAI_KE_TOAN:
		doc.cap_can = 2
		return yc.CHO_CAP_2
	return moi


def tom_tat(r):
	return "Làm thêm %s, hệ số %s, chấm ra %s" % (chu_phut(r.so_phut), ("%g" % float(r.he_so or HE_SO[0])).replace(".", ","), r.gio_ra or "")


def thong_tin_duyet(r):
	"""(dòng phụ, cảnh báo) trên thẻ duyệt."""
	thang, _nam = _da_dung(r.nhan_vien, r.ngay, bo=r.name, cho=False)
	cap = cap_duyet(thang, r.so_phut)
	dai = "" if int(r.so_phut or 0) <= CA_DAI_PHUT else "Làm thêm quá 4 giờ trong một ngày, nên xếp thêm người."
	return "tháng này đã duyệt %s" % chu_phut(thang), (dai if cap == 1 else "Duyệt thêm là quá %d giờ trong tháng%s." % (
		PHU_TRACH_GIO if cap else THANG_GIO, ", cần Kế toán duyệt" if cap else ", không duyệt được"))
