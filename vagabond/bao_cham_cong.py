# -*- coding: utf-8 -*-
"""v1079: thông báo trên điện thoại khi nhân viên Vào ca, Ra ca (anh Việt 26/12/2026: "Làm thông báo trên app khi có
người check in, check out ... cho giám đốc biết và cho quản lý của bộ phận biết", "Nhớ cho tên nhân viên, bộ phận, ca,
điểm chấm công").

- Giám đốc nhận mọi người. Quản lý nhận người của mình: người phụ trách bộ phận, người phụ trách điểm làm của ca, người
  được gán Bảng chấm công cho ĐÚNG bộ phận đó ở Quyền nhân sự. Ai nhận được thì mở được ca đó ở Bảng chấm công.
- Không báo cho chính người vừa bấm. Mỗi người tắt riêng được loại này ở Cài đặt, Thông báo trên điện thoại.
- Gửi ở hàng đợi nền SAU KHI lượt chấm đã lưu: gửi chậm hay hỏng không ảnh hưởng người đang bấm.
- Nghỉ giữa ca và vào lại sau nghỉ thì không báo. Vào lại sau khi đã báo Ra ca thì có báo, vì tin Ra ca trước không còn đúng.
"""

import re

import frappe
from frappe.utils import cint

KHOA_TAT = "vgb_bao_cham_cong_tat"
TEN_VUA = 20          # iPhone cắt tiêu đề sau chừng này chữ, vì cùng dòng có giờ nhận tin
GIU_PHUT = 12 * 60     # máy đang tắt mạng thì giữ tin tới chừng này phút


# ------------------------------------------------------------------ THUẦN

def nguoi_quan_ly(cd, bo_phan, diem, chuc="bang_cong"):
	"""THUẦN: tập tài khoản quản lý của một ca làm ở bộ phận và điểm này. chuc: nút ở Quyền nhân sự."""
	from vagabond.cham_cong import pham_vi_quyen

	ra = set(((cd.get("bo_phan") or {}).get(bo_phan) or {}).get("phu_trach") or [])
	ra |= {d.get("phu_trach") for d in cd.get("diem") or [] if diem and d.get("ma") == diem}
	for u in cd.get("quyen") or {}:
		pv = pham_vi_quyen(cd["quyen"], u, chuc)
		if isinstance(pv, set) and bo_phan in pv:
			ra.add(u)
	return {u for u in ra if u}


def chia_ca(cd, ca, chinh, loai, giam_doc):
	"""THUẦN: {tài khoản: các ca ghi trong tin của người đó}. Một lượt có thể chạm hai ca: Ra ca đóng cả hai ca nối tiếp, Vào
	ca đóng Ca phát sinh đang mở vì đến sớm. Hai ca có thể ở hai điểm, nên xét quản lý của TỪNG ca và mỗi người chỉ thấy ca
	trong phạm vi của mình. Vào ca thì ca vừa đóng chỉ báo cho người không quản lý ca vừa vào."""
	chung = list(ca) if loai == "Ra ca" else [chinh]
	ra = {u: chung for u in giam_doc}
	cua = {}
	for r in ca:
		for u in nguoi_quan_ly(cd, r.get("bo_phan"), r.get("diem")):
			cua.setdefault(u, []).append(r)
	for u, ds in cua.items():
		ra.setdefault(u, [r for r in ds if r in chung] or ds)
	return ra


def la_nguoi_quan_ly(cd, nguoi):
	"""THUẦN: tài khoản này có quản lý bộ phận hay điểm làm nào không (cùng luật nguoi_quan_ly)."""
	from vagabond.cham_cong import pham_vi_quyen

	if any(nguoi in (v.get("phu_trach") or []) for v in (cd.get("bo_phan") or {}).values()):
		return True
	if any(d.get("phu_trach") == nguoi for d in cd.get("diem") or []):
		return True
	return isinstance(pham_vi_quyen(cd.get("quyen"), nguoi, "bang_cong"), set)


def ten_gon(ho_ten):
	"""THUẦN v1088: tên vừa một dòng tiêu đề. Dài quá thì bỏ bớt họ ở đầu, giữ tên gọi ở cuối để không bị điện thoại cắt."""
	tu = str(ho_ten or "").split()
	while len(tu) > 1 and len(" ".join(tu)) > TEN_VUA:
		tu.pop(0)
	return " ".join(tu) or "Nhân viên"


def soan(luot, ca, ten_bp, ten_diem, tinh, con_sot="", thang=""):
	"""THUẦN: (tiêu đề, thân) của thông báo. Tiêu đề chỉ có tên nhân viên (anh Việt 27/12/2026: "Tên nhân viên phải đưa
	lên đầu", v1079 để giờ trước nên tên bị cắt). luot: loai, luc, ho_ten, cho_xac_nhan, ly_do_xac_nhan, bam (giờ bấm thật,
	khi tin nói về ca được đóng kèm). thang: số tiếng còn lại của tháng, đứng sau chữ Ca phát sinh (v1252). ca: các ca ghi trong tin, xếp theo giờ (hai ca nối tiếp thì hai dòng). tinh: kết quả tinh_ca của từng ca."""
	from vagabond.cham_cong import gio_dang_dung, gio_phut

	gio = gio_phut(luot.get("luc"))
	du = " ".join(str(luot.get("ho_ten") or "").split())
	tieu_de = ten_gon(du)
	cho = int(luot.get("cho_xac_nhan") or 0)

	def ten_ca(r):
		if int(r.get("phat_sinh") or 0):
			return "Ca phát sinh" + (", " + thang if thang else "")
		khung = "%s - %s" % (r.get("gio_vao"), r.get("gio_ra")) if r.get("gio_vao") and r.get("gio_ra") else ""
		# Tên ca trên site hay kèm sẵn giờ, ví dụ "Ca Sáng (7:00-15:30)": bỏ đi để giờ không hiện hai lần.
		ten = re.sub(r"\s*\(?\s*\d{1,2}[:h]\d{2}\s*-\s*\d{1,2}[:h]\d{2}\s*\)?", "", r.get("ten_ca") or "").strip() if khung else r.get("ten_ca")
		return " ".join(x for x in (ten or "Ca làm", "(%s)" % khung if khung else "") if x)

	dong = ["%s %s%s · %s" % (luot.get("loai"), gio, ", chờ duyệt" if cho else "", ten_bp or "Chưa có bộ phận"),
		con_sot[:150],  # v1163: việc trên hệ thống còn sót lúc Ra ca, đứng cao để không bị điện thoại cắt
		" · ".join(ten_ca(r) for r in ca),
		"Điểm chấm công: %s" % (ten_diem or "chưa rõ")]
	ghi = []
	if luot.get("loai") == "Ra ca" and ca:
		vao = gio_dang_dung(ca[0])[0]
		ghi.append("Vào %s, ra %s" % (vao, gio) if vao else "Không có giờ vào")
	muon = int(tinh[0].get("muon") or 0) if tinh else 0
	som = int(tinh[-1].get("som") or 0) if tinh else 0
	if muon and luot.get("loai") in ("Vào ca", "Ra ca"):
		ghi.append("Đi muộn %d phút" % muon)
	if som and luot.get("loai") == "Ra ca":
		ghi.append("Về sớm %d phút" % som)
	if ghi:
		dong.append(" · ".join(ghi))
	if luot.get("bam"):
		dong.append("Làm tiếp ca khác, bấm lúc %s" % luot["bam"])
	if cho:
		dong.append("Lý do chờ duyệt: %s" % (luot.get("ly_do_xac_nhan") or "cần người xem lại"))
	if tieu_de != (du or tieu_de):
		dong.append("Họ tên: %s" % du)
	return tieu_de[:120], "\n".join(x for x in dong if x)[:400]


def _luot_dong_kem(luot, r):
	"""THUẦN: lượt chấm nhìn từ ca được đóng kèm r. Giờ ra là giờ đã ghi cho ca đó; việc chờ duyệt thuộc ca kia."""
	from vagabond.cham_cong import gio_phut

	return dict(luot, loai="Ra ca", luc=r.get("ra_luc") or luot.get("luc"), cho_xac_nhan=0, bam=gio_phut(luot.get("luc")))


# ------------------------------------------------------------- phần chạm Frappe

def _giam_doc():
	from vagabond.bai_dang import VAI_GIAM_DOC
	from vagabond.giao_viec import _nguoi_theo_vai

	return set(_nguoi_theo_vai(VAI_GIAM_DOC))


def chuong_theo_nguoi(cd, dong, soan_nv, soan_ql, cua=None):
	"""v1183: tin của từng người khi không nhóm Zalo nào nhận (kenh_zalo.bao chuong_rieng). dong: các dòng có
	nhan_vien, bo_phan, diem. Nhân viên đọc phần của mình (soan_nv), quản lý xếp lịch của bộ phận hay điểm đọc
	phần mình quản lý (soan_ql). cua(dòng): các mã nhân viên của dòng. Dòng nào không có quản lý thì tới giám đốc."""
	cua = cua or (lambda r: [r.get("nhan_vien")])
	nv = {n for r in dong for n in cua(r) if n}
	tk = {e.name: e.user_id for e in frappe.get_all("Employee", filters={"name": ["in", sorted(nv) or [""]]},
		fields=["name", "user_id"], limit_page_length=0) if e.user_id} if soan_nv else {}
	minh, ql, gd = {}, {}, None
	for r in dong:
		for n in cua(r) if soan_nv else []:
			if tk.get(n):
				minh.setdefault(tk[n], []).append(r)
		ai = nguoi_quan_ly(cd, r.get("bo_phan"), r.get("diem"), "xep_lich")
		if not ai:
			gd = _giam_doc() if gd is None else gd
			ai = gd
		for u in ai:
			ql.setdefault(u, []).append(r)
	con = set(frappe.get_all("User", filters={"name": ["in", sorted(set(minh) | set(ql)) or [""]], "enabled": 1}, pluck="name"))
	# Quản lý cũng quên thì một tin, gồm cả dòng của chính mình.
	ra = {u: soan_ql(rs + [r for r in minh.get(u) or [] if r not in rs]) for u, rs in ql.items() if u in con}
	ra.update({u: soan_nv(rs) for u, rs in minh.items() if u in con and u not in ra})
	return ra


def _da_tat(u):
	return cint(frappe.defaults.get_user_default(KHOA_TAT, u))


def _con_sot(cac_lich):
	"""v1163: dòng Còn sót. Đọc hỏng thì tin vẫn đi, chỉ thiếu dòng này."""
	try:
		from vagabond import viec_he_thong
		return viec_he_thong.con_sot_cua(cac_lich)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "bao_cham_cong: con sot")
		return ""


def xep(luot, ca):
	"""Gọi trong lượt chấm: chờ lượt lưu xong rồi mới xếp hàng gửi. KHÔNG BAO GIỜ ném lỗi vào lượt chấm."""
	def chay():
		try:
			frappe.enqueue("vagabond.bao_cham_cong.gui_tin", queue="short", luot=luot, ca=list(ca))
		except Exception:
			frappe.log_error(frappe.get_traceback(), "bao_cham_cong: xep hang doi")
	try:
		frappe.db.after_commit.add(chay)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "bao_cham_cong: xep")


def gui_tin(luot, ca):
	"""Việc nền: soạn tin của một lượt chấm và bắn tới giám đốc, quản lý. Trả số người có máy nhận được."""
	from vagabond import cham_cong as cc
	from vagabond import thong_bao
	from vagabond.onboard import _ten_bp

	l = frappe.db.get_value(cc.DT_LUOT, luot, ["name", "loai", "luc", "ho_ten", "nhan_vien", "nguoi_dung", "lich_ca", "diem", "cho_xac_nhan", "ly_do_xac_nhan"], as_dict=True)
	ds = cc.dong_lich({"name": ["in", list(ca) or [""]]})
	if not l or not ds:
		return 0
	cd = cc._cd()
	chinh = next((r for r in ds if r.name == l.lich_ca), ds[-1])
	from vagabond import gio_thang
	# v1252: người làm Ca phát sinh ra ca thì chính họ và giám đốc biết tháng còn bao nhiêu tiếng. Quản lý xem ở Bảng chấm công theo phạm vi của mình.
	p = gio_thang.cua_ca(chinh, cd, cc.luc(l.luc)) if l.loai == "Ra ca" else None
	if p:
		gio_thang.bao_nhan_vien(l, chinh, p)
	gd = _giam_doc()
	chia = chia_ca(cd, ds, chinh, l.loai, gd)
	nhan = sorted(u for u in chia if u != l.nguoi_dung and frappe.db.get_value("User", u, "enabled") and not _da_tat(u))
	if not nhan:
		return 0
	ten_diem = next((d.get("ten") for d in cd["diem"] if d.get("ma") == l.diem), "")
	tinh = {r.name: t for r, t in cc.tinh_nhieu(ds, cd, cc.luc(l.luc))}
	sot = _con_sot([r.name for r in ds]) if l.loai == "Ra ca" else ""
	n = 0
	for u in nhan:
		ca_u = chia[u]
		moc, tin = (chinh, l) if chinh in ca_u else (ca_u[-1], _luot_dong_kem(l, ca_u[-1]))
		tieu_de, than = soan(tin, ca_u, _ten_bp(moc.bo_phan), ten_diem, [tinh[r.name] for r in ca_u], sot if tin is l else "",
			gio_thang.ngan(p) if u in gd else "")
		if (thong_bao.gui(u, tieu_de, than, "/bang-cham-cong?ca=%s" % moc.name, "chamcong:%s" % l.name, giu_phut=GIU_PHUT) or {}).get("gui"):
			n += 1
	return n


@frappe.whitelist()
def cua_toi():
	"""Công tắc Nhân viên vào ca, ra ca của chính người đang đăng nhập. nhan = 0 thì màn không vẽ công tắc."""
	from vagabond import cham_cong as cc
	from vagabond.bai_dang import VAI_GIAM_DOC

	gd = bool(set(VAI_GIAM_DOC) & set(frappe.get_roles()))
	return {"nhan": 1 if gd or la_nguoi_quan_ly(cc._cd(), frappe.session.user) else 0, "giam_doc": 1 if gd else 0,
		"bat": 0 if _da_tat(frappe.session.user) else 1}


@frappe.whitelist(methods=["POST"])
def dat(bat=1):
	"""Tắt, bật loại thông báo này cho chính mình."""
	if not cua_toi()["nhan"]:
		frappe.throw("Thông báo này chỉ dành cho giám đốc và người phụ trách bộ phận, điểm làm.", frappe.PermissionError)
	frappe.defaults.set_user_default(KHOA_TAT, "0" if cint(bat) else "1", user=frappe.session.user)
	return cua_toi()
