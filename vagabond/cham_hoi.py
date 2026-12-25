"""v1022 Màn Chấm công hỏi một câu khi lượt bấm khó đoán, để không ai mất công vì bấm lệch.

Anh Việt 24/12/2026: đừng để nhân viên phải ra ca rồi vào lại mới tính làm thêm; thiết kế chấm công nhân văn, dễ thao tác.
Chọn cả 4 màn: đang làm thêm thì nút vẫn là Ra ca; lúc về hỏi làm thêm hay chỉ về trễ; bấm Ra ca khi chưa hết ca thì hỏi
nghỉ, về sớm hay bấm nhầm; quên bấm thì hỏi giờ, có sẵn giờ gợi ý. Luật chọn ca vẫn một nguồn: cham_cong.chon_ca_cham.

Giờ tự khai chỉ ghi ngay khi hệ thống có bằng chứng (giờ giao xong đơn cuối, lần Ra ca trước); còn lại là yêu cầu Bổ
sung công như cũ, quản lý duyệt.
"""

import datetime

import frappe

from vagabond import cham_cong as cc

# Câu trả lời màn gửi kèm lượt bấm (tham số y của cham_cong.cham).
Y = ("lam_them", "ve_tre", "nghi", "ve_som", "quen_vao")
BU_NGAY = 7
GIAO_TRONG_GIO = 16
LY_DO_TC = "Ở lại làm thêm, chọn lúc Ra ca"


# ------------------------------------------------------------- thuần

def nghi_duoc(r, bay_gio):
	"""THUẦN: đang làm ca có lịch, chưa hết ca, chưa nghỉ thì bấm Nghỉ giữa ca được."""
	_bd, kt = cc.khung_ca(r.get("ngay"), r.get("gio_vao"), r.get("gio_ra"))
	return bool(kt and r.get("vao_luc") and not r.get("ra_luc") and not r.get("nghi_tu") and not int(r.get("phat_sinh") or 0) and cc.luc(bay_gio) < kt)


def cau_hoi(nut, dong, bay_gio, cd):
	"""THUẦN: số liệu để màn tự biết lúc bấm có phải hỏi không. Màn cộng thêm số phút đã mở, vì điện thoại chỉ mở máy ảnh
	ngay trong lượt bấm, không chờ hỏi máy chủ được. con: số phút tới giờ hết ca (âm là đã quá). sau: số phút nữa thì
	lượt Vào ca có thể là lúc về. Không có gì để hỏi thì None."""
	bg, ca = cc.luc(bay_gio), nut.get("ca")
	if nut["viec"] == "ra":
		# v1057 (Codex #1034): hai ca nối tiếp thì hỏi theo ca sau, đúng ca mà lượt Ra ca này đóng và thông báo nhắc.
		sau = nut.get("ca2")
		if ca.get("nghi_tu") or ca.get("ra_luc"):
			return None
		ca = sau or ca
		if int(ca.get("phat_sinh") or 0):
			return None
		_bd, kt = cc.khung_ca(ca.get("ngay"), ca.get("gio_vao"), ca.get("gio_ra"))
		return {"noi": 1 if sau else 0, "k": "ra", "ma": ca.get("name"), "ten": ca.get("ten_ca") or "Ca", "het": ca.get("gio_ra"), "con": int((kt - bg).total_seconds() // 60), "tc": 1 if cd.get("tang_ca") else 0}
	if nut["viec"] == "vao" and not [r for r in dong if int(r.get("phat_sinh") or 0) and r.get("vao_luc") and not r.get("ra_luc")]:
		bd, kt = cc.khung_ca(ca.get("ngay"), ca.get("gio_vao"), ca.get("gio_ra"))
		return {"k": "vao", "ten": ca.get("ten_ca") or "Ca", "bd": ca.get("gio_vao"), "sau": int((bd + (kt - bd) / 2 - bg).total_seconds() // 60)}
	if nut["viec"] == "phat_sinh":
		r = cc.ca_quen_vao(dong, bg, cd)
		return {"k": "vao", "ten": r.get("ten_ca") or "Ca", "bd": r.get("gio_vao"), "sau": 0} if r else None
	return None


def thieu_dau(r, cd, bay_gio):
	"""THUẦN: ca thiếu đầu nào mà không bấm bù được nữa: "vao", "ra" hoặc rỗng. Tính cả giờ đã sửa."""
	if r.get("trang_thai") != cc.DA_GUI:
		return ""
	vao, ra = cc.gio_dung(r, cd)
	if ra and not vao:
		return "vao"
	_bd, kt = cc.khung_ca(r.get("ngay"), r.get("gio_vao"), r.get("gio_ra"))
	if vao and not ra and kt and int(r.get("can_ra", 1) or 0) and cc.luc(bay_gio) > kt + datetime.timedelta(minutes=cc.ra_muon_nhat(r, cd)):
		return "ra"
	return ""


def goi_y(r, dau, giao):
	"""THUẦN: các giờ gợi ý. ngay=1: hệ thống có bằng chứng nên ghi ngay; 0: gửi quản lý duyệt. giao: giờ giao xong đơn cuối."""
	if dau == "vao":
		return [{"gio": r.get("gio_vao"), "chu": "đúng giờ vào ca", "ngay": 0}]
	ra = []
	if giao:
		ra.append({"gio": cc.gio_phut(giao), "chu": "giao xong đơn cuối", "ngay": 1})
	truoc = cc.ra_du_phong(r)
	if truoc:
		ra.append({"gio": cc.gio_phut(truoc), "chu": "lần bấm trước", "ngay": 1})
	if not int(r.get("phat_sinh") or 0):
		ra.append({"gio": r.get("gio_ra"), "chu": "đúng giờ hết ca", "ngay": 0})
	thay, kq = set(), []
	for x in ra:
		if x["gio"] not in thay:
			thay.add(x["gio"])
			kq.append(x)
	return kq


def loi_bu(r, dau, moc, bay_gio, cd):
	"""THUẦN: vì sao giờ khai bù này không ghi được; rỗng là được. moc: giờ khai đã dựng thành ngày giờ."""
	vao, ra = cc.gio_dung(r, cd)
	bg = cc.luc(bay_gio)
	if moc is None:
		return "Giờ phải dạng 06:00."
	if moc > bg:
		return "Giờ này chưa tới. Chọn lại giờ đã qua."
	if dau == "ra":
		_bd, kt = cc.khung_ca(r.get("ngay"), r.get("gio_vao"), r.get("gio_ra"))
		if not vao or ra:
			return "Ca này đã có đủ giờ. Kéo xuống để tải lại màn."
		if thieu_dau(r, cd, bg) != "ra" and bg <= kt:
			return "Ca chưa hết giờ. Bấm Ra ca khi về."
		return "" if moc > vao else "Giờ về phải sau giờ vào ca %s." % cc.gio_phut(vao)
	if not ra or vao:
		return "Ca này đã có đủ giờ. Kéo xuống để tải lại màn."
	return "" if moc < ra else "Giờ đến phải trước giờ ra ca %s." % cc.gio_phut(ra)


def khop_ngay(ds, du):
	"""THUẦN: yêu cầu bổ sung công chỉ ghi ngày, không chọn ca: ngày đó có đúng một ca đang thiếu giờ này thì trả ca ấy.
	Trước đây luôn thành một Ca phát sinh mới nằm cạnh ca trống (15/12, 18/12, 19/12/2026). Giờ khai không khớp giờ đã
	chấm của ca thì đó là việc khác, không ghép (Codex 996)."""
	a, b = cc.phut(du.get("gio_vao")), cc.phut(du.get("gio_ra"))
	hop = []
	for r in ds:
		if r.get("trang_thai") != cc.DA_GUI:
			continue
		vao, ra = cc.luc(r.get("sua_vao")) or cc.luc(r.get("vao_luc")), cc.luc(r.get("sua_ra")) or cc.luc(r.get("ra_luc"))
		if vao and ra:
			continue
		x, z = cc.khung_ca(r.get("ngay"), du.get("gio_vao"), du.get("gio_ra")) if a is not None and b is not None else (None, None)
		if vao:
			khop = b is not None and (not x or _gan(x, vao))
		elif ra:
			khop = a is not None and (not x or _gan(z, ra))
		else:
			bd, kt = cc.khung_ca(r.get("ngay"), r.get("gio_vao"), r.get("gio_ra"))
			khop = bool(bd and x and x < kt and z > bd)
		if khop:
			hop.append(r)
	return hop[0] if len(hop) == 1 else None


def _gan(a, b):
	"""THUẦN: giờ khai cách giờ đã chấm không quá 60 phút."""
	return abs((a - b).total_seconds()) <= 3600


def het_bang_chung(r, dong):
	"""THUẦN: mốc cuối để giờ giao đơn còn là bằng chứng cho ca r: GIAO_TRONG_GIO giờ từ lúc vào, nhưng dừng ở lúc bắt đầu
	ca kế tiếp (giờ ca, hoặc giờ đã vào nếu sớm hơn). Đơn của ca khác không được tự duyệt cho ca này (Codex 996)."""
	vao = cc.luc(r.get("sua_vao")) or cc.luc(r.get("vao_luc"))
	den = vao + datetime.timedelta(hours=GIAO_TRONG_GIO)
	for x in dong:
		if x.get("name") == r.get("name") or x.get("trang_thai") not in (cc.DA_GUI, cc.CHO_DUYET):
			continue
		bd, _kt = cc.khung_ca(x.get("ngay"), x.get("gio_vao"), x.get("gio_ra"))
		dau = [t for t in (bd, cc.luc(x.get("sua_vao")) or cc.luc(x.get("vao_luc"))) if t and t > vao]
		den = min([den] + dau)
	return den


# ------------------------------------------------------------- đọc, ghi

def danh_tc(dong):
	"""Đánh dấu dòng lịch đã gửi tăng ca (co_tc: không mở lại ca) và đang chờ duyệt giờ khai bù (cho_bu: thôi mời Ra ca)."""
	from vagabond import yeu_cau_ns as yc
	co = frappe.get_all(yc.DT, filters={"lich_ca": ["in", [r.name for r in dong] or [""]], "loai": ["in", ["tang_ca", "bo_sung"]],
		"trang_thai": ["not in", [yc.DA_HUY, yc.TU_CHOI]]}, fields=["lich_ca", "loai", "gio_ra"], limit_page_length=0)
	for r in dong:
		r["co_tc"] = 1 if [x for x in co if x.lich_ca == r.name and x.loai == "tang_ca"] else 0
		r["cho_bu"] = 1 if [x for x in co if x.lich_ca == r.name and x.loai == "bo_sung" and x.gio_ra] else 0


def giao_cuoi(nguoi, r):
	"""Lúc giao xong đơn cuối của người này sau khi vào ca r (đơn tự bấm Giao xong trên app), hoặc None."""
	vao = cc.luc(r.get("sua_vao")) or cc.luc(r.get("vao_luc"))
	if not vao or not nguoi:
		return None
	dong = cc.dong_lich({"nhan_vien": r.nhan_vien, "ngay": ["between", [cc.ngay(r.ngay), cc.ngay(r.ngay) + datetime.timedelta(days=1)]]})
	x = frappe.db.sql("select max(giao_luc) from `tabVan Don` where shipper=%s and trang_thai='Đã giao' and giao_luc >= %s and giao_luc < %s",
		(nguoi, vao, het_bang_chung(r, dong)))
	return cc.luc(x[0][0]) if x and x[0][0] else None


def the_thieu(hs, tinh, cd, bay_gio):
	"""Thẻ hỏi giờ ở đầu màn Chấm công: ca gần nhất trong 7 ngày còn thiếu một đầu và chưa gửi yêu cầu nào."""
	from vagabond import tang_ca
	from vagabond import yeu_cau_ns as yc
	thieu = [(r, thieu_dau(r, cd, bay_gio)) for r, t in tinh if t["k"] not in ("huy", "nghi_phep")]
	thieu = [(r, d) for r, d in thieu if d]
	if not thieu:
		return None
	da = {x for x in frappe.get_all(yc.DT, filters={"lich_ca": ["in", [r.name for r, _d in thieu]], "loai": "bo_sung", "trang_thai": ["!=", yc.DA_HUY]},
		pluck="lich_ca", limit_page_length=0)}
	for r, d in reversed(thieu):
		if r.name in da or tang_ca._ky_khoa(r.ngay):
			continue
		vao, ra = cc.gio_dung(r, cd)
		return {"ma": r.name, "dau": d, "ten_ngay": cc.ten_ngay(r.ngay, cc.ngay(bay_gio)), "ten_ca": r.ten_ca or "Ca phát sinh", "co": cc.gio_phut(vao or ra),
			"goi_y": goi_y(r, d, giao_cuoi(frappe.session.user, r) if d == "ra" else None)}
	return None


@frappe.whitelist(methods=["POST"])
def bu_gio(ma=None, dau=None, gio=None):
	"""Nhân viên trả lời "về lúc mấy giờ", "đến lúc mấy giờ" cho ca của mình. Giờ có bằng chứng thì ghi ngay, còn lại
	thành yêu cầu Bổ sung công chờ duyệt. Khoá người rồi mới đọc ca."""
	from vagabond import tang_ca
	from vagabond import yeu_cau_ns as yc
	hs = yc._hs_toi()
	tang_ca._khoa_nguoi(hs.nhan_vien)
	r = cc.dong_lich({"name": ma or ""})
	if not r or r[0].nhan_vien != hs.nhan_vien or r[0].trang_thai != cc.DA_GUI:
		frappe.throw("Không thấy ca của bạn.", frappe.PermissionError)
	r, cd, bg = r[0], cc._cd(), cc._bay_gio()
	if dau not in ("vao", "ra"):
		frappe.throw("Chọn giờ đến hoặc giờ về.")
	if (bg.date() - cc.ngay(r.ngay)).days > BU_NGAY:
		frappe.throw("Ca này đã quá %d ngày. Bấm Bổ sung công để gửi quản lý." % BU_NGAY)
	if tang_ca._ky_khoa(r.ngay):
		frappe.throw("Kỳ công của tháng này đã khoá. Hỏi Kế toán.")
	bd, _kt = cc.khung_ca(r.ngay, r.gio_vao, r.gio_ra)
	moc = cc.gio_sua(bd, gio, dau == "ra")
	loi = loi_bu(r, dau, moc, bg, cd)
	if loi:
		frappe.throw(loi)
	gio = cc.gio_phut(moc)
	co = [x for x in goi_y(r, dau, giao_cuoi(frappe.session.user, r) if dau == "ra" else None) if x["ngay"] and x["gio"] == gio]
	du = {"lich_ca": r.name, "gio_" + dau: gio, "ly_do": "Quên bấm %s%s" % ("Vào ca" if dau == "vao" else "Ra ca", ", " + co[0]["chu"] if co else "")}
	if not co:
		yc._gui(hs, "bo_sung", du, bg)
		return {"ok": 1, "ghi": 0, "chu": "Đã gửi giờ %s %s, chờ quản lý duyệt." % ("đến" if dau == "vao" else "về", gio)}
	if frappe.db.exists(yc.DT, {"lich_ca": r.name, "loai": "bo_sung", "trang_thai": ["in", list(yc.DANG_CHO)]}):
		frappe.throw("Ca này đã có yêu cầu bổ sung công đang chờ.")
	doc = yc._tao({"loai": "bo_sung", "nhan_vien": hs.nhan_vien, "ho_ten": hs.ho_ten, "bo_phan": r.bo_phan or hs.bo_phan, "diem": r.diem or "", "lich_ca": r.name,
		"ngay": r.ngay, "gio_ra": gio, "ly_do": du["ly_do"], "nguoi_gui": frappe.session.user, "cap_can": 1, "trang_thai": yc.CHO_DUYET})
	yc._ap_bo_sung(doc)
	doc.trang_thai = yc.DA_DUYET
	yc._nk(doc, "Gửi yêu cầu")
	yc._nk(doc, "Duyệt", "Hệ thống tự duyệt: %s lúc %s." % (co[0]["chu"], gio), "Hệ thống")
	doc.flags.vgb_yc = True
	doc.save(ignore_permissions=True)
	return {"ok": 1, "ghi": 1, "chu": "Đã ghi giờ về %s." % gio}


def ca_thieu_ngay(nv, ngay, du, bay_gio):
	"""Mã ca cho yêu cầu bổ sung công chỉ ghi ngày, hoặc None (khop_ngay)."""
	if cc.ngay(ngay) > cc.ngay(bay_gio):
		return None
	r = khop_ngay(cc.dong_lich({"nhan_vien": nv, "ngay": cc.ngay(ngay), "trang_thai": cc.DA_GUI}), du)
	return r.name if r else None


def sau_ra(hs, cd, ma, y):
	"""Sau khi đã ghi Ra ca: "tôi làm thêm" thì gửi tăng ca luôn, "chỉ về trễ" thì thôi hỏi ca này. Gửi tăng ca hỏng không
	được làm mất lượt Ra ca. Trả câu nối vào biên nhận."""
	from vagabond import tang_ca as tc
	if y not in ("lam_them", "ve_tre") or not cd.get("tang_ca"):
		return ""
	r = cc.dong_lich({"name": ma})[0]
	phut = tc.phut_o_lai(r, cd)
	if phut < tc.TRE_TU:
		return ""
	if y == "ve_tre":
		frappe.db.set_value(cc.DT_LICH, r.name, "khong_tc", 1, update_modified=False)
		return ""
	frappe.db.savepoint("vgb_ra_tc")
	try:
		tc._khoa_nguoi(hs.nhan_vien)
		phut = min(tc.lam_tron(phut), tc.lam_tron(tc.con_xin(*tc._da_dung(hs.nhan_vien, r.ngay, khoa=True))))
		if phut < tc.BUOC_PHUT:
			return "Tháng này đã hết mức tăng ca nên giờ làm thêm chưa gửi được. Hỏi Kế toán."
		k = tc._gui(hs, cd, r, phut, LY_DO_TC)
		return "Đã gửi tăng ca %s, chờ %s duyệt." % (tc.chu_phut(phut), k["nguoi_duyet"])
	except frappe.ValidationError as e:
		frappe.db.rollback(save_point="vgb_ra_tc")
		frappe.clear_messages()
		return "Chưa gửi được tăng ca: %s" % e
