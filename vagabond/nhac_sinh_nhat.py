"""Nhắc sinh nhật nhiều mốc và gợi ý bánh, Birthday Concierge (v1220, #760 mục 3): phần chạm hệ thống. Quyết định ở nhac_sinh_nhat_thuan.

Không có đường gửi riêng: đây là kịch bản "Nhắc sinh nhật sắp tới" của màn Tin Zalo tự động (zalo_kich_ban), thêm:
  - nhiều mốc (14, 7, 3 ngày trước và đúng ngày) thay cho một mốc;
  - nấc Mô phỏng: ghi vào sổ tin hôm nay sẽ nhắc ai, vì sao không, KHÔNG gửi;
  - dừng ngay khi khách đã đặt qua bất kỳ kênh nào, xét cả lúc quét lẫn ngay trước khi gửi;
  - chỉ nhắc khi web còn bánh nhận được cho dịp đó (hạn làm, trần mỗi ngày, tồn: cùng con số khách thấy trên web);
  - khách tự chọn kênh hay ngừng nhắc ở trang Thành viên, nơi có luôn gợi ý bánh dẫn vào đặt bánh.
Quà sinh nhật vẫn là Ví quà và tin Chúc mừng kèm voucher đang có. Tệp này không phát quà, không ghi sổ."""

from datetime import timedelta

import frappe
from frappe.utils import cint, flt, getdate

from vagabond import nhac_sinh_nhat_thuan as T
from vagabond import zalo_kich_ban as Z

MA = "nhac_sinh_nhat"
MP = "Mô phỏng"
O_KENH = "kenh_nhac_sn"
DT_NGAY = "Vagabond Ngay Nhac"
THAM_SO_DIP = "ten_dip"   # mẫu Zalo phải có ô này thì mới nhắc được ngày khách tự thêm, không thì tin gọi nhầm là sinh nhật
NGAY_HIEN = 30       # trang Thành viên hiện gợi ý bánh từ 30 ngày trước dịp
LUI = (0, 1, 2)      # đúng ngày hết bánh thì tìm ngày nhận sớm hơn một, hai ngày


# ---------------------------------------------------------------- mốc, ngày

def cac_moc(c):
	"""Mốc đang áp. Dòng chưa có ô mốc (bật từ trước v1220) giữ đúng một mốc cũ."""
	ds, _loi = T.doc_moc((c or {}).get("cac_moc"))
	return ds or [Z.so_nguyen((c or {}).get("so_ngay"), 7)]


def sinh_nhat_toi(sn, nay):
	"""Sinh nhật gần nhất từ hôm nay trở đi, None khi chưa khai."""
	nay = getdate(nay)
	d = Z.sinh_nhat_nam(sn, nay.year)
	return Z.sinh_nhat_nam(sn, nay.year + 1) if d and d < nay else d


def _nam_thang(ngay, thang):
	return "2000-%02d-%02d" % (thang, ngay)


def ngay_khach(khach):
	"""[(mã, tên dịp, ngày, tháng)] khách tự thêm. Hai hồ sơ gộp lại có thể trùng ngày, chỉ lấy dòng thêm trước."""
	ra = {}
	for r in frappe.get_all(DT_NGAY, filters={"khach": khach}, fields=["name", "ten_dip", "ngay", "thang"], order_by="creation, name"):
		ra.setdefault((r.ngay, r.thang), (r.name, r.ten_dip, r.ngay, r.thang))
	return list(ra.values())


def lich_su_ngay(khach):
	"""Mọi ngày khách đã mua bánh nguyên ổ, gom theo ngày và tháng. Bỏ hoá đơn huỷ, hàng tặng, hoá đơn đã trả hết. Chỉ hoàn một phần tiền thì khách vẫn giữ bánh, ngày đó vẫn tính."""
	from vagabond.ghi_so_dieu_kien import HANG_TANG
	from vagabond.lai_khach import sql_hoan_tien

	return T.gom_ngay(frappe.db.sql("""select s.posting_date, i.item_name from `tabSales Invoice` s join `tabSales Invoice Item` i on i.parent = s.name
		where s.customer = %s and s.docstatus = 1 and s.is_return = 0 and ifnull(s.vgb_huy, 0) = 0 and ifnull(s.vgb_pt_thanh_toan, '') != %s
		and i.item_code like 'BAW%%' and i.amount > 0
		and i.qty + ifnull((select sum(ti.qty) from `tabSales Invoice Item` ti join `tabSales Invoice` t on t.name = ti.parent
			where t.return_against = s.name and t.is_return = 1 and t.docstatus = 1 and ti.item_code = i.item_code and not """ + sql_hoan_tien("t", "s") + """), 0) > 0.0001
		order by s.posting_date desc, i.idx""", (khach, HANG_TANG)))


# ---------------------------------------------------------------- khách đã đặt chưa

def da_dat(khach, sdt, dip):
	"""Đơn bánh của khách cho dịp này, qua mọi kênh: "đơn web, nhận 20/01/2027", rỗng là chưa đặt.
	Chỉ tính đơn khách là NGƯỜI ĐẶT. Đọc hỏng thì ném lỗi, bên gọi không được gửi."""
	from vagabond.don_dau_web import bien_the

	tu, het = dip - timedelta(days=T.TRUOC_DIP), dip + timedelta(days=T.SAU_DIP + 1)
	so = tuple(x for s in bien_the(sdt) for x in (s, "+" + s))
	cau = [("đơn đặt trước", """select delivery_date from `tabSales Order` where customer = %(kh)s and docstatus = 1
		and status not in ('Cancelled', 'Closed') and delivery_date >= %(tu)s and delivery_date < %(het)s limit 1""")]
	if so:
		cau += [
			("đơn web", """select ngay_nhan from `tabVagabond Don Web` where dien_thoai in %(so)s and trang_thai != 'Da huy'
				and ngay_nhan >= %(tu)s and ngay_nhan < %(het)s limit 1"""),
			("đơn đặt", """select giao_luc from `tabVagabond So Don` where sdt in %(so)s and trang_thai not in (6, 7)
				and giao_luc >= %(tu)s and giao_luc < %(het)s limit 1"""),
			("vận đơn", """select ngay_giao from `tabVan Don` where (sdt_dat in %(so)s or (ifnull(sdt_dat, '') = '' and sdt in %(so)s))
				and trang_thai != 'Huỷ' and ngay_giao >= %(tu)s and ngay_giao < %(het)s limit 1""")]
	# Mua tại quầy: chỉ bánh nguyên ổ mới là bánh cho dịp này, một ly nước thì chưa.
	cau.append(("hoá đơn", """select s.posting_date from `tabSales Invoice` s join `tabSales Invoice Item` i on i.parent = s.name
		where s.customer = %(kh)s and s.docstatus < 2 and s.is_return = 0 and ifnull(s.vgb_huy, 0) = 0 and i.item_code like 'BAW%%'
		and i.amount > 0 and s.posting_date >= %(tu)s and s.posting_date < %(het)s limit 1"""))
	for ten, sql in cau:
		r = frappe.db.sql(sql, {"kh": khach, "so": so, "tu": tu, "het": het})
		if r:
			return "%s, nhận %s" % (ten, Z.ngay_vn(r[0][0]))
	return ""


# ---------------------------------------------------------------- bánh còn nhận được

def _ton():
	"""Danh mục và số còn nhận ĐÚNG như trang đặt bánh đang hiện cho khách."""
	from vagabond import in_san_web, kiem_banh, noi_dung_web

	return in_san_web.danh_muc(kiem_banh.co_the_ban_hom_nay()), noi_dung_web.cong_khai()


def banh_ngay(ngay, bay, ton=None):
	"""Các cỡ bánh web còn nhận cho ngày `ngay`: [{banh, ten, ma, gia, cm, anh, con, nguoi, link}]."""
	from vagabond import in_san_web as W

	dm, nd = ton or _ton()
	lech = (ngay - bay.date()).days
	if lech < 0 or not W._khung_dau_tien(lech, bay.hour):
		return []
	ra = []
	for c in dm["cakes"]:
		for s in c["sizes"]:
			con = dm["hom_nay"].get(s["id"]) if lech == 0 else W._so_dat_truoc(dm, s["id"], lech, bay)
			if cint(con) <= 0:
				continue
			ra.append({"banh": c["k"], "ten": W._t_mon(nd, c["sizes"][0]["id"], "ten", c["k"]), "ma": s["id"], "gia": flt(s.get("p")), "cm": s.get("cm"),
				"anh": c.get("img") or "", "con": cint(con), "nguoi": T.so_nguoi(W._t_mon(nd, s["id"], "khau_phan", ""), s.get("cm")),
				"link": "/banh/%s?co=%s" % (W.slug(c["k"]), s["id"])})
	return ra


def tim_banh(dip, bay, nguoi=0, ngan_sach=0, ton=None):
	"""(ngày nhận, gợi ý): đúng ngày sinh nhật trước, hết bánh thì lùi về ngày sớm hơn còn nhận được."""
	ton = ton or _ton()
	for lui in LUI:
		ngay = dip - timedelta(days=lui)
		ds = T.goi_y(banh_ngay(ngay, bay, ton), nguoi, ngan_sach)
		if ds:
			return ngay, ds
	return dip, []


# ---------------------------------------------------------------- quét, mô phỏng, gửi

def che_do(c):
	"""Tắt, Mô phỏng, Tự chạy. Công tắc bật mới là gửi thật, nên tắt công tắc thì chắc chắn không tin nào ra khỏi máy."""
	c = c or {}
	return "chay" if cint(c.get("bat")) else ("mo_phong" if cint(c.get("mo_phong")) else "tat")


DK_KHACH = """ifnull(c.disabled, 0) = 0 and ifnull(h.dy_zalo, '') = 'Đồng ý' and ifnull(h.khong_quang_cao, 0) = 0 and ifnull(h.la_gop, 0) = 0
	and ifnull(h.kenh_nhac_sn, '') in ('', %s)"""


def _ung_vien(nay, moc):
	"""[(khách, ngày của dịp, còn mấy ngày, mốc, (ngày, tháng) khách tự thêm hoặc None)] của mọi mốc hôm nay, kể cả mốc lỡ được bù.
	Ngày tự thêm trùng sinh nhật thì chỉ nhắc một lần, theo sinh nhật."""
	ra, co = [], set()
	for con in T.cac_con(moc):
		dip = nay + timedelta(days=con)
		for thang, ngay in Z.ngay_sinh_can_quet(dip):
			for r in frappe.db.sql("""select c.name from `tabCustomer` c join `tabVagabond Ho So CRM` h on h.name = c.name
					where month(c.vgb_sinh_nhat) = %s and day(c.vgb_sinh_nhat) = %s and """ + DK_KHACH + " order by c.name", (thang, ngay, T.KENH_ZALO)):
				ra.append((r[0], dip, con, T.moc_cua(con, moc), None))
				co.add((r[0], dip))
		for thang, ngay in Z.ngay_sinh_can_quet(dip):
			for r in frappe.db.sql("""select distinct c.name from `tabVagabond Ngay Nhac` n join `tabCustomer` c on c.name = n.khach
					join `tabVagabond Ho So CRM` h on h.name = c.name where n.thang = %s and n.ngay = %s and """ + DK_KHACH + " order by c.name", (thang, ngay, T.KENH_ZALO)):
				if (r[0], dip) not in co:
					ra.append((r[0], dip, con, T.moc_cua(con, moc), (ngay, thang)))
					co.add((r[0], dip))
	return ra


def khoa(khach, nam, moc, mo_phong=False, rieng=None):
	"""rieng: (ngày, tháng) khách tự thêm, để hai dịp của một khách không chặn nhau."""
	return "%s%s" % ("MP:" if mo_phong else "", Z.khoa_tin(MA, khach, moc="%s%s:%s" % ("%02d%02d-" % rieng if rieng else "", moc, nam)))


LY_THIEU_TEN_DIP = "Mẫu Zalo chưa có tham số %s nên chưa nhắc được ngày khách tự thêm." % THAM_SO_DIP


def _mau_co_ten_dip(c):
	return any(p.get("name") == THAM_SO_DIP for p in Z.doc_tham_so((c or {}).get("mau_tham_so")))


def quet(nay, chi=None):
	"""Một lượt mỗi ngày (zalo_kich_ban.chay_tu_dong). Trả số dòng ghi. `chi`: danh sách khách của ca kiểm."""
	c = Z._cau_hinh(MA) or {}
	nac = che_do(c)
	if nac == "tat":
		return 0
	mp, moc, bay = nac == "mo_phong", cac_moc(c), Z._bay_gio()
	ton, banh, n = None, {}, 0
	for kh, dip, con, m, rieng in _ung_vien(getdate(nay), moc):
		if (chi is not None and kh not in chi) or Z._la_khach_gop(kh):
			continue
		k = khoa(kh, dip.year, m, mp, rieng)
		# Khoá không kèm mốc là tin đã gửi bởi bản trước v1220 trong cùng năm: khách đó đã được nhắc rồi.
		if frappe.db.exists(Z.DT_TIN, {"khoa": ["in", [k] if rieng else [k, Z.khoa_tin(MA, kh, moc=dip.year)]]}):
			continue
		if dip not in banh:
			ton = ton or _ton()
			banh[dip] = tim_banh(dip, bay, ton=ton)
		hs = Z._ho_so(kh)
		ly = T.vi_sao_khong(hs, con, da_dat(kh, hs.get("sdt84"), dip), banh[dip][1], _tin_qua(kh, dip, nay))
		if not ly and rieng and not _mau_co_ten_dip(c):
			ly = LY_THIEU_TEN_DIP
		if not ly and not hs.get("sdt84"):
			ly = "Khách chưa có số điện thoại."
		if not ly and T.doi_chung(kh, c.get("doi_chung")):
			ly = "%s: %d%% khách không nhận tin này để đo hiệu quả." % (Z.LY_DO_DOI_CHUNG, cint(c.get("doi_chung")))
		if mp:
			ngay, ds = banh[dip]
			cau = ("Sẽ không nhắc. " + ly) if ly else "Sẽ nhắc qua Zalo, còn %d ngày tới %s. Nhận bánh %s: %s." % (con, "ngày khách nhờ nhắc" if rieng else "sinh nhật", Z.ngay_vn(ngay), ", ".join(x["ten"] for x in ds))
			n += 1 if Z._ghi_cho(MA, k, kh, trang_thai=MP, loi=cau) else 0
		else:
			n += 1 if Z._ghi_cho(MA, k, kh, trang_thai=Z.TT_BO if ly else Z.TT_CHO, loi=ly) else 0
	return n


def _tin_qua(khach, dip, nay):
	"""Hôm nay khách đã có tin Chúc mừng kèm voucher: không gửi thêm lời nhắc cùng ngày."""
	return bool(frappe.db.exists(Z.DT_TIN, {"khoa": Z.khoa_tin("sinh_nhat", khach, moc=dip.year), "trang_thai": ["in", [Z.TT_CHO, Z.TT_GUI]],
		"creation": [">=", "%s 00:00:00" % getdate(nay)]}))


def gia_tri(row, kh):
	"""Xem lại NGAY TRƯỚC khi gửi: kênh, đồng ý, ngày sinh, đơn đã đặt, bánh còn nhận. Trả (tham số mẫu, lý do bỏ)."""
	bay = Z._bay_gio()
	nam, rieng = T.tach_khoa(row.khoa)
	ten = "Sinh nhật"
	if rieng:
		ten = next((x[1] for x in ngay_khach(row.khach) if x[2:] == rieng), "")
	dip = Z.sinh_nhat_nam(_nam_thang(*rieng) if rieng else kh.get("sinh_nhat"), nam) if nam and ten else None
	con = (dip - bay.date()).days if dip else None
	ly = T.vi_sao_khong(kh, con, True, True)
	if not ly or ly.startswith("Khách đã đặt bánh"):  # các điều kiện của khách đều đạt thì mới đọc đơn và tồn
		ngay, ds = tim_banh(dip, bay)
		ly = T.vi_sao_khong(kh, con, da_dat(row.khach, kh.get("sdt84"), dip), ds, _tin_qua(row.khach, dip, bay.date()))
	if not ly and rieng and not _mau_co_ten_dip(Z._cau_hinh(MA)):  # mẫu có thể vừa đổi sau lúc xếp hàng
		ly = LY_THIEU_TEN_DIP
	if ly:
		return None, ly
	return {"ten_khach": kh["ten"], "hang": kh.get("hang") or "Thành viên", "tong_diem": Z.so_dep(float(kh.get("diem") or 0)), "ma_khach": row.khach,
		THAM_SO_DIP: ten, "ngay_sinh_nhat": Z.ngay_vn(dip), "so_ngay_con": str(con), "ngay_nhan": Z.ngay_vn(ngay), "goi_y_banh": ", ".join(x["ten"] for x in ds[:2])}, ""


# ---------------------------------------------------------------- trang Thành viên

def _kenh_trang(hs):
	"""Trang nói đúng nơi khách sẽ được nhắc: chỉ hứa Zalo khi việc gửi đang chạy thật và mẫu nhắc được ngày khách tự thêm."""
	c = Z._cau_hinh(MA) or {}
	if che_do(c) != "chay" or not _mau_co_ten_dip(c) or T.kenh(hs.get(O_KENH)) != T.KENH_ZALO:
		return "trang"
	return "zalo" if hs.get("dy_zalo") == "Đồng ý" else "can_dong_y"


def cho_trang(khach, sinh_nhat, nguoi=0, ngan_sach=0):
	"""Khối Birthday Concierge ở trang Thành viên: các ngày đang nhắc, mọi ngày khách từng đặt bánh, gợi ý bánh cho dịp gần nhất trong 30 ngày.
	None là khách đã chọn ngừng nhắc."""
	bay = Z._bay_gio()
	nay = bay.date()
	hs = frappe.db.get_value("Vagabond Ho So CRM", khach, ["sdt", "dy_zalo", O_KENH], as_dict=True) or {}
	if T.kenh(hs.get(O_KENH)) == T.KENH_TAT:
		return None
	nguoi, ngan_sach = T.chon_so(nguoi, T.NGUOI), T.chon_so(ngan_sach, T.NGAN_SACH)
	nhac, co = [], set()
	d = sinh_nhat_toi(sinh_nhat, nay)
	if d:
		nhac.append({"ma": "", "ten": "", "dip": d})
		sn = getdate(sinh_nhat)
		co.add((sn.day, sn.month))
	for ma, ten, ng, th in ngay_khach(khach):
		if (ng, th) not in co:
			nhac.append({"ma": ma, "ten": ten, "dip": sinh_nhat_toi(_nam_thang(ng, th), nay)})
			co.add((ng, th))
	nhac.sort(key=lambda x: x["dip"])
	cu = [dict(v, ngay=ng, thang=th, dang_nhac=1 if (ng, th) in co else 0, dip=sinh_nhat_toi(_nam_thang(ng, th), nay)) for (ng, th), v in lich_su_ngay(khach).items()]
	cu.sort(key=lambda x: x["dip"])
	hien = lambda x: dict({k: v for k, v in x.items() if k != "dip"}, ngay_hien="%02d/%02d" % (x["dip"].day, x["dip"].month), con=(x["dip"] - nay).days)  # noqa: E731
	ra = {"nhac": [hien(x) for x in nhac], "da_mua": [dict(hien(x), ngay_hien="%02d/%02d" % (x["ngay"], x["thang"])) for x in cu], "them_duoc": 1 if len(nhac) < T.NGAY_TOI_DA else 0,
		"kenh": _kenh_trang(hs), "ten": "", "ngay": "", "con": None, "nguoi": nguoi, "ngan_sach": ngan_sach, "da_dat": "", "gan": 0, "banh": []}
	if not nhac:
		return ra
	dip = nhac[0]["dip"]
	ra.update(ten=nhac[0]["ten"], ngay=Z.ngay_vn(dip), con=(dip - nay).days, gan=1 if (dip - nay).days <= NGAY_HIEN else 0)
	if ra["gan"]:
		ra["da_dat"] = da_dat(khach, hs.get("sdt") or frappe.db.get_value("Customer", khach, "mobile_no"), dip)
		if not ra["da_dat"]:
			ngay, ds = tim_banh(dip, bay, nguoi, ngan_sach)
			ra.update(nhan=Z.ngay_vn(ngay), banh=[{k: x[k] for k in ("ten", "cm", "gia", "anh", "link", "nguoi")} for x in ds])
	return ra


def them_ngay(khach, ngay, thang, ten):
	"""Khách thêm một ngày. Bấm hai lần hay hai máy cùng thêm vẫn là một dòng (khoá duy nhất), lần sau đổi tên dịp. Trả mã lỗi, rỗng là xong."""
	x = T.doc_ngay(ngay, thang)
	if not x:
		return "ngay_nhac_khong_dung"
	frappe.db.sql("select name from `tabCustomer` where name = %s for update", khach)  # đếm trần sau khoá
	ten = T.doc_ten_dip(ten)
	cu = frappe.db.get_value(DT_NGAY, {"khach": khach, "ngay": x[0], "thang": x[1]}, "name")
	if cu:
		frappe.db.set_value(DT_NGAY, cu, "ten_dip", ten)
		return ""
	if frappe.db.count(DT_NGAY, {"khach": khach}) >= T.NGAY_TOI_DA:
		return "ngay_nhac_du"
	frappe.get_doc({"doctype": DT_NGAY, "khach": khach, "ngay": x[0], "thang": x[1], "ten_dip": ten, "khoa": "%s:%02d%02d" % (khach, x[0], x[1])}).insert(ignore_permissions=True)
	return ""


def bo_ngay(khach, ma):
	"""Khách bỏ một ngày của CHÍNH mình. Bỏ cả dòng trùng ngày còn lại sau khi gộp hồ sơ."""
	r = frappe.db.get_value(DT_NGAY, {"name": str(ma or ""), "khach": khach}, ["ngay", "thang"], as_dict=True)
	if r:
		frappe.db.delete(DT_NGAY, {"khach": khach, "ngay": r.ngay, "thang": r.thang})


# ---------------------------------------------------------------- cài đặt, số liệu

def dam_bao():
	"""Dòng đang TẮT và chưa từng khai mốc thì đặt sẵn bốn mốc và nhóm đối chứng. Dòng đang bật giữ nguyên cách cũ cho tới khi có người sửa."""
	r = frappe.db.get_value(Z.DT_KB, MA, ["bat", "cac_moc"], as_dict=True)
	if r and r.get("cac_moc") is None and not cint(r.get("bat")):
		frappe.db.set_value(Z.DT_KB, MA, {"cac_moc": T.MOC_CHUAN, "doi_chung": 10}, update_modified=False)


def _nhom(ds):
	"""{khach, dat, lai} của các (khách, dịp): có mua bánh nguyên ổ trong dịp đó không (ghé uống nước thì không tính), lãi gộp của các hoá đơn đó. Đã bù trả hàng, bỏ hoá đơn huỷ (lai_khach)."""
	from vagabond import lai_khach

	ra, theo = {"khach": len(ds), "dat": 0, "lai": 0.0}, {}
	for x in lai_khach.hoa_don({k for k, _d in ds}, min(d for _k, d in ds) - timedelta(days=T.TRUOC_DIP)) if ds else []:
		theo.setdefault(x["khach"], []).append(x)
	for kh, dip in ds:
		hd = [x for x in theo.get(kh) or [] if x["banh_o"] and dip - timedelta(days=T.TRUOC_DIP) <= getdate(x["ngay"]) <= dip + timedelta(days=T.SAU_DIP)]
		ra["dat"] += 1 if hd else 0
		ra["lai"] += sum(x["lai"] for x in hd)
	return ra


def so_lieu(nay=None):
	"""Số của kịch bản cho thẻ trên màn Tin Zalo tự động. Hiệu quả chỉ tính dịp đã qua đủ ngày, mỗi khách một lần mỗi năm."""
	nay = getdate(nay or Z._bay_gio().date())
	nhan, dc = set(), set()
	for r in frappe.db.sql("""select t.khach, t.khoa, t.trang_thai, t.loi, c.vgb_sinh_nhat sn from `tabVagabond Tin Zalo Khach` t join `tabCustomer` c on c.name = t.khach
			where t.kich_ban = %s and t.trang_thai in (%s, %s) and t.creation >= %s""", (MA, Z.TT_GUI, Z.TT_BO, nay - timedelta(days=180)), as_dict=True):
		nam, rieng = T.tach_khoa(r.khoa)
		goc = _nam_thang(*rieng) if rieng else r.sn
		dip = Z.sinh_nhat_nam(goc, nam) if goc and nam else None
		if not dip or dip + timedelta(days=T.SAU_DIP) >= nay:
			continue
		if r.trang_thai == Z.TT_GUI:
			nhan.add((r.khach, dip))
		elif str(r.loi or "").startswith(Z.LY_DO_DOI_CHUNG):
			dc.add((r.khach, dip))
	dc -= nhan
	mp = frappe.db.sql("""select sum(loi like 'Sẽ nhắc%%'), sum(loi like 'Sẽ không%%') from `tabVagabond Tin Zalo Khach`
		where kich_ban = %s and trang_thai = %s and creation >= %s""", (MA, MP, nay - timedelta(days=30)))[0]
	return dict(T.so_sanh(_nhom(sorted(nhan)), _nhom(sorted(dc))), mp_nhac=cint(mp[0]), mp_bo=cint(mp[1]))


def cho_the(c):
	"""Phần thêm của thẻ kịch bản: nấc đang chạy, các mốc, số mô phỏng và so với nhóm đối chứng (chỉ tính khi đang chạy)."""
	nac = che_do(c)
	return dict(so_lieu() if nac != "tat" else {}, nac=nac, moc=T.viet_moc(cac_moc(c)))
