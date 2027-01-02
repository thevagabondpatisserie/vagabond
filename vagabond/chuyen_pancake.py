"""Chép đơn và ảnh còn nằm bên Pancake về ERP, xong thì ngắt hẳn (v1350).

Anh Việt 01/01/2027: "pancake là dẹp rồi nha, huỷ luồng nào liên quan đến pancake đi, phải làm ngay từ lõi của mình, erp".

Việc nền, tự chạy 5 phút một lượt tới khi xong rồi tự thôi:
  1. Đơn: chép đơn giao từ 125 ngày trước trở đi và mọi đơn còn mở trong một năm (kể cả chưa ghi ngày giao) vào sổ đơn ERP, giữ nguyên mã số. Trong lúc
     chép, Pancake vẫn là bản đúng và bản chép chưa ai thấy (cua_don.doc_pancake).
  2. Bàn giao: giữ khoá chung của mọi lượt kéo đơn, đọc nốt những đơn vừa đổi, rồi tắt ô pancake_doc_cu trong CÙNG giao
     dịch. Từ đó mọi câu hỏi về đơn đều trả lời từ ERP.
  3. Trông thêm 14 ngày: ai còn lên đơn hay sửa đơn bên Pancake thì chép về; đơn ERP đã sửa thì chỉ báo Sales, không đè.
  4. Ảnh món còn trỏ sang máy chủ Pancake: tải về ERP, đổi địa chỉ tại chỗ. Món chưa có ảnh riêng thì lấy ảnh, mô tả đang
     treo bên Pancake làm ảnh hồ sơ món.

Ngoài chat (pancake_tin, zalo_gd) thì đây là nơi DUY NHẤT còn gọi máy chủ Pancake. Phần thuần ở chuyen_pancake_thuan.py."""

import datetime
import hashlib
import json
import time

import frappe
from frappe.utils import get_datetime, now_datetime

from vagabond import chuyen_pancake_thuan as T
from vagabond import cua_don
from vagabond import so_don_erp_thuan as S

KHOA = "vgb_chuyen_pancake"
# Lùi lại so với mốc đã đọc: đồng hồ hai bên lệch nhau và đơn ghi dở lúc đang lật trang.
LUI_PHUT = 15
NGAY_TRONG = 14
PHUT_TRONG = 30
HAN_GIAY = 1200
# Ảnh Marketing đưa lên Pancake là ảnh gốc máy ảnh (8192 x 5464): quá trần 15 MB, 8 giây của đường tải thường nên sáng
# 02/01/2027 còn 8 ảnh chưa về. Tăng số lượt là máy làm lại phần ảnh, mô tả đúng một lần với trần mới.
TRAN_ANH = 120 * 1024 * 1024
CHO_ANH = 90
LUOT_ANH = 2
O_ANH = (("Vagabond Banh Web", "anh"), ("Vagabond Mua Vu Dong", "hinh"), ("BTP Banh O Dong", "hinh"), ("Kiem Banh Dong", "hinh"))


# ---------------------------------------------------------------- trạng thái

def _tt():
	try:
		return json.loads(frappe.db.get_global(KHOA) or "{}")
	except ValueError:
		return {}


def _ghi_tt(**k):
	from vagabond import ghi_moc

	tt = dict(_tt(), **k)
	ghi_moc.ghi(KHOA, json.dumps(tt, ensure_ascii=False, sort_keys=True, default=str))
	return tt


def _khoa_mang():
	"""(cài đặt, khoá thật). Đọc thẳng ô mật khẩu: lib.key trả chữ giữ chỗ khi ô trống."""
	from vagabond.lib import cfg

	c = cfg()
	return c, (c.get_password("pancake_api_key", raise_exception=False) or "").strip()


def chay():
	"""Lịch 5 phút. Xong rồi thì chỉ tốn một câu đọc."""
	tt = _tt()
	if not cua_don.bat() or (tt.get("xong") and tt.get("anh_luot") == LUOT_ANH):
		return
	frappe.enqueue("vagabond.chuyen_pancake.mot_luot", queue="long", timeout=HAN_GIAY + 600, job_id="vgb_chuyen_pancake", deduplicate=True)


def mot_luot(han_giay=HAN_GIAY):
	"""Một lượt: đơn trước, ảnh sau. Hỏng chỗ nào thì ghi Error Log, lượt sau làm tiếp từ chỗ đó."""
	c, k = _khoa_mang()
	if not k or not c.pancake_shop_id:
		# Chưa từng nối, hay khoá đã gỡ: không còn gì để chép.
		if cua_don.doc_pancake():
			_ngat()
		_ghi_tt(xong=1, anh_luot=LUOT_ANH)
		frappe.db.commit()
		return
	if _tt().get("anh_luot") != LUOT_ANH:
		_ghi_tt(anh_luot=LUOT_ANH, anh_hong={}, anh_xong=0, mon_xong=0, mon_trang=1, xong=0)
		frappe.db.commit()
	han = time.monotonic() + han_giay
	for ten, ham in (("đơn", _don), ("ảnh trong bảng", _anh_bang), ("ảnh và mô tả món", _anh_mon)):
		try:
			ham(c, k, han)
			frappe.db.commit()
		except Exception as e:
			from vagabond.lib import giau_khoa

			frappe.db.rollback()
			frappe.log_error(title="Chuyển Pancake về ERP: %s" % ten, message=giau_khoa("%s\n%s" % (e, frappe.get_traceback())))
	tt = _tt()
	if tt.get("don_xong") and tt.get("anh_xong") and tt.get("mon_xong"):
		_ghi_tt(xong=1)
		frappe.db.commit()


# ---------------------------------------------------------------- đơn

def _keo(c, k, kieu, tu, den):
	"""Đơn bên Pancake trong khoảng, hỏi thẳng Pancake chứ không qua cua_don: sau bàn giao cửa đó chỉ còn đọc ERP."""
	import requests

	from vagabond.kiem_banh import QuaNhieuDon, _keo_don

	try:
		return _keo_don(c, k, kieu, T.unix(tu), T.unix(den), mang=requests)
	except QuaNhieuDon:
		# Tuần lễ có thể quá 1.000 đơn một khoảng: chẻ đôi rồi đọc, không để việc chép kẹt mãi ở đó.
		if den - tu < datetime.timedelta(hours=1):
			raise
		giua = tu + (den - tu) / 2
		return _keo(c, k, kieu, tu, giua) + _keo(c, k, kieu, giua, den)


def _don(c, k, han):
	tt = _tt()
	if cua_don.doc_pancake():
		if not tt.get("tu"):
			tt = _ghi_tt(tu=str(now_datetime())[:19], o=0)
			frappe.db.commit()
		khuc = T.khuc(get_datetime(tt["tu"]))
		for i in range(int(tt.get("o") or 0), len(khuc)):
			if time.monotonic() > han:
				return
			kieu, dau, cuoi, chi_mo = khuc[i]
			_chep([o for o in _keo(c, k, kieu, dau, cuoi) if not (chi_mo and isinstance(o, dict) and T.da_xong(o))])
			_ghi_tt(o=i + 1)
			frappe.db.commit()
		_ban_giao(c, k, tt["tu"])
		return
	if tt.get("don_xong"):
		return
	_trong(c, k, tt)


def _ban_giao(c, k, tu):
	"""Đọc nốt phần đổi từ lúc bắt đầu chép rồi ngắt, cả hai trong một giao dịch và dưới khoá chung với lịch Vận đơn."""
	from vagabond import van_don

	luc = now_datetime()
	with van_don._khoa_pancake(60):
		try:
			_chep(_keo(c, k, "updated_at", get_datetime(tu) - datetime.timedelta(minutes=LUI_PHUT), luc))
			_ngat()
			_ghi_tt(ngat=str(luc)[:19], doc_toi=str(luc)[:19])
			frappe.db.commit()
		except Exception:
			frappe.db.rollback()
			cua_don.quen()
			raise


def _ngat():
	"""Từ đây mọi câu hỏi về đơn trả lời từ sổ đơn ERP."""
	frappe.db.sql("delete from `tabSingles` where doctype=%s and field='pancake_doc_cu'", (cua_don.CD,))
	frappe.db.sql("insert into `tabSingles` (doctype, field, value) values (%s, 'pancake_doc_cu', '0')", (cua_don.CD,))
	frappe.clear_document_cache(cua_don.CD, cua_don.CD)
	cua_don.quen()


def _trong(c, k, tt):
	"""Sau bàn giao: 30 phút một lần đọc đơn vừa đổi bên Pancake, đủ 14 ngày thì thôi."""
	luc, toi = now_datetime(), get_datetime(tt.get("doc_toi") or tt.get("ngat") or now_datetime())
	if luc - max(toi, get_datetime(tt.get("doc_thu") or toi)) < datetime.timedelta(minutes=PHUT_TRONG):
		return
	het = {"don_xong": 1} if luc >= get_datetime(tt.get("ngat") or luc) + datetime.timedelta(days=NGAY_TRONG) else {}
	try:
		ds = _keo(c, k, "updated_at", toi - datetime.timedelta(minutes=LUI_PHUT), luc)
	except Exception as e:
		# Gói Pancake POS đã ngưng thì lần nào cũng hỏng: nửa giờ thử lại một lần, mỗi ngày ghi sổ lỗi một dòng, hết 14 ngày
		# thì thôi. Mốc doc_toi đứng yên nên Pancake chỉ trục trặc tạm thì lượt sau vẫn đọc đủ.
		from vagabond.lib import giau_khoa

		if str(tt.get("doc_thu") or "")[:10] != str(luc)[:10]:
			frappe.log_error(title="Chuyển Pancake về ERP: chưa đọc được đơn bên Pancake", message=giau_khoa(str(e)))
		_ghi_tt(doc_thu=str(luc)[:19], **het)
		frappe.db.commit()
		return
	# Khách nhắn là Pancake tự mở một đơn nháp rỗng: không có gì để chép, không rung chuông Sales. Ai điền món vào thì lượt sau chép.
	kq = _chep([o for o in ds if not (isinstance(o, dict) and T.rong(o)) or cua_don.la_ma(T.ma(o))])
	_ghi_tt(doc_toi=str(luc)[:19], doc_thu="", **het)
	frappe.db.commit()
	for o, v in kq:
		_bao(o, v)


def _bao(o, v):
	from vagabond import chuong_chat

	m = T.ma(o)
	if v == "bao":
		dau, than = "Đơn %s hai bên lệch nhau" % m, "Có người vừa sửa đơn này bên Pancake, trong khi ERP đã sửa trước. ERP đang giữ bản của mình. Mở đơn trong ERP soát lại món, giờ giao và số tiền."
	elif v == "them" and not T.da_xong(o):
		dau, than = "Đơn %s vừa lên bên Pancake" % m, "Đơn đã được chép về ERP. Từ nay lên đơn bằng nút Tạo đơn trong app, không lên bên Pancake nữa."
	else:
		return
	try:
		chuong_chat.bao_ca(dau, than, "/bep", "pc-" + m)
	except Exception:
		frappe.log_error(title="Chuyển Pancake về ERP: báo Sales", message=frappe.get_traceback())


def _chep(ds):
	"""Ghi một loạt đơn. Trả [(đơn, việc đã làm)]. KHÔNG commit: bên gọi quyết ranh giới giao dịch."""
	don = {}
	for o in ds or []:
		if isinstance(o, dict) and T.ma(o) and not o.get("so_don_erp"):
			cu = don.get(T.ma(o))
			if not cu or str(o.get("updated_at") or "") >= str(cu.get("updated_at") or ""):
				don[T.ma(o)] = o
	ra, ngay = [], set()
	can_tien = [m for m, o in don.items() if not T.giu_nguyen(o)]
	tien = _sao_ke(can_tien)
	for m, o in sorted(don.items()):
		v = _ghi_mot(m, o, tien.get(m) or [])
		if v:
			ra.append((o, v))
			if v != "bao":
				g = cua_don._giao_vn(o)
				if g:
					ngay.add(str(g)[:10])
	frappe.local.vgb_don_cu = None  # đơn vừa chép phải được nhận ra ngay trong lượt này
	if not cua_don.doc_pancake():
		for n in sorted(ngay):
			if n >= str(now_datetime())[:10]:
				cua_don._keo_ngay(n)
	return ra


def _ghi_mot(m, o, gd):
	r = frappe.db.sql("select du_lieu from `tab%s` where name=%%s for update" % cua_don.DT, (m,))
	cu = json.loads(r[0][0] or "{}") if r else None
	v = T.viec(cu, o)
	if v == "bao":
		# Ghi lại phiên bản đã báo để không báo lần hai cho cùng một lượt sửa.
		cu[T.KHOA].update(luc=str(o.get("updated_at") or ""), chu_ky=T.chu_ky(o))
		frappe.db.sql("update `tab%s` set du_lieu=%%s where name=%%s" % cua_don.DT, (json.dumps(cu, ensure_ascii=False), m))
		return v
	if not v:
		return ""
	luu = T.gon(o)
	if T.giu_nguyen(o):
		cot = dict(T.tim_cot(luu), cu_nguyen=1)
	else:
		luu = _doi(m, luu, gd, o.get("updated_at"))
		cot = dict(S.o_tim(luu), cu_nguyen=0)
	d = frappe.get_doc(cua_don.DT, m) if r else frappe.new_doc(cua_don.DT)
	d.update(dict(cot, giao_luc=cua_don._giao_vn(o), ma_cu=T.ma_tim(luu), nguon=str(o.get("order_sources_name") or o.get("account_name") or "Pancake")[:140],
		du_lieu=json.dumps(luu, ensure_ascii=False)))
	d.flags.qua_cua_don = True
	d.flags.ignore_permissions = True
	if r:
		d.save()
	else:
		d.insert(set_name=m)
	# Giờ lên đơn, giờ sửa là của đơn, không phải của lượt chép: bảng Kiểm bánh tách đơn hôm nay theo giờ lên đơn.
	tao = _gio_vn(o.get("inserted_at")) or now_datetime()
	frappe.db.sql("update `tab%s` set creation=%%s, modified=%%s where name=%%s" % cua_don.DT, (tao, _gio_vn(o.get("updated_at")) or tao, m))
	return v


def _gio_vn(v):
	from vagabond.ngay_pancake import unix_tu_iso

	giay = unix_tu_iso(v) if v else None
	return S.tu_unix_vn(giay) if giay else None


def _sao_ke(ma):
	"""{mã đơn: [{name, tien, luc, gio, ngay}]} các dòng sao kê mang đúng một mã đơn."""
	from vagabond.ban_hang import _sepay_theo_don
	from vagabond.chiem_sao_ke import ghi_nhieu_ma
	from vagabond.lib import cfg

	ra = {}
	shop = cfg().pancake_shop_id or "0"
	for i in range(0, len(ma), 100):
		theo = _sepay_theo_don(shop, ma[i:i + 100], nem=True)
		ten = sorted({g for x in theo.values() for g in x.get("gd") or []})
		dong = {r.name: r for r in frappe.get_all("Bank Transaction", filters={"name": ["in", ten or [""]]},
			fields=["name", "deposit", "withdrawal", "creation", "date", "vgb_gio_gd", "description"], limit_page_length=0)}
		for m, x in theo.items():
			ds = [dong[g] for g in x.get("gd") or [] if g in dong and not ghi_nhieu_ma(dong[g].description)]
			ra[str(m)] = [{"name": g.name, "tien": (g.deposit or 0) - (g.withdrawal or 0), "luc": str(g.creation)[:19], "gio": str(g.vgb_gio_gd or "")[:19], "ngay": str(g.date or "")[:10]} for g in ds]
	return ra


def doi_dang(ma, o):
	"""Đơn cũ đang giữ nguyên bản Pancake mà có người sửa: đổi sang dạng của sổ đơn ERP trước khi sửa."""
	return _doi(ma, o, _sao_ke([ma]).get(ma) or [], (o.get(T.KHOA) or {}).get("luc"))


def _doi(ma, o, gd, luc):
	return T.chuan(o, gd, _gio_vn(luc) or now_datetime())


# ---------------------------------------------------------------- ảnh

def _luu_anh(url, ten, gan=None):
	"""Tải một ảnh về thư mục công khai. Trả địa chỉ mới, rỗng khi không lấy được."""
	from vagabond.anh_web import thu_nho_anh
	from vagabond.banh_web import _byte_anh

	co = frappe.db.get_value("File", dict({"file_name": ["like", ten + ".%"], "is_private": 0}, **({"attached_to_name": gan} if gan else {})), "file_url")
	if co:
		return co
	b = _byte_anh(url, tran=TRAN_ANH, cho=CHO_ANH)
	if not b:
		return ""
	try:
		b, duoi = thu_nho_anh(b)
	except Exception:
		return ""  # không phải ảnh
	f = frappe.get_doc(dict({"doctype": "File", "file_name": "%s.%s" % (ten, str(duoi).lstrip(".")), "content": b, "is_private": 0},
		**({"attached_to_doctype": "Item", "attached_to_name": gan} if gan else {})))
	f.flags.ignore_permissions = True
	f.insert(ignore_permissions=True)
	return f.file_url


def _bam(url):
	return hashlib.sha256(str(url).encode("utf-8")).hexdigest()[:16]


def _anh_bang(c, k, han):
	"""Đổi mọi địa chỉ ảnh Pancake đang nằm trong các bảng của app. Ảnh tải ba lượt không được thì thôi, kể ra trong Error Log."""
	tt = _tt()
	if tt.get("anh_xong"):
		return
	hong = dict(tt.get("anh_hong") or {})
	con = 0
	for dt, o in O_ANH:
		for (gt,) in frappe.db.sql("select distinct `{0}` from `tab{1}` where `{0}` like '%%pancake.vn%%' or `{0}` like '%%pages.fm%%'".format(o, dt)):
			theo = {}
			for u in T.anh_trong(gt):
				if hong.get(_bam(u), 0) >= 3:
					continue
				if time.monotonic() > han:
					con += 1
					break
				moi = _luu_anh(u, "pc-" + _bam(u))
				if moi:
					theo[u] = moi
				else:
					hong[_bam(u)] = hong.get(_bam(u), 0) + 1
					con += 1
			moi, n = T.doi_anh(gt, theo)
			if n:
				# So đúng giá trị cũ: ai vừa đổi ảnh thẻ Bánh giữa chừng thì giữ của người đó.
				frappe.db.sql("update `tab{1}` set `{0}`=%s where `{0}`=%s".format(o, dt), (moi, gt))
				frappe.db.commit()
	_ghi_tt(anh_hong=hong, **({} if con else {"anh_xong": 1}))
	if not con and any(v >= 3 for v in hong.values()):
		frappe.log_error(title="Chuyển Pancake về ERP: ảnh không tải được", message="%d ảnh bên Pancake không còn tải được, giữ địa chỉ cũ." % sum(v >= 3 for v in hong.values()))


def _anh_mon(c, k, han):
	"""Ảnh và mô tả đang treo bên Pancake thành ảnh, mô tả của hồ sơ món. Chỉ điền chỗ hồ sơ món chưa có của riêng nó."""
	import requests

	from vagabond.lib import PANCAKE, TIMEOUT

	tt = _tt()
	if tt.get("mon_xong"):
		return
	trang = int(tt.get("mon_trang") or 1)
	the = {m for (x,) in frappe.db.sql("select ma_hang from `tabVagabond Banh Web`") for m in T.tach_ma(x)}
	while time.monotonic() < han:
		r = requests.get("%s/shops/%s/products/variations" % (PANCAKE, c.pancake_shop_id),
			params={"api_key": k, "page_size": 50, "page_number": trang}, timeout=TIMEOUT)
		ds = (r.json() or {}).get("data") if r.status_code == 200 else None
		if not isinstance(ds, list):
			raise ValueError("Pancake chưa trả danh mục (mã %s)" % r.status_code)
		for v in ds:
			if isinstance(v, dict):
				_mot_mon(c, k, v, the)
		trang += 1
		_ghi_tt(mon_trang=trang, **({"mon_xong": 1} if len(ds) < 50 else {}))
		frappe.db.commit()
		if len(ds) < 50:
			return


def _mot_mon(c, k, v, the):
	from vagabond.anh_web import anh_cong_khai, la_anh_pancake_da_chep
	from vagabond.kiem_banh import _sach_html, ho_so_mon

	ma = str(v.get("display_id") or "").strip()
	it = frappe.db.get_value("Item", {"name": ma, "disabled": 0, "is_sales_item": 1}, ["name", "image", "item_name"], as_dict=True) if ma else None
	if not it:
		return
	co = ho_so_mon([it.name])[it.name]
	sp = v.get("product") or {}
	if not co["anhs"]:
		rieng = anh_cong_khai(it.image) and not la_anh_pancake_da_chep(it.image)
		moi = []
		for u in dict.fromkeys(str(x or "").strip() for x in (v.get("images") or []) + (sp.get("images") or [])):
			if u and len(moi) < 5:
				f = _luu_anh(u, "mon-%s-%s" % (it.name.lower(), _bam(u)[:8]), gan=it.name)
				if f:
					moi.append(f)
		# Món nằm trong thẻ Bánh thì ảnh hồ sơ theo ảnh bìa của thẻ (v1092), không đổi ở đây.
		if moi and not rieng and (it.name not in the or not it.image):
			frappe.db.set_value("Item", it.name, "image", moi[0])
	if not co["mo_ta"]:
		chu = next((x for x in (_sach_html(sp.get(o) or v.get(o) or "") for o in ("description", "note_product", "note")) if x), "") or _mo_ta(c, k, sp.get("id") or v.get("product_id"))
		if chu:
			frappe.db.set_value("Item", it.name, "description", chu)


def _mo_ta(c, k, sp_id):
	"""Danh sách chỉ có bản rút gọn, mô tả Sales viết nằm ở trang riêng của sản phẩm."""
	import requests

	from vagabond.kiem_banh import _sach_html
	from vagabond.lib import PANCAKE, TIMEOUT

	if not sp_id:
		return ""
	r = requests.get("%s/shops/%s/products/%s" % (PANCAKE, c.pancake_shop_id, sp_id), params={"api_key": k}, timeout=TIMEOUT)
	d = r.json() if r.status_code == 200 else {}
	d = d.get("data") if isinstance(d.get("data"), dict) else d
	return next((x for x in (_sach_html(d.get(o) or "") for o in ("description", "note_product", "note", "content", "detail", "summary")) if x), "")
