"""Hộ chiếu bánh, Le Passeport Vagabond (v1219, #760 mục 2): phần chạm hệ thống. Phần quyết định ở ho_chieu_thuan.

Khai ở phiếu Chương trình khuyến mãi, mục Hộ chiếu bánh. Mỗi chương trình là MỘT mốc (ví dụ đủ 3 loại bánh thì có một món quà); muốn ba
mốc thì ba chương trình. Ba nấc Tắt, Mô phỏng, Tự chạy, cùng ngân sách, đối chứng, sổ quyền và ví với Quà trên mã QR (qua_qr).

  1. Dấu đếm lại từ hoá đơn đã ghi sổ của khách, mọi kênh, trừ hàng trả. Không có sổ dấu nên không có gì để lệch.
  2. Đủ mốc thì quà vào thẳng Ví của khách, không ai bấm. Khoá hồ sơ khách rồi khoá chương trình, nên hai lượt cùng lúc ra một quà.
  3. Trả bánh làm thiếu dấu: quà chưa dùng bị thu hồi, quà đã dùng thì ghi ngoại lệ (qua_qr.soat).

Chỉ cấp cho khách đã đăng nhập trang Thành viên bằng OTP và số đó ra đúng một hồ sơ. Không tự gộp hồ sơ."""

import frappe
from frappe.utils import add_days, cint, flt, getdate, now_datetime, nowdate

from vagabond import ho_chieu_thuan as T
from vagabond import qua_qr as Q
from vagabond import qua_qr_thuan as QT

SO_NGAY_XET = 3  # hoá đơn đổi trong bấy nhiêu ngày thì xét lại khách đó, nên lượt quét hỏng vài lần vẫn tự bù


def _cac_ct():
	"""Tên các chương trình hộ chiếu đang mở, mốc nhỏ trước."""
	loc = {"bat": 1, "hc_che_do": ["in", ["Mo phong", "Tu chay"]], "cach_thuc": "Tang mon", "cach_ma": "Ma dung mot lan"}
	if Q._chi() is not None:
		loc["name"] = ["in", list(Q._chi()) or [""]]
	return frappe.get_all(Q.KM, filters=loc, pluck="name", order_by="hc_moc asc, name asc", limit_page_length=0)


def _dong_ban(khach, km):
	"""Dòng bánh thuộc bộ sưu tập trên hoá đơn đã ghi sổ của khách, từ ngày bắt đầu đếm. Hoá đơn trả hàng có số lượng âm."""
	from vagabond.ghi_so_dieu_kien import HANG_TANG
	from vagabond.khuyen_mai import NGUON_KHONG_GIAM_HANG
	from vagabond.lai_khach import sql_hoan_tien

	nhom = T.dong(km.get("hc_nhom"))
	if not khach or not nhom:
		return []
	# g là hoá đơn gốc: nguồn, cách trả tiền, ngày của hoá đơn trả đều xét theo hoá đơn gốc. Hoàn một phần tiền thì khách giữ bánh.
	return frappe.db.sql("""select g.name hd, i.item_code ma, it.item_name ten, it.image anh, if(""" + sql_hoan_tien("s", "g") + """, 0, i.stock_qty) sl,
			i.base_net_amount tien, s.posting_date ngay
		from `tabSales Invoice` s join `tabSales Invoice Item` i on i.parent = s.name join `tabItem` it on it.name = i.item_code
		join `tabSales Invoice` g on g.name = if(s.is_return = 1, ifnull(s.return_against, s.name), s.name)
		where s.customer = %(kh)s and s.docstatus = 1 and ifnull(s.vgb_huy, 0) = 0 and it.item_group in %(nhom)s
			and g.posting_date >= %(tu)s and ifnull(g.custom_nguon, '') not in %(bo)s and ifnull(g.vgb_pt_thanh_toan, '') != %(tang)s""",
		{"kh": khach, "nhom": tuple(nhom), "tu": getdate(km.get("hc_tu_ngay") or nowdate()), "bo": tuple(NGUON_KHONG_GIAM_HANG), "tang": HANG_TANG}, as_dict=True)


def _qua_tai_quay(ds_hd):
	"""{(hoá đơn, món): số được tặng} của các hoá đơn quầy. Đơn đặt không tính ở đây: món quà của nó đã là dòng 0 đ.
	Đọc món ĐÃ tặng ghi ở từng lượt dùng. Lượt cũ, trước khi có ô đó, thì suy theo chương trình."""
	if not ds_hd:
		return {}
	ra, cu = {}, []
	for r in frappe.db.sql("""select name, hoa_don, mon_qua from `tabVagabond CTKM Su Dung`
			where hoa_don in %(hd)s and ifnull(don, '') = '' and ifnull(da_tra, 0) = 0""", {"hd": tuple(ds_hd)}, as_dict=True):
		if not r.mon_qua:
			cu.append(r.name)
		for ma, sl in (frappe.parse_json(r.mon_qua) if r.mon_qua else {}).items():
			ra[(r.hoa_don, ma)] = ra.get((r.hoa_don, ma), 0) + flt(sl)
	for r in frappe.db.sql("""select u.hoa_don hd, m.item_code ma, sum(ifnull(nullif(m.so_luong, 0), 1) * greatest(1, ifnull(u.so_qua, 0) / b.bo)) sl
			from `tabVagabond CTKM Su Dung` u join `tabVagabond CTKM` k on k.name = u.ctkm and k.cach_thuc in ('Tang mon', 'Mua X tang Y')
			join `tabVagabond CTKM Mon` m on m.parent = k.name and m.parenttype = 'Vagabond CTKM' and m.vai_tro != 'Dieu kien'
			join (select parent, sum(ifnull(nullif(so_luong, 0), 1)) bo from `tabVagabond CTKM Mon` where parenttype = 'Vagabond CTKM' and vai_tro != 'Dieu kien' group by parent) b
				on b.parent = k.name
			where u.name in %(cu)s group by u.hoa_don, m.item_code""", {"cu": tuple(cu)}, as_dict=True) if cu else []:
		ra[(r.hd, r.ma)] = ra.get((r.hd, r.ma), 0) + flt(r.sl)
	return ra


def dau(khach, km):
	ds = _dong_ban(khach, km)
	return T.cac_dau(ds, _qua_tai_quay({r.hd for r in ds}))


def con_dat(don):
	"""Khách còn đủ dấu cho mốc đã thưởng không. qua_qr hỏi hàm này thay cho đơn gốc."""
	ctkm, khach = T.tach_khoa(don)
	if not frappe.db.exists(Q.KM, ctkm):
		return False
	km = frappe.db.get_value(Q.KM, ctkm, ["hc_moc", "hc_nhom", "hc_tu_ngay"], as_dict=True)
	return len(dau(khach, km)) >= cint(km.hc_moc)


def cac_so_da_xac_minh():
	"""Số điện thoại (dạng nội địa) có phiên Thành viên còn hạn: khách đã tự xác minh số bằng mã OTP."""
	from vagabond.thanh_vien import sdt_chuan

	return {sdt_chuan(s) for s in frappe.get_all("Vagabond Phien Khach", filters={"het_han": [">", now_datetime()]}, pluck="sdt", limit_page_length=0)}


def _doi_chung(khach, km):
	# Một khoá chung cho mọi mốc: khách đối chứng không thấy hộ chiếu ở bất kỳ mốc nào.
	return QT.la_doi_chung("ho-chieu", khach, km.get("qr_doi_chung"))


def xet(khach):
	"""Cấp quà của mọi mốc khách vừa đủ dấu. Nơi gọi đã biết khách xác minh số điện thoại. Gọi bao nhiêu lần cũng một quà mỗi mốc.
	Không tự commit. Trả các mã mới: [{ma, ten, uu_dai, han}]."""
	from vagabond.zalo_kich_ban import ngay_vn
	from vagabond import khuyen_mai as K
	from vagabond import thanh_vien as tv

	ct = _cac_ct()
	if not ct or not khach:
		return []
	kh = frappe.db.get_value("Customer", khach, ["disabled", "customer_name", "mobile_no"], as_dict=True)
	nd = tv.sdt_chuan((kh or {}).get("mobile_no"))
	# Số nằm ở nhiều hồ sơ thì chưa rõ là ai: không cấp, không tự gộp.
	if not nd or cint(kh.disabled) or K._la_sdt_nhan_vien(nd) or (tv._khach_cua_so(nd)[0] or {}).get("name") != khach:
		return []
	moi = []
	for ten in ct:
		km = K._doc_ctkm(ten)
		don = T.khoa(ten, khach)
		chay = km["hc_che_do"] == "Tu chay"
		if not T.nen_cap(frappe.db.get_value(Q.DT, {"don": don}, "trang_thai"), chay) or not K._hop_thoi_gian(km)[0]:
			continue
		if len(dau(khach, km)) < cint(km.get("hc_moc")):
			continue
		han = tv.han_ma_vi(km, tv._hom_nay(), None)
		mon = Q._mon(km)
		von = Q._von_phan(mon)
		tv.khoa_ho_so(khach)
		cu = frappe.db.get_value(Q.DT, {"don": don}, ["name", "trang_thai"], as_dict=True, for_update=True) or frappe._dict()
		if not han or not T.nen_cap(cu.trang_thai, chay) or not Q.con_ngan_sach(ten, km, von, chay):
			continue
		tt = QT.MO_PHONG if not chay else QT.DOI_CHUNG if _doi_chung(khach, km) else QT.DA_NHAN
		vc = ""
		if tt == QT.DA_NHAN:
			vc = Q.tao_ma(km, khach, nd, han, "Hộ chiếu bánh")
			moi.append({"ma": vc, "ten": km.get("ten") or "", "uu_dai": QT.cau_qua(mon), "han": ngay_vn(han)})
		luc = now_datetime()
		o = {"ctkm": ten, "ten_ctkm": km.get("ten"), "don": don, "trang_thai": tt, "luc": luc, "kiem_luc": luc, "nhan_luc": luc if vc else None,
			"cau_qua": QT.cau_qua(mon)[:140], "so_mon": sum(m["sl"] for m in mon), "gia_von_uoc": von, "muc_don": km.get("hc_moc"),
			"khach_goc": khach, "khach": khach if vc else None, "voucher": vc, "ngoai_le": ""}
		if cu.name:
			frappe.db.set_value(Q.DT, cu.name, o)
		else:
			import secrets

			frappe.get_doc(dict(o, doctype=Q.DT, ma=secrets.token_urlsafe(18))).insert(ignore_permissions=True)
	return moi


def xet_lai(khach):
	"""xet, ghi luôn. Thua khoá của lượt chạy cùng lúc thì làm lại từ đầu trên số mới, tối đa ba lần."""
	for lan in range(3):
		try:
			ra = xet(khach)
			frappe.db.commit()
			return ra
		except (frappe.QueryDeadlockError, frappe.DuplicateEntryError):
			frappe.db.rollback()
			frappe.clear_messages()
			if lan == 2:
				raise


def quet(chi=None):
	"""15 phút một lần: khách đã xác minh số mà có hoá đơn vừa đổi thì xét lại. chi: mã khách của ca kiểm."""
	from vagabond.thanh_vien import sdt_chuan

	if not _cac_ct():
		return 0
	so = cac_so_da_xac_minh()
	loc = {"nay": add_days(now_datetime(), -SO_NGAY_XET), "chi": tuple(chi or [""])}
	n = 0
	for r in frappe.db.sql("""select distinct s.customer kh, c.mobile_no so from `tabSales Invoice` s join `tabCustomer` c on c.name = s.customer
			where s.modified >= %(nay)s and s.docstatus = 1 and ifnull(c.mobile_no, '') != ''""" + (" and s.customer in %(chi)s" if chi is not None else ""), loc, as_dict=True):
		if sdt_chuan(r.so) in so:
			Q._an_toan(xet_lai, r.kh)
			n += 1
	return n


def cho_trang(khach):
	"""Khối Hộ chiếu trên Ví quà: {dau: [{ten, anh, ngay}], so_dau, moc: [{can, co, qua, xong}], cho}. cho 1 là có mốc đủ dấu chưa cấp. None là không có gì để hiện. Chỉ đọc."""
	from vagabond import khuyen_mai as K
	from vagabond.zalo_kich_ban import ngay_vn

	try:
		moc, gop = [], {}
		for ten in _cac_ct():
			km = K._doc_ctkm(ten)
			if km["hc_che_do"] != "Tu chay" or not K._hop_thoi_gian(km)[0] or _doi_chung(khach, km):
				continue
			ds = dau(khach, km)
			for d in ds:
				gop.setdefault(T.loai_banh(d["ten"])[1], {"ten": d["ten"], "anh": d["anh"], "ngay": ngay_vn(d["ngay"]), "xep": str(d["ngay"])})
			tt = frappe.db.get_value(Q.DT, {"don": T.khoa(ten, khach)}, "trang_thai")
			can = cint(km.get("hc_moc"))
			mon = Q._mon(km)
			xong = tt in (QT.DA_NHAN, QT.DA_DUNG, QT.HET_HAN)
			if not xong and not Q.con_ngan_sach(ten, km, Q._von_phan(mon), True, khoa=False):
				continue  # hết ngân sách thì không hứa mốc này với khách nữa
			moc.append({"can": can, "co": min(len(ds), can), "qua": QT.cau_qua(mon), "xong": 1 if xong else 0})
		if not moc:
			return None
		cac = sorted(gop.values(), key=lambda d: d.pop("xep"))
		return {"dau": cac[:60], "so_dau": len(cac), "moc": sorted(moc, key=lambda m: m["can"]), "cho": 1 if any(m["co"] >= m["can"] and not m["xong"] for m in moc) else 0}
	except Exception:
		frappe.log_error(title="Hộ chiếu bánh: chưa đọc được dấu của khách", message=frappe.get_traceback())
		return None
