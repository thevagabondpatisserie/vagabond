"""Xuat kho: xuat huy va xuat dieu chuyen noi bo (anh Viet dat ngay 03/08/2026).

Hai nghiep vu, hai luat khac nhau vi rui ro khac nhau:

1. XUẤT HUỶ: hàng rời khỏi công ty, giá trị mất thật. Tới 29/12/2026 phiếu phải chờ quản lý kho
   ghi sổ, và 125 phiếu kẹt từ tháng 10 vì nhiều kho không có ai được ghi. Anh Việt chọn
   29/12/2026 "Phiếu nào cũng ghi ngay": lập xong là trừ kho, giám đốc nhận bảng hàng huỷ mỗi
   tuần (tin_tai_chinh.soan_huy). Cửa ghi_so_xuat_huy chỉ còn cho phiếu nháp lập trước đó.

2. XUAT DIEU CHUYEN NOI BO - hang chi doi kho, tong tai san khong doi, va kho
   nhan con phai dem lai luc nhan. Nen cho ghi so ngay de bep khong phai cho
   quan ly moi giao duoc banh.

Ca hai deu de xuong Stock Entry chuan cua ERPNext (Material Issue /
Material Transfer) chu khong de ra doctype rieng, de bao cao ton kho, gia von
va so ke toan cua ERPNext van dung nguyen.
"""

import json
import re
import unicodedata

import frappe
from frappe.utils import add_days, cint, flt, nowdate

from vagabond import chung_tu
from vagabond.chong_gui_hai import mot_lan

# Ai duoc tao phieu xuat.
VAI_XUAT = {
	"System Manager",
	"Stock Manager",
	"Stock User",
	"Kiểm kê viên",
	"Bộ phận đặt hàng",
	"Manufacturing User",
}

# Ai duoc ghi so phieu xuat huy.
VAI_DUYET = {"System Manager", "Stock Manager"}

# Ly do huy - de o day de sua mot cho la app doi theo.
LY_DO_HUY = [
	"Hỏng, vỡ trong quá trình làm",
	"Hết hạn sử dụng",
	"Không đạt chất lượng",
	"Mẫu thử, nếm, chụp hình",
	"Bánh trưng bày hết ngày",
	"Thất thoát chưa rõ nguyên nhân",
	"Khác",
]

LOAI = {
	"huy": "Material Issue",
	"chuyen": "Material Transfer",
}

# O `vgb_muc_dich_xuat` tren Stock Entry duoc NHIEU man dung chung, vi ca
# ba man Xuat huy, Xuat dung noi bo va Xuat kho phuc vu ban hang deu de ra
# Material Issue. Ma cua tung man phai nam o MOT cho de khong man nao loc
# nham phieu cua man kia.
#
# Ngay 02/09/2026 man Xuat dung noi bo tung loc kieu "o nay co gia tri",
# va neu them mot man thu ba ma giu cach loc do thi danh sach cua no keo
# luon phieu cua man moi sang. Nen tu 16/09/2026 moi man loc DUNG ma cua
# minh.
MA_PHUC_VU_BAN = "phuc_vu_ban"


def chon_tai_khoan(ds, uu_tien):
	"""Chon tai khoan theo day uu tien, KHOP CHINH XAC truoc. THUAN.

	`ds` la danh sach dict co `name` va `account_number`; `uu_tien` la day
	ma so, vi du ("632", "621"). Tra ve ten tai khoan, hoac None.

	VI SAO KHONG DUNG startswith - Codex bat tren PR #341, 17/09/2026
	--------------------------------------------------------------------
	Ban dau so bang `account_number.startswith(so)`. Voi so "632", neu la
	"632 - Gia von hang ban" vang mat ma "6328 - Hao hut" co, thi 6328 khop
	NGAY va phep tim dung lai o do, khong bao gio tut ve muc uu tien ke.
	Ket qua: nguyen lieu pha che vao thang tai khoan hao hut. Ma thu tu
	`frappe.get_all` tra ve khong co bao dam, nen cung mot site co hom
	dung hom sai.

	Nay moi muc uu tien chi nhan HAI cach khop:
	  1. `account_number` bang dung ma so, hoac
	  2. ten tai khoan bat dau bang "<ma so> " (ma so roi mot dau cach),
	     tuc la khuon "632 - Gia von hang ban - TV" cua tiem.
	Het day ma khong khop thi tra None de nguoi goi tu quyet duong lui.
	"""
	for so in uu_tien or ():
		so = str(so or "").strip()
		if not so:
			continue
		for a in ds or []:
			if str(a.get("account_number") or "").strip() == so:
				return a["name"]
		for a in ds or []:
			if str(a.get("name") or "").startswith(so + " "):
				return a["name"]
	return None


def _duoc_xuat():
	if not VAI_XUAT & set(frappe.get_roles()):
		frappe.throw("Tài khoản của bạn chưa được cấp quyền xuất kho.")


def duoc_duyet():
	return bool(VAI_DUYET & set(frappe.get_roles()))


def _cong_ty():
	"""Cong ty dang dung, uu tien cong ty mac dinh cua phien lam viec."""
	ten = frappe.defaults.get_user_default("Company")
	if ten:
		return ten
	ds = frappe.get_all("Company", pluck="name", limit_page_length=2)
	return ds[0] if ds else None


def anh_theo_ma(ds_ma):
	"""Anh cua tung mon, {ma: url}. Mon khong co anh thi khong co khoa.

	Nguyen tac thiet ke 03/09/2026: cho nao hien ten mon la co anh mon. Doc
	mot lan cho ca phieu, khong hoi tung dong.
	"""
	ma = sorted({m for m in (ds_ma or []) if m})
	if not ma:
		return {}
	ra = {}
	for r in frappe.get_all("Item", filters={"name": ["in", ma]}, fields=["name", "image"]):
		if r.image:
			ra[r.name] = r.image
	return ra


def _kho_that(cong_ty):
	"""Kho la vi tri that (khong phai nhom), thuoc cong ty dang dung."""
	return frappe.get_all(
		"Warehouse",
		filters={"is_group": 0, "disabled": 0, "company": cong_ty},
		fields=["name", "warehouse_name"],
		order_by="name",
		limit_page_length=0,
	)


@frappe.whitelist()
def khoi_dong(cua=None):
	from vagabond.quyen_vao import kiem_doc_o
	if cua == "huy":
		kiem_doc_o("XKH", _duoc_xuat)
	elif cua == "chuyen":
		kiem_doc_o("XKD", _duoc_xuat)
	else:
		_duoc_xuat()
	ct = _cong_ty_doc_them()
	ra = _doc_khoi_dong(cong_ty=ct)
	return _che_doc_kho(ra) if ct is not None else ra


def _doc_khoi_dong(cong_ty=None):
	"""Moi thu app can de mo man xuat kho, goi mot lan.

	Gom vao mot endpoint vi vai Kiem ke vien / Shipper khong co quyen doc
	Warehouse qua API chuan - bai hoc tu vu app shipper treo dong ho cat.
	"""
	ct = _cong_ty() if cong_ty is None else cong_ty
	return {
		"cong_ty": ct,
		"kho": _kho_that(ct),
		"ly_do": LY_DO_HUY,
		"duoc_duyet": 1 if duoc_duyet() else 0,
		"toi": frappe.session.user,
	}


# Bao nhieu ma keo ve mot luot truoc khi loc trong Python. Kho cua tiem
# khong bao gio co toi ngan nay ma con ton, nen day la luoi chan cho truong
# hop bat thuong chu khong phai muc cat binh thuong.
TRAN_KEO = 4000


def _bo_dau(t):
	"""Bo dau tieng Viet va ha thuong. Ham THUAN, kiem thu duoc khong can site."""
	t = unicodedata.normalize("NFD", str(t or ""))
	t = "".join(c for c in t if unicodedata.category(c) != "Mn")
	return t.replace("\u0111", "d").replace("\u0110", "d").lower()


def _khop(hang, tu):
	"""Mot dong co khop het cac tu da go khong.

	Moi TU phai co mat, o ma hoac o ten, khong can dung thu tu. Nho vay
	"o roman" tim ra "Banh O Roman De La Rose", ma "roman o" cung ra.

	So bang ban DA BO DAU ca hai phia. Ly do that: kho hang go tren may tinh
	o quay thuong go khong dau, ma phep `like` cua co so du lieu thi "banh o"
	KHONG khop "Bánh Ổ" - hai chuoi do khac nhau tung ky tu. Sales go "banh
	o" ra rong, nhin danh sach mac dinh khong thay banh o dau, va ket luan
	la he thong thieu ma.
	"""
	# v583: mot nguon cho moi o tim (tim_kiem.py), cung luat tu ngan o day.
	from vagabond import tim_kiem

	return tim_kiem.khop([hang.get("ma"), hang.get("ten"), hang.get("hang")], " ".join(tu))


def _diem_khop(hang, tu_khoa_sach):
	"""Do gan: khop cang sat cang dung truoc. So NHO la dung truoc.

	Vi sao phai xep hang thay vi cu theo van chu cai: danh sach bi cat bot o
	`gioi_han`, nen thu tu quyet dinh cai gi bi cat. Xep theo van chu cai ma
	cat thi ma go dung y het van co the bi cat mat, con mot ma chi trung mot
	chu lai duoc giu.
	"""
	ma = _bo_dau(hang.get("ma"))
	ten = _bo_dau(hang.get("ten"))
	if not tu_khoa_sach:
		return 9
	if ma == tu_khoa_sach or ten == tu_khoa_sach:
		return 0
	if ma.startswith(tu_khoa_sach):
		return 1
	if ten.startswith(tu_khoa_sach):
		return 2
	if tu_khoa_sach in ma:
		return 3
	return 4


@frappe.whitelist()
def tim_hang(kho=None, tu_khoa=None, gioi_han=200):
	"""Cac ma dang CON TON trong kho do, loc theo tu khoa.

	Chi liet ke ma con ton that: xuat mon khong co ton la chac chan sai, chan
	tu day cho nhan vien khoi mat cong dien roi bi bao loi luc ghi so.

	BA CHO DA SUA NGAY 26/08/2026, sau khi Sales bao *"ben xuat huy dang bi
	thieu ma cac san pham nhu banh o, banh nuong"*:

	  1. TRAN CU LA 60 DONG, XEP THEO VAN CHU CAI. Kho banh cua tiem co hon
	     sau chuc ma con ton, va ten ma nao cung bat dau bang chu "Banh".
	     Sau chuc dong dau tien la het sach Croissant, con Banh O va Banh
	     Nuong nam qua khoi vach cat nen khong bao gio hien ra. Khong phai
	     thieu ma, ma la bi cat. Nay tran la 200 va man hinh noi ro khi
	     danh sach bi cat.
	  2. TIM CO PHAN BIET DAU. Phep `like` cua co so du lieu coi "banh o" va
	     "Bánh Ổ" la hai chuoi khac nhau. Nay so bang ban da bo dau ca hai
	     phia, va tach tung tu nen khong can go dung thu tu.
	  3. XEP HANG. Danh sach bi cat thi thu tu quyet dinh cai gi bi cat, nen
	     ma khop sat nhat phai dung truoc.

	Loc trong Python chu khong trong cau lenh SQL vi phep bo dau tieng Viet
	khong co san trong co so du lieu, va vi so ma con ton trong mot kho la
	con so nho - vai tram - nen keo ve roi loc la re.
	"""
	_duoc_xuat()
	if not kho:
		return []
	tu_khoa = (tu_khoa or "").strip()
	tho = frappe.db.sql(
		"""
		select b.item_code as ma, i.item_name as ten, i.item_group as nhom,
		       i.stock_uom as dvt, b.actual_qty as ton,
		       b.stock_value / nullif(b.actual_qty, 0) as gia_von
		from `tabBin` b
		join `tabItem` i on i.name = b.item_code
		where b.warehouse = %(kho)s and b.actual_qty > 0 and i.disabled = 0
		order by i.item_name
		limit %(tran)s
		""",
		{"kho": kho, "tran": TRAN_KEO},
		as_dict=True,
	)
	if tu_khoa:
		from vagabond import tim_kiem

		hang = tim_kiem.hang_cua_mon()
		for d in tho:
			d["hang"] = hang.get(d["ma"]) or ""
	return loc_va_xep(tho, tu_khoa, gioi_han)


def loc_va_xep(tho, tu_khoa, gioi_han=200):
	"""Phep THUAN: vao la danh sach dong, ra la danh sach da loc va xep.

	Tach rieng khoi `tim_hang` de bo kiem thu tang khung do duoc ma khong
	can co so du lieu - dung cach ca repo nay van lam.
	"""
	sach = _bo_dau(tu_khoa)
	tu = [t for t in sach.split() if t]
	ra = [d for d in tho if not tu or _khop(d, tu)]
	ra.sort(key=lambda d: (_diem_khop(d, sach), str(d.get("ten") or "")))
	gh = int(gioi_han or 200)
	return ra[:gh] if gh > 0 else ra


def _doc_dong(dong):
	"""Doc danh sach dong tu app, chan cac loi de thay truoc khi ghi so."""
	if isinstance(dong, str):
		dong = json.loads(dong or "[]")
	sach = []
	for d in dong or []:
		ma = (d.get("ma") or d.get("item_code") or "").strip()
		sl = flt(d.get("sl") or d.get("qty"))
		if not ma or sl <= 0:
			continue
		sach.append({"ma": ma, "sl": sl, "ghi_chu": (d.get("ghi_chu") or "").strip()})
	if not sach:
		frappe.throw("Phiếu chưa có dòng hàng nào có số lượng lớn hơn 0.")
	return sach


def _chan_qua_ton(kho, sach):
	"""Khong cho xuat qua ton dang co - he thong dang chan ton am.

	Cộng các dòng cùng món trước khi so: từng dòng đủ tồn mà cộng lại vượt tồn thì phiếu
	nháp lưu được rồi kẹt lúc ghi sổ."""
	thieu, tong = [], {}
	for d in sach:
		tong[d["ma"]] = tong.get(d["ma"], 0.0) + flt(d["sl"])
	for ma, sl in tong.items():
		ton = flt(
			frappe.db.get_value("Bin", {"item_code": ma, "warehouse": kho}, "actual_qty")
		)
		if sl > ton + 0.0001:
			thieu.append("%s (tồn %s, xuất %s)" % (ma, ton, sl))
	if thieu:
		frappe.throw("Số lượng xuất vượt quá tồn kho: " + "; ".join(thieu))


def _phieu_moi(loai, cong_ty):
	doc = frappe.new_doc("Stock Entry")
	doc.stock_entry_type = LOAI[loai]
	doc.purpose = LOAI[loai]
	doc.company = cong_ty
	doc.posting_date = nowdate()
	doc.set_posting_time = 0
	return doc


# Uu tien tai khoan nao khi ghi gia tri hang huy. Theo che do ke toan Viet Nam,
# hao hut trong dinh muc tinh vao gia von hang ban (632); ngoai dinh muc thi
# ke toan chuyen tay sang 811. Site co ca 632 va 6328 (chenh lech ton kho), phep tim theo dau ma nen
# truoc v1172 ra so nao la do thu tu bang; moi phieu huy tu truoc toi nay deu vao 6328, giu dung so do.
UU_TIEN_TK = ("6328", "632", "811", "6278", "642")


def _tk_chi_phi(cong_ty):
	"""Tai khoan ghi gia tri hang huy.

	KHONG duoc lay tai khoan mac dinh cua cong ty: cau hinh hien tai dang tro
	'TK chenh lech' vao 152 (tai khoan loai kho), ERPNext chan thang - bao
	'TK chenh lech khong duoc la TK loai kho'. Nen phai tu chon mot tai khoan
	chi phi that.
	"""
	ds = frappe.get_all(
		"Account",
		filters={
			"company": cong_ty,
			"is_group": 0,
			"root_type": "Expense",
			"account_type": ["not in", ["Stock", "Stock Adjustment"]],
		},
		fields=["name", "account_number"],
		limit_page_length=0,
	)
	for so in UU_TIEN_TK:
		for a in ds:
			if (a.get("account_number") or "").startswith(so) or a["name"].startswith(so):
				return a["name"]
	if ds:
		return ds[0]["name"]
	frappe.throw("Chưa có tài khoản chi phí nào để ghi giá trị hàng huỷ, nhờ kế toán khai thêm.")


@frappe.whitelist()
@mot_lan("Stock Entry")
def luu_xuat_huy(kho=None, ly_do=None, ghi_chu=None, dong=None, anh=None):
	"""Lập phiếu xuất huỷ và ghi sổ ngay, tồn trừ cùng lúc (anh Việt chọn 29/12/2026).

	Ghi sổ hỏng thì cả phiếu lùi, không để lại bản nháp: giống lập phiếu điều chuyển."""
	_duoc_xuat()
	if not kho:
		frappe.throw("Chưa chọn kho xuất.")
	if not ly_do:
		frappe.throw("Chưa chọn lý do huỷ.")
	sach = _doc_dong(dong)
	_chan_qua_ton(kho, sach)

	ct = _cong_ty()
	doc = _phieu_moi("huy", ct)
	doc.from_warehouse = kho
	doc.vgb_ly_do_huy = ly_do
	if anh:
		doc.vgb_anh_xuat = anh
	doc.remarks = "Xuất huỷ - %s%s" % (ly_do, (". " + ghi_chu) if ghi_chu else "")
	tk = _tk_chi_phi(ct)
	for d in sach:
		doc.append(
			"items",
			{
				"item_code": d["ma"],
				"qty": d["sl"],
				"s_warehouse": kho,
				"expense_account": tk,
			},
		)
	doc.flags.ignore_permissions = True
	doc.flags.vgb_ghi_ngay = 1  # tin_kho: không nhắc "chờ ghi sổ" cho phiếu ghi luôn
	doc.insert(ignore_permissions=True)
	doc.submit()
	frappe.db.commit()
	return {"ok": 1, "name": doc.name, "trang_thai": "Đã ghi sổ"}


@frappe.whitelist()
def go_anh_xuat_huy(name=None):
	"""Go anh dinh nham khoi phieu xuat huy con ban nhap. KHONG xoa tep.

	Anh Viet 24/08/2026 yeu cau moi hinh thu nho phai co nut X. Man nay
	truoc do khong go duoc: chup nham mot tam la phai bo ca phieu lam lai.

	Khac hai cua go ben ho so thanh toan mot cho: anh o day khong phai tep
	dinh kem ma la mot duong dan nam trong o `vgb_anh_xuat`. Nen "go" o day
	la xoa duong dan trong o, con tep van nam nguyen trong Trinh quan ly tep
	- van dung tinh than khong xoa chung tu (QT-20).

	Chi go duoc khi phieu CHUA ghi so. Ghi so roi thi ton kho da tru that va
	tam anh la can cu cua lan tru do.
	"""
	_duoc_xuat()
	if not name or not frappe.db.exists("Stock Entry", name):
		frappe.throw("Không tìm thấy phiếu %s." % (name or "(trống)"))
	d = frappe.db.get_value(
		"Stock Entry", name, ["docstatus", "vgb_huy", "vgb_anh_xuat"], as_dict=True
	)
	if cint(d.get("docstatus")) != 0:
		frappe.throw(
			"Phiếu %s đã ghi sổ nên không gỡ ảnh ra được nữa. Tồn kho đã trừ thật, "
			"và tấm ảnh là căn cứ của lần trừ đó." % name
		)
	if cint(d.get("vgb_huy")):
		frappe.throw("Phiếu %s đã bị bỏ, không sửa được nữa." % name)
	if not (d.get("vgb_anh_xuat") or "").strip():
		frappe.throw("Phiếu %s chưa có ảnh nào để gỡ." % name)
	frappe.db.set_value("Stock Entry", name, "vgb_anh_xuat", None, update_modified=False)
	try:
		frappe.get_doc("Stock Entry", name).add_comment("Comment", "Gỡ ảnh xuất huỷ khỏi phiếu.")
	except Exception:
		frappe.log_error(frappe.get_traceback(), "xuat_kho: ghi vet go anh")
	frappe.db.commit()
	return {"ok": 1, "name": name}


@frappe.whitelist()
def ghi_so_xuat_huy(name=None, bo_mon_da_dem=None):
	"""Quan ly kho ghi so phieu huy - toi day ton moi thuc su tru.

	v1172: hàng bỏ đi lúc lập phiếu. Món đã kiểm kê sau lúc đó thì số đếm đã không còn phần
	bỏ đi, trừ nữa là trừ hai lần. Lần gọi đầu chưa ghi gì, trả `hoi` để màn hỏi; người ghi sổ
	đồng ý (`bo_mon_da_dem`) thì chỉ trừ các món chưa đếm lại, số của món đã đếm ghi lại ở diễn giải."""
	if not duoc_duyet():
		frappe.throw("Chỉ quản lý kho mới được ghi sổ phiếu xuất huỷ.")
	doc = frappe.get_doc("Stock Entry", name, for_update=True)
	if doc.docstatus != 0:
		frappe.throw("Phiếu này không còn ở trạng thái bản nháp.")
	# Xuất dùng nội bộ, phục vụ bán hàng và phiếu trừ kho bù cũng là Material Issue: mỗi loại có
	# cửa ghi sổ riêng kèm việc riêng (Bảng kê 242, tài khoản theo mục đích).
	if doc.purpose != LOAI["huy"] or doc.get("vgb_muc_dich_xuat") or doc.get("vgb_hd_tru_bu"):
		frappe.throw("Phiếu này không phải phiếu xuất huỷ. Ghi sổ ở đúng màn đã lập ra nó.")
	if cint(doc.get("vgb_huy")):
		frappe.throw(
			"Phiếu này đã bỏ nên không ghi sổ được. Lý do: %s. Muốn dùng lại thì "
			"báo kế toán gỡ dấu huỷ, hoặc lập phiếu mới."
			% (doc.get("vgb_huy_ly_do") or "không ghi")
		)
	from vagabond import moc_dem

	dem = moc_dem.dem_sau([(d.item_code, d.s_warehouse) for d in doc.items], doc.creation)
	da_dem = [d for d in doc.items if (d.item_code, d.s_warehouse) in dem]
	if da_dem:
		ke = ["%s %s %s (đếm %s)" % (d.item_name or d.item_code, ("%g" % flt(d.qty)), d.uom or "",
			moc_dem.gio_vn(dem[(d.item_code, d.s_warehouse)])) for d in da_dem]
		het = len(da_dem) == len(doc.items)
		if bo_mon_da_dem is None:
			# App bản cũ không gửi ô này và không biết hiện câu hỏi: báo lỗi rõ, đừng để màn tưởng đã ghi sổ.
			frappe.throw("Đã kiểm kê sau khi lập phiếu: %s. Tải lại app rồi bấm Ghi sổ, máy sẽ bỏ phần đã kiểm kê." % "; ".join(ke))
		if not cint(bo_mon_da_dem):
			return {"ok": 0, "hoi": 1, "mon": ke, "het": int(het)}
		vet = "Đã nằm trong kiểm kê, không trừ thêm: " + "; ".join(ke) + "."
		if het:
			chung_tu.danh_dau_huy(doc, vet)
			frappe.db.commit()
			return {"ok": 1, "name": doc.name, "trang_thai": "Đã bỏ"}
		doc.set("items", [d for d in doc.items if d not in da_dem])
		doc.remarks = ((doc.remarks or "") + ". " + vet).strip(". ") + "."
	doc.flags.ignore_permissions = True
	doc.submit()
	frappe.db.commit()
	return {"ok": 1, "name": doc.name, "trang_thai": "Đã ghi sổ"}


@frappe.whitelist()
def xoa_ban_nhap(name=None, ly_do=None):
	"""Bo mot phieu nhap dang sai - chi nguoi tao hoac quan ly kho.

	Ten ham giu nguyen cho app cu con goi duoc, nhung tu 11/08/2026 khong
	xoa nua ma danh dau da huy: khong chung tu nao trong he thong nay duoc
	xoa vinh vien, phieu kho cung the.
	"""
	_duoc_xuat()
	doc = frappe.get_doc("Stock Entry", name)
	if doc.docstatus != 0:
		frappe.throw("Phiếu đã ghi sổ thì phải huỷ đúng nghiệp vụ bên máy tính.")
	if doc.owner != frappe.session.user and not duoc_duyet():
		frappe.throw("Chỉ người tạo phiếu hoặc quản lý kho mới bỏ được phiếu này.")
	if cint(doc.get("vgb_huy") or 0):
		return {"ok": 1, "da_huy_tu_truoc": 1}
	chung_tu.danh_dau_huy(doc, ly_do or "Bỏ phiếu nháp sai")
	return {"ok": 1, "da_huy": 1}


@frappe.whitelist()
@mot_lan("Stock Entry")
def luu_dieu_chuyen(kho_xuat=None, kho_nhan=None, ghi_chu=None, dong=None, yeu_cau=None, yeu_cau_ch=None):
	"""Chuyen hang giua hai kho noi bo, ghi so ngay.

	Ghi so ngay vi tong tai san khong doi va kho nhan con dem lai luc nhan.
	Neu sau nay anh Viet chot luong hai buoc co kho Hang dang di duong thi
	sua o day, app khong phai doi.
	"""
	_duoc_xuat()
	if not kho_xuat or not kho_nhan:
		frappe.throw("Phải chọn cả kho xuất và kho nhận.")
	if kho_xuat == kho_nhan:
		frappe.throw("Kho xuất và kho nhận không được trùng nhau.")
	sach = _doc_dong(dong)
	_chan_qua_ton(kho_xuat, sach)

	# v655: chuyển theo phiếu yêu cầu thì mỗi dòng phải trỏ ĐÚNG dòng của phiếu
	# (material_request_item); thiếu ô đó ERPNext không đếm được phần đã giao và
	# validate_with_material_request còn ngã. Kho tổng giao NHIỀU hơn số xin
	# (bếp xin 15 ml, kho giao nguyên chai 700 ml) thì phần trong số xin nối
	# phiếu, phần dư thành dòng riêng không nối, để ERPNext không chặn "vượt
	# số yêu cầu" mà hàng vẫn vào kho bếp đúng số thật giao.
	# v1172: người giao quên chọn phiếu thì máy tự nối vào phiếu đang chờ cùng kho, cùng món (107 phiếu
	# Kho tổng lập trong một tháng chỉ 7 phiếu nối, phiếu xin cứ treo và bếp xin lại lần nữa).
	from vagabond import phieu_xin
	if yeu_cau:
		_phieu_noi_duoc(yeu_cau)
	dong_yc = phieu_xin.dong_de_noi(kho_xuat, kho_nhan, {d["ma"] for d in sach}, yeu_cau)
	# v838 (hướng B): phiếu điền theo yêu cầu sản xuất của cửa hàng nối từng
	# dòng vào đúng dòng phiếu yêu cầu, để lần sau phần đã giao tự trừ ra.
	# Khoá dòng phiếu trước rồi mới cộng phần đã giao (chuyen_nhanh).
	if yeu_cau_ch:
		from vagabond import chuyen_nhanh
		dong_yc = dong_yc + chuyen_nhanh.dong_con_yeu_cau_ch(yeu_cau_ch, kho_nhan, khoa=True)
	ten = lap_phieu_chuyen(kho_xuat, kho_nhan, sach, "Điều chuyển nội bộ%s" % ((". " + ghi_chu) if ghi_chu else ""),
		dong_yc, yeu_cau, cong_ty=frappe.db.get_value("Warehouse", kho_xuat, "company"))
	noi = phieu_xin.phieu_da_noi(ten, bo=yeu_cau)
	frappe.db.commit()
	return {"ok": 1, "name": ten, "trang_thai": "Đã ghi sổ", "noi": noi}


def lap_phieu_chuyen(kho_xuat, kho_nhan, sach, ghi_chu, dong_yc=None, yeu_cau=None, cong_ty=None, them=None):
	"""Lập và ghi sổ một phiếu điều chuyển. MỘT đường cho màn Lập phiếu điều chuyển và máy tự
	chuyển (tu_chuyen_nvl). Không kiểm quyền, không commit: việc của người gọi. Trả tên phiếu.

	sach: [{ma, sl}] theo đơn vị kho; dong_yc: xem chia_theo_yeu_cau; them: ô thêm trên phiếu."""
	ct = cong_ty or _cong_ty()
	doc = _phieu_moi("chuyen", ct)
	doc.from_warehouse = kho_xuat
	doc.to_warehouse = kho_nhan
	doc.remarks = ghi_chu
	doc.update(them or {})
	# Phieu chuyen kho khong ghi chi phi, nhung ERPNext van kiem tra o "TK chenh
	# lech" cua tung dong nen van phai dien mot tai khoan chi phi that.
	tk = _tk_chi_phi(ct)
	for d in chia_theo_yeu_cau(sach, dong_yc):
		hang = {
			"item_code": d["ma"],
			"qty": d["sl"],
			"s_warehouse": kho_xuat,
			"t_warehouse": kho_nhan,
			"expense_account": tk,
		}
		if d.get("mr_item"):
			hang["material_request"] = d.get("phieu") or yeu_cau
			hang["material_request_item"] = d["mr_item"]
		elif d.get("bu"):
			hang["vgb_giao_bu_cho"] = d["bu"]
		doc.append("items", hang)
	doc.flags.ignore_permissions = True
	doc.insert(ignore_permissions=True)
	doc.submit()
	return doc.name


def chia_theo_yeu_cau(sach, dong_yc):
	"""THUẦN: tách các dòng hàng chuyển theo dòng của phiếu yêu cầu.

	sach: [{ma, sl}] số thật kho giao; dong_yc: [{ten, ma, con}] dòng phiếu còn
	chờ giao (theo thứ tự trên phiếu). Mỗi dòng hàng lấy dần phần còn chờ của
	các dòng phiếu cùng mã; phần vượt thành dòng không nối phiếu. Trả
	[{ma, sl, mr_item, phieu}] (mr_item rỗng là dòng không nối; phieu lấy từ
	dòng yêu cầu nếu có, v838 nối nhiều phiếu yêu cầu cùng lúc). Dòng yêu cầu có
	`bu` là phần giao lại chỗ từng khai thiếu: không nối được ở lõi, trả ô `bu`."""
	con = [dict(x, con=max(0.0, flt(x.get("con")))) for x in dong_yc or []]
	ra = []
	for d in sach or []:
		ma, sl = d["ma"], flt(d["sl"])
		for x in con:
			if sl <= 0.0005:
				break
			if x["ma"] != ma or x["con"] <= 0.0005:
				continue
			lay = min(sl, x["con"])
			ra.append({"ma": ma, "sl": lay, "mr_item": "", "phieu": "", "bu": x["ten"]} if x.get("bu")
				else {"ma": ma, "sl": lay, "mr_item": x["ten"], "phieu": x.get("phieu") or ""})
			x["con"] -= lay
			sl -= lay
		if sl > 0.0005:
			ra.append({"ma": ma, "sl": sl, "mr_item": "", "phieu": ""})
	return ra


def _phieu_noi_duoc(yeu_cau):
	mr = frappe.db.get_value("Material Request", yeu_cau, ["docstatus", "material_request_type"], as_dict=True)
	if not mr or mr.docstatus != 1 or mr.material_request_type != "Material Transfer":
		frappe.throw("Phiếu yêu cầu %s không còn chờ chuyển nên không nối được. Bỏ chọn phiếu rồi ghi sổ." % yeu_cau)


@frappe.whitelist()
def yeu_cau_cho_chuyen(kho_xuat=None):
	"""Cac phieu Dat hang noi bo dang cho kho nay giao.

	De kho xuat mo man dieu chuyen la thay ngay ai dang xin hang, khoi phai
	nho, va so lieu dien san theo phieu.
	"""
	_duoc_xuat()
	from vagabond import phieu_xin

	ds = sorted(phieu_xin.gom_phieu(phieu_xin.dong_con(kho_xuat=kho_xuat or None)).values(), key=lambda p: (p["lap"], p["name"]), reverse=True)
	return [{"name": p["name"], "transaction_date": p["lap"], "schedule_date": p["can_ngay"], "set_warehouse": p["kho_nhan"],
		"so_mon": p["so_mon"], "mot_phan": p["mot_phan"], "may": cint(p["may"]), "nguoi": frappe.utils.get_fullname(p["nguoi"]) or ""} for p in ds]


@frappe.whitelist()
def dong_cua_yeu_cau(name=None):
	"""Cac dong con thieu cua mot phieu Dat hang noi bo."""
	_duoc_xuat()
	doc = frappe.get_doc("Material Request", name)
	from vagabond import phieu_xin

	# v655: dòng hiện TỒN THẬT của kho xuất, để kho tổng giao nguyên chai, nguyên bao biết kho còn bao nhiêu.
	# v1172: mọi số theo đơn vị KHO, cùng đơn vị với tồn và với ô người giao gõ.
	return {
		"name": doc.name,
		"kho_xuat": doc.set_from_warehouse,
		"kho_nhan": doc.set_warehouse,
		"dong": dong_soan(phieu_xin.dong_con(phieu=name), doc.set_from_warehouse, may=cint(doc.get("vgb_may_soan"))),
	}


def dong_soan(dong, kho, may=0):
	"""Số điền sẵn cho người soạn hàng, gộp theo món. MỘT nguồn cho màn soạn theo phiếu xin và phần
	máy điền sẵn ở màn Lập phiếu điều chuyển (chuyen_nhanh.mon_may_tinh).

	dong: các dòng của phieu_xin.dong_con; may: phiếu do máy tính cho bếp. Kho tổng giao phiếu máy thì
	`sl_dien` là số nguyên chai, nguyên bao (anh Việt 28/12/2026: đừng làm cho kho tổng bị lẻ)."""
	from vagabond import kho_san_xuat as ksx
	from vagabond import phieu_xin, tu_chuyen_nvl

	phieu, ma = {d["phieu"] for d in dong}, sorted({d["ma"] for d in dong})
	ton = {b.item_code: flt(b.actual_qty) for b in frappe.get_all("Bin", filters={"item_code": ["in", ma or [""]],
		"warehouse": kho or ""}, fields=["item_code", "actual_qty"], limit_page_length=0)} if kho else {}
	khac = [d for d in phieu_xin.dong_con(kho_xuat=kho, cac_ma=ma) if d["phieu"] not in phieu] if kho and ma else []
	nham = phieu_xin.moc_thuong([d["ma"] for d in dong if flt(d["he_so"]) > 1])
	goi = tu_chuyen_nvl._quy_cach_cua(set(ma)) if may and ma and kho == ksx.KHO_GOC else {}
	ra = []
	for m in ma:
		cua = [d for d in dong if d["ma"] == m]
		con, cho = sum(d["con"] for d in cua), [d for d in khac if d["ma"] == m]
		o = {"ma": m, "ten": cua[0]["ten_mon"], "dvt": cua[0]["dvt"], "sl": con, "ton": ton.get(m, 0.0) if kho else None, "kho_nhan": cua[0]["kho_nhan"],
			"cho_khac": len({d["phieu"] for d in cho}), "nghi": int(any(phieu_xin.nghi_nham(d["xin"], d["he_so"], nham.get(m)) for d in cua))}
		if cho and kho and con + sum(d["con"] for d in cho) > ton.get(m, 0.0):
			# Tồn không đủ cho mọi nơi: gợi ý phần của phiếu này, nơi cần sớm lấy trước.
			chia = phieu_xin.chia_theo_ngay(ton.get(m, 0.0), cua + cho)
			o["nen_giao"] = round(sum(chia.get(p, 0.0) for p in phieu), 6)
		if goi.get(m):
			o["sl_dien"] = tu_chuyen_nvl.so_nguyen_goi(o.get("nen_giao", con), ton.get(m, 0.0), goi[m])
		ra.append(o)
	return ra


@frappe.whitelist()
def ds_phieu(loai="huy", gioi_han=40):
	from vagabond.quyen_vao import kiem_doc_o
	if loai == "huy":
		kiem_doc_o("XKH", _duoc_xuat)
	elif loai == "chuyen":
		kiem_doc_o("XKD", _duoc_xuat)
	else:
		_duoc_xuat()
	return _doc_ds_phieu(loai, gioi_han, cong_ty=_cong_ty_doc_them())


def _doc_ds_phieu(loai="huy", gioi_han=40, cong_ty=None):
	"""Danh sach phieu xuat gan day, kem so dong va tong tien."""
	if loai not in LOAI:
		frappe.throw("Loại phiếu không hợp lệ.")
	# vgb_huy 0: phieu da bo phai loai o DAY, truoc khi cat 40 dong. Loc sau
	# khi cat thi phieu bo chiem cho, day phieu that ra ngoai danh sach - bai
	# hoc cu cua du an, khong duoc lap lai.
	dieu_kien = {"purpose": LOAI[loai], "vgb_huy": 0, **({"company": cong_ty} if cong_ty is not None else {})}
	if loai == "huy":
		# Tu 02/09/2026 phieu XUAT DUNG NOI BO cung la Material Issue, chung
		# mot `purpose` voi xuat huy, chi khac o `vgb_muc_dich_xuat`. Khong
		# loc o day thi banh Marketing mang di chup nam lan trong danh sach
		# hang huy, tuc la dung lai cai loi ma man moi sinh ra de chua.
		dieu_kien["vgb_muc_dich_xuat"] = ["in", ["", None]]
		# v1171: phiếu máy trừ kho bù cho hoá đơn bán cũng là Material Issue, mỗi ngày vài trăm
		# phiếu, từng chiếm hết 40 chỗ làm phiếu huỷ thật không hiện ra.
		dieu_kien["vgb_hd_tru_bu"] = ["in", ["", None]]
	# Phiếu chờ ghi sổ là việc phải làm nên lấy ĐỦ, phiếu đã ghi sổ chỉ lấy mấy tờ mới nhất.
	ds = []
	for tt, tran in ((0, 0), (1, int(gioi_han or 40))):
		ds += frappe.get_all(
			"Stock Entry",
			filters=dict(dieu_kien, docstatus=tt),
			fields=["name", "posting_date", "docstatus", "from_warehouse", "to_warehouse", "total_outgoing_value", "owner",
				"remarks", "vgb_huy", "vgb_huy_ly_do"],
			order_by="creation desc",
			limit_page_length=tran,
		)
	ten = {}
	for u in {d.owner for d in ds}:
		ten[u] = frappe.db.get_value("User", u, "full_name") or u
	for d in ds:
		d["nguoi_tao"] = ten.get(d.owner, d.owner)
		d["trang_thai"] = "Chờ ghi sổ" if d.docstatus == 0 else "Đã ghi sổ"
		d["so_dong"] = frappe.db.count("Stock Entry Detail", {"parent": d.name})
	return _che_doc_kho(ds) if cong_ty is not None else ds


@frappe.whitelist()
def chi_tiet(name=None, cua=None):
	from vagabond.quyen_vao import kiem_doc_o, duoc_vao
	cu = []
	def vai_cu():
		_duoc_xuat()
		cu.append(True)
	if cua == "huy":
		kiem_doc_o("XKH", vai_cu)
	elif cua == "chuyen":
		kiem_doc_o("XKD", vai_cu)
	else:
		_duoc_xuat()
		# Địa chỉ cũ chỉ phục vụ vai thao tác. Khi có thu ô, phân loại thật
		# trước dữ liệu chi tiết; ngoài ảnh chụp không thêm truy vấn nghiệp vụ.
		if any(duoc_vao(o) is False for o in ("XKH", "XKD", "XKNB", "XKPV")):
			d = frappe.db.get_value("Stock Entry", name, ["purpose", "vgb_muc_dich_xuat"], as_dict=True) or {}
			loai = _loai_phieu_doc("Stock Entry", d)
			if loai == "huy": kiem_doc_o("XKH", _duoc_xuat)
			elif loai == "chuyen": kiem_doc_o("XKD", _duoc_xuat)
			elif loai == "nb": kiem_doc_o("XKNB", _duoc_xuat)
			elif loai == "pv": kiem_doc_o("XKPV", _duoc_xuat)
		return _doc_chi_tiet(name)
	ct = _cong_ty_doc_them()
	if _can_kiem_loai_doc(cu): _kiem_phieu_doc("Stock Entry", name, cua, ct)
	ra = _doc_chi_tiet(name)
	if ct is not None:
		ra = _che_doc_kho(ra)
		ra["anh"] = _anh_doc_kho("Stock Entry", name, "vgb_anh_xuat", "huy", ct, "vagabond.xuat_kho.tai_anh_huy") if cua == "huy" and ra.get("anh") else ""
	return ra


def _doc_chi_tiet(name=None):
	"""Mot phieu xuat kem cac dong hang."""
	doc = frappe.get_doc("Stock Entry", name)
	return {
		"name": doc.name,
		"ngay": str(doc.posting_date),
		"docstatus": doc.docstatus,
		"trang_thai": (
			"Đã bỏ"
			if cint(doc.get("vgb_huy"))
			else ("Chờ ghi sổ" if doc.docstatus == 0 else "Đã ghi sổ")
		),
		"vgb_huy": cint(doc.get("vgb_huy")),
		"vgb_huy_ly_do": doc.get("vgb_huy_ly_do") or "",
		"vgb_huy_boi": doc.get("vgb_huy_boi") or "",
		"loai": doc.purpose,
		"kho_xuat": doc.from_warehouse,
		"kho_nhan": doc.to_warehouse,
		"ly_do": doc.get("vgb_ly_do_huy") or "",
		"anh": doc.get("vgb_anh_xuat") or "",
		"ghi_chu": doc.remarks or "",
		"nguoi_tao": frappe.db.get_value("User", doc.owner, "full_name") or doc.owner,
		"tong_tien": flt(doc.total_outgoing_value),
		"duoc_duyet": 1 if duoc_duyet() else 0,
		"la_cua_toi": 1 if doc.owner == frappe.session.user else 0,
		"dong": [
			{
				"ma": d.item_code,
				"ten": d.item_name,
				"dvt": d.uom,
				"sl": flt(d.qty),
				"tien": flt(d.amount),
				"kho_xuat": d.s_warehouse,
				"kho_nhan": d.t_warehouse,
			}
			for d in doc.items
		],
	}


# ===================================================================
# HANG CHUYEN VE KHO MINH (anh Viet 18/08/2026)
# ===================================================================
#
# Anh Viet: "cac ban nhan su Bep (Hieu baker, Han bep pho...) dang bi nghen
# o khau nhan hang".
#
# Doc lai luong thi thay khong ai chan ho ca. Cai thieu la mot cho DE NHIN:
# phieu dieu chuyen o he nay ghi so MOT BUOC ben kho xuat (xem luu_dieu_chuyen
# tren kia), nen hang vao kho bep ngay lap tuc ma ben bep khong co man nao
# thay no da ve, ve luc nao, ai chuyen, gom nhung gi.
#
# Man nay lap dung cho trong do. No CHI DOC, khong sinh chung tu nao: buoc
# "xac nhan da nhan" va xu ly nhan thieu (chenh lech sinh but toan hao hut)
# la viec dung vao gia von, phai cho anh Viet duyet phuong an truoc.


def _gio_hhmm(v):
	"""Gio dang HH:MM. posting_time cua Frappe la timedelta hoac "9:33:00",
	cat cung 5 ky tu thi ra "9:33:" - thua mot dau hai cham."""
	t = str(v or "").strip()
	if not t:
		return ""
	p = t.split(":")
	if len(p) < 2:
		return t[:5]
	return "%02d:%02d" % (cint(p[0]), cint(p[1]))


# v607 (De 21/10/2026): truoc day cau bao chi "Bao anh Viet khai giup o man
# Quan ly nguoi dung" ma man do khong co cho khai. Nay co nut rieng.
CHI_DUONG_KHO = (
	"Nhờ người quản lý người dùng (quản lý cửa hàng hoặc quản trị hệ thống) mở Quản lý "
	"người dùng, bấm vào tên bạn, bấm Đổi kho phụ trách và chọn kho."
)


def _kho_phu_trach(nguoi=None):
	"""Cac kho nguoi nay phu trach, doc tu o Kho phu trach tren User."""
	nguoi = nguoi or frappe.session.user
	tho = frappe.db.get_value("User", nguoi, "custom_kho_phu_trach") or ""
	return [x.strip() for x in str(tho).split(",") if x.strip()]


@frappe.whitelist()
def hang_chuyen_ve(so_ngay=14, kho=None):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("NHANDC", lambda: None)
	return _doc_hang_chuyen_ve(so_ngay, kho)


def _doc_hang_chuyen_ve(so_ngay=14, kho=None):
	"""Cac phieu dieu chuyen da ghi so co kho NHAN la kho minh phu trach.

	Tra ve kem so dong va tong so luong de nhin phat biet phieu to hay nho,
	khong phai mo tung cai.
	"""
	from vagabond.nhan_dieu_chuyen import phai_bam_nhan

	so_ngay = max(1, min(cint(so_ngay) or 14, 90))
	cua_toi = _kho_phu_trach()
	# Chua khai kho phu trach thi KHONG duoc truyen kho tuy y. Bo qua cho
	# nay la ai chua khai cung xem duoc moi kho, tuc la man khoa nguoc: nguoi
	# duoc khai thi bi gioi han, nguoi chua khai thi mo toang.
	if kho:
		if kho not in cua_toi:
			frappe.throw(
				"Kho này không nằm trong các kho bạn phụ trách. Cần xem kho khác thì "
				"khai thêm kho đó. " + CHI_DUONG_KHO
			)
		cua_toi = [kho]
	if not cua_toi:
		# Khong doan bua kho nao: tra rong kem loi nhac theo QT-24.
		return {
			"co_kho": 0,
			"ds": [],
			"nhac": "Tài khoản của bạn chưa khai Kho phụ trách nên máy chưa biết "
			"lấy hàng về kho nào. " + CHI_DUONG_KHO,
		}

	tu = add_days(nowdate(), -so_ngay)
	dong = frappe.get_all(
		"Stock Entry Detail",
		filters={"t_warehouse": ["in", cua_toi], "docstatus": 1},
		fields=["parent", "item_code", "item_name", "qty", "uom", "s_warehouse", "t_warehouse"],
		limit_page_length=0,
	)
	if not dong:
		return {"co_kho": 1, "ds": [], "kho": cua_toi}

	cac_phieu = sorted({d["parent"] for d in dong})
	dau = {
		p["name"]: p
		for p in frappe.get_all(
			"Stock Entry",
			filters={
				"name": ["in", cac_phieu],
				"docstatus": 1,
				"stock_entry_type": "Material Transfer",
				"posting_date": [">=", tu],
			},
			# vgb_nhan_tt / vgb_nhan_boi: kho nhan da bam xac nhan chua (them
			# 02/09/2026). Hai o nay KHONG dung toi so kho, chung chi ghi lai
			# loi khai cua nguoi nhan - xem dau nhan_dieu_chuyen.py.
			fields=[
				"name", "posting_date", "posting_time", "owner", "remarks",
				"vgb_nhan_tt", "vgb_nhan_boi",
			],
			limit_page_length=0,
		)
	}
	gop = {}
	for d in dong:
		p = dau.get(d["parent"])
		if not p:
			continue
		o = gop.setdefault(
			d["parent"],
			{
				"ma": d["parent"],
				"ngay": str(p["posting_date"]),
				"gio": _gio_hhmm(p["posting_time"]),
				"nguoi": p["owner"],
				"ghi_chu": p.get("remarks") or "",
				"kho_xuat": d.get("s_warehouse") or "",
				"kho_nhan": d.get("t_warehouse") or "",
				"da_nhan": p.get("vgb_nhan_tt") or "",
				"can_nhan": 1 if phai_bam_nhan(d.get("t_warehouse")) else 0,
				"nhan_boi": p.get("vgb_nhan_boi") or "",
				"so_dong": 0,
				"tong_sl": 0.0,
				"hang": [],
			},
		)
		o["so_dong"] += 1
		o["tong_sl"] += flt(d.get("qty"))
		o["hang"].append(
			{
				"ma": d["item_code"],
				"ten": d.get("item_name") or d["item_code"],
				"sl": flt(d.get("qty")),
				"dvt": d.get("uom") or "",
			}
		)

	ten = {}
	for u in {x["nguoi"] for x in gop.values()}:
		ten[u] = frappe.db.get_value("User", u, "full_name") or u
	ds = sorted(gop.values(), key=lambda x: (x["ngay"], x["gio"]), reverse=True)
	for x in ds:
		x["nguoi_ten"] = ten.get(x["nguoi"], x["nguoi"])
		x["tong_sl"] = round(x["tong_sl"], 3)
	return {"co_kho": 1, "ds": ds, "kho": cua_toi, "so_ngay": so_ngay}


def _cong_ty_doc_them(vai=None):
	if (VAI_XUAT if vai is None else vai) & set(frappe.get_roles()):
		return None
	from vagabond.ncc import _cong_ty_doc
	return _cong_ty_doc()


def _loai_phieu_doc(dt, d):
	"""Phân loại từ chứng từ thật, không dùng nhãn do trình duyệt gửi."""
	if dt == "Purchase Receipt":
		return "tra" if cint(d.get("is_return")) else "nhap"
	if dt == "Delivery Note":
		return "si" if not cint(d.get("is_return")) else "tra_ban"
	if d.get("purpose") == "Material Transfer":
		return "chuyen"
	if d.get("purpose") == "Material Issue":
		m = d.get("vgb_muc_dich_xuat") or ""
		return "pv" if m == MA_PHUC_VU_BAN else ("nb" if m else "huy")
	return ""


def _kiem_phieu_doc(dt, name, loai, cong_ty=None):
	fields = ["name", "company", "docstatus", "posting_date"] + (["purpose", "vgb_muc_dich_xuat", "vgb_huy"] if dt == "Stock Entry" else ["is_return"])
	d = frappe.db.get_value(dt, name, fields, as_dict=True)
	if not d or _loai_phieu_doc(dt, d) != loai or (cong_ty is not None and d.get("company") != cong_ty):
		frappe.throw("Phiếu không thuộc mục hoặc công ty đang xem.", frappe.PermissionError)
	if cong_ty is not None and cint(d.get("vgb_huy")):
		frappe.throw("Phiếu không nằm trong danh sách đang xem.", frappe.PermissionError)
	if cong_ty is not None:
		annule = cint(d.get("docstatus")) == 2
		if annule and (loai not in ("huy", "chuyen") or str(d.get("posting_date") or "") < str(add_days(nowdate(), -30))):
			frappe.throw("Phiếu không nằm trong danh sách đang xem.", frappe.PermissionError)
		if loai in ("si", "nhap") and str(d.get("posting_date") or "") < str(add_days(nowdate(), -365)):
			frappe.throw("Phiếu ngoài khoảng ngày đang xem.", frappe.PermissionError)
	return d


def _che_doc_kho(kq):
	"""DTO đã chọn trường ở lõi; bỏ tiền và lời tự do cho người chỉ xem."""
	rows = kq if isinstance(kq, list) else [kq]
	for d in rows:
		for k in ("tong_tien", "total_outgoing_value", "grand_total", "don_gia", "tien"):
			if k in d: d[k] = None
		for k in ("remarks", "vgb_dien_giai", "khoan_242", "ly_do", "vgb_ly_do_tra", "ghi_chu", "nguoi_nhan", "hop_dong", "vgb_huy_ly_do"):
			if k in d: d[k] = ""
		for k in ("duoc_duyet", "la_cua_toi"):
			if k in d: d[k] = 0
		d["chi_doc"] = 1
		for dong in d.get("dong", []):
			for k in ("tien", "don_gia"):
				if k in dong: dong[k] = None
	return kq


def _anh_doc_kho(dt, name, field, loai, cong_ty, api):
	from urllib.parse import urlencode
	_kiem_phieu_doc(dt, name, loai, cong_ty)
	url = frappe.db.get_value(dt, name, field)
	return "/api/method/" + api + "?" + urlencode({"name": name}) if url else ""


def _tai_anh_doc_kho(dt, name, field, loai, cong_ty, ma=None):
	from vagabond.quyen_vao import cach_mo_tep
	_kiem_phieu_doc(dt, name, loai, cong_ty)
	if ma:
		from vagabond.tra_ton import _tai_anh_mon
		dt_con = "Stock Entry Detail" if dt == "Stock Entry" else dt + " Item"
		if not frappe.db.exists(dt_con, {"parent": name, "parenttype": dt, "item_code": ma}):
			frappe.throw("Món không thuộc phiếu đang xem.", frappe.PermissionError)
		return _tai_anh_mon(ma)
	url = frappe.db.get_value(dt, name, field)
	file = frappe.db.get_value("File", {"file_url": url, "attached_to_doctype": dt, "attached_to_name": name}, "name") if url else None
	if not file:
		frappe.throw("Tệp không gắn với phiếu đang xem.", frappe.PermissionError)
	f = frappe.get_doc("File", file)
	frappe.local.response.update({"filename": f.file_name, "filecontent": f.get_content(), "type": "download", "display_content_as": cach_mo_tep(f.file_name)})


@frappe.whitelist()
def tai_anh_huy(name, ma=None):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("XKH", _duoc_xuat)
	return _tai_anh_doc_kho("Stock Entry", name, "vgb_anh_xuat", "huy", _cong_ty_doc_them(), ma=ma)


@frappe.whitelist()
def ds_da_huy(loai="huy"):
	from vagabond.quyen_vao import kiem_doc_o
	if loai == "huy":
		kiem_doc_o("XKH", _duoc_xuat)
	elif loai == "chuyen":
		kiem_doc_o("XKD", _duoc_xuat)
	else:
		_duoc_xuat()
		frappe.throw("Loại phiếu không hợp lệ.")
	ct = _cong_ty_doc_them()
	loc = {"docstatus": 2, "purpose": LOAI[loai], "posting_date": [">=", add_days(nowdate(), -30)]}
	if loai == "huy":
		loc["vgb_muc_dich_xuat"] = ["in", ["", None]]
		loc["vgb_hd_tru_bu"] = ["in", ["", None]]
	if ct is not None: loc["company"] = ct
	doc = frappe.get_all if ct is not None else frappe.get_list
	return doc("Stock Entry", filters=loc, fields=["name", "posting_date", "from_warehouse", "to_warehouse"], limit_page_length=40, order_by="modified desc")


def _can_kiem_loai_doc(cu):
	# Một cửa ngoài ảnh chụp không được dùng để đọc lại phiếu của ô bị thu.
	from vagabond.quyen_vao import duoc_vao
	return not cu or any(duoc_vao(o) is False for o in ("XKH", "XKD", "XKNB", "XKPV"))


def _anh_dong_doc_kho(ra, api, name):
	from vagabond.tra_ton import _url_anh_doc
	for d in ra.get("dong", []):
		if d.get("anh"):
			d["anh"] = _url_anh_doc(api, name=name, ma=d["ma"])
