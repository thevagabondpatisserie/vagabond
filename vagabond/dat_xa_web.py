"""Web nhận bánh ổ đặt trước XA HƠN ba ngày tới, có trần mỗi ngày (anh Việt chọn 27/12/2026).

Trước bản này web chỉ nhận bánh ổ trong ba ngày tới (ton_don_web.SO_NGAY_DAT_TRUOC), nên
cuối tháng 12 khách không đặt được cho tháng 1. Luật mới:

- ngày mai tới ngày thứ ba: GIỮ NGUYÊN (phiếu Kiểm bánh ngày mai, BTP sẵn);
- từ ngày thứ tư tới NGÀY CUỐI: mỗi mã (một cỡ của một bánh) web nhận tối đa TRẦN chiếc một
  ngày nhận. Chưa có vỏ trong tủ cũng nhận, vì bếp còn đủ ngày để làm;
- ngày cuối và trần sửa ở màn Kiểm bánh, không cần cập nhật phần mềm. Để trống ngày cuối
  hay đặt trần 0 thì web trở lại ba ngày. Ngày cuối đã qua cũng vậy.

Số đã nhận đếm từ chỗ giữ của đơn web (giu_ton_web.O, đi theo đơn khi Sales huỷ, sửa món, dời
ngày), không gọi Pancake. Đơn Sales tự lên không tính vào trần: đây là trần của WEB.

v1100 (anh Việt chọn 27/12/2026): tháng nào đã DUYỆT MENU (menu_dat_truoc) thì tháng đó theo menu:
đúng các bánh đã chọn, mỗi cỡ một số riêng, không xét vỏ trong tủ hôm nay. Tháng chưa duyệt giữ
luật dưới đây. Trần 0 hay trống ngày cuối vẫn là công tắc đóng, có menu cũng đóng.

Bánh được nhận xa ở tháng chưa duyệt menu: có trên bảng BTP, không phải bánh sỉ, không phải bánh của một mùa vụ, và
còn ít nhất một cỡ có vỏ trong tủ. Bánh bếp đã thôi làm thì cả các cỡ đều hết vỏ, nên tự
không nhận xa, không cần ai nhớ tắt. MỘT phép cho thẻ web, cửa nhận đơn, cửa giữ hàng và màn
Kiểm bánh.
"""
import json
from datetime import date, timedelta

O_CAI_DAT = "vgb_web_dat_xa"
MAC_DINH = {"den": "2027-01-31", "tran": 5}
TRAN_TOI_DA = 50
# Lịch của trang khách dài nhất 62 ngày kể cả hôm nay (kho-banh.js SO_NGAY_MUA_TOI_DA).
XA_NHAT = 61
# Mùa đã qua quá một năm thì thôi xét: bánh cũ có thể đã thành bánh bán quanh năm.
MUA_NHIN_LAI = 365


class LoiDatXa(ValueError):
	pass


# ------------------------------------------------------------------ phần thuần

def chuan(o):
	"""{"den": date hoặc None, "tran": int, "nguoi", "luc"} từ chuỗi đang lưu. THUẦN.
	Chuỗi rỗng là chưa lưu lần nào: dùng mặc định. Trần 0 là số người dùng đã chọn, giữ nguyên."""
	from vagabond import refill

	d = json.loads(o) if o else dict(MAC_DINH)
	if not isinstance(d, dict):
		raise LoiDatXa("cài đặt hỏng")
	tran = d.get("tran")
	menu = {str(t): {"ma": {str(m): int(so) for m, so in (v.get("ma") or {}).items()}, "nguoi": str(v.get("nguoi") or ""), "luc": str(v.get("luc") or ""),
		"lan": int(v.get("lan") or 0), "toi": str(v.get("toi") or "")}
		for t, v in (d.get("menu") or {}).items()}
	return {"den": refill.ngay(d.get("den")) if d.get("den") else None, "tran": MAC_DINH["tran"] if tran is None else int(tran),
		"nguoi": str(d.get("nguoi") or ""), "luc": str(d.get("luc") or ""),
		"menu": menu, "nhac": {str(t): str(v) for t, v in (d.get("nhac") or {}).items()}}


def thang_cua(ng):
	"""Khoá tháng "2027-01" của một ngày. THUẦN."""
	return ng.strftime("%Y-%m")


def kiem_nhap(den, tran, nay):
	"""(den iso hoặc "", trần) sau khi kiểm hai ô người dùng nhập. THUẦN. Sai thì LoiDatXa."""
	from vagabond import refill

	chu = str(tran if tran is not None else "").strip()
	if not chu.isdigit() or int(chu) > TRAN_TOI_DA:
		raise LoiDatXa("Số bánh mỗi cỡ một ngày là số từ 0 tới %d. Nhập 0 để web chỉ nhận trong 3 ngày tới." % TRAN_TOI_DA)
	if not str(den or "").strip():
		return "", int(chu)
	ng = refill.ngay(den)
	if not ng:
		raise LoiDatXa("Ngày cuối chưa đúng, vui lòng chọn lại.")
	if ng < nay:
		raise LoiDatXa("Ngày cuối đã qua. Muốn web chỉ nhận trong 3 ngày tới thì để trống ngày cuối.")
	if ng > nay + timedelta(days=XA_NHAT):
		raise LoiDatXa("Ngày cuối xa nhất là %s, vì lịch trên web dài 2 tháng." % (nay + timedelta(days=XA_NHAT)).strftime("%d/%m/%Y"))
	return ng.isoformat(), int(chu)


def ngay_cuoi(ch, nay):
	"""Ngày xa nhất web nhận theo cài đặt, hoặc None khi không mở quá ba ngày tới. THUẦN."""
	from vagabond.ton_don_web import SO_NGAY_DAT_TRUOC

	if not ch or not ch.get("den") or int(ch.get("tran") or 0) <= 0:
		return None
	cuoi = min(ch["den"], nay + timedelta(days=XA_NHAT))
	return cuoi if cuoi > nay + timedelta(days=SO_NGAY_DAT_TRUOC) else None


def trong_khoang(ng, nay, ch):
	"""Ngày nhận `ng` theo trần (từ ngày thứ tư tới ngày cuối). THUẦN."""
	from vagabond.ton_don_web import SO_NGAY_DAT_TRUOC

	cuoi = ngay_cuoi(ch, nay)
	return bool(cuoi) and nay + timedelta(days=SO_NGAY_DAT_TRUOC) < ng <= cuoi


def loc_ma(dong_btp, ten_mon=None, ma_mua=(), ca_het_vo=False):
	"""{mã: tên} các mã nhận xa. THUẦN. `ten_mon` {mã: tên Item}; thiếu thì lấy tên trên bảng BTP.
	`ca_het_vo`: kể cả bánh mọi cỡ đều hết vỏ, để menu tháng chọn được."""
	from vagabond.kiem_banh import _tach_ten_size

	def lay(d, k):
		return d.get(k) if hasattr(d, "get") else getattr(d, k, None)
	ds, co_vo = [], set()
	for d in dong_btp or []:
		ma = str(lay(d, "ma_hang") or "")
		if not ma or ma.upper().startswith("BAWS") or ma in (ma_mua or ()):
			continue
		ten = (ten_mon or {}).get(ma) or lay(d, "ten_banh") or ma
		banh = _tach_ten_size(ten)[0].lower()
		ds.append((ma, ten, banh))
		if int(lay(d, "so_btp") or 0) > 0:
			co_vo.add(banh)
	return {ma: ten for ma, ten, banh in ds if ca_het_vo or banh in co_vo}


def tran_theo_thang(tat_ca, co_vo, ch, nay):
	"""{mã: {"ten", "thang": {"2027-01": số nhận mỗi ngày}}} của các tháng từ ngày thứ tư tới ngày
	cuối. THUẦN. Tháng đã duyệt menu theo menu, tháng chưa duyệt theo trần chung cho bánh còn vỏ
	(`co_vo`). Số 0 không ghi; mã không nhận tháng nào thì không có mặt. `tat_ca` {mã: tên}."""
	from vagabond.ton_don_web import SO_NGAY_DAT_TRUOC

	cuoi = ngay_cuoi(ch, nay)
	if not cuoi:
		return {}
	tu = nay + timedelta(days=SO_NGAY_DAT_TRUOC + 1)
	cac_thang = sorted({thang_cua(tu + timedelta(days=i)) for i in range((cuoi - tu).days + 1)})
	ra = {}
	for ma, ten in tat_ca.items():
		so = {}
		for t in cac_thang:
			menu = (ch.get("menu") or {}).get(t)
			n = menu["ma"].get(ma, 0) if menu else (ch["tran"] if ma in co_vo else 0)
			if n > 0:
				so[t] = n
		if so:
			ra[ma] = {"ten": ten, "thang": so}
	return ra


def tran_ngay(nhan, ma, ng):
	"""Trần của mã `ma` cho ngày nhận `ng` theo `nhan` của ma_nhan. THUẦN. 0 là không nhận."""
	return ((nhan or {}).get(ma) or {}).get("thang", {}).get(thang_cua(ng), 0)


def bang_ngay(nhan, giu):
	"""{mã: {ngày iso: số còn}} CHỈ những ngày đã có đơn; ngày không ghi là còn đủ trần của tháng. THUẦN."""
	ra = {m: {} for m in nhan or ()}
	for iso, dong in (giu or {}).items():
		for m, so in (dong or {}).items():
			if m in ra:
				ra[m][str(iso)] = max(0, nhan[m]["thang"].get(str(iso)[:7], 0) - int(so or 0))
	return ra


def con_cao_nhat(xa, ma):
	"""Số còn của ngày xa trống nhất của một mã, từ kết quả cho_web. THUẦN. 0 là không nhận ngày nào."""
	if not xa or ma not in xa["ma"]:
		return 0
	cuoi, da, thang = date.fromisoformat(xa["den"]), xa["ma"][ma], xa["thang"][ma]
	cac = ((cuoi - timedelta(days=i)).isoformat() for i in range(xa["so_ngay"]))
	return max((da.get(iso, thang.get(iso[:7], 0)) for iso in cac), default=0)


# ------------------------------------------------------------- phần chạm hệ

def cau_hinh(khoa=False):
	"""Cài đặt đang dùng. Đọc hỏng thì coi như KHÔNG mở (web về ba ngày như trước).

	`khoa`: đọc CÓ KHOÁ, dùng ở cửa giữ hàng và lúc lưu (Codex #1078). Câu đọc thường trong
	giao dịch đang mở chỉ thấy ảnh chụp cũ, nên đọc lại sau khi chờ khoá vẫn ra trần cũ."""
	import frappe

	try:
		ds = frappe.db.sql("select value from `tabSingles` where doctype=%s and field=%s" + (" for update" if khoa else ""),
			("Vagabond Settings", O_CAI_DAT))
		return chuan((ds[0][0] or "") if ds else "")
	except Exception:
		try:
			frappe.log_error(title="Web nhận xa ngày: chưa đọc được cài đặt", message=frappe.get_traceback())
		except Exception:
			pass
		return {"den": None, "tran": 0, "nguoi": "", "luc": "", "menu": {}, "nhac": {}}


def ma_nhan(dong_btp, nay, ch):
	"""tran_theo_thang theo dữ liệu trên site. MỘT nguồn cho thẻ web, cửa nhận đơn, cửa giữ hàng, màn Kiểm bánh."""
	ten, mua = doc_mon(dong_btp, nay)
	return tran_theo_thang(loc_ma(dong_btp, ten, mua, ca_het_vo=True), loc_ma(dong_btp, ten, mua), ch, nay)


def doc_mon(dong_btp, nay):
	"""({mã: tên Item}, {mã của các mùa vụ trong một năm qua}) cho các mã trên bảng BTP."""
	import frappe

	ma = [str(d.ma_hang) for d in dong_btp or [] if d.ma_hang]
	if not ma:
		return {}, set()
	ten = {x["item_code"]: x["item_name"] for x in frappe.get_all("Item", filters={"item_code": ["in", ma]},
		fields=["item_code", "item_name"], limit_page_length=0, ignore_permissions=True)}
	mua = frappe.db.sql("""select distinct d.ma_hang from `tabVagabond Mua Vu Dong` d
		join `tabVagabond Mua Vu` m on m.name = d.parent and d.parenttype = 'Vagabond Mua Vu'
		where d.ma_hang in %s and (m.den_ngay is null or m.den_ngay >= %s)""", (tuple(ma), str(nay - timedelta(days=MUA_NHIN_LAI))))
	return ten, {str(r[0]) for r in mua}


def da_giu(tu, den, khoa=False):
	"""{ngày iso: {mã: số}} đơn web đang giữ của các ngày nhận từ `tu` tới `den`. `khoa`: đọc
	bản mới nhất dưới khoá, dùng ở cửa tạo đơn; số hiển thị thì đọc không khoá."""
	import frappe

	from vagabond import giu_ton_web

	rows = frappe.db.sql("select name,ngay_nhan,snapshot from `tabVagabond Don Web` "
		"force index (vgb_ngay_nguon_ton) where trang_thai in ('Dang gui','Da nhan','Cho doi soat','Da ghi so')"
		" and vgb_ngay_nguon_ton >= %s and vgb_ngay_nguon_ton < %s" + (" for update" if khoa else ""),
		(str(tu), str(den + timedelta(days=1))), as_dict=True)
	return giu_ton_web.gop_giu(rows, ca_da_dem=True)


def cho_web(dong_btp, nay):
	"""{"den": iso, "tran", "so_ngay" (số ngày xa đang mở), "ma": {mã: {ngày iso: số còn}}, "thang": {mã: {tháng: trần}}} cho thẻ web và màn Kiểm bánh; None khi
	web không mở quá ba ngày tới, hoặc đọc hỏng (thà đóng ngày xa còn hơn hỏng cả tab)."""
	import frappe

	from vagabond.ton_don_web import SO_NGAY_DAT_TRUOC

	ch = cau_hinh()
	cuoi = ngay_cuoi(ch, nay)
	if not cuoi:
		return None
	try:
		giu = da_giu(nay + timedelta(days=SO_NGAY_DAT_TRUOC + 1), cuoi)
		nhan = ma_nhan(dong_btp, nay, ch)
		return {"den": cuoi.isoformat(), "tran": ch["tran"], "so_ngay": (cuoi - nay).days - SO_NGAY_DAT_TRUOC,
			"ma": bang_ngay(nhan, giu), "thang": {m: v["thang"] for m, v in nhan.items()}}
	except Exception:
		frappe.log_error(title="Web nhận xa ngày: chưa tính được số còn", message=frappe.get_traceback())
		return None


def cho_man(dong_btp, nay):
	"""Dòng "Web nhận tới ngày" ở màn Kiểm bánh: cài đặt ĐÃ LƯU, ai sửa, các mã đang nhận xa."""
	from vagabond import menu_dat_truoc

	ch = cau_hinh()
	w = cho_web(dong_btp, nay)
	return {"den": ch["den"].isoformat() if ch["den"] else "", "tran": ch["tran"], "nguoi": ch["nguoi"], "luc": ch["luc"],
		"mo": 1 if w else 0, "cuoi": (w or {}).get("den") or "", "ma": sorted((w or {}).get("ma") or {}),
		"thang": (w or {}).get("thang") or {}, "menu": menu_dat_truoc.tinh_trang(ch, nay),
		"xa_nhat": (nay + timedelta(days=XA_NHAT)).isoformat()}


def ghi(ch):
	"""Ghi cả khối cài đặt (dạng của cau_hinh). Bên gọi phải vừa đọc cau_hinh(khoa=True)."""
	import frappe

	den = ch.get("den")
	frappe.db.set_single_value("Vagabond Settings", O_CAI_DAT, json.dumps(
		dict(ch, den=den.isoformat() if hasattr(den, "isoformat") else (den or "")), ensure_ascii=False, sort_keys=True))


def luu(den, tran, nay):
	"""Ghi hai ô và vết ai đổi. Quyền do cửa gọi kiểm (btp.luu_web_nhan_xa). Bên gọi commit."""
	import frappe
	from frappe.utils import now_datetime

	# Xếp hàng với cửa giữ hàng: đơn đang giữ xong mới đổi, đơn sau thấy số mới.
	cu = cau_hinh(khoa=True)
	iso, so = kiem_nhap(den, tran, nay)
	ten = frappe.db.get_value("User", frappe.session.user, "full_name") or frappe.session.user
	ghi(dict(cu, den=iso, tran=so, nguoi=ten, luc=str(now_datetime())[:16]))
	frappe.get_doc({"doctype": "Comment", "comment_type": "Info", "reference_doctype": "BTP Banh O", "reference_name": "BTP Banh O",
		"content": "Web nhận đặt trước xa ngày: từ (tới %s, %s bánh mỗi cỡ) sang (tới %s, %s bánh mỗi cỡ) - %s" % (
			cu["den"] or "3 ngày", cu["tran"], iso or "3 ngày", so, frappe.session.user)}).insert(ignore_permissions=True)
