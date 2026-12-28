# -*- coding: utf-8 -*-
"""v761 Form đặt bánh gửi khách tự điền, phần chạm hệ. Phần thuần ở form_khach_thuan.py.

Luồng:
1. Sales bấm Gửi form trong Chat tư vấn khách (tao_form): máy lưu một dòng Vagabond
   Form Khach (mã băm của link, hạn theo Cài đặt), huỷ form cũ còn chờ của hội thoại,
   gửi khách tin "Gửi form đặt bánh" kèm link /banh?f=<mã>.
2. Khách mở link (mo_form, không cần đăng nhập): trang đặt bánh bật chế độ form, điền
   sẵn bánh trong bản nháp thẻ Tạo đơn, tên, số và sổ địa chỉ của khách.
3. Khách gửi: đơn đi đúng don_hang.tao_don như đơn web (phí giao, tồn, mùa vụ, ưu đãi,
   biên nhận có mã QR). tao_don gọi ba móc ở đây: doc_form (thay địa chỉ trong sổ),
   chot_form (đánh dấu Đã gửi trong cùng giao dịch với bản ghi đơn web), sau_dat
   (ghi đơn vào hội thoại như Sales vừa lên đơn) hoặc tra_lai (Pancake từ chối).
4. v1146: form do Sales chọn sẵn bánh (khoa_gio) thì đơn vào hội thoại ở trạng thái Tạm và biên nhận chưa mời
   thanh toán (Vagabond Don Web, ô vgb_cho_xn). Sales bấm Xác nhận đơn thì hop_thu_don._het_tam mở thanh toán.
"""

import json
import re

import frappe
from frappe.rate_limiter import rate_limit
from frappe.utils import add_to_date, get_datetime, now_datetime

from vagabond import form_khach_thuan as F
from vagabond import hop_thu_khach as hop_thu

DT = "Vagabond Form Khach"


def cau_hinh(c=None):
	c = c or hop_thu.cd()
	return F.doc_cau_hinh(c.get("form_khach"))


def luu_tu_man(c, d):
	"""Màn Cài đặt trợ lý lưu mục Form đặt bánh gửi khách (gọi từ hop_thu_khach.luu_cai_dat)."""
	try:
		ch = F.chuan_cau_hinh_luu(d)
	except ValueError as e:
		frappe.throw(str(e), title="Chưa lưu được Form đặt bánh")
	c.form_khach = json.dumps(ch, ensure_ascii=False)


def _link(ma):
	from vagabond.link_ngan import DUONG_FORM
	from vagabond.ten_mien import link_gui_khach

	return link_gui_khach(DUONG_FORM) + "/" + ma


@frappe.whitelist(methods=["POST"])
def tao_form(ht=None, khoa_gui=None):
	"""Sales bấm Gửi form: tạo link riêng, gửi khách. Bấm lại cùng khoá (mạng chậm) thì
	cửa gửi trả tin đã có, không tạo link thứ hai."""
	hop_thu._kiem(ht)
	from vagabond import hop_thu_thuan as t
	from vagabond import tin_tu_dong
	from vagabond import trang_banh_vue

	if not trang_banh_vue.cong_tac_bat():
		frappe.throw("Form đặt bánh chạy trên trang đặt bánh bản mới. Bật \"Dùng trang đặt bánh bản mới\" "
			"trong Cài đặt Vagabond rồi gửi lại.", title="Chưa gửi được form")
	h = frappe.db.get_value(hop_thu.DT_HT, ht, ["name", "khach", "sdt", "ten_hien"], as_dict=True)
	if not h:
		frappe.throw("Không tìm thấy hội thoại.")
	khoa = "form:" + str(khoa_gui or frappe.generate_hash(length=12))[:50]
	if frappe.db.exists(hop_thu.DT_TIN, {"hoi_thoai": ht, "khoa_gui": khoa}):
		return {"ok": 1, "trung": 1}
	# Khoá hội thoại: hai lần bấm cùng lúc thì lượt sau thấy form của lượt trước và huỷ nó.
	frappe.db.sql("select name from `tab%s` where name = %%s for update" % hop_thu.DT_HT, ht)
	ch = cau_hinh()
	ma, ma_bam = F.tao_ma()
	while t.so_tai_khoan_trong(_link(ma)) or frappe.db.exists(DT, {"ma_bam": ma_bam}):
		ma, ma_bam = F.tao_ma()
	# Bánh, tên, số điền sẵn lấy từ bản nháp thẻ Tạo đơn đang dở (nếu có).
	from vagabond import hop_thu_don

	nhap = frappe.get_all(hop_thu_don.DT, filters={"hoi_thoai": ht, "trang_thai": "Nháp"}, fields=["name", "du_lieu"],
		order_by="modified desc", limit_page_length=1)
	p = {}
	if nhap:
		try:
			p = json.loads(nhap[0].du_lieu or "{}") or {}
		except ValueError:
			p = {}
	mon = [m for m in p.get("mon") or [] if isinstance(m, dict) and m.get("ma")]
	ten = _ten_mon([m["ma"] for m in mon])
	# BL-15 (kiểm thử Sales 11/12): món trang đặt bánh không đặt được thì báo Sales TRƯỚC khi gửi,
	# liệt kê đủ món, không để khách mở form thấy giỏ trống.
	# v1146 (anh Việt 28/12): Sales tư vấn và chọn bánh trong chat, khách không tự chọn bánh ở form.
	if not mon:
		frappe.throw("Chọn bánh trong thẻ Tạo đơn trước rồi bấm Gửi form. Khách điền phần còn lại như đặt trên web.",
			title="Chưa gửi được form")
	thieu = F.mon_ngoai_danh_muc(mon, _ma_dat_qua_form())
	if thieu:
		frappe.throw(F.chu_mon_ngoai([ten.get(x) or x for x in thieu]), title="Chưa gửi được form")
	# v1082: form là chữ khách thấy và thành tên hồ sơ, nên bỏ Anh, Chị của phiếu đặt.
	from vagabond import ten_goi

	dien = {"ten": ten_goi.bo(p.get("ten"), tin_tu_dong.xung_cua(ht)) or (h.ten_hien if h.khach else ""), "sdt": p.get("sdt") or h.sdt or "",
		"mon": [{"ma": m.get("ma"), "sl": m.get("sl"), "ten": ten.get(m["ma"]) or m["ma"]} for m in mon], "khoa_gio": 1}
	for cu in frappe.get_all(DT, filters={"hoi_thoai": ht, "trang_thai": F.TRANG_THAI_CHO}, pluck="name"):
		frappe.db.set_value(DT, cu, "trang_thai", F.TRANG_THAI_HUY, update_modified=True)
	het = add_to_date(now_datetime(), hours=ch["han_gio"])
	f = frappe.get_doc({"doctype": DT, "hoi_thoai": ht, "khach": h.khach or None, "sales": frappe.session.user,
		"trang_thai": F.TRANG_THAI_CHO, "het_han": het, "ma_bam": ma_bam, "nhap": nhap[0].name if nhap else None,
		"du_lieu": json.dumps(dien, ensure_ascii=False)}).insert(ignore_permissions=True)
	chu = tin_tu_dong.soan("form", ht, {"[Link form]": _link(ma), "[Hạn link]": F.chu_han(ch["han_gio"])})
	kq = hop_thu.gui_trong_khoa(ht, chu, "Sales", frappe.session.user, khoa)
	if not kq.get("ok"):
		frappe.db.rollback()
		frappe.throw(kq.get("loi") or "Kênh chưa nhận tin.", title="Chưa gửi được form")
	return {"ok": 1, "form": f.name, "het_han": str(het)}


def _ten_mon(ma):
	if not ma:
		return {}
	return {r.name: r.item_name for r in frappe.get_all("Item", filters={"name": ["in", list(ma)]},
		fields=["name", "item_name"], limit_page_length=0)}


def _ma_dat_qua_form():
	"""Mã món trang đặt bánh nhận vào giỏ của form: CÙNG nguồn trang đọc (bánh có sẵn hôm nay,
	tab Đặt bánh trước, đợt Đặc biệt tuần này, hàng mùa vụ còn hàng). None khi trang còn dùng
	danh mục tĩnh (bảng Bánh trên web chưa dùng): khi đó không chặn."""
	from vagabond import kiem_banh, mua_vu

	kb = kiem_banh.co_the_ban_hom_nay() or {}
	if not kb.get("chi_hien"):
		return None
	ma = F.ma_trong_nhom(kb.get("nhom")) | F.ma_trong_nhom((kb.get("dat_truoc") or {}).get("nhom")) \
		| F.ma_trong_nhom(kb.get("dac_biet"))
	mv = mua_vu.hang_theo_mua() or {}
	if mv.get("co"):
		ma |= {str(m["ma"]) for m in mv.get("mon") or [] if m.get("ma") and not m.get("het")}
	return ma


def _tim(ma, khoa=False):
	if not F.ma_hop_le(ma):
		return None
	if khoa:
		r = frappe.db.sql("select name from `tab%s` where ma_bam = %%s for update" % DT, F.bam(ma))
		return frappe.get_doc(DT, r[0][0]) if r else None
	ten = frappe.db.get_value(DT, {"ma_bam": F.bam(ma)}, "name")
	return frappe.get_doc(DT, ten) if ten else None


def _so_cua(khach):
	if not khach:
		return []
	from vagabond.hop_thu_don import so_dia_chi_cua

	return so_dia_chi_cua(khach)


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=30, seconds=60)
def mo_form(ma=None):
	"""Trang khách mở link form. Không cần đăng nhập: link riêng là chìa khoá."""
	f = _tim(ma)
	if not f:
		return {"ok": 0, "ly_do": "form_khong_co", "chu": F.LOI["form_khong_co"]}
	loi = F.loi_mo(f.trang_thai, get_datetime(f.het_han) if f.het_han else None, now_datetime())
	if loi:
		# v1146: khách đã gửi đơn thì cùng link mở thẳng biên nhận của đơn.
		den = _duong_bien_nhan(f) if loi == "form_da_gui" else ""
		return dict({"ok": 0, "ly_do": loi, "chu": F.LOI[loi]}, **({"den": den} if den else {}))
	if not f.mo_luc:
		frappe.db.set_value(DT, f.name, "mo_luc", now_datetime(), update_modified=False)
		frappe.db.commit()
	try:
		dien = json.loads(f.du_lieu or "{}") or {}
	except ValueError:
		dien = {}
	return dict(F.goi_mo(cau_hinh(), dien, _so_cua(f.khach), str(f.het_han)), ok=1)


def _duong_bien_nhan(f):
	"""Đường biên nhận (/banh/xong/<mã>) của đơn khách đã gửi qua form này, "" khi chưa ghi được vào hội thoại."""
	from vagabond import hop_thu_don

	# Chỉ lấy link của đúng đơn web này; chưa ghi được vào hội thoại thì dùng đường giữ lại cho nhịp ghi bù.
	if not f.don_web:
		return ""
	if f.nhap and don_web_cua(f.nhap, khoa=False) == f.don_web:
		link = frappe.db.get_value(hop_thu_don.DT, f.nhap, "link_tt")
	else:
		link = _dien(f.name).get("bien_nhan")
	m = re.search(r"/banh/xong/[A-Za-z0-9_-]{43}$", str(link or ""))
	return m.group(0) if m else ""


def _dien(ten):
	try:
		return json.loads(frappe.db.get_value(DT, ten, "du_lieu") or "{}") or {}
	except ValueError:
		return {}


def la_gio_khoa(ten):
	"""Form do Sales chọn sẵn bánh (v1146): đơn chờ Sales xác nhận rồi mới mời khách thanh toán."""
	return bool(_dien(ten).get("khoa_gio"))


# ---------------------------------------------------------------- móc trong don_hang.tao_don

def doc_form(don):
	"""Đầu tao_don: đơn có mã form thì thay địa chỉ chọn trong sổ bằng bản trong sổ và bỏ
	ô Sales đã ẩn. Trả (tên form hay None, mã lỗi hay None). Chỉ đọc."""
	ma = don.get("form")
	if not ma:
		return None, None
	f = _tim(ma)
	if not f:
		return None, "form_khong_co"
	ch = cau_hinh()
	F.bo_o_an(don, ch)
	ma_dc = str(don.pop("ma_dia_chi", None) or "").strip()
	ma_nn = str(don.pop("ma_nguoi_nhan", None) or "").strip()

	def _dong(ma):
		if not ma or not f.khach:
			return None
		return frappe.db.get_value(hop_thu.DT_DC, {"name": ma, "khach": f.khach},
			["name", "dia_chi", "lat", "lng", "nguoi_nhan", "sdt_nhan"], as_dict=True)

	dong = _dong(ma_dc)
	dong_nn = dong if ma_nn and ma_nn == ma_dc else _dong(ma_nn)
	loi = F.thay_dia_chi(don, dong, dong_nn)
	if dong and not don.get("tu_lay"):
		don["_so_dia_chi"] = {"ma_dia_chi": dong.name, "lat": dong.lat, "lng": dong.lng}
	return f.name, loi


def kiem_form(ten):
	"""Sau phép tìm trùng của tao_don (lần gửi lại cùng nonce nhận biên nhận cũ trước):
	form còn điền được không. Trả mã lỗi hay None. Chỉ đọc; phép quyết định ở chot_form."""
	f = frappe.db.get_value(DT, ten, ["trang_thai", "het_han"], as_dict=True)
	if not f:
		return "form_khong_co"
	return F.loi_mo(f.trang_thai, get_datetime(f.het_han) if f.het_han else None, now_datetime())


def chot_form(ten, ban_ghi):
	"""Trong khoá ghi của tao_don, ngay sau khi tạo bản ghi đơn web, trước commit: khoá dòng
	form, xét lại, đánh dấu Đã gửi. Hai lần gửi cùng lúc (hai thẻ trình duyệt) chỉ một đơn
	qua. Trả mã lỗi (tao_don rollback) hay None."""
	r = frappe.db.sql("select trang_thai, het_han from `tab%s` where name = %%s for update" % DT, ten, as_dict=True)
	if not r:
		return "form_khong_co"
	loi = F.loi_mo(r[0].trang_thai, get_datetime(r[0].het_han) if r[0].het_han else None, now_datetime())
	if loi:
		return loi
	frappe.db.set_value(DT, ten, {"trang_thai": F.TRANG_THAI_DA_GUI, "gui_luc": now_datetime(), "don_web": ban_ghi},
		update_modified=True)
	return None


def tra_lai(ten):
	"""Pancake từ chối đơn: form về Chờ khách điền để khách sửa rồi gửi lại."""
	try:
		frappe.db.set_value(DT, ten, {"trang_thai": F.TRANG_THAI_CHO, "gui_luc": None, "don_web": None})
		frappe.db.commit()
	except Exception:
		frappe.db.rollback()
		frappe.log_error(title="Form đặt bánh: chưa trả lại form", message=frappe.get_traceback())


def _cua_hang(snap, cu):
	"""Cửa hàng ghi trên đơn chat: khách tự lấy thì đúng điểm khách chọn; giao thì giữ cửa hàng
	Sales đã chọn ở bản nháp, chưa chọn thì điểm đầu. Đơn web vẫn tính phí từ điểm xuất hàng
	gần địa chỉ giao nhất (giao_hang.phi_giao)."""
	from vagabond import pickup

	ds = pickup.ds()
	if snap.get("tu_lay"):
		for x in ds:
			if x["ngan"] == snap.get("diem_lay_ten") or x.get("dia_chi") == snap.get("dia_chi"):
				return x["ma"]
	if cu.get("cua_hang") and pickup.hop_le(cu["cua_hang"], ds):
		return pickup.chuan_ma(cu["cua_hang"])
	return ds[0]["ma"] if ds else ""


def sau_dat(ten, ban_ghi, duong_dan, them=None):
	"""Sau khi Pancake nhận đơn web của form (hoặc chưa rõ): ghi đơn vào hội thoại như Sales
	vừa lên đơn (thẻ Tạo đơn, chip tiền, tab Thông tin, tin Xác nhận đơn), chuyển giai đoạn.
	Không bao giờ làm hỏng đơn của khách: lỗi chỉ ghi Error Log và báo Sales trong hội thoại."""
	try:
		_ghi_vao_hoi_thoai(ten, ban_ghi, duong_dan, them)
	except Exception:
		frappe.db.rollback()
		frappe.log_error(title="Form đặt bánh: chưa ghi đơn vào hội thoại", message=frappe.get_traceback())
		if duong_dan and la_gio_khoa(ten):
			# Giữ đường biên nhận cho nhịp ghi bù (quet_sot): máy không lưu mã biên nhận ở chỗ nào khác.
			frappe.db.set_value(DT, ten, "du_lieu", json.dumps(dict(_dien(ten), bien_nhan=duong_dan, so_dia_chi=them), ensure_ascii=False))
			frappe.db.commit()


def don_web_cua(nhap, khoa=True):
	"""Mã đơn web của một đơn ĐÃ LÊN trong hội thoại, "" khi còn là bản nháp hay không phải đơn web."""
	from vagabond import hop_thu_don

	r = frappe.db.get_value(hop_thu_don.DT, nhap, ["trang_thai", "du_lieu"], as_dict=True, for_update=khoa)
	if not r or r.trang_thai != "Đã lên đơn":
		return ""
	try:
		return str((json.loads(r.du_lieu or "{}") or {}).get("don_web") or "")
	except ValueError:
		return ""


def _ghi_vao_hoi_thoai(ten, ban_ghi, duong_dan, them):
	from vagabond import hop_thu_don
	from vagabond import thanh_toan_web_thuan as ttt
	from vagabond.ten_mien import link_khach

	# Khoá dòng form: lượt ghi đầu và nhịp ghi bù (quet_sot) không cùng ghi một đơn vào hội thoại hai lần.
	f = frappe.get_doc(DT, ten, for_update=True)
	if f.nhap and don_web_cua(f.nhap) == ban_ghi:
		return
	bg = frappe.get_doc("Vagabond Don Web", ban_ghi)
	cho = bg.get("vgb_cho_xn") == ttt.CHO_XN
	snap = json.loads(bg.snapshot or "{}")
	d = frappe.get_doc(hop_thu_don.DT, f.nhap) if f.nhap and frappe.db.exists(hop_thu_don.DT, f.nhap) else None
	if d and d.trang_thai != "Nháp":
		d = None
	cu = {}
	if d:
		try:
			cu = json.loads(d.du_lieu or "{}") or {}
		except ValueError:
			cu = {}
	p = F.vao_nhap(snap, cu, _cua_hang(snap, cu), bg.name, them)
	p["sales"] = p.get("sales") or f.sales or ""
	if not d:
		d = frappe.get_doc({"doctype": hop_thu_don.DT, "hoi_thoai": f.hoi_thoai, "trang_thai": "Nháp",
			"khach": f.khach or None})
	d.du_lieu = json.dumps(p, ensure_ascii=False)
	d.tong = ttt.so_tien_online(bg.as_dict(), snap)
	d.link_tt = link_khach(duong_dan) if duong_dan else ""
	d.gui_boi = f.sales
	d.tam = 1 if cho else 0
	d.sales = p["sales"] or None
	if d.is_new():
		d.insert(ignore_permissions=True)
	ma_don = bg.pancake_display_id or bg.name
	frappe.db.set_value(DT, ten, "nhap", d.name, update_modified=False)
	khac = F.khac_ban_nhap(cu, p) if cho else []
	hop_thu_don._gan_don(d, f.hoi_thoai, p, bg.pancake_id or "", ma_don,
		chu_noi_bo="Khách tự điền form và đã gửi đơn %s (đơn web %s), cần trả %s đ. %s%s" % (
			ma_don, bg.name, "{:,}".format(int(d.tong or 0)).replace(",", "."),
			"Sales kiểm lại rồi bấm Xác nhận đơn, khách mới được mời thanh toán." if cho
			else "Sales kiểm lại, sửa trên Pancake nếu cần.", (" Cần xem: " + "; ".join(khac) + ".") if khac else ""))
	# Trang biên nhận khách vừa thấy đã có mã QR, thẻ OnePay: hội thoại sang Thanh toán để nhịp
	# kiểm tiền 5 phút chuyển Đã nhận khi khách trả đủ. Sales vừa đổi giai đoạn tay thì không đè.
	# v1146: đơn chờ Sales xác nhận thì ở Lên đơn, tin Xác nhận đơn gửi đi mới sang Thanh toán.
	if not cho and frappe.db.get_value(hop_thu.DT_HT, f.hoi_thoai, "giai_doan") in ("Mới hỏi", "Tư vấn", "Lên đơn"):
		frappe.db.set_value(hop_thu.DT_HT, f.hoi_thoai, "giai_doan", "Thanh toán")
	frappe.db.commit()
	hop_thu.bao_man(f.hoi_thoai)


def quet_sot(cac_form=None):
	"""Nhịp 5 phút (thanh_toan_web.quet): đơn form đang chờ Sales xác nhận mà lần đầu chưa ghi được vào hội thoại
	thì ghi lại, nếu không Sales không có nút Xác nhận đơn và khách chờ mãi. Bỏ qua đơn vừa gửi trong 2 phút
	(lượt gửi đang chạy). `cac_form`: ca bench truyền đúng form của ca."""
	from vagabond import thanh_toan_web_thuan as ttt

	nay = now_datetime()
	loc = {"trang_thai": F.TRANG_THAI_DA_GUI, "don_web": ["is", "set"],
		"gui_luc": ["between", [add_to_date(nay, days=-3), add_to_date(nay, minutes=-2)]]}
	if cac_form is not None:
		loc["name"] = ["in", list(cac_form)]
	n = 0
	for f in frappe.get_all(DT, filters=loc, fields=["name", "don_web", "nhap"], limit_page_length=0):
		# Đối chiếu đúng mã đơn web: bản nháp có thể đã thành đơn Sales tự lên trước khi khách gửi (Codex #1141).
		if f.nhap and don_web_cua(f.nhap, khoa=False) == f.don_web:
			continue
		bg = frappe.db.get_value("Vagabond Don Web", f.don_web, ["vgb_cho_xn", "trang_thai"], as_dict=True)
		if not bg or bg.vgb_cho_xn != ttt.CHO_XN or bg.trang_thai == "Da huy":
			continue
		cu = _dien(f.name)
		sau_dat(f.name, f.don_web, cu.get("bien_nhan") or "", cu.get("so_dia_chi"))
		n += 1
	return n
