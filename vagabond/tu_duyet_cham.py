"""v978 (anh Việt 23/12/2026): đơn Xác nhận lượt chấm hiện bằng chứng, hệ thống tự duyệt đơn đã rõ.

Anh giao: "chấm đúng wifi tiệm thì nên hiển thị trên cái đơn để biết đường mà duyệt, máy cũng can
thiệp vào các đơn để duyệt sao cho quản lý ít việc nhất và không bị gian lận".

Luật tự duyệt KHÔNG nới gì so với luật chấm công: lượt chỉ được tự duyệt khi đem đúng mạng, vị trí,
điện thoại đã ghi lúc bấm xét lại bằng kiem_dieu_kien với danh sách mạng, ghim hiện hành mà đạt đủ.
Chuyện hay gặp: nhà mạng đổi địa chỉ Wifi tiệm, lượt chấm đúng ở tiệm vào hàng chờ; Kế toán bấm Thêm
mạng này một lần thì các lượt đó tự được duyệt. Hệ thống không tự thêm mạng: địa chỉ 4G nhiều người
dùng chung, tự thêm nhầm là mở cửa cho người chấm từ xa.
Ngoài ra để người xem khi: không đồng ý ghi dữ liệu, thiếu ảnh, điện thoại còn chấm cho người khác,
mạng khớp mà định vị ở nơi khác hẳn, tháng đã khoá kỳ công, lượt quá TU_DUYET_NGAY ngày.
"""

import datetime

from vagabond import cham_cong as cc

TU_DUYET_NGAY = 14     # nhà mạng cấp lại địa chỉ cũ cho nhà khác: lượt cũ quá thì không xét bằng mạng mới khai
MAY_CHUNG_NGAY = 30    # một điện thoại chấm cho hai người trong khoảng này thì để người xem
XA_HAN_M = 1000        # mạng khớp mà định vị xa hơn mức này là hai bằng chứng trái nhau


def _vi_tri(luot):
	return (float(luot["vi_do"]), float(luot["kinh_do"])) if cc._co_vi_tri(luot) else (None, None)


def gan_nhat(luot, diem_ds):
	"""THUẦN: (mét, điểm gần nhất) của lượt, None khi lượt không có định vị hay điểm chưa ghim."""
	vd, kd = _vi_tri(luot)
	if vd is None:
		return None
	ds = [(cc.khoang_cach(vd, kd, d["vi_do"], d["kinh_do"]), d) for d in diem_ds
		if d.get("vi_do") is not None and d.get("kinh_do") is not None]
	return min(ds, key=lambda x: x[0]) if ds else None


def diem_theo_mang(luot, diem_ds):
	"""THUẦN: điểm làm có mạng khớp mạng của lượt, hoặc None."""
	return next((d for d in diem_ds if luot.get("ip") and luot["ip"] in (d.get("ip") or [])), None)


def xet(cd, diem_ds, luot, tb_tt, may_chung, di_dong=""):
	"""THUẦN: lượt chờ xác nhận này hệ thống tự duyệt được không. diem_ds: các điểm được chấm của ca.
	tb_tt: tình trạng hiện tại của điện thoại đã chấm. may_chung: điện thoại đó còn chấm cho người khác.
	di_dong="ra" (v1337): Ra ca của bộ phận chấm bằng 4G, không cần ở điểm làm.
	Trả câu lý do duyệt (ghi vào đơn), hoặc "" là để người duyệt."""
	ld = luot.get("ly_do_xac_nhan") or ""
	if may_chung or "không đồng ý" in ld or (cc.CHUA_VAO_LAI in ld and di_dong != "ra"):
		return ""
	if cd["chup_anh"] and not luot.get("anh"):
		return ""
	vd, kd = _vi_tri(luot)
	k = cc.kiem_dieu_kien(cd, diem_ds, luot.get("ip") or "", vd, kd, tb_tt, {"anh": 1, "vi_tri": 1, "thiet_bi": 1}, di_dong)
	if k["chan"] or k["cho_duyet"]:
		return ""
	if di_dong == "ra":
		return ", ".join(x for x in ("Ra ca của bộ phận chấm công bằng 4G", "đúng điện thoại đã đăng ký" if cd["chi_thiet_bi"] else "",
			"có ảnh" if luot.get("anh") else "") if x)
	if not k["diem"]:
		return ""
	gan = gan_nhat(luot, diem_ds)
	if gan and gan[0] > max(XA_HAN_M, gan[1]["ban_kinh"]):
		return ""
	dat = {x["k"] for x in k["dk"] if x["ok"]}
	ten = next(d.get("ten") or "điểm làm" for d in diem_ds if d["ma"] == k["diem"])
	return ", ".join(x for x in (("đúng Wifi %s" % ten) if "wifi" in dat else "", ("đúng vị trí %s" % ten) if "vi_tri" in dat else "",
		"đúng điện thoại đã đăng ký" if "thiet_bi" in dat else "", "có ảnh" if luot.get("anh") else "") if x)


def dong_nghiep_cung_mang(luot, ds, diem_ds):
	"""THUẦN: (số người khác, tên điểm) đứng trong bán kính điểm làm mà dùng cùng mạng với lượt này.
	Mạng cũng gặp ở ngoài mọi điểm (4G, mạng nhà) thì không kể: không chứng minh được gì."""
	nguoi = {}
	for x in ds:
		if not luot.get("ip") or x.get("ip") != luot["ip"]:
			continue
		g = gan_nhat(x, diem_ds)
		if not g:
			continue
		if g[0] > g[1]["ban_kinh"]:
			return 0, ""
		if x.get("nhan_vien") != luot.get("nhan_vien"):
			nguoi.setdefault(g[1].get("ten") or "điểm làm", set()).add(x.get("nhan_vien"))
	if not nguoi:
		return 0, ""
	ten = max(sorted(nguoi), key=lambda t: len(nguoi[t]))
	return len(nguoi[ten]), ten


def bang_chung(cd, diem_ds, luot, tb_tt, may_chung, cung_mang, goi_y_mang):
	"""THUẦN: bằng chứng của một lượt cho người duyệt. cung_mang: kết quả dong_nghiep_cung_mang.
	goi_y_mang: mạng này đang có gợi ý Thêm mạng này. Không trả địa chỉ mạng hay toạ độ ra màn.
	Trả {chip: [{chu, mau}], goi_y: câu giúp quyết, canh_bao: câu đỏ}."""
	ld = luot.get("ly_do_xac_nhan") or ""
	chip, goi_y, canh_bao = [], "", ""
	mang = diem_theo_mang(luot, diem_ds)
	if cd["kiem"] in ("wifi_dinh_vi", "wifi"):
		if mang:
			chip.append(("Đúng Wifi tiệm", "g"))
		elif not luot.get("ip"):
			chip.append(("Không ghi mạng", "x"))
		else:
			chip.append(("Wifi lạ", "y"))
	gan = gan_nhat(luot, diem_ds)
	if gan:
		chip.append(("Đúng vị trí", "g") if gan[0] <= gan[1]["ban_kinh"] else ("Cách " + cc.cach_chu(gan[0]), "r"))
	elif not cc._co_vi_tri(luot):
		chip.append(("Không định vị", "x"))
	if cd["chi_thiet_bi"]:
		if may_chung:
			chip.append(("Máy dùng chung", "r"))
		else:
			chip.append(("Đúng điện thoại", "g") if tb_tt == "dung" else ("Máy chưa duyệt", "y"))
	if cd["chup_anh"]:
		chip.append(("Có ảnh", "g") if luot.get("anh") else ("Không ảnh", "y"))
	if may_chung:
		canh_bao = "Điện thoại này trong %d ngày qua còn chấm công cho người khác. Hỏi lại trước khi duyệt." % MAY_CHUNG_NGAY
	elif mang and gan and gan[0] > max(XA_HAN_M, gan[1]["ban_kinh"]):
		canh_bao = "Mạng khớp Wifi tiệm nhưng định vị ở nơi khác. Hỏi lại trước khi duyệt."
	if "không đồng ý" in ld:
		goi_y = "Người chấm đang tắt mục đồng ý nên hệ thống không tự xác minh được. Nhờ người chấm mở Chấm công, bấm Xem lại lựa chọn."
	elif not mang and cung_mang[0]:
		goi_y = "%d đồng nghiệp đứng đúng %s cũng dùng mạng này." % cung_mang
		if goi_y_mang:
			goi_y += " Nhiều khả năng Wifi tiệm vừa đổi: Kế toán bấm Thêm mạng này ở Cài đặt chấm công thì hệ thống tự duyệt các đơn đủ bằng chứng."
	elif mang and "không đúng Wifi" in ld:
		goi_y = "Lúc chấm, mạng này chưa khai cho %s; nay đã khai nên là đúng Wifi tiệm." % (mang.get("ten") or "điểm làm")
	return {"chip": [{"chu": c, "mau": m} for c, m in chip], "goi_y": goi_y, "canh_bao": canh_bao}


# ------------------------------------------------------------- phần chạm Frappe

import frappe  # noqa: E402

F_LUOT = ["name", "loai", "nhan_vien", "luc", "lich_ca", "ip", "vi_do", "kinh_do", "thiet_bi", "anh", "cho_xac_nhan", "ly_do_xac_nhan"]


def _may_chung(ds):
	"""Các lượt trong ds có điện thoại còn chấm cho người khác trong MAY_CHUNG_NGAY ngày quanh lượt đó."""
	may = list({x.thiet_bi for x in ds if x.thiet_bi})
	if not may:
		return set()
	k = datetime.timedelta(days=MAY_CHUNG_NGAY)
	luc = [cc.luc(x.luc) for x in ds]
	khac = frappe.get_all(cc.DT_LUOT, filters={"thiet_bi": ["in", may], "luc": ["between", [min(luc) - k, max(luc) + k]]},
		fields=["thiet_bi", "nhan_vien", "luc"], limit_page_length=0)
	return {x.name for x in ds if any(y.thiet_bi == x.thiet_bi and y.nhan_vien != x.nhan_vien and abs(cc.luc(y.luc) - cc.luc(x.luc)) <= k
		for y in khac if x.thiet_bi)}


def _tb_cua(nvs):
	ra = {}
	for t in frappe.get_all(cc.DT_TB, filters={"nhan_vien": ["in", list(nvs) or [""]]}, fields=["nhan_vien", "ma", "trang_thai"], limit_page_length=0):
		ra.setdefault(t.nhan_vien, []).append(t)
	return ra


def gan_bang_chung(dong, cd):
	"""Gắn bằng chứng vào các đơn Xác nhận lượt chấm đang chờ của màn duyệt. Đọc một lượt cho cả danh sách."""
	cho = [x for x in dong if x["loai"] == "xac_nhan" and x["luot_cham"]]
	if not cho:
		return
	luot = {r.name: r for r in frappe.get_all(cc.DT_LUOT, filters={"name": ["in", [x["luot_cham"] for x in cho]]}, fields=F_LUOT, limit_page_length=0)}
	if not luot:
		return
	ds = list(luot.values())
	diem_lich = {r.name: r for r in frappe.get_all(cc.DT_LICH, filters={"name": ["in", [r.lich_ca for r in ds if r.lich_ca] or [""]]},
		fields=["name", "diem"], limit_page_length=0)}
	tb = _tb_cua({r.nhan_vien for r in ds})
	chung = _may_chung(ds)
	da_khai = {ip for d in cd["diem"] for ip in (d.get("ip") or [])}
	la = {r.ip for r in ds if r.ip and r.ip not in da_khai}
	cung, goi_y = [], set()
	mot = datetime.timedelta(days=1)
	if la:
		luc = [cc.luc(r.luc) for r in ds if r.ip in la]
		cung = frappe.get_all(cc.DT_LUOT, filters={"ip": ["in", list(la)], "luc": ["between", [min(luc) - mot, max(luc) + mot]]},
			fields=["nhan_vien", "ip", "vi_do", "kinh_do", "luc"], limit_page_length=0)
		goi_y = {g["ip"] for g in cc._soat_diem_gan_day(cd) if g["loai"] == "mang_moi"}
	hoat = [d for d in cd["diem"] if d.get("hoat_dong")]
	for x in cho:
		r = luot.get(x["luot_cham"])
		if not r:
			continue
		gan_gio = [y for y in cung if abs(cc.luc(y.luc) - cc.luc(r.luc)) <= mot]
		b = bang_chung(cd, cc._diem_cham(cd, diem_lich.get(r.lich_ca), None), r, cc.tinh_trang_tb(r.thiet_bi, tb.get(r.nhan_vien, [])),
			r.name in chung, dong_nghiep_cung_mang(r, gan_gio, hoat), r.ip in goi_y)
		x["bang_chung"], x["goi_y"] = b["chip"], b["goi_y"]
		if b["canh_bao"]:
			x["canh_bao"] = b["canh_bao"]


def chay(chi_ma=None, bay_gio=None):
	"""Xét lại mọi đơn Xác nhận lượt chấm đang chờ. Chạy sau khi Điểm làm đổi và mỗi sáng 08:05.
	Mỗi đơn một giao dịch, để lượt đọc sau thấy điều người khác vừa ghi, một đơn lỗi không kéo theo đơn khác.
	chi_ma: ca bench truyền đúng các đơn của ca; khi đó không commit."""
	from vagabond import yeu_cau_ns as yc
	bg = cc.luc(bay_gio) or cc._bay_gio()
	loc = {"loai": "xac_nhan", "trang_thai": yc.CHO_DUYET, "ngay": [">=", bg.date() - datetime.timedelta(days=TU_DUYET_NGAY)]}
	if chi_ma is not None:
		loc["name"] = ["in", list(chi_ma) or [""]]
	da = []
	for ma in frappe.get_all(yc.DT, filters=loc, pluck="name", order_by="creation asc", limit_page_length=0):
		if chi_ma is not None:
			da += [ma] if _mot(ma, bg) else []
			continue
		frappe.db.commit()
		try:
			if _mot(ma, bg):
				da.append(ma)
			frappe.db.commit()
		except Exception:
			frappe.db.rollback()
			frappe.log_error(frappe.get_traceback(), "tu_duyet_cham: %s" % ma)
			frappe.db.commit()
	return da


def _mot(ma, bg):
	"""Duyệt một đơn nếu đủ bằng chứng. Khoá đơn rồi khoá dòng lịch (cùng thứ tự với yeu_cau_ns.xu_ly)
	trước mọi lượt đọc, nên quản lý vừa từ chối, vừa huỷ hay người chấm vừa Ra ca đều được thấy."""
	from vagabond import yeu_cau_ns as yc
	d = frappe.db.sql("select loai, trang_thai, nhan_vien, bo_phan, lich_ca, luot_cham from `tab%s` where name=%%s for update" % yc.DT, (ma,), as_dict=True)
	if not d or d[0].loai != "xac_nhan" or d[0].trang_thai != yc.CHO_DUYET:
		return False
	d = d[0]
	lich = frappe.db.sql("select name, ngay, diem, trang_thai from `tab%s` where name=%%s for update" % cc.DT_LICH, (d.lich_ca,), as_dict=True)
	if not lich or lich[0].trang_thai not in (cc.DA_GUI, cc.CHO_DUYET):
		return False
	if frappe.db.get_value(cc.DT_KY, {"thang": str(lich[0].ngay)[:7], "khoa": 1}, "name"):
		return False
	luot = frappe.db.get_value(cc.DT_LUOT, d.luot_cham, F_LUOT, as_dict=True)
	if not luot or not luot.cho_xac_nhan or luot.nhan_vien != d.nhan_vien or cc.luc(luot.luc) < bg - datetime.timedelta(days=TU_DUYET_NGAY):
		return False
	cd = cc._cd()
	cau = xet(cd, cc._diem_cham(cd, lich[0], None), luot, cc.tinh_trang_tb(luot.thiet_bi, _tb_cua([luot.nhan_vien]).get(luot.nhan_vien, [])),
		bool(_may_chung([luot])), cc.kieu_4g(cd, d.bo_phan, "ra") if luot.loai in ("Ra ca", cc.NGHI_GIUA) else "")
	if not cau:
		return False
	doc = frappe.get_doc(yc.DT, ma)
	yc._ap_dung(doc)
	doc.trang_thai = yc.DA_DUYET
	doc.thong_tin = "Hệ thống tự duyệt: %s." % cau
	doc.ban_luu = int(doc.ban_luu or 0) + 1
	yc._nk(doc, "Duyệt", doc.thong_tin, "Hệ thống")
	doc.flags.vgb_yc = True
	doc.save(ignore_permissions=True)
	return True


def xep_chay():
	"""Điểm làm vừa đổi (thêm mạng, dời ghim): xét lại hàng chờ ngay sau khi lưu xong."""
	frappe.enqueue("vagabond.tu_duyet_cham.chay", queue="short", timeout=600, enqueue_after_commit=True)
