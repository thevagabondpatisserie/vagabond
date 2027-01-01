"""v1022 Màn Chấm công hỏi một câu khi lượt bấm khó đoán, để không ai mất công vì bấm lệch.

Anh Việt 24/12/2026: đừng để nhân viên phải ra ca rồi vào lại mới tính làm thêm; thiết kế chấm công nhân văn, dễ thao tác.
Chọn cả 4 màn: đang làm thêm thì nút vẫn là Ra ca; lúc về hỏi làm thêm hay chỉ về trễ; bấm Ra ca khi chưa hết ca thì hỏi
nghỉ, về sớm hay bấm nhầm. Luật chọn ca vẫn một nguồn: cham_cong.chon_ca_cham.

v1057 (anh Việt 25/12/2026: "Chọn lại giờ về là không cho nhé"): bỏ hẳn việc nhân viên tự chọn giờ đến, giờ về. Giờ công chỉ
lấy từ lượt bấm; ca thiếu một đầu thì màn báo, không hỏi giờ.
"""

import datetime

import frappe

from vagabond import cham_cong as cc

# Câu trả lời màn gửi kèm lượt bấm (tham số y của cham_cong.cham).
Y = ("lam_them", "ve_tre", "nghi", "ve_som", "quen_vao")
LY_DO_TC = "Ở lại làm thêm, chọn lúc Ra ca"


# ------------------------------------------------------------- thuần

def nghi_duoc(r, bay_gio):
	"""THUẦN: đang làm ca có lịch, chưa hết ca, chưa nghỉ thì bấm Nghỉ giữa ca được."""
	_bd, kt = cc.khung_ca(r.get("ngay"), r.get("gio_vao"), r.get("gio_ra"))
	return bool(kt and r.get("vao_luc") and not r.get("ra_luc") and not r.get("nghi_tu") and not int(r.get("phat_sinh") or 0) and cc.luc(bay_gio) < kt)


NGHI_SAT_GIO = 60      # phút


def nghi_la_ve(r, bay_gio):
	"""THUẦN v1332: bấm Nghỉ giữa ca khi còn dưới một tiếng là hết ca thì coi như về: việc phải làm trước Ra ca vẫn giữ.
	Ca không có Ra ca được tính công tới lúc bắt đầu nghỉ, nên bấm Nghỉ sát giờ rồi về là khỏi đếm mà vẫn đủ công."""
	_bd, kt = cc.khung_ca(r.get("ngay"), r.get("gio_vao"), r.get("gio_ra"))
	return bool(kt and kt - cc.luc(bay_gio) < datetime.timedelta(minutes=NGHI_SAT_GIO))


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


# ------------------------------------------------------------- đọc, ghi

def danh_tc(dong):
	"""Đánh dấu dòng lịch đã gửi tăng ca (co_tc: không mở lại ca) và đang chờ duyệt giờ khai bù (cho_bu: thôi mời Ra ca)."""
	from vagabond import yeu_cau_ns as yc
	co = frappe.get_all(yc.DT, filters={"lich_ca": ["in", [r.name for r in dong] or [""]], "loai": ["in", ["tang_ca", "bo_sung"]],
		"trang_thai": ["not in", [yc.DA_HUY, yc.TU_CHOI]]}, fields=["lich_ca", "loai", "gio_ra"], limit_page_length=0)
	for r in dong:
		r["co_tc"] = 1 if [x for x in co if x.lich_ca == r.name and x.loai == "tang_ca"] else 0
		r["cho_bu"] = 1 if [x for x in co if x.lich_ca == r.name and x.loai == "bo_sung" and x.gio_ra] else 0


def the_thieu(hs, tinh, cd, bay_gio):
	"""Thẻ báo ở đầu màn Chấm công: ca gần nhất trong 7 ngày còn thiếu một đầu và chưa gửi yêu cầu nào. Chỉ báo, không cho chọn giờ."""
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
		return {"ma": r.name, "dau": d, "ten_ngay": cc.ten_ngay(r.ngay, cc.ngay(bay_gio)), "ten_ca": r.ten_ca or "Ca phát sinh", "co": cc.gio_phut(vao or ra)}
	return None


@frappe.whitelist(methods=["POST"])
def bu_gio(ma=None, dau=None, gio=None):
	"""Đã tắt ở v1057. Giữ cửa để điện thoại còn mở bản app cũ nhận câu rõ ràng, không ghi gì."""
	frappe.throw("Không chọn lại giờ đến, giờ về nữa. Giờ công chỉ lấy từ lúc bấm Vào ca, Ra ca. Tải lại app để dùng bản mới.")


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
