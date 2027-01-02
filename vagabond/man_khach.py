"""Quảng cáo trên màn hình phụ quay ra khách ở quầy (anh Việt 01/01/2027).

"Lúc mà tính tiền thì bill hiện một bên, rồi một bên nữa thì chạy chương trình
quảng cáo, hộp bánh Tết, rồi món mới."

Trang /man-hinh-khach KHÔNG gọi API nào (xem đầu tệp đó). Tab Tính tiền đã đăng
nhập gọi `quang_cao` rồi phát danh sách sang qua BroadcastChannel; trang khách nhớ
lại trên máy để lúc rảnh vẫn chạy.

Không ai phải khai: bốn nguồn đều đang có sẵn.
1. Banner Marketing đặt ở "Màn hình quầy" (Biên tập web, thẻ Banner), đứng đầu.
2. Bánh của mùa đang bán, đúng những thẻ trang đặt bánh đang hiện (mua_vu.hang_theo_mua).
3. Món mới: mã lập trong 60 ngày, CHÍNH QUẦY ĐÓ đang bán.
4. Ưu đãi đang chạy có ảnh.
Ít hơn MUC_DU trang thì thêm món quầy đang có, bán chạy đứng trước.

Anh Việt 02/01/2027: "phải quảng cáo những món gì đang bán chứ, đang có tồn chẳng hạn".
Trước đó cứ mã mới lập là lên, nên lọt cả mã lập riêng cho một sự kiện. Nay món lấy từ
đúng danh sách tab Tại quầy trên web (kiem_kho.con_tren_quay_web): bánh theo Kiểm bánh
của quầy còn hàng, đồ uống đang bật trên menu, giá của chính điểm đó.

Chỉ trả thứ khách đã thấy trên web, trên thực đơn: tên, giá bán, ảnh, ngày.
"""

import datetime
import re

MOI_TRONG = 60  # ngày kể từ lúc lập mã, còn gọi là món mới
TOI_DA = 12
TOI_DA_MOI = 5
MUC_DU = 10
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
	"""ds_ma: [{ten, gia, anh, lap, ban}], ban = 1 khi quầy đang có. Mới nhất đứng đầu.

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
			ra.append((lap, trang("moi", ten_goc(nhom[0].get("ten")), anh, "Món mới", gia=gia[0], gia_tu=len(gia) > 1, den=hom_nay)))
	ra.sort(key=lambda x: x[0], reverse=True)
	return [x[1] for x in ra][:TOI_DA_MOI]


def tu_quay(quay, hom_nay):
	"""Món quầy đang có: bánh còn hàng và đồ uống bán chạy, bán chạy đứng trước, rồi tới bánh còn nhiều.
	Các cỡ của một món chỉ lên một trang. Hết ngày là gỡ: tồn hôm qua không nói gì về hôm nay."""
	quay = quay or {}
	hang = {ma: i for i, ma in enumerate(quay.get("hot") or [])}
	ds = list(quay.get("mon") or []) + [x for x in quay.get("do_uong") or [] if x.get("ma") in hang]
	ds.sort(key=lambda x: (hang.get(x.get("ma"), len(hang)), -_tien(x.get("con"))))
	gom = {}
	for x in ds:
		if _tien(x.get("gia")) and _anh(x.get("anh")):
			gom.setdefault(ten_goc(x.get("ten")).lower(), []).append(x)
	ra = []
	for nhom in gom.values():
		gia = sorted({_tien(x["gia"]) for x in nhom})
		ra.append(trang("banh", ten_goc(nhom[0]["ten"]), nhom[0]["anh"], "Đang có tại quầy", gia=gia[0], gia_tu=len(gia) > 1, den=hom_nay))
	return ra


def tu_uu_dai(khoi, trang_thai, hom_nay):
	return [trang("uu_dai", k.get("tieu_de"), k.get("anh"), "Ưu đãi", cau_dau(k.get("noi_dung")), den=k.get("ket_thuc"))
		for k in khoi or [] if k.get("loai") == "uu_dai" and k.get("hien") is True and trang_thai(k, str(hom_nay))[0] == "dang"]


def soan(banner=(), mua=(), moi=(), uu_dai=(), them=()):
	"""Ghép các nguồn thành một vòng: bỏ trang thiếu ảnh hay tên, bỏ món trùng (cùng hình hoặc cùng tên)."""
	ra, thay = [], set()

	def nhan(ds, tran):
		for x in ds or []:
			vi = x["loai"] == "vi"
			khoa = {(vi, x["anh"]), (vi, x["ten"].lower())}
			if len(ra) >= tran or not x["anh"] or not x["ten"] or khoa & thay:
				continue
			thay.update(khoa)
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


def _quay(diem):
	"""Danh sách món của MỘT quầy, đúng bản tab Tại quầy trên web đang bày."""
	from vagabond import kiem_kho

	ma = str(diem or "").strip().upper()
	return next((q for q in kiem_kho.con_tren_quay_web().get("quay") or [] if ma and q.get("ma") == ma), {})


def _ma_quay():
	"""Mã bán tại quầy, trừ bánh sỉ và bánh mùa. Gồm cả mã đã tắt để biết món có từ bao giờ."""
	from vagabond.ban_hang import THU_TU_NHOM

	ds = frappe.get_all("Item", filters={"item_group": ["in", [n for n in THU_TU_NHOM if n not in NHOM_BO]]},
		fields=["item_code", "item_name", "creation"],
		limit_page_length=0, ignore_permissions=True)
	return [x for x in ds if not str(x.item_code).upper().startswith(("BAWS", "BASS"))]


def _mon_moi(quay, hom_nay):
	co = {x["ma"]: x for x in list((quay or {}).get("mon") or []) + list((quay or {}).get("do_uong") or [])}
	if not co:
		return []
	ds = []
	for x in _ma_quay():
		q = co.get(x.item_code) or {}
		ds.append({"ten": q.get("ten") or x.item_name, "gia": q.get("gia"), "anh": q.get("anh"), "lap": x.creation, "ban": 1 if q else 0})
	return tu_mon_moi(ds, hom_nay)


@frappe.whitelist()
def quang_cao(diem=None):
	"""Danh sách trang quảng cáo cho màn hình khách của một điểm bán, tab Tính tiền gọi năm phút một lần.
	Không rõ điểm (app bản cũ) thì không biết quầy còn gì: chỉ chạy banner, bánh mùa, ưu đãi."""
	from vagabond import ban_hang, mua_vu, noi_dung_web as nw

	ban_hang._kiem_quyen_ban()
	hom_nay = frappe.utils.getdate(frappe.utils.nowdate())
	quay = _an_toan("món tại quầy", lambda: _quay(diem)) or {}
	return {"ds": soan(
		banner=_an_toan("banner", lambda: banner_quay(nw._ban_cong_khai(), nw.banner_hien, hom_nay)),
		mua=_an_toan("bánh mùa", lambda: tu_mua(mua_vu.hang_theo_mua())),
		moi=_an_toan("món mới", lambda: _mon_moi(quay, hom_nay)),
		uu_dai=_an_toan("ưu đãi", lambda: tu_uu_dai(nw._the_uu_dai_erp(), nw.trang_thai_muc, hom_nay)),
		them=_an_toan("món đang có", lambda: tu_quay(quay, hom_nay)),
	)}
