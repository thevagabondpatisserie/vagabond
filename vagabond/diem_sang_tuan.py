# -*- coding: utf-8 -*-
"""Điểm sáng trong tuần trên màn Hôm nay của giám đốc: phần chạm Frappe. Chỉ ĐỌC.

Anh Việt 30/12/2026: mỗi thứ Sáu máy tự nhìn lại tuần, vẽ cùng nét bút với tranh Vào ca, Ra ca. Tính lại
mỗi sáng 05:20 vì hoá đơn, phiếu giao của tuần đó còn được ghi thêm vài ngày. Kết quả giữ trong cơ sở dữ
liệu như bon_so_lai (bộ nhớ đệm có thể bị xoá bất cứ lúc nào), dưới chủ riêng NOI_LUU. Quyền kiểm ở
hom_nay_gd.tong_hop. Câu khen của khách đọc thẳng lúc mở màn, không chép vào kết quả: khách sửa hay gỡ
thì màn đổi theo.

Khách sỉ, khách lẻ cùng tính. Chat riêng của từng người (chu_rieng) không bao giờ được đếm.
"""

import json

import frappe
from frappe.utils import add_days, cint, flt, get_datetime, now_datetime, nowdate

from vagabond import diem_sang_tuan_thuan as T

KHOA = "vgb_diem_sang_tuan"
NOI_LUU = "__vgb_diem_sang_tuan"
CU_GIO = 26
KHEN_NGAN = 12  # bong bóng nhỏ, câu ngắn như "Bánh siêu ngon" cũng hợp
DIEU_KIEN = """s.docstatus=1 and s.posting_date between %(tu)s and %(den)s and coalesce(s.vgb_tam_tinh,0)=0
	and coalesce(s.vgb_huy,0)=0 and coalesce(s.vgb_pt_thanh_toan,'')!=%(tang)s"""
KHACH = "coalesce(nullif(s.vgb_khach_no,''), s.customer)"


def _ts(tu, den, chi=None):
	from vagabond import hang_tang
	return {"tu": str(tu), "den": str(den), "tang": hang_tang.PT_TANG, "hd": tuple(chi or ()) or ("",)}


def hoa_don(tu, den, chi_hd=None):
	"""[(ngày, tiền sau thuế)] từng hoá đơn đã ghi sổ; tờ trả hàng mang số âm. chi_hd: chỉ đọc các tờ này (ca kiểm)."""
	return [(str(n), flt(t)) for n, t in frappe.db.sql("select s.posting_date, s.base_grand_total from `tabSales Invoice` s where "
		+ DIEU_KIEN + ("" if chi_hd is None else " and s.name in %(hd)s"), _ts(tu, den, chi_hd))]


def khach_mua(tu, den, chi_hd=None):
	"""(số khách có hồ sơ đã mua, trong đó từng mua trước kỳ). Khách lẻ dùng chung một hồ sơ nên không đếm."""
	from vagabond.ban_hang import KHACH_LE
	loc = "" if chi_hd is None else " and s.name in %(hd)s"
	ds = [r[0] for r in frappe.db.sql("select distinct " + KHACH + " from `tabSales Invoice` s where " + DIEU_KIEN + " and s.is_return=0" + loc, _ts(tu, den, chi_hd))]
	ds = [k for k in ds if k and not k.startswith(KHACH_LE) and k != "Khách bán lẻ"]
	quen, dau = set(), str(add_days(tu, -1))
	for i in range(0, len(ds), 500):
		khuc = tuple(ds[i:i + 500])
		# Hai câu thay cho một câu coalesce: mỗi câu dùng được chỉ mục của cột mình.
		for cot in ("vgb_khach_no", "customer"):
			ts = dict(_ts("2000-01-01", dau, chi_hd), kh=khuc)
			quen |= {r[0] for r in frappe.db.sql("select distinct " + KHACH + " from `tabSales Invoice` s where s." + cot + " in %(kh)s and "
				+ DIEU_KIEN + " and s.is_return=0" + loc, ts)} & set(khuc)
	return len(ds), len(quen)


def khong_phai_banh(chi=None):
	from vagabond.goi_mon_ban import NHOM_NUOC
	loc = {"item_group": ["in", list(NHOM_NUOC)]}
	if chi is not None:
		loc["name"] = ["in", chi or ["__khong__"]]
	return set(frappe.get_all("Item", filters=loc, pluck="name", limit_page_length=0))


def danh_gia(tu, den, chi=None):
	"""(số đánh giá, số 5 sao, số đã trả lời) khách viết trên Google trong kỳ."""
	from vagabond import danh_gia_google as G
	loc = {"tao_luc": ["between", [str(tu) + " 00:00:00", str(den) + " 23:59:59"]], "trang_thai": ["!=", G.T.GO]}
	if chi is not None:
		loc["name"] = ["in", chi or ["__khong__"]]
	ds = frappe.get_all(G.DT, filters=loc, fields=["sao", "tra_loi"], limit_page_length=0)
	return len(ds), sum(1 for d in ds if cint(d.sao) == 5), sum(1 for d in ds if (d.tra_loi or "").strip())


def giao_xong(tu, den, chi=None):
	"""{ngày: số đơn đã trao tận tay}. Không tính khách tự lấy, chuyển kho."""
	r = frappe.db.sql("""select date(coalesce(giao_luc, ngay_giao)) n, count(*) from `tabVan Don` where trang_thai='Đã giao'
		and coalesce(la_dieu_chuyen,0)=0 and coalesce(kenh,'')!='Khách tự lấy' and coalesce(cach_nhan,'')!='Tự lấy'
		and coalesce(giao_luc, ngay_giao) between %(a)s and %(b)s""" + ("" if chi is None else " and name in %(ten)s") + " group by n",
		{"a": str(tu) + " 00:00:00", "b": str(den) + " 23:59:59", "ten": tuple(chi or ()) or ("",)})
	return {str(n): cint(s) for n, s in r}


def tin_sales(tu, den, chi=None):
	"""Số tin người của Sales đã gửi khách trong Madeleine. chu_rieng là chat riêng của một người: bỏ hẳn."""
	return cint(frappe.db.sql("""select count(*) from `tabVagabond Tin Nhan` where chieu='Ra' and nguon='Sales' and trang_thai in ('Đã gửi','Đã nhận')
		and coalesce(chu_rieng,'')='' and luc between %(a)s and %(b)s""" + ("" if chi is None else " and name in %(ten)s"),
		{"a": str(tu) + " 00:00:00", "b": str(den) + " 23:59:59", "ten": tuple(chi or ()) or ("",)})[0][0])


def viec_ca(tu, den, chi=None):
	from vagabond import cong_viec
	r = frappe.db.sql("select bo_phan, sum(trang_thai in %(x)s), count(*) from `tab" + cong_viec.DT + "` where ngay between %(a)s and %(b)s"
		+ ("" if chi is None else " and name in %(ten)s") + " group by bo_phan",
		{"a": str(tu), "b": str(den), "x": (cong_viec.XONG, cong_viec.XONG_MUON), "ten": tuple(chi or ()) or ("",)})
	return [{"bo_phan": (b or "").rsplit(" - ", 1)[0].strip(), "xong": cint(x), "tong": cint(t)} for b, x, t in r]


def tinh(hom=None, pv=None):
	"""Số của tuần trọn gần nhất. None khi tuần đó không bán được gì.
	pv (ca kiểm): {hd, mon, dg, giao, tin, viec: [tên bản ghi]}, chỉ đọc đúng các bản ghi này; nguồn nào không kê thì coi như rỗng."""
	from vagabond import bon_so_lai
	c = (lambda k: None) if pv is None else (lambda k: list(pv.get(k) or []))
	tu, den = T.khoang(hom or nowdate())
	tu0, den0 = T.truoc(tu)
	khach, quen = khach_mua(tu, den, c("hd"))
	gg, sao, tra_loi = danh_gia(tu, den, c("dg"))
	return T.dung(tu, den, {
		"hd": hoa_don(tu, den, c("hd")), "hd_cu": hoa_don(tu0, den0, c("hd")),
		"banh": T.banh_tang(bon_so_lai.dong_ban(tu, den, c("hd")), bon_so_lai.dong_ban(tu0, den0, c("hd")), khong_phai_banh(c("mon"))),
		"khach": khach, "quen": quen, "khach_cu": khach_mua(tu0, den0, c("hd"))[0],
		"gg": gg, "sao": sao, "gg_tra_loi": tra_loi, "sao_cu": danh_gia(tu0, den0, c("dg"))[1],
		"giao": giao_xong(tu, den, c("giao")), "giao_cu": sum(giao_xong(tu0, den0, c("giao")).values()),
		"tin": tin_sales(tu, den, c("tin")), "tin_cu": tin_sales(tu0, den0, c("tin")), "viec": viec_ca(tu, den, c("viec"))})


def tinh_va_luu(hom=None, pv=None, noi=NOI_LUU):
	"""Lịch 05:20 mỗi sáng, và lượt nền khi mở màn mà số đã cũ. Ba tham số chỉ ca kiểm dùng: ngày, bản ghi được đọc, chỗ lưu riêng."""
	hom = hom or nowdate()
	kq = {"luc": str(now_datetime())[:16], "den": str(T.khoang(hom)[1]), "d": tinh(hom, pv)}
	frappe.db.set_default(KHOA, json.dumps(kq, ensure_ascii=False), parent=noi)
	return kq


def _doc(noi=NOI_LUU):
	r = frappe.db.sql("select defvalue from `tabDefaultValue` where parent=%s and defkey=%s order by creation desc limit 1", (noi, KHOA))
	return json.loads(r[0][0]) if r and r[0][0] else None


def khen(tu, den, chi=None):
	"""Một câu khách khen trong tuần, đọc thẳng nên khách gỡ hay sửa thì câu trên màn đổi theo. Không trả tên khách."""
	from vagabond import danh_gia_google as G
	loc = {"sao": 5, "trang_thai": ["!=", G.T.GO], "noi_dung": ["!=", ""], "tao_luc": ["between", [str(tu) + " 00:00:00", str(den) + " 23:59:59"]]}
	if chi is not None:
		loc["name"] = ["in", chi or ["__khong__"]]
	d = G.T.chon_khen(frappe.get_all(G.DT, filters=loc, fields=["khoa", "noi_dung", "tao_luc", "ten_dia_diem"], limit_page_length=0), str(den), KHEN_NGAN)
	return d["cau"] if d else ""


def cho_man():
	"""Khối cho màn Hôm nay của giám đốc: None khi tuần đó không có gì để kể."""
	kq = _doc()
	den = str(T.khoang(nowdate())[1])
	if not kq or kq["den"] != den or (now_datetime() - get_datetime(kq["luc"])).total_seconds() > CU_GIO * 3600:
		frappe.enqueue("vagabond.diem_sang_tuan.tinh_va_luu", queue="long", job_id="vgb-diem-sang-tuan", deduplicate=True)
	if not kq:
		return {"dang_tinh": 1}
	if not kq["d"]:
		return None
	return dict(kq["d"], luc=kq["luc"], khen=khen(kq["d"]["tu"], kq["d"]["den"]))


def gui_nhom():
	"""Lịch thứ Sáu 08:00: Điểm sáng trong tuần vào nhóm Zalo Ban giám đốc (anh Việt 30/12/2026). Mỗi tuần một tin,
	tuần không bán gì thì không gửi. Lượt 05:20 chưa chạy được thì tính lại ngay, không gửi số tuần cũ."""
	from vagabond import kenh_zalo, lien_ket_app
	try:
		den = str(T.khoang(nowdate())[1])
		kq = _doc()
		if not kq or kq["den"] != den:
			kq = tinh_va_luu()
		if not kq["d"]:
			return
		tieu_de, dong = T.soan_nhom(kq["d"], khen(kq["d"]["tu"], kq["d"]["den"]))
		kenh_zalo.bao_hoac_ghi_loi("ban_tin", "ban_hang", tieu_de, dong, link=lien_ket_app.link("/hom-nay-giam-doc"),
			khoa="diem-sang-tuan:" + den, ma_tin="bgd_diem_sang_tuan")
	except Exception:
		frappe.log_error(frappe.get_traceback(), "Vagabond: tin Điểm sáng trong tuần")
