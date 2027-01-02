"""Cửa đơn: MỘT chỗ quyết đơn nằm ở sổ đơn ERP hay ở Pancake (v965).

Anh Việt 22/12/2026: "Anh muốn bỏ qua Pancake luôn", chuyển toàn bộ từ 1/1/2027.

Cách dùng: chỗ nào gọi API đơn của Pancake thì gọi qua `qua(requests)` thay cho `requests`.
  - Công tắc tắt và ERP chưa có đơn nào: trả lại đúng thư viện mạng, không đổi gì.
  - Công tắc bật: tạo đơn thì ghi vào sổ đơn ERP (Vagabond So Don), không ra mạng.
  - Lúc máy còn đang chép đơn cũ (chuyen_pancake.py): đọc danh sách gộp đơn ERP với đơn cũ bên Pancake, đơn mang mã
    số vẫn là của Pancake, bản chép trong ERP chưa ai thấy.
  - Chép xong thì ô pancake_doc_cu về 0: đơn cũ giữ nguyên mã số, đọc và sửa ở sổ đơn ERP, không câu nào ra mạng nữa.
Tắt công tắc lại thì đơn ERP đã lập vẫn được đọc và sửa tới khi giao xong.

Không bút toán, không kho: hoá đơn bán vẫn do nhịp đồng bộ của ban_hang lập nháp và kế toán chốt
như trước. Phần thuần ở so_don_erp_thuan.py."""

import json

import frappe
from frappe.utils import add_days, cint, get_datetime, now_datetime, nowdate

from vagabond import so_don_erp_thuan as t

DT = t.DT
CD = "Vagabond Cai Dat Hop Thu"
# Đơn giao quá số ngày này thì thôi tự dò tiền: đơn trả tiền mặt không bao giờ có dòng sao kê, giữ mãi thì
# mỗi nhịp phải dò lại cả sổ. Tiền tới muộn hơn vẫn nằm ở màn Sao kê chưa có chứng từ cho kế toán.
NGAY_DO_TIEN = 45


# ---------------------------------------------------------------- công tắc

def _cai_dat():
	"""{bo_pancake, bo_pancake_tu, pancake_doc_cu}. Đọc thẳng bảng Singles: ô chưa lưu lần nào thì không có dòng."""
	cu = getattr(frappe.local, "vgb_cua_don", None)
	if cu is None:
		cu = {r[0]: r[1] for r in frappe.db.sql("select field, value from `tabSingles` where doctype=%s and field in "
			"('bo_pancake', 'bo_pancake_tu', 'pancake_doc_cu')", (CD,))}
		frappe.local.vgb_cua_don = cu
	return cu


def quen():
	"""Gọi sau khi lưu cài đặt."""
	frappe.local.vgb_cua_don = None
	frappe.local.vgb_don_cu = None


def _don_cu():
	"""Mã số của các đơn lên từ hồi còn Pancake, đã chép về sổ đơn ERP. Còn đọc Pancake thì chưa có đơn nào."""
	if doc_pancake():
		return frozenset()
	cu = getattr(frappe.local, "vgb_don_cu", None)
	if cu is None:
		cu = frozenset(str(r[0]) for r in frappe.db.sql("select name from `tab%s` where name < 'A'" % DT))
		frappe.local.vgb_don_cu = cu
	return cu


def la_ma(ma):
	"""Đơn này nằm ở sổ đơn ERP. Mã số thì phải CÓ trong sổ: không phải dãy số nào cũng là đơn."""
	if t.la_ma(ma):
		return True
	s = str(ma or "").strip()
	return s.isdigit() and s.isascii() and s in _don_cu()


def noi_dung_ck(ma):
	"""Nội dung chuyển khoản của một đơn. Mã số trần (100736) thì không máy nào dò ra trong sao kê, nên đơn cũ giữ
	đúng dạng S<shop>O<số đơn>T mà mọi chỗ khớp tiền đang đọc."""
	if t.la_ma(ma):
		return str(ma).strip().upper()
	from vagabond.lib import cfg

	return "S%sO%sT" % (str(cfg().pancake_shop_id or "0").strip(), str(ma).strip())


def bat():
	"""Đơn MỚI có vào sổ đơn ERP không."""
	c = _cai_dat()
	return t.dang_bat(c.get("bo_pancake"), c.get("bo_pancake_tu"), nowdate())


def doc_pancake():
	"""Còn hỏi Pancake về đơn không. Chưa lưu ô này lần nào là còn."""
	return not bat() or con_doc_cu()


def con_doc_cu():
	"""Ô "Vẫn đọc đơn cũ trên Pancake". Hồ sơ cài đặt đọc bằng get_doc trả 0 cho ô chưa lưu lần nào, nên màn
	Kết nối kênh cũng đọc ở đây: hiện nhầm Tắt rồi lưu là đơn cũ biến khỏi Vận đơn (v1018)."""
	v = _cai_dat().get("pancake_doc_cu")
	return v is None or cint(v) == 1


def co_don():
	return bool(frappe.db.sql("select name from `tab%s` limit 1" % DT))


def ten_noi(ma=None):
	"""Chữ gọi nơi giữ đơn trong câu báo: theo mã đơn, không có mã thì theo công tắc."""
	return "ERP" if (la_ma(ma) if ma else bat()) else "Pancake"


def chu(cau, ma=None):
	"""Câu báo đúng nơi giữ đơn."""
	return t.doi_chu(cau) if ten_noi(ma) == "ERP" else cau


# ---------------------------------------------------------------- thay thư viện mạng

class TraLoi:
	"""Đủ những gì các chỗ gọi dùng ở phản hồi của requests."""

	def __init__(self, status_code, body):
		self.status_code, self._body = status_code, body
		self.ok = status_code < 400

	def json(self):
		return self._body

	@property
	def text(self):
		return json.dumps(self._body, ensure_ascii=False, default=str)

	@property
	def content(self):
		return self.text.encode("utf-8")

	def raise_for_status(self):
		if not self.ok:
			raise ValueError("Sổ đơn ERP trả mã %s: %s" % (self.status_code, (self._body or {}).get("message") or ""))


class _Cua:
	def __init__(self, mang):
		self._mang = mang

	def __getattr__(self, ten):
		return getattr(self._mang, ten)

	def get(self, url, params=None, **k):
		loai, ma = _tach(url)
		if loai == "don" and (la_ma(ma) or not doc_pancake()):
			o = doc(ma)
			return TraLoi(200, {"success": True, "data": o}) if o else TraLoi(404, {"success": False, "message": "Không có đơn %s." % ma})
		if loai == "ds" and la_ma((params or {}).get("search")):
			# Tìm đúng một mã đơn ERP: Pancake không có đơn này và có hỏng cũng không liên quan.
			return TraLoi(200, {"success": True, "data": tim(params) if cint(params.get("page_number") or 1) == 1 else []})
		if loai == "ds":
			erp = tim(params or {}) if cint((params or {}).get("page_number") or 1) == 1 else []
			if not doc_pancake():
				return TraLoi(200, {"success": True, "data": erp})
			r = self._mang.get(url, params=params, **k)
			if r.status_code != 200 or not erp:
				return r
			body = r.json()
			if not isinstance(body, dict) or not isinstance(body.get("data"), list):
				return r
			return TraLoi(200, dict(body, data=t.gop_trang(erp, body["data"], 1)))
		return self._mang.get(url, params=params, **k)

	def post(self, url, params=None, json=None, **k):
		if _tach(url)[0] == "ds" and bat():
			return _tra(lambda: tao(json))
		return self._mang.post(url, params=params, json=json, **k)

	def put(self, url, params=None, json=None, **k):
		loai, ma = _tach(url)
		if loai == "don" and (la_ma(ma) or not doc_pancake()):
			return _tra(lambda: sua(ma, json))
		return self._mang.put(url, params=params, json=json, **k)


def _tach(url):
	from vagabond.lib import PANCAKE

	return t.tach_duong(url, PANCAKE)


def _tra(ham):
	try:
		return TraLoi(200, {"success": True, "data": ham()})
	except t.LoiDon as e:
		return TraLoi(422, {"success": False, "message": str(e), "het_qua": 1 if isinstance(e, t.LoiQua) else 0})


def qua(mang):
	"""Thư viện mạng dùng cho các lượt gọi API đơn của Pancake."""
	if bat() or co_don():
		return _Cua(mang)
	return mang


# ---------------------------------------------------------------- sổ đơn

def _san_pham(items):
	"""Món đang bán trong ERP. Giá đọc ở đây, bên gửi không quyết giá.
	v1083: thẻ Tạo đơn của Chat lên đơn cho quán sỉ thì đặt frappe.flags.vgb_khach_si_don (mã khách,
	máy chủ đã soát); món quán có giá sỉ tính giá hợp đồng hay bảng giá sỉ của quán theo số cái
	(gia_si_don.gia_si_theo_sl), cùng phép với thẻ. Đơn web của khách không đặt cờ nên luôn giá niêm yết."""
	ma = sorted({str((x or {}).get("variation_id") or "").strip() for x in items or []} - {""})
	if not ma:
		return {}
	sp = {r.name: {"ten": r.item_name or r.name, "gia": r.standard_rate or 0, "anh": r.image or ""} for r in frappe.get_all("Item",
		filters={"name": ["in", ma], "disabled": 0, "is_sales_item": 1}, fields=["name", "item_name", "standard_rate", "image"], limit_page_length=0)}
	khach_si = getattr(frappe.flags, "vgb_khach_si_don", None)
	if sp and khach_si:
		from vagabond import gia_si_don

		sl = {}
		for x in items or []:
			m = str((x or {}).get("variation_id") or "").strip()
			try:
				sl[m] = sl.get(m, 0) + int(float((x or {}).get("quantity") or 0))
			except (TypeError, ValueError):
				continue
		si = gia_si_don.gia_si_theo_sl(khach_si, {m: n for m, n in sl.items() if m in sp})
		for m, g in si.items():
			if g:
				sp[m]["gia"] = g
	return sp


def _ten_the():
	from vagabond.don_hang import TEN_THE

	return {**t.THE_GIO, **TEN_THE}


def _giao_vn(o):
	"""Mốc giao theo giờ Việt Nam. Đọc bằng đúng hàm mọi chỗ khác dùng."""
	from vagabond.ngay_pancake import unix_tu_iso

	v = o.get("estimate_delivery_date")
	giay = unix_tu_iso(v) if v else None
	return t.tu_unix_vn(giay) if giay else None


def _than(than):
	if not isinstance(than, dict):
		raise t.LoiDon("Nội dung đơn không đọc được.")
	return {k: v for k, v in than.items() if k in t.O_SUA}


def _ghi(d, o, giao):
	d.update(dict(t.o_tim(o), giao_luc=giao, cu_nguyen=0, du_lieu=json.dumps(o, ensure_ascii=False)))
	d.flags.qua_cua_don = True
	d.flags.ignore_permissions = True
	d.save() if d.name and not d.is_new() else d.insert()
	return t.hien(d.name, o, get_datetime(d.creation), get_datetime(d.modified))


def _dung(o, than, giao_goc=None):
	giao = _giao_vn(than) if than.get("estimate_delivery_date") else giao_goc
	moi = t.ap_than(o, than, _san_pham(than.get("items")), _ten_the(), giao)
	if giao:
		# Lưu một dạng duy nhất như Pancake trả: UTC, không khai múi giờ.
		moi["estimate_delivery_date"] = t.utc_iso(giao)
	return moi, giao


def _dat_qua(o, luc, ma=None):
	"""v1161: quà tặng của các chương trình bật "Máy tự thêm vào đơn đặt" (qua_tang_don.py). Lỗi ở đây không chặn đơn của khách:
	đơn đi như chưa có gì đổi về quà, có dòng Error Log. Trả (đơn, các lượt vừa giữ)."""
	from vagabond import qua_tang_don

	try:
		frappe.db.savepoint("vgb_dat_qua")
		return qua_tang_don.ap(o, luc, ma)
	except frappe.QueryDeadlockError:
		# Kho dữ liệu đã bỏ cả giao dịch: ghi tiếp là mất khoá đơn, để người bấm lại.
		raise
	except Exception:
		loi = frappe.get_traceback()
		frappe.db.rollback(save_point="vgb_dat_qua")
		if frappe.flags.get("vgb_qua_phai_dat"):  # bản vá chuyển đơn cũ: phải biết đơn nào chưa chuyển được
			raise
		frappe.log_error(title="Sổ đơn ERP: chưa xét được quà tặng kèm", message=loi)
		return o, []


def _giu_ben():
	"""Đơn vừa lập phải còn dù bước sau của bên gọi hỏng, như đơn đã sang Pancake. Bên gọi đã commit
	dấu "Đang gửi" ngay trước đó nên không có việc dở nào bị ghi kèm."""
	frappe.db.commit()


def tao(than, nguon="", trang_thai=None, khoa_gui=None):
	"""Lập đơn mới. Trả đơn dạng Pancake. khoa_gui: gửi lại cùng khoá thì trả đúng đơn đã lập."""
	if khoa_gui:
		cu = frappe.db.get_value(DT, {"khoa_gui": khoa_gui}, "name")
		if cu:
			return doc(cu)
	tu_web = bool((than or {}).get("tu_web")) if isinstance(than, dict) else False
	phien = bool((than or {}).get("khach_phien")) if isinstance(than, dict) else False
	don_web = str((than or {}).get("don_web") or "") if isinstance(than, dict) else ""
	phai_co = (than or {}).get("qua_phai_co") if isinstance(than, dict) else None
	than = _than(than)
	if trang_thai is not None:
		than["status"] = trang_thai
	o, giao = _dung({}, than)
	thieu = t.thieu_gi(o, bool(giao))
	if thieu:
		raise t.LoiDon("Đơn còn thiếu %s." % ", ".join(thieu))
	d = frappe.new_doc(DT)
	d.khoa_gui = khoa_gui or None
	d.nguon = str(nguon or o.get("account_name") or "Lên tay trong ERP")[:140]
	o["order_sources_name"] = d.nguon
	if tu_web:
		o["tu_web"] = 1
	if phien:
		o["khach_phien"] = 1  # v1218: đúng phiên đăng nhập của số đặt, mới được dùng quà trong ví
	if don_web:
		o["don_web"] = don_web  # đơn web đang giữ bánh: phần bánh của món quà cộng vào đó, không lưu vào đơn
	o, luot = _dat_qua(o, now_datetime())
	o.pop("don_web", None)
	if phai_co:
		from vagabond import qua_tang_don

		if qua_tang_don.thieu_qua(phai_co, qua_tang_don.qua_trong_don(o["items"])):
			if luot:
				frappe.db.rollback(save_point="vgb_dat_qua")  # trả các lượt vừa giữ, đơn này không lập
			raise t.LoiQua("Món quà vừa hết lượt tặng hoặc chưa giữ được.")
	try:
		ra = _ghi(d, o, giao)
		if luot:
			from vagabond import qua_tang_don

			qua_tang_don.gan_don(luot, d.name)
	except frappe.UniqueValidationError:
		# Hai lần bấm tới cùng lúc: lần kia đã lập đơn này rồi.
		frappe.db.rollback()
		return doc(frappe.db.get_value(DT, {"khoa_gui": khoa_gui}, "name"))
	_giu_ben()
	_keo_ngay(giao)
	return ra


def sua(ma, than, ly_do=None, diem=None, soat=None):
	"""Sửa đơn. Khoá dòng rồi mới đọc: hai người sửa cùng lúc thì người sau sửa trên bản mới.
	than là hàm thì nhận đơn vừa đọc dưới khoá và trả phần cần sửa; trả rỗng là không có gì để sửa.
	diem: hàm của diem_don đổi số điểm khách dùng cho đơn, nhận đơn dưới khoá; trả rỗng là không đổi gì.
	soat: {mo, chua_ro} của đơn thời Pancake (so_don_erp_thuan.soat_moi): dấu cho Kế toán xem tiền (don_cho_soat)."""
	ma = str(ma or "").strip().upper()
	if not frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT, (ma,)):
		raise t.LoiDon("Không có đơn %s." % ma)
	# Đọc CÓ khoá: đọc thường trong giao dịch đã mở từ trước vẫn thấy bản cũ (REPEATABLE READ).
	d = frappe.get_doc(DT, ma, for_update=True)
	cu = json.loads(d.du_lieu or "{}")
	if callable(than):
		than = than(cu)
		if not than:
			return _doi(d)
	than = _than(than)
	if (cu.get("cu_pancake") or {}).get("nguyen"):
		from vagabond import chuyen_pancake

		cu = chuyen_pancake.doi_dang(ma, cu)
	o, giao = _dung(cu, than, get_datetime(d.giao_luc) if d.giao_luc else None)
	if o.get("cu_pancake"):
		# Từ đây ERP là bản đúng: lượt đọc nốt Pancake không được chép đè lên.
		o["cu_pancake"]["da_sua"] = 1
		if soat is not None:
			o["cu_pancake"].update(soat)
	if t.la_ma(ma) and ("items" in than or "status" in than):
		# Đổi món, huỷ hay mở lại đơn thì xét lại quà. Ghi tiền, đổi địa chỉ thì không.
		o, _luot = _dat_qua(o, get_datetime(d.creation), ma)
	if diem and not diem(o):
		return _doi(d)
	tra = 0
	if not diem and (o.get("diem_tru") or o.get("diem_cho_lai")):
		# Khách đang dùng điểm mà đơn huỷ, bớt món hay đã trả dư: trả phần điểm thừa cùng giao dịch này. Sales sửa lại như cũ thì giữ lại.
		from vagabond import diem_don

		tra = diem_don.can_lai(ma, cu, o)
	if ly_do is not None:
		d.huy_ly_do = str(ly_do)[:140]
	ra = _ghi(d, o, giao)
	if tra:
		diem_don.bao_tra_lai(ma, o, tra, cu.get("diem_khach") or o.get("diem_khach"))
	_keo_ngay(giao)
	return ra


def _keo_ngay(giao):
	"""Đưa đơn vừa ghi sang Vận đơn và đơn đặt trước ngay, không chờ nhịp 5 phút."""
	if giao:
		ngay = str(giao)[:10]
		frappe.enqueue("vagabond.cua_don.keo_ngay", queue="short", enqueue_after_commit=True, job_id="vgb_keo_don_" + ngay, deduplicate=True, ngay=ngay)


def keo_ngay(ngay):
	from frappe.utils.file_lock import LockTimeoutError

	from vagabond import van_don

	try:
		van_don._dong_bo_pancake(ngay, cho=van_don.CHO_KHOA_LICH)
	except LockTimeoutError:
		# Lượt kéo khác đang chạy; nhịp 5 phút kế tiếp sẽ lấy đơn này.
		pass


def _doi(r):
	return t.hien(r.name, json.loads(r.du_lieu or "{}"), get_datetime(r.creation), get_datetime(r.modified))


def doc(ma):
	r = frappe.db.get_value(DT, str(ma or "").strip().upper(), ["name", "du_lieu", "creation", "modified"], as_dict=True)
	return _doi(r) if r else None


def ban_moi(o):
	"""Khoá đơn ERP rồi đọc bản mới nhất. Nhịp đồng bộ đọc cả danh sách từ đầu lượt; tiền ghi vào đơn sau lúc đó thì bản
	trên tay đã cũ, ghi tiếp xuống vận đơn là đè lại số phải thu cũ. Đơn Pancake: trả đúng bản đang có."""
	ma = str((o or {}).get("id") or "").strip().upper()
	if not la_ma(ma) or not frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT, (ma,)):
		return o
	return _doi(frappe.get_doc(DT, ma, for_update=True))


def tim(p):
	"""Danh sách đơn ERP theo tham số của API Pancake: khoảng ngày giao, ngày cập nhật, ngày tạo, hoặc chữ tìm."""
	dk, gt = [], []
	cot = {"estimate_delivery_date": "giao_luc", "updated_at": "modified", "inserted_at": "creation"}.get(str(p.get("updateStatus") or ""), "creation")
	if p.get("startDateTime"):
		dk.append(cot + " >= %s")
		gt.append(t.tu_unix_vn(p["startDateTime"]))
	if p.get("endDateTime"):
		# Pancake nhận mốc cuối tới hết giây đó.
		dk.append(cot + " < date_add(%s, interval 1 second)")
		gt.append(t.tu_unix_vn(p["endDateTime"]))
	q = str(p.get("search") or "").strip()
	if q:
		so = "".join(c for c in q if c.isdigit())
		if t.la_ma(q):
			dk.append("name = %s")
			gt.append(q.upper())
		elif " " not in q and frappe.db.sql("select name from `tab%s` where name=%%s or find_in_set(%%s, ma_cu) limit 1" % DT, (q, q.upper())):
			# Đơn cũ: mã số, mã khách cầm (WOO2749) hay mã hệ thống bên Pancake.
			dk.append("(name = %s or find_in_set(%s, ma_cu))")
			gt += [q, q.upper()]
		elif len(so) >= 8 and not any(c.isalpha() for c in q):
			dk.append("(sdt like %s or sdt_nhan like %s)")
			gt += ["%" + so[-9:]] * 2
		else:
			dk.append("ten_khach like %s")
			gt.append("%" + q.replace("%", "") + "%")
	if not dk:
		return []
	if doc_pancake():
		dk.append("name >= 'A'")  # bản chép đơn cũ chưa bàn giao: Pancake đang trả đơn đó
	# Tìm theo chữ thì đủ một trang; theo khoảng ngày thì lấy hết, thiếu một đơn là bếp thiếu một bánh.
	gioi_han = " limit %d" % max(1, min(cint(p.get("page_size") or 100), 200)) if q else ""
	return [_doi(r) for r in frappe.db.sql("select name, du_lieu, creation, modified from `tab%s` where %s order by creation desc%s"
		% (DT, " and ".join(dk), gioi_han), tuple(gt), as_dict=True)]


# ---------------------------------------------------------------- tiền chuyển khoản

def quet_tien(chi=None):
	"""Mỗi 5 phút: dòng sao kê mang mã đơn ERP thì ghi số đã trả lên đơn, trang QR của khách chuyển sang
	Đã thanh toán. Việc Pancake từng làm với tài khoản ảo. Chỉ ghi trên đơn, không lập chứng từ.
	Đơn đã qua ngày giao NGAY_DO_TIEN ngày thì thôi dò. chi: danh sách mã đơn (ca kiểm)."""
	from vagabond import diem_don, trang_don
	from vagabond.ban_hang import _sepay_theo_don
	from vagabond.lib import cfg

	loc = [["trang_thai", "not in", list(t.DA_HUY)], ["cu_nguyen", "=", 0]]
	if doc_pancake():
		loc.append(["name", ">=", "A"])
	if chi is not None:
		loc.append(["name", "in", list(chi) or [""]])
	# Đơn đã trả đủ bằng thẻ vẫn dò: trang của đơn có cả hai cách, khách chuyển khoản thêm lần nữa thì kế toán phải biết để hoàn.
	# Đơn đủ tiền nhờ điểm cũng vẫn dò: khách có thể đã chuyển theo mã QR trước lúc dùng điểm, tiền về thì ghi và trả lại điểm (Codex #1098).
	giu = set(diem_don.ma_dang_giu(chi))
	# Đơn cũ thời Pancake có thể chưa ghi ngày giao: còn mở là còn dò.
	con_do = [["giao_luc", ">=", add_days(nowdate(), -NGAY_DO_TIEN)], ["giao_luc", "is", "not set"]]
	ds = [r.name for r in frappe.get_all(DT, filters=loc, or_filters=con_do, fields=["name", "phai_tra", "da_tra", "onepay_gd"], order_by="creation desc",
		limit_page_length=0) if r.da_tra < r.phai_tra - 0.5 or "da_ghi" in str(r.onepay_gd or "") or r.name in giu]
	ra = 0
	for i in range(0, len(ds), 100):
		theo = _sepay_theo_don(cfg().pancake_shop_id or "0", ds[i:i + 100])
		for ma, g in theo.items():
			try:
				ghi = _ghi_tien(ma, g.get("gd") or [])
				ra += ghi
				frappe.db.commit()
				if ghi:
					trang_don.quen_tien(ma)  # khách đang mở link thấy Đã thanh toán ngay
			except Exception:
				frappe.db.rollback()
				frappe.log_error(title="Sổ đơn ERP: ghi tiền chuyển khoản", message=frappe.get_traceback())
	if chi is None:
		from vagabond import noi_tien_don

		ra += noi_tien_don.quet()
	return ra


def _ghi_tien(ma, ten_gd):
	from vagabond.chiem_sao_ke import ghi_nhieu_ma  # gồm cả mã bill quầy

	gd = [{"name": r.name, "tien": (r.deposit or 0) - (r.withdrawal or 0), "luc": str(r.creation)[:19], "gio": str(r.get("vgb_gio_gd") or "")[:19],
		"ngay": str(r.get("date") or "")[:10]} for r in frappe.get_all("Bank Transaction",
		filters={"name": ["in", ten_gd or [""]]}, fields=["name", "deposit", "withdrawal", "creation", "date", "vgb_gio_gd", "description"],
		order_by="creation asc", limit_page_length=0) if not ghi_nhieu_ma(r.description)]
	frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT, (ma,))
	o = doc(ma)
	than = t.ghi_ngan_hang(o or {}, gd)
	if not o or not than:
		return 0
	tay = t.so(o.get("transfer_money"))
	o_truoc = o
	o = sua(ma, than, soat=t.soat_moi(o, gd))
	_thu_ngay(o)
	if "transfer_money" in than:
		frappe.get_doc({"doctype": "Comment", "comment_type": "Info", "reference_doctype": DT, "reference_name": ma,
			"content": "Sao kê báo tiền về, trừ %s vào số chuyển khoản đã ghi trước để không cộng hai lần." % t.vnd(tay - than["transfer_money"])}).insert(ignore_permissions=True)
	if o["con_thu"] <= 0:
		xong_tien(ma, bao=t.so(o_truoc.get("con_thu")) > 0)
	_bao_tra_hai_lan(ma, o)
	return 1


def don_cho_soat(chi=None):
	"""Đơn thời Pancake còn nợ, có dòng sao kê không rõ là cọc cũ hay khách trả thêm: dòng ở Việc cần làm của Kế toán, không
	báo từng đơn (anh Việt 01/01/2027). Trả đủ, huỷ, giao xong, hay đã bấm Ghi đã trả thì tự hết. chi: mã đơn (ca kiểm)."""
	loc = {"trang_thai": ["not in", list(t.DA_HUY) + [t.TT_DA_NHAN]], "cu_nguyen": 0, "du_lieu": ["like", '%"chua_ro": 1%']}
	if chi is not None:
		loc["name"] = ["in", list(chi) or [""]]
	return [r for r in frappe.get_all(DT, filters=loc, fields=["name", "giao_luc", "phai_tra", "da_tra"], order_by="giao_luc asc, name asc",
		limit_page_length=0) if r.da_tra < r.phai_tra - 0.5]


def _thu_ngay(o):
	"""Tiền về lúc đơn đang giao: số phải thu trên vận đơn đổi luôn, nhân viên giao hàng không thu khách lần hai."""
	from vagabond import van_don

	van_don.cap_nhat_thu(o)


def _bao_tra_hai_lan(ma, o):
	"""Khách trả đơn bằng cả thẻ lẫn chuyển khoản, dư tiền: báo kế toán hoàn, một tin cho mỗi mức tiền chuyển khoản."""
	du, the, ck = t.so(o.get("prepaid")) - t.so(o.get("total_price_after_sub_discount")), t.so(o.get("charged_by_onepay")), t.tu_ngan_hang(o)
	if du < 1 or the <= 0 or o.get("status") in t.DA_HUY:
		return
	from vagabond.kenh_zalo import bao

	bao("thong_bao", "cong_no", "Khách trả hai lần cho đơn %s, cần hoàn %s" % (ma, t.vnd(du)), [
		"Thẻ OnePay: %s, chuyển khoản: %s" % (t.vnd(the), t.vnd(ck)), "Tổng đơn: %s" % t.vnd(o.get("total_price_after_sub_discount")),
		"Kế toán hoàn %s cho khách." % t.vnd(du)], khoa="tra_hai_lan:%s:%d" % (ma, ck), ma_tin="kt_the_onepay")


def xong_tien(ma, bao=True):
	"""Đơn vừa trả đủ (chuyển khoản hay thẻ): đóng các yêu cầu QR đang chờ, xếp tin Đã nhận tiền cho khách, báo điện thoại Sales trong ca."""
	for x in frappe.get_all("Vagabond Yeu Cau TT", filters={"ma_don": ma, "tinh_trang": "Cho thanh toan"}, pluck="name"):
		frappe.db.set_value("Vagabond Yeu Cau TT", x, {"tinh_trang": "Da thanh toan", "tra_luc": now_datetime()})
	frappe.enqueue("vagabond.trang_don.doi_cach_tra", queue="short", enqueue_after_commit=True, ma_don=ma)
	from vagabond import qua_qr

	qua_qr.xep_cap(ma)
	if bao:
		from vagabond import bao_du_tien, tin_tu_dong

		tin_tu_dong.nhan_tien_ma(ma)
		bao_du_tien.xep(ma)
