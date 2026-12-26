"""v977 Chứng minh ĐÚNG nhà cung cấp là người xác nhận công nợ, không phải người lạ cầm link hay người của tiệm.

Anh Việt 23/12/2026: "làm sao để biết được là của bên kia đã đối chiếu chứ không phải của một hacker đối
chiếu hay là mình tự đi đối chiếu". Có link thì chỉ xem và báo lệch được. Muốn XÁC NHẬN phải có đủ:

1. Mã 6 số gửi tới email hoặc Zalo ĐÃ DUYỆT của nhà cung cấp. Mã gắn với đúng biên bản, đúng số tiền và đúng
   người nhận; sổ đổi hay đổi người nhận thì mã cũ hết dùng.
2. Người nhận mã do Thu mua đề nghị, người KHÁC có vai kế toán duyệt. Email, số điện thoại của tài khoản
   hay nhân viên tiệm bị từ chối. Không ai một mình vừa đặt người nhận vừa duyệt.
3. Biên bản gửi về email đã duyệt ngay sau khi xác nhận; trang có nút báo không phải họ xác nhận.

Không chặn được: hộp thư của nhà cung cấp bị chiếm, hoặc người của hai bên cùng gian lận.
Mã nằm ở dòng link (Vagabond Cong NCC), chỉ lưu bản băm. Khoá luôn theo thứ tự dòng link rồi tới biên bản.
"""
import datetime
import re
import secrets

MA_SONG_PHUT = 10
MA_SAI_TOI_DA = 5
MA_MOI_30_PHUT = 5
EMAIL, ZALO = "email", "zalo"
MIEN_TIEM = "thevagabondpatisserie.com"
HO_SO_SAN = "2026-12-24"  # hồ sơ khai trước ngày này là dữ liệu đã nạp sẵn, ai sửa cuối cũng tin
CAU_KHONG_PHAI = "Nhà cung cấp báo: không phải quý công ty đã xác nhận lần này."


# ------------------------------------------------------------- thuần

def che_email(e):
	"""ketoan@cty.vn -> ke***@cty.vn, đủ để chủ hộp thư nhận ra mà người lạ không biết trọn địa chỉ."""
	ten, _, mien = str(e or "").partition("@")
	return "%s***@%s" % (ten[:2] if len(ten) > 3 else ten[:1], mien) if ten and mien else ""


def che_sdt(so9):
	return "0%s *** %s" % (so9[:2], so9[-3:]) if len(str(so9 or "")) == 9 else ""


def ket_luan_ma(c, bam, bay_gio):
	"""Đối mã với dòng link ĐÃ KHOÁ: "" là đúng, còn lại là lý do."""
	if not c.get("ma_bam") or not c.get("ma_han") or c["ma_han"] <= bay_gio:
		return "ma_het_han"
	if int(c.get("ma_sai") or 0) >= MA_SAI_TOI_DA:
		return "ma_sai_nhieu"
	return "" if secrets.compare_digest(str(c["ma_bam"]), str(bam)) else "ma_sai"


def dem_luot(c, bay_gio):
	"""(số mã đã gửi, mốc bắt đầu) trong cửa sổ 30 phút hiện tại."""
	tu = c.get("ma_tu")
	if not tu or bay_gio - tu >= datetime.timedelta(minutes=30):
		return 0, bay_gio
	return int(c.get("ma_dem") or 0), tu


def tin_ho_so(nguoi_sua, sua_luc, nguoi):
	"""Email trên hồ sơ dùng ngay được, trừ khi chính người đang gửi vừa sửa hồ sơ: tự khai email rồi tự xác nhận thì phải qua Kế toán."""
	return str(sua_luc or "")[:10] < HO_SO_SAN or (nguoi_sua or "") != nguoi


def chon_ho_so(ds, uu_tien):
	"""ds: [(email, tin được)]. Email được tin, ưu tiên cái đang gửi thư tới, không thì cái đầu trên hồ sơ. "" là không có."""
	tin = [e for e, ok in ds if ok]
	return next((e for e in uu_tien if e in tin), tin[0] if tin else "")


def loi_duyet(c, email, sdt, nguoi):
	"""Câu chặn khi duyệt người nhận mã, "" là duyệt được. Đối với đúng cái người duyệt đang nhìn thấy."""
	if not c.get("cho_nguoi"):
		return "Không còn đề nghị nào chờ duyệt. Tải lại màn."
	if (c.get("cho_email") or "") != (email or "") or (c.get("cho_sdt") or "") != (sdt or ""):
		return "Người nhận mã vừa được sửa. Tải lại màn rồi xem lại."
	if c["cho_nguoi"] == nguoi:
		return "Bạn là người đề nghị nên không tự duyệt được. Nhờ người khác ở bộ phận Kế toán duyệt."
	return ""


# ------------------------------------------------------------- phần chạm Frappe

import frappe  # noqa: E402
from frappe.utils import cint  # noqa: E402

from vagabond import doi_chieu_ncc as dc  # noqa: E402
from vagabond import doi_chieu_ncc_thuan as t  # noqa: E402

COT = "name, ncc, cong_ty, email, lan_link, xm_email, xm_sdt, xm_duyet, xm_duyet_luc, cho_email, cho_sdt, cho_nguoi, cho_luc, ma_bam, ma_han, ma_sai, ma_dem, ma_tu"


def _bay_gio():
	return frappe.utils.now_datetime().replace(microsecond=0)


def khoa_dong(ten):
	r = frappe.db.sql("select %s from `tab%s` where name=%%s for update" % (COT, dc.DT_CONG), (ten,), as_dict=True)
	return r[0] if r else None


def _ghi(ten, **kw):
	frappe.db.set_value(dc.DT_CONG, ten, kw)


def _vet(ten, cau):
	frappe.get_doc(dc.DT_CONG, ten).add_comment("Comment", frappe.utils.escape_html(cau))


def _bam(c, bb, dau, kenh, noi, ma):
	from vagabond.dang_nhap import _bam as b
	return b("xm-ncc:%s:%s:%s:%s:%s:%s" % (c.name, bb, dau, kenh, noi, ma))


def cua_tiem(email, sdt):
	"""Email hay số này là của tài khoản, nhân viên tiệm. Người của mình không nhận hộ mã của nhà cung cấp."""
	from vagabond.dang_nhap_nv import chin_so
	if email:
		mien = email.split("@")[-1]
		if mien == MIEN_TIEM or mien.endswith("." + MIEN_TIEM) or frappe.db.exists("User", {"email": email}) or frappe.db.exists("User", email):
			return True
		for cot in ("personal_email", "company_email", "prefered_email"):
			if frappe.db.exists("Employee", {cot: email}):
				return True
		if frappe.db.exists("Vagabond Ho So Nhan Su", {"email": email}):
			return True
	if sdt:
		so = frappe.get_all("User", filters={"mobile_no": ["is", "set"]}, pluck="mobile_no", limit_page_length=0) + \
			frappe.get_all("Employee", filters={"cell_number": ["is", "set"]}, pluck="cell_number", limit_page_length=0) + \
			frappe.get_all("Vagabond Ho So Nhan Su", filters={"sdt": ["is", "set"]}, pluck="sdt", limit_page_length=0)
		return any(chin_so(s) == sdt for s in so)
	return False


def _dat(c, email, sdt):
	_ghi(c.name, cho_email=email, cho_sdt=sdt, cho_nguoi=frappe.session.user, cho_luc=_bay_gio())
	_vet(c.name, "Đề nghị người nhận mã: %s." % ", ".join(x for x in (email, "0" + sdt if sdt else "") if x))


def email_ho_so(ncc, nguoi=""):
	"""[(email, tin được)] khai trên hồ sơ nhà cung cấp, bỏ địa chỉ hỏng và địa chỉ của tiệm. Một email khai nhiều chỗ thì một chỗ tin được là đủ."""
	from vagabond.thu_ncc import nguon_ho_so_ncc, tach_email
	ra = {}
	for chuoi, sua, luc in nguon_ho_so_ncc(ncc):
		try:
			ds = tach_email(chuoi)
		except ValueError:
			continue
		for e in ds:
			ra[e] = ra.get(e) or tin_ho_so(sua, luc, nguoi)
	return [(e, ok) for e, ok in ra.items() if not cua_tiem(e, "")]


def _trung(email):
	"""Email này nằm trên hồ sơ của hai nhà cung cấp khác mã số thuế: không tự dùng, phải qua Kế toán."""
	from vagabond.cong_ncc import ncc_theo_ho_so
	return bool(email) and ncc_theo_ho_so(email)[1]


def _dung_ho_so(c, email):
	"""Email nằm trên hồ sơ thì dùng ngay, không chờ duyệt. xm_duyet trống là dấu "lấy từ hồ sơ"."""
	kw = {"cho_email": "", "cho_sdt": "", "cho_nguoi": None, "cho_luc": None} if c.cho_email == email and not c.cho_sdt else {}
	_ghi(c.name, xm_email=email, xm_sdt="", xm_duyet=None, xm_duyet_luc=_bay_gio(), ma_bam="", ma_han=None, **kw)
	_vet(c.name, "Người nhận mã lấy từ hồ sơ nhà cung cấp: %s." % email)


def tu_dat(ten, nhan=()):
	"""Lúc gửi đối chiếu: email có trên hồ sơ thì dùng luôn. Không có, hoặc chính người gửi vừa sửa hồ sơ, thì thành đề nghị chờ Kế toán duyệt."""
	c = khoa_dong(ten)
	if not c:
		return
	ds = [(e, ok and not _trung(e)) for e, ok in email_ho_so(c.ncc, frappe.session.user)]
	if c.xm_email and (c.xm_duyet or c.xm_email in [e for e, _ok in ds] and not _trung(c.xm_email)):
		return
	e = chon_ho_so(ds, nhan)
	if e:
		return _dung_ho_so(c, e)
	e = nhan[0] if nhan else ds[0][0] if ds else ""
	if e and not c.cho_nguoi and not cua_tiem(e, ""):
		_dat(c, e, "")


def _mo(cong_ty, ncc):
	_cty, co = dc._cong_ty(cong_ty)
	if not co:
		frappe.throw("Chọn công ty.")
	dc._ncc_duoc_xem(ncc)
	return khoa_dong(dc.cong(ncc, co.name).name)


@frappe.whitelist(methods=["POST"])
def de_nghi(cong_ty=None, ncc=None, email="", sdt=""):
	"""Thu mua đặt hoặc đổi người nhận mã. Người đang dùng giữ nguyên tới khi đề nghị mới được duyệt."""
	from vagabond.dang_nhap_nv import chin_so
	from vagabond.thu_ncc import tach_email
	c = _mo(cong_ty, ncc)
	try:
		ds = tach_email(email or "")
	except ValueError as e:
		frappe.throw(str(e))
	if len(ds) > 1:
		frappe.throw("Chỉ một email nhận mã.")
	e, so = ds[0] if ds else "", chin_so(sdt)
	if str(sdt or "").strip() and not so:
		frappe.throw("Số Zalo chưa đúng. Nhập số di động 10 số.")
	if not e:  # biên bản sau xác nhận chỉ gửi được bằng email, thiếu thì người giữ Zalo không biết ai đã bấm
		frappe.throw("Nhập email của nhà cung cấp. Biên bản sau khi xác nhận gửi về email này; số Zalo là nơi nhận mã thêm.")
	if cua_tiem(e, so):
		frappe.throw("Email hoặc số này là của tài khoản, nhân viên The Vagabond. Nhập của nhà cung cấp.")
	trung = _trung(e)
	if not c.cho_nguoi and (c.xm_email or "", c.xm_sdt or "") == (e, so) and (c.xm_duyet or not trung):
		frappe.throw("Người nhận mã này đã được duyệt rồi.")
	if not so and not trung and (e, True) in email_ho_so(c.ncc, frappe.session.user):
		_dung_ho_so(c, e)
		return {"ok": 1, "xong": 1}
	_dat(c, e, so)
	return {"ok": 1}


def duoc_duyet():
	from vagabond import ho_so_tt as hs
	return bool(hs.VAI_FIN & hs._vai())


@frappe.whitelist(methods=["POST"])
def duyet(cong_ty=None, ncc=None, email="", sdt="", dong_y=1):
	"""Kế toán duyệt hoặc bỏ đề nghị. email, sdt: đúng cái đang hiện trên màn người duyệt."""
	c = _mo(cong_ty, ncc)
	if not duoc_duyet():
		frappe.throw("Chỉ Kế toán duyệt được người nhận mã của nhà cung cấp.")
	loi = loi_duyet(c, email, sdt, frappe.session.user if cint(dong_y) else "")
	if loi:
		frappe.throw(loi)
	trong = {"cho_email": "", "cho_sdt": "", "cho_nguoi": None, "cho_luc": None}
	if not cint(dong_y):
		_ghi(c.name, **trong)
		_vet(c.name, "Không duyệt người nhận mã.")
		return {"ok": 1}
	if cua_tiem(c.cho_email, c.cho_sdt):  # đề nghị trước, hôm nay mới thành số của nhân viên
		frappe.throw("Email hoặc số này là của tài khoản, nhân viên The Vagabond. Bấm Không duyệt.")
	_ghi(c.name, xm_email=c.cho_email or "", xm_sdt=c.cho_sdt or "", xm_duyet=frappe.session.user, xm_duyet_luc=_bay_gio(), ma_bam="", ma_han=None, **trong)
	_vet(c.name, "Duyệt người nhận mã: %s." % ", ".join(x for x in (c.cho_email, "0" + c.cho_sdt if c.cho_sdt else "") if x))
	return {"ok": 1}


def noi_dang_nhap(c, ho_so=None):
	"""(email đăng nhập được Cổng nhà cung cấp, tên các nhà cung cấp khác đang khai trùng email). Trùng khác mã số thuế thì không đăng nhập được."""
	from vagabond.cong_ncc import ncc_theo_ho_so
	vao, trung = [c.xm_email] if c.xm_email and c.xm_duyet else [], set()
	for e in ho_so if ho_so is not None else [e for e, _ok in email_ho_so(c.ncc)]:
		ds, co = ncc_theo_ho_so(e)
		if co:
			trung |= ds - {c.ncc}
		elif e not in vao:
			vao.append(e)
	return vao, sorted(frappe.db.get_value("Supplier", n, "supplier_name") or n for n in trung)


def _hien(c, them=None):
	"""Một dòng cho màn trong app: đang dùng gì, đang chờ duyệt gì, email có nằm trên hồ sơ nhà cung cấp không."""
	ho_so = [e for e, _ok in email_ho_so(c.ncc)]
	vao, trung = noi_dang_nhap(c, ho_so)
	ten = lambda u: frappe.utils.get_fullname(u) if u else ""
	return dict({"ncc": c.ncc, "email": c.xm_email or "", "sdt": c.xm_sdt or "", "nguoi_duyet": ten(c.xm_duyet), "tu_ho_so": int(bool(c.xm_email) and not c.xm_duyet), "cho_email": c.cho_email or "", "cho_sdt": c.cho_sdt or "",
		"cho": int(bool(c.cho_nguoi)), "nguoi_de_nghi": ten(c.cho_nguoi), "cua_toi": int(c.cho_nguoi == frappe.session.user), "khop_ho_so": int(bool(c.cho_email) and c.cho_email in ho_so), "vao": vao, "trung": trung}, **(them or {}))


def cua_mot(ten):
	r = frappe.db.sql("select %s from `tab%s` where name=%%s" % (COT, dc.DT_CONG), (ten or "",), as_dict=True)
	return dict(_hien(r[0]) if r else {"cho": 0, "email": "", "sdt": "", "vao": [], "trung": []}, duoc_duyet=int(duoc_duyet()))


def _dang_cho(co):
	"""Đề nghị chờ duyệt của các nhà cung cấp tài khoản này được xem (get_list giữ User Permission)."""
	r = frappe.db.sql("select %s from `tab%s` where cong_ty=%%s and ifnull(cho_nguoi,'')!='' order by cho_luc" % (COT, dc.DT_CONG), (co.name,), as_dict=True)
	ten = {n.name: n.supplier_name for n in frappe.get_list("Supplier", filters={"name": ["in", [x.ncc for x in r] or [""]]}, fields=["name", "supplier_name"], limit_page_length=0)}
	return [(x, ten[x.ncc]) for x in r if x.ncc in ten]


def so_cho(co):
	return len(_dang_cho(co)) if co and duoc_duyet() else 0


@frappe.whitelist()
def ds_cho(cong_ty=None):
	_cty, co = dc._cong_ty(cong_ty)
	if not co or not duoc_duyet():
		frappe.throw("Chỉ Kế toán duyệt được người nhận mã của nhà cung cấp.")
	return {"dong": [_hien(c, {"ten": ten}) for c, ten in _dang_cho(co)]}


# ------------------------------------------------------------- trang nhà cung cấp

def kenh_cua(c):
	"""Nơi nhận mã đã duyệt, che bớt, cho trang ngoài."""
	r = frappe.db.get_value(dc.DT_CONG, c.name, ["xm_email", "xm_sdt"], as_dict=True)
	return [{"k": k, "noi": noi} for k, noi in ((EMAIL, che_email(_noi(r, EMAIL))), (ZALO, che_sdt(_noi(r, ZALO)))) if noi] if r else []


def _noi(c, kenh):
	"""Zalo chỉ dùng khi đã có email duyệt, vì biên bản sau xác nhận phải tới được tay họ."""
	return "" if not c.xm_email else c.xm_sdt if kenh == ZALO else c.xm_email if kenh == EMAIL else ""


def phat_ma(ten, bb, dau, kenh):
	"""Gửi mã cho đúng biên bản, đúng số. Khoá dòng link rồi mới đếm. Không bao giờ trả mã về trình duyệt."""
	c = khoa_dong(ten)
	noi = _noi(c, kenh)
	if not noi:
		return {"ok": 0, "ly_do": "chua_lien_he"}
	bg = _bay_gio()
	so, tu = dem_luot(c, bg)
	if so >= MA_MOI_30_PHUT:
		return {"ok": 0, "ly_do": "gui_nhieu"}
	ma = "".join(secrets.choice("0123456789") for _ in range(6))
	_ghi(c.name, ma_bam=_bam(c, bb, dau, kenh, noi, ma), ma_han=bg + datetime.timedelta(minutes=MA_SONG_PHUT), ma_sai=0, ma_dem=so + 1, ma_tu=tu)
	if not _gui(c, kenh, noi, ma):
		return {"ok": 0, "ly_do": "khong_gui_duoc"}
	return {"ok": 1, "noi": che_sdt(noi) if kenh == ZALO else che_email(noi)}


def _gui(c, kenh, noi, ma):
	if kenh == ZALO:
		from vagabond import dang_nhap, kenh_khach
		cf = dang_nhap.cfg()
		so84 = "84" + noi
		return kenh_khach.gui_otp(cf, so84, ma, lambda: dang_nhap._gui_zns(cf, so84, ma), kenh_khach.ZALO)[0] != kenh_khach.KHONG
	frappe.enqueue("vagabond.xac_minh_ncc.gui_thu_ma", queue="short", email=noi, ncc=c.ncc, ma=ma, enqueue_after_commit=True)
	return True


def gui_thu_ma(email, ncc, ma):
	thu_ma(email, frappe.db.get_value("Supplier", ncc, "supplier_name"), ma, "Mã để xác nhận công nợ với The Vagabond Pâtisserie:", "Mã xác nhận công nợ")


def thu_ma(email, ten, ma, cau, tieu, vao=False):
	"""Thư mang mã một lần, dùng chung cho đăng nhập (vao) và xác nhận công nợ; mỗi việc một banner."""
	from vagabond import thu_khung as k
	than = k.doan("Kính gửi <b>%s</b>," % k.h(ten or "quý công ty")) + \
		k.doan(k.h(cau)) + k.o_kem('<span style="font-size:28px;font-weight:700;letter-spacing:6px">%s</span>' % k.h(ma)) + \
		k.doan("Mã dùng được trong %d phút, một lần. Chỉ nhập mã trên trang của The Vagabond, không đọc mã cho ai, kể cả nhân viên The Vagabond." % MA_SONG_PHUT) + \
		k.doan("Nếu quý công ty không yêu cầu mã này, xin bỏ qua thư và báo bộ phận Thu mua.")
	frappe.sendmail(recipients=[email], subject="[THE VAGABOND] %s" % tieu, now=True,
		message=k.khung(tieu, than, chan="ncc", nhan="Cổng nhà cung cấp", banner="dang_nhap_cong_ncc") if vao else
			k.khung(tieu, than, chan="ncc", nhan="Đối chiếu công nợ", banner="doi_chieu_cong_no"))


def doi_ma(c, bb, dau, kenh, ma):
	"""c: dòng link đã khoá. "" là đúng và mã đã dùng xong; sai thì đếm, lý do trả về cho trang."""
	noi, so = _noi(c, kenh), re.sub(r"\D", "", str(ma or ""))
	if not noi:
		return "chua_lien_he"
	if len(so) != 6:
		return "ma_sai"
	ly = ket_luan_ma(c, _bam(c, bb, dau, kenh, noi, so), _bay_gio())
	if ly == "ma_sai":
		_ghi(c.name, ma_sai=cint(c.ma_sai) + 1)
	if not ly:
		_ghi(c.name, ma_bam="", ma_han=None)
	return ly


def dau_vet(c, kenh):
	"""Ghi kèm lời xác nhận: mã tới đâu, bấm từ đâu."""
	req = getattr(frappe.local, "request", None)
	noi = _noi(c, kenh)
	return {"xn_kenh": "Zalo" if kenh == ZALO else "Email", "xn_noi": "0" + noi if kenh == ZALO else noi, "xn_ip": str(getattr(frappe.local, "request_ip", "") or "")[:60],
		"xn_may": str(req.headers.get("User-Agent") or "")[:140] if req else ""}


def ban_xac_nhan(doc, c):
	"""Đóng băng cả lá thư ngay lúc xác nhận: người nhận, số, người bấm, giờ, link. Hàng đợi chạy sau không đọc lại
	biên bản hay dòng link, vì trong lúc chờ có thể đã gửi lại, xác nhận lần hai, đổi nơi nhận hoặc đổi link."""
	cot = ("name", "ncc", "cong_ty", "ky", "tu_ngay", "den_ngay", "trang_thai", "tra_loi_luc", "ten_nguoi", "chuc_vu", "ban_chup", "xn_noi")
	return {"email": c.xm_email, "link": dc.link(c, doc.name), "ban": {k: str(doc.get(k) or "") for k in cot}}


def gui_bien_nhan(email, link, ban):
	"""Biên bản của đúng lần xác nhận về đúng email đã duyệt lúc đó, để chủ hộp thư biết ngay nếu người khác bấm."""
	from vagabond import thu_khung as k
	doc = frappe._dict(ban)
	ten, noi = dc.bien_ban_pdf(doc)
	than = k.doan("Kính gửi quý công ty,") + k.doan("The Vagabond Pâtisserie đã nhận xác nhận công nợ đến hết %s. Người xác nhận: <b>%s</b>, lúc %s %s. Biên bản đính kèm thư này." % (
		t.ngay_vn(doc.den_ngay), k.h(doc.ten_nguoi or ""), str(doc.tra_loi_luc)[11:16], t.ngay_vn(doc.tra_loi_luc)))
	than += k.doan("Nếu <b>không phải</b> quý công ty xác nhận, xin mở trang dưới đây và bấm Không phải chúng tôi xác nhận.") + k.nut(link, "Mở biên bản")
	frappe.sendmail(recipients=[email], subject="[THE VAGABOND] Đã nhận xác nhận công nợ", now=True, attachments=[{"fname": ten, "fcontent": noi}],
		message=k.khung("Đã nhận xác nhận công nợ", than, chan="ncc", nhan="Đối chiếu công nợ", banner="doi_chieu_cong_no"), reference_doctype=dc.DT, reference_name=doc.name)
	return 1
