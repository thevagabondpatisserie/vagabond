"""Giờ linh hoạt theo từng người (issue #749, phần 1).

Anh Việt chốt 13/12/2026: người nào được cấp "Giờ linh hoạt" thì ngày công không có lịch KHÔNG phải chờ
duyệt chỉ vì thiếu lịch. Vào, ra nhiều lượt trong ngày, máy chủ cộng các khoảng làm hợp lệ, đủ 28.800 giây
(chuẩn 8 giờ) và đã ra, không còn ngoại lệ thì tự ghi nhận 1 công thường. Phần vượt giữ riêng, không đổi
giờ thực làm, không tự tính tăng ca. Không bật tự duyệt cho cả tiệm, không đổi người ký duyệt; người chưa
được cấp vẫn theo quy trình hiện tại (Ca phát sinh chờ duyệt).

Mô hình:
- Chế độ của từng người là các dòng "Vagabond Che Do Gio Lam": mỗi dòng có ngày hiệu lực, chỉ thêm, không
  sửa. Chế độ tại một ngày là dòng mới nhất có ngày hiệu lực không sau ngày đó. Không có dòng nào là Theo lịch.
- Dòng lịch ca phát sinh do lượt chấm của người linh hoạt mang cờ linh_hoat và chuan_giay lúc chấm, nên đổi
  chế độ về sau không làm đổi công đã tính.

Phần THUẦN ở trên (không chạm Frappe), phần chạm hệ ở dưới.
"""

import datetime

from vagabond import cham_cong as cc

THEO_LICH = "Theo lịch"
LINH_HOAT = "Giờ linh hoạt"
CHE_DO = (THEO_LICH, LINH_HOAT)
CHUAN_GIO_TOI_THIEU, CHUAN_GIO_TOI_DA = 1, 12
# Một lượt vào chưa ra quá chừng này giờ thì coi là quên chấm ra (dòng lịch ghi giờ ra bằng giờ vào cộng số này).
HAN_RA_GIO = 16


# ------------------------------------------------------------- thuần: chế độ theo ngày

def che_do_tai(lich_su, ngay):
	"""THUẦN: chế độ của một người tại một ngày. lich_su: [{tu_ngay, che_do, chuan_giay, thu_tu}]. Dòng mới nhất có
	ngày hiệu lực không sau ngày hỏi thắng (cùng ngày hiệu lực thì dòng ghi sau thắng). Trả (chế độ, chuẩn giây)."""
	d = cc.ngay(ngay)
	tot = None
	for x in lich_su or []:
		t = cc.ngay(x.get("tu_ngay"))
		if not t or not d or t > d:
			continue
		if tot is None or (t, int(x.get("thu_tu") or 0)) >= (cc.ngay(tot.get("tu_ngay")), int(tot.get("thu_tu") or 0)):
			tot = x
	if not tot or tot.get("che_do") != LINH_HOAT:
		return THEO_LICH, None
	g = int(tot.get("chuan_giay") or 0)
	return LINH_HOAT, g if g > 0 else cc.CHUAN_GIAY_TOAN_THOI_GIAN


def co_lich_trong_ngay(dong, bay_gio):
	"""THUẦN: ngày công này đã có lịch xếp cho người này chưa. dong: các dòng lịch Đã gửi từ hôm qua tới hôm nay.
	Có lịch (dòng không phải ca phát sinh) của hôm nay, hoặc ca qua đêm của hôm qua còn chưa hết, thì xử lý theo
	lịch, kể cả khi bấm ngoài khung ca. Dòng ca phát sinh không tính là lịch."""
	bg = cc.luc(bay_gio)
	for r in dong or []:
		if r.get("trang_thai") != cc.DA_GUI or r.get("phat_sinh"):
			continue
		d = cc.ngay(r.get("ngay"))
		if d == bg.date():
			return True
		_, kt = cc.khung_ca(r.get("ngay"), r.get("gio_vao"), r.get("gio_ra"))
		if kt and kt > bg:
			return True
	return False


def ap_dung(che_do_chuan, dong, bay_gio):
	"""THUẦN: lượt bấm này có được tính là giờ linh hoạt không. che_do_chuan: kết quả che_do_tai. Trả chuẩn giây,
	hoặc None (theo quy trình Ca phát sinh chờ duyệt như cũ)."""
	che_do, chuan = che_do_chuan
	if che_do != LINH_HOAT or co_lich_trong_ngay(dong, bay_gio):
		return None
	return chuan


def gio_ra_han(bay_gio):
	"""THUẦN: giờ ra ghi trên dòng lịch giờ linh hoạt là hạn quên chấm ra (giờ vào cộng HAN_RA_GIO), không phải giờ ra thật."""
	return cc.hhmm(cc.phut(str(cc.luc(bay_gio))[11:16]) + HAN_RA_GIO * 60)


def gia_tri_dong_moi(chuan_giay, bay_gio, ngay_ca=None):
	"""THUẦN: các ô thêm cho dòng lịch Ca phát sinh của người linh hoạt: Đã gửi ngay, không tạo yêu cầu duyệt."""
	return {"linh_hoat": 1, "chuan_giay": int(chuan_giay), "trang_thai": cc.DA_GUI,
			"gio_ra": gio_ra_han(bay_gio)}


# ------------------------------------------------------------- thuần: cộng các khoảng trong ngày

def so_sanh_ca_cu(r, cd, bay_gio):
	"""THUẦN: dòng ca phát sinh cũ (trước NGAY_TINH_MOI, giờ ra tạm 23:59) mà cách tính cũ ra công khác với giờ thực làm.
	Chỉ để rà đọc, không đổi dữ liệu và không đổi công đang hiện. Trả None nếu không thuộc diện hoặc không lệch."""
	d = cc.ngay(r.get("ngay"))
	if not r.get("phat_sinh") or r.get("linh_hoat") or r.get("trang_thai") != cc.DA_GUI or not d or d >= cc.NGAY_TINH_MOI:
		return None
	if str(r.get("gio_ra") or "")[:5] != cc.GIO_RA_TAM or not r.get("vao_luc"):
		return None
	vao, ra = cc.gio_dung(r, cd)
	if not vao or not ra:
		return None
	cu = cc.tinh_ca(r, cd, bay_gio)
	moi = cc._kq_phat_sinh(r, vao, ra)
	if abs(float(cu["cong"]) - float(moi["cong"])) < 0.0005:
		return None
	return {"ngay": str(d), "cong_dang_hien": cu["cong"], "cong_theo_gio_thuc": moi["cong"], "giay": moi["giay"],
		"ve_som_phut": cu.get("som") or 0}


def gop_khoang(khoang):
	"""THUẦN: cộng các khoảng làm theo giây, không cộng phần giao nhau, không tính khoảng trống. khoang: [(ma, vao, ra)],
	vao, ra là datetime; khoảng thiếu giờ ra hoặc ra không sau vào không tính. Trả (tổng giây, {ma: giây riêng}), giây
	riêng là phần không trùng khoảng nào vào trước nó, nên tổng các phần riêng bằng tổng chung."""
	ds = sorted((v, r, m) for m, v, r in khoang if v and r and r > v)
	rieng = {m: 0 for m, v, r in khoang}
	den, tong = None, 0
	for v, r, m in ds:
		tu = v if den is None or v >= den else den
		if den is None or r > den:
			g = int((r - tu).total_seconds())
			rieng[m] += g
			tong += g
			den = r
	return tong, rieng


def co_chong(khoang):
	"""THUẦN: hai khoảng làm trong ngày giao nhau (hai thiết bị, bấm nhầm)."""
	ds = sorted((v, r) for m, v, r in khoang if v and r and r > v)
	return any(ds[i + 1][0] < ds[i][1] for i in range(len(ds) - 1))


def ngoai_le(dong_ngay, khoang, mo, nghi_nua_ngay=False):
	"""THUẦN: các ngoại lệ còn phải có người giải quyết trước khi tự ghi công. Tách riêng từng loại để việc chuyển quản lý
	nói đúng việc. Chặn tự ghi: thiếu lượt ra, xác minh chưa đạt, nghỉ nửa ngày, hai lượt giao nhau.
	Chỉ ghi chú, không chặn: đổi điểm, giờ quản lý sửa, ca qua đêm. Ngày lễ chưa có dữ liệu nên chưa xét."""
	chan, ghi = [], []
	if mo:
		chan.append("thieu_luot_ra")
	if any(int(r.get("cho_xac_nhan") or 0) for r in dong_ngay):
		chan.append("xac_minh_chua_dat")
	if nghi_nua_ngay:
		chan.append("nghi_nua_ngay")
	if co_chong(khoang):
		chan.append("lich_chong")
	if len({str(r.get("diem") or "") for r in dong_ngay}) > 1:
		ghi.append("doi_diem")
	if any(r.get("sua_vao") or r.get("sua_ra") for r in dong_ngay):
		ghi.append("gio_sua")
	if any(v and r and v.date() != r.date() for m, v, r in khoang):
		ghi.append("ca_qua_dem")
	return chan, ghi


def tinh_ngay(dong_ngay, cd, bay_gio, nghi_nua_ngay=False):
	"""THUẦN: tình trạng một ngày công giờ linh hoạt của một người. dong_ngay: các dòng ca phát sinh linh_hoat của
	người đó trong ngày (có vao_luc, ra_luc, sua_vao, sua_ra, chuan_giay, he_so, diem, cho_xac_nhan).
	Trả {k, chu, mau, giay, chuan, du_giay, thieu_giay, cong, dang_lam, ngoai_le, ghi_chu, tung_dong: {ma: giay}}.
	Công: đủ chuẩn, đã ra hết, không còn ngoại lệ chặn thì đúng hệ số (1 công thường); thiếu thì theo tỉ lệ cắt
	xuống; còn ngoại lệ chặn thì công để 0 chờ quản lý. Không có đi muộn, về sớm."""
	bg = cc.luc(bay_gio)
	khoang, mo, quen_ra, quen_vao = [], False, False, False
	for r in dong_ngay:
		vao, ra = cc.gio_dung(r, cd)
		if vao and ra:
			khoang.append((r.get("name"), vao, ra))
		elif vao:
			if bg and bg <= vao + datetime.timedelta(hours=HAN_RA_GIO):
				mo = True
			else:
				quen_ra = True
		elif ra:
			quen_vao = True
	chuan = max([int(r.get("chuan_giay") or 0) for r in dong_ngay] or [0]) or cc.CHUAN_GIAY_TOAN_THOI_GIAN
	he_so = float((dong_ngay[0].get("he_so") if dong_ngay else 1) or 1)
	giay, tung = gop_khoang(khoang)
	chan, ghi = ngoai_le(dong_ngay, khoang, mo or quen_ra or quen_vao, nghi_nua_ngay)
	if quen_vao:
		k, cong = "quen_vao", 0.0
	elif quen_ra:
		k, cong = "quen_ra", 0.0
	elif mo:
		k, cong = "dang_lam", 0.0
	elif chan:
		k, cong = "can_xem", 0.0
	else:
		k = "du_gio" if giay >= chuan else "thieu_gio"
		cong = cc.cong_theo_giay(giay, chuan, he_so)
	kq = cc._kq(k, 0, 0, round(giay / 3600.0, 2), cong)
	kq.update({"giay": giay, "chuan": chuan, "du_giay": max(0, giay - chuan), "thieu_giay": max(0, chuan - giay),
		"dang_lam": 1 if mo else 0, "ngoai_le": chan, "ghi_chu": ghi, "tung_dong": tung, "linh_hoat": 1})
	return kq


def gop_ngay(ra, cd, bay_gio):
	"""THUẦN: nhập kết quả tính từng dòng (tinh_nhieu) thành kết quả theo NGÀY cho các dòng giờ linh hoạt: một nguồn
	tính cho màn nhân viên, quản lý, bảng công, báo cáo, Excel. Công ghi một lần ở dòng đầu của ngày, các dòng sau
	giữ giờ riêng và công 0, nên cộng nhiều lượt không bị tính hai lần. ra: [(dòng, kết quả)]. nghỉ nửa ngày: dòng
	cùng người, cùng ngày có loại nghỉ đã duyệt."""
	nhom = {}
	for i, (r, t) in enumerate(ra):
		if r.get("phat_sinh") and r.get("linh_hoat") and r.get("trang_thai") == cc.DA_GUI:
			nhom.setdefault((r.get("nhan_vien"), str(cc.ngay(r.get("ngay")))), []).append(i)
	if not nhom:
		return ra
	ra = list(ra)
	for (nv, ng), idx in nhom.items():
		dong_ngay = [ra[i][0] for i in idx]
		nghi = any(t["k"] == "nghi_phep" for r, t in ra if r.get("nhan_vien") == nv and str(cc.ngay(r.get("ngay"))) == ng)
		kq = tinh_ngay(dong_ngay, cd, bay_gio, nghi)
		for n, i in enumerate(sorted(idx, key=lambda j: str(ra[j][0].get("name")))):
			r = ra[i][0]
			t = dict(kq)
			t["gio"] = round(kq["tung_dong"].get(r.get("name"), 0) / 3600.0, 2)
			t["cong"] = kq["cong"] if n == 0 else 0.0
			t["du_giay"] = kq["du_giay"] if n == 0 else 0
			ra[i] = (r, t)
	return ra


# ------------------------------------------------------------- chạm hệ: lịch sử chế độ, tóm tắt hôm nay

import frappe  # noqa: E402

DT = "Vagabond Che Do Gio Lam"


def lich_su(nhan_vien):
	"""Các dòng chế độ của một người, cũ trước mới sau."""
	ds = frappe.get_all(DT, filters={"nhan_vien": nhan_vien}, fields=["name", "nhan_vien", "che_do", "tu_ngay", "chuan_giay",
		"ly_do", "nguoi_dat", "creation"], order_by="tu_ngay asc, creation asc", limit_page_length=0)
	for i, x in enumerate(ds):
		x["thu_tu"] = i
	return ds


def che_do_cua(nhan_vien, ngay):
	return che_do_tai(lich_su(nhan_vien), ngay)


def tom_tat(dong, cd, bay_gio):
	"""THUẦN: tóm tắt ngày giờ linh hoạt cho màn Chấm công: đang làm hay không, giờ vào đầu ngày, tổng đã làm (kể cả lượt
	đang mở), còn thiếu, dự kiến đủ chuẩn (chỉ khi đang có lượt chưa ra). None nếu chưa có dòng nào."""
	if not dong:
		return None
	bg = cc.luc(bay_gio)
	t = tinh_ngay(dong, cd, bg)
	mo, vao_ds = [], []
	for r in dong:
		v, ra = cc.gio_dung(r, cd)
		if v:
			vao_ds.append(v)
		if v and not ra:
			mo.append(v)
	them = int((bg - mo[0]).total_seconds()) if mo else 0
	tong = t["giay"] + max(0, them)
	con = max(0, t["chuan"] - tong)
	return {"dang_lam": t["dang_lam"], "vao_dau": str(min(vao_ds) if vao_ds else "")[11:16], "da_lam_giay": tong,
		"chuan_giay": t["chuan"], "con_thieu_giay": con, "k": t["k"], "ngoai_le": t["ngoai_le"],
		"du_kien": str(bg + datetime.timedelta(seconds=con))[11:16] if mo and con else ""}


def tom_tat_hom_nay(nhan_vien, bay_gio, cd):
	bg = cc.luc(bay_gio)
	return tom_tat(cc.dong_lich({"nhan_vien": nhan_vien, "ngay": bg.date(), "trang_thai": cc.DA_GUI, "phat_sinh": 1,
		"linh_hoat": 1}), cd, bg)


def _hs_cua(nhan_vien):
	from vagabond import ho_so_nhan_su as hs_m
	return frappe.db.get_value(hs_m.DT, {"nhan_vien": nhan_vien}, ["name", "nhan_vien", "ho_ten", "nguoi_dung", "loai_nv"], as_dict=True)


def kiem_nguoi_dat(vai, hs, nguoi):
	"""THUẦN: ai được cấp, đổi chế độ giờ linh hoạt: Kế toán, giám đốc, và Phòng Nhân sự khi đã bật thao tác trên app
	(cùng luật duyệt đơn). Không ai tự cấp cho chính mình. Trả câu lỗi, rỗng nếu được."""
	if not (cc.la_ke_toan_gd(vai) or cc.pns_chuc(vai, "duyet")):
		return "Chỉ Kế toán, giám đốc hoặc Phòng Nhân sự (khi đã bật thao tác trên app) được đặt chế độ giờ linh hoạt."
	if hs and hs.get("nguoi_dung") and hs.get("nguoi_dung") == nguoi:
		return "Không tự đặt chế độ giờ làm cho chính mình. Nhờ người khác có quyền đặt."
	return ""


def kiem_dat(che_do, tu_ngay, chuan_gio, hom_nay, loai_nv=None):
	"""THUẦN: kiểm đầu vào đặt chế độ. Trả (câu lỗi, chuẩn giây, ngày hiệu lực). Ngày hiệu lực từ hôm nay trở đi: không
	hồi tố, ngày công đã tính không đổi. Để trống giờ chuẩn thì lấy chuẩn của nhóm (bán thời gian 5 giờ), không có
	nhóm thì 8 giờ."""
	if che_do not in CHE_DO:
		return "Chế độ phải là Theo lịch hoặc Giờ linh hoạt.", 0, None
	d = cc.ngay(tu_ngay)
	if not d:
		return "Chọn ngày bắt đầu áp dụng.", 0, None
	if d < hom_nay:
		return "Chỉ đặt từ hôm nay trở đi. Ngày công đã qua không đổi cách tính.", 0, None
	try:
		g = float(chuan_gio if chuan_gio not in (None, "") else (cc.chuan_nhom_giay(loai_nv) or cc.CHUAN_GIAY_TOAN_THOI_GIAN) / 3600.0)
	except (TypeError, ValueError):
		return "Số giờ chuẩn một ngày công phải là số.", 0, None
	if not (CHUAN_GIO_TOI_THIEU <= g <= CHUAN_GIO_TOI_DA):
		return "Số giờ chuẩn một ngày công từ %d tới %d giờ." % (CHUAN_GIO_TOI_THIEU, CHUAN_GIO_TOI_DA), 0, None
	return "", int(round(g * 3600)), d


@frappe.whitelist()
def xem(nhan_vien=None):
	"""Lịch sử chế độ giờ làm của một người, cho người có quyền đặt."""
	loi = kiem_nguoi_dat(cc._vai(), None, frappe.session.user)
	if loi:
		frappe.throw(loi, frappe.PermissionError)
	if not nhan_vien or not _hs_cua(nhan_vien):
		frappe.throw("Không thấy hồ sơ nhân viên này.")
	ls = lich_su(nhan_vien)
	che, g = che_do_tai(ls, cc._hom_nay())
	return {"che_do": che, "chuan_giay": g or 0, "lich_su": [{"tu_ngay": str(x["tu_ngay"]), "che_do": x["che_do"],
		"chuan_giay": x["chuan_giay"], "ly_do": x["ly_do"] or "", "nguoi_dat": x["nguoi_dat"] or "", "luc": str(x["creation"])[:16]}
		for x in reversed(ls)]}


@frappe.whitelist(methods=["POST"])
def dat(nhan_vien=None, che_do=None, tu_ngay=None, chuan_gio=None, ly_do=None):
	"""Đặt chế độ giờ làm của một người từ một ngày: thêm một dòng lịch sử, không sửa dòng cũ. Khoá theo người, đọc lại
	sau khoá để chống bấm lặp. Tháng đã khoá kỳ công thì chặn."""
	hs = _hs_cua(nhan_vien) if nhan_vien else None
	if not hs:
		frappe.throw("Không thấy hồ sơ nhân viên này.")
	loi = kiem_nguoi_dat(cc._vai(), hs, frappe.session.user)
	if loi:
		frappe.throw(loi, frappe.PermissionError)
	loi, g, d = kiem_dat(che_do, tu_ngay, chuan_gio, cc._hom_nay(), hs.get("loai_nv"))
	if loi:
		frappe.throw(loi)
	ky = frappe.db.get_value(cc.DT_KY, {"thang": str(d)[:7]}, "khoa")
	if ky:
		frappe.throw("Kỳ công tháng %s đã khoá." % str(d)[:7])
	khoa = "vgb_cdg_" + str(hs.nhan_vien)[:40]
	if not frappe.db.sql("select get_lock(%s, 10)", (khoa,))[0][0]:
		frappe.throw("Đang ghi một thay đổi trước. Đợi vài giây rồi xem lại.")
	try:
		cu = che_do_tai(lich_su(hs.nhan_vien), d)
		moi = (che_do, g if che_do == LINH_HOAT else None)
		if cu == moi:
			return {"ok": 1, "khong_doi": 1}
		doc = frappe.get_doc({"doctype": DT, "nhan_vien": hs.nhan_vien, "ho_ten": hs.ho_ten, "che_do": che_do, "tu_ngay": d,
			"chuan_giay": g if che_do == LINH_HOAT else 0, "ly_do": str(ly_do or "")[:300], "nguoi_dat": frappe.session.user})
		doc.flags.vgb_cdg = True
		doc.insert(ignore_permissions=True)
	finally:
		frappe.db.sql("select release_lock(%s)", (khoa,))
	return {"ok": 1, "ma": doc.name}


@frappe.whitelist()
def ra_ca_cu(tu=None, den=None):
	"""Rà CHỈ ĐỌC các ca phát sinh cũ (trước ngày tính mới) có công đang hiện lệch giờ thực làm. Không sửa dòng nào, không
	duyệt hộ, không tính lại. Chỉ Kế toán, giám đốc; tối đa 62 ngày một lần. Kết quả trả về người xem, không lưu."""
	if not cc.la_ke_toan_gd():
		frappe.throw("Chỉ Kế toán và giám đốc rà các ca cũ.", frappe.PermissionError)
	d0, d1 = cc.ngay(tu), cc.ngay(den)
	if not d0 or not d1 or d1 < d0 or (d1 - d0).days > 62:
		frappe.throw("Chọn khoảng ngày hợp lệ, tối đa 62 ngày.")
	cd, bg = cc._cd(), cc._bay_gio()
	ds = cc.dong_lich({"ngay": ["between", [d0, d1]], "phat_sinh": 1, "trang_thai": cc.DA_GUI})
	ra = []
	for r in ds:
		x = so_sanh_ca_cu(r, cd, bg)
		if x:
			ra.append(dict(x, ma=r.name, nhan_vien=r.nhan_vien, ho_ten=r.ho_ten or ""))
	return {"tu": str(d0), "den": str(d1), "so_dong_quet": len(ds), "so_dong_lech": len(ra), "dong": ra}
