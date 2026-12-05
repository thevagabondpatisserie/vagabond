"""Đối chiếu đơn web với ĐÚNG đơn Pancake của nó, để chỗ giữ bánh đi theo đơn thật (v719).

Loan Anh báo 04/12/2026 (Obon 10cm ngày 06/12): thẻ bánh ghi còn 1 mà bước gửi
đơn chặn. Phần thẻ sửa ở giu_ton_web.gop_giu (thẻ trừ cùng các đơn web đang
giữ). Tệp này lo phần còn lại, anh Việt chốt hướng B:

- Sales HUỶ hoặc XOÁ đơn bên Pancake: đơn web chuyển Đã huỷ (khách thấy đã huỷ,
  điểm tự hoàn theo lưới sẵn có ở diem_web), chỗ giữ bánh nhả theo.
- Sales SỬA MÓN: chỗ giữ theo đúng số món hiện có trên Pancake.
- Sales DỜI NGÀY: chỗ giữ chuyển sang ngày mới.

Trước v719 chỗ giữ chỉ biết "nhịp đếm của ngày đó đã thấy đơn chưa". Ngày kia và
ngày thứ ba không có nhịp đếm, nên đơn bị xoá, sửa, dời ở hai ngày đó vẫn giữ
bánh theo món và ngày cũ tới khi ngày nhận thành ngày mai.

Cách đọc Pancake: MỘT lượt kéo đơn theo giờ cập nhật (updated_at) từ mốc lần
chạy trước, không hỏi từng đơn, để không tốn giờ máy chủ (bài học 25/11/2026).
Đơn huỷ (6) và đơn xoá (7) vẫn có trong lượt kéo này (don_huy đã dùng cách đó).

Không ghi sổ, không đụng hoá đơn. Đơn web Đã ghi sổ không bao giờ bị đổi trạng
thái ở đây; chỉ nhả chỗ giữ bánh.
"""
import json
from datetime import datetime, timedelta

import frappe

from vagabond.lib import PANCAKE_BO_QUA

KHOA_MOC = "vgb_doi_chieu_don_web_moc"
LUI_GIAY = 600           # mỗi lượt kéo lùi thêm 10 phút so với mốc, chống sót đơn sát mốc
LAN_DAU_GIAY = 3 * 86400  # chưa có mốc (lần đầu, Redis mất): nhìn lại 3 ngày
TRANG_THAI_CON = ("Dang gui", "Da nhan", "Cho doi soat", "Da ghi so")
LY_DO_HUY = "pancake_da_huy"


# ------------------------------------------------------------------ phần thuần

def hang_cua_don(don):
	"""{mã hàng: số} của một đơn Pancake, cùng cách đọc mã với phép đếm Kiểm bánh. THUẦN."""
	ra = {}
	for it in (don or {}).get("items") or []:
		vi = it.get("variation_info") or {}
		ma = str(vi.get("display_id") or it.get("variation_id") or "").strip()
		if ma:
			ra[ma] = ra.get(ma, 0) + int(it.get("quantity") or 0)
	return ra


def ket_luan(don, pancake_id):
	"""Đơn Pancake nói gì về đơn web mang mã `pancake_id`. THUẦN.

	"bo_qua": không phải đúng đơn đó (không kết luận gì, không đổi gì);
	"huy": Pancake đã huỷ hoặc đã xoá đơn; "con": đơn còn, đối chiếu món và ngày."""
	if not isinstance(don, dict) or not pancake_id or str(don.get("id") or "") != str(pancake_id):
		return "bo_qua"
	return "huy" if don.get("status") in PANCAKE_BO_QUA else "con"


def _iso(v):
	return str(v or "")[:10]


def giu_theo_pancake(giu, rf, ngay_nhan, hang, ngay_pc, nay, la_refill=None, goc=None):
	"""(chỗ giữ theo phiếu mới, chỗ giữ theo mẻ mới, có đổi không). THUẦN.

	Có đổi là None: chưa xét được (đơn dời ngày đúng lúc chưa đếm được mẻ, la_refill
	None). Không ghi gì cả, kể cả ngày mới: bên gọi để lượt sau kéo lại đơn này và
	xét khi đếm được mẻ (Codex #658 vòng 3). Đổi số món không cần đếm mẻ.

	giu: khối giu_ton_web.O {dong, da_dem, ngay_nguon}; rf: khối O_RF {dong, ngay}.
	hang: {mã: số} trên Pancake lúc này; ngay_pc: ngày giao trên Pancake (date,
	None là Pancake không có ngày: giữ ngày cũ). la_refill(mã, ngày) trả True khi
	ngày đó của mã thuộc một mẻ refill đang nhận; None là chưa biết (đếm mẻ hỏng):
	mã không đổi ngày ở khối cũ, có mã đổi ngày thì hoãn cả đơn.
	goc: khối O_GOC (goc_sau) ghi các mã đơn từng giữ và khối của chúng.

	Chỉ xét các mã đơn web ĐÃ giữ lúc tạo (món của đợt, hàng mùa vụ, phụ kiện có
	phép đếm riêng, không giữ ở đây). Món Sales thêm tay bên Pancake không thêm
	vào chỗ giữ: như mọi đơn Sales lên thẳng Pancake, nó vào số khi nhịp đếm của
	ngày đó chạy. Số về 0 thì mã rời chỗ giữ, nhưng vẫn nhớ trong goc: Sales thêm
	lại món đó thì giữ lại (Codex #658 P2).

	Ngày của mã không đổi thì mã ở nguyên khối cũ (phiếu hay mẻ): suất đơn cũ đã
	cấp từ nguồn đó, mẻ vừa nhận đủ đơn chỉ chặn đơn MỚI (Codex #658 P2). Chỉ khi
	dời ngày mới xét lại mẻ theo la_refill.

	Dấu da_dem (nhịp đếm của ngày đã thấy đơn) chỉ giữ khi ngày không đổi: sang
	ngày mới thì coi như chưa đếm, nhịp đếm của ngày mới sẽ đánh dấu lại."""
	giu, rf, goc = giu or {}, rf or {}, goc or {}
	cu_o = {str(m): int(n) for m, n in (giu.get("dong") or {}).items()}
	cu_rf = {str(m): int(n) for m, n in (rf.get("dong") or {}).items()}
	goc_ma = {str(m): v for m, v in (goc.get("ma") or {}).items() if isinstance(v, dict) and v.get("k") in ("o", "rf") and v.get("n")}
	if not cu_o and not cu_rf and not goc_ma:
		return (giu or None), (rf or None), False
	ngay_o = _iso(giu.get("ngay_nguon") or ngay_nhan)
	ngay_rf = _iso(rf.get("ngay") or ngay_nhan)
	moi_o, moi_rf = {}, {}
	for ma in sorted(set(cu_o) | set(cu_rf) | set(goc_ma)):
		so = int((hang or {}).get(ma, 0))
		if so <= 0:
			continue
		if ma in cu_rf or ma in cu_o:
			khoi = "rf" if ma in cu_rf else "o"
			ng_cu = datetime.fromisoformat(ngay_rf if khoi == "rf" else ngay_o).date()
		else:
			# Mã đã bỏ khỏi đơn rồi thêm lại: khối và ngày nguồn RIÊNG của mã lúc còn giữ (Codex #658 vòng 2).
			khoi, ng_cu = goc_ma[ma]["k"], datetime.fromisoformat(_iso(goc_ma[ma]["n"])).date()
		ng = ngay_pc or ng_cu
		if ng == ng_cu:
			vao_me = khoi == "rf"
		elif la_refill is None:
			return (giu or None), (rf or None), None
		else:
			vao_me = ng > nay and bool(la_refill(ma, ng))
		(moi_rf if vao_me else moi_o)[ma] = so
	ngay_o_moi = ngay_pc.isoformat() if ngay_pc else ngay_o
	ngay_rf_moi = ngay_pc.isoformat() if ngay_pc else ngay_rf
	doi = moi_o != cu_o or moi_rf != cu_rf or (bool(moi_o) and ngay_o_moi != ngay_o) or (bool(moi_rf) and ngay_rf_moi != ngay_rf)
	if not doi:
		return (giu or None), (rf or None), False
	giu2 = {"dong": moi_o, "da_dem": bool(giu.get("da_dem")) and ngay_o_moi == ngay_o, "ngay_nguon": ngay_o_moi} if moi_o else None
	rf2 = {"dong": moi_rf, "ngay": ngay_rf_moi} if moi_rf else None
	return giu2, rf2, True


def goc_sau(goc, giu, rf, giu2, rf2, ngay_nhan=None):
	"""Khối O_GOC sau một lần đổi chỗ giữ. THUẦN.

	{"ma": {mã: {"k": "o" hay "rf", "n": ngày nguồn iso}}}: mọi mã đơn web từng giữ,
	kể cả mã đã về 0 (để Sales thêm lại món thì giữ lại), với khối và ngày nguồn
	RIÊNG của từng mã lúc còn giữ: mã đã bỏ không theo ngày của mã khác khi đơn
	dời ngày. Chưa có goc (đơn tạo trước bản này) thì lấy từ chỗ giữ trước lần đổi.
	Khối không ghi ngày (đơn cũ) thì lấy ngày nhận của đơn, cùng luật với giu_theo_pancake."""
	ma = {}
	for m, v in ((goc or {}).get("ma") or {}).items():
		if isinstance(v, dict) and v.get("k") in ("o", "rf") and v.get("n"):
			ma[str(m)] = {"k": v["k"], "n": _iso(v["n"])}
	for khoi, k, kn in (("o", giu, "ngay_nguon"), ("rf", rf, "ngay"), ("o", giu2, "ngay_nguon"), ("rf", rf2, "ngay")):
		n = _iso((k or {}).get(kn) or ngay_nhan)
		for m in ((k or {}).get("dong") or {}):
			if n:
				ma[str(m)] = {"k": khoi, "n": n}
	return {"ma": ma}


def khoang_keo(moc, bay_gio):
	"""(đầu, cuối) unix giây của lượt kéo theo giờ cập nhật. THUẦN.

	Có mốc lần trước thì lùi LUI_GIAY; chưa có hoặc mốc quá cũ thì nhìn lại LAN_DAU_GIAY."""
	bay_gio = int(bay_gio)
	if not moc or int(moc) > bay_gio or bay_gio - int(moc) > LAN_DAU_GIAY:
		return bay_gio - LAN_DAU_GIAY, bay_gio + 60
	return int(moc) - LUI_GIAY, bay_gio + 60


# ------------------------------------------------------------- phần chạm hệ

def _la_refill(nay):
	"""Hàm la_refill(mã, ngày) theo bảng BTP lúc này, hoặc None khi đếm mẻ hỏng.

	Cùng luật với cửa tạo đơn (giu_ton_web.kiem_va_giu_refill): trong ba ngày tới,
	đợt đã nhận đủ đơn không giữ ngày của nó; xa hơn thì theo mọi đợt đang nhận."""
	from vagabond import refill
	from vagabond.ton_don_web import SO_NGAY_DAT_TRUOC

	btp = frappe.get_single("BTP Banh O").dong
	rf = refill.hieu_luc_tu_dong(btp, nay)
	if not rf:
		return lambda ma, ng: False
	so = refill.tinh(nay, dong=btp)
	if so.get("loi"):
		return None
	mo = refill.bo_dot_du_don(rf, so)
	return lambda ma, ng: bool(refill.ngay_cua_refill(mo if ng <= nay + timedelta(days=SO_NGAY_DAT_TRUOC) else rf, ma, ng))


def ap_dung(ten, don, nay, la_refill):
	"""Đối chiếu MỘT đơn web với đơn Pancake `don`. Trả "huy", "nha", "doi" hay "".

	Đọc lại bản ghi dưới khoá hàng cấu hình chung của mọi lượt giữ tồn web
	(giu_ton_web.khoa) rồi mới kết luận. Bên gọi commit."""
	from vagabond import giu_ton_web as g
	from vagabond import refill
	from vagabond.ngay_pancake import ngay_tu_iso

	g.khoa()
	r = frappe.db.sql("select name,trang_thai,pancake_id,ngay_nhan,snapshot from `tabVagabond Don Web` where name=%s for update",
		(ten,), as_dict=True)
	if not r or r[0].trang_thai not in TRANG_THAI_CON:
		return ""
	r = r[0]
	kl = ket_luan(don, r.pancake_id)
	if kl == "bo_qua":
		return ""
	snap = json.loads(r.snapshot or "{}")
	if kl == "huy":
		if r.trang_thai == "Da ghi so":
			# Hoá đơn đã ghi sổ: không đổi trạng thái đơn, chỉ nhả chỗ giữ bánh.
			if not (snap.get(g.O) or snap.get(g.O_RF)):
				return ""
			snap.pop(g.O, None)
			snap.pop(g.O_RF, None)
			frappe.db.set_value(g.DT, ten, {"snapshot": json.dumps(snap, ensure_ascii=False), g.O_NGAY: None}, update_modified=False)
			return "nha"
		doc = frappe.get_doc(g.DT, ten)
		doc.trang_thai = "Da huy"
		doc.ly_do = LY_DO_HUY
		doc.flags.ignore_permissions = True
		doc.save(ignore_permissions=True)
		return "huy"
	ngay_pc = refill.ngay(ngay_tu_iso(don.get("estimate_delivery_date"))) if don.get("estimate_delivery_date") else None
	giu2, rf2, doi = giu_theo_pancake(snap.get(g.O), snap.get(g.O_RF), r.ngay_nhan, hang_cua_don(don), ngay_pc, nay, la_refill,
		snap.get(g.O_GOC))
	if doi is None:
		return "hoan"
	if not doi:
		return ""
	snap[g.O_GOC] = goc_sau(snap.get(g.O_GOC), snap.get(g.O), snap.get(g.O_RF), giu2, rf2, r.ngay_nhan)
	for k, v in ((g.O, giu2), (g.O_RF, rf2)):
		if v:
			snap[k] = v
		else:
			snap.pop(k, None)
	frappe.db.set_value(g.DT, ten, {"snapshot": json.dumps(snap, ensure_ascii=False), g.O_NGAY: g.ngay_nguon(snap, r.ngay_nhan)},
		update_modified=False)
	return "doi"


def doi_chieu(dons, nay=None, chi_don=None):
	"""Đối chiếu các đơn web có mã Pancake nằm trong `dons`. Trả {"huy", "nha", "doi", "hoan", "loi"}.

	hoan: đơn chưa xét được vì chưa đếm được mẻ; như loi, chay không dời mốc để lượt sau kéo lại.

	chi_don: chỉ xét các bản ghi mang tên này (ca kiểm truyền bản ghi của ca).
	Mỗi đơn một giao dịch riêng: một đơn hỏng không chặn đơn sau."""
	from vagabond.ton_don_web import hom_nay

	nay = nay or hom_nay()
	theo_id = {str(o.get("id")): o for o in dons or [] if isinstance(o, dict) and o.get("id") not in (None, "")}
	kq = {"huy": 0, "nha": 0, "doi": 0, "hoan": 0, "loi": 0}
	if not theo_id:
		return kq
	loc = {"pancake_id": ["in", sorted(theo_id)], "trang_thai": ["in", list(TRANG_THAI_CON)]}
	if chi_don is not None:
		loc["name"] = ["in", list(chi_don) or [""]]
	ds = frappe.get_all("Vagabond Don Web", filters=loc, fields=["name", "pancake_id"], limit_page_length=0, ignore_permissions=True)
	la_rf, da_tinh = None, False
	for d in ds:
		try:
			if not da_tinh:
				# Chỉ đọc bảng BTP và đếm mẻ khi thật sự có đơn web cần đối chiếu.
				try:
					la_rf = _la_refill(nay)
				except Exception:
					la_rf = None
				da_tinh = True
			viec = ap_dung(d.name, theo_id.get(str(d.pancake_id)), nay, la_rf)
			frappe.db.commit()
			if viec:
				kq[viec] += 1
		except Exception:
			frappe.db.rollback()
			kq["loi"] += 1
			frappe.log_error(title="Don web: doi chieu Pancake mot don", message="Ban ghi %s\n%s" % (d.name, frappe.get_traceback()))
	return kq


def chay():
	"""Nhịp 5 phút, chạy TRƯỚC nhịp đếm Kiểm bánh: kéo đơn Pancake vừa đổi rồi đối chiếu.

	Kéo hỏng thì không dời mốc: lượt sau kéo lại cả khoảng. Không bao giờ ném lỗi ra scheduler."""
	if getattr(frappe.flags, "vagabond_kiem_that", False):
		return
	try:
		from vagabond.kiem_banh import LoiPancake, _keo_don
		from vagabond.lib import cfg, key

		c = cfg()
		k = key(c, "pancake_api_key")
		if not (k and c.pancake_shop_id):
			return
		bay_gio = int(datetime.now().timestamp())
		dau, cuoi = khoang_keo(frappe.cache().get_value(KHOA_MOC), bay_gio)
		try:
			dons = _keo_don(c, k, "updated_at", dau, cuoi)
		except LoiPancake as e:
			frappe.logger("don_web").error("Doi chieu don web: chua keo duoc Pancake: %s" % str(e)[:300])
			return
		kq = doi_chieu(dons)
		if not kq["loi"] and not kq["hoan"]:
			frappe.cache().set_value(KHOA_MOC, bay_gio)
	except Exception:
		frappe.db.rollback()
		frappe.log_error(title="Don web: doi chieu Pancake", message=frappe.get_traceback())
