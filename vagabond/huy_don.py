# -*- coding: utf-8 -*-
"""v1149 Huỷ đơn từ Chat tư vấn khách và Quản lý đơn hàng đặt trước: MỘT bảng, MỘT đường (anh Việt 28/12/2026).

Sales bấm Huỷ đơn, máy lo phần còn lại:
  - xem(): đọc tin khách để chọn sẵn lý do, tìm đơn trùng, kể những việc máy sẽ làm, soạn sẵn tin báo khách;
  - huy(): huỷ đơn (don_erp.doi_trang_thai, đúng một nơi), gửi tin báo khách bằng khoá riêng của đơn;
  - sau_huy(): gọi trong cùng giao dịch huỷ: khoá mã QR, đánh dấu đơn chat, huỷ Vận đơn, vào ngay bảng Đơn đã huỷ,
    báo Bếp, báo Kế toán. Trước bản này các việc đó chờ nhịp 5 tới 30 phút;
  - dien_hoan(), bang_chung_chat(): điền sẵn tài khoản khách nhắn trong chat và chép khung chat làm bằng chứng.

Không ghi sổ, không tạo phiếu thu chi: hoàn tiền vẫn qua hồ sơ, OTP quản lý, Kế toán chuyển (don_huy.tao_hoan).
Máy không tự huỷ đơn nào."""

import hashlib
import json

import frappe
from frappe.utils import add_days, cint, get_datetime, now_datetime, nowdate

from vagabond import chat_rieng, cua_don
from vagabond import huy_don_thuan as t
from vagabond import so_don_erp_thuan as S
from vagabond.don_ve_erp_thuan import YC_DOI, YC_DU, YC_MOT_PHAN

DT_DON = "Vagabond Don Hop Thu"
SO_TIN = 30
NGAY_DOC = 3


def _don_chat(ma):
	"""Đơn chat của mã đơn trong sổ đơn ERP, hoặc None."""
	r = frappe.get_all(DT_DON, filters={"don_pancake": ma, "trang_thai": "Đã lên đơn"},
		fields=["name", "hoi_thoai", "ma_don", "tam", "link_tt", "gui_luc", "huy_luc"], order_by="creation desc", limit_page_length=1)
	return r[0] if r else None


def _duoc_chat():
	from vagabond import hop_thu_khach as hop_thu

	return bool(set(frappe.get_roles()) & set(hop_thu.VAI_XEM))


def _doc_duoc(ht):
	"""Người đang làm đọc, nhắn được khung chat này: có vai chat, và chat Zalo riêng thì phải là chủ số (chat_rieng.py)."""
	if not ht or not _duoc_chat():
		return False
	chu = chat_rieng.chu_cua(ht)
	return chu is None or bool(chu) and chu == chat_rieng.nguoi_xem()


def _cac_ht(ht):
	from vagabond import gop_kenh

	return sorted(set(gop_kenh.nhom_cua(ht) or []) | {ht})


def _tin_khach(ht, tu, so=20):
	"""Tin khách, mới trước. Chat Zalo riêng lưu bản mã: chỉ chủ mở ra được, người khác nhận danh sách trống."""
	from vagabond import hop_thu_khach as hop_thu

	if not _doc_duoc(ht):
		return []
	return [frappe._dict(chu=x.noi_dung, luc=x.luc) for x in chat_rieng.mo_dong(frappe.get_all(hop_thu.DT_TIN, filters={"hoi_thoai": ["in", _cac_ht(ht)],
		"chieu": "Vào", "loai": "Chữ", "luc": [">=", tu]}, fields=["noi_dung", "luc"], order_by="luc desc", limit_page_length=so))
		if x.noi_dung and x.noi_dung != chat_rieng.CHU_KHONG_DOC]


def _trung(o):
	"""Đơn khác còn sống, cùng số điện thoại, cùng ngày giao: hay là lý do khách xin huỷ."""
	r = frappe.db.get_value(cua_don.DT, o["id"], ["sdt", "giao_luc"], as_dict=True) or {}
	if not r.get("sdt") or not r.get("giao_luc"):
		return []
	ngay = str(r.giao_luc)[:10]
	return frappe.get_all(cua_don.DT, filters={"name": ["!=", o["id"]], "sdt": r.sdt, "trang_thai": ["not in", list(S.DA_HUY)],
		"giao_luc": ["between", [ngay + " 00:00:00", ngay + " 23:59:59"]]}, pluck="name", order_by="creation desc", limit_page_length=5)


def _tien(o):
	"""(số sao kê thấy, [(cách khác, số, cách hoàn)]) của một đơn."""
	from vagabond import don_huy

	nhan = int(don_huy.tien_ve([o["id"]]).get(o["id"], {}).get("nhan") or 0)
	return nhan, t.tra_khac(o, nhan)


def _chu_tin(ma, ht, nhan, khac):
	from vagabond import tin_tu_dong

	return tin_tu_dong.soan("huy_don", ht, {"[Mã đơn]": ma, "[Hoàn tiền]": t.cau_hoan(nhan, khac)})


def _co_kenh(ht):
	"""Vì sao chưa nhắn được cho khách lúc này; rỗng là nhắn được."""
	from vagabond import hop_thu_khach as hop_thu

	h = frappe.db.get_value(hop_thu.DT_HT, ht, "*", as_dict=True)
	return hop_thu.kiem_truoc_gui(h, "Kiểm kênh", hop_thu.cd(), now_datetime()) if h else "Không tìm thấy khung chat của đơn."


@frappe.whitelist()
def xem(ma=None, ht=None):
	"""Bảng Huỷ đơn: đơn huỷ được không, máy sẽ làm gì, lý do chọn sẵn, tin soạn sẵn. Chỉ đọc, không ghi gì."""
	from vagabond import don_erp, don_huy, gop_kenh
	from vagabond import thanh_toan_web as tw

	don_erp._kiem_ghi()
	ma = str(ma or "").strip().upper()
	ra = {"ma": ma, "khoa": "", "ly_do_ds": don_huy.ly_do_chon(), "ly_do": "", "can_cu": "", "trung": [], "viec": [], "da_nhan": 0, "khac": "",
		"tong_tra": 0, "tin": None}
	if not cua_don.la_ma(ma):
		return dict(ra, khoa="Đơn này không có trong sổ đơn nên không huỷ ở đây được. Đơn đã có hoá đơn thì làm phiếu hoàn tiền ở màn Doanh thu.")
	r, o = don_erp._doc(ma)
	ra.update(ma=r.name, ten=o.get("bill_full_name") or "")
	vd = frappe.db.get_value("Van Don", {"pancake_id": r.name}, ["trang_thai", "chuyen"], as_dict=True) or {}
	ra["khoa"] = don_erp._khoa_huy(o)
	if ra["khoa"]:
		return ra
	d = _don_chat(r.name)
	nhan, khac = _tien(o)
	erp = don_erp._erp(o)
	ra.update(da_nhan=nhan, khac=t.chu_tra_khac(khac), tong_tra=nhan + sum(x[1] for x in khac), trung=_trung(o))
	qr = (d and d.link_tt) or tw.ten_cua_don(r.name) or frappe.db.exists("Vagabond Yeu Cau TT", {"ma_don": r.name, "tinh_trang": "Cho thanh toan"})
	giao = str(r.giao_luc or "")[:10]
	ra["viec"] = t.viec_may({"qr": qr, "banh": not giao or giao >= str(nowdate()), "van_don": vd.get("trang_thai") in ("Chờ giao", "Chờ khách lấy"),
		"chuyen": vd.get("chuyen"), "diem": cint(S.so(o.get("tien_diem"))), "bep": erp.get("ycsx") in YC_DA_LEN, "khac": ra["khac"]})
	if d and d.hoi_thoai and _duoc_chat():
		moc = max(get_datetime(d.gui_luc), add_days(now_datetime(), -NGAY_DOC)) if d.gui_luc else add_days(now_datetime(), -NGAY_DOC)
		ra["ly_do"], ra["can_cu"] = t.doan_ly_do([x.chu for x in _tin_khach(d.hoi_thoai, moc)])
		noi = gop_kenh.ht_gui(d, ht)
		chan = _co_kenh(noi) if _doc_duoc(noi) else chat_rieng.CHU_CHAN
		ra["tin"] = {"chan": chan, "chu": "" if chan else _chu_tin(r.name, noi, nhan, khac)}
	if ra["trung"] and ra["ly_do"] in ("", "Khach doi y"):
		ra["ly_do"] = "Trung don"
	return ra


# Tình trạng yêu cầu sản xuất nghĩa là Bếp đã nhận việc của đơn này.
YC_DA_LEN = (YC_DU, YC_MOT_PHAN, YC_DOI)


@frappe.whitelist(methods=["POST"])
def huy(ma=None, ly_do=None, gui_tin=0, chu=None, ht=None):
	"""Huỷ đơn rồi báo khách. Bấm hai lần: lần sau thấy đơn đã huỷ, không huỷ lại, tin cùng khoá không gửi lại.
	Tin hỏng không làm hỏng việc huỷ: đơn đã huỷ xong (đã commit) mới gửi."""
	from vagabond import don_erp

	don_erp._kiem_ghi()
	ma = str(ma or "").strip().upper()
	if not cua_don.la_ma(ma):
		frappe.throw("Đơn này không có trong sổ đơn nên không huỷ ở đây được. Đơn đã có hoá đơn thì làm phiếu hoàn tiền ở màn Doanh thu.", title="Chưa huỷ được")
	vua_ve = 0
	if cint(frappe.db.get_value(cua_don.DT, ma, "trang_thai")) in S.DA_HUY:
		kq = {"loi_nhan": "Đơn %s đã huỷ rồi." % ma, "lap": 1}
	else:
		vua_ve = _noi_tien_vua_ve(ma)
		kq = don_erp.doi_trang_thai(ma, S.TT_HUY, ly_do)
	frappe.db.commit()
	if vua_ve:
		kq["loi_nhan"] += " Máy vừa thấy khoản chuyển khoản %s không ghi mã của đơn này." % S.vnd(vua_ve)
	ra = {"ok": 1, "ma": ma, "loi_nhan": kq["loi_nhan"], "lap": kq.get("lap") or 0, "tin": None, "hoan": _cho_hoan(ma)}
	if cint(gui_tin):
		ra["tin"] = _bao_khach(ma, chu, ht, vua_ve)
	return ra


def _noi_tien_vua_ve(ma):
	"""Khách vừa chuyển khoản mà xoá mã đơn: nối vào đơn TRƯỚC khi huỷ, vì đơn đã huỷ thì không lượt nào nối nữa và tiền
	không vào bảng chờ hoàn. Cùng điều kiện chắc chắn với nhịp 5 phút. Trả số tiền vừa nối. Hỏng thì vẫn huỷ được đơn."""
	from vagabond import noi_tien_don

	def da_tra():
		r = frappe.db.get_value(cua_don.DT, ma, ["phai_tra", "da_tra"], as_dict=True) or {}
		return S.so(r.get("phai_tra")), S.so(r.get("da_tra"))

	phai, truoc = da_tra()
	if phai - truoc <= 0.5:
		return 0
	try:
		noi_tien_don.quet(ngay=ma)
	except Exception:
		frappe.db.rollback()
		frappe.log_error(title="Huỷ đơn: chưa dò được khoản vừa về", message=frappe.get_traceback())
	return max(0, da_tra()[1] - truoc)


def _cho_hoan(ma):
	"""Đơn còn tiền phải hoàn mà chưa có hồ sơ: màn mở luôn form hoàn tiền."""
	from vagabond import don_huy

	r = frappe.db.get_value(don_huy.DT, {"ma_don": ma}, ["trang_thai", "da_nhan", "ck_xong"], as_dict=True) or {}
	return 1 if r.get("trang_thai") == don_huy.CHO_HOAN and S.so(r.get("da_nhan")) > 0 and not r.get("ck_xong") else 0


def _bao_khach(ma, chu, ht, vua_ve=0):
	from vagabond import gop_kenh
	from vagabond import hop_thu_khach as hop_thu

	d = _don_chat(ma)
	if not d or not d.hoi_thoai or not _duoc_chat():
		return {"ok": 0, "loi": "Đơn này không có khung chat để nhắn khách."}
	noi = gop_kenh.ht_gui(d, ht)
	if not _doc_duoc(noi):
		return {"ok": 0, "loi": chat_rieng.CHU_CHAN}
	try:
		chu = str(chu or "").strip()
		if not chu or vua_ve:
			nhan, khac = _tien(cua_don.doc(ma))
			# Tin soạn lúc mở bảng chưa biết khoản vừa về: Sales chưa sửa chữ thì soạn lại cho có câu hoàn tiền.
			if not chu or chu == str(_chu_tin(ma, noi, max(0, nhan - vua_ve), khac)).strip():
				chu = _chu_tin(ma, noi, nhan, khac)
		kq = hop_thu.gui_trong_khoa(noi, chu, "Sales", frappe.session.user, ("huy:" + d.name)[:60])
	except frappe.ValidationError as e:
		frappe.db.rollback()
		frappe.clear_messages()
		return {"ok": 0, "loi": str(e)}
	except Exception:
		# Đơn đã huỷ xong: lỗi lúc nhắn chỉ báo Sales nhắn tay, không báo như thể chưa huỷ được.
		frappe.db.rollback()
		frappe.log_error(title="Huỷ đơn: chưa gửi được tin báo khách", message=frappe.get_traceback())
		return {"ok": 0, "loi": "Kênh chưa nhận tin."}
	return {"ok": 1 if kq.get("ok") else 0, "loi": kq.get("loi") or ""}


# ---------------------------------------------------------------- ngay trong giao dịch huỷ

def khoa_don_chat(ma):
	"""Khoá dòng đơn chat TRƯỚC sổ đơn, cùng thứ tự với lượt gửi tin (tin_tu_dong._con_giao), để hai bên không chờ nhau.
	Đơn từ trang bánh thì khoá thêm chỗ giữ bánh rồi đơn web, cùng thứ tự với doi_chieu_don_web.ap_dung."""
	from vagabond import giu_ton_web
	from vagabond import thanh_toan_web as tw

	if tw.ten_cua_don(ma):
		giu_ton_web.khoa()
		tw.ten_cua_don(ma, khoa=True)
	frappe.db.sql("select name from `tab%s` where don_pancake = %%s for update" % DT_DON, (ma,))


def sau_huy(o, ly_do, bep):
	"""o: đơn vừa huỷ (dạng cua_don.doc). bep: đơn đã vào yêu cầu sản xuất trước lúc huỷ."""
	from vagabond import don_huy, huy_don_chat, van_don

	huy_don_chat.ap_huy_pancake(o, "don_erp", ly_do)
	_huy_don_web(o)
	van_don._theo_don_huy(o, ly_do)
	don_huy.ghi_mot(o)
	if cint(frappe.db.get_value(cua_don.DT, o["id"], "trang_thai", for_update=True)) not in S.DA_HUY:
		# Một bước trên bị khoá chết thì MariaDB đã bỏ cả giao dịch: không được báo đã huỷ.
		frappe.throw("Đơn %s đang được máy khác xử lý. Chờ vài giây rồi bấm Huỷ đơn lại." % o["id"], title="Chưa huỷ được")
	if bep:
		_bao_bep(o, ly_do)
	_bao_ke_toan(o)


def _huy_don_web(o):
	"""Đơn khách tự đặt trên trang bánh hoặc qua form: biên nhận của khách sang Đã huỷ và thôi mời trả tiền ngay, chỗ giữ
	bánh nhả theo. Cùng phép với nhịp 5 phút (doi_chieu_don_web); hỏng thì ghi nhật ký, nhịp đó bù."""
	from vagabond import doi_chieu_don_web
	from vagabond import thanh_toan_web as tw

	ten = tw.ten_cua_don(o["id"])
	if not ten:
		return
	frappe.db.savepoint("huy_don_web")
	try:
		doi_chieu_don_web.ap_dung(ten, o, None, None)
	except Exception as e:
		from vagabond.loi_csdl import chet_giao_dich

		if chet_giao_dich(e):
			raise
		frappe.db.rollback(save_point="huy_don_web")
		frappe.log_error(title="Huỷ đơn: chưa đổi được đơn web", message=frappe.get_traceback())


def _bao_bep(o, ly_do):
	from vagabond.kenh_zalo import bao_hoac_ghi_loi

	mon = ["%s x %s" % (int(S.so(x.get("quantity"))), (x.get("variation_info") or {}).get("name") or "Món") for x in o.get("items") or []]
	bao_hoac_ghi_loi("thong_bao", "san_xuat", "Đơn %s đã huỷ, bếp bớt số bánh" % o["id"],
		mon + ["Giao ngày %s. Lý do: %s" % (_ngay_giao(o["id"]), ly_do)], khoa="huy_don_bep:%s" % o["id"], nguon=o["id"], ma_tin="bep_event")


def _ngay_giao(ma):
	g = frappe.db.get_value(cua_don.DT, ma, "giao_luc")
	return get_datetime(g).strftime("%d/%m/%Y") if g else "chưa có"


def _bao_ke_toan(o):
	"""Tiền không qua sao kê (thẻ, tiền mặt) không lập được phiếu chuyển trả: báo Kế toán hoàn đúng kênh."""
	nhan, khac = _tien(o)
	if not khac:
		return
	from vagabond.kenh_zalo import bao

	bao("thong_bao", "cong_no", "Đơn %s đã huỷ, cần hoàn %s" % (o["id"], t.chu_tra_khac(khac)), [
		"Khách trả bằng: %s." % t.chu_tra_khac(khac)] + (["Phần chuyển khoản %s Sales lập hồ sơ riêng." % S.vnd(nhan)] if nhan else []) + [
		"Hoàn xong thì mở đơn ở màn Đơn đã huỷ chờ hoàn, bấm Đã hoàn xong."], khoa="huy_don_kt:%s" % o["id"], ma_tin="kt_the_onepay")


# ---------------------------------------------------------------- hồ sơ hoàn tiền điền sẵn

def _tra_nh():
	"""Hàm tra tên ngân hàng: mã hoặc tên thương mại, khớp chắc mới nhận (dùng chung danh mục Napas)."""
	from vagabond import ngan_hang as nh

	theo = {}
	for ten, _ht in nh.doc_danh_muc():
		theo.setdefault(ten.split(" - ")[0].strip().lower().replace(" ", ""), []).append(ten)
	bang = {k: v[0] for k, v in theo.items() if len(v) == 1 and len(k) >= 2 and k not in MA_TRUNG_CHU}
	for ten, ma in nh.BI_DANH.items():
		if len(theo.get(ma.lower()) or []) == 1:
			bang[ten] = theo[ma.lower()][0]
	return lambda cum: bang.get(cum, "")


# Mã ngân hàng trùng chữ thường gặp trong câu chat ("im", "china", "india"): không coi là khách nói tên ngân hàng.
MA_TRUNG_CHU = ("im", "china", "india", "cake")


def tai_khoan_chat(ht, tu=None):
	return t.doc_tai_khoan(_tin_khach(ht, tu or add_days(now_datetime(), -14), 40), _tra_nh())


def dien_hoan(ma):
	"""Ô điền sẵn cho form hoàn tiền: tài khoản khách nhắn trong chat, lý do lúc huỷ. Người không có quyền chat thì chỉ có lý do."""
	from vagabond import don_huy

	if not cua_don.la_ma(ma):
		return {}
	r = frappe.db.get_value(cua_don.DT, ma, ["huy_ly_do"], as_dict=True) or {}
	ld = str(r.get("huy_ly_do") or "").strip()
	khoa = don_huy.khoa_ly_do(ld)
	ra = {"ly_do": khoa, "dien_giai": ld if khoa == "Khac" and ld != "Khác" else "", "co_chat": 0}
	d = _don_chat(ma)
	if d and _doc_duoc(d.hoi_thoai):
		# Chat Zalo riêng: điền tài khoản cho chủ, không chép khung chat thành ảnh vì Kế toán, quản lý đều mở được hồ sơ.
		ra["co_chat"] = 1 if chat_rieng.chu_cua(d.hoi_thoai) is None else 0
		ra.update(tai_khoan_chat(d.hoi_thoai, d.gui_luc) or {})
	return ra


@frappe.whitelist(methods=["POST"])
def bang_chung_chat(ma=None):
	"""Chép khung chat gần nhất của đơn đã huỷ thành một ảnh riêng tư, đính sẵn vào form hoàn tiền thay ảnh chụp tay.
	Mở form lại mà chat không có gì mới thì dùng lại đúng ảnh cũ."""
	from vagabond import anh_bang, don_huy
	from vagabond import hop_thu_khach as hop_thu

	don_huy._quyen()
	hop_thu._kiem()
	ten = frappe.db.get_value(don_huy.DT, {"ma_don": str(ma or "").strip()})
	d = _don_chat(str(ma or "").strip()) if ten else None
	if not d or not d.hoi_thoai or chat_rieng.chu_cua(d.hoi_thoai) is not None:
		return {}
	tin = frappe.get_all(hop_thu.DT_TIN, filters={"hoi_thoai": ["in", _cac_ht(d.hoi_thoai)], "chieu": ["in", ["Vào", "Ra"]],
		"trang_thai": ["not in", ["Lỗi", "Chờ duyệt", "Đã bỏ"]]}, fields=["name", "chieu", "loai", "noi_dung", "luc"], order_by="luc desc, creation desc", limit_page_length=SO_TIN)
	if not tin:
		return {}
	dau = hashlib.sha256(json.dumps([x.name for x in tin]).encode()).hexdigest()[:10]
	ten_tep = "khung-chat-%s-%s.png" % (d.ma_don, dau)
	cu = frappe.db.get_value("File", {"attached_to_doctype": don_huy.DT, "attached_to_name": ten, "file_name": ["like", "khung-chat-%s-%s%%" % (d.ma_don, dau)]},
		["name", "file_name", "file_url"], as_dict=True)
	if not cu:
		anh = anh_bang.ve_doan_chat("Khung chat đơn %s" % d.ma_don, "Máy chép từ Madeleine lúc %s, %d tin gần nhất" % (
			now_datetime().strftime("%H:%M %d/%m/%Y"), len(tin)), [{"khach": x.chieu == "Vào", "chu": x.noi_dung if x.loai == "Chữ" else "[%s] %s" % (x.loai or "Tệp", x.noi_dung or ""),
			"luc": get_datetime(x.luc).strftime("%H:%M %d/%m")} for x in reversed(tin)])
		cu = frappe.get_doc({"doctype": "File", "file_name": ten_tep, "is_private": 1, "content": anh,
			"attached_to_doctype": don_huy.DT, "attached_to_name": ten})
		cu.flags.ignore_permissions = True
		cu.insert(ignore_permissions=True)
	return {"ma": cu.name, "ten": cu.file_name, "url": cu.file_url}


# ---------------------------------------------------------------- việc gợi ý trong khung chat

def viec_goi_y(ht):
	"""Việc máy tự thấy cho Sales ở khung chat: khách vừa xin huỷ mà đơn còn sống; khách vừa gửi số tài khoản mà
	đơn đã huỷ còn chờ hoàn. Đọc bằng luật, không gọi trợ lý."""
	from vagabond import don_huy, hop_thu_don

	tin = _tin_khach(ht, add_days(now_datetime(), -1), 5)
	if not tin:
		return []
	ds = [x for x in frappe.get_all(DT_DON, filters={"hoi_thoai": ["in", _cac_ht(ht)], "trang_thai": "Đã lên đơn", "gui_luc": [">=", add_days(now_datetime(), -30)]},
		fields=["name", "ma_don", "gui_luc", "huy_luc", "phieu_dat"], order_by="gui_luc desc", limit_page_length=10) if cua_don.la_ma(x.ma_don)]
	if not ds:
		return []
	huy = {x.name for x in ds if hop_thu_don.da_huy(x)}
	ra = []
	xin = next((x for x in tin if t.y_huy(x.chu)), None)
	if xin:
		song = [x for x in ds if x.name not in huy and get_datetime(x.gui_luc) <= get_datetime(xin.luc)]
		vd = {v.pancake_id: v.trang_thai for v in frappe.get_all("Van Don", filters={"pancake_id": ["in", [x.ma_don for x in song] or [""]]}, fields=["pancake_id", "trang_thai"])}
		song = [x for x in song if vd.get(x.ma_don) != "Đã giao"]
		if song:
			ra.append({"ma": "huy_don", "don": song[0].ma_don, "chu": "Huỷ đơn " + song[0].ma_don, "phu": "Khách xin huỷ: bấm để xem máy sẽ làm gì rồi mới huỷ."})
	cho = frappe.get_all(don_huy.DT, filters={"ma_don": ["in", [x.ma_don for x in ds if x.name in huy] or [""]], "trang_thai": don_huy.CHO_HOAN, "da_nhan": [">", 0], "ck_xong": 0},
		pluck="ma_don", order_by="huy_luc desc", limit_page_length=1)
	if cho and t.doc_tai_khoan(tin, _tra_nh()):
		ra.append({"ma": "hoan_don", "don": cho[0], "chu": "Hoàn tiền " + cho[0], "phu": "Khách đã gửi số tài khoản: hồ sơ hoàn tiền điền sẵn, đọc lại rồi gửi Kế toán."})
	return ra
