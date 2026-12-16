"""v823 ca TÍCH HỢP: Ca phát sinh chuẩn 8 tiếng ghi nhận ngay, nhật ký sửa giờ, bản vá ghi nhận đơn
Ca phát sinh đang chờ.

Tầng khung chốt phép tính (tinh_ca), nhật ký thuần và màn. Tầng này hỏi điều bản giả không trả lời:
ô Long Text nhat_ky_sua mới có thật trên Vagabond Lich Ca và ghi, đọc lại qua get_doc; Sửa giờ hai lần
cho hai dòng nhật ký; chấm thật khi chưa có lịch cho dòng Đã gửi, không đơn chờ duyệt, Bảng công cho 1 công;
bản vá v823 gọi thật execute() chỉ đổi đơn của ca và bỏ qua tháng đã khoá kỳ.

Luật bench #592: người giả, mã ngẫu nhiên, điểm lưu của nen.py; Cài đặt chấm công là khối giả qua patch;
Bảng công, bản vá chỉ đọc bản ghi của ca (chi_ma, lọc get_all), và có phép kiểm dòng ngoài phạm vi giữ nguyên.
"""

import datetime
import json
import uuid
from unittest.mock import patch

import frappe

from vagabond import cham_cong as cc
from vagabond import ho_so_nhan_su as hs_m
from vagabond import yeu_cau_ns as yc
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_cham_cong_703 import _cd_ca, _chuyen


def _ho(hs):
	return frappe._dict(frappe.db.get_value(hs_m.DT, hs, ["name", "nhan_vien", "ho_ten", "bo_phan", "loai_nv"], as_dict=True))


@ca("v823 thật: chấm khi chưa có lịch thành Ca phát sinh Đã gửi, không đơn chờ duyệt; ra sau 8 giờ 27 phút: ngày ghi 8,45 giờ, không về sớm; v869 bảng công tháng cộng giờ so chuẩn (số ngày - 4) x 8, công 1,056, còn thiếu đúng phần còn lại")
def _phat_sinh():
	tag = uuid.uuid4().hex[:6]
	hs, nv, bp, _t, _d = _chuyen(tag)
	ip = "203.0.113.%d" % (int(tag[:2], 16) % 200 + 1)
	cd = _cd_ca(ip)
	ho = _ho(hs[0])
	dy = {"anh": 0, "vi_tri": 1, "thiet_bi": 1, "phien_ban": cc.PHIEN_BAN_DONG_Y}
	mai = str(frappe.utils.getdate(frappe.utils.nowdate()) + datetime.timedelta(days=1))
	tb = "a" * 8 + tag + "c" * 10
	with patch.object(cc, "_cd", lambda: cd), patch.object(cc, "_ip", lambda: ip), patch.object(cc, "toi", lambda: ho), \
			patch.object(cc, "quan_ly_cua", lambda *a, **k: (True, set(), set())):
		r = cc._cham(ho, dy, cd, tb, None, None, None, "Máy thử", bay_gio="%s 08:38:00" % mai)
		ps = r["lich_ca"]
		nen._DA_TAO.append((cc.DT_LICH, ps))
		la("vào Ca phát sinh, Đã gửi", (r["loai"], frappe.db.get_value(cc.DT_LICH, ps, "trang_thai")), ("Vào ca", cc.DA_GUI))
		la("không có đơn chờ duyệt", frappe.db.count(yc.DT, {"lich_ca": ps}), 0)
		r = cc._cham(ho, dy, cd, tb, None, None, None, "Máy thử", bay_gio="%s 17:05:00" % mai)
		la("ra đúng dòng", (r["loai"], r["lich_ca"]), ("Ra ca", ps))
		kq = cc.lam_bang_cong("hom_nay", ngay_xem=mai, chi_ma=[ps], bay_gio="%s 23:00:00" % mai)
		d = kq["dong"][0]
		la("8,45 giờ, công tạm 1,056, Ca phát sinh", (d["gio_cong"], d["cong"], d["chu"], d["phat_sinh"]), (8.45, 1.056, "Ca phát sinh", 1))
		la("chip Ca phát sinh đếm theo cờ", kq["dem"]["phat_sinh"], 1)
		la("không về sớm", kq["dem"].get("ve_som", 0), 0)
		kt = cc.lam_bang_cong("thang", thang=mai[:7], chi_ma=[ps], bay_gio="%s 23:00:00" % mai)
		chuan = cc.chuan_thang_ps(mai[:7], cd)
		la("chuẩn tháng đúng (số ngày - 4) x 8", chuan["gio_thang"], (chuan["so_ngay"] - 4) * 8)
		t = kt["nguoi"][0]["tong"]
		la("tháng: 8,45 giờ phát sinh, cần cả chuẩn, thiếu phần còn lại, 1,056 công",
			(t["gio_ps"], t["can_ps_gio"], t["thieu_ps_gio"], t["cong"]),
			(8.45, float(chuan["gio_thang"]), round(chuan["gio_thang"] - 8.45, 2), 1.056))
		x = cc.ps_thang_cua(ho.nhan_vien, mai, cd, frappe.utils.get_datetime("%s 23:00:00" % mai))
		la("màn Chấm công đọc cùng số", (x["gio"], x["can"], x["thieu"]), (8.45, float(chuan["gio_thang"]), round(chuan["gio_thang"] - 8.45, 2)))


@ca("v823 thật: Sửa giờ hai lần cho hai dòng nhật ký (giờ cũ thành giờ mới, người sửa, lý do), không đè; giờ máy chấm giữ nguyên; Chi tiết ca đọc lại nhật ký mới nhất trước; số lần lưu cũ bị chặn")
def _nhat_ky():
	tag = uuid.uuid4().hex[:6]
	hs, nv, bp, _t, _d = _chuyen(tag)
	cd = _cd_ca("203.0.113.251")
	hn = frappe.utils.getdate(frappe.utils.nowdate())
	doc = frappe.get_doc({"doctype": cc.DT_LICH, "ngay": hn, "nhan_vien": nv[0], "ho_ten": "Kiểm Thử %s" % tag, "bo_phan": bp, "diem": "d-kt",
		"ten_ca": "Ca phát sinh", "gio_vao": "08:38", "gio_ra": "23:59", "he_so": 1, "can_ra": 1, "phat_sinh": 1, "trang_thai": cc.DA_GUI,
		"vao_luc": "%s 08:38:00" % hn, "ra_luc": "%s 17:05:00" % hn, "ban_luu": 0})
	doc.flags.vgb_cc = True
	doc.insert(ignore_permissions=True)
	nen._DA_TAO.append((cc.DT_LICH, doc.name))
	with patch.object(cc, "_cd", lambda: cd), patch.object(cc, "quan_ly_cua", lambda *a, **k: (True, set(), set())), \
			patch.object(cc, "_kiem_quan_ly", lambda *a, **k: None):
		k1 = cc.sua_gio(doc.name, "08:38", "16:30", "Quên chấm: về 16:30", ban_luu=0)
		cc.sua_gio(doc.name, "08:30", "16:30", "Máy chấm lỗi", ban_luu=k1["ban_luu"])
		try:
			cc.sua_gio(doc.name, "08:00", "16:30", "Khác: thử", ban_luu=k1["ban_luu"])
			dung("số lần lưu cũ phải bị chặn", False)
		except frappe.ValidationError:
			frappe.clear_messages()
		l = frappe.get_doc(cc.DT_LICH, doc.name)
		ds = cc.doc_nhat_ky(l.nhat_ky_sua)
		la("hai dòng nhật ký", [(x["vao_cu"], x["ra_cu"], x["vao_moi"], x["ra_moi"], x["ly_do"]) for x in ds],
			[("08:38", "17:05", "08:38", "16:30", "Quên chấm: về 16:30"), ("08:38", "16:30", "08:30", "16:30", "Máy chấm lỗi")])
		la("người sửa ghi trên từng dòng", {x["nguoi"] for x in ds}, {frappe.session.user})
		la("giờ máy chấm giữ nguyên", (str(l.vao_luc)[11:16], str(l.ra_luc)[11:16]), ("08:38", "17:05"))
		ct = cc.chi_tiet_ca(doc.name)
		la("Chi tiết ca: mới nhất trước, giờ đang dùng, sửa được", ([x["ly_do"] for x in ct["nhat_ky"]], ct["vao_dung"], ct["ra_dung"], ct["sua_duoc"]),
			(["Máy chấm lỗi", "Quên chấm: về 16:30"], "08:30", "16:30", 1))
		la("công tính theo giờ sửa: 8 giờ", (ct["gio_cong"], ct["cong"]), (8.0, 1.0))


@ca("v869 thật (Codex #820): Chi tiết ca của quản lý chỉ cộng giờ Ca phát sinh trong phạm vi người xem như Bảng chấm công; màn Chấm công của chính nhân viên (không phạm vi) cộng đủ tháng")
def _ps_thang_pham_vi():
	tag = uuid.uuid4().hex[:6]
	_hs, nv, bp, _t, _d = _chuyen(tag)
	cd = _cd_ca("203.0.113.252")
	hn = frappe.utils.getdate(frappe.utils.nowdate())
	ma = []
	for diem, vao, ra in (("d-kt-%s" % tag, "08:00", "16:00"), ("d-kh-%s" % tag, "08:00", "12:00")):
		doc = frappe.get_doc({"doctype": cc.DT_LICH, "ngay": hn, "nhan_vien": nv[0], "ho_ten": "Kiểm Thử %s" % tag, "bo_phan": bp, "diem": diem,
			"ten_ca": "Ca phát sinh", "gio_vao": vao, "gio_ra": "23:59", "he_so": 1, "can_ra": 1, "phat_sinh": 1, "trang_thai": cc.DA_GUI,
			"vao_luc": "%s %s:00" % (hn, vao), "ra_luc": "%s %s:00" % (hn, ra), "ban_luu": 0})
		doc.flags.vgb_cc = True
		doc.insert(ignore_permissions=True)
		nen._DA_TAO.append((cc.DT_LICH, doc.name))
		ma.append(doc.name)
	bg = frappe.utils.get_datetime("%s 23:30:00" % hn)
	x = cc.ps_thang_cua(nv[0], hn, cd, bg, (False, set(), {"d-kt-%s" % tag}))
	la("quản lý điểm thứ nhất: chỉ 8 giờ của điểm mình", x["gio"], 8.0)
	x = cc.ps_thang_cua(nv[0], hn, cd, bg)
	la("chính nhân viên: đủ 12 giờ cả tháng", x["gio"], 12.0)
	la("quản lý không phạm vi nào: không có số tháng", cc.ps_thang_cua(nv[0], hn, cd, bg, (False, set(), set())), None)
	with patch.object(cc, "_cd", lambda: cd), patch.object(cc, "quan_ly_cua", lambda *a, **k: (False, set(), {"d-kt-%s" % tag})), \
			patch.object(cc, "_kiem_quan_ly", lambda *a, **k: None):
		ct = cc.chi_tiet_ca(ma[0])
		la("Chi tiết ca đi qua phạm vi người xem", ct["ps_thang"]["gio"], 8.0)


@ca("v823 thật: bản vá execute() ghi nhận đơn Ca phát sinh đang chờ của ca (dòng lịch thành Đã gửi, đơn Đã duyệt, nhật ký đơn), bỏ qua tháng đã khoá kỳ, chạy lại không đổi; đơn ngoài phạm vi giữ nguyên")
def _ban_va():
	from vagabond.patches import v823_tu_duyet_phat_sinh as vp
	tag = uuid.uuid4().hex[:6]
	hs, nv, bp, _t, _d = _chuyen(tag)
	ho = _ho(hs[0])
	hn = frappe.utils.getdate(frappe.utils.nowdate())
	# Codex #786 (loại 15): kỳ công khoá của ca là bản ghi riêng ca TẠO MỚI ở một tháng giả chưa có kỳ;
	# không bao giờ sửa kỳ có sẵn. Ảnh chụp mọi kỳ có sẵn trước ca để chứng minh giữ nguyên.
	ky_co_san = sorted((x.name, x.thang, x.khoa, x.ban) for x in frappe.get_all(cc.DT_KY, fields=["name", "thang", "khoa", "ban"]))
	da_co = {x[1] for x in ky_co_san}
	bat_dau = int(tag[:4], 16) % 108
	thang_khoa = next((t for t in ("20%02d-%02d" % (1 + (bat_dau + i) // 12 % 9, 1 + (bat_dau + i) % 12) for i in range(108)) if t not in da_co), None)
	dung("có tháng giả 2001-2009 chưa có kỳ công cho ca", thang_khoa is not None)
	if thang_khoa is None:
		return

	def dong(ngay):
		d = frappe.get_doc({"doctype": cc.DT_LICH, "ngay": ngay, "nhan_vien": nv[0], "ho_ten": ho.ho_ten, "bo_phan": bp, "diem": "d-kt",
			"ten_ca": "Ca phát sinh", "gio_vao": "09:00", "gio_ra": "23:59", "he_so": 1, "can_ra": 1, "phat_sinh": 1, "trang_thai": cc.CHO_DUYET, "ban_luu": 0})
		d.flags.vgb_cc = True
		d.insert(ignore_permissions=True)
		nen._DA_TAO.append((cc.DT_LICH, d.name))
		yc.tao_phat_sinh(d, ho)
		y = frappe.db.get_value(yc.DT, {"lich_ca": d.name, "loai": "phat_sinh"}, "name")
		nen._DA_TAO.append((yc.DT, y))
		return d.name, y

	l1, y1 = dong(hn)
	l2, y2 = dong(datetime.date(int(thang_khoa[:4]), int(thang_khoa[5:]), 10))
	l3, y3 = dong(hn)  # ngoài phạm vi: bản vá không được thấy
	# Khoá kỳ SAU khi dựng dòng, như ngoài đời: đơn chờ có trước, Kế toán khoá kỳ sau.
	ky_ca = frappe.get_doc({"doctype": cc.DT_KY, "thang": thang_khoa, "khoa": 1, "ban": 1})
	ky_ca.flags.vgb_cc_ky = True  # cửa ghi của app (doctype chặn Desk)
	ky_ca.insert(ignore_permissions=True)
	nen._DA_TAO.append((cc.DT_KY, ky_ca.name))
	goc = frappe.get_all

	def chi_ca(dt, *a, **k):
		if dt == yc.DT:
			k = dict(k, filters=dict(k.get("filters") or {}, name=["in", [y1, y2]]))
		return goc(dt, *a, **k)

	with patch.object(frappe, "get_all", side_effect=chi_ca):
		la("lần đầu ghi nhận một đơn (tháng khoá bỏ qua)", vp.execute(), 1)
		la("chạy lại không đổi", vp.execute(), 0)
	la("dòng lịch tháng mở thành Đã gửi, đơn Đã duyệt", (frappe.db.get_value(cc.DT_LICH, l1, "trang_thai"), frappe.db.get_value(yc.DT, y1, "trang_thai")),
		(cc.DA_GUI, yc.DA_DUYET))
	nk = json.loads(frappe.db.get_value(yc.DT, y1, "nhat_ky") or "[]")
	dung("nhật ký đơn ghi máy tự ghi nhận", "không cần duyệt" in nk[-1]["ghi"])
	la("tháng đã khoá kỳ giữ nguyên", (frappe.db.get_value(cc.DT_LICH, l2, "trang_thai"), frappe.db.get_value(yc.DT, y2, "trang_thai")),
		(cc.CHO_DUYET, yc.CHO_DUYET))
	la("đơn ngoài phạm vi giữ nguyên", (frappe.db.get_value(cc.DT_LICH, l3, "trang_thai"), frappe.db.get_value(yc.DT, y3, "trang_thai")),
		(cc.CHO_DUYET, yc.CHO_DUYET))
	la("kỳ công có sẵn giữ nguyên", sorted((x.name, x.thang, x.khoa, x.ban) for x in frappe.get_all(cc.DT_KY, fields=["name", "thang", "khoa", "ban"]) if x.name != ky_ca.name), ky_co_san)
