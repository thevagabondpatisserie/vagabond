"""Lịch sử đơn của thành viên trên trang /thanh-vien (v730).

Trước v730 trang hỏi thẳng Pancake "tìm theo số điện thoại", chỉ lấy 30 kết quả
của trang đầu: khách mua nhiều thì đơn mới rơi ra ngoài, đơn mua tại tiệm không
bao giờ hiện (anh Việt báo 07/12/2026: hồ sơ có hoá đơn tới cuối tháng 11 mà
trang dừng ở giữa tháng 9).

Từ v730:
  - nguồn chính là HOÁ ĐƠN BÁN của đúng khách đó trên hệ thống (đơn online lẫn
    mua tại tiệm), mới nhất ở trên, mỗi trang TRANG dòng, có "Xem thêm";
  - Pancake chỉ còn bổ sung trạng thái giao cho đơn online và đưa lên đơn vừa
    đặt chưa kịp có hoá đơn.

Phần THUẦN (không chạm Frappe) ở nửa trên, phần đọc hệ ở nửa dưới.
"""

import hashlib

TRANG = 20

# Hoá đơn được tính là một đơn của khách:
#   - không huỷ, không phải tờ trả hàng;
#   - đã ghi sổ, HOẶC còn nháp nhưng là đơn online (đơn online nằm ở dạng nháp
#     tới lúc kế toán ghi sổ cuối ngày). Hoá đơn nháp tại tiệm là bàn đang mở,
#     chưa phải đơn đã mua.
DK_HD = (
	"ifnull(vgb_huy, 0) = 0 and ifnull(is_return, 0) = 0 and (docstatus = 1 or "
	"(docstatus = 0 and (ifnull(custom_pancake_display_id, '') != '' or ifnull(custom_pancake_id, '') != '')))"
)

# Trạng thái Pancake nghĩa là đơn không còn: không đưa lên như một đơn mới.
NHAN_DA_HUY = ("Đã huỷ", "Đã xoá")


def _chu(v):
	return str(v or "").strip()


def khoa_dong(ten):
	"""Khoá ngắn của một dòng để trang chống lặp khi bấm Xem thêm. Không để lộ
	số hoá đơn nội bộ ra trang khách."""
	return hashlib.sha256(_chu(ten).encode("utf-8")).hexdigest()[:12]


def kenh_cua(hd):
	"""'online' khi hoá đơn mang số đơn Pancake, còn lại là mua 'tiem'."""
	return "online" if (_chu(hd.get("ma_hien")) or _chu(hd.get("ma_pk"))) else "tiem"


def trang_thai_hoa_don(kenh, ngay, hom_nay):
	"""Nhãn khi KHÔNG có trạng thái từ Pancake. Mua tại tiệm là đã xong; đơn
	online có ngày nhận đã qua là đã xong, chưa tới ngày là đang chuẩn bị."""
	if kenh == "tiem" or (_chu(ngay)[:10] and _chu(ngay)[:10] < _chu(hom_nay)[:10]):
		return {"nhan": "Hoàn tất", "mau": "xanh"}
	return {"nhan": "Đang chuẩn bị", "mau": "vang"}


def _so(v):
	try:
		return int(round(float(v or 0)))
	except (TypeError, ValueError):
		return 0


def _chi_so_pancake(don_pk):
	theo = {}
	for o in don_pk or []:
		for k in (_chu(o.get("ma_hien")), _chu(o.get("ma_don"))):
			if k:
				theo.setdefault(k, o)
	return theo


def dong_tu_hoa_don(hd, mon, hom_nay, pk=None):
	"""Một dòng lịch sử từ một hoá đơn. `pk` là đơn Pancake cùng số (nếu có)."""
	kenh = kenh_cua(hd)
	ngay = _chu(hd.get("posting_date"))[:10]
	if pk and pk.get("trang_thai"):
		tt = {"nhan": pk.get("trang_thai"), "mau": pk.get("mau_trang_thai") or "xam"}
	else:
		tt = trang_thai_hoa_don(kenh, ngay, hom_nay)
	return {
		"khoa": khoa_dong(hd.get("name")),
		"ma_don": _chu(hd.get("ma_hien")) or _chu(hd.get("ma_pk")),
		"kenh": kenh,
		"ngay_dat": ngay,
		"trang_thai": tt["nhan"],
		"mau_trang_thai": tt["mau"],
		"tong": _so(hd.get("rounded_total")) or _so(hd.get("grand_total")),
		"mon": [dict(m) for m in mon or []],
	}


def dong_tu_pancake(o):
	"""Đơn vừa đặt, Pancake đã có mà hệ thống chưa kịp có hoá đơn."""
	ma = _chu(o.get("ma_hien")) or _chu(o.get("ma_don"))
	return {
		"khoa": khoa_dong("pk:" + ma),
		"ma_don": ma,
		"kenh": "online",
		"ngay_dat": _chu(o.get("ngay_dat"))[:10],
		"trang_thai": o.get("trang_thai") or "",
		"mau_trang_thai": o.get("mau_trang_thai") or "xam",
		"tong": _so(o.get("tong")),
		"mon": [dict(m) for m in o.get("mon") or []],
	}


def ma_pancake_chua_khop(hoa_don, don_pk):
	"""Số đơn Pancake KHÔNG khớp hoá đơn nào của trang này: phải hỏi thêm hệ
	thống xem chúng đã có hoá đơn ở trang sau chưa, trước khi coi là đơn mới."""
	co = set()
	for hd in hoa_don or []:
		co.update(k for k in (_chu(hd.get("ma_hien")), _chu(hd.get("ma_pk"))) if k)
	ra = []
	for o in don_pk or []:
		ks = [k for k in (_chu(o.get("ma_hien")), _chu(o.get("ma_don"))) if k]
		if ks and not any(k in co for k in ks):
			ra.extend(ks)
	return sorted(set(ra))


def ghep(hoa_don, mon_theo_hd, don_pk, hom_nay, ma_da_co=()):
	"""Trang ĐẦU của lịch sử: hoá đơn (đã xếp mới nhất trước) ghép trạng thái
	Pancake, cộng các đơn Pancake chưa có hoá đơn nào.

	ma_da_co: số đơn Pancake đã có hoá đơn của khách ở NGOÀI trang này (kể cả
	hoá đơn đã huỷ), để không đưa cùng một đơn lên hai lần.
	"""
	theo_pk = _chi_so_pancake(don_pk)
	da_dung = set(_chu(x) for x in ma_da_co or [] if _chu(x))
	ra = []
	for hd in hoa_don or []:
		pk = None
		for k in (_chu(hd.get("ma_hien")), _chu(hd.get("ma_pk"))):
			if k:
				da_dung.add(k)
				pk = pk or theo_pk.get(k)
		ra.append(dong_tu_hoa_don(hd, (mon_theo_hd or {}).get(hd.get("name")), hom_nay, pk))
	moi = []
	for o in don_pk or []:
		ks = [k for k in (_chu(o.get("ma_hien")), _chu(o.get("ma_don"))) if k]
		if not ks or any(k in da_dung for k in ks):
			continue
		da_dung.update(ks)
		if o.get("trang_thai") in NHAN_DA_HUY:
			continue
		moi.append(dong_tu_pancake(o))
	# Đơn chưa có hoá đơn đứng trước khi cùng ngày; sorted giữ nguyên thứ tự gốc
	# của các dòng cùng ngày.
	return sorted(moi + ra, key=lambda d: d["ngay_dat"], reverse=True)


def gop_mon(dong_hd, ma_bo=()):
	"""Dòng hàng của nhiều hoá đơn thành {hoá đơn: [{"ma","ten","sl"}]}, gộp cùng
	mã trong một hoá đơn, giữ thứ tự dòng, bỏ các mã không phải món (phí giao)."""
	bo = set(ma_bo or ())
	ra, vi_tri = {}, {}
	for r in dong_hd or []:
		ma = _chu(r.get("item_code"))
		if not ma or ma in bo:
			continue
		hd = r.get("parent")
		k = (hd, ma)
		if k in vi_tri:
			vi_tri[k]["sl"] += _so(r.get("qty"))
			continue
		m = {"ma": ma, "ten": _chu(r.get("item_name")) or ma, "sl": _so(r.get("qty"))}
		vi_tri[k] = m
		ra.setdefault(hd, []).append(m)
	return {hd: [m for m in ds if m["sl"] > 0] for hd, ds in ra.items()}


# ------------------------------------------------------------------ chạm hệ

def _doc_hoa_don(khach, bat_dau, so_dong):
	import frappe

	return frappe.db.sql(
		"""
		select name, posting_date, rounded_total, grand_total,
		       ifnull(custom_pancake_display_id, '') ma_hien, ifnull(custom_pancake_id, '') ma_pk
		from `tabSales Invoice`
		where customer = %s and """ + DK_HD + """
		order by posting_date desc, creation desc, name desc
		limit %s offset %s
		""", (khach, int(so_dong), int(bat_dau)), as_dict=True)


def _dem_hoa_don(khach):
	import frappe

	return int(frappe.db.sql(
		"select count(*) from `tabSales Invoice` where customer = %s and " + DK_HD, (khach,))[0][0] or 0)


def _doc_mon(ten_hd):
	import frappe
	from vagabond.ban_hang import MA_PHI_GIAO

	if not ten_hd:
		return {}
	dong = frappe.db.sql(
		"""
		select parent, item_code, item_name, qty from `tabSales Invoice Item`
		where parenttype = 'Sales Invoice' and parent in %s order by parent, idx
		""", (tuple(ten_hd),), as_dict=True)
	return gop_mon(dong, (MA_PHI_GIAO,))


def _ma_da_co(khach, ds_ma):
	"""Trong các số đơn Pancake `ds_ma`, số nào ĐÃ có hoá đơn của khách này (mọi
	trạng thái, kể cả đã huỷ)."""
	import frappe

	if not ds_ma:
		return []
	ds = tuple(ds_ma)
	rs = frappe.db.sql(
		"""
		select ifnull(custom_pancake_display_id, ''), ifnull(custom_pancake_id, '')
		from `tabSales Invoice`
		where customer = %s and (custom_pancake_display_id in %s or custom_pancake_id in %s)
		""", (khach, ds, ds))
	return sorted({_chu(x) for r in rs for x in r if _chu(x)})


def _gan_anh(don):
	from vagabond import chon_mon, mau_banh

	anh = chon_mon.anh_theo_ma(m["ma"] for o in don for m in o["mon"])
	for o in don:
		for m in o["mon"]:
			m["hinh"] = anh.get(m["ma"], "") or m.get("hinh") or ""
			# Dòng "Chọn bánh màu ..." (v730): đánh dấu [tên màu, cỡ] để nút Mua lại
			# chọn lại đúng màu, trang khách không tự đọc tên món.
			mau = mau_banh.tach_mon_mau(m.get("ten"))
			if mau:
				m["mau"] = [mau[0], mau[1]]
	return don


def trang(khach, bat_dau=0, don_pk=None, hom_nay=None):
	"""Một trang lịch sử của khách `khach` (mã Customer lấy từ phiên đăng nhập,
	KHÔNG nhận từ trình duyệt). Trả {"don", "con_nua", "so_don"}.

	Trang đầu (bat_dau = 0) ghép thêm đơn Pancake; các trang sau chỉ là hoá đơn.
	Khách chưa có hồ sơ (khach rỗng) thì chỉ có đơn Pancake.
	"""
	import frappe

	bat_dau = max(0, int(bat_dau or 0))
	hom_nay = _chu(hom_nay) or frappe.utils.nowdate()
	hoa_don, tong = [], 0
	if khach:
		# Đọc dư một dòng để biết còn trang sau, không đếm lại.
		hoa_don = _doc_hoa_don(khach, bat_dau, TRANG + 1)
		tong = _dem_hoa_don(khach)
	con_nua = 1 if len(hoa_don) > TRANG else 0
	hoa_don = hoa_don[:TRANG]
	mon = _doc_mon([h["name"] for h in hoa_don])
	if bat_dau:
		don = [dong_tu_hoa_don(h, mon.get(h["name"]), hom_nay) for h in hoa_don]
		return {"don": _gan_anh(don), "con_nua": con_nua, "so_don": tong}
	da_co = _ma_da_co(khach, ma_pancake_chua_khop(hoa_don, don_pk)) if khach else []
	don = ghep(hoa_don, mon, don_pk, hom_nay, da_co)
	moi = sum(1 for d in don if d["khoa"] not in {khoa_dong(h["name"]) for h in hoa_don})
	return {"don": _gan_anh(don), "con_nua": con_nua, "so_don": tong + moi}
