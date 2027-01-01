# -*- coding: utf-8 -*-
"""Từng việc mở bán món mới phải làm những bước nào, và mở thẳng phiếu của bước đó (anh Việt 01/01/2027).

Anh: bấm vào việc "vẫn chỉ mang tính chất là thông báo việc, chứ không có tính chất là đề xuất hành động cho người làm, mở các phiếu liên quan".
Mỗi bước là {chu, phu, tt, nut, mo}. tt: xong, thieu (còn phải làm), xem (người tự xem). mo: app mở phiếu đang có, hoặc phiếu mới điền sẵn món.
Tệp này CHỈ ĐỌC, không tạo phiếu nào; phiếu do người bấm trên đúng màn của nó, quyền kiểm ở màn đó. Riêng ba cửa ngõ cuối tệp ghi khi người bấm nút."""

import datetime

import frappe
from frappe.utils import cint, flt, getdate

from vagabond import bang_tin as B, mon_moi_thuan as T, size_mon

XONG, THIEU, XEM = "xong", "thieu", "xem"


def _b(chu, phu="", tt=XEM, nut="", /, **mo):
	return {"chu": chu, "phu": phu, "tt": tt, "nut": nut, "mo": mo or None}


def _ngay(d):
	d = getdate(d)
	return "%02d/%02d" % (d.day, d.month)


def _ma(mon):
	return [s["ma"] for s in mon["sizes"]]


def _ke(ds):
	return ", ".join(ds)


def _nhan(mon, s):
	return s["ngan"] if len(mon["sizes"]) > 1 else s["ma"]


def cua_viec(v, mon, ng):
	"""Các bước của một việc. Một nguồn đọc hỏng thì việc đó chỉ còn câu cách làm, không mất cả thẻ."""
	ham = {"cong_thuc": _cong_thuc, "an_toan": _an_toan, "anh": _anh, "hop_tem": _hop_tem, "web": _web, "bai_dang": _bai_dang, "nem": _nem, "app_giao": _app_giao}[v.viec]
	diem = "vgb_mon_moi_buoc"
	frappe.db.savepoint(diem)
	try:
		return ham(v, mon, ng)
	except Exception:
		frappe.db.rollback(save_point=diem)
		frappe.log_error(frappe.get_traceback(), "mon_moi_buoc: %s" % v.viec)
		return []


# ------------------------------------------------------------- Công thức

def phieu_cong_thuc(mon):
	"""Các phiếu Đề xuất công thức MỚI còn hiệu lực của món, mới sửa trước; kèm sizes ghi trong phiếu.
	Phiếu điều chỉnh chỉ sửa một công thức đã có nên không bao giờ thay cho phiếu của size còn thiếu."""
	from vagabond import de_xuat_cong_thuc as D

	goc = T.chu(mon["ten"])
	ds = [p for p in frappe.get_all(D.DT, filters={"ten_banh": ["like", "%" + mon["ten"] + "%"], "trang_thai": ["!=", D.TT_HUY], "loai": ["!=", D.LOAI_DIEU_CHINH]}, fields=["name", "ten_banh", "trang_thai", "nguoi_de_xuat", "du_lieu", "modified"], order_by="modified desc", limit_page_length=0)
		if T.chu(size_mon.tach_ten(p.ten_banh)[0]) == goc]
	for p in ds:
		p.sizes = D.doc_du_lieu(p.du_lieu)["sizes"]
	return ds


def _phieu_co_size(p, s):
	"""Phiếu có ghi size này không. Món một cỡ thì phiếu nào của món cũng tính."""
	from vagabond import de_xuat_cong_thuc as D

	if not s["k"] or not p.sizes:
		return True
	return any(("cm:%g" % D.so_size(x) if D.so_size(x) else "") == s["k"] or T.chu(x) == T.chu(s["ngan"]) for x in p.sizes)


def _cong_thuc(v, mon, ng):
	from vagabond import de_xuat_cong_thuc as D

	bom = {}
	for r in frappe.get_all("BOM", filters={"item": ["in", _ma(mon)], "docstatus": ["<", 2]}, fields=["item", "docstatus", "is_active"], limit_page_length=0):
		bom[r.item] = max(bom.get(r.item, 0), 2 if r.docstatus == 1 and r.is_active else 1 if r.docstatus == 0 else 0)
	ra, thieu = [], [s for s in mon["sizes"] if bom.get(s["ma"], 0) < 2]
	ds = phieu_cong_thuc(mon)
	dang, chua = [p for p in ds if p.trang_thai != D.TT_XONG], [s for s in thieu if not bom.get(s["ma"])]
	# Phiếu chỉ người lập và Kế toán mở được. Nháp của người khác không phải đường làm tiếp của người đang xem.
	duyet = D._la_duyet()
	mo_duoc = lambda p: duyet or p.nguoi_de_xuat == frappe.session.user  # noqa: E731
	for p in dang if thieu else ds[:1]:
		sua = p.trang_thai in D.TT_SUA_DUOC
		if not mo_duoc(p):
			ra.append(_b("%s có phiếu Đề xuất công thức đang %s" % (D._ten(p.nguoi_de_xuat), p.trang_thai.lower()),
				"" if not thieu else "Chưa gửi Kế toán. Hỏi người đó gửi tiếp, hoặc lập phiếu của mình ở dưới." if sua else "Chờ Kế toán duyệt, chưa cần làm gì thêm.", XONG if not thieu else XEM))
			continue
		ra.append(_b("Phiếu Đề xuất công thức đang %s" % p.trang_thai.lower(), "Ghi nguyên liệu, số gram từng thành phần cho đủ các size rồi bấm Gửi Kế toán." if sua else "Chờ Kế toán duyệt, chưa cần làm gì thêm.",
			XONG if not thieu else THIEU if sua else XEM, "Mở phiếu", k="dxct", ma=p.name))
	# Phiếu còn sửa được thì thêm size vào chính phiếu đó; phiếu đã gửi, đã ghi sổ thì size còn thiếu cần một phiếu nữa.
	con = [] if any(p.trang_thai in D.TT_SUA_DUOC and mo_duoc(p) for p in dang) else [s for s in chua if not any(p.trang_thai not in D.TT_SUA_DUOC and _phieu_co_size(p, s) for p in dang)]
	if con:
		ra.append(_b("Lập phiếu Đề xuất công thức" + (" cho %s" % _ke(_nhan(mon, s) for s in con) if len(con) < len(mon["sizes"]) else ""), "Chụp trang sổ công thức, hệ thống đọc và điền sẵn nguyên liệu. Soát số gram rồi bấm Gửi Kế toán.", THIEU, "Lập phiếu",
			k="dxct_moi", ten=mon["ten"], sizes=[s["k"][3:] if s["k"].startswith("cm:") else s["ngan"] for s in con if s["k"]]))
	for s in mon["sizes"]:
		n = bom.get(s["ma"], 0)
		ra.append(_b("Công thức %s" % _nhan(mon, s), ("Đã duyệt", "Có bản nháp, chờ Kế toán ghi sổ", "Chưa có")[{2: 0, 1: 1}.get(n, 2)], XONG if n == 2 else THIEU))
	return ra


def da_gui_cong_thuc(mon):
	"""Bếp đã gửi phiếu công thức cho đủ size chưa. Size đã có công thức thì không cần phiếu."""
	from vagabond import de_xuat_cong_thuc as D

	co = set(frappe.get_all("BOM", filters={"item": ["in", _ma(mon) or [""]], "docstatus": ["<", 2]}, pluck="item", limit_page_length=0))
	ds = [p for p in phieu_cong_thuc(mon) if p.trang_thai in (D.TT_CHO, D.TT_DA_TAO, D.TT_XONG)]
	return bool(mon["sizes"]) and all(s["ma"] in co or any(_phieu_co_size(p, s) for p in ds) for s in mon["sizes"])


# ------------------------------------------------------------- Dị ứng, bảo quản, hạn dùng

def _dat_an_toan(mon):
	"""(đang ghi trên món, phần công thức suy ra, {mã: còn thiếu}). Ô món chưa có thì lấy theo phiếu Đề xuất món mới."""
	from vagabond import an_toan_mon as at

	dat, suy, thieu = {"di_ung": "", "moc_han": "", "han_gio": 0, "bao_quan": ""}, set(), {}
	xn = None
	for ma in _ma(mon):
		d = at.doc_mon(ma)
		tt = d["tt"]
		suy |= set(d["di_ung"]["co"])
		thieu[ma] = at.thieu_cho_khach(tt, d["di_ung"])
		xn = tt["co_xn"] if xn is None and tt.get("co_xn") is not None else xn
		dat["moc_han"] = dat["moc_han"] or (tt["moc"] if tt["moc"] != at.KHAC else "") or ""
		dat["bao_quan"] = dat["bao_quan"] or (tt["bao_quan"] if tt["bao_quan"] != at.KHAC else "") or ""
		dat["han_gio"] = dat["han_gio"] or cint(tt["chang"].get("chinh"))
	p = mon.get("phieu") or {}
	for o in ("moc_han", "bao_quan", "han_gio"):
		dat[o] = dat[o] or p.get(o) or dat[o]
	khai = set(xn or []) if xn is not None else set((p.get("di_ung") or "").split(",")) - {"", at.KHONG_CO}
	co = [m for m in at.MA_DI_UNG if m in khai | suy]
	dat["di_ung"] = ",".join(co) or (at.KHONG_CO if xn is not None or p.get("di_ung") else "")
	return dat, [m for m in at.MA_DI_UNG if m in suy], thieu


def _an_toan(v, mon, ng):
	from vagabond import an_toan_mon as at
	from vagabond.de_xuat_mon import danh_muc_khach

	dat, suy, thieu = _dat_an_toan(mon)
	dm, con = danh_muc_khach(), sorted({x for ds in thieu.values() for x in ds})
	ten = {k: {x["ma"]: x["ten"] for x in dm[k]} for k in ("di_ung", "moc", "bao_quan")}
	du = {x: not {"dị ứng", "đối chiếu dị ứng với công thức"} & set(con) if x == "di_ung" else x not in con for x in ("di_ung", "bảo quản", "hạn dùng")}
	co = [ten["di_ung"][m] for m in dat["di_ung"].split(",") if m in ten["di_ung"]]
	tu_phieu = bool((mon.get("phieu") or {}).get("di_ung"))
	phu = {"di_ung": "%s%s." % ("Người đề xuất khai: " if tu_phieu else "Theo công thức: " if co else "", _ke(co) if co else "không có nhóm nào" if dat["di_ung"] else "Chưa ai khai"),
		"bảo quản": ten["bao_quan"].get(dat["bao_quan"], "Chưa chọn") + ".", "hạn dùng": "%s từ lúc %s." % (at.gio_ra_chu(dat["han_gio"]) or "%d giờ" % dat["han_gio"], ten["moc"].get(dat["moc_han"], "").lower()) if dat["han_gio"] and dat["moc_han"] else "Chưa chọn."}
	ra = [_b(chu, phu[o], XONG if du[o] else THIEU) for o, chu in (("di_ung", "Nhóm dị ứng"), ("bảo quản", "Bảo quản"), ("hạn dùng", "Hạn dùng"))]
	if con:
		ra.insert(0, _b("Xem lại rồi xác nhận một lần cho cả món", "Phần đã biết được chọn sẵn. Khách có dị ứng sẽ đọc phần này, chọn cho đúng với công thức thật.", THIEU, "Xác nhận", k="an_toan", ma=v.name, ten=mon["ten"], dat=dat, suy=suy, dm=dm))
	return ra


# ------------------------------------------------------------- Ảnh, web, bài đăng

def _the_web(mon):
	from vagabond import banh_web as W

	r = frappe.db.get_value(W.DT, {"khoa": W.khoa_banh(mon["ten"])}, ["khoa", "trang_thai", "anh", "mo_ta", "ma_hang", "tu_bat_ngay"], as_dict=True)
	return W, r, [m for m in _ma(mon) if not r or m not in W.tach_dong(r.ma_hang)]


def _buoc_the_web(v, r, sot):
	"""Bánh phải có thẻ trong trình biên tập web thì mới có chỗ tải ảnh, viết mô tả."""
	if sot:
		return _b("Đưa bánh vào trình biên tập web", "%s chưa có trên web. Khách chưa thấy cho tới khi bật Hiện trên web." % _ke(sot), THIEU, "Đưa vào web", k="dua_web", ma=v.name)
	return _b("Bánh đã có trong trình biên tập web", "", XONG)


def _anh(v, mon, ng):
	W, r, sot = _the_web(mon)
	co = set(frappe.get_all("Item", filters={"name": ["in", _ma(mon)], "image": ["is", "set"]}, pluck="name", limit_page_length=0))
	thieu = [s for s in mon["sizes"] if s["ma"] not in co]
	ra = []
	if thieu:
		mr = frappe.db.sql("""select mr.name, mr.schedule_date as ngay, mr.docstatus from `tabMaterial Request` mr join `tabMaterial Request Item` i on i.parent = mr.name
			where mr.docstatus < 2 and mr.material_request_type = 'Manufacture' and mr.vgb_muc_dich = 'marketing' and i.item_code in %s order by mr.creation desc limit 1""", (tuple(_ma(mon)) or ("",),), as_dict=True)
		ra.append(_b("Đã xin bếp làm bánh chụp hình", "Phiếu %s, cần ngày %s%s" % (mr[0].name, _ngay(mr[0].ngay), "" if mr[0].docstatus else ", còn là nháp, chưa gửi bếp"), XONG if mr[0].docstatus else THIEU, "Mở phiếu", k="san_xuat", ma=mr[0].name) if mr
			else _b("Xin bếp làm bánh để chụp", "Phiếu yêu cầu sản xuất, mục Chụp hình. Món điền sẵn, chọn ngày cần rồi gửi.", THIEU, "Lập phiếu", k="xin_banh", chup=1, mon=[s["ma"] for s in mon["sizes"][:1]], ngay=str(max(getdate(), v.han - datetime.timedelta(days=1)))))
	ra.append(_buoc_the_web(v, r, sot))
	ra.append(_b("Tải ảnh bìa lên", "Tải một lần ở trình biên tập web, ảnh tự vào mọi mã trong app." + (" Còn thiếu: %s." % _ke(_nhan(mon, s) for s in thieu) if thieu else ""), THIEU if thieu else XONG, "" if sot or not thieu else "Tải ảnh", k="web", khoa=r.khoa if r else ""))
	return ra


def _web(v, mon, ng):
	W, r, sot = _the_web(mon)
	ra, r0 = [_buoc_the_web(v, r, sot)], r or frappe._dict(anh="", mo_ta="", trang_thai="", khoa="")
	for chu, phu, xong in (("Ảnh bìa", "Ảnh đầu tiên là ảnh khách thấy.", bool(W.doc_anh(r0.anh))), ("Mô tả cho khách đọc", "Hai ba câu: vị chính, lớp bánh, dùng lúc nào. Thành phần: %s." % (_ke(size_mon.tach_thanh_phan(mon["thanh_phan"])) or "phiếu chưa ghi"), bool((r0.mo_ta or "").strip()))):
		ra.append(_b(chu, "" if xong else phu, XONG if xong else THIEU, "" if xong or sot else "Mở bánh này", k="web", khoa=r0.khoa))
	if W.hien_duoc(r0):
		return ra + [_b("Khách đang thấy bánh trên web", "", XONG)]
	if not r0.get("tu_bat_ngay"):
		return ra + [_b("Bật Hiện trên web rồi Lưu bánh", "Bánh này hệ thống không tự bật: đã có người tự bật hoặc tự ẩn.", THIEU, "" if sot else "Mở bánh này", k="web", khoa=r0.khoa)]
	from vagabond import mon_moi_web

	con = mon_moi_web.thieu(mon, r0)
	cho = ["%s (%s)" % (_ke(con[k]), bp) for k, bp in (("gia", "giá bán, Kế toán"), ("an_toan", "Bếp xác nhận")) if k in con]
	ra.append(_b("Hệ thống tự bật ngày %s" % _ngay(max(getdate(r0.tu_bat_ngay), getdate())), ("Còn chờ %s. " % "; ".join(cho) if cho else "") + "Muốn khách thấy sớm hơn thì tự bật Hiện trên web. Không muốn đưa lên web thì bấm Không cần.", XEM))
	return ra


def bai_cua_mon(mon):
	"""Bài đăng của món, mới nhất trước: bài gắn mã món, hoặc bài có tên món trong tiêu đề hay nội dung."""
	from vagabond import bai_dang as D

	cha = frappe.get_all("Vagabond Bai Dang Mon", filters={"mon": ["in", _ma(mon) or [""]], "parenttype": D.DT}, pluck="parent", limit_page_length=0)
	goc, loc = T.chu(mon["ten"]), "%" + mon["ten"] + "%"
	ds = frappe.get_all(D.DT, filters={"trang_thai": ["!=", D.TT_HUY]}, or_filters=[["name", "in", cha or [""]], ["tieu_de", "like", loc], ["y_chinh", "like", loc]],
		fields=["name", "tieu_de", "y_chinh", "trang_thai", "hen_luc"], order_by="creation desc", limit_page_length=0)
	return [b for b in ds if b.name in cha or goc in T.chu("%s %s" % (b.tieu_de or "", b.y_chinh or ""))]


def _bai_dang(v, mon, ng):
	from vagabond import bai_dang as D

	ds = bai_cua_mon(mon)
	b = next((x for x in ds if x.trang_thai in D.TT_DA_DUYET), None) or (ds[0] if ds else None)
	ra = [_b("Có ảnh món", "" if mon["anh"] else "Chụp ảnh món xong thì bài mới có hình.", XONG if mon["anh"] else THIEU)]
	if not b:
		return ra + [_b("Viết bài giới thiệu", "Hệ thống soạn sẵn nháp có tên món, thành phần, giá, ngày mở bán. Sửa lại cho đúng giọng rồi thêm hình.", THIEU, "Soạn bài", k="bai_moi", ma=v.name)]
	duyet = b.trang_thai in D.TT_DA_DUYET
	ra.append(_b("Bài giới thiệu: %s" % b.trang_thai.lower(), {D.TT_NHAP: "Thêm hình, soát chữ, chọn giờ đăng rồi gửi duyệt.", D.TT_CHO: "Chờ duyệt. Nên hẹn đăng trước ngày mở bán %s." % _ngay(v.ngay_ban)}.get(b.trang_thai, ""), XONG if duyet else THIEU, "Mở bài", k="bai", ma=b.name))
	return ra


# ------------------------------------------------------------- Hộp, đế, túi, tem

def _ds_bao_bi(mon):
	"""(bao bì nên soạn, {mã: dòng Item})."""
	from vagabond import bao_bi as G

	anh_em = {s["k"]: set() for s in mon["sizes"]}
	for r in frappe.get_all("Item", filters={"item_group": mon["nhom"], "disabled": 0, "is_sales_item": 1, "name": ["not in", _ma(mon) or [""]]}, fields=["name", "item_name"], limit_page_length=0):
		k = size_mon.tach_ten(r.item_name)[1]
		if k in anh_em:
			anh_em[k].add(r.name)
	hang = {r.name: r for r in frappe.get_all("Item", filters={"item_group": G.NHOM, "disabled": 0}, fields=["name", "item_name", "stock_uom", "lead_time_days", G.O_PHAN, G.O_BANH, G.O_IT], limit_page_length=0)}
	trong_ct, can = {}, {m for ds in anh_em.values() for m in ds} | set(_ma(mon))
	if hang and can:
		for r in frappe.db.sql("""select b.item, i.item_code from `tabBOM` b join `tabBOM Item` i on i.parent = b.name and i.parenttype = 'BOM'
			where b.docstatus = 1 and b.is_active = 1 and b.is_default = 1 and b.item in %s and i.item_code in %s""", (tuple(can), tuple(hang)), as_dict=True):
			trong_ct.setdefault(r.item_code, set()).add(r.item)
	ds = [{"ma": m, "ten": r.item_name, "phan": r.get(G.O_PHAN) or G.phan_tu_ten(r.item_name), "mua": 1 if G.mua_cua(r.item_name, getdate().year) else 0, "banh": set(G.ds_banh(r.get(G.O_BANH))) | trong_ct.get(m, set())} for m, r in hang.items()]
	return T.chon_bao_bi([{"ma": s["ma"], "k": s["k"]} for s in mon["sizes"]], ds, anh_em), hang


NGUON_BB = {"khai": "Đã khai dùng cho món này", "anh_em": "Món cùng nhóm, cùng size đang dùng", "cung_co": "Tên ghi cùng số đo, mở hàng xem có vừa bánh không"}


def _hop_tem(v, mon, ng):
	from vagabond import bao_bi as G, brief_thiet_ke as K, duyet_ycmh, gom_mua, nen_dat

	ds, hang = _ds_bao_bi(mon)
	ma, nay = [x["ma"] for x in ds], getdate()
	bc, lam = duyet_ycmh.boi_canh_hang(ma), G.lich_giao(ma)
	ncc, ten_ncc = gom_mua._ncc_cua(ma)
	nen = nen_dat.tinh(ma) if ma else {}
	ngan, ra = {s["k"]: s["ngan"].lower() for s in mon["sizes"]}, []
	can_mua = []
	for x in ds:
		h, c, n = hang[x["ma"]], bc[x["ma"]], nen.get(x["ma"]) or {}
		so = None if n.get("chua_biet", 1) else max(flt(n.get("nen")), 0)
		giao, sl = max(cint(h.lead_time_days), cint((lam.get(x["ma"]) or {}).get("can"))), lambda y: nen_dat.chu_so(y, h.stock_uom)  # noqa: B023, E731
		co, ve, xin = flt(c["ton_tat_ca"]), flt(c["cho_ve"]), flt(c["cho_duyet"])
		tt, cuoi, kip = T.tinh_bao_bi(co, ve, xin, so, giao, v.han, nay)
		lam_gi, cau = [], ["%s%s." % (NGUON_BB[x["nguon"]], ": " + _ke(ngan[k] for k in x["k"]) if len(mon["sizes"]) > 1 else ""), "Còn %s" % sl(co) + (", đang về %s" % sl(ve) + (" (hẹn %s)" % _ngay(c["hen_gan_nhat"]) if c["hen_gan_nhat"] else "") if ve > 0 else "") + (", đang xin mua %s" % sl(xin) if xin > 0 else "") + "."]
		if tt != XONG:
			it = flt(h.get(G.O_IT))
			if so:
				lam_gi.append("Nên đặt thêm %s." % sl(so))
			elif co + ve + xin <= 0:
				lam_gi.append("Hết hàng, cần đặt%s." % (" ít nhất %s" % sl(it) if it else ""))
			else:
				lam_gi.append("Chưa đủ số liệu để tính số nên đặt, đối chiếu với số bánh Sales dự kiến bán.")
			if ncc.get(x["ma"]):
				cau.append("Lần trước mua của %s." % (ten_ncc.get(ncc[x["ma"]]) or ncc[x["ma"]]))
			if cuoi:
				lam_gi.append("Đặt trễ nhất ngày %s (giao mất %d ngày)." % (_ngay(cuoi), giao) if kip else "Đặt ngay hôm nay: giao mất %d ngày, về khoảng %s, trễ hạn %s." % (giao, _ngay(nay + datetime.timedelta(days=giao)), _ngay(v.han)))
		mua = {"ma": x["ma"], "sl": so or (flt(h.get(G.O_IT)) if co + ve + xin <= 0 else 0), "dvt": h.stock_uom}
		if tt == THIEU:
			can_mua.append(mua)
		# Việc phải làm đứng dòng đầu, số liệu để đối chiếu ở dưới.
		ra.append(_b(h.item_name, "\n".join(x for x in (" ".join(lam_gi), " ".join(cau)) if x), tt, "" if tt == XONG else "Yêu cầu mua", k="mua", mon=[mua], ngay=str(max(v.han, nay))))
	if len(can_mua) > 1:
		ra.insert(0, _b("Lập một yêu cầu mua cho cả %d thứ đang thiếu" % len(can_mua), "Số lượng và ngày cần điền sẵn theo từng dòng dưới đây. Soát lại rồi gửi.", THIEU, "Lập yêu cầu mua", k="mua", mon=can_mua, ngay=str(max(v.han, nay))))
	if not ds:
		ra.append(_b("Chưa tìm ra hộp, đế nào hợp size này", "Đo bánh mẫu cùng Bếp: đường kính, chiều cao. Tìm trong danh mục, chưa có cỡ này thì đặt thiết kế hộp mới ở bước dưới.", THIEU))
	goc = T.chu(mon["ten"])
	br = [b for b in frappe.get_all(K.DT, filters={"loai": ["in", K.LOAI_IN], "trang_thai": ["!=", K.TT_HUY]}, or_filters=[["ten", "like", "%" + mon["ten"] + "%"], ["muc_dich", "like", "%" + mon["ten"] + "%"]], fields=["name", "ten", "muc_dich", "trang_thai", "in_tt"], order_by="creation desc", limit_page_length=0)
		if goc in T.chu("%s %s" % (b.ten, b.muc_dich or ""))]
	for b in br:
		# Brief giao riêng người khác thì người đang xem không mở được, chỉ báo tình trạng.
		xem = K._quyen(frappe.get_doc(K.DT, b.name))["xem"]
		ra.append(_b(b.ten, "Thiết kế: %s%s." % (b.trang_thai.lower(), ". In: %s" % b.in_tt.lower() if b.trang_thai == K.TT_XONG and b.in_tt else ""), XEM, "Mở brief" if xem else "", **({"k": "brief", "ma": b.name} if xem else {})))
	if not br:
		ra.append(_b("Tem ghi tên, thành phần của món", "Chưa có mẫu in nào của món này. Cần tem hay hộp riêng thì gửi brief, chữ trên tem điền sẵn.", XEM, "Gửi brief", k="brief_moi",
			san={"loai": "In ấn", "ten": "Tem %s" % mon["ten"], "muc_dich": "Dán hộp món mới %s, mở bán %s" % (mon["ten"], _ngay(v.ngay_ban)), "chu_bat_buoc": "%s\nThành phần: %s" % (mon["ten"], _ke(size_mon.tach_thanh_phan(mon["thanh_phan"])) or "chưa ghi"), "dung_cho": "Tiệm dùng", "han": str(max(nay, v.han - datetime.timedelta(days=2)))}))
	cho = gom_mua.dong_cho_gom(ma) if ma else []
	if cho:
		ra.append(_b("Lên đơn mua", "%d dòng đã xin, chưa lên đơn mua." % len(cho), THIEU, "Gom yêu cầu mua", k="man", man="GOMMUA"))
	return ra


# ------------------------------------------------------------- Sales

def _nem(v, mon, ng):
	trong = ng.trong(v)
	thuoc = set(frappe.get_all(B.DT_XEM, filters={"tin": v.tin, "nguoi": ["in", trong or [""]], "xong_luc": ["is", "set"]}, pluck="nguoi", limit_page_length=0))
	con = [B._ten_nguoi(u) for u in trong if u not in thuoc]
	return [
		_b("Xin bánh cho ca nếm thử", "Phiếu yêu cầu sản xuất, món điền sẵn. Ghi ở ô ghi chú là bánh nếm thử.", XEM, "Lập phiếu", k="xin_banh", chup=0, mon=[s["ma"] for s in mon["sizes"][:1]], ngay=str(max(getdate(), v.han))),
		_b("Ghi bánh nếm vào sổ", "Phiếu Xuất dùng nội bộ, mục Đào tạo, để kho không bị lệch.", XEM, "Lập phiếu", k="xuat_nem", ten=mon["ten"]),
		_b("Nói được vị chính và thành phần", _ke(size_mon.tach_thanh_phan(mon["thanh_phan"])) or "Phiếu đề xuất chưa ghi thành phần, hỏi Bếp.", XEM),
		_b("Cả ca trả lời đúng ba câu hỏi", "%d / %d người đã thuộc món.%s" % (len(thuoc), len(trong), " Chưa: %s%s." % (_ke(con[:6]), " và %d người nữa" % (len(con) - 6) if len(con) > 6 else "") if con else ""), XONG if trong and not con else THIEU, "Mở Pâtisserie University", k="pu")]


def _app_giao(v, mon, ng):
	chua = [_nhan(mon, s) for s in mon["sizes"] if not s["gia"]]
	_W, r, _sot = _the_web(mon)
	mo_ta = " ".join(((r.mo_ta if r else "") or "").split())
	chep = "\n".join([mon["ten"]] + ["%s: %s" % (s["ngan"], T.tien(s["gia"])) for s in mon["sizes"] if s["gia"]] + ["Thành phần: %s" % _ke(size_mon.tach_thanh_phan(mon["thanh_phan"]))] * bool(mon["thanh_phan"]) + [mo_ta] * bool(mo_ta))
	return [
		_b("Chép tên, size, giá, mô tả", "Giá là giá bán tại tiệm." + (" Chưa có giá: %s." % _ke(chua) if chua else "") + ("" if mo_ta else " Web chưa có mô tả, Marketing viết xong thì chép lại."), THIEU if chua else XEM, "Chép thông tin", k="chep", chu=chep),
		_b("Lấy ảnh món", "" if mon["anh"] else "Món chưa có ảnh, chờ Marketing chụp.", XONG if mon["anh"] else THIEU, "Mở ảnh" if mon["anh"] else "", k="anh", url=mon["anh"]),
		_b("Tạo món trên app GrabMerchant", "Thực đơn, thêm món, dán thông tin, tải ảnh, chọn đúng cửa hàng.", XEM),
		_b("Tạo món trên app Shopee Partner", "Làm như trên GrabFood.", XEM),
		_b("Mở app như khách, tìm tên món", "Thấy món, đúng giá, đúng ảnh ở cả hai app thì bấm Đã xong.", XEM)]


# ------------------------------------------------------------- ba nút có ghi

def _khoa(ma, viec):
	from vagabond import mon_moi as M

	v, t = M._khoa_viec(ma)
	if v.viec not in viec or not t.mon:
		frappe.throw("Việc này không có bước đó. Tải lại màn.")
	return v, t, M.du_lieu(t.mon)


@frappe.whitelist(methods=["POST"])
def dua_web(ma=None):
	"""Đưa mọi mã của món vào trình biên tập web. Quyền và cách ghi của banh_web.dua_len_web; khách chưa thấy gì."""
	from vagabond import mon_moi as M

	_v, t, mon = _khoa(ma, ("anh", "web"))
	W, _r, sot = _the_web(mon)
	W._quyen_dua()
	for m in sot:
		W.dua_len_web(m)
	return M._cho_man(t)


@frappe.whitelist(methods=["POST"])
def luu_an_toan(ma=None, du_lieu=None):
	"""Bếp xác nhận dị ứng, bảo quản, hạn dùng một lần cho mọi mã của món. Không bỏ được nhóm mà công thức đang có."""
	import json

	from vagabond import an_toan_mon as at, mon_moi as M

	v, t, mon = _khoa(ma, ("an_toan",))
	if not M._duoc(v, M._Nguoi())[0]:
		frappe.throw("Phần dị ứng, bảo quản do Bếp xác nhận. Nhờ quản lý Bếp giao việc này cho bạn.", frappe.PermissionError)
	try:
		d = json.loads(du_lieu or "{}")
		x = at.chuan_xac_nhan(d if isinstance(d, dict) else {})
	except ValueError as e:
		frappe.throw(str(e))
	if not (x["di_ung"] and x["moc_han"] and x["han_gio"] and x["bao_quan"]):
		frappe.throw("Chọn đủ nhóm dị ứng, mốc tính hạn, số giờ và cách bảo quản. Món không có nhóm dị ứng nào thì chọn Không có nhóm nào.")
	_dat, suy, _thieu = _dat_an_toan(mon)
	bo = [m for m in suy if m not in x["di_ung"].split(",")]
	if bo:
		ten = {a: b for a, b, _c in at.DI_UNG}
		frappe.throw("Công thức đang có nguyên liệu chứa: %s. Chọn lại nhóm này; nếu nhãn nguyên liệu sai thì sửa nhãn ở Hướng dẫn chế biến." % _ke(ten[m] for m in bo))
	for m in _ma(mon):
		at.ghi_xac_nhan(m, x)
	return M._cho_man(t)


@frappe.whitelist(methods=["POST"])
def soan_bai(ma=None):
	"""Nháp bài giới thiệu món, gắn sẵn mã món. Bài của món đang có thì trả lại bài đó, không tạo bài thứ hai."""
	from vagabond import bai_dang as D

	D._kiem_soan()
	_v, t, mon = _khoa(ma, ("bai_dang",))
	tua = ("Món mới: %s" % mon["ten"])[:140]
	# Hai người cùng bấm: việc đã khoá ở trên, đọc lại bản mới nhất mới thấy bài người kia vừa tạo.
	vua = frappe.db.sql("select name from `tab%s` where tieu_de=%%s and trang_thai!=%%s order by creation desc limit 1 for update" % D.DT, (tua, D.TT_HUY))
	co = vua[0][0] if vua else next((b.name for b in bai_cua_mon(mon)), None)
	if co:
		return {"ma": co}
	doc = frappe.get_doc(D.DT, D.tao()["bai"]["name"])
	doc.tieu_de, doc.tieu_de_tay = tua, 1
	doc.y_chinh = "\n".join(["%s có mặt tại The Vagabond Pâtisserie từ ngày %s." % (mon["ten"], _ngay(t.han))] + (["Thành phần: %s." % _ke(size_mon.tach_thanh_phan(mon["thanh_phan"]))] if mon["thanh_phan"] else [])
		+ ["%s: %s" % (s["ngan"], T.tien(s["gia"])) for s in mon["sizes"] if s["gia"]])
	for m in _ma(mon):
		doc.append("mon", {"mon": m})
	D._luu(doc)
	return {"ma": doc.name}
