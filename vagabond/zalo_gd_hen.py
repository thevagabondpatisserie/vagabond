# -*- coding: utf-8 -*-
"""v1222 Tin soạn sẵn gửi từ Zalo của giám đốc: báo sau khi lên app, bàn tính năng mới, trả lời câu phải tra.

Anh Việt 30/12/2026: "Đã nối là để không phải mở máy mà", rồi "Anh không cần hẹn giờ, anh chỉ cần em tự gửi tin đi trao đổi mỗi khi có
nhân viên nhắn đến thôi, hoặc sau khi deploy, hoặc bàn bạc khi làm 1 tính năng mới".

KHOÁ
1. Tài khoản có vai VAI_SOAN đưa tin vào. Gửi tới khung chat chủ đã chọn làm Chat nhân viên, chữ không chạm tiền, lương, nhân sự, duyệt thì
   máy chủ tự gửi. Còn lại là bản chờ duyệt: không gửi. Từ v1310 màn Hôm nay không còn chỗ duyệt (anh Việt 31/12/2026).
2. Vai đó đọc được: câu nhân viên đang hỏi mà máy chưa trả lời được (cau_hoi), chỉ trong Chat nhân viên; và từ v1358 mọi tin CHƯA được đáp
   (tong_hop, chua_tra_loi) của Chat nhân viên và của chat có chữ VGB trong tên (anh Việt 01/01/2027). Chat có chữ VGB mà chủ chưa chọn thì
   chỉ đọc, không đường nào gửi vào. Không đọc được cuộc khác, danh sách chat, tin đã trả lời.
3. Chỉ chủ số Zalo chọn Chat nhân viên và duyệt. Duyệt đúng chữ, đúng khung chat, đúng giờ đang thấy trên màn.
4. Mỗi đoạn ghi Đang gửi và lưu TRƯỚC khi gọi Pancake; mất phản hồi thì dừng ở Chưa rõ, không gửi lại.
5. Nội dung, người nhận lưu dạng mã hoá theo tên chủ; gửi xong hay bỏ thì xoá. Tin tự gửi còn một dòng nhật ký đã mã hoá."""

import json
import time

import frappe
from frappe.utils import add_to_date, cint, get_datetime, now_datetime

from vagabond import chat_rieng, pancake_tin as PT, pancake_tin_thuan as P, zalo_gd as Z, zalo_gd_thuan as T

DT = "Vagabond Zalo Giam Doc Hen"
VAI_SOAN = "VGB - Soạn Zalo giám đốc"
TRAN_CHO_DUYET = 50
TRAN_GIAY = 30
# Quá giờ hẹn chừng này (đang tắt, máy chủ nghỉ) thì hỏi lại chủ, không gửi tin đã cũ.
QUA_HAN = 3
KHUNG_NGAY = 180
KHOA_KHUNG = "vgb_zalo_gd_khung"


def _khoa_dong(ma, chu):
	d = frappe.db.sql("select * from `tab%s` where name = %%s and chu = %%s for update" % DT, (ma, chu), as_dict=True) if isinstance(ma, str) else []
	return d[0] if d else None


def _luu(ma, cap):
	frappe.db.set_value(DT, ma, cap)


def _het(trang_thai):
	return {"trang_thai": trang_thai, "kin": "", "gui_luc": None, "da_bao": 1}


def _gio(v):
	try:
		return get_datetime(str(v).replace("T", " ")) if v else None
	except Exception:
		return None


# ---------------------------------------------------------------- cửa của tài khoản soạn tin

def _kiem_soan(c):
	u = chat_rieng.nguoi_xem()
	if not u or not (VAI_SOAN in frappe.get_roles(u) or Z._la_chu(c)):
		frappe.throw("Tài khoản này không đưa tin soạn sẵn vào được.", frappe.PermissionError)


@frappe.whitelist(methods=["POST"])
@Z._kin
def them(nguoi=None, chu=None, hen=None):
	"""Đưa một tin vào. Gửi lại y nguyên thì vẫn là bản cũ, không thành hai tin. Không ghi giờ là gửi ngay khi được."""
	c = Z._cd()
	_kiem_soan(c)
	if not Z._chu_con_dung(c.chu):
		frappe.throw("Chưa có giám đốc nào nối Zalo.")
	nguoi, gio = str(nguoi or "").strip()[:140], _gio(hen)
	cac, loi = T.tach_doan(T.sach_duoi_link(chu) if isinstance(chu, str) else chu)
	if loi or not nguoi or (hen and not gio):
		frappe.throw(loi or ("Giờ gửi không đúng." if nguoi else "Thiếu người nhận."))
	_ro_viec(cac)
	ma = T.ten_dong(c.chu, json.dumps([nguoi, cac, str(gio)[:16] if gio else str(now_datetime())[:10]], ensure_ascii=False))
	# Khoá cài đặt: hai lời gọi trùng nhau không cùng thêm một bản, và trần đếm đúng.
	frappe.db.sql("select value from tabSingles where doctype = %s for update", (Z.DT,))
	cu = _khoa_dong(ma, c.chu)
	if cu:
		return {"ma": ma, "tt": cu.trang_thai}
	if len(frappe.get_all(DT, filters={"chu": c.chu, "trang_thai": T.CHO_DUYET}, pluck="name", limit_page_length=0)) >= TRAN_CHO_DUYET:
		frappe.throw("Đang có quá nhiều tin chờ duyệt.")
	nay, chua = now_datetime(), T.ghep_doan(cac)
	den = None if T.cau_nhay(chua) else _nhan_vien_ten(c, nguoi)
	kin = dict({"nguoi": nguoi, "chu": chua}, **({"k": den["k"], "ten": den["ten"], "ht": den["ma"], "tu": 1} if den else {}))
	tt = T.DA_DUYET if den else T.CHO_DUYET
	d = frappe.get_doc({"doctype": DT, "chu": c.chu, "trang_thai": tt, "hen": T.gio_gui(max(gio or nay, nay)), "da_bao": 1 if den else 0, "kin": Z._dong(kin, c.chu)})
	d.name = ma
	d.flags.vgb_zalo_gd = True
	d.insert(ignore_permissions=True, set_name=ma)
	frappe.db.commit()
	return {"ma": ma, "tt": tt}


def _ro_viec(cac):
	"""Nói đúng việc phải làm (anh Việt 31/12/2026), mỗi tin một hai câu, nhiều nhất một link ở cuối khi cần (01/01/2027). Sai thì trả lại cho người soạn viết lại."""
	for x in cac:
		loi = T.loi_khuon(x)
		if loi:
			frappe.throw("Tin gửi thay giám đốc %s. Mỗi tin chỉ một hai câu, cần mở đúng phiếu thì một link ở cuối; hướng dẫn thì đưa lên Bảng thông báo." % loi)


def _nhan_vien_ten(c, nguoi):
	"""Khung chat nhân viên trùng ĐÚNG MỘT tên (hoặc tên chủ đã nối tay lần trước). Trùng hai hay không có thì để chủ chọn."""
	nv, ten = Z.nhan_vien(c), T.gon_ten(nguoi)
	nho = (_danh_ba(c).get(ten) or {}).get("k")
	ks = [nho] if nho in nv else [k for k, v in nv.items() if T.gon_ten(v.get("ten")) == ten]
	return dict(nv[ks[0]], k=ks[0]) if len(ks) == 1 else None


def _doc_duoc(c, x, nv):
	"""Nội dung dòng x khi tài khoản soạn được đọc: Chat nhân viên, máy chưa tự trả lời được, tin chưa đáp không chạm việc giám đốc quyết."""
	if x.name not in nv or x.trang_thai != T.CHO_DUYET or x.muc != T.TRA_LOI or cint(x.khong_doc):
		return None
	nd = Z._mo(x.kin, c.chu)
	return nd if not cint(nd.get("tu")) and T.tu_gui_duoc(nd.get("tin")) else None


@frappe.whitelist(methods=["POST"])
@Z._kin
def cau_hoi():
	"""Câu nhân viên đang hỏi mà máy chưa trả lời được, để người soạn tra rồi trả lời."""
	c = Z._cd()
	_kiem_soan(c)
	ra, nv = [], Z.nhan_vien(c)
	if not cint(c.bat) or not Z._chu_con_dung(c.chu):
		return ra
	for x in frappe.get_all(Z.DT_TIN, filters={"chu": c.chu, "trang_thai": T.CHO_DUYET, "muc": T.TRA_LOI, "khong_doc": 0},
			fields=["name", "tin_cuoi", "trang_thai", "muc", "khong_doc", "la_nhom", "kin"], order_by="luc asc", limit_page_length=0):
		nd = _doc_duoc(c, x, nv)
		if nd:
			ra.append({"ma": x.name, "dau": x.tin_cuoi, "ten": nd.get("ten") or "", "nhom": cint(x.la_nhom),
				"tin": [{"ai": t["ai"], "chu": t["chu"]} for t in T.chua_dap(nd.get("tin"))]})
	return ra


@frappe.whitelist(methods=["POST"])
@Z._kin
def tong_hop(tu=None):
	"""v1310 Số liệu cho bản tổng hợp mỗi giờ (anh Việt 31/12/2026: "cứ 1 tiếng gom lại tổng hợp cho anh 1 lần"). Lượt sau truyền tu = luc của
	lượt này. v1358 (anh Việt 01/01/2027: "Quét những tin nào mà chưa rep"): chua_tra_loi liệt kê đủ, không theo mốc tu, và có nguyên văn; da_gui
	và giam_doc như trước. Chat không được đọc (Z.duoc_doc) chỉ có số đếm ở ngoai."""
	c = Z._cd()
	_kiem_soan(c)
	nay, moc = now_datetime(), _gio(tu)
	if tu and not moc:
		frappe.throw("Mốc giờ không đúng.")
	ra = {"luc": str(nay)[:19], "bat": cint(c.bat), "da_gui": [], "cho": [], "giam_doc": [], "chua_tra_loi": [], "ngoai": 0, "hen": []}
	if not cint(c.bat) or not Z._chu_con_dung(c.chu):
		return ra
	from vagabond import zalo_gd_goi

	# v1406: để người soạn biết lời gọi ngay có đang hỏng không.
	ra["goi"] = {a: b for a, b in zalo_gd_goi.cho_man(c).items() if a != "dia_chi"}
	nv, moc = Z.nhan_vien(c), str(moc or add_to_date(nay, days=-1))[:19]
	ra["da_gui"] = [{"luc": x["luc"], "ten": x.get("ten") or "", "chu": x.get("chu") or ""} for x in Z._mo(c.get("nhat_ky"), c.chu).get("ds") or [] if x.get("k") in nv and x["luc"] >= moc]
	ra["cho"] = cau_hoi()
	gio = Z.doi_gio()
	for x in frappe.get_all(Z.DT_TIN, filters={"chu": c.chu, "trang_thai": ["in", T.CHUA_TRA_LOI], "khong_doc": 0},
			fields=["name", "trang_thai", "muc", "khong_doc", "la_nhom", "luc", "kin"], order_by="luc asc", limit_page_length=0):
		nd = Z._mo(x.kin, c.chu)
		if not T.chua_dap(nd.get("tin")):
			continue
		if not Z.duoc_doc(c, x.name, nd.get("ten")):
			ra["ngoai"] += 1
			continue
		cho = _chua_tra_loi(x, nd, nv, gio)
		if cho:
			ra["chua_tra_loi"].append(cho)
		if x.name not in nv or x.trang_thai not in (T.CHO_DUYET, T.CHUA_RO):
			continue
		if x.trang_thai == T.CHUA_RO or not (cint(nd.get("tu")) or _doc_duoc(c, x, nv)):
			ra["giam_doc"].append({"ten": nd.get("ten") or "", "nhom": cint(x.la_nhom), "luc": str(x.luc or "")[:16], "co": T.co_cho(x.trang_thai, x.muc, nd.get("tin"))})
	ra["hen"] = [{"ma": x.name, "tt": x.trang_thai} for x in frappe.get_all(DT, filters={"chu": c.chu, "trang_thai": ["in", (T.CHO_DUYET, T.CHUA_RO)]},
		fields=["name", "trang_thai"], limit_page_length=0)]
	return ra


def _tin_cho(x, nd, nv):
	"""Các tin còn chờ trả lời của một chat, bỏ tin bot và câu dạ vâng. Một nguồn cho bản tổng hợp và lời gọi người soạn."""
	tu = 0 if T.chat_vgb(nd.get("ten")) else cint((nv.get(x.name) or {}).get("tu"))
	cho = nd.get("cho")
	return [t for t in (T.chua_dap(nd.get("tin")) if cho is None else cho) if t["ms"] >= tu and not T.la_may(t) and not T.chi_da(t["chu"])]


def dang_cho(c):
	"""v1406 Chat có tin chờ người soạn, chỉ dấu băm và giờ tin: đúng các chat tong_hop báo ở chua_tra_loi, trừ chat máy đã soạn xong câu để gửi."""
	nv, ra = Z.nhan_vien(c), []
	for x in frappe.get_all(Z.DT_TIN, filters={"chu": c.chu, "trang_thai": ["in", T.CHUA_TRA_LOI], "khong_doc": 0}, fields=["name", "trang_thai", "kin"], limit_page_length=0):
		nd = Z._mo(x.kin, c.chu)
		if cint(nd.get("tu")) or not T.chua_dap(nd.get("tin")) or not Z.duoc_doc(c, x.name, nd.get("ten")):
			continue
		ms = [t["ms"] for t in _tin_cho(x, nd, nv)]
		if ms:
			ra.append({"k": x.name, "ms": ms, "may": 1 if x.name in nv and x.trang_thai == T.CHO_SOAN else 0})
	return ra


def _chua_tra_loi(x, nd, nv, gio):
	"""Một chat còn tin chưa được đáp, nguyên văn từng tin. None khi chỉ còn câu dạ vâng. Chat chọn vì tên khác (không có chữ VGB) thì chỉ tin gửi từ lúc
	chọn. tu_dap: chat máy được phép trả lời; 0 là chỉ đọc, có thể có người ngoài."""
	tin = _tin_cho(x, nd, nv)
	# Đã biết là thiếu thì vẫn báo chat này, để người soạn mở Pancake xem, dù phần đang giữ không còn câu nào cần trả lời.
	if not tin and not cint(nd.get("thieu")):
		return None
	return {"ten": nd.get("ten") or "", "nhom": cint(x.la_nhom), "tu_dap": 1 if x.name in nv else 0, "may_sap_dap": cint(nd.get("tu")), "thieu": cint(nd.get("thieu")),
		"tin": [{"ai": t["ai"], "luc": str(gio(t["ms"]))[:16], "chu": t["chu"], "anh": 1 if t.get("loai") == "Ảnh" else 0, "tep": t.get("loai") or ""} for t in tin]}


@frappe.whitelist(methods=["POST"])
@Z._kin
def tra_loi(ma=None, dau=None, chu=None):
	"""Người soạn trả lời một câu lấy từ cau_hoi. Chỉ xếp gửi: lượt chạy kế tiếp kiểm lại mọi điều kiện rồi mới gửi."""
	c = Z._cd()
	_kiem_soan(c)
	cau, loi = T.kiem_gui(T.sach_duoi_link(chu) if isinstance(chu, str) else chu)
	if loi:
		frappe.throw(loi)
	_ro_viec([cau])
	if T.cau_nhay(cau):
		frappe.throw("Câu này chạm tiền, lương, nhân sự hoặc việc duyệt nên để giám đốc trả lời.")
	d = Z._khoa_dong(ma, c.chu) if isinstance(ma, str) else None
	nd = _doc_duoc(c, d, Z.nhan_vien(c)) if d else None
	if not nd or d.tin_cuoi != dau:
		frappe.throw("Cuộc này đã có tin mới, đã trả lời, hoặc cần giám đốc trả lời.")
	if T.sai_xung(cau, T.xung_ho(nd.get("tin"), nd.get("ten"), cint(d.la_nhom), Z.goi_chi(c), 1)):
		frappe.throw("Câu này sai vai xưng hô của giám đốc với người nhận.")
	Z._luu(d.name, {"kin": Z._dong(dict(nd, soan=cau, loi="", tu=1), c.chu)})
	frappe.db.commit()
	return {"ok": 1}


@frappe.whitelist(methods=["POST"])
@Z._kin
def tinh_trang(ma=None):
	c = Z._cd()
	_kiem_soan(c)
	return {"tt": (frappe.db.get_value(DT, ma, "trang_thai") if isinstance(ma, str) else None) or ""}


# ---------------------------------------------------------------- màn của chủ

def _danh_ba(c):
	return Z._mo(c.get("danh_ba"), c.chu)


def ds(c):
	"""Tin hẹn còn việc, cho khối Tin Zalo. Người gọi đã kiểm chủ."""
	ba, ra = _danh_ba(c), []
	for x in frappe.get_all(DT, filters={"chu": c.chu, "trang_thai": ["in", T.HEN_MO]}, fields=["name", "trang_thai", "hen", "kin"], order_by="hen asc, creation asc",
			limit_page_length=0):
		d = Z._mo(x.kin, c.chu)
		nho = ba.get(T.gon_ten(d.get("nguoi"))) or {}
		ra.append({"ma": x.name, "tt": x.trang_thai, "hen": str(x.hen or "")[:16], "nguoi": d.get("nguoi") or "", "k": d.get("k") or nho.get("k") or "",
			"ten": d.get("ten") or nho.get("ten") or "", "chu": d.get("chu") or "", "loi": d.get("loi") or "", "tu": cint(d.get("tu"))})
	return ra


def _khung(c, moi=0):
	"""Mọi khung chat Pancake trả, mới trước. (danh sách, đủ hay chưa). Nhớ tạm 15 phút, đã mã hoá."""
	khoa = "%s:%s" % (KHOA_KHUNG, T.ten_dong(c.chu, c.trang))
	nho = None if cint(moi) else Z._mo(frappe.cache().get_value(khoa), c.chu)
	if nho and nho.get("ds"):
		return nho["ds"], nho.get("du")
	tok, ra, cuoi, du, han = Z._tok(c), {}, None, 0, time.monotonic() + TRAN_GIAY
	while time.monotonic() < han:
		ts = {"type": "INBOX", "since": int(time.time()) - KHUNG_NGAY * 86400, "until": int(time.time()) + 60, "order_by": "updated_at"}
		if cuoi:
			ts["last_conversation_id"] = cuoi
		trang = PT._goi("GET", "pages/%s/conversations" % c.trang, tok, ts, phien="v2").get("conversations") or []
		moi_ = [h for h in trang if h.get("id") and h["id"] not in ra]
		for h in moi_:
			ra[h["id"]] = h
		if len(trang) < P.TRANG_HT or not moi_:
			du = 1
			break
		cuoi = trang[-1]["id"]
	kq = []
	for h in ra.values():
		ten = P.ten_khach(h, c.trang)
		if ten and not P.bo_hoi_thoai(P.RIENG, h, c.trang):
			kq.append({"k": T.ten_dong(c.chu, h["id"]), "ma": h["id"], "ten": ten, "nhom": 1 if P.ma_nhom(h) else 0})
	if kq:
		frappe.cache().set_value(khoa, Z._dong({"ds": kq, "du": du}, c.chu), expires_in_sec=900)
	return kq, du


@frappe.whitelist(methods=["POST"])
@Z._kin
def khung(moi=0):
	"""Danh sách khung chat để chủ chọn người nhận."""
	c = Z._cd()
	Z._kiem(c)
	try:
		ra, du = _khung(c, moi)
	except PT.LoiPancakeTin as e:
		frappe.throw(Z._loi(e), title="Chưa đọc được danh sách chat")
	nv, co = Z.nhan_vien(c), {x["k"] for x in ra}
	# Khung đã chọn mà Pancake lượt này không trả vẫn phải hiện, không thì chủ không bỏ chọn được.
	ra = ra + [dict(v, k=k) for k, v in nv.items() if k not in co]
	return {"du": du, "ds": [{"k": x["k"], "ten": x["ten"], "nhom": x["nhom"], "nv": 1 if x["k"] in nv else 0} for x in ra]}


@frappe.whitelist(methods=["POST"])
@Z._kin
def luu_nhan_vien(ks=None):
	"""Chủ chọn các khung chat máy được tự gửi. Danh sách trống là tắt tự gửi."""
	c = Z._cd()
	Z._kiem(c)
	try:
		ks = json.loads(ks) if isinstance(ks, str) else ks
	except ValueError:
		ks = None
	if not isinstance(ks, list) or not all(isinstance(k, str) for k in ks):
		frappe.throw("Danh sách chat chưa đúng. Tải lại màn.")
	cu, moi = Z.nhan_vien(c), {}
	try:
		for k in ks:
			x = cu.get(k) or _tim_khung(c, k)
			if not x:
				frappe.throw("Có khung chat không còn trên Pancake. Mở lại danh sách rồi chọn lại.")
			# tu: chỉ tin gửi từ lúc chọn trở đi mới cho máy đọc. Khung đã chọn từ trước giữ mốc cũ của nó.
			moi[k] = {"ma": x["ma"], "ten": x["ten"], "nhom": cint(x.get("nhom")), "tu": cint(cu[k].get("tu")) if k in cu else int(time.time() * 1000)}
	except PT.LoiPancakeTin as e:
		frappe.throw(Z._loi(e), title="Chưa đọc được danh sách chat")
	for k in moi:
		if k not in cu:
			Z.de_chu(c, k)
	frappe.db.set_single_value(Z.DT, "nhan_vien", Z._dong(moi, c.chu) if moi else "", update_modified=False)
	frappe.db.commit()
	return Z._goi_man(Z._cd())


def _tim_khung(c, k):
	for moi in (0, 1):
		for x in _khung(c, moi)[0]:
			if x["k"] == k:
				return x
	return None


@frappe.whitelist(methods=["POST"])
@Z._kin
def duyet(tin=None):
	"""Chủ duyệt một hay nhiều tin. Hỏng một tin thì không tin nào được duyệt."""
	c = Z._cd()
	Z._kiem(c)
	if not cint(c.bat):
		frappe.throw("Phần Tin Zalo đang tắt nên máy chủ không gửi được. Bật ở Cài đặt rồi duyệt.")
	try:
		cac = json.loads(tin) if isinstance(tin, str) else tin
	except ValueError:
		cac = None
	if not isinstance(cac, list) or not cac or len(cac) > TRAN_CHO_DUYET or not all(isinstance(x, dict) for x in cac):
		frappe.throw("Chưa có tin nào để duyệt.")
	ba, nay, ghi = _danh_ba(c), now_datetime(), {}
	try:
		# Hỏi Pancake xong hết rồi mới khoá dòng, để không giữ khoá trong lúc chờ mạng.
		dich = {x.get("k"): _tim_khung(c, x.get("k")) for x in cac if isinstance(x.get("k"), str) and x.get("k")}
	except PT.LoiPancakeTin as e:
		frappe.throw(Z._loi(e), title="Chưa kiểm được người nhận")
	for x in cac:
		d, den, gio = _khoa_dong(x.get("ma"), c.chu), dich.get(x.get("k") if isinstance(x.get("k"), str) else ""), _gio(x.get("hen"))
		doan, loi = T.tach_doan(x.get("chu"))
		if not d or d.trang_thai not in (T.CHO_DUYET, T.DA_DUYET):
			frappe.throw("Có tin đã gửi, đang gửi hoặc đã bỏ. Tải lại màn rồi duyệt lại.")
		if loi or not den or not gio:
			frappe.throw(loi or ("Chọn lại người nhận: không thấy khung chat này trên Pancake." if gio else "Chọn ngày giờ gửi."))
		cu = Z._mo(d.kin, c.chu)
		ba[T.gon_ten(cu.get("nguoi"))] = {"k": den["k"], "ten": den["ten"]}
		ghi[d.name] = {"trang_thai": T.DA_DUYET, "hen": max(gio, nay), "da_bao": 1, "gui_luc": None,
			"kin": Z._dong({"nguoi": cu.get("nguoi"), "k": den["k"], "ten": den["ten"], "ht": den["ma"], "chu": T.ghep_doan(doan)}, c.chu)}
	for ma, cap in ghi.items():
		_luu(ma, cap)
	frappe.db.set_single_value(Z.DT, "danh_ba", Z._dong(ba, c.chu), update_modified=False)
	frappe.db.commit()
	return Z._goi_man(c)


@frappe.whitelist(methods=["POST"])
@Z._kin
def bo(ma=None):
	"""Không gửi tin này nữa. Tin đang gửi dở thì không rút được."""
	c = Z._cd()
	Z._kiem(c)
	d = _khoa_dong(ma, c.chu)
	if not d or d.trang_thai not in (T.CHO_DUYET, T.DA_DUYET, T.CHUA_RO):
		frappe.throw("Tin này đang gửi hoặc đã xong nên không bỏ được. Tải lại màn.")
	_luu(d.name, _het(T.XONG if d.trang_thai == T.CHUA_RO else T.DA_BO))
	frappe.db.commit()
	return Z._goi_man(c)


# ---------------------------------------------------------------- lịch gửi, gọi từ zalo_gd.quet (đã giữ khoá lượt chạy)

def gui_den_gio(c):
	nay = now_datetime()
	for x in frappe.get_all(DT, filters={"chu": c.chu, "trang_thai": T.DANG_GUI, "gui_luc": ["<", add_to_date(nay, minutes=-Z.TREO_GUI)]}, pluck="name", limit_page_length=0):
		_luu(x, {"trang_thai": T.CHUA_RO, "da_bao": 0})
	frappe.db.commit()
	n, han = 0, time.monotonic() + TRAN_GIAY
	for x in frappe.get_all(DT, filters={"chu": c.chu, "trang_thai": T.DA_DUYET, "hen": ["<=", nay]}, pluck="name", order_by="hen asc, creation asc", limit_page_length=0):
		if time.monotonic() > han:
			break
		n += _gui_mot(c, x)
	return n


def _gui_mot(c, ma):
	d = _khoa_dong(ma, c.chu)
	nay = now_datetime()
	# Đọc lại dưới khoá: chủ có thể vừa rút hay vừa dời giờ.
	if not d or d.trang_thai != T.DA_DUYET or get_datetime(d.hen) > nay:
		frappe.db.commit()
		return 0
	nd = Z._mo(d.kin, c.chu)
	doan = T.tach_doan(nd.get("chu"))[0]
	# Xét quá hạn theo giờ hẹn cũ TRƯỚC khi dời giờ, không thì tin cũ được làm mới giờ rồi tự gửi (Codex #1243).
	if get_datetime(d.hen) < add_to_date(nay, hours=-QUA_HAN) or not (doan and nd.get("ht")):
		_luu(ma, {"trang_thai": T.CHO_DUYET, "da_bao": 0, "kin": Z._dong(dict(nd, loi="Đã quá giờ hẹn nên chưa gửi. Chọn giờ mới rồi duyệt lại."), c.chu)})
		frappe.db.commit()
		return 0
	tu = cint(nd.get("tu"))
	if tu and not T.trong_gio(nay):
		# Thêm sát giờ nghỉ, lượt chạy tới sau giờ đó: dời sang sáng, không nhắn nhân viên ban đêm (Codex #1243).
		_luu(ma, {"hen": T.gio_gui(nay)})
		frappe.db.commit()
		return 0
	# Xét mọi đoạn trước khi gửi đoạn đầu: tin xếp từ bản cũ có thể dài hay nhiều link (#1387).
	sai = next((x for x in map(T.loi_khuon, doan) if x), "") if tu else ""
	if tu and (sai or nd.get("k") not in Z.nhan_vien(Z._cd()) or T.cau_nhay(nd.get("chu"))):
		# Chủ vừa bỏ chọn khung chat này: tin về chờ duyệt.
		_luu(ma, {"trang_thai": T.CHO_DUYET, "da_bao": 0, "kin": Z._dong(dict(nd, tu=0, loi="Chưa gửi vì tin %s." % sai if sai else ""), c.chu)})
		frappe.db.commit()
		return 0
	nd, tong, chua = dict(nd, tu=0), len(doan), nd.get("chu")
	while doan:
		_luu(ma, {"trang_thai": T.DANG_GUI, "gui_luc": now_datetime(), "kin": Z._dong(dict(nd, chu=T.ghep_doan(doan), loi=""), c.chu)})
		frappe.db.commit()
		da = "Đã gửi %d trên %d đoạn. " % (tong - len(doan), tong) if len(doan) < tong else ""
		try:
			Z._dang(c, nd["ht"], doan[0])
		except (PT.LoiMang, PT.LoiMayChu):
			loi = da + "Mất phản hồi từ Pancake nên chưa rõ đoạn đầu dưới đây đã tới chưa. Mở Zalo kiểm lại, còn thiếu thì gửi trên Zalo."
			_luu(ma, {"trang_thai": T.CHUA_RO, "gui_luc": None, "da_bao": 0, "kin": Z._dong(dict(nd, chu=T.ghep_doan(doan), loi=loi), c.chu)})
			frappe.db.commit()
			return 0
		except PT.LoiPancakeTin as e:
			_luu(ma, {"trang_thai": T.CHO_DUYET, "gui_luc": None, "da_bao": 0, "kin": Z._dong(dict(nd, chu=T.ghep_doan(doan), loi=da + Z._loi(e)), c.chu)})
			frappe.db.commit()
			return 0
		doan = doan[1:]
	_luu(ma, _het(T.XONG))
	if tu:
		Z.ghi_nhat_ky(c, nd.get("ten"), chua, nd.get("k"))
	frappe.db.commit()
	return 1
