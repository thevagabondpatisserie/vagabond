"""Menu đặt trước theo tháng (anh Việt chọn 27/12/2026).

Trước bản này web nhận ngày xa theo vỏ đang có trong tủ hôm nay, nên bánh hôm nay hết vỏ thì mất
khỏi cả tháng sau dù bếp vẫn làm kịp. Từ v1100:

- máy soạn sẵn menu của tháng từ bánh BÁN ĐỀU trong 60 ngày qua, kèm số gợi ý mỗi ngày cho từng cỡ;
- quản lý (cùng vai được đổi ngày cuối, btp.VAI_SUA_WEB_XA) xem, bỏ bớt, sửa số rồi duyệt ở nút Đổi
  trên màn Kiểm bánh. Chưa duyệt thì KHÔNG đổi gì trên web: máy chỉ soạn, người quyết;
- duyệt xong web nhận tháng đó đúng theo menu (dat_xa_web.tran_theo_thang) và ngày cuối tự dời tới
  hết tháng nếu đang gần hơn;
- từ ngày 20 máy nhắc người giữ mảng "Menu đặt trước trên web" (nguoi_giu) duyệt tháng sau, 3 ngày
  một lần tới khi duyệt xong.

Menu nằm chung khối cài đặt với ngày cuối và trần (dat_xa_web), để cửa giữ hàng đọc một lần dưới
khoá là thấy đủ.
"""
import json
from calendar import monthrange
from datetime import date, timedelta

import frappe

SO_NGAY_BAN = 60
# Bán đều: có bán ít nhất 8 ngày trong 60 ngày và lần cuối trong 21 ngày. Cỡ: ít nhất 3 ngày.
BANH_IT_NHAT, LAN_CUOI, CO_IT_NHAT = 8, 21, 3
NHAC_TU_NGAY, NHAC_CACH = 20, 3
# Tháng này còn dưới một tuần nhận xa thì thôi, chỉ đưa tháng sau.
CON_IT_NHAT = 7


# ------------------------------------------------------------------ phần thuần

def ngay_dau_cuoi(thang):
	"""(ngày đầu, ngày cuối) của "2027-01". THUẦN."""
	dau = date.fromisoformat(str(thang) + "-01")
	return dau, dau.replace(day=monthrange(dau.year, dau.month)[1])


def ten_thang(thang):
	return "tháng %d/%s" % (int(thang[5:7]), thang[:4])


def thang_can(nay):
	"""Các tháng đang duyệt được: tháng này nếu còn ít nhất một tuần nhận xa, và tháng sau nếu lịch
	web đã với tới hết tháng đó. THUẦN."""
	from vagabond import dat_xa_web
	from vagabond.ton_don_web import SO_NGAY_DAT_TRUOC

	tu = nay + timedelta(days=SO_NGAY_DAT_TRUOC + 1)
	ra = []
	for t in dict.fromkeys((nay.strftime("%Y-%m"), (nay.replace(day=1) + timedelta(days=32)).strftime("%Y-%m"))):
		dau, cuoi = ngay_dau_cuoi(t)
		if (cuoi - max(dau, tu)).days + 1 >= CON_IT_NHAT and cuoi <= nay + timedelta(days=dat_xa_web.XA_NHAT):
			ra.append(t)
	return ra


def tinh_trang(ch, nay):
	"""[{"thang", "ten", "duyet", "nguoi", "luc", "lan", "so_co"}] các tháng đang duyệt được. THUẦN."""
	ra = []
	for t in thang_can(nay):
		m = (ch.get("menu") or {}).get(t)
		ra.append({"thang": t, "ten": ten_thang(t), "duyet": 1 if m else 0, "nguoi": (m or {}).get("nguoi") or "", "luc": (m or {}).get("luc") or "", "lan": (m or {}).get("lan") or 0,
			"so_co": len((m or {}).get("ma") or {})})
	return ra


def goi_y_so(cac_ngay, tran):
	"""Số gợi ý mỗi ngày của một cỡ: số bán của ngày bán nhiều (chín trong mười ngày có bán không vượt),
	ít nhất 2, không quá trần chung đang đặt. THUẦN. `cac_ngay` là số bán của từng ngày có bán."""
	ds = sorted(cac_ngay)
	if not ds:
		return 0
	return max(1, min(int(tran), max(2, int(ds[int(len(ds) * 0.9)]))))


def soan(mon, ban, menu, tran, nay):
	"""Danh sách bánh của một tháng để người duyệt xem. THUẦN.

	`mon` [(mã, tên, ảnh)] các mã chọn được; `ban` {mã: {ngày iso: số bán}} trong 60 ngày; `menu` là
	{mã: số} đã duyệt, hoặc None khi chưa duyệt (máy tự chọn). Bánh bán đều trước, bán nhiều trước."""
	from vagabond.kiem_banh import _tach_ten_size

	nhom = {}
	for ma, ten, anh in mon:
		goc, cm = _tach_ten_size(ten)
		b = nhom.setdefault(goc.lower(), {"ten": goc or ten, "anh": "", "sizes": []})
		b["anh"] = b["anh"] or anh or ""
		ngay = {d: so for d, so in (ban.get(ma) or {}).items() if so > 0}
		trung = next((s for s in b["sizes"] if s["cm"] == cm), None)
		if trung and not (menu or {}).get(ma):
			# Hai mã cùng một cỡ (mã cũ còn trên bảng BTP): chỉ giữ mã đang bán.
			if not ngay or (menu or {}).get(trung["ma"]):
				continue
			if not trung["ngay"]:
				b["sizes"].remove(trung)
		b["sizes"].append({"ma": ma, "cm": cm, "ngay": ngay, "ban": int(sum(ngay.values()))})
	ra = []
	for b in nhom.values():
		co_ban = {d for s in b["sizes"] for d in s["ngay"]}
		deu = len(co_ban) >= BANH_IT_NHAT and max(co_ban) >= (nay - timedelta(days=LAN_CUOI)).isoformat()
		nhieu = max(len(s["ngay"]) for s in b["sizes"])
		sizes = []
		for s in sorted(b["sizes"], key=lambda s: (s["cm"], s["ma"])):
			goi = goi_y_so(s["ngay"].values(), tran)
			# Cỡ bán ít thì để 0; bánh bán đều mà cỡ nào cũng ít thì giữ cỡ bán nhiều ngày nhất.
			if len(s["ngay"]) < CO_IT_NHAT and len(s["ngay"]) < nhieu:
				goi = 0
			sizes.append({"ma": s["ma"], "cm": s["cm"], "ban": s["ban"], "goi_y": goi,
				"so": menu.get(s["ma"], 0) if menu is not None else (goi if deu else 0)})
		ra.append({"ten": b["ten"], "anh": b["anh"], "deu": 1 if deu else 0, "ban": sum(s["ban"] for s in sizes),
			"chon": 1 if any(s["so"] > 0 for s in sizes) else 0, "sizes": sizes})
	return sorted(ra, key=lambda b: (-b["deu"], -b["ban"], b["ten"]))


def kiem_menu(so, duoc):
	"""{mã: số} sạch để lưu. THUẦN. Mã ngoài `duoc`, số không phải 0 tới 50, menu trống thì LoiDatXa."""
	from vagabond.dat_xa_web import TRAN_TOI_DA, LoiDatXa

	if not isinstance(so, dict):
		raise LoiDatXa("Menu chưa đọc được, vui lòng mở lại.")
	ra = {}
	for ma, n in so.items():
		chu = str(n if n is not None else "").strip()
		if not chu.isdigit() or int(chu) > TRAN_TOI_DA:
			raise LoiDatXa("Số bánh mỗi ngày là số từ 0 tới %d." % TRAN_TOI_DA)
		if not int(chu):
			continue
		if ma not in duoc:
			raise LoiDatXa("Có bánh vừa được gỡ khỏi bảng BTP. Vui lòng mở lại menu rồi duyệt.")
		ra[str(ma)] = int(chu)
	if not ra:
		raise LoiDatXa("Menu chưa có bánh nào. Muốn web không nhận ngày xa thì đặt số bánh tối đa là 0 ở phần Đổi.")
	return ra


def can_nhac(ch, nay):
	"""Tháng cần nhắc duyệt hôm nay, hoặc None. THUẦN. Tháng này chưa duyệt thì nhắc luôn, tháng sau từ
	ngày 20; ba ngày một lần. Web đang đóng ngày xa (trần 0, trống ngày cuối) thì không nhắc."""
	if not ch.get("den") or int(ch.get("tran") or 0) <= 0:
		return None
	for t in thang_can(nay):
		if t in (ch.get("menu") or {}) or (t != nay.strftime("%Y-%m") and nay.day < NHAC_TU_NGAY):
			continue
		cu = (ch.get("nhac") or {}).get(t)
		if not cu or (nay - date.fromisoformat(cu)).days >= NHAC_CACH:
			return t
	return None


# ------------------------------------------------------------------ phần chạm hệ

def _chan():
	from vagabond import btp

	if not btp._duoc_sua_web_xa():
		frappe.throw("Menu đặt trước do bếp trưởng, bếp phó hoặc quản lý bán hàng, cửa hàng duyệt.", frappe.PermissionError)


def _mon(nay):
	"""[(mã, tên, ảnh)] các mã có trên bảng BTP và còn trong danh mục, bỏ bánh sỉ và bánh theo mùa (cùng luật dat_xa_web)."""
	from vagabond import dat_xa_web

	dong = frappe.get_single("BTP Banh O").dong
	ten, mua = dat_xa_web.doc_mon(dong, nay)
	duoc = dat_xa_web.loc_ma(dong, ten, mua, ca_het_vo=True)
	anh = {str(d.ma_hang): d.get("hinh") or "" for d in dong}
	return [(ma, t, anh.get(ma, "")) for ma, t in duoc.items() if ma in ten]


def _ban(cac_ma, nay):
	"""{mã: {ngày iso: số bán}} từ hoá đơn đã ghi sổ của 60 ngày trước hôm nay, mọi kênh; hàng trả thì trừ."""
	if not cac_ma:
		return {}
	ra = {}
	for r in frappe.db.sql("""select i.item_code ma, s.posting_date ngay, sum(i.stock_qty) so
		from `tabSales Invoice Item` i join `tabSales Invoice` s on s.name = i.parent
		where s.docstatus = 1 and s.posting_date >= %s and s.posting_date < %s and i.item_code in %s
		group by i.item_code, s.posting_date""", (str(nay - timedelta(days=SO_NGAY_BAN)), str(nay), tuple(cac_ma)), as_dict=True):
		ra.setdefault(str(r["ma"]), {})[str(r["ngay"])] = float(r["so"] or 0)
	return ra


def _kiem_thang(thang, nay):
	if thang not in thang_can(nay):
		frappe.throw("Tháng này chưa mở hoặc đã hết hạn duyệt menu. Vui lòng mở lại màn Kiểm bánh.")


@frappe.whitelist()
def xem(thang=None):
	"""Menu của một tháng: bản đã duyệt, hoặc bản máy soạn sẵn khi chưa duyệt."""
	from vagabond import dat_xa_web, ton_don_web

	_chan()
	nay = ton_don_web.hom_nay()
	_kiem_thang(thang, nay)
	ch = dat_xa_web.cau_hinh()
	cu = ch["menu"].get(thang)
	mon = _mon(nay)
	tt = next(t for t in tinh_trang(ch, nay) if t["thang"] == thang)
	return dict(tt, den=ngay_dau_cuoi(thang)[1].isoformat(), dong=0 if ch["tran"] > 0 else 1,
		banh=soan(mon, _ban([m[0] for m in mon], nay), cu["ma"] if cu else None, ch["tran"] or dat_xa_web.MAC_DINH["tran"], nay))


@frappe.whitelist(methods=["POST"])
def duyet(thang=None, so=None, lan=None):
	"""Duyệt menu một tháng. `so` JSON {mã: số bánh mỗi ngày}; `lan` là số lần duyệt của bản màn đang xem, để
	hai người mở cùng lúc không đè nhau."""
	from frappe.utils import now_datetime

	from vagabond import btp, dat_xa_web, ton_don_web

	_chan()
	nay = ton_don_web.hom_nay()
	_kiem_thang(thang, nay)
	# Xếp hàng với cửa giữ hàng và người duyệt khác: đọc có khoá rồi mới so và ghi.
	ch = dat_xa_web.cau_hinh(khoa=True)
	cu = ch["menu"].get(thang)
	# Đếm lần, không so giờ: hai lần duyệt trong cùng một giây vẫn là hai bản (Codex, PR 1082).
	da_duyet = (cu or {}).get("lan") or 0
	if str(da_duyet) != str(lan or 0):
		frappe.throw("Menu %s vừa được %s duyệt. Vui lòng mở lại để xem bản mới." % (ten_thang(thang), (cu or {}).get("nguoi") or "người khác"))
	if ch["tran"] <= 0:
		frappe.throw("Web đang đóng nhận ngày xa. Vui lòng đặt lại số bánh tối đa một ngày lớn hơn 0 trước khi duyệt menu.")
	try:
		ma = kiem_menu(json.loads(so) if isinstance(so, str) else so, {m[0] for m in _mon(nay)})
	except ValueError as e:
		frappe.throw(str(e) if isinstance(e, dat_xa_web.LoiDatXa) else "Menu chưa đọc được, vui lòng mở lại.")
	cuoi = ngay_dau_cuoi(thang)[1]
	ten = frappe.db.get_value("User", frappe.session.user, "full_name") or frappe.session.user
	moi = {t: v for t, v in ch["menu"].items() if t >= nay.strftime("%Y-%m")}
	moi[thang] = {"ma": ma, "nguoi": ten, "luc": str(now_datetime())[:19], "lan": da_duyet + 1}
	dat_xa_web.ghi(dict(ch, menu=moi, den=max(ch["den"] or cuoi, cuoi), nhac={t: v for t, v in ch["nhac"].items() if t in moi and t != thang}))
	frappe.get_doc({"doctype": "Comment", "comment_type": "Info", "reference_doctype": "BTP Banh O", "reference_name": "BTP Banh O",
		"content": "Duyệt menu đặt trước %s: %d cỡ bánh, web nhận tới %s - %s" % (ten_thang(thang), len(ma),
			max(ch["den"] or cuoi, cuoi).strftime("%d/%m/%Y"), frappe.session.user)}).insert(ignore_permissions=True)
	frappe.db.commit()
	return btp.bang_btp()


def con_cho(nguon):
	"""Tin nhắc còn đúng không lúc gửi: tháng đó chưa duyệt (kenh_zalo.DIEU_KIEN)."""
	from vagabond import dat_xa_web

	return str(nguon) not in dat_xa_web.cau_hinh()["menu"]


def nhac_duyet():
	"""08:40 mỗi sáng: tới kỳ mà tháng sau chưa duyệt menu thì nhắc người giữ mảng, link mở thẳng menu."""
	from vagabond import dat_xa_web, kenh_zalo, nhan_su, ton_don_web

	nay = ton_don_web.hom_nay()
	ch = dat_xa_web.cau_hinh(khoa=True)
	thang = can_nhac(ch, nay)
	if not thang:
		return None
	ten = kenh_zalo.bao_hoac_ghi_loi("viec", "ban_hang", "Duyệt menu đặt trước %s" % ten_thang(thang),
		["Máy đã soạn sẵn từ các bánh bán đều trong %d ngày qua." % SO_NGAY_BAN,
			"Bỏ bánh tháng đó không làm, sửa số nếu cần, rồi bấm Duyệt menu. Khách đặt trên web theo đúng menu này."],
		link="%s/kiem-banh?menu=%s" % (nhan_su.link_app(), thang), khoa="menu_dat_truoc:%s:%s" % (thang, nay.isoformat()),
		nguon=thang, kiem="menu_dat_truoc_con_cho", ma_tin="bh_menu_dat_truoc", mang="bh_menu_web", vao_nhom=0)
	# Tin chưa ghi được thì sáng mai nhắc lại, không tính là đã nhắc.
	if ten:
		dat_xa_web.ghi(dict(ch, nhac=dict(ch["nhac"], **{thang: nay.isoformat()})))
	frappe.db.commit()
	return ten
