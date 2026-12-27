"""Bo chay kiem thu, va ban gia lap Frappe toi thieu.

Khong import thu vien ngoai nao (tieu chuan so 9). Ca tep nay chay duoc
bang python3 tran.
"""

import datetime
import sys
import types
import traceback

# Ngay co dinh cho moi ca kiem thu. KHONG dung ngay hom nay: mot bo kiem
# thu ma hom nay xanh mai do la bo kiem thu vo dung.
HOM_NAY = datetime.date(2026, 8, 15)

CA = []          # danh sach (ten, ham)
_LOI = []        # cac cau bao hong cua ca dang chay


def ca(ten):
	"""Ghi danh mot ca kiem thu."""
	def boc(ham):
		CA.append((ten, ham))
		return ham
	return boc


# ---------------------------------------------------------------- so sanh

def la(nhan, duoc, mong):
	"""Hai gia tri phai bang nhau. So thuc so voi sai so rat nho."""
	if isinstance(duoc, float) or isinstance(mong, float):
		ok = abs(float(duoc) - float(mong)) < 0.000001
	else:
		ok = duoc == mong
	if not ok:
		_LOI.append("%s: được %r ¦ mong %r" % (nhan, duoc, mong))


def dung(nhan, dieu):
	la(nhan, bool(dieu), True)


def nem(nhan, ham, loai=Exception):
	"""Goi ham nay PHAI nem loi. Khong nem cung la hong."""
	try:
		ham()
	except loai:
		return
	except Exception as e:
		_LOI.append("%s: nem sai loại lỗi %r" % (nhan, e))
		return
	_LOI.append("%s: không ném lỗi" % nhan)


# ------------------------------------------------------------------ chay

def chay_het(im=0):
	"""Chay moi ca da ghi danh. Tra ve so ca hong."""
	global _LOI
	dat = hong = 0
	for ten, ham in CA:
		_LOI = []
		try:
			ham()
		except Exception:
			_LOI.append("nổ giữa chừng:\n" + traceback.format_exc())
		if _LOI:
			hong += 1
			print("  HỎNG  " + ten)
			for x in _LOI:
				print("         " + x)
		else:
			dat += 1
			if not im:
				print("  đạt   " + ten)
	print("")
	print("%d ca đạt, %d ca hỏng, tổng %d ca." % (dat, hong, dat + hong))
	return hong


# ------------------------------------------------- ban gia lap Frappe
#
# CHI dung cho kiem thu, va chi du de NAP duoc mo dun nghiep vu roi goi
# ham thuan ben trong. Khong phai ban mo phong Frappe.
#
# Neu mai nay them mot ham frappe moi vao mo dun nghiep vu thi bo kiem thu
# se no ngay o day. Do la co y: no nhac rang vua them mot chho phu thuoc
# vao Frappe, va phai can nhac xem cho do co dang thuan hay khong.

BANG_GIA = {}    # doctype -> danh sach dong ma frappe.get_all se tra ve


class Doi(dict):
	"""Dictionary truy cap duoc bang dau cham, giong frappe._dict."""

	def __getattr__(self, k):
		try:
			return self[k]
		except KeyError:
			raise AttributeError(k)


def _getdate(v=None):
	if v is None or v == "":
		return HOM_NAY
	if isinstance(v, datetime.datetime):
		return v.date()
	if isinstance(v, datetime.date):
		return v
	return datetime.date(*[int(x) for x in str(v)[:10].split("-")])


def _flt(v, p=None):
	# Co ton trong so le nhu frappe.utils.flt that. Ban cu bo qua tham so p,
	# nen ca kiem nao dua vao phep lam tron deu do mau xanh gia (27/08/2026).
	try:
		x = float(v or 0)
	except (TypeError, ValueError):
		return 0.0
	if p is None:
		return x
	try:
		return round(x, int(p))
	except (TypeError, ValueError):
		return x


def _cint(v):
	try:
		return int(float(v or 0))
	except (TypeError, ValueError):
		return 0


def gia_lap():
	"""Cai ban Frappe gia vao sys.modules. Goi TRUOC khi nap mo dun nghiep vu."""
	if "frappe" in sys.modules:
		return sys.modules["frappe"]

	fr = types.ModuleType("frappe")
	fr.get_roles = lambda *a, **k: ["System Manager"]

	# Frappe that nem ValidationError chu khong nem Exception tran, va co
	# ma bat rieng loai do: `lo_hang.gan_lo` nem tiep ValidationError (de
	# cau bao thieu hang len duoc mat bep) nhung NUOT moi loi khac. Ban gia
	# thieu lop nay thi khong ca kiem nao chay duoc doan do.
	class ValidationError(Exception):
		pass

	fr.ValidationError = ValidationError

	# frappe.flags that la _dict: gan thuoc tinh la gan khoa. Ma nghiep vu
	# giuong co (frappe.flags.x = True) roi doc bang .get("x"); ban gia phai
	# giu dung hai chieu do, khong thi co giuong len roi khong ai thay.
	class CoGia(dict):
		def __getattr__(self, k):
			return self.get(k)

		def __setattr__(self, k, v):
			self[k] = v

	fr.flags = CoGia()

	def _throw(msg, *a, **k):
		raise ValidationError(msg)

	fr.throw = _throw
	def _whitelist(*a, **k):
		def dang_ky(f):
			f.__vgb_methods__ = k.get('methods')
			return f
		return dang_ky
	fr.whitelist = _whitelist
	# Frappe boc ham standard_queries bang decorator nay. Ban gia chi tra
	# nguyen ham, vi phan can kiem la phep loc chu khong phai phep gac dau vao.
	fr.validate_and_sanitize_search_inputs = lambda f: f
	fr._dict = Doi
	fr.log_error = lambda *a, **k: None
	fr.get_traceback = lambda *a, **k: ""
	fr.local = types.SimpleNamespace(form_dict={}, lang="vi")
	fr.session = types.SimpleNamespace(user="kiemthu@vagabond")
	fr.get_all = lambda dt, **k: [Doi(r) for r in BANG_GIA.get(dt, [])]
	fr.get_list = fr.get_all
	fr.get_doc = lambda *a, **k: Doi()
	fr.get_cached_doc = lambda *a, **k: Doi()
	fr.get_module = lambda ten: __import__(ten, fromlist=["x"])
	fr.qb = types.SimpleNamespace()
	fr.db = types.SimpleNamespace(
		get_value=lambda *a, **k: None,
		exists=lambda *a, **k: None,
		sql=lambda *a, **k: [],
		get_all=fr.get_all,
		set_value=lambda *a, **k: None,
		commit=lambda *a, **k: None,
		savepoint=lambda *a, **k: None,
		rollback=lambda *a, **k: None,
	)
	fr.cache = lambda *a, **k: types.SimpleNamespace(
		get_value=lambda *a, **k: None, set_value=lambda *a, **k: None
	)

	ut = types.ModuleType("frappe.utils")
	ut.add_days = lambda d, n: _getdate(d) + datetime.timedelta(days=n)
	ut.add_months = lambda d, n: _getdate(d)
	ut.cint, ut.flt, ut.getdate = _cint, _flt, _getdate
	ut.nowdate = lambda: str(HOM_NAY)
	ut.today = ut.nowdate
	ut.nowtime = lambda: "09:00:00"
	ut.now_datetime = lambda: datetime.datetime(2026, 8, 15, 9, 0, 0)
	ut.get_datetime = lambda v=None: datetime.datetime(2026, 8, 15, 9, 0, 0)
	ut.add_to_date = lambda d=None, years=0, months=0, weeks=0, days=0, hours=0, \
		minutes=0, seconds=0, **k: (
			(d if isinstance(d, datetime.datetime) else ut.now_datetime())
			+ datetime.timedelta(weeks=weeks, days=days + years * 365 + months * 30,
				hours=hours, minutes=minutes, seconds=seconds)
		)
	ut.escape_html = lambda v: (
		str(v or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
	)
	ut.cstr = lambda v: "" if v is None else str(v)
	ut.strip_html = lambda v: __import__("re").sub(r"<[^>]*>", "", str(v or ""))
	ut.fmt_money = lambda v, **k: str(v)
	ut.date_diff = lambda a, b: (_getdate(a) - _getdate(b)).days
	fr.utils = ut

	xl = types.ModuleType("frappe.utils.xlsxutils")
	xl.make_xlsx = lambda *a, **k: None

	md = types.ModuleType("frappe.model")
	dc = types.ModuleType("frappe.model.document")
	dc.Document = object

	sys.modules["frappe"] = fr
	sys.modules["frappe.utils"] = ut
	sys.modules["frappe.utils.xlsxutils"] = xl
	sys.modules["frappe.model"] = md
	sys.modules["frappe.model.document"] = dc
	# v1096: ca viết trước 27/12/2026 mô tả web nhận trong ba ngày tới. Bản giả coi như chưa mở
	# ngày xa; ca về ngày xa tự truyền cài đặt (thu_dat_xa_web_1096 chốt cả mặc định thật).
	from vagabond import dat_xa_web
	if not hasattr(dat_xa_web, "MAC_DINH_THAT"):
		dat_xa_web.MAC_DINH_THAT = dict(dat_xa_web.MAC_DINH)
		dat_xa_web.MAC_DINH = dict(dat_xa_web.MAC_DINH, den="")
	return fr


# ------------------------------------------------------------ du lieu gia

def don_mua(n, **doi):
	"""Mot don mua hang gia. Truyen them tham so de doi tung o."""
	d = {
		"name": "DMH-2026-%05d" % n,
		"supplier": "NCC%03d" % (n % 7),
		"supplier_name": ["Hùng Phát", "Anh Đào", "Kho Lạnh Sài Gòn"][n % 3],
		"transaction_date": datetime.date(2026, 8, 1),
		"schedule_date": datetime.date(2026, 8, 20),
		"grand_total": 100000.0,
		"total_qty": 10,
		"status": "To Receive and Bill",
		"per_received": 0,
		"per_billed": 0,
		"docstatus": 1,
		"owner": "uyen@vagabond",
		"vgb_huy": 0,
	}
	d.update(doi)
	return d


def hoa_don_mua(n, **doi):
	"""Mot to hoa don mua vao gia."""
	d = {
		"name": "HDM-2026-%05d" % n,
		"posting_date": datetime.date(2026, 8, 1),
		"due_date": datetime.date(2026, 8, 20),
		"supplier": "NCC%03d" % (n % 7),
		"supplier_name": ["Hùng Phát", "Anh Đào", "Kho Lạnh Sài Gòn"][n % 3],
		"bill_no": "SO%04d" % n,
		"grand_total": 100000.0,
		"outstanding_amount": 100000.0,
		"total_qty": 5,
		"docstatus": 1,
		"vgb_huy": 0,
		"amended_from": "",
	}
	d.update(doi)
	return d
