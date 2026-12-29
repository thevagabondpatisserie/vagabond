"""So NHAN BANH cua cua hang: bep giao bao nhieu, quay nhan bao nhieu.

Vi sao co tep nay
-----------------
Anh Viet 23/08/2026: moi ngay cua hang D1 phai tu go mot bang Excel roi chup
gui vao nhom Zalo WAREHOUSE. Bang do co hai cot: TON DAU va NHAP SANG, doi
khi them vai dot nua trong ngay. Go tay, chup anh, khong ai tra cuu duoc, va
so nam ngoai he thong.

Vi sao KHONG dung phieu nhap kho that (chot voi anh Viet 23/08/2026)
-------------------------------------------------------------------
Duong "dung chuan" la sinh Stock Entry nhap kho vao Kho D1. Da soi ky roi va
CHUA di duoc, vi ba chuyen:

  1. 20 tren 46 mon nhom Banh nuong chua co gia von. ERPNext v16 chan thang
     khi ghi so: "Valuation Rate for the Item ... is required to do accounting
     entries" (erpnext/stock/stock_ledger.py). Gia von cua banh von sinh ra
     tu chinh lenh san xuat, ma BOM thi chua xong.
  2. Bat co "cho phep gia von bang 0" thi qua duoc, nhung hang vao kho gia 0
     se keo tut gia binh quan va lam gia von xuat kho ve sau sai.
  3. Nang nhat: tiem dang bat hach toan ton kho thuong xuyen, va tai khoan
     doi ung cua nhap kho khong nguon duoc khai la 632 Gia von hang ban. Moi
     phieu nhap banh se ghi No ton kho / Co 632, tuc GIAM gia von hang ban.
     Lam moi ngay thi lai gop tren bao cao phinh ao.

Ly do sau cung la vi sao dung chuan phai di qua lenh san xuat: lenh san xuat
tieu nguyen lieu o mot dau va sinh thanh pham o dau kia, hai ve can nhau.
Nhap kho khong nguon khong co ve tieu nen phai muon tam tu 632.

Nen ban nay ghi so vao SO RIENG cua tiem: khong sinh but toan, khong dung
ton kho ERPNext, khong can gia von, khong cho BOM. D1 bo Excel ngay. Khi BOM
xong va ke toan bat tru kho luc ban, cau truc nay da san sang de sinh phieu
kho that tu chinh cac dong da ghi.

Cach dung so
------------
Mot ban ghi cho MOT NGAY tai MOT DIEM NHAN. Trong do:

  - bang `ton`  : ton dau ngay, moi mon mot dong. Quay dem tay moi sang.
  - bang `dong` : moi LAN nhan mot dong, mang so dot. Bep giao ba dot thi mon
                  do co ba dong, khong cong don, de con soi lai tung dot.

Man hinh gop hai bang lai thanh dung hinh cai Excel cu: mon, ton dau, tung
dot, tong nhan, tong co.

In tem lúc nhận bánh (v1091, anh Việt 27/12/2026)
-------------------------------------------------
Bếp nhiều việc nên không in tem, hộp bánh chỉ có băng keo giấy ghi tay. Anh
chọn: nơi nào nhận bánh thì nơi đó in tem (Sales, D1, NVHTN). Màn điền sẵn món
và số bánh từ Yêu cầu sản xuất cần đúng ngày đó tại đúng kho nhận; người nhận
sửa số nếu lệch rồi bấm một nút, vừa ghi sổ vừa in tem.

Ngày đóng gói là ngày nhận bánh do người nhận chọn, KHÔNG lấy giờ hoàn tất
lệnh sản xuất: đo trên site 27/12, lệnh được tạo và hoàn tất dồn một lúc vào
buổi tối, có mẻ trễ ba ngày.
"""

import frappe
from frappe.utils import cint, getdate, now_datetime

DT = "Vagabond Nhan Banh"
DIEM_MAC_DINH = "Kho D1 - TV"
# Trần tem một lần nhận của một món, chặn gõ nhầm thêm số không.
TRAN_TEM = 500

# Vai duoc ghi so nhan banh. Quay va bep deu phai ghi duoc: bep giao thi bep
# co the ghi ho luc quay dang dong khach.
QUYEN_GHI = {
	"System Manager",
	"Stock User",
	"Stock Manager",
	"Sales User",
	"Sales Manager",
	"Bộ phận đặt hàng",
}

# Goc cay nhom hang duoc phep nhan. Chan de khong ai lo tay nhan nguyen vat
# lieu vao so nay - so nay chi noi chuyen banh thanh pham giao ra quay.
#
# Lay theo GOC CAY chu khong liet ke cung tung nhom con: hom nay duoi "Thanh
# pham Banh" co bay nhom (Banh nuong, Banh lanh, Banh kho, Banh o sinh nhat,
# Hop banh theo mua, Banh Wholesale, Banh nhe), mai kia them nhom moi thi tu
# co mat, khong phai sua code va deploy lai.
GOC_HANG = "Thành phẩm Bánh"


def _quyen():
	if not QUYEN_GHI & set(frappe.get_roles()):
		frappe.throw("Tài khoản của bạn chưa được cấp quyền ghi sổ nhận bánh.")


# --------------------------------------------------------------- phep thuan


# Nhóm bánh đóng hộp nguyên chiếc: mỗi bánh một tem. Nhóm khác là bánh lẻ bày tủ,
# máy gợi ý một tem cho cả khay, người nhận sửa được.
NHOM_MOI_BANH_MOT_TEM = ("Bánh ổ sinh nhật", "Hộp bánh theo mùa", "Bánh Wholesale")


def so_tem_goi_y(nhom, so_banh):
	"""Số tem máy điền sẵn cho một món. THUẦN."""
	so = max(0, cint(so_banh))
	if not so:
		return 0
	return so if nhom in NHOM_MOI_BANH_MOT_TEM else 1


def so_ngay_han(gio, ngay):
	"""Hạn dùng tính bằng số ngày sau ngày đóng gói, None là chưa khai. THUẦN.

	Cùng luật với tem HACCP (tem_lenh.han_dung: có số giờ thì theo giờ, không
	thì theo ngày). Tem hộp chỉ ghi ngày nên phần lẻ giờ làm tròn xuống.
	"""
	import datetime

	from vagabond.tem_lenh import han_dung

	moc = datetime.datetime(2026, 1, 1)
	h = han_dung(moc, gio, ngay)
	return (h - moc).days if h else None


def ghep_cho_nhan(yeu_cau, dong):
	"""Bánh đã yêu cầu mà sổ chưa ghi đủ. THUẦN.

	yeu_cau: [{ma_hang, ten_banh, nhom, so_luong}], dong: bảng của gop_bang.
	Món chưa ghi lần nào thì điền sẵn đủ số yêu cầu. Món đã nhận một phần thì để
	trống: bếp làm thiếu là chuyện thường, điền sẵn phần thiếu thì lần bấm sau
	máy in tem cho bánh không có thật.
	"""
	da = {d["ma_hang"]: cint(d["tong_nhan"]) for d in dong or []}
	ra = []
	for y in yeu_cau or []:
		can, nhan = cint(y.get("so_luong")), da.get(y["ma_hang"], 0)
		if can <= nhan:
			continue
		ra.append(dict(y, so_luong=can, da_nhan=nhan, dien_san=0 if nhan else can))
	return ra


def ma_ngan(ten_kho):
	"""Rut ten kho dai thanh ma ngan de dat ten ban ghi. THUAN.

	"Kho D1 - TV" -> "D1". Bo tien to "Kho " va hau to cong ty " - TV", bo
	dau tieng Viet, roi bo dau cach va ky tu la.

	Vi sao phai BO DAU chu khong chi bo dau cach: ten ban ghi di thang vao
	URL cua Desk va vao cac duong dan bao cao. "NB-TỔNG307-2026-08-23" thi
	trinh duyet ma hoa thanh mot chuoi phan tram dai loang ngoang, khong ai
	doc duoc va khong go tay lai duoc khi can dan cho nhau.
	"""
	import unicodedata

	s = str(ten_kho or "").strip()
	if not s:
		return ""
	if " - " in s:
		s = s.rsplit(" - ", 1)[0]
	if s.lower().startswith("kho "):
		s = s[4:]
	s = unicodedata.normalize("NFD", s)
	s = "".join(c for c in s if unicodedata.category(c) != "Mn")
	s = s.replace("\u0111", "d").replace("\u0110", "D")
	ra = []
	for c in s:
		if c.isascii() and c.isalnum():
			ra.append(c.upper())
	return "".join(ra)[:20] or "KHO"


def dot_ke_tiep(cac_dong):
	"""So dot cho lan nhan sap toi. THUAN.

	Chua co dong nao thi la dot 1. Da co thi lay dot lon nhat cong mot.
	KHONG dem so dong: bep giao mot dot muoi mon la muoi dong nhung van la
	mot dot.
	"""
	lon = 0
	for d in cac_dong or []:
		s = cint((d or {}).get("dot"))
		if s > lon:
			lon = s
	return lon + 1


def gop_bang(cac_ton, cac_dong, nhom=None):
	"""Gop ton dau ngay va cac lan nhan thanh bang mot dong mot mon. THUAN.

	Tra ve (danh sach dong, so dot cao nhat). Moi dong:

	    ma_hang, ten_banh, ton_dau, cac_dot {so dot: so luong}, tong_nhan,
	    tong_co

	tong_co = ton_dau + tong_nhan, tuc so hang quay dang co trong tay hom nay
	truoc khi ban. `nhom` là {mã: nhóm hàng}, để gợi ý số tem cho lần nhận chưa
	khai tem. Day chinh la con so ma cai Excel cu KHONG co: no chi liet
	ke hai cot roi de nguoi doc tu cong nham trong dau.
	"""
	ban, thu_tu, so_dot, nhom = {}, [], 0, nhom or {}

	def _o(ma, ten):
		ma = str(ma or "").strip()
		if not ma:
			return None
		if ma not in ban:
			ban[ma] = {
				"ma_hang": ma,
				"ten_banh": ten or ma,
				"ton_dau": 0,
				"cac_dot": {},
				"tong_nhan": 0,
				"tong_co": 0,
				"so_tem": 0,
				"tem_cho": 0,
				"han_dung": "",
			}
			thu_tu.append(ma)
		elif ten and ban[ma]["ten_banh"] == ma:
			ban[ma]["ten_banh"] = ten
		return ban[ma]

	for t in cac_ton or []:
		t = t or {}
		o = _o(t.get("ma_hang"), t.get("ten_banh"))
		if o is not None:
			o["ton_dau"] += cint(t.get("so_luong"))

	for d in cac_dong or []:
		d = d or {}
		o = _o(d.get("ma_hang"), d.get("ten_banh"))
		if o is None:
			continue
		dot = cint(d.get("dot")) or 1
		if dot > so_dot:
			so_dot = dot
		sl = cint(d.get("so_luong"))
		o["cac_dot"][str(dot)] = cint(o["cac_dot"].get(str(dot))) + sl
		o["tong_nhan"] += sl
		# Lần nhận ghi mà chưa khai số tem thì đếm theo gợi ý, trùng số in_tem sẽ in.
		tem = cint(d.get("so_tem"))
		if not cint(d.get("da_in")):
			tem = tem or so_tem_goi_y(nhom.get(str(d.get("ma_hang") or "").strip()), sl)
			o["tem_cho"] += tem
		o["so_tem"] += tem
		if d.get("han_dung"):
			o["han_dung"] = str(d["han_dung"])

	ra = []
	for ma in thu_tu:
		o = ban[ma]
		o["tong_co"] = o["ton_dau"] + o["tong_nhan"]
		ra.append(o)
	ra.sort(key=lambda x: x["ten_banh"])
	return ra, so_dot


def goi_y_ton_dau(bang_hom_qua):
	"""Tu bang hom qua doan ton dau hom nay, chi de GOI Y. THUAN.

	Tra dict {ma_hang: so}. So nay la ton dau hom qua cong het cac dot nhan
	hom qua, tuc la so hang da co MA CHUA TRU PHAN DA BAN.

	Co tinh KHONG dat thang vao o ton dau: ban ra hien chua tru kho nen phep
	tru khong the tu chay duoc. Quay van phai dem that. Con so nay chi de hien
	mo ben canh o trong, kieu "hom qua co 38, dem duoc bao nhieu?", cho nguoi
	dem co cai moc ma so lech nhieu thi biet duong dem lai.
	"""
	ra = {}
	for d in bang_hom_qua or []:
		d = d or {}
		ma = str(d.get("ma_hang") or "").strip()
		if ma:
			ra[ma] = cint(d.get("tong_co"))
	return ra


# ------------------------------------------------------------ phan cham he


def _ban_ghi(ngay, diem, tao_neu_thieu=0, ghi=0):
	"""Ban ghi so nhan cua mot ngay tai mot diem. None neu chua co va khong tao.

	VI SAO TACH RIENG: bon ham ben duoi deu can dung mot thu, va deu can no
	nem loi giong nhau khi thieu. Gom mot cho de sau nay doi cach dat ten ban
	ghi thi chi sua mot noi. Bai hoc tu mua_vu._doc_mua: bon ham cung goi mot
	ham roi moi ham hieu ket qua mot kieu, ba thang khong ai biet.
	"""
	ng = getdate(ngay) if ngay else getdate()
	kho = str(diem or "").strip() or DIEM_MAC_DINH
	ma = ma_ngan(kho)
	ten = "NB-%s-%s" % (ma, ng)
	if frappe.db.exists(DT, ten):
		# Đường ghi giữ khoá dòng rồi mới đọc: hai người cùng ghi thì người sau
		# đọc được số người trước vừa lưu.
		return frappe.get_doc(DT, ten, for_update=True) if cint(ghi) else frappe.get_doc(DT, ten)
	if not cint(tao_neu_thieu):
		return None
	if not frappe.db.exists("Warehouse", kho):
		frappe.throw("Không có điểm nhận \"%s\" trên hệ thống." % kho)
	doc = frappe.get_doc({
		"doctype": DT, "ngay": str(ng), "diem": kho, "ma_diem": ma,
		"tinh_trang": "Dang nhan",
	})
	try:
		doc.insert(ignore_permissions=True)
	except frappe.DuplicateEntryError:
		# Người khác vừa mở sổ này trước một nhịp: dùng đúng sổ của họ.
		frappe.clear_last_message()
		return frappe.get_doc(DT, ten, for_update=True)
	return doc


def _ten_mon(cac_ma):
	"""Ten hien thi va hinh cua mot loat ma hang."""
	ra = {}
	cac_ma = [m for m in (cac_ma or []) if m]
	if not cac_ma:
		return ra
	for r in frappe.get_all(
		"Item",
		filters={"name": ["in", cac_ma]},
		fields=["name", "item_name", "image", "item_group"],
		limit_page_length=0,
	):
		ra[r["name"]] = {"ten": r.get("item_name") or r["name"], "hinh": r.get("image") or "",
			"nhom": r.get("item_group") or ""}
	return ra


def _yeu_cau_ngay(ngay, kho, cong_ty=None):
	"""Bánh thành phẩm đã gửi Yêu cầu sản xuất, cần đúng ngày và đúng kho nhận."""
	goc = frappe.db.get_value("Item Group", GOC_HANG, ["lft", "rgt"])
	if not goc:
		return []
	tham_doc = {"ngay": getdate(ngay), "kho": kho, "lft": goc[0], "rgt": goc[1], **({"cong_ty": cong_ty} if cong_ty is not None else {})}
	return [
		dict(d, so_luong=cint(d["so_luong"]))
		for d in frappe.db.sql(
			"""select i.item_code as ma_hang, t.item_name as ten_banh, t.item_group as nhom,
				sum(i.stock_qty) as so_luong
			from `tabMaterial Request Item` i
			join `tabMaterial Request` m on m.name = i.parent
			join `tabItem` t on t.name = i.item_code
			join `tabItem Group` g on g.name = t.item_group
			where m.docstatus = 1 and m.material_request_type = 'Manufacture'
				and m.status not in ('Stopped', 'Cancelled')
				and i.schedule_date = %(ngay)s and i.warehouse = %(kho)s
				and g.lft >= %(lft)s and g.rgt <= %(rgt)s""" + (" and m.company = %(cong_ty)s" if cong_ty is not None else "") + """
			group by i.item_code, t.item_name, t.item_group
			order by t.item_group, t.item_name""",
			tham_doc,
			as_dict=True,
		)
	]


def _han_mon(cac_ma):
	"""{mã: số ngày hạn dùng, None là chưa khai} của một loạt món."""
	from vagabond.tem_lenh import truong_doc_duoc

	cac_ma = [m for m in (cac_ma or []) if m]
	if not cac_ma:
		return {}
	return {
		r["name"]: so_ngay_han(r.get("custom_han_dung_gio"), r.get("shelf_life_in_days"))
		for r in frappe.get_all("Item", filters={"name": ["in", cac_ma]},
			fields=truong_doc_duoc(frappe.get_meta("Item").has_field), limit_page_length=0)
	}


def noi_khac(ma, cac_diem, cac_may):
	"""Máy in tem của những điểm nhận khác: [{kho, manh tên máy}]. THUẦN.

	Màn dùng để nhận ra máy tính đang nối máy của điểm nào, rồi mời đổi sang đúng điểm đó.
	"""
	kho = {d["ma"]: d.get("kho_tang") for d in cac_diem if d.get("kho_tang") and d["ma"] != ma}
	return [{"kho": kho[m["diem"]], "manh": m["qz"].strip()} for m in cac_may
		if m.get("bat") and m.get("diem") in kho and "tem" in (m.get("vai_tro") or []) and (m.get("qz") or "").strip()]


def _noi_in(kho):
	"""Điểm bán, khổ tem và máy in tem của kho nhận này."""
	from vagabond import diem_ban, may_in

	cac_diem = diem_ban.ds()
	ma = next((d["ma"] for d in cac_diem if d.get("kho_tang") == kho), "")
	may = may_in.tuyen_qz(ma).get("tem") or []
	return {
		"diem": ma,
		"may_tem": may[0] if may else "",
		"kho_tem": may_in.kho_theo_vai_tro(ma)["tem"],
		"co_may": 1 if may else 0,
		"noi_khac": noi_khac(ma, cac_diem, may_in.ds()),
	}


def _ma_vach(cac_ma):
	"""{mã món: mã vạch nội bộ EAN-13 (200...)} trên hồ sơ Món; món chưa có thì tem bỏ dòng mã vạch."""
	ra = {}
	for r in frappe.get_all("Item Barcode", filters={"parent": ["in", cac_ma], "parenttype": "Item",
			"barcode": ["like", "200%"]}, fields=["parent", "barcode"], order_by="idx asc", limit_page_length=0):
		ra.setdefault(r["parent"], r["barcode"])
	return ra


def _tem_cua(dong):
	"""Nội dung tem của các dòng nhận: tên, số tem, ngày đóng gói, hạn dùng, bảo quản, mã vạch."""
	from vagabond.an_toan_mon import ma_bao_quan
	from vagabond.tem_lenh import an_toan_tem, chu_bao_quan, ean13_svg, hinh_bao_quan

	ma = sorted({d.ma_hang for d in dong})
	co_bq = frappe.get_meta("Item").has_field("custom_dieu_kien_bao_quan")
	bq = {}
	for m in ma:
		cu = frappe.db.get_value("Item", m, "custom_dieu_kien_bao_quan") if co_bq else ""
		moi = an_toan_tem(m)
		if moi.get("_bao_quan_tem"):
			bq[m] = (moi["_bao_quan_tem"], hinh_bao_quan(moi.get("_bao_quan_ma")))
		else:
			bq[m] = (chu_bao_quan(cu), hinh_bao_quan(ma_bao_quan(None, cu)))
	ten, vach = _ten_mon(ma), _ma_vach(ma)
	return [
		{
			"ma_hang": d.ma_hang,
			"ten": (ten.get(d.ma_hang) or {}).get("ten") or d.ten_banh,
			"n": cint(d.so_tem),
			"dong_goi": str(d.ngay_dong_goi or ""),
			"han": str(d.han_dung or ""),
			"bao_quan": bq[d.ma_hang][0],
			"bq_hinh": bq[d.ma_hang][1],
			"ma_vach": vach.get(d.ma_hang) or "",
			"vach": ean13_svg(vach.get(d.ma_hang)),
		}
		for d in dong
	]


def _bang_tho(doc):
	"""Bang da gop cua mot ban ghi, chua gan ten va hinh."""
	if doc is None:
		return [], 0
	ton = [t.as_dict() for t in doc.get("ton") or []]
	dong = [d.as_dict() for d in doc.get("dong") or []]
	tt = _ten_mon(sorted({d["ma_hang"] for d in dong}))
	return gop_bang(ton, dong, {m: t["nhom"] for m, t in tt.items()})


@frappe.whitelist()
def diem_nhan():
	from vagabond.quyen_vao import kiem_doc_o
	from vagabond.ncc import _cong_ty_doc
	kiem_doc_o("NBANH", _quyen)
	return _doc_diem_nhan(cong_ty=_cong_ty_doc() if not QUYEN_GHI & set(frappe.get_roles()) else None)


def _doc_diem_nhan(cong_ty=None):
	"""Cac diem nhan mo ra cho man hinh chon."""
	loc_doc = {"is_group": 0, "disabled": 0, **({"company": cong_ty} if cong_ty is not None else {})}
	ds = frappe.get_all(
		"Warehouse",
		filters=loc_doc,
		fields=["name"],
		order_by="name",
		limit_page_length=0,
	)
	# Kho của điểm bán lên đầu: đó là nơi nhận bánh hằng ngày.
	from vagabond import diem_ban

	dau = [d["kho_tang"] for d in diem_ban.ds(chi_bat=True) if d.get("kho_tang")]
	ten = [x["name"] for x in ds]
	return {"ds": [k for k in dau if k in ten] + [k for k in ten if k not in dau], "mac_dinh": (DIEM_MAC_DINH if cong_ty is None or DIEM_MAC_DINH in ten else (ten[0] if ten else ""))}


@frappe.whitelist()
def bang(ngay=None, diem=None):
	from vagabond.quyen_vao import kiem_doc_o
	from vagabond.ncc import _cong_ty_doc
	kiem_doc_o("NBANH", _quyen)
	return _doc_bang(ngay, diem, cong_ty=_cong_ty_doc() if not QUYEN_GHI & set(frappe.get_roles()) else None)


def _doc_bang(ngay=None, diem=None, cong_ty=None):
	"""Bang nhan banh cua mot ngay: ton dau, tung dot, tong co.

	Chi DOC. Ngay chua co so thi tra bang rong chu khong tao ban ghi - mo man
	de xem khong duoc phep de lai rac trong he.
	"""
	ng = getdate(ngay) if ngay else getdate()
	kho = str(diem or "").strip() or DIEM_MAC_DINH
	if cong_ty is not None:
		from vagabond.tra_ton import _kiem_kho_doc
		_kiem_kho_doc(kho, cong_ty)
	doc = _ban_ghi(ng, kho)
	dong, so_dot = _bang_tho(doc)

	# Goi y ton dau lay tu ngay lien truoc, chi de hien mo canh o trong.
	from frappe.utils import add_days

	hom_qua, _sd = _bang_tho(_ban_ghi(add_days(ng, -1), kho))
	goi_y = goi_y_ton_dau(hom_qua)

	cho = ghep_cho_nhan(_yeu_cau_ngay(ng, kho, cong_ty=cong_ty), dong)
	ma = [d["ma_hang"] for d in dong] + [c["ma_hang"] for c in cho]
	tt = _ten_mon(ma)
	han = _han_mon(ma)
	for c in cho:
		c["hinh"] = (tt.get(c["ma_hang"]) or {}).get("hinh") or ""
		c["han_ngay"] = han.get(c["ma_hang"])
		c["moi_banh_mot_tem"] = 1 if c.get("nhom") in NHOM_MOI_BANH_MOT_TEM else 0
	for d in dong:
		t = tt.get(d["ma_hang"]) or {}
		if t.get("ten"):
			d["ten_banh"] = t["ten"]
		d["hinh"] = t.get("hinh") or ""
		d["nhom"] = t.get("nhom") or ""
		d["goi_y_ton"] = cint(goi_y.get(d["ma_hang"]))

	if cong_ty is not None:
		from vagabond.tra_ton import _url_anh_doc
		for d in dong + cho:
			if d.get("hinh"): d["hinh"] = _url_anh_doc("vagabond.nhan_banh.tai_anh", ma=d["ma_hang"], ngay=str(ng), diem=kho)
	return {
		"ngay": str(ng),
		"diem": kho,
		"co_so": 1 if doc is not None else 0,
		"tinh_trang": (doc.tinh_trang if doc is not None else "Dang nhan"),
		"so_dot": so_dot,
		"dot_moi": dot_ke_tiep([x.as_dict() for x in (doc.get("dong") or [])] if doc else []),
		"dong": dong,
		"cho": cho,
		"noi_in": {} if cong_ty is not None else _noi_in(kho),
		**({"chi_doc": 1} if cong_ty is not None else {}),
		"ghi_chu": (doc.ghi_chu or "" if doc is not None and cong_ty is None else ""),
	}


@frappe.whitelist()
def tim_mon(tu_khoa="", diem=None):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("NBANH", lambda: None)
	_quyen()
	return _doc_tim_mon(tu_khoa, diem)


def _doc_tim_mon(tu_khoa="", diem=None, cong_ty=None):
	"""Tim mon de them vao so. Chi trong cay hang duoc phep nhan."""
	q = str(tu_khoa or "").strip()
	nhom = frappe.get_all(
		"Item Group",
		filters={"name": GOC_HANG},
		fields=["lft", "rgt"],
		limit_page_length=1,
	)
	loc = {"disabled": 0, "is_stock_item": 1}
	if nhom:
		con = frappe.get_all(
			"Item Group",
			filters={"lft": [">=", nhom[0]["lft"]], "rgt": ["<=", nhom[0]["rgt"]], "is_group": 0},
			fields=["name"],
			limit_page_length=0,
		)
		loc["item_group"] = ["in", [c["name"] for c in con]] if con else ["in", [GOC_HANG]]
	from vagabond import tim_kiem

	ds = frappe.get_all(
		"Item",
		filters=tim_kiem.them_loc(loc, "Item", q, ["name", "item_name"]),
		fields=["name", "item_name", "image", "item_group"],
		order_by="item_name",
		limit_page_length=60,
	)
	if cong_ty is not None:
		for d in ds: d["image"] = ""
	return {"ds": ds}


@frappe.whitelist()
def mon_hay_nhan(diem=None, so_ngay=30):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("NBANH", lambda: None)
	_quyen()
	return _doc_mon_hay_nhan(diem, so_ngay)


def _doc_mon_hay_nhan(diem=None, so_ngay=30, cong_ty=None):
	"""Mon da tung nhan gan day, de man hinh bay san khoi phai tim tung mon."""
	from frappe.utils import add_days

	kho = str(diem or "").strip() or DIEM_MAC_DINH
	if cong_ty is not None:
		from vagabond.tra_ton import _kiem_kho_doc
		_kiem_kho_doc(kho, cong_ty)
	tu = add_days(getdate(), -max(1, cint(so_ngay)))
	cha = frappe.get_all(
		DT,
		filters={"diem": kho, "ngay": [">=", str(tu)]},
		fields=["name"],
		limit_page_length=0,
	)
	if not cha:
		return {"ds": []}
	dem = {}
	for r in frappe.get_all(
		"Vagabond Nhan Banh Dong",
		filters={"parent": ["in", [c["name"] for c in cha]]},
		fields=["ma_hang"],
		limit_page_length=0,
	):
		ma = r.get("ma_hang")
		if ma:
			dem[ma] = dem.get(ma, 0) + 1
	tt = _ten_mon(list(dem.keys()))
	ds = [
		{
			"ma_hang": m,
			"ten_banh": (tt.get(m) or {}).get("ten") or m,
			"hinh": (tt.get(m) or {}).get("hinh") or "",
			"so_lan": n,
		}
		for m, n in dem.items()
	]
	ds.sort(key=lambda x: (-x["so_lan"], x["ten_banh"]))
	if cong_ty is not None:
		from vagabond.tra_ton import _url_anh_doc
		for d in ds:
			if d.get("hinh"): d["hinh"] = _url_anh_doc("vagabond.nhan_banh.tai_anh", ma=d["ma_hang"], diem=kho)
	return {"ds": ds[:80]}


def _bao_kiem_banh(doc):
	"""v1200: số vừa ghi tự vào đợt nhập ở Kiểm bánh của quầy nhận. Hỏng không làm hỏng sổ nhận."""
	from vagabond import kiem_cuoi_ngay

	kiem_cuoi_ngay.sau_nhan(doc.ngay, doc.diem)


def _chan_da_chot(doc):
	if doc is not None and doc.tinh_trang == "Da chot":
		frappe.throw(
			"Sổ ngày %s đã chốt rồi, không sửa được nữa. Cần sửa thì mở lại sổ trước."
			% doc.ngay
		)


@frappe.whitelist()
def ghi_nhan(ngay=None, diem=None, dot=0, cac_dong=None, ghi_chu="", ngay_dong_goi=None, da_in=0):
	"""Ghi mot LAN nhan: nhieu mon cung mot dot.

	Mỗi dòng gửi kèm `so_tem` thì có tem, hạn dùng chốt ngay lúc nhận. Dòng gửi
	`da_nhan` (số đã nhận màn đang thấy) mà sổ đã khác thì dừng cả lần ghi: người
	khác vừa ghi món đó, ghi tiếp là nhân đôi. `da_in` = 1 khi màn in tem luôn.

	cac_dong: list dict {ma_hang, so_luong}. So 0 hoac am thi bo qua chu khong
	nem loi - nguoi go de mot o trong roi bam luu la chuyen binh thuong.
	"""
	_quyen()
	if isinstance(cac_dong, str):
		import json

		cac_dong = json.loads(cac_dong or "[]")
	cac_dong = [d for d in (cac_dong or []) if cint((d or {}).get("so_luong")) > 0]
	if not cac_dong:
		frappe.throw("Chưa nhập số lượng nào. Vui lòng điền số cho ít nhất một món.")

	doc = _ban_ghi(ngay, diem, tao_neu_thieu=1, ghi=1)
	_chan_da_chot(doc)
	dang_co = {}
	for x in doc.get("dong") or []:
		dang_co[x.ma_hang] = dang_co.get(x.ma_hang, 0) + cint(x.so_luong)
	for d in cac_dong:
		if d.get("da_nhan") is not None and cint(d["da_nhan"]) != dang_co.get(str(d.get("ma_hang") or "").strip(), 0):
			frappe.throw("Có người vừa ghi nhận bánh ở điểm này. Bấm tải lại để xem số mới rồi ghi tiếp.")
	so_dot = cint(dot) or dot_ke_tiep([x.as_dict() for x in (doc.get("dong") or [])])
	goi = getdate(ngay_dong_goi) if ngay_dong_goi else getdate(doc.ngay)
	han = _han_mon([str(d.get("ma_hang") or "").strip() for d in cac_dong])
	moi = []
	gio = now_datetime().strftime("%H:%M:%S")
	nguoi = frappe.session.user
	tt = _ten_mon([str((d or {}).get("ma_hang") or "").strip() for d in cac_dong])

	for d in cac_dong:
		ma = str(d.get("ma_hang") or "").strip()
		if not ma:
			continue
		so_tem = min(TRAN_TEM, max(0, cint(d.get("so_tem"))))
		moi.append(doc.append(
			"dong",
			{
				"ma_hang": ma,
				"ten_banh": (tt.get(ma) or {}).get("ten") or ma,
				"so_luong": cint(d.get("so_luong")),
				"dot": so_dot,
				"gio": gio,
				"nguoi_nhan": nguoi,
				"ghi_chu": str(d.get("ghi_chu") or "").strip(),
				"so_tem": so_tem,
				# Khai rõ 0 tem là món không cần tem, đừng nhắc in nữa.
				"da_in": 1 if cint(da_in) or (d.get("so_tem") is not None and not so_tem) else 0,
				"ngay_dong_goi": goi if so_tem else None,
				"han_dung": _cong_ngay(goi, han.get(ma)) if so_tem else None,
			},
		))
	if str(ghi_chu or "").strip():
		doc.ghi_chu = str(ghi_chu).strip()
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	_bao_kiem_banh(doc)
	return dict(_doc_bang(doc.ngay, doc.diem), tem=_tem_cua([x for x in moi if cint(x.so_tem)]))


def _cong_ngay(ngay, so_ngay):
	from frappe.utils import add_days

	return None if so_ngay is None else add_days(ngay, so_ngay)


@frappe.whitelist()
def in_tem(ngay=None, diem=None, cac_ma=None, ngay_dong_goi=None, in_lai=0):
	"""Tem của các món đã nhận trong ngày.

	in_lai = 0: in tem đang chờ, trả đúng phần đó rồi đánh dấu đã in. Máy khác vừa
	in mất thì báo, không tự chuyển thành in lại cả món. Lần nhận ghi mà chưa khai
	tem thì chốt số tem và ngày ngay lúc này.
	in_lai = 1: trả lại tem đã in, không đổi sổ. Lần nhận người ta chọn 0 tem thì
	giữ 0; cả món đều 0 tem mà vẫn bấm in lại thì in theo số gợi ý, cũng không lưu.
	Số bánh đã nhận giữ nguyên, nên sổ đã chốt vẫn in được.
	"""
	_quyen()
	if isinstance(cac_ma, str):
		import json

		cac_ma = json.loads(cac_ma or "[]")
	cac_ma = {str(m or "").strip() for m in cac_ma or []}
	doc = _ban_ghi(ngay, diem, ghi=1)
	dong = [x for x in (doc.get("dong") or [] if doc else []) if x.ma_hang in cac_ma and cint(x.so_luong) > 0]
	if not dong:
		frappe.throw("Chưa nhận món nào để in tem.")
	lai = cint(in_lai)
	in_ra = [x for x in dong if bool(cint(x.da_in)) == bool(lai)]
	if not in_ra:
		frappe.throw("Món này còn tem chưa in lần nào. Tải lại màn rồi bấm In tem." if lai else
			"Tem các món này vừa được in ở máy khác. Tải lại màn để xem; cần in thêm thì bấm In lại.")
	co_tem = {x.ma_hang for x in in_ra if cint(x.so_tem)}
	thieu = [x for x in in_ra if not cint(x.so_tem) and not (lai and x.ma_hang in co_tem)]
	ma = sorted({x.ma_hang for x in thieu})
	tt, han = _ten_mon(ma), _han_mon(ma)
	goi = getdate(ngay_dong_goi) if ngay_dong_goi else getdate(doc.ngay)
	for x in thieu:
		x.so_tem = min(TRAN_TEM, so_tem_goi_y((tt.get(x.ma_hang) or {}).get("nhom"), x.so_luong))
		x.ngay_dong_goi = goi
		x.han_dung = _cong_ngay(goi, han.get(x.ma_hang))
	if not lai:
		for x in in_ra:
			x.da_in = 1
		doc.save(ignore_permissions=True)
		frappe.db.commit()
	return dict(_doc_bang(doc.ngay, doc.diem), tem=_tem_cua([x for x in in_ra if cint(x.so_tem)]))


@frappe.whitelist()
def sua_so(ngay=None, diem=None, ma_hang=None, dot=0, so_luong=0):
	"""Sua so cua mot mon trong mot dot. So 0 thi xoa dong do.

	DAT LAI chu khong cong don: nguoi go dang nhin thay con so cu tren man
	hinh va go de LAY con so do.
	"""
	_quyen()
	doc = _ban_ghi(ngay, diem, ghi=1)
	if doc is None:
		frappe.throw("Ngày này chưa có sổ nhận nào để sửa.")
	_chan_da_chot(doc)
	ma = str(ma_hang or "").strip()
	so_dot = cint(dot) or 1
	so = max(0, cint(so_luong))

	con, thay = [], False
	for x in doc.get("dong") or []:
		tem = {k: x.get(k) for k in ("so_tem", "da_in", "ngay_dong_goi", "han_dung")}
		if x.ma_hang == ma and cint(x.dot) == so_dot:
			if thay or so <= 0:
				continue
			thay = True
			# Mỗi bánh một tem thì số tem đi theo số bánh vừa sửa.
			if cint(x.so_tem) and cint(x.so_tem) == cint(x.so_luong):
				tem["so_tem"] = min(TRAN_TEM, so)
			con.append(dict(tem, **{
				"ma_hang": x.ma_hang, "ten_banh": x.ten_banh, "so_luong": so,
				"dot": so_dot, "gio": x.gio, "nguoi_nhan": frappe.session.user,
				"ghi_chu": x.ghi_chu,
			}))
		else:
			con.append(dict(tem, **{
				"ma_hang": x.ma_hang, "ten_banh": x.ten_banh, "so_luong": x.so_luong,
				"dot": x.dot, "gio": x.gio, "nguoi_nhan": x.nguoi_nhan,
				"ghi_chu": x.ghi_chu,
			}))
	if not thay and so > 0:
		tt = _ten_mon([ma])
		con.append({
			"ma_hang": ma, "ten_banh": (tt.get(ma) or {}).get("ten") or ma,
			"so_luong": so, "dot": so_dot,
			"gio": now_datetime().strftime("%H:%M:%S"),
			"nguoi_nhan": frappe.session.user, "ghi_chu": "",
		})
	doc.set("dong", [])
	for x in con:
		doc.append("dong", x)
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	_bao_kiem_banh(doc)
	return _doc_bang(doc.ngay, doc.diem)


@frappe.whitelist()
def dat_ton_dau(ngay=None, diem=None, ma_hang=None, so_luong=0):
	"""Go so ton dau ngay cua mot mon. DAT LAI, khong cong don."""
	_quyen()
	doc = _ban_ghi(ngay, diem, tao_neu_thieu=1, ghi=1)
	_chan_da_chot(doc)
	ma = str(ma_hang or "").strip()
	if not ma:
		frappe.throw("Chưa chọn mã hàng.")
	so = max(0, cint(so_luong))

	con, thay = [], False
	for x in doc.get("ton") or []:
		if x.ma_hang == ma:
			if thay or so <= 0:
				continue
			thay = True
			con.append({"ma_hang": ma, "ten_banh": x.ten_banh, "so_luong": so})
		else:
			con.append({"ma_hang": x.ma_hang, "ten_banh": x.ten_banh, "so_luong": x.so_luong})
	if not thay and so > 0:
		tt = _ten_mon([ma])
		con.append({
			"ma_hang": ma, "ten_banh": (tt.get(ma) or {}).get("ten") or ma, "so_luong": so,
		})
	doc.set("ton", [])
	for x in con:
		doc.append("ton", x)
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	return _doc_bang(doc.ngay, doc.diem)


@frappe.whitelist()
def xoa_mon(ngay=None, diem=None, ma_hang=None):
	"""Go han mot mon khoi so cua ngay: ca ton dau lan moi dot da nhan."""
	_quyen()
	doc = _ban_ghi(ngay, diem, ghi=1)
	if doc is None:
		frappe.throw("Ngày này chưa có sổ nhận nào để sửa.")
	_chan_da_chot(doc)
	ma = str(ma_hang or "").strip()
	for bang_con in ("ton", "dong"):
		con = [x for x in (doc.get(bang_con) or []) if x.ma_hang != ma]
		giu = [x.as_dict() for x in con]
		doc.set(bang_con, [])
		for x in giu:
			x.pop("name", None)
			x.pop("parent", None)
			x.pop("parentfield", None)
			x.pop("parenttype", None)
			doc.append(bang_con, x)
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	_bao_kiem_banh(doc)
	return _doc_bang(doc.ngay, doc.diem)


@frappe.whitelist()
def chot_ngay(ngay=None, diem=None, mo_lai=0):
	"""Chot so cua ngay, hoac mo lai de sua.

	Chot roi thi khong ai sua duoc nua, de con so gui di khong doi sau lung
	nguoi da doc. Mo lai duoc, nhung phai bam co y.
	"""
	_quyen()
	doc = _ban_ghi(ngay, diem, ghi=1)
	if doc is None:
		frappe.throw("Ngày này chưa có sổ nhận nào để chốt.")
	if cint(mo_lai):
		doc.tinh_trang = "Dang nhan"
		doc.chot_luc = None
		doc.chot_boi = ""
	else:
		doc.tinh_trang = "Da chot"
		doc.chot_luc = now_datetime()
		doc.chot_boi = frappe.session.user
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	return _doc_bang(doc.ngay, doc.diem)


@frappe.whitelist()
def tai_anh(ma, diem, ngay=None):
	from vagabond.quyen_vao import kiem_doc_o
	from vagabond.ncc import _cong_ty_doc
	from vagabond.tra_ton import _tai_anh_mon
	kiem_doc_o("NBANH", _quyen)
	ct = None if QUYEN_GHI & set(frappe.get_roles()) else _cong_ty_doc()
	if ngay:
		bang = _doc_bang(ngay, diem, cong_ty=ct)
		dong = bang["dong"] + bang["cho"]
	else:
		dong = _doc_mon_hay_nhan(diem, cong_ty=ct)["ds"]
	if ma not in {d["ma_hang"] for d in dong}:
		frappe.throw("Món không có trong sổ nhận đang xem.", frappe.PermissionError)
	return _tai_anh_mon(ma)
