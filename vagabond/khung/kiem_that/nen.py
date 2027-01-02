"""Khung KIỂM THỬ TÍCH HỢP: chạy trên site thật, có Frappe và ERPNext thật.

Vì sao phải có tệp này
----------------------
Ngày 21/08/2026, Kiên không nhập kho được. Nguyên nhân: bản v256 đính mã
nhà cung cấp vào dòng sổ cái của tài khoản 3311, mà ERPNext chỉ cho đính
đối tác lên tài khoản loại Receivable, Payable hoặc Equity. Mỗi lần bấm
Xác nhận nhập kho là ERPNext ném lỗi và cả tiệm đứng.

Lỗi đó lọt qua cổng tám công đoạn vì bộ kiểm thử tầng khung chỉ chạy PHÉP
THUẦN của mình. Hàm `gan_doi_tac` chạy đúng răm rắp: nó nhận danh sách
dòng, nó điền đối tác, ca kiểm xanh. Cái nó không hỏi là câu quan trọng
nhất: **hệ lõi có CHẤP THUẬN cái mình vừa điền không.**

Bộ kiểm tầng khung không bao giờ trả lời được câu đó, vì nó chạy tay
không, không có Frappe, không có site. Nên phải có tầng thứ hai: dựng
chứng từ thật, gọi `submit()` thật, để ERPNext chạy hết chuỗi validation
của nó. Hệ ném lỗi là ca kiểm ĐỎ.

Chạy ở đâu
----------
TRÊN SITE THẬT, qua cửa `vagabond.khung.kiem_that.cua.chay`. Không bao giờ
chạy ở máy chạy CI của GitHub: ở đó không có Frappe, các mô đun này không
nạp nổi. Cổng `kiem_truoc_deploy.sh` chỉ nhắc, không chạy.

Ba lớp bảo vệ dữ liệu thật
--------------------------
1. **Điểm lưu (savepoint).** Mở điểm lưu trước mỗi ca, `rollback` về đúng
   điểm đó sau mỗi ca. Chứng từ ảo có thật trong cơ sở dữ liệu suốt lúc
   chạy, đủ để ERPNext chạy đầy đủ validation, rồi biến mất hoàn toàn.

2. **Khoá tay lái giao dịch.** `frappe.db._disable_transaction_control` là
   bộ đếm của chính Frappe (xem `frappe/database/database.py`, và cách
   Frappe dùng nó ở `frappe/model/document.py` quanh doc_events). Khi nó
   lớn hơn 0 thì mọi lời gọi `frappe.db.commit()` lạc trong hook hay trong
   ERPNext đều bị bỏ qua. Không có nó thì một `commit()` duy nhất ở giữa
   đường sẽ ghi thẳng chứng từ ảo vào sổ thật, và điểm lưu thành vô nghĩa.

3. **Cấm gửi ra ngoài.** Cờ `frappe.flags.vagabond_kiem_that` bật suốt lúc
   chạy. `thong_bao.gui` và đường gửi thư đọc cờ đó rồi im lặng. Điểm lưu
   chỉ hoàn nguyên được cơ sở dữ liệu, KHÔNG hoàn nguyên được một cái
   chuông đã bắn vào điện thoại Uyên hay một lá thư đã bay tới nhà cung
   cấp.

Sau khi chạy hết, `chay_het` tự dựng một hàng rào: mọi chứng từ đã tạo
phải KHÔNG còn tồn tại, và số lượng chứng từ mỗi loại phải bằng đúng lúc
trước khi chạy. Lệch một cái là báo đỏ ngay trong kết quả trả về, để người
gọi biết mà đi dọn chứ không phải phát hiện sau ba tuần.

Điều tuyệt đối không được làm ở tầng này
----------------------------------------
Không ca kiểm nào được chạm tới hoá đơn điện tử đã gửi cơ quan thuế, không
ca nào được sửa dữ liệu quá khứ, không ca nào được gọi `frappe.db.commit`.
Anh Việt chốt 13/08/2026: dữ liệu quá khứ là vùng cấm.
"""

import datetime
import traceback
import types
import re
import uuid
from contextlib import contextmanager
from unittest.mock import patch

import frappe
from frappe.utils import nowdate

from vagabond import thue_ban_ra
from vagabond.khung.kiem_that import cach_ly_thuan as clt

HAN_8_THAT = thue_ban_ra.han_8

# Tên điểm lưu. Một tên cố định là đủ, vì các ca chạy nối tiếp chứ không
# lồng nhau.
DIEM_LUU = "vagabond_kiem_that"

CA = []          # danh sách (tên, hàm)
_LOI = []        # các câu báo hỏng của ca đang chạy
_DA_TAO = []     # (doctype, tên) mọi chứng từ ca kiểm đã tạo ra
_DA_CHAN = []    # (loại, chi tiết) tác vụ nền, lời gọi ra ngoài bị chặn trong ca (#793 P0)
_SINGLES = None  # tên mọi doctype Single trên site, đọc một lần


def ca(ten):
	"""Ghi danh một ca kiểm thử tích hợp."""
	def boc(ham):
		CA.append((ten, ham))
		return ham
	return boc


# ---------------------------------------------------------------- so sánh


def la(nhan, duoc, mong):
	if isinstance(duoc, float) or isinstance(mong, float):
		ok = abs(float(duoc) - float(mong)) < 0.000001
	else:
		ok = duoc == mong
	if not ok:
		_LOI.append("%s: được %r ¦ mong %r" % (nhan, duoc, mong))


def dung(nhan, dieu):
	la(nhan, bool(dieu), True)


def cau_loi(e):
	"""Câu lỗi của Frappe, bỏ thẻ HTML để đọc được trong kết quả trả về."""
	try:
		from frappe.utils import strip_html_tags

		return strip_html_tags(str(e)).strip()
	except Exception:
		return str(e)


def khong_nem(nhan, ham):
	"""Gọi hàm này KHÔNG được ném lỗi. Ném là ca kiểm ĐỎ.

	Đây là phép quan trọng nhất của cả tầng kiểm thử này. Vụ 3311 sẽ bị bắt
	đúng ở đây: `submit()` ném "Loại đối tác và Đối tác chỉ có thể được đặt
	cho tài khoản Phải thu / Phải trả", và câu đó vào thẳng kết quả.
	"""
	try:
		return ham()
	except Exception as e:
		_LOI.append("%s: hệ ném lỗi: %s" % (nhan, cau_loi(e)))
		return None


# ------------------------------------------------------------ dựng dữ liệu


def cong_ty():
	return (frappe.defaults.get_user_default("Company")
		or frappe.db.get_value("Company", {"name": ["!=", ""]}, "name"))


def _mot(doctype, dieu_kien, sap_xep="creation desc"):
	return frappe.db.get_value(doctype, dieu_kien, "name", order_by=sap_xep)


def chu_thu(dai=8):
	"""Chữ thường ngẫu nhiên để đặt tên thử. KHÔNG có số: "Hộp thử C1537" bị khuôn tên mã
	(quy_tac_ma) hiểu là có model, ca đỏ lúc có lúc không tuỳ chữ rơi vào."""
	return "".join(chr(97 + int(c, 16)) for c in uuid.uuid4().hex[:dai])


def mot_nha_cung_cap():
	return _mot("Supplier", {"disabled": 0})


def mot_mon_theo_ton(cty):
	"""Một mã hàng theo tồn kho, MUA ĐƯỢC, không lô, không serial, không tài sản.

	`is_purchase_item` là bắt buộc, không phải cho gọn: lần chạy đầu tiên
	ngày 21/08/2026 khung này chọn nhầm BAWC00146 là hàng chỉ để bán, và
	ERPNext chặn ngay với câu "Sản phẩm BAWC00146 chưa được đánh dấu là
	purchase". Đó là bằng chứng khung chạy đúng, nhưng ca kiểm đỏ vì đề
	bài sai chứ không phải vì hệ hỏng, và một ca kiểm đỏ nhầm thì lần sau
	không ai đọc nó nữa.

	Loại lô và serial ra để chứng từ ảo không phải khai số lô, chứ không
	phải vì đường đó không đáng kiểm. Muốn kiểm đường lô thì viết ca riêng
	có khai lô đàng hoàng.
	"""
	return _mot("Item", {
		"is_stock_item": 1, "disabled": 0, "has_batch_no": 0,
		"has_serial_no": 0, "is_fixed_asset": 0, "is_purchase_item": 1,
	})


def mot_kho(cty):
	return _mot("Warehouse", {"company": cty, "is_group": 0, "disabled": 0},
		"creation asc")


def phieu_nhap_ao(so_luong=1, don_gia=1000):
	"""Dựng và GHI SỔ một phiếu nhập kho ảo. Ném lỗi thì để nó ném ra.

	Người gọi bọc bằng `khong_nem` để câu lỗi của ERPNext thành lời báo của
	ca kiểm. Phiếu này sẽ biến mất khi ca kiểm kết thúc.
	"""
	cty = cong_ty()
	ncc, mon, kho = mot_nha_cung_cap(), mot_mon_theo_ton(cty), mot_kho(cty)
	# Nói rõ thiếu cái gì. Thiếu dữ liệu nền mà để nó nổ trong lòng ERPNext
	# thì câu lỗi trả về không ai đoán ra là do đâu.
	for nhan, gia_tri in (("nhà cung cấp", ncc), ("mã hàng mua được", mon),
			("kho lá", kho)):
		if not gia_tri:
			frappe.throw("Site này chưa có %s nào hợp lệ để dựng chứng từ thử."
				% nhan)
	doc = frappe.new_doc("Purchase Receipt")
	doc.company = cty
	doc.supplier = ncc
	doc.posting_date = frappe.utils.today()
	doc.append("items", {
		"item_code": mon,
		"qty": so_luong,
		"rate": don_gia,
		"warehouse": kho,
	})
	doc.insert()
	_DA_TAO.append((doc.doctype, doc.name))
	doc.submit()
	return doc


def so_cai_cua(doc):
	"""Các dòng sổ cái của một chứng từ vừa ghi sổ."""
	return frappe.get_all("GL Entry", filters={
		"voucher_type": doc.doctype, "voucher_no": doc.name, "is_cancelled": 0,
	}, fields=["account", "party_type", "party", "debit", "credit"])


# ------------------------------------------------------------------- chạy


def gia_http(get=None, post=None):
	"""Thay hàm gọi HTTP mà Server Script và app dùng bằng hàm giả của ca, cho cả hai bản Frappe.

	Bản cũ: script gọi frappe.integrations.utils.make_*_request. Bản mới: script gọi
	safe_exec.make_safe_*_request, có phép chặn địa chỉ nội bộ và phiên HTTP riêng.
	"""
	from contextlib import ExitStack
	from unittest.mock import patch

	from frappe.integrations import utils as tich_hop
	from frappe.utils import safe_exec

	chong = ExitStack()
	for ten, ham in (("get", get), ("post", post)):
		if ham is None:
			continue
		chong.enter_context(patch.object(tich_hop, "make_%s_request" % ten, ham))
		if hasattr(safe_exec, "make_safe_%s_request" % ten):
			chong.enter_context(patch.object(safe_exec, "make_safe_%s_request" % ten, ham))
	return chong


def xoa_tep_thu(tep):
	"""Xoá tệp do ca tạo, dọn cả trên đĩa. Trả về đường dẫn đã xoá.

	Frappe bản mới chỉ xoá tệp trên đĩa sau commit, mà ca kiểm luôn lùi điểm lưu nên commit
	không tới. Ca tự dọn đúng tệp của mình qua hàm của File, chạy được trên cả hai bản.
	"""
	from pathlib import Path
	duong = Path(tep.get_full_path())
	tep.delete(ignore_permissions=True)
	if duong.exists():
		tep._delete_file_on_disk()
	return duong


def tep_da_xoa(duong, ten):
	"""Tệp `ten` đã được app xoá, kể cả khi nền mới hẹn xoá trên đĩa tới sau commit.

	Chỉ chạy đúng lệnh xoá đang chờ của tệp này, không đụng việc chờ commit của chỗ khác.
	"""
	import os

	for viec in list(getattr(frappe.db.after_commit, "_functions", None) or []):
		tep = getattr(viec, "__self__", None)
		if getattr(tep, "doctype", "") == "File" and tep.name == ten:
			viec()
	return not os.path.exists(duong)


def _dem(cac_doctype):
	return {dt: frappe.db.count(dt) for dt in cac_doctype}


def _con_rac():
	"""Chứng từ ca lập mà điểm lưu không lùi được, còn nằm lại."""
	return [{"doctype": dt, "ten": ten} for dt, ten in _DA_TAO if frappe.db.exists(dt, ten)]


def _cac_singles():
	global _SINGLES
	if _SINGLES is None:
		try:
			_SINGLES = set(frappe.get_all("DocType", filters={"issingle": 1}, pluck="name") or ())
		except Exception:
			_SINGLES = set()
	return _SINGLES


def _gia_tri_sql(a, kw):
	if "values" in kw:
		return kw["values"]
	return a[0] if a else ()


def _doc_singles():
	"""Toàn bộ tabSingles (doctype, field, value). Đọc trước và sau mỗi ca."""
	try:
		return list(frappe.db.sql("select doctype, field, value from `tabSingles`") or ())
	except Exception:
		return []


def _don_cache_singles(cac_dt, xoa_goc):
	for dt in cac_dt:
		try:
			xoa_goc(dt, dt)
		except Exception:
			pass
		try:
			frappe.clear_cache(doctype=dt)
		except Exception:
			pass


def _don_cache_mac_dinh():
	try:
		from frappe.cache_manager import clear_defaults_cache
		clear_defaults_cache()
	except Exception:
		pass


def ma_chu(dai=8):
	"""Đuôi mã giả chỉ toàn chữ. Mã hex ngẫu nhiên có lúc ra 8 chữ số liền nhau, bộ chặn số tài khoản tưởng là số
	tài khoản nên không gửi tin và ca đỏ oan (bench #1168, chừng 1 trong 40 lượt)."""
	return "".join("GHJKMNPQRS"[int(c)] if c.isdigit() else c for c in frappe.generate_hash(length=dai).upper())


@contextmanager
def singles_rieng(*cac_dt):
	"""Cài đặt riêng của ca (#793 P0, loại 15): mọi câu SQL đọc, ghi `tabSingles` của
	các Cài đặt `cac_dt` được chuyển sang tên giả, kể cả câu Frappe tự dựng khi
	get_doc, save, set_single_value. Ca bắt đầu với Cài đặt TRỐNG (không chép giá trị
	thật), không đọc và không ghi dòng thật. Bộ đệm của Cài đặt được dọn trước và sau,
	để giá trị giả không nằm lại trong Redis cho người dùng thật đọc."""
	ban_do = {dt: clt.ten_gia(dt) for dt in cac_dt}
	goc = frappe.db.sql

	def sql(query, *a, **kw):
		v = _gia_tri_sql(a, kw)
		q, v2 = clt.doi_singles(query, v, ban_do)
		if "values" in kw:
			kw["values"] = v2
		elif a:
			a = (v2,) + tuple(a[1:])
		elif v2 != v:
			kw["values"] = v2
		return goc(q, *a, **kw)

	_don_cache_singles(cac_dt, frappe.clear_document_cache)
	frappe.db.value_cache.clear()
	try:
		with patch.object(frappe.db, "sql", sql):
			yield ban_do
	finally:
		frappe.db.value_cache.clear()
		_don_cache_singles(cac_dt, frappe.clear_document_cache)


def _dong_that(cac_dt):
	return sorted(tuple("" if x is None else str(x) for x in r) for r in _doc_singles() if r[0] in cac_dt)


def _boc_rieng(ham, cac_dt):
	def boc():
		that = _dong_that(cac_dt)
		with singles_rieng(*cac_dt):
			ham()
		# Đọc NGAY sau ca, còn trong điểm lưu: chứng minh ca không ghi dòng thật,
		# không chỉ chứng minh điểm lưu đã lùi.
		la("Cài đặt thật giữ nguyên trong ca (%s)" % ", ".join(cac_dt), _dong_that(cac_dt), that)
	boc.__module__ = getattr(ham, "__module__", None)
	boc.__name__ = getattr(ham, "__name__", "ca")
	boc.cai_dat_rieng = tuple(cac_dt)
	return boc


def cai_dat_rieng_cho_tep(ten_mo_dun, *cac_dt):
	"""Bọc mọi ca đã đăng ký từ mô đun `ten_mo_dun` trong `singles_rieng(*cac_dt)`.
	Gọi ở CUỐI tệp ca kiểm, sau khi mọi @ca đã chạy."""
	for i, (ten, ham) in enumerate(CA):
		if getattr(ham, "__module__", None) == ten_mo_dun and not getattr(ham, "cai_dat_rieng", None):
			CA[i] = (ten, _boc_rieng(ham, cac_dt))


def _chan_viec(self, f=None, *a, **kw):
	"""Thay rq.Queue.enqueue_call trong ca: ghi lại, trả một job giả, không đẩy vào Redis.

	Chặn ở tầng rq (lớp cuối trước Redis), không ở frappe.enqueue: mọi logic của Frappe (job_id,
	deduplicate, enqueue_after_commit) vẫn chạy thật, và ca tự patch rq.Queue.enqueue_call (như
	HĐĐT #266 giả lập Redis hỏng để đi đường dự phòng) vẫn đè được lớp này."""
	ham = kw.get("func", f)
	ten = (kw.get("kwargs") or {}).get("method") or ham
	_DA_CHAN.append(("tac_vu", str(getattr(ten, "__name__", ten) or "")[:120]))
	ma = kw.get("job_id") or "ca-kiem-chan"
	return types.SimpleNamespace(id=ma, get_id=lambda: ma, get_status=lambda refresh=False: "queued")


def _la_noi_bo(url):
	m = re.match(r"^[a-z]+://(\[[^\]]+\]|[^/:?#]+)", str(url or ""), re.I)
	host = (m.group(1) if m else "").strip("[]").lower()
	return host in ("127.0.0.1", "localhost", "::1")


# Frappe f33ac3f Database.rollback(save_point) chỉ dọn value_cache, không
# chạy/reset CallbackManager; ERPNext de59166 stock.get_warehouse_account_map
# giữ bản đồ ở flags suốt request. Ca sau phải thấy kho mới của chính nó.
@contextmanager
def _cach_ly():
	# Frappe __init__.set_user đổi cả sid/data/form_dict và cache quyền.
	# Giữ object session gốc mà HTTP session_obj cũng đang tham chiếu.
	phien = getattr(frappe.local, "session", None)
	phien_cu = dict(phien) if phien is not None else None
	truong_phien = ("form_dict", "cache", "jenv_restricted", "jenv_unrestricted",
		"role_permissions", "new_doc_templates", "user_perms")
	request_cu = {k: (hasattr(frappe.local, k), getattr(frappe.local, k, None))
		for k in truong_phien}
	# Mẫu bản ghi mới của Frappe giữ luôn ngày mặc định "Today" của lần tạo đầu tiên. Trên site mỗi yêu cầu, mỗi việc nền bắt
	# đầu với bộ mẫu trống; bench chạy một tiến trình dài nên qua nửa đêm phiếu mới vẫn mang ngày hôm trước. Cho mỗi ca như site.
	frappe.local.new_doc_templates = {}
	co_cu = frappe.flags.get("vagabond_kiem_that")
	co_co = "vagabond_kiem_that" in frappe.flags
	khoa_cu = frappe.db._disable_transaction_control
	ban_do_co = "warehouse_account_map" in frappe.flags
	ban_do_cu = frappe.flags.get("warehouse_account_map")
	chuong_co = hasattr(frappe.local, "_realtime_log")
	chuong_cu = list(getattr(frappe.local, "_realtime_log", []))
	doi_cu = [(getattr(frappe.db, k), getattr(frappe.db, k)._functions.copy())
		for k in ("before_commit", "after_commit", "before_rollback", "after_rollback")]
	cham = set()
	dau_tao = len(_DA_TAO)
	xoa_goc = frappe.clear_document_cache
	sql_goc = frappe.db.sql
	singles = _cac_singles()
	singles_ghi = set()
	thu_cu = (("mute_emails" in frappe.flags), frappe.flags.get("mute_emails"))

	def xoa(dt, name=None):
		cham.add((dt, name))
		return xoa_goc(dt, name)

	def chan_ddl(*a, **kw):
		# sql_ddl của Frappe tự bỏ khoá rồi commit trước DDL. Báo đỏ TRƯỚC
		# khi nó được chạy, không cố dựng lại savepoint sau một commit thật.
		raise RuntimeError("Ca kiểm gọi DDL làm mất điểm lưu; dựng schema trong nen_bench trước khi chạy ca.")

	def sql(query, *a, **kw):
		cau = query.decode() if isinstance(query, bytes) else str(query)
		cau = re.sub(r"/\*.*?\*/|--[^\n]*", " ", cau, flags=re.S).strip().lower()
		if (re.match(r"^(commit|begin|start\s+transaction|truncate|alter|drop|create|rename)\b", cau)
				or (re.match(r"^rollback\b", cau) and not re.match(r"^rollback\s+to\s+(savepoint\s+)?\w+\s*;?$", cau))):
			raise RuntimeError("Ca kiểm gọi SQL phá điểm lưu: " + cau[:120])
		if singles and "singles" in cau:
			singles_ghi.update(clt.singles_bi_ghi(query, _gia_tri_sql(a, kw), singles))
		return sql_goc(query, *a, **kw)

	# #793 P0: điểm lưu không lùi được tác vụ đã đẩy vào hàng đợi Redis, thư gửi ngay
	# hay lời gọi HTTP. Trong ca: thư câm, tác vụ nền chỉ ghi lại, gọi ra ngoài bị chặn.
	# Tác vụ nền chặn ở rq.Queue.enqueue_call (xem _chan_viec): ca tự patch tầng đó vẫn đè được.
	# v1020: từ 01/01/2027 đơn ngày hôm nay tính 10%. Các ca cũ khai mẫu 8% và mong số 8%,
	# nên trong ca hạn 8% đứng yên. Ca về mốc đổi thuế tự đặt hạn, xem thu_thue_ky_hieu_1020.
	vo = [patch.object(thue_ban_ra, "han_8", lambda: datetime.date(2999, 12, 31))]
	# v1420 (Codex #1475): hang_ve xét mọi phiếu nhập nháp để chia hoá đơn. Trong ca chỉ đọc phiếu của nhà cung cấp do ca dựng.
	from vagabond import hang_ve

	vo.append(patch.object(hang_ve, "_loc_song", lambda: {"docstatus": 0, "is_return": 0,
		"supplier": ["in", [ten for dt, ten in _DA_TAO if dt == "Supplier"] or [""]]}))
	try:
		import rq as _rq
		vo.append(patch.object(_rq.Queue, "enqueue_call", _chan_viec))
	except Exception:
		pass
	try:
		import requests.sessions as _rs
		goi_goc = _rs.Session.request

		def goi(self, method, url, *a, **kw):
			if _la_noi_bo(url):
				return goi_goc(self, method, url, *a, **kw)
			_DA_CHAN.append(("goi_ra_ngoai", "%s %s" % (method, str(url).split("?")[0][:120])))
			raise RuntimeError("Ca kiểm cấm gọi ra ngoài: %s" % str(url).split("?")[0][:120])
		vo.append(patch.object(_rs.Session, "request", goi))
	except Exception:
		pass

	frappe.flags.pop("warehouse_account_map", None)
	frappe.local.request_cache.clear()
	# Ca trước đã lùi, số phiếu được cấp lại: bỏ bộ nhớ theo số phiếu của ERPNext (lo_hang.lui_diem_luu).
	if getattr(frappe.local, "future_sle", None):
		frappe.local.future_sle = {}
	frappe.db.value_cache.clear()
	frappe.db._disable_transaction_control = khoa_cu + 1
	frappe.flags.vagabond_kiem_that = True
	frappe.flags.mute_emails = True
	try:
		with patch.object(frappe, "clear_document_cache", xoa), patch.object(frappe.db, "sql_ddl", chan_ddl), patch.object(frappe.db, "sql", sql):
			for v in vo:
				v.start()
			try:
				yield
			finally:
				for v in reversed(vo):
					v.stop()
	finally:
		try:
			# Cài đặt (Single) ca đã ghi: dòng đã lùi bằng điểm lưu, bộ đệm thì không.
			_don_cache_singles(singles_ghi, xoa_goc)
			# Dọn cache của cả dữ liệu nền đã sửa lẫn tài liệu thử vừa tạo.
			# Không xoá chứng từ. Dữ liệu chỉ được lùi bằng savepoint.
			for dt, name in cham | set(_DA_TAO[dau_tao:]):
				xoa_goc(dt, name)
			# Giá trị mặc định chung (frappe.defaults) cũng vậy: ca v884 lưu Bảng giá mua làm mặc định, lùi rồi mà
			# phiếu yêu cầu mua của ca ngay sau vẫn trỏ về bảng giá đã mất (bench #1275).
			_don_cache_mac_dinh()
		finally:
			if phien is not None:
				phien.clear()
				phien.update(phien_cu)
				frappe.local.session = phien
			for k, (co, cu) in request_cu.items():
				if co:
					setattr(frappe.local, k, cu)
				elif hasattr(frappe.local, k):
					delattr(frappe.local, k)
			# set_user trong ca thay hẳn frappe.local.cache, nên mọi lần dọn ở trên chỉ tới bộ đệm mới. Bộ đệm cũ trả lại
			# đây còn tài liệu ca đọc TRƯỚC khi đổi người, kể cả Cài đặt riêng của ca (bench #1343). Chỉ bỏ tài liệu, không
			# làm trống cả bộ đệm: giá trị ngắn hạn trong Redis theo mã đơn (trang_don._tien) còn của ca trước dùng cùng mã.
			dem = getattr(frappe.local, "cache", None)
			for k in list(dem) if isinstance(dem, dict) else []:
				if "document_cache::" in (k.decode("utf-8", "replace") if isinstance(k, bytes) else str(k)):
					dem.pop(k, None)
			for bo, cu in doi_cu:
				bo._functions = cu
			frappe.flags.pop("warehouse_account_map", None)
			if ban_do_co:
				frappe.flags.warehouse_account_map = ban_do_cu
			if chuong_co:
				frappe.local._realtime_log = chuong_cu
			elif hasattr(frappe.local, "_realtime_log"):
				del frappe.local._realtime_log
			frappe.local.request_cache.clear()
			frappe.db.value_cache.clear()
			frappe.db._disable_transaction_control = khoa_cu
			if thu_cu[0]:
				frappe.flags.mute_emails = thu_cu[1]
			else:
				frappe.flags.pop("mute_emails", None)
			frappe.flags.vagabond_kiem_that = False
			if co_co:
				frappe.flags.vagabond_kiem_that = co_cu
			else:
				frappe.flags.pop("vagabond_kiem_that", None)


DEM_CANH = ("Purchase Receipt", "Purchase Invoice", "Stock Ledger Entry",
	"GL Entry", "Sales Invoice", "Stock Entry", "Work Order", "BOM",
	"Warehouse", "Account", "Batch", "Serial and Batch Bundle")


def _chay_mot(ham):
	"""Chạy một ca trong điểm lưu riêng rồi lùi. Trả (các lỗi, mất điểm lưu)."""
	global _LOI
	_LOI = []
	mat_diem_luu = False
	try:
		with _cach_ly():
			frappe.db.savepoint(DIEM_LUU)
			try:
				ham()
			except Exception:
				_LOI.append("nổ giữa chừng:\n" + traceback.format_exc())
			finally:
				try:
					frappe.db.rollback(save_point=DIEM_LUU)
				except Exception:
					mat_diem_luu = True
					_LOI.append("KHÔNG lùi được về điểm lưu, DỪNG lượt kiểm: " + traceback.format_exc())
	except Exception:
		mat_diem_luu = True
		_LOI.append("Lỗi bảo vệ khung kiểm, DỪNG lượt kiểm: " + traceback.format_exc())
	return _LOI, mat_diem_luu


def chay_het(im=1):
	"""Chạy mọi ca trong điểm lưu riêng; mất điểm lưu thì dừng cả lượt."""
	global _LOI
	# Các ca cũ import danh sách này trực tiếp. Giữ cùng object qua hai
	# lượt để không mất dấu chứng từ và cache cần dọn của những ca đó.
	_DA_TAO.clear()
	_DA_CHAN.clear()
	cai_dat_lech = []
	truoc = _dem(DEM_CANH)
	ket, qua_nua_dem = [], []
	dat = hong = da_chay = 0
	mat_diem_luu = False

	for ten, ham in clt.xep_ca(CA):
		da_chay += 1
		sg_truoc = _doc_singles()
		ngay = nowdate()
		_LOI, mat_diem_luu = _chay_mot(ham)
		lech_sg = [] if mat_diem_luu else clt.singles_lech(sg_truoc, _doc_singles())
		if (not lech_sg and clt.hong_vi_doi_ngay(_LOI, mat_diem_luu, ngay, nowdate())
				and _dem(DEM_CANH) == truoc and not _con_rac()):
			# Ca đọc "hôm nay" nhiều lần: nửa đêm rơi vào giữa thì phiếu lập ngày cũ, phép so tính ngày mới. Kết quả đó
			# không nói gì về mã. Chạy lại trọn ca trong ngày mới, đúng một lần, vẫn phải đạt đủ. Lượt đầu để sót Cài đặt
			# hay chứng từ thì KHÔNG chạy lại: lượt sau có thể xoá dấu và che mất lỗi cách ly.
			qua_nua_dem.append({"ca": ten, "loi_luot_dau": list(_LOI)})
			_LOI, mat_diem_luu = _chay_mot(ham)
			lech_sg = [] if mat_diem_luu else clt.singles_lech(sg_truoc, _doc_singles())
		if lech_sg:
			cai_dat_lech.append({"ca": ten, "cai_dat": lech_sg})
			_LOI.append("Cài đặt thật (tabSingles) khác trước ca: %s" % ", ".join(lech_sg))
		if _LOI:
			hong += 1
			ket.append({"ca": ten, "dat": 0, "loi": list(_LOI)})
		else:
			dat += 1
			if not im:
				ket.append({"ca": ten, "dat": 1, "loi": []})
		if mat_diem_luu:
			break

	sau = _dem(DEM_CANH)
	rac = _con_rac()
	lech = {dt: [truoc[dt], sau[dt]] for dt in DEM_CANH if truoc[dt] != sau[dt]}
	return {
		"so_ca": len(CA), "da_chay": da_chay, "chua_chay": len(CA) - da_chay,
		"dat": dat, "hong": hong, "ket_qua": ket,
		"mat_diem_luu": mat_diem_luu,
		"chung_tu_con_sot": rac, "so_luong_lech": lech,
		"cai_dat_lech": cai_dat_lech, "qua_nua_dem": qua_nua_dem,
		"da_chan": {"tac_vu": sum(1 for k, _ in _DA_CHAN if k == "tac_vu"),
			"goi_ra_ngoai": sorted({c for k, c in _DA_CHAN if k == "goi_ra_ngoai"})[:20]},
		"sach": 1 if (not mat_diem_luu and not rac and not lech and not cai_dat_lech) else 0,
	}
