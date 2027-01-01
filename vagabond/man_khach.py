"""Quảng cáo trên màn hình phụ quay ra khách ở quầy (anh Việt 01/01/2027).

"Lúc mà tính tiền thì bill hiện một bên, rồi một bên nữa thì chạy chương trình
quảng cáo, hộp bánh Tết, rồi món mới."

Trang /man-hinh-khach KHÔNG gọi API nào (xem đầu tệp đó). Tab Tính tiền đã đăng
nhập gọi `quang_cao` rồi phát danh sách sang qua BroadcastChannel; trang khách nhớ
lại trên máy để lúc rảnh vẫn chạy.

Không ai phải khai: bốn nguồn đều đang có sẵn.
1. Banner Marketing đặt ở "Màn hình quầy" (Biên tập web, thẻ Banner), đứng đầu.
2. Bánh của mùa đang bán, đúng những thẻ trang đặt bánh đang hiện (mua_vu.hang_theo_mua).
3. Món mới: mã bán tại quầy lập trong 60 ngày, có ảnh và giá.
4. Ưu đãi đang chạy có ảnh.
Ít hơn MUC_DU trang thì thêm bánh đang hiện trên web cho đủ vòng.

Chỉ trả thứ khách đã thấy trên web, trên thực đơn: tên, giá bán, ảnh, ngày.
"""

import datetime
import re

MOI_TRONG = 60  # ngày kể từ lúc lập mã, còn gọi là món mới
TOI_DA = 12
TOI_DA_MOI = 5
MUC_DU = 6
SO_VI = 6
VI_TRI = "man_quay"
# Nhóm quầy có bán nhưng không phải món để quảng cáo.
NHOM_BO = {"Khuyến mãi dạng Combo", "Topping cho món nước", "Topping cho món bánh", "Phụ kiện cho bánh", "Hộp bánh theo mùa"}
# Hai cỡ hoặc hai cách pha của một món chỉ lên một trang.
_DUOI = re.compile(r"\s*[,-]?\s*(?:size\s*\d+\s*cm|đá\s*/\s*iced|nóng\s*/\s*hot|đá|nóng)\s*$", re.I)


# ------------------------------------------------------------------ THUẦN

def _chu(v, toi_da=140):
	return " ".join(str(v or "").split())[:toi_da]


def _tien(v):
	try:
		return max(0, int(float(v or 0)))
	except (TypeError, ValueError):
		return 0


def _anh(u):
	"""Ảnh trang khách mở được mà không cần đăng nhập, và không chen được mã."""
	u = str(u or "").strip().replace(" ", "%20")
	if "/private/" in u or re.search(r"[\s\"'<>\\]", u):
		return ""
	return u if re.match(r"(?:/(?:files|assets)/|https://)", u) else ""


def ngay_viet(s):
	m = re.match(r"(\d{4})-(\d{2})-(\d{2})", str(s or ""))
	return "%s/%s/%s" % (m.group(3), m.group(2), m.group(1)) if m else ""


def cau_dau(s, toi_da=170):
	"""Câu đầu của đoạn mô tả. Không cắt giữa câu: câu dài quá thì bỏ."""
	s = _chu(str(s or "").split("\n")[0], 1000)
	m = re.match(r".*?[.!?](?=\s|$)", s)
	s = m.group(0) if m else s
	return s if len(s) <= toi_da else ""


def ten_goc(ten):
	"""Tên món bỏ cỡ và đá/nóng ở cuối, để gom các mã của cùng một món."""
	t = _chu(ten)
	while True:
		n = _DUOI.sub("", t).strip(" ,-")
		if n == t or not n:
			return t
		t = n


def trang(loai, ten, anh, nhan="", mo_ta="", gia=0, gia_tu=0, den="", vi=None):
	"""Một trang quảng cáo. DANH SÁCH Ô ĐƯỢC PHÉP nằm gọn ở đây."""
	return {"loai": loai, "nhan": _chu(nhan, 40), "ten": _chu(ten), "mo_ta": _chu(mo_ta, 200), "anh": _anh(anh),
		"gia": _tien(gia), "gia_tu": 1 if gia_tu else 0, "den": str(den or "")[:10], "vi": vi or []}


def tu_banner(ds):
	"""Hình Marketing tự thiết kế: chữ đã nằm trong hình nên chỉ bày hình."""
	return [trang("hinh", x.get("mo_ta_anh") or x.get("tieu_de"), x.get("anh"), den=x.get("ket_thuc")) for x in ds or []]


def banner_quay(nd, hien, hom_nay):
	"""Banner đang hiện ở màn quầy, KÈM ngày kết thúc. `hien` là noi_dung_web.banner_hien, chỉ trả ô trang web
	cần vẽ nên không có ngày; màn khách nhớ danh sách tới ba ngày nên phải tự biết ngày gỡ."""
	han = {str(k.get("id") or ""): k.get("ket_thuc") for k in (nd or {}).get("khoi") or []}
	return tu_banner([dict(x, ket_thuc=han.get(x["id"])) for x in hien(nd, VI_TRI, str(hom_nay))])


def tu_mua(mua):
	"""Mỗi thẻ bánh mùa còn hàng một trang; thẻ có hình từng vị thì thêm một trang các vị."""
	ra = []
	mua = mua or {}
	den, nhan = mua.get("den_ngay") or "", mua.get("ten_mua") or ""
	for g in mua.get("nhom") or []:
		if g.get("het"):
			continue
		# Giá và chữ "Từ" cùng lấy từ cỡ CÒN BÁN: gia_tu của thẻ web tính cả cỡ đã hết (Codex #1450).
		gia = sorted({_tien(s.get("gia")) for s in g.get("sizes") or [] if not s.get("het") and _tien(s.get("gia"))})
		thap, tu = (gia[0] if gia else 0), len(gia) > 1
		mo_ta = "Nhận bánh đến hết ngày %s" % ngay_viet(den) if ngay_viet(den) else ""
		ra.append(trang("mua", g.get("ten"), g.get("anh"), nhan, mo_ta, thap, tu, den))
		# Ô hình nhỏ: bỏ chữ "Bánh" đầu tên cho vừa một dòng, cả trang đang nói về bánh.
		vi = [{"ten": re.sub(r"^Bánh\s+", "", _chu(v.get("ten"), 60)), "anh": _anh(v.get("anh"))} for v in g.get("vi_hinh") or [] if _anh(v.get("anh"))][:SO_VI]
		if len(vi) >= 3:
			ra.append(trang("vi", g.get("ten"), vi[0]["anh"], nhan, gia=thap, gia_tu=tu, den=den, vi=vi))
	return ra


def tu_mon_moi(ds_ma, hom_nay):
	"""ds_ma: [{ten, gia, anh, lap}] đã lọc mã bán tại quầy. Mới nhất đứng đầu.

	Một món nhiều mã thì tính theo mã LẬP SỚM NHẤT: thêm một cỡ cho bánh cũ không
	biến bánh đó thành món mới."""
	moc = str(hom_nay - datetime.timedelta(days=MOI_TRONG))
	gom = {}
	for x in ds_ma or []:
		k = ten_goc(x.get("ten")).lower()
		if k:
			gom.setdefault(k, []).append(x)
	ra = []
	for nhom in gom.values():
		lap = min(str(x.get("lap") or "")[:10] for x in nhom)
		gia = sorted({_tien(x.get("gia")) for x in nhom if x.get("ban") and _tien(x.get("gia"))})
		anh = next((_anh(x.get("anh")) for x in nhom if x.get("ban") and _anh(x.get("anh"))), "")
		if lap and lap >= moc and gia and anh:
			ra.append((lap, trang("moi", ten_goc(nhom[0].get("ten")), anh, "Món mới", gia=gia[0], gia_tu=len(gia) > 1)))
	ra.sort(key=lambda x: x[0], reverse=True)
	return [x[1] for x in ra][:TOI_DA_MOI]


def tu_uu_dai(khoi, trang_thai, hom_nay):
	return [trang("uu_dai", k.get("tieu_de"), k.get("anh"), "Ưu đãi", cau_dau(k.get("noi_dung")), den=k.get("ket_thuc"))
		for k in khoi or [] if k.get("loai") == "uu_dai" and k.get("hien") is True and trang_thai(k, str(hom_nay))[0] == "dang"]


def soan(banner=(), mua=(), moi=(), uu_dai=(), them=()):
	"""Ghép các nguồn thành một vòng: bỏ trang thiếu ảnh hay tên, bỏ hình trùng."""
	ra, thay = [], set()

	def nhan(ds, tran):
		for x in ds or []:
			khoa = (x["loai"] == "vi", x["anh"])
			if len(ra) >= tran or not x["anh"] or not x["ten"] or khoa in thay:
				continue
			thay.add(khoa)
			ra.append(x)

	nhan(list(banner) + list(mua) + list(moi) + list(uu_dai), TOI_DA)
	nhan(them, MUC_DU)
	return ra


# --------------------------------------------------------------- CHẠM HỆ

import frappe


def _an_toan(ten, ham):
	"""Một nguồn hỏng thì các nguồn khác vẫn chạy: màn khách không được trống."""
	try:
		return ham() or []
	except Exception:
		frappe.log_error(title="Màn hình khách: không đọc được " + ten, message=frappe.get_traceback())
		return []


def _the_banh():
	"""Thẻ Bánh khách đang thấy trên web (không gồm bánh mùa): [(thẻ, [mã])]."""
	from vagabond import banh_web

	if not banh_web.dang_dung():
		return []
	ds = frappe.get_all(banh_web.DT, filters={"trang_thai": banh_web.DANG_HIEN, "mua_vu": 0},
		fields=["ten", "trang_thai", "anh", "ma_hang", "dua_luc"], order_by="dua_luc desc", limit_page_length=0, ignore_permissions=True)
	return [(x, banh_web.tach_dong(x.get("ma_hang"))) for x in ds if banh_web.hien_duoc(x)]


def _ma_quay():
	"""Mã bán tại quầy, trừ bánh sỉ và bánh mùa. Gồm cả mã đã tắt để biết món có từ bao giờ."""
	from vagabond.ban_hang import THU_TU_NHOM

	ds = frappe.get_all("Item", filters={"item_group": ["in", [n for n in THU_TU_NHOM if n not in NHOM_BO]]},
		fields=["item_code", "item_name", "image", "standard_rate", "creation", "disabled", "is_sales_item"],
		limit_page_length=0, ignore_permissions=True)
	return [x for x in ds if not str(x.item_code).upper().startswith(("BAWS", "BASS"))]


def _mon_moi(the, hom_nay):
	from vagabond import banh_web

	ten_the = {ma: (bg["ten"], banh_web.doc_anh(bg["anh"])[0]["url"]) for bg, cac_ma in the for ma in cac_ma}
	ds = []
	for x in _ma_quay():
		ten, anh = ten_the.get(x.item_code) or (x.item_name, x.image)
		ban = not x.disabled and x.is_sales_item
		# Bánh ổ phải được Marketing bật trên web thì mới quảng cáo; món khác theo ảnh hồ sơ.
		if str(x.item_code).upper().startswith("BAWC") and x.item_code not in ten_the:
			ban = 0
		ds.append({"ten": ten, "gia": x.standard_rate, "anh": anh, "lap": x.creation, "ban": 1 if ban else 0})
	return tu_mon_moi(ds, hom_nay)


def _banh_web(the):
	from vagabond import banh_web

	ra = []
	gia = {}
	cac_ma = [ma for _bg, ds in the for ma in ds]
	if cac_ma:
		gia = {x.item_code: _tien(x.standard_rate) for x in frappe.get_all("Item",
			filters={"item_code": ["in", cac_ma], "disabled": 0, "is_sales_item": 1}, fields=["item_code", "standard_rate"],
			limit_page_length=0, ignore_permissions=True)}
	for bg, ds in the:
		co = sorted({gia[ma] for ma in ds if gia.get(ma)})
		if co:
			ra.append(trang("banh", bg["ten"], banh_web.doc_anh(bg["anh"])[0]["url"], "Đặt bánh trước", gia=co[0], gia_tu=len(co) > 1))
	return ra


@frappe.whitelist()
def quang_cao():
	"""Danh sách trang quảng cáo cho màn hình khách, tab Tính tiền gọi mười phút một lần."""
	from vagabond import ban_hang, mua_vu, noi_dung_web as nw

	ban_hang._kiem_quyen_ban()
	hom_nay = frappe.utils.getdate(frappe.utils.nowdate())
	the = _an_toan("thẻ Bánh", _the_banh)
	return {"ds": soan(
		banner=_an_toan("banner", lambda: banner_quay(nw._ban_cong_khai(), nw.banner_hien, hom_nay)),
		mua=_an_toan("bánh mùa", lambda: tu_mua(mua_vu.hang_theo_mua())),
		moi=_an_toan("món mới", lambda: _mon_moi(the, hom_nay)),
		uu_dai=_an_toan("ưu đãi", lambda: tu_uu_dai(nw._the_uu_dai_erp(), nw.trang_thai_muc, hom_nay)),
		them=_an_toan("bánh đang bán", lambda: _banh_web(the)),
	)}
