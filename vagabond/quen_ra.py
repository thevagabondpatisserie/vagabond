"""Quên bấm Ra ca: không ai bù giờ, người quên tự chọn trừ ngày phép hay nghỉ không lương.

Anh Việt chốt 30/12/2026:
- "Không tha, máy trả lại hết": ca quên Ra ca không có công, đơn bổ sung công xin giờ ra không gửi được, không ai phải duyệt;
- "Quên check out thì hiện nút hỏi "Trừ ngày phép hay nghỉ không lương?" cho những người quên check out".
Chọn xong là một đơn nghỉ ĐÃ DUYỆT gắn đúng ca đó, đi chung đường tính phép, bảng công và tệp tính lương với đơn nghỉ thường.
Chưa chọn thì ca vẫn 0 công và màn Chấm công còn hỏi. Chỉ áp cho ca từ TU_NGAY; ca cũ, đơn cũ giữ nguyên. Tắt được bằng
công tắc hoi_quen_ra ở Cài đặt chấm công.
"""

import datetime

import frappe

from vagabond import cham_cong as cc

TU_NGAY = datetime.date(2026, 12, 31)
HOI_NGAY = 7                       # hỏi các ca trong 7 ngày gần nhất, bằng khoảng màn Chấm công đang đọc
PHEP, KHONG_LUONG = "phep_nam", "khong_luong"
CHON = {"phep": PHEP, "khong_luong": KHONG_LUONG}
KHONG_LAM = ("quen_ra", "quen_vao", "nghi_khong_phep", "huy")     # ca kia đã ngã ngũ là không có công
CAU_TRA = "Quên bấm Ra ca thì không bổ sung giờ ra được. Mở màn Chấm công, chọn Trừ ngày phép hoặc Nghỉ không lương cho ca đó."
CAU_GIU = "Ca này đã tính công tới lần Ra ca bạn đã bấm. Phần giờ quên bấm Ra ca không bổ sung được."
CAU_DANG_MO = "Ca này chưa bấm Ra ca. Bấm Ra ca lúc về, không khai giờ ra trước được."


# ------------------------------------------------------------- thuần

def ap_dung(cd, ngay):
	"""THUẦN: luật này có áp cho ca của ngày đó không."""
	return bool(cd.get("hoi_quen_ra")) and cc.ngay(ngay) >= TU_NGAY


def con_phep(phep):
	"""THUẦN: còn đủ một ngày để trừ. phep: một dòng của yeu_cau_ns.phep_cua hoặc None."""
	if not phep or phep.get("thu_viec"):
		return False
	return all(phep.get(k) is None or float(phep[k]) >= 1 for k in ("con_nam", "con_thang"))


def ca_phai_hoi(ma, tinh, cd):
	"""THUẦN: ca ma có hỏi trừ phép hay nghỉ không lương không. tinh: [(dòng lịch, kết quả tinh_ca)] đủ mọi ca của ngày đó.
	Một ngày chỉ trừ một lần, và ngày còn ca khác có công hay đang làm thì không trừ cả ngày: ca quên chỉ mất công của nó.
	Hỏi theo điều ngược lại: mọi ca kia đều đã ngã ngũ là không công. Ca đang làm mà vào trễ mang nhãn Đi muộn chứ không phải Đang làm."""
	r = next((x for x, _t in tinh if x["name"] == ma), None)
	if not r or not ap_dung(cd, r["ngay"]):
		return False
	ngay = [(x, t) for x, t in tinh if cc.ngay(x["ngay"]) == cc.ngay(r["ngay"])]
	return next(t["k"] for x, t in ngay if x["name"] == ma) == "quen_ra" and \
		all(t["k"] in KHONG_LAM for x, t in ngay if x["name"] != ma)


def loi_bo_sung(du, dong, cd, bay_gio):
	"""THUẦN: vì sao đơn bổ sung công xin giờ ra bị trả lại; rỗng là gửi được. dong: các ca đã gửi của ngày đó (hoặc đúng ca chọn).
	Kể cả khi không chọn ca: không thì khai cả giờ vào lẫn giờ ra là thành Ca phát sinh mới nằm cạnh ca quên."""
	if cc.phut(du.get("gio_ra")) is None:
		return ""
	for r in dong:
		vao, ra = cc.gio_dung(r, cd)
		if r.get("trang_thai") == cc.DA_GUI and ap_dung(cd, r["ngay"]) and vao and not ra and int(r.get("can_ra", 1) or 0):
			_bd, kt = cc.khung_ca(r.get("ngay"), r.get("gio_vao"), r.get("gio_ra"))
			if not (kt and cc.luc(bay_gio) > kt + datetime.timedelta(minutes=cc.ra_muon_nhat(r, cd))):
				return CAU_DANG_MO
			return CAU_GIU if cc.ra_du_phong(r) and cc.ra_du_phong(r) > vao else CAU_TRA
	return ""


# ------------------------------------------------------------- phần chạm Frappe

def _phep(hs, ngay):
	from vagabond import yeu_cau_ns as yc
	return next(iter(yc.phep_cua(hs, ngay, PHEP)), None)


def _loai(cd, ma):
	return next((x for x in cd.get("loai_nghi") or [] if x["ma"] == ma and x.get("hoat_dong")), None)


def _dong_ngay(nv, ngay):
	return cc.dong_lich({"nhan_vien": nv, "ngay": cc.ngay(ngay), "trang_thai": ["in", [cc.DA_GUI, cc.CHO_DUYET]]})


def _da_nghi(nv, ngay, khoa=False):
	"""Đơn nghỉ đã duyệt hay đang chờ trùm ngày này. khoa: đọc có khoá lúc ghi, thấy cả đơn lượt bấm trước vừa ghi; màn và việc nền không khoá."""
	from vagabond import yeu_cau_ns as yc
	r = frappe.db.sql("select name, ten_loai_nghi, trang_thai from `tab" + yc.DT + "` where nhan_vien=%s and loai='nghi' and trang_thai in %s and tu_ngay<=%s and den_ngay>=%s" + (" for update" if khoa else ""),
		(nv, (yc.DA_DUYET,) + tuple(yc.DANG_CHO), ngay, ngay), as_dict=True)
	return r[0] if r else None


def the_hoi(hs, tinh, cd, bay_gio):
	"""Thẻ hỏi ở đầu màn Chấm công: ca quên Ra ca gần nhất chưa chọn, hoặc None. tinh: các ca 7 ngày gần đây."""
	from vagabond import tang_ca
	for r, _t in reversed(tinh):
		if not ca_phai_hoi(r.name, tinh, cd) or tang_ca._ky_khoa(r.ngay) or _da_nghi(hs.nhan_vien, r.ngay):
			continue
		phep = _phep(hs, r.ngay) if _loai(cd, PHEP) else None
		co = con_phep(phep)
		if not co and not _loai(cd, KHONG_LUONG):
			return None
		from vagabond import yeu_cau_ns as yc
		return {"ma": r.name, "dau": "ra", "ten_ngay": cc.ten_ngay(r.ngay, cc.ngay(bay_gio)), "ten_ca": r.ten_ca or "Ca phát sinh",
			"co": cc.gio_phut(cc.gio_dung(r, cd)[0]), "chon": {"phep": 1 if co else 0, "khong_luong": 1 if _loai(cd, KHONG_LUONG) else 0,
				"chu_phep": "" if not phep else "Đang thử việc nên chưa có ngày phép để trừ." if phep.get("thu_viec") else
					"Bạn đang có %s ngày phép." % yc.so_chu(phep.get("con_nam")) if co and phep.get("con_nam") is not None else "" if co else "Tháng này không còn ngày phép để trừ."}}
	return None


@frappe.whitelist(methods=["POST"])
def chon(ma=None, cach=None):
	"""Người quên Ra ca chọn trừ ngày phép ("phep") hay nghỉ không lương ("khong_luong") cho ca của chính mình."""
	hs = cc.toi()
	if not hs:
		frappe.throw("Tài khoản chưa nối với hồ sơ nhân viên. Báo Kế toán.")
	if not frappe.flags.get("vagabond_kiem_that"):
		frappe.db.rollback()     # chưa ghi gì; bỏ ảnh chụp cũ để mọi phép đọc bên dưới thấy số mới nhất sau khi có khoá
	return _chon(hs, ma, cach)


def _chon(hs, ma, cach, bay_gio=None):
	from vagabond import tang_ca
	from vagabond import yeu_cau_ns as yc
	if cach not in CHON:
		frappe.throw("Chọn Trừ ngày phép hoặc Nghỉ không lương.")
	tang_ca._khoa_nguoi(hs.nhan_vien)
	frappe.db.sql("select name from `tab%s` where name=%%s for update" % cc.DT_LICH, (ma or "",))
	cd, bg = cc._cd(), cc.luc(bay_gio) or cc._bay_gio()
	r = cc.dong_lich({"name": ma or ""})
	if not r or r[0].nhan_vien != hs.nhan_vien:
		frappe.throw("Không thấy ca của bạn.", frappe.PermissionError)
	r = r[0]
	da = _da_nghi(hs.nhan_vien, r.ngay, khoa=True)
	if da:
		return {"da_co": 1, "cau": "Ngày này đã có đơn %s." % (da.ten_loai_nghi or "nghỉ").lower()}
	if tang_ca._ky_khoa(r.ngay):
		frappe.throw("Kỳ công của tháng này đã khoá. Hỏi Kế toán.")
	if not ca_phai_hoi(r.name, cc.tinh_nhieu(_dong_ngay(hs.nhan_vien, r.ngay), cd, bg), cd):
		frappe.throw("Ca này không còn phải chọn. Tải lại màn Chấm công.")
	ln = _loai(cd, CHON[cach])
	if not ln:
		frappe.throw("Loại nghỉ này đang tắt. Hỏi Kế toán.")
	if cach == "phep" and not con_phep(_phep(hs, r.ngay)):
		frappe.throw("Không còn ngày phép để trừ. Chọn Nghỉ không lương.")
	doc = yc._tao({"loai": "nghi", "nhan_vien": hs.nhan_vien, "ho_ten": hs.ho_ten, "bo_phan": r.bo_phan or hs.bo_phan, "diem": r.diem or "", "lich_ca": r.name,
		"ngay": r.ngay, "tu_ngay": r.ngay, "den_ngay": r.ngay, "loai_nghi": ln["ma"], "ten_loai_nghi": ln["ten"], "ly_do": "Quên bấm Ra ca",
		"nguoi_gui": frappe.session.user, "cap_can": 1, "trang_thai": yc.DA_DUYET})
	yc._nk(doc, "Chọn %s" % ln["ten"], "Quên bấm Ra ca nên ca không có công.")
	yc._nk(doc, "Duyệt", "Hệ thống tự ghi theo lựa chọn của nhân viên, không cần quản lý duyệt.", "Hệ thống")
	doc.save(ignore_permissions=True)
	return {"da_co": 0, "cau": "Đã trừ 1 ngày phép cho %s." % cc.ten_ngay(r.ngay, bg.date()) if cach == "phep" else "Đã ghi nghỉ không lương %s." % cc.ten_ngay(r.ngay, bg.date())}


def nhac(chi_ma=None, bay_gio=None):
	"""Việc nền 09:00 mỗi ngày: ai còn ca quên Ra ca chưa chọn thì báo điện thoại. chi_ma: ca bench truyền đúng dòng lịch của ca.
	Trả số người đã báo."""
	from vagabond import thong_bao
	from vagabond import ho_so_nhan_su as hs_m
	cd, bg = cc._cd(), cc.luc(bay_gio) or cc._bay_gio()
	if not cd.get("hoi_quen_ra"):
		return 0
	d0 = max(TU_NGAY, bg.date() - datetime.timedelta(days=HOI_NGAY))
	theo = {}
	for r in cc.dong_lich({"ngay": ["between", [d0, bg.date()]], "trang_thai": ["in", [cc.DA_GUI, cc.CHO_DUYET]]}, chi_ma):
		theo.setdefault(r.nhan_vien, []).append(r)
	da = 0
	for nv, ds in sorted(theo.items()):
		tinh = cc.tinh_nhieu(ds, cd, bg)
		if not any(ca_phai_hoi(r.name, tinh, cd) for r, _t in tinh):
			continue
		hs = frappe.db.get_value(hs_m.DT, {"nhan_vien": nv}, ["name", "nhan_vien", "loai_nv", "nguoi_dung"], as_dict=True, order_by="creation desc")
		the = the_hoi(hs, tinh, cd, bg) if hs and hs.nguoi_dung else None
		if not the:
			continue
		try:
			if (thong_bao.gui(hs.nguoi_dung, "Quên bấm Ra ca", "%s, %s chưa có công.\nBấm để chọn trừ ngày phép hoặc nghỉ không lương." % (the["ten_ngay"], the["ten_ca"]),
					"/cham-cong", "quenra", giu_phut=600) or {}).get("gui"):
				da += 1
		except Exception:
			frappe.log_error(frappe.get_traceback(), "quen_ra: nhac")
	return da
