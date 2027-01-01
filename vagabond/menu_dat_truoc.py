"""Menu đặt trước theo tháng (anh Việt chọn 27/12/2026).

Trước bản này web nhận ngày xa theo vỏ đang có trong tủ hôm nay, nên bánh hôm nay hết vỏ thì mất
khỏi cả tháng sau dù bếp vẫn làm kịp. Từ v1100:

- máy soạn sẵn menu của tháng từ bánh BÁN ĐỀU trong 60 ngày qua, kèm số gợi ý mỗi ngày cho từng cỡ;
- quản lý (cùng vai được đổi ngày cuối, btp.VAI_SUA_WEB_XA) xem, bỏ bớt, sửa số rồi duyệt ở nút Đổi
  trên màn Kiểm bánh. Chưa duyệt thì KHÔNG đổi gì trên web: máy chỉ soạn, người quyết;
- duyệt xong web nhận tháng đó đúng theo menu (dat_xa_web.tran_theo_thang) và ngày cuối tự dời tới
  hết kỳ nếu đang gần hơn.

Từ v1334 (anh Việt chốt 31/12/2026) mỗi lần chỉ mở NỬA THÁNG: kỳ là ngày 1 tới 15, ngày 16 tới cuối
tháng. Menu vẫn lưu theo tháng, nửa sau mở lên có sẵn menu nửa đầu để duyệt tiếp. Trước kỳ mới 7 ngày
máy nhắc người giữ mảng "Menu đặt trước trên web" (nguoi_giu), 3 ngày một lần tới khi duyệt xong.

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
NHAC_TRUOC, NHAC_CACH = 7, 3
# Nửa tháng này còn dưới 3 ngày nhận xa thì thôi, chỉ đưa nửa kế tiếp.
CON_IT_NHAT = 3


# ------------------------------------------------------------------ phần thuần

def ngay_dau_cuoi(ky):
	"""(ngày đầu, ngày cuối) của kỳ "2027-01-01" (nửa đầu, ngày 1 tới 15) hay "2027-01-16" (nửa sau). THUẦN."""
	dau = date.fromisoformat(str(ky))
	return dau, dau.replace(day=15 if dau.day <= 15 else monthrange(dau.year, dau.month)[1])


def ky_cua(ng):
	"""Khoá kỳ của một ngày: ngày đầu của nửa tháng đó. THUẦN."""
	return ng.replace(day=1 if ng.day <= 15 else 16).isoformat()


def ten_ky(ky):
	return "nửa %s tháng %d/%s" % ("đầu" if ky[8:] == "01" else "sau", int(ky[5:7]), ky[:4])


def ky_can(nay):
	"""Các kỳ đang duyệt được: nửa tháng này nếu còn vài ngày nhận xa, và nửa tháng kế tiếp. THUẦN."""
	from vagabond.ton_don_web import SO_NGAY_DAT_TRUOC

	nua = ky_cua(nay)
	cuoi = ngay_dau_cuoi(nua)[1]
	ra = [nua] if (cuoi - nay).days - SO_NGAY_DAT_TRUOC >= CON_IT_NHAT else []
	return ra + [ky_cua(cuoi + timedelta(days=1))]


def da_duyet(ch, ky):
	"""Kỳ đã mở chưa. THUẦN. Menu lưu theo THÁNG, hai nửa dùng chung: nửa đầu mở khi tháng có menu;
	nửa sau mở khi đã duyệt tới hết tháng (`toi`). Không suy từ ngày cuối: bản trước v1334 duyệt là tự dời
	ngày cuối tới hết tháng, chưa ai duyệt nửa sau cả (Codex, PR 1350)."""
	menu = (ch.get("menu") or {}).get(ky[:7])
	if not menu:
		return False
	cuoi = ngay_dau_cuoi(ky)[1]
	return cuoi.day == 15 or (menu.get("toi") or "") >= cuoi.isoformat()


def tim_ky(chu, ch, nay):
	"""Kỳ ứng với `chu`, hoặc None. THUẦN. Link trong tin gửi trước v1334 chỉ có tháng ("2027-01"):
	lấy nửa chưa duyệt của tháng đó, duyệt cả rồi thì nửa đầu tiên còn mở."""
	cac = ky_can(nay)
	if chu in cac:
		return chu
	trong = [k for k in cac if k[:7] == str(chu or "")]
	return next((k for k in trong if not da_duyet(ch, k)), trong[0] if trong else None)


def tinh_trang(ch, nay):
	"""[{"thang" (khoá kỳ), "ten", "duyet", "co_menu", "nguoi", "luc", "lan", "so_co"}] các kỳ đang duyệt được. THUẦN."""
	ra = []
	for k in ky_can(nay):
		m = (ch.get("menu") or {}).get(k[:7]) or {}
		ra.append({"thang": k, "ten": ten_ky(k), "duyet": 1 if da_duyet(ch, k) else 0, "co_menu": 1 if m else 0, "nguoi": m.get("nguoi") or "",
			"luc": m.get("luc") or "", "lan": m.get("lan") or 0, "so_co": len(m.get("ma") or {})})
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
	"""Kỳ cần nhắc duyệt hôm nay, hoặc None. THUẦN. Nửa tháng này chưa duyệt thì nhắc luôn, nửa kế tiếp
	từ 7 ngày trước khi bắt đầu; ba ngày một lần. Web đang đóng ngày xa (trần 0, trống ngày cuối) thì không nhắc."""
	if not ch.get("den") or int(ch.get("tran") or 0) <= 0:
		return None
	for k in ky_can(nay):
		if da_duyet(ch, k) or (date.fromisoformat(k) - nay).days > NHAC_TRUOC:
			continue
		cu = (ch.get("nhac") or {}).get(k)
		if not cu or (nay - date.fromisoformat(cu)).days >= NHAC_CACH:
			return k
	return None


def loi_nhac(ch, ky):
	"""Hai dòng của tin nhắc: việc cần làm và vì sao phải duyệt. THUẦN."""
	co = (ch.get("menu") or {}).get(ky[:7])
	return [("Menu nửa đầu tháng được giữ sẵn." if co else "Máy đã soạn sẵn từ các bánh bán đều trong %d ngày qua." % SO_NGAY_BAN)
			+ " Bỏ bánh không làm, sửa số nếu cần, rồi bấm Duyệt menu.",
		"Chưa duyệt thì khách chỉ đặt được trên web tới hết ngày %s." % ch["den"].strftime("%d/%m") if ch["den"] < date.fromisoformat(ky)
			else "Chưa duyệt thì web nhận tới hết ngày %s theo menu nửa đầu tháng." % ch["den"].strftime("%d/%m") if co
			else "Chưa duyệt thì web chỉ nhận ngày xa cho bánh còn BTP trong tủ, bánh hết BTP khách không đặt được."]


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


def _ky(thang, ch, nay):
	ky = tim_ky(thang, ch, nay)
	if not ky:
		frappe.throw("Kỳ này chưa mở hoặc đã hết hạn duyệt menu. Vui lòng mở lại màn Kiểm bánh.")
	return ky


@frappe.whitelist()
def xem(thang=None):
	"""Menu của một kỳ: bản đã duyệt của tháng đó, hoặc bản máy soạn sẵn khi tháng chưa có menu."""
	from vagabond import dat_xa_web, ton_don_web

	_chan()
	nay = ton_don_web.hom_nay()
	ch = dat_xa_web.cau_hinh()
	ky = _ky(thang, ch, nay)
	cu = ch["menu"].get(ky[:7])
	mon = _mon(nay)
	tt = next(t for t in tinh_trang(ch, nay) if t["thang"] == ky)
	return dict(tt, den=ngay_dau_cuoi(ky)[1].isoformat(), dong=0 if ch["tran"] > 0 else 1,
		banh=soan(mon, _ban([m[0] for m in mon], nay), cu["ma"] if cu else None, ch["tran"] or dat_xa_web.MAC_DINH["tran"], nay))


@frappe.whitelist(methods=["POST"])
def duyet(thang=None, so=None, lan=None):
	"""Duyệt menu một kỳ (khoá kỳ ở `thang`). `so` JSON {mã: số bánh mỗi ngày}; `lan` là số lần duyệt của bản màn đang xem, để
	hai người mở cùng lúc không đè nhau."""
	from frappe.utils import now_datetime

	from vagabond import btp, dat_xa_web, ton_don_web

	_chan()
	nay = ton_don_web.hom_nay()
	# Xếp hàng với cửa giữ hàng và người duyệt khác: đọc có khoá rồi mới so và ghi.
	ch = dat_xa_web.cau_hinh(khoa=True)
	# Màn gửi đúng khoá kỳ đang xem; khoá chỉ có tháng thì không đoán hộ nửa nào.
	ky = _ky(thang if len(str(thang or "")) == 10 else None, ch, nay)
	thang = ky[:7]
	cu = ch["menu"].get(thang)
	# Đếm lần, không so giờ: hai lần duyệt trong cùng một giây vẫn là hai bản (Codex, PR 1082).
	lan_cu = (cu or {}).get("lan") or 0
	if str(lan_cu) != str(lan or 0):
		frappe.throw("Menu %s vừa được %s duyệt. Vui lòng mở lại để xem bản mới." % (ten_ky(ky), (cu or {}).get("nguoi") or "người khác"))
	if ch["tran"] <= 0:
		frappe.throw("Web đang đóng nhận ngày xa. Vui lòng đặt lại số bánh tối đa một ngày lớn hơn 0 trước khi duyệt menu.")
	try:
		ma = kiem_menu(json.loads(so) if isinstance(so, str) else so, {m[0] for m in _mon(nay)})
	except ValueError as e:
		frappe.throw(str(e) if isinstance(e, dat_xa_web.LoiDatXa) else "Menu chưa đọc được, vui lòng mở lại.")
	cuoi = ngay_dau_cuoi(ky)[1]
	ten = frappe.db.get_value("User", frappe.session.user, "full_name") or frappe.session.user
	moi = {t: v for t, v in ch["menu"].items() if t >= nay.strftime("%Y-%m")}
	moi[thang] = {"ma": ma, "nguoi": ten, "luc": str(now_datetime())[:19], "lan": lan_cu + 1,
		"toi": max((cu or {}).get("toi") or "", cuoi.isoformat())}
	dat_xa_web.ghi(dict(ch, menu=moi, den=max(ch["den"] or cuoi, cuoi), nhac={t: v for t, v in ch["nhac"].items() if t > ky}))
	frappe.get_doc({"doctype": "Comment", "comment_type": "Info", "reference_doctype": "BTP Banh O", "reference_name": "BTP Banh O",
		"content": "Duyệt menu đặt trước %s: %d cỡ bánh, web nhận tới %s - %s" % (ten_ky(ky), len(ma),
			max(ch["den"] or cuoi, cuoi).strftime("%d/%m/%Y"), frappe.session.user)}).insert(ignore_permissions=True)
	frappe.db.commit()
	return btp.bang_btp()


def con_cho(nguon):
	"""Tin nhắc còn đúng không lúc gửi: kỳ đó chưa duyệt (kenh_zalo.DIEU_KIEN). Tin xếp trước v1334 ghi tháng."""
	from vagabond import dat_xa_web

	nguon = str(nguon)
	return not da_duyet(dat_xa_web.cau_hinh(), nguon if len(nguon) == 10 else nguon + "-01")


def nhac_duyet():
	"""08:40 mỗi sáng: sắp tới nửa tháng mới mà chưa duyệt menu thì nhắc người giữ mảng, link mở thẳng menu."""
	from vagabond import dat_xa_web, kenh_zalo, nhan_su, ton_don_web

	nay = ton_don_web.hom_nay()
	ch = dat_xa_web.cau_hinh(khoa=True)
	ky = can_nhac(ch, nay)
	if not ky:
		return None
	ten = kenh_zalo.bao_hoac_ghi_loi("viec", "ban_hang", "Duyệt menu đặt trước %s" % ten_ky(ky), loi_nhac(ch, ky),
		link="%s/kiem-banh?menu=%s" % (nhan_su.link_app(), ky), khoa="menu_dat_truoc:%s:%s" % (ky, nay.isoformat()),
		nguon=ky, kiem="menu_dat_truoc_con_cho", ma_tin="bh_menu_dat_truoc", mang="bh_menu_web", vao_nhom=0)
	# Tin chưa ghi được thì sáng mai nhắc lại, không tính là đã nhắc.
	if ten:
		dat_xa_web.ghi(dict(ch, nhac=dict(ch["nhac"], **{ky: nay.isoformat()})))
	frappe.db.commit()
	return ten
