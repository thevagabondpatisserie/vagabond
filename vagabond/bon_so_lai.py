# -*- coding: utf-8 -*-
"""v1046 Bốn số lãi trên màn Hôm nay của giám đốc: phần chạm Frappe. Chỉ ĐỌC sổ.

Máy tính lại mỗi sáng 05:10 rồi ghi vào cơ sở dữ liệu, để màn mở ngay. Chưa có số hoặc cũ quá một
ngày thì lần mở màn xếp một lượt tính nền. v1062: trước đó chỉ giữ trong bộ nhớ đệm, mà đệm bị xoá
bất cứ lúc nào (26/12/2026 lượt 05:12 đã chạy, 05:35 mở màn không còn số). Kết quả có số tiền nên
ghi dưới chủ riêng NOI_LUU, không dưới __default hay __global (hai chủ đó đi theo mọi phiên đăng
nhập); quyền kiểm ở cho_man, từng số một.

Nguồn số, không tự tính lại cái đã có:
  * giá vốn: công thức của màn Giá vốn tạm tính (gia_von_tam). Không lấy giá vốn sổ kho vì còn
    hoá đơn chờ trừ kho, sổ kho đang thiếu giá vốn;
  * phí sàn, quảng cáo trên sàn: Vagabond Grab Lai Ngay (màn Lãi và quảng cáo Food App);
  * lương, doanh thu tháng, tiền, dòng tiền: tai_chinh.
"""

import json
from datetime import timedelta

import frappe
from frappe.utils import flt, getdate, now_datetime, nowdate

from vagabond import bon_so_lai_thuan as T

KHOA = "vgb_bon_so_lai"
NOI_LUU = "__vgb_bon_so_lai"
CU_GIO = 26
# Không phải món bán có công thức: dịch vụ, phụ kiện mua về, tiệc và khoá học tính lãi ở nơi khác.
NHOM_BO = ("Phụ kiện cho bánh", "Dịch vụ Bán hàng", "Event - Catering", "Khoá học Sonneto")
# Sổ cái: tiền gửi thấu chi và tài khoản vay nhận phần âm cuối kỳ (Kế toán chốt 09/12/2026).
TK_THAU_CHI, TK_VAY = "11213", "3411"


def khoang(hom=None):
	"""28 ngày đã trọn, tới hết hôm qua."""
	den = getdate(hom or nowdate()) - timedelta(days=1)
	return den - timedelta(days=T.SO_NGAY - 1), den


def dong_ban(tu, den, chi_hd=None):
	"""Dòng món trên hoá đơn đã ghi sổ. chi_hd: chỉ đọc các hoá đơn này (ca kiểm)."""
	from vagabond import hang_tang
	ts = {"tu": str(tu), "den": str(den), "tang": hang_tang.PT_TANG, "bo": NHOM_BO}
	them = ""
	if chi_hd is not None:
		them, ts["hd"] = " and s.name in %(hd)s", tuple(chi_hd) or ("",)
	return frappe.db.sql("""select s.name hd, s.custom_nguon nguon, i.item_code ma, i.item_name ten,
			i.stock_qty sl, i.base_net_amount tien
		from `tabSales Invoice Item` i join `tabSales Invoice` s on s.name=i.parent
		where s.docstatus=1 and s.posting_date between %(tu)s and %(den)s
		and coalesce(s.vgb_tam_tinh,0)=0 and coalesce(s.vgb_huy,0)=0
		and coalesce(s.vgb_pt_thanh_toan,'')!=%(tang)s and coalesce(i.item_group,'') not in %(bo)s"""
		+ them + " order by s.posting_date, s.name, i.idx", ts, as_dict=1)


def gia_von():
	from vagabond import don_du_lieu, gia_von_tam
	_tp, ma_bom, _gia_la, ket, _ten, _mo = gia_von_tam._doc()
	return T.gia_von_ma(ket, ma_bom, (don_du_lieu.MA_NUOC,))


def phi_san(tu, den):
	"""{sàn: {phi, qc, khach_tra, he_so_thue, do_phu}}. Ngày thiếu báo cáo bỏ cả phí lẫn doanh thu."""
	from vagabond import grab_lai, grab_lai_thuan
	hd, truoc = {}, {}
	for k, ngay, co, tr in frappe.db.sql("""select custom_nguon, posting_date, sum(base_grand_total), sum(base_net_total)
		from `tabSales Invoice` where docstatus=1 and posting_date between %s and %s and custom_nguon in %s
		and coalesce(vgb_tam_tinh,0)=0 and coalesce(vgb_huy,0)=0 group by custom_nguon, posting_date""", (str(tu), str(den), T.SAN)):
		hd.setdefault(k, {})[str(ngay)] = flt(co)
		truoc[k] = truoc.get(k, 0.0) + flt(tr)
	ra, bao_cao = {}, {}
	for r in frappe.get_all(grab_lai.DT, filters={"ngay": ["between", [str(tu), str(den)]], "trang_thai": ["!=", grab_lai_thuan.TT_THIEU]},
			fields=["kenh", "ngay", "doanh_thu", "giam_gia", "phi_san", "qc_cp", "qc_cp_thue"], limit_page_length=0):
		o = ra.setdefault(r.kenh, {"phi": 0.0, "qc": 0.0, "khach_tra": 0.0})
		o["phi"] += flt(r.phi_san)
		o["qc"] += flt(r.qc_cp) + flt(r.qc_cp_thue)
		tra = flt(r.doanh_thu) - flt(r.giam_gia)
		o["khach_tra"] += tra
		bc = bao_cao.setdefault(r.kenh, {})
		bc[str(r.ngay)] = bc.get(str(r.ngay), 0.0) + tra
	for k, o in ra.items():
		co = hd.get(k) or {}
		o["he_so_thue"] = sum(co.values()) / truoc[k] if truoc.get(k, 0) > 0 else 1.0
		o["do_phu"] = T.phu_phi(co, bao_cao[k])
	return ra


def luong_ba_thang(hom=None):
	from vagabond import tai_chinh as tc
	hn = getdate(hom or nowdate())
	t, ra = "%04d-%02d" % (hn.year, hn.month), []
	for _i in range(3):
		t = tc.thang_truoc(t)
		k = tc.ky_lai_lo(t, hn)
		ra.append({"thang": t, "luong": k["nhan_vien"], "ncc": k["luong_ncc"], "doanh_thu": k["doanh_thu_thuan"]})
	return ra


def no_rong_thau_chi():
	"""Đang nợ thấu chi bao nhiêu, theo sổ cái. Số âm là đã trả hết nợ và tài khoản còn tiền. Cuối kỳ Kế toán chuyển phần âm của 11213 sang 3411,
	nên cộng cả dòng 3411 nằm chung chứng từ với 11213; vay khác trên 3411 không dính vào."""
	r = frappe.db.sql("""select coalesce(sum(g.credit-g.debit),0) from `tabGL Entry` g join `tabAccount` a on a.name=g.account
		where g.is_cancelled=0 and (a.account_number like %(tc)s or (a.account_number like %(vay)s and exists (
			select 1 from `tabGL Entry` x join `tabAccount` b on b.name=x.account
			where x.is_cancelled=0 and x.voucher_type=g.voucher_type and x.voucher_no=g.voucher_no and b.account_number like %(tc)s)))""",
		{"tc": TK_THAU_CHI + "%", "vay": TK_VAY + "%"})
	return flt(r[0][0])


def _tk_thau_chi():
	"""Bank Account gắn với tài khoản sổ cái thấu chi."""
	return frappe.db.sql_list("""select b.name from `tabBank Account` b join `tabAccount` a on a.name=b.account
		where a.account_number like %s""", (TK_THAU_CHI + "%",))


def chi_thau_chi_ngoai_sao_ke(tu, den, tk):
	"""Khoản chi từ thấu chi chỉ có trên sổ cái. Từ ngày sao kê của tài khoản này về app thì dòng tiền
	đã đếm rồi, nên chỉ lấy các ngày trước đó. Bỏ chứng từ chuyển sang tài khoản tiền khác hay 3411."""
	dau = frappe.db.sql("select min(date) from `tabBank Transaction` where docstatus=1 and bank_account in %s",
		(tuple(tk),))[0][0] if tk else None
	if dau:
		den = min(getdate(den), getdate(dau) - timedelta(days=1))
	if getdate(den) < getdate(tu):
		return 0.0
	r = frappe.db.sql("""select coalesce(sum(g.credit),0) from `tabGL Entry` g join `tabAccount` a on a.name=g.account
		where g.is_cancelled=0 and a.account_number like %(tc)s and g.posting_date between %(tu)s and %(den)s
		and not exists (select 1 from `tabGL Entry` x join `tabAccount` b on b.name=x.account
			where x.is_cancelled=0 and x.voucher_type=g.voucher_type and x.voucher_no=g.voucher_no and x.debit>0
			and (b.account_number like '111%%' or b.account_number like '112%%' or b.account_number like %(vay)s))""",
		{"tc": TK_THAU_CHI + "%", "vay": TK_VAY + "%", "tu": str(tu), "den": str(den)})
	return flt(r[0][0])


def tien_du_chi(tu, den):
	from vagabond import tai_chinh as tc
	tk = _tk_thau_chi()
	# Tài khoản thấu chi để riêng, đọc theo sổ cái: đang nợ thì vào nợ, trả hết còn dư thì vào tiền.
	# Cộng thẳng số dư sao kê của nó vào tiền là trừ nợ hai lần.
	dong = [d for d in tc._tinh_tien()["dong"] if d.get("bank_account") not in tk]
	t = tc.tong_tien(dong)
	rong = no_rong_thau_chi()
	tien = t["tong"] if any(d.get("so_du") is not None for d in dong) else None
	if rong < 0:
		tien = flt(tien) - rong
	return {"tien": tien, "chua_chot": t["chua_chot"], "loi": t["loi"], "no": max(0.0, rong), "so_ngay": T.SO_NGAY,
		"chi": flt(tc.dong_tien_khoang(tu, den)["ra"]) + chi_thau_chi_ngoai_sao_ke(tu, den, tk)}


def _an_toan(ma, ham):
	"""Một số hỏng chỉ mình nó ghi Chưa đọc được."""
	try:
		return ham()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "bon_so_lai: tính %s hỏng" % ma)
		return T.chua_doc(ma)


def tinh(hom=None):
	tu, den = khoang(hom)
	nho = {}

	def ban():
		if "ban" not in nho:
			nho["ban"] = (dong_ban(tu, den), gia_von())
		return nho["ban"]
	return [
		_an_toan("mon", lambda: T.the_mon(*ban())),
		_an_toan("kenh", lambda: T.the_kenh(*(ban() + (phi_san(tu, den),)))),
		_an_toan("luong", lambda: T.the_luong(luong_ba_thang(hom))),
		_an_toan("tien", lambda: T.the_tien(tien_du_chi(tu, den))),
	]


def tinh_va_luu():
	"""Lịch 05:10 mỗi sáng, và lượt nền khi mở màn mà chưa có số."""
	kq = {"luc": str(now_datetime())[:16], "ds": tinh()}
	frappe.db.set_default(KHOA, json.dumps(kq, ensure_ascii=False), parent=NOI_LUU)
	return kq


def _doc():
	"""Kết quả lượt tính gần nhất, None khi chưa có. Đọc thẳng bảng, không qua đệm của defaults."""
	r = frappe.db.sql("select defvalue from `tabDefaultValue` where parent=%s and defkey=%s order by creation desc limit 1", (NOI_LUU, KHOA))
	return json.loads(r[0][0]) if r and r[0][0] else None


def _duoc_xem():
	"""Bốn số theo đúng quyền của màn mà nó mở ra."""
	from vagabond import gia_von_tam, grab_lai, tai_chinh
	vai = set(frappe.get_roles())
	ra = set()
	if vai & set(gia_von_tam.QUYEN_XEM):
		ra.add("mon")
	if vai & set(grab_lai.XEM):
		ra.add("kenh")
	if tai_chinh.co_quyen():
		ra |= {"luong", "tien"}
	return ra


def cho_man():
	"""Khối Bốn số lãi cho màn Hôm nay của giám đốc. None khi người xem không có quyền số nào."""
	duoc = _duoc_xem()
	if not duoc:
		return None
	kq = _doc()
	cu = not kq or (now_datetime() - frappe.utils.get_datetime(kq["luc"])).total_seconds() > CU_GIO * 3600
	if cu:
		frappe.enqueue("vagabond.bon_so_lai.tinh_va_luu", queue="long", job_id="vgb-bon-so-lai", deduplicate=True)
	if not kq:
		return {"dang_tinh": 1, "luc": "", "ds": []}
	return {"dang_tinh": 0, "luc": kq["luc"], "ds": [d for d in kq["ds"] if d["ma"] in duoc]}
