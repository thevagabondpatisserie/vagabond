"""v977 Đối chiếu công nợ với nhà cung cấp, phần Thu mua: thẻ Đối chiếu ở màn Công nợ phải trả.

Anh Việt 22/12/2026: cuối năm Thu mua gửi tay từng thư đề nghị đối chiếu công nợ. Nay máy lập biên bản
từ sổ cái phải trả, Thu mua xem số rồi bấm gửi, nhà cung cấp mở trang supplier. để xác nhận hoặc báo
lệch, Thu mua theo dõi ai chưa trả lời.

- KHÔNG ghi sổ: không tạo, không sửa bút toán, hoá đơn, phiếu chi nào. Lệch thì Thu mua, Kế toán xử ở
  chứng từ như trước nay, số trên trang tự đổi theo sổ.
- Không có lịch tự gửi ra ngoài: mọi thư đều do Thu mua bấm.
- Số đọc thẳng sổ mỗi lần mở (doi_chieu_ncc_thuan.tinh). Chỉ lưu bản chụp lúc nhà cung cấp xác nhận.
"""
import hashlib
import json

import frappe
from frappe.utils import cint, getdate, now_datetime, nowdate

from vagabond import doi_chieu_ncc_thuan as t

from vagabond.bo_loc_luu import tri_sach

DT = "Vagabond Doi Chieu NCC"
DT_CONG = "Vagabond Cong NCC"
MOI_TRANG = 30
MOI_LUOT_GUI = 20
KHOA_MO = "vgb_mien_ncc_da_mo"
DAU_TRANG = 'name="vgb-trang" content="cong-ncc"'  # có trong templates/cong_ncc.html


# ------------------------------------------------------------- số liệu từ sổ

def _dau_erp():
	from vagabond.cong_no_ncc import DAU_TRUOC_ERP
	return DAU_TRUOC_ERP


def doc_so(cong_ty, tu, den, ncc=None):
	"""{nhà cung cấp: biên bản} đọc từ sổ cái. NGUỒN DUY NHẤT của mọi con số trên màn và trang ngoài."""
	loc = {"cty": cong_ty, "tu": str(tu), "den": str(den), "ncc": ncc}
	mot = " and g.party=%(ncc)s" if ncc else ""
	dau = frappe.db.sql("""select g.party, ifnull(nullif(g.account_currency,''),'VND'), sum(g.credit_in_account_currency-g.debit_in_account_currency)
		from `tabGL Entry` g where g.company=%(cty)s and g.party_type='Supplier' and g.is_cancelled=0""" + mot + """
		and (g.posting_date<%(tu)s or (g.is_opening='Yes' and g.posting_date<=%(den)s)) group by 1, 2""", loc)
	dong = frappe.db.sql("""select g.party, ifnull(nullif(g.account_currency,''),'VND') tien_te, g.voucher_type loai_ct, g.voucher_no ma,
			min(g.posting_date) ngay, sum(g.debit_in_account_currency) no, sum(g.credit_in_account_currency) co,
			max(pi.is_return) tra_hang, max(pi.bill_no) so_hd, max(pi.bill_date) ngay_hd, max(je.user_remark) ghi_chu, max(je.cheque_date) ngay_tra
		from `tabGL Entry` g
		left join `tabPurchase Invoice` pi on g.voucher_type='Purchase Invoice' and pi.name=g.voucher_no
		left join `tabJournal Entry` je on g.voucher_type='Journal Entry' and je.name=g.voucher_no
		where g.company=%(cty)s and g.party_type='Supplier' and g.is_cancelled=0""" + mot + """
		and g.posting_date between %(tu)s and %(den)s and ifnull(g.is_opening,'No')!='Yes'
		group by g.party, tien_te, g.voucher_type, g.voucher_no""", loc, as_dict=True)
	gom = {}
	for p, tt, v in dau:
		gom.setdefault(p, ({}, []))[0][tt] = v
	for r in dong:
		gom.setdefault(r.party, ({}, []))[1].append(r)
	return {p: k for p, k in ((p, t.tinh(a, b, _dau_erp())) for p, (a, b) in gom.items()) if k}


def so_mot(bb):
	"""Biên bản lúc này của một bản ghi đối chiếu."""
	return doc_so(bb.cong_ty, bb.tu_ngay, bb.den_ngay, bb.ncc).get(bb.ncc) or []


# ------------------------------------------------------------- bản ghi

def luu(doc, them=False):
	doc.flags.vgb_doi_chieu = True
	return doc.insert(ignore_permissions=True) if them else doc.save(ignore_permissions=True)


def cong(ncc, cong_ty):
	"""Link của một nhà cung cấp với MỘT công ty, chưa có thì tạo. Tách theo công ty vì người gửi chỉ được cấp link
	mở đúng công ty mình được xem. Giữ khoá dòng tới hết giao dịch, để hai người bấm gửi cùng lúc không tạo hai bản ghi."""
	khoa = hashlib.sha256(("%s\n%s" % (ncc, cong_ty)).encode()).hexdigest()[:40]
	sql = "select name, ncc, cong_ty, email, lan_link from `tab%s` where khoa=%%s for update" % DT_CONG
	r = frappe.db.sql(sql, (khoa,), as_dict=True)
	if not r:
		frappe.db.savepoint("vgb_cong_ncc")
		try:
			luu(frappe.get_doc({"doctype": DT_CONG, "khoa": khoa, "ncc": ncc, "cong_ty": cong_ty, "lan_link": 0}), True)
		except (frappe.DuplicateEntryError, frappe.UniqueValidationError):
			frappe.db.rollback(save_point="vgb_cong_ncc")
		r = frappe.db.sql(sql, (khoa,), as_dict=True)
	return r[0]


def link(c, bb=""):
	"""Link KHÔNG mang quyền: người mở phải đăng nhập bằng email và mã. Phần sau dấu # chỉ nhắc trang mở đúng công ty, đúng kỳ."""
	from vagabond.ten_mien import MIEN_NCC
	return "https://%s/#%s%s" % (MIEN_NCC, c.name, "." + bb if bb else "")


def _ky(ky):
	hn = getdate(nowdate())
	k = ky or t.cac_ky(hn)[1]
	x = t.doc_ky(k, hn)
	if not x:
		frappe.throw("Chọn lại kỳ đối chiếu.")
	return k, x


def _ban_ghi(cong_ty, ky, ncc):
	r = frappe.db.sql("select name from `tab%s` where cong_ty=%%s and ncc=%%s and ky=%%s for update" % DT, (cong_ty, ncc, ky))
	return frappe.get_doc(DT, r[0][0], for_update=True) if r else None


def trang_da_mo():
	"""Tên miền supplier đã chạy chưa. Chưa chạy mà gửi thì nhà cung cấp nhận link chết."""
	if frappe.cache().get_value(KHOA_MO):
		return True
	import requests

	from vagabond.ten_mien import MIEN_NCC
	try:
		r = requests.get("https://%s/" % MIEN_NCC, timeout=6, allow_redirects=False)
		ok = r.status_code == 200 and DAU_TRANG in r.text
	except Exception:
		ok = False
	if ok:
		frappe.cache().set_value(KHOA_MO, 1, expires_in_sec=86400)
	return ok


def _chac_trang_mo():
	from vagabond.ten_mien import MIEN_NCC
	if not trang_da_mo():
		frappe.throw("Trang %s chưa chạy nên chưa gửi được. Báo quản trị hệ thống nối tên miền này rồi gửi lại." % MIEN_NCC)


# ------------------------------------------------------------- màn Thu mua

def _cong_ty(cong_ty):
	from vagabond.cong_no_ncc import chon_cong_ty
	cty, co = chon_cong_ty(cong_ty)
	return cty, co


def _ncc_duoc_xem(ncc):
	"""Hồ sơ nhà cung cấp, chỉ khi tài khoản được xem (get_list giữ User Permission). MỌI đường xem, gửi, cấp
	link, tải của MỘT nhà cung cấp đều qua đây: quyền trên công ty không đủ."""
	n = frappe.get_list("Supplier", filters={"name": ncc or ""}, fields=["name", "supplier_name", "supplier_group", "tax_id", "custom_ma_ncc"])
	if not n:
		frappe.throw("Không thấy nhà cung cấp này, hoặc tài khoản không được xem nhà cung cấp này.")
	return n[0]


def _doc_tep(bb):
	try:
		ds = json.loads(bb.get("tep") or "[]")
	except ValueError:
		ds = []
	return ds if isinstance(ds, list) else []


def _tong_luu(bb):
	try:
		return t.tong(json.loads(bb.get("ban_chup") or "[]"))
	except (ValueError, KeyError, TypeError):
		return None


def _dong(ncc, khoi, bb, hn):
	tong = t.tong(khoi)
	bb = bb or {}
	tt = bb.get("trang_thai") or t.LAP
	c = t.chip(tt, _tong_luu(bb) if tt == t.XONG else None, tong)
	return {"ncc": ncc.name, "ma": ncc.get("custom_ma_ncc") or ncc.name, "ten": ncc.supplier_name or ncc.name, "nhom": ncc.supplier_group or "Chưa phân nhóm",
		"mst": ncc.tax_id or "", "chip": c, "tong": tong, "bb": bb.get("name") or "", "gui_luc": str(bb.get("gui_luc") or "")[:16],
		"han": str(bb.get("han") or "")[:10], "qua_han": int(c == "cho" and bool(bb.get("han")) and getdate(bb.get("han")) < hn),
		"xem_luc": str(bb.get("xem_luc") or "")[:16], "tra_loi_luc": str(bb.get("tra_loi_luc") or "")[:16], "so_ncc": bb.get("so_ncc") or "",
		"so_tep": len(_doc_tep(bb)), "so_lan_gui": cint(bb.get("so_lan_gui"))}


def _tat_ca(co, ky, x, chi_doc=False):
	"""Mọi nhà cung cấp có số trong kỳ hoặc đã từng gửi đối chiếu kỳ này."""
	hn = getdate(nowdate())
	so = doc_so(co.name, x[0], x[1])
	bb = {r.ncc: r for r in frappe.get_all(DT, filters={"cong_ty": co.name, "ky": ky}, fields=["*"], limit_page_length=0)}
	ncc = (frappe.get_all if chi_doc else frappe.get_list)("Supplier", filters={"name": ["in", list(set(so) | set(bb)) or [""]]},
		fields=["name", "supplier_name", "supplier_group", "tax_id", "custom_ma_ncc"], limit_page_length=0)
	return [_dong(n, so.get(n.name) or [], bb.get(n.name), hn) for n in ncc]


@frappe.whitelist()
def danh_sach(cong_ty=None, ky=None, trang_thai="", nhom="", tu_khoa="", trang=0):
	"""Danh sách nhà cung cấp của kỳ, trạng thái đối chiếu và số còn nợ cuối kỳ."""
	from vagabond.quyen_vao import kiem_doc_o
	from vagabond.cong_no_ncc import _chi_doc_cnpt
	chi_doc = kiem_doc_o("CNPT", lambda: True) is None and _chi_doc_cnpt()
	cty, co = _cong_ty_doc(cong_ty, chi_doc)
	if trang_thai and tri_sach(trang_thai, dict(t.CHIP)) != trang_thai:
		frappe.throw("Chọn lại trạng thái đối chiếu.")
	k, x = _ky(ky)
	ds = _tat_ca(co, k, x, chi_doc=True) if chi_doc else _tat_ca(co, k, x) if co else []
	ra, dem = t.loc(ds, trang_thai, nhom, tu_khoa)
	tong = {}
	for r in ra:
		for tt, v in r["tong"].items():
			tong[tt] = round(tong.get(tt, 0) + v["cuoi"], 2)
	dau = max(0, cint(trang)) * MOI_TRANG
	hn = getdate(nowdate())
	return {"dong": ra[dau:dau + MOI_TRANG], "so": len(ra), "con_nua": dau + MOI_TRANG < len(ra), "dem": dem, "tong": tong,
		"cong_ty": co.name if co else "", "cac_cong_ty": [c.name for c in cty], "cac_nhom": sorted({r["nhom"] for r in ds}),
		"ky": k, "ten_ky": x[2], "den": str(x[1]), "het_ky": int(t.het_ky(x[1], hn)), "cac_ky": t.cac_ky(hn)[0], "cho_duyet": 0 if chi_doc else _so_cho_duyet(co)}


def _so_cho_duyet(co):
	from vagabond import xac_minh_ncc
	return xac_minh_ncc.so_cho(co)


def _email_mac_dinh(ncc, da_luu=""):
	"""Email điền sẵn: lần gửi trước, không thì email trên hồ sơ. Hồ sơ ghi sai thì để trống cho người gửi gõ."""
	from vagabond.thu_ncc import dia_chi_ncc, tach_email
	try:
		return ", ".join(tach_email(da_luu) if da_luu else dia_chi_ncc(ncc))
	except ValueError:
		return ""


@frappe.whitelist()
def chi_tiet(cong_ty=None, ky=None, ncc=None, ma=None):
	"""Một nhà cung cấp: từng chứng từ trong kỳ, đã gửi gì, họ trả lời gì. ma: mở thẳng từ tin Zalo."""
	from vagabond.quyen_vao import kiem_doc_o
	from vagabond.cong_no_ncc import _chi_doc_cnpt
	chi_doc = kiem_doc_o("CNPT", lambda: True) is None and _chi_doc_cnpt()
	if ma:
		r = frappe.db.get_value(DT, ma, ["cong_ty", "ky", "ncc"], as_dict=True)
		if not r:
			frappe.throw("Không thấy lần đối chiếu này. Mở Công nợ phải trả, thẻ Đối chiếu công nợ để tìm.")
		cong_ty, ky, ncc = r.cong_ty, r.ky, r.ncc
	_cty, co = _cong_ty_doc(cong_ty, chi_doc)
	k, x = _ky(ky)
	if not co:
		frappe.throw("Tài khoản không được xem công ty này.")
	n = None if chi_doc else _ncc_doc(ncc, False)
	bb = frappe.db.get_value(DT, {"cong_ty": co.name, "ky": k, "ncc": ncc}, "*", as_dict=True)
	khoi = doc_so(co.name, x[0], x[1], ncc).get(ncc) or []
	if chi_doc:
		if not (bb or khoi):
			frappe.throw("Nhà cung cấp không thuộc đối chiếu của kỳ đang xem.", frappe.PermissionError)
		n = _ncc_doc(ncc, True)
	c = frappe.db.get_value(DT_CONG, {"ncc": ncc, "cong_ty": co.name}, ["name", "email", "lan_cuoi"], as_dict=True) or {}
	hn = getdate(nowdate())
	ra = _dong(n, khoi, bb, hn)
	ra.update({"cong_ty": co.name, "ky": k, "ten_ky": x[2], "tu": str(x[0]), "den": str(x[1]), "het_ky": int(t.het_ky(x[1], hn)), "khoi": khoi,
		"email": _email_mac_dinh(ncc, c.get("email")), "han_moi": str(t.han_tra_loi(x[1], hn)), "co_link": int(bool(c))})
	from vagabond import xac_minh_ncc
	ra["xm"] = {} if chi_doc else xac_minh_ncc.cua_mot(c.get("name"))
	if bb:
		ra.update({"nguoi_gui": frappe.utils.get_fullname(bb.nguoi_gui) if bb.nguoi_gui else "", "phan_hoi": bb.phan_hoi or "", "ten_nguoi": bb.ten_nguoi or "",
			"chuc_vu": bb.chuc_vu or "", "ghi_chu": bb.ghi_chu or "", "tong_luu": _tong_luu(bb) if bb.trang_thai == t.XONG else None,
			"tep": [{"ma": f["ma"], "ten": f["ten"], "luc": f["luc"]} for f in _doc_tep(bb)],
			"xn": {"kenh": bb.xn_kenh or "", "noi": bb.xn_noi or "", "ip": bb.xn_ip or "", "may": bb.xn_may or ""}})
	if chi_doc:
		ra["co_link"] = 0
		ra["xn"] = {}
	return ra


def _thu(bb, ten, khoi, duong):
	"""(tiêu đề, thân thư) gửi nhà cung cấp."""
	from vagabond import thu_khung as k
	x = t.doc_ky(bb.ky, bb.den_ngay)
	den = t.ngay_vn(bb.den_ngay)
	het = t.het_ky(bb.den_ngay, nowdate())
	tieu = "[THE VAGABOND] Đề nghị đối chiếu và xác nhận công nợ %s" % (x[2][0].lower() + x[2][1:])
	than = k.doan("Kính gửi <b>%s</b>," % k.h(ten))
	than += k.doan("The Vagabond Pâtisserie gửi quý công ty biên bản đối chiếu công nợ từ %s đến hết %s." % (t.ngay_vn(bb.tu_ngay), den))
	if bb.phan_hoi:
		than += k.o_kem("<b>Bộ phận Thu mua trả lời:</b><br>" + k.h(bb.phan_hoi).replace("\n", "<br>"))
	for o in khoi:
		than += k.cap([(chu, k.h(t.tien(o[c], o["tien_te"]))) for c, chu in (("dau", "Số dư đầu kỳ"), ("phat_sinh", "Phát sinh trong kỳ"),
			("thanh_toan", "Đã thanh toán"), ("dieu_chinh", "Điều chỉnh, cấn trừ"), ("cuoi", "Còn lại đến %s" % den)) if c != "dieu_chinh" or o[c]])
	if not khoi:
		than += k.cap([("Còn lại đến %s" % den, k.h(t.tien(0)))])
	if not het:
		than += k.doan("Kỳ chưa kết thúc nên đây là số tạm tính đến hôm nay. Nút xác nhận mở sau ngày %s, số trên trang tự cập nhật." % den)
	than += k.doan("Quý công ty mở trang dưới đây để xem từng hoá đơn, từng lần thanh toán rồi bấm xác nhận. Trang không cần mật khẩu: nhập email này, nhận mã 6 số rồi nhập mã để vào.")
	nut = k.nut(duong, "Xem và xác nhận công nợ")
	than += nut + k.doan("Số liệu có chênh lệch, quý công ty bấm Báo chênh lệch trên trang và gửi kèm bảng kê chi tiết.")
	than += k.doan("Xin phản hồi trước ngày <b>%s</b>. Mã đăng nhập dành riêng cho quý công ty, xin không đọc cho ai." % t.ngay_vn(bb.han))
	than += k.doan("Trân trọng,<br><b>BỘ PHẬN THU MUA</b><br>THE VAGABOND PÂTISSERIE")
	return tieu, k.khung(tieu, than, chan="ncc", nhan="Đối chiếu công nợ", banner="doi_chieu_cong_no")


def _gui_thu(bb, c, ten, khoi, nhan):
	from vagabond.thu_ncc import tach_email
	tieu, thu = _thu(bb, ten, khoi, link(c, bb.name))
	try:
		tra_ve = tach_email(frappe.session.user)[0]
	except (ValueError, IndexError):
		tra_ve = None
	frappe.sendmail(recipients=nhan, subject=tieu, message=thu, reply_to=tra_ve, reference_doctype=DT, reference_name=bb.name)


def _gui(co, k, x, ncc, email=None, phan_hoi="", lan=None, bang_link=False, moi=False):
	"""Gửi một nhà cung cấp. lan: số lần gửi màn đang thấy, khác là người khác vừa gửi. moi: gửi lại bằng
	link (số mới, câu trả lời), không có thì chép link chỉ lấy lại link cũ, không đổi trạng thái."""
	from vagabond.thu_ncc import tach_email
	n = _ncc_duoc_xem(ncc)
	nhan = []
	if not bang_link:
		try:
			nhan = tach_email(email or "")
		except ValueError as e:
			frappe.throw(str(e))
		if not nhan:
			frappe.throw("Nhập email của nhà cung cấp, hoặc bấm Chép link để gửi qua Zalo.")
	c = cong(ncc, co.name)
	bb = _ban_ghi(co.name, k, ncc)
	khoi = doc_so(co.name, x[0], x[1], ncc).get(ncc) or []
	if bang_link and bb and bb.trang_thai != t.LAP and not moi:
		return {"ok": 1, "link": link(c, bb.name)}  # đã gửi rồi: chỉ chép lại link, không đổi trạng thái
	if bb and lan is not None and cint(lan) != cint(bb.so_lan_gui):
		return {"ok": 1, "da_gui_roi": 1}
	if not khoi and not bb:  # đã có biên bản mà chứng từ huỷ hết: vẫn gửi lại được để xác nhận còn 0
		frappe.throw("%s không có công nợ hay phát sinh trong %s." % (n.supplier_name, x[2].lower()))
	tong = t.tong(khoi)
	phan_hoi = str(phan_hoi or "").strip()[:1000]
	if bb and bb.trang_thai == t.XONG and _tong_luu(bb) == tong:
		frappe.throw("%s đã xác nhận đúng số này rồi." % n.supplier_name)
	if bb and bb.trang_thai == t.LECH and not phan_hoi:
		frappe.throw("Nhà cung cấp đang báo lệch. Ghi câu trả lời cho họ rồi gửi.")
	if not bb:
		bb = frappe.get_doc({"doctype": DT, "khoa": "%s-%s-%s" % (c.name, hashlib.sha256(co.name.encode()).hexdigest()[:10], k), "ncc": ncc,
			"cong_ty": co.name, "ky": k, "tu_ngay": x[0], "den_ngay": x[1], "so_lan_gui": 0})
	cu = bb.trang_thai
	bb.update({"trang_thai": t.GUI, "nguoi_gui": frappe.session.user, "gui_luc": now_datetime(), "han": t.han_tra_loi(x[1], nowdate()),
		"so_lan_gui": cint(bb.so_lan_gui) + 1, "phan_hoi": phan_hoi, "tong_gui": json.dumps(tong), "email": ", ".join(nhan) or bb.get("email") or ""})
	luu(bb, them=bb.is_new())
	if cu == t.XONG:
		vet = "Gửi lại vì sổ đã đổi sau khi nhà cung cấp xác nhận."
	else:
		vet = "Chép link gửi nhà cung cấp." if bang_link else "Gửi email tới %s." % ", ".join(nhan)
	bb.add_comment("Comment", vet + (" Trả lời: " + frappe.utils.escape_html(phan_hoi) if phan_hoi else ""))
	if nhan:
		cd = frappe.get_doc(DT_CONG, c.name, for_update=True)
		cd.email = ", ".join(nhan)
		luu(cd)
	from vagabond import xac_minh_ncc
	xac_minh_ncc.tu_dat(c.name, nhan)
	if nhan:
		_gui_thu(bb, c, n.supplier_name, khoi, nhan)
	return {"ok": 1, "link": link(c, bb.name)}


@frappe.whitelist(methods=["POST"])
def gui(cong_ty=None, ky=None, ncc=None, email=None, phan_hoi="", lan=None):
	"""Gửi hoặc gửi lại thư đối chiếu cho một nhà cung cấp."""
	_cty, co = _cong_ty(cong_ty)
	if not co:
		frappe.throw("Chọn công ty.")
	k, x = _ky(ky)
	_chac_trang_mo()
	return _gui(co, k, x, ncc, email, phan_hoi, lan)


@frappe.whitelist(methods=["POST"])
def chep_link(cong_ty=None, ky=None, ncc=None, moi=0, phan_hoi="", lan=None):
	"""Link riêng để dán vào Zalo. Chưa gửi lần nào thì chép link được tính là đã gửi. moi=1: gửi lại số mới
	hoặc câu trả lời qua Zalo, nhà cung cấp phải xác nhận lại."""
	_cty, co = _cong_ty(cong_ty)
	if not co:
		frappe.throw("Chọn công ty.")
	k, x = _ky(ky)
	_chac_trang_mo()
	return _gui(co, k, x, ncc, phan_hoi=phan_hoi, lan=lan, bang_link=True, moi=bool(cint(moi)))


@frappe.whitelist(methods=["POST"])
def gui_loat(cong_ty=None, ky=None, nhom="", tu_khoa="", sau=""):
	"""Gửi các nhà cung cấp CHƯA GỬI đang lọc, mỗi lượt MOI_LUOT_GUI. sau: mã cuối của lượt trước, để
	nhà cung cấp thiếu email không bị thử lại mãi. Hỏng một nhà không dừng các nhà khác."""
	_cty, co = _cong_ty(cong_ty)
	if not co:
		frappe.throw("Chọn công ty.")
	k, x = _ky(ky)
	_chac_trang_mo()
	ra, _dem = t.loc(_tat_ca(co, k, x), "chua_gui", nhom, tu_khoa)
	cho = sorted((r for r in ra if r["ncc"] > str(sau or "")), key=lambda r: r["ncc"])
	kq = {"ok": 1, "da_gui": 0, "thieu": [], "loi": [], "con": max(0, len(cho) - MOI_LUOT_GUI), "sau": sau or ""}
	for r in cho[:MOI_LUOT_GUI]:
		kq["sau"] = r["ncc"]
		em = _email_mac_dinh(r["ncc"], frappe.db.get_value(DT_CONG, {"ncc": r["ncc"], "cong_ty": co.name}, "email"))
		if not em:
			kq["thieu"].append(r["ten"])
			continue
		frappe.db.savepoint("vgb_gui_doi_chieu")
		try:
			_gui(co, k, x, r["ncc"], em, lan=r["so_lan_gui"])
			kq["da_gui"] += 1
		except frappe.QueryDeadlockError:
			raise
		except Exception:
			frappe.db.rollback(save_point="vgb_gui_doi_chieu")
			frappe.log_error(title="Đối chiếu công nợ: chưa gửi được", message="%s\n%s" % (r["ncc"], frappe.get_traceback()))
			kq["loi"].append(r["ten"])
	return kq


@frappe.whitelist(methods=["POST"])
def doi_link(cong_ty=None, ncc=None):
	"""Đăng xuất nhà cung cấp khỏi mọi máy: mọi phiên đang mở hết hiệu lực ngay, muốn vào phải nhận mã mới."""
	_cty, co = _cong_ty(cong_ty)
	if not co:
		frappe.throw("Chọn công ty.")
	_ncc_duoc_xem(ncc)
	if not frappe.db.exists(DT_CONG, {"ncc": ncc, "cong_ty": co.name}):
		frappe.throw("Nhà cung cấp này chưa từng vào Cổng nhà cung cấp.")
	c = cong(ncc, co.name)
	cd = frappe.get_doc(DT_CONG, c.name, for_update=True)
	cd.lan_link = cint(cd.lan_link) + 1
	luu(cd)
	cd.add_comment("Comment", "Đăng xuất nhà cung cấp khỏi mọi máy.")
	return {"ok": 1}


@frappe.whitelist()
def tai_tep(ma=None, tep=None):
	"""Tệp nhà cung cấp gửi. Kiểm quyền theo màn, vì Thu mua không có quyền trên doctype này."""
	from vagabond.quyen_vao import kiem_doc_o
	from vagabond.cong_no_ncc import _chi_doc_cnpt
	chi_doc = kiem_doc_o("CNPT", lambda: True) is None and _chi_doc_cnpt()
	bb = frappe.db.get_value(DT, ma or "", ["cong_ty", "ncc", "tep"], as_dict=True)
	if bb:
		_cty, co = _cong_ty_doc(bb.cong_ty, chi_doc)
		_ncc_doc(bb.ncc, chi_doc)
	f = next((f for f in _doc_tep(bb) if f["ma"] == tep), None) if bb and co else None
	if not f:
		frappe.throw("Không thấy tệp này.")
	file = frappe.get_doc("File", f["ma"])
	if chi_doc and (file.attached_to_doctype != DT or file.attached_to_name != ma):
		frappe.throw("Tệp không thuộc biên bản đang xem.", frappe.PermissionError)
	_tra_tep(f["ten"], file.get_content())


@frappe.whitelist()
def tai_bien_ban(cong_ty=None, ky=None, ncc=None):
	"""Biên bản PDF của kỳ, để in hay gửi tay."""
	from vagabond.quyen_vao import kiem_doc_o
	from vagabond.cong_no_ncc import _chi_doc_cnpt
	chi_doc = kiem_doc_o("CNPT", lambda: True) is None and _chi_doc_cnpt()
	_cty, co = _cong_ty_doc(cong_ty, chi_doc)
	if not co:
		frappe.throw("Chọn công ty.")
	k, x = _ky(ky)
	if chi_doc and not frappe.db.exists(DT, {"cong_ty": co.name, "ky": k, "ncc": ncc}) and not doc_so(co.name, x[0], x[1], ncc).get(ncc):
		frappe.throw("Nhà cung cấp không thuộc đối chiếu của kỳ đang xem.", frappe.PermissionError)
	_ncc_doc(ncc, chi_doc)
	bb = frappe.db.get_value(DT, {"cong_ty": co.name, "ky": k, "ncc": ncc}, "*", as_dict=True) or frappe._dict(
		cong_ty=co.name, ky=k, ncc=ncc, tu_ngay=x[0], den_ngay=x[1])
	_tra_tep(*bien_ban_pdf(bb))


def _tra_tep(ten, noi_dung):
	frappe.local.response.filename = ten
	frappe.local.response.filecontent = noi_dung
	frappe.local.response.type = "download"


# ------------------------------------------------------------- biên bản PDF

def bien_ban_pdf(bb):
	"""(tên tệp, nội dung). Đã xác nhận thì in đúng bản lúc xác nhận, chưa thì số lúc này."""
	from frappe.utils.pdf import get_pdf

	from vagabond.phong_chu import bao_dam_phong
	bao_dam_phong()
	khoi = json.loads(bb.ban_chup) if bb.get("trang_thai") == t.XONG and bb.get("ban_chup") else so_mot(bb)
	n = frappe.db.get_value("Supplier", bb.ncc, ["supplier_name", "tax_id"], as_dict=True) or frappe._dict()
	cty = frappe.db.get_value("Company", bb.cong_ty, ["company_name", "tax_id"], as_dict=True) or frappe._dict()
	noi = get_pdf(html_bien_ban(bb, khoi, n, cty, nowdate()), options={"page-size": "A4", "orientation": "Portrait"})
	return "doi-chieu-cong-no-%s-%s.pdf" % (frappe.scrub(n.supplier_name or "")[:40].replace("_", "-") or "ncc", bb.ky), noi


def _dong_bang_chung(bb):
	from vagabond import xac_minh_ncc as x
	noi = str(bb.get("xn_noi") or "")
	che = x.che_email(noi) if "@" in noi else x.che_sdt(noi[1:])
	return "<p>Xác nhận bằng mã một lần gửi tới %s.</p>" % che if che else ""


def html_bien_ban(bb, khoi, ncc, cty, hom_nay):
	"""Một tờ A4: hai bên, số tổng, từng chứng từ, ô ký. Không chạm hệ."""
	from vagabond.hop_dong_pdf import khung_style
	from vagabond.thu_khung import h
	xong = bb.get("trang_thai") == t.XONG
	p = ["<html><head><meta charset='utf-8'><style>@page{margin:14mm 12mm}%s body{margin:0;font-size:12px;color:#1a1a1a}h1{font-size:18px;text-align:center;margin:14px 0 4px}"
		"table{width:100%%;border-collapse:collapse;margin:8px 0 14px}td,th{border:1px solid #bbb;padding:5px 7px;text-align:left;vertical-align:top}th{background:#f1ede5}"
		".s{text-align:right;white-space:nowrap}.d td{font-weight:bold}tr{page-break-inside:avoid}.k td{border:0;text-align:center;height:110px;width:50%%}</style></head><body>" % khung_style()]
	p.append("<h1>BIÊN BẢN ĐỐI CHIẾU VÀ XÁC NHẬN CÔNG NỢ</h1><p style='text-align:center;margin:0 0 12px'>Từ %s đến hết %s</p>" % (t.ngay_vn(bb.tu_ngay), t.ngay_vn(bb.den_ngay)))
	for nhan, x, ten in (("Bên mua", cty, cty.get("company_name")), ("Bên bán", ncc, ncc.get("supplier_name"))):
		p.append("<p style='margin:3px 0'><b>%s:</b> %s%s</p>" % (nhan, h(ten or ""), ", mã số thuế %s" % h(x.get("tax_id")) if x.get("tax_id") else ""))
	if not xong and not t.het_ky(bb.den_ngay, hom_nay):
		p.append("<p><b>Số tạm tính đến %s, kỳ chưa kết thúc.</b></p>" % t.ngay_vn(hom_nay))
	for o in khoi:
		tt = o["tien_te"]
		p.append("<table>" + "".join("<tr%s><td>%s</td><td class='s'>%s</td></tr>" % (" class='d'" if c == "cuoi" else "", chu, t.tien(o[c], tt)) for c, chu in (
			("dau", "Số dư đầu kỳ (bên mua còn phải trả)"), ("phat_sinh", "Phát sinh trong kỳ"), ("thanh_toan", "Đã thanh toán"),
			("dieu_chinh", "Điều chỉnh, cấn trừ"), ("cuoi", "Số dư còn lại đến %s" % t.ngay_vn(bb.den_ngay)))) + "</table>")
		if o["dong"]:
			p.append("<table><tr><th>Ngày</th><th>Nội dung</th><th class='s'>Phát sinh</th><th class='s'>Thanh toán</th><th class='s'>Điều chỉnh</th></tr>")
			for d in o["dong"]:
				p.append("<tr><td>%s</td><td>%s%s<br><span style='color:#666'>%s</span></td>%s</tr>" % (t.ngay_vn(d["ngay_goc"] or d["ngay"]), h(d["loai"]),
					" số %s" % h(d["so_hd"]) if d["so_hd"] else "", h(d["ma"]), "".join("<td class='s'>%s</td>" % (t.tien(d[c], tt) if d[c] else "") for c in ("phat_sinh", "thanh_toan", "dieu_chinh"))))
			p.append("</table>")
	if not khoi:
		p.append("<p>Không có công nợ hay phát sinh trong kỳ.</p>")
	if xong:
		p.append("<p>Bên bán đã xác nhận trên trang đối chiếu công nợ lúc %s %s, người xác nhận: %s%s.</p>" % (str(bb.tra_loi_luc)[11:16], t.ngay_vn(bb.tra_loi_luc),
			h(bb.ten_nguoi or ""), ", " + h(bb.chuc_vu) if bb.chuc_vu else "") + _dong_bang_chung(bb))
	p.append("<table class='k'><tr><td><b>ĐẠI DIỆN BÊN MUA</b><br>(ký, đóng dấu)</td><td><b>ĐẠI DIỆN BÊN BÁN</b><br>(ký, đóng dấu)</td></tr></table></body></html>")
	return "".join(p)


# ------------------------------------------------------------- báo Thu mua

def bao_thu_mua(bb, tieu, dong, khoa, giu=False):
	"""Tin Zalo riêng cho người đã gửi, link mở thẳng đúng nhà cung cấp. giu: tài khoản khác nhận, None là cả nhóm."""
	from vagabond import kenh_zalo
	from vagabond.nhan_su import link_app
	ten = frappe.db.get_value("Supplier", bb.ncc, "supplier_name") or bb.ncc
	u = bb.nguoi_gui if giu is False else giu
	kenh_zalo.bao("viec", "cong_no", "%s: %s" % (tieu, ten), dong, link="%s/cong-no-phai-tra?mo=%s" % (link_app(), bb.name), khoa=khoa, nguoi="Thu mua",
		nguon=bb.name, ma_tin="tm_ncc_doi_chieu", nguoi_giu=[[u]] if u else None)


def _cong_ty_doc(cong_ty, chi_doc):
	if not chi_doc:
		return _cong_ty(cong_ty)
	from vagabond.cong_no_ncc import _cong_ty_doc_cnpt
	return _cong_ty_doc_cnpt(cong_ty)


def _ncc_doc(ncc, chi_doc):
	if not chi_doc:
		return _ncc_duoc_xem(ncc)
	n = frappe.db.get_value("Supplier", ncc or "", ["name", "supplier_name", "supplier_group", "tax_id", "custom_ma_ncc"], as_dict=True)
	if not n:
		frappe.throw("Không thấy nhà cung cấp này.", frappe.PermissionError)
	return n
