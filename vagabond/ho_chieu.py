"""Hộ chiếu bánh, Le Passeport Vagabond (v1219, #760 mục 2): phần chạm hệ thống. Phần quyết định ở ho_chieu_thuan.

Khai ở phiếu Chương trình khuyến mãi, mục Hộ chiếu bánh: mỗi dấu ứng với bao nhiêu tiền, đủ bao nhiêu dấu thì đổi quà. Đổi xong đi vòng
mới. Ba nấc Tắt, Mô phỏng, Tự chạy, cùng ngân sách, đối chứng, sổ quyền và ví với Quà trên mã QR (qua_qr).

  1. Dấu đếm lại từ hoá đơn đã ghi sổ của khách, mọi kênh, trừ hàng trả. Không có sổ dấu nên không có gì để lệch.
  2. Đủ dấu: phiếu khai một món thì quà vào thẳng Ví; từ hai món thì khách tự chọn một ở ngôi sao đích rồi quà mới vào Ví. Khoá hồ sơ khách rồi khoá chương trình, nên hai lượt cùng lúc ra một quà.
  3. Trả hàng làm thiếu dấu: quà chưa dùng bị thu hồi, quà đã dùng thì ghi ngoại lệ (qua_qr.soat).

Chỉ cấp cho khách đã đăng nhập trang Thành viên bằng OTP và số đó ra đúng một hồ sơ. Không tự gộp hồ sơ."""

import frappe
from frappe.rate_limiter import rate_limit
from frappe.utils import add_days, cint, flt, getdate, now_datetime, nowdate

from vagabond import ho_chieu_thuan as T
from vagabond import qua_qr as Q
from vagabond import qua_qr_thuan as QT

NGUON_QUAY = ("Tại chỗ", "Mang về", "QR tại bàn")  # bill quầy thu tiền trước, vài giờ sau mới ghi sổ

SO_NGAY_XET = 3  # hoá đơn đổi trong bấy nhiêu ngày thì xét lại khách đó, nên lượt quét hỏng vài lần vẫn tự bù


def _cac_ct():
	"""Tên các chương trình hộ chiếu đang mở, mốc nhỏ trước."""
	loc = {"bat": 1, "hc_che_do": ["in", ["Mo phong", "Tu chay"]], "cach_thuc": "Tang mon", "cach_ma": "Ma dung mot lan"}
	if Q._chi() is not None:
		loc["name"] = ["in", list(Q._chi()) or [""]]
	return frappe.get_all(Q.KM, filters=loc, pluck="name", order_by="hc_moc asc, name asc", limit_page_length=0)


def _hoa_don(khach, km):
	"""Tiền bánh còn lại của từng hoá đơn khách đã mua, từ ngày bắt đầu đếm: [{hd, ngay, tien}]. Không gồm phí giao, đã trừ giảm giá và tiền hoàn.
	Nguồn, cách trả tiền và ngày đều xét theo hoá đơn gốc."""
	from vagabond import phi_giao
	from vagabond.ghi_so_dieu_kien import HANG_TANG
	from vagabond.khuyen_mai import NGUON_KHONG_GIAM_HANG

	if not khach:
		return []
	return frappe.db.sql("""select g.name hd, g.posting_date ngay, sum(s.grand_total - ifnull((select sum(i.amount) from `tabSales Invoice Item` i
				where i.parent = s.name and i.item_code = %(phi)s), 0)) tien
		from `tabSales Invoice` g join `tabSales Invoice` s on s.name = g.name or (s.return_against = g.name and s.is_return = 1)
		where g.customer = %(kh)s and g.docstatus = 1 and g.is_return = 0 and ifnull(g.vgb_huy, 0) = 0 and s.docstatus = 1 and ifnull(s.vgb_huy, 0) = 0
			and g.posting_date >= %(tu)s and ifnull(g.custom_nguon, '') not in %(bo)s and ifnull(g.vgb_pt_thanh_toan, '') != %(tang)s
		group by g.name, g.posting_date""",
		{"kh": khach, "phi": phi_giao.MA_PHI_GIAO, "tu": getdate(km.get("hc_tu_ngay") or nowdate()), "bo": tuple(NGUON_KHONG_GIAM_HANG), "tang": HANG_TANG}, as_dict=True)


def _da_thu(si):
	"""Bill quầy còn nháp này đã thu đủ tiền chưa. Cùng phép đếm tiền ngân hàng với cửa ghi sổ (ban_hang._chuan_bi_ghi_so)."""
	from vagabond import ban_hang as B
	from vagabond import ghi_so_dieu_kien as GS
	from vagabond import pt_ck
	from vagabond import thanh_toan_nhieu as ttn

	dong = ttn.gom_dong([{"pt": d.get("pt"), "so_tien": d.get("so_tien")} for d in si.get(ttn.BANG) or []])
	# Bill chia nhiều cách trả: ô phương thức chỉ mang dòng lớn nhất, nên phải xét từng dòng.
	cac_pt = {(d.get("pt") or "").strip() for d in dong} | {(si.get("vgb_pt_thanh_toan") or "").strip()}
	if cac_pt & {"", GS.HANG_TANG, GS.CONG_NO} or (dong and not ttn.khop_tong(dong, flt(si.grand_total))):
		return False
	if not any(pt_ck.la_ck(p) for p in cac_pt):
		return True
	g, _cau = B._bo_khoan_gan_noi_khac(si, B._sepay_cho_bill(si))
	return flt((g or {}).get("nhan")) >= B._can_ck(si) - 1


def _cho_ghi(khach, km):
	"""Bill quầy của khách đã thu tiền mà CHƯA ghi sổ, cùng dạng với _hoa_don (v1409, anh Việt chọn 02/01/2027: tính tiền xong là hành tinh
	hiện ngay). Chỉ cho_trang đọc để vẽ hành tinh chờ xác nhận. Cấp quà, chọn quà, thu hồi vẫn chỉ theo bill đã ghi sổ."""
	from vagabond import phi_giao

	if not khach:
		return []
	ra = []
	for ten in frappe.get_all("Sales Invoice", filters={"customer": khach, "docstatus": 0, "is_return": 0, "vgb_huy": 0, "vgb_tam_tinh": 0,
			"custom_nguon": ["in", NGUON_QUAY], "posting_date": ["between", [getdate(km.get("hc_tu_ngay") or nowdate()), nowdate()]]}, pluck="name", limit_page_length=0):
		si = frappe.get_doc("Sales Invoice", ten)
		if _da_thu(si):
			ra.append({"hd": ten, "ngay": si.posting_date, "tien": flt(si.grand_total) - sum(flt(d.amount) for d in si.items if d.item_code == phi_giao.MA_PHI_GIAO)})
	return ra


def _so_cho(khach, km, can, xong):
	"""Số hành tinh chờ xác nhận. Đọc hỏng thì coi như chưa có, hành tinh đã xác nhận vẫn hiện."""
	try:
		cho = _cho_ghi(khach, km)
		return T.so_cho(_hoa_don(khach, km), cho, km.get("hc_moi_dau"), can, xong) if cho else 0
	except Exception:
		frappe.log_error(title="Hộ chiếu bánh: chưa đọc được bill chờ ghi sổ", message=frappe.get_traceback())
		return 0


def dau(khach, km):
	"""Ngày của từng dấu khách đang có trong chương trình, cũ trước."""
	return T.cac_dau(_hoa_don(khach, km), km.get("hc_moi_dau"))


def _da_co(ten, khach):
	"""{vòng: trạng thái} các phần quà của khách trong chương trình."""
	return {T.tach_khoa(r.don)[2]: r.trang_thai for r in frappe.get_all(Q.DT, filters={"ctkm": ten, "khach_goc": khach}, fields=["don", "trang_thai"], limit_page_length=0) if T.la_khoa(r.don)}


def con_dat(don):
	"""Khách còn đủ dấu cho phần quà đã thưởng không. qua_qr hỏi hàm này thay cho đơn gốc."""
	ctkm, khach, vong = T.tach_khoa(don)
	if not frappe.db.exists(Q.KM, ctkm):
		return False
	km = frappe.db.get_value(Q.KM, ctkm, ["hc_moc", "hc_moi_dau", "hc_tu_ngay"], as_dict=True)
	return len(dau(khach, km)) >= cint(km.hc_moc) * vong


def cac_so_da_xac_minh():
	"""Số điện thoại (dạng nội địa) có phiên Thành viên còn hạn: khách đã tự xác minh số bằng mã OTP."""
	from vagabond.thanh_vien import sdt_chuan

	return {sdt_chuan(s) for s in frappe.get_all("Vagabond Phien Khach", filters={"het_han": [">", now_datetime()]}, pluck="sdt", limit_page_length=0)}


def _doi_chung(khach, km):
	# Một khoá chung cho mọi chương trình: khách đối chứng không thấy hộ chiếu nào.
	return QT.la_doi_chung("ho-chieu", khach, km.get("qr_doi_chung"))


def _cho_cap(ten, khach, km, chay):
	"""Các vòng đã đủ dấu mà chưa cấp, vòng cũ trước."""
	co = _da_co(ten, khach)
	return [v for v in range(1, len(dau(khach, km)) // cint(km.get("hc_moc")) + 1) if T.nen_cap(co.get(v), chay)]


def _phan(km):
	"""Các phần quà khách có thể nhận: [(chương trình thu về phần đó, [món], giá vốn)]. Nhiều món là nhiều phần để chọn."""
	from vagabond import khuyen_mai as K

	mon = Q._mon(km)
	cac = [K.chi_mon(km, [(m["ma"], m["sl"])]) for m in mon] if T.tu_chon(mon) else [km]
	return [(k, Q._mon(k), Q._von_phan(Q._mon(k))) for k in cac]


def xet(khach, chon=None):
	"""Cấp quà của mọi vòng khách vừa đủ dấu. chon: (chương trình, mã món, vòng) khách vừa bấm; chương trình nhiều món thì chỉ cấp
	đúng phần khách bấm, chưa bấm thì chờ. Nơi gọi đã biết khách xác minh số điện thoại. Gọi bao nhiêu lần cũng một quà mỗi vòng.
	Không tự commit. Trả các mã mới: [{ma, ten, uu_dai, han}]."""
	from vagabond.zalo_kich_ban import ngay_vn
	from vagabond import khuyen_mai as K
	from vagabond import thanh_vien as tv

	ct = _cac_ct()
	from vagabond.gia_si_don import khach_si

	if not ct or not khach or khach_si(khach):
		return []
	kh = frappe.db.get_value("Customer", khach, ["disabled", "customer_name", "mobile_no"], as_dict=True)
	nd = tv.sdt_chuan((kh or {}).get("mobile_no"))
	# Số nằm ở nhiều hồ sơ thì chưa rõ là ai: không cấp, không tự gộp.
	if not nd or cint(kh.disabled) or K._la_sdt_nhan_vien(nd) or (tv._khach_cua_so(nd)[0] or {}).get("name") != khach:
		return []
	moi = []
	for ten in ct:
		km = K._doc_ctkm(ten)
		chay, can = km["hc_che_do"] == "Tu chay", cint(km.get("hc_moc"))
		if can <= 0 or not K._hop_thoi_gian(km)[0]:
			continue
		phan, dc = _phan(km), _doi_chung(khach, km)
		cho = _cho_cap(ten, khach, km, chay)[:T.VONG_TOI_DA]
		tu_chon = len(phan) > 1
		if tu_chon and chay and not dc:
			phan = [p for p in phan if chon and chon[0] == ten and p[1][0]["ma"] == chon[1]]
			cho = [v for v in cho[:1] if phan and v == chon[2]]
		han = tv.han_ma_vi(km, tv._hom_nay(), None) if cho else None
		if not han:
			continue
		km1, mon, von = max(phan, key=lambda p: p[2])  # chưa biết khách chọn món nào thì ước theo món đắt nhất
		cau = QT.cau_qua(mon) if len(phan) == 1 else "1 trong %d món quà" % len(phan)
		if any(p[2] <= 0 for p in phan):
			von = 0  # có món chưa biết giá vốn thì chưa giữ được ngân sách
		tv.khoa_ho_so(khach)
		for vong in cho:
			don = T.khoa(ten, khach, vong)
			cu = frappe.db.get_value(Q.DT, {"don": don}, ["name", "trang_thai"], as_dict=True, for_update=True) or frappe._dict()
			if not T.nen_cap(cu.trang_thai, chay):
				continue
			tt = QT.MO_PHONG if not chay else QT.DOI_CHUNG if dc else QT.DA_NHAN
			if not Q.con_luot_khach(km, khach, tt) or not Q.con_ngan_sach(ten, km1, von, chay):
				break
			vc = ""
			if tt == QT.DA_NHAN:
				vc = Q.tao_ma(km, khach, nd, han, "Hộ chiếu bánh", K.ghi_hua(mon))
				moi.append({"ma": vc, "ten": km.get("ten") or "", "uu_dai": cau, "han": ngay_vn(han)})
			luc = now_datetime()
			o = {"ctkm": ten, "ten_ctkm": km.get("ten"), "don": don, "trang_thai": tt, "luc": luc, "kiem_luc": luc, "nhan_luc": luc if vc else None,
				"cau_qua": cau[:140], "mon_hua": K.ghi_hua(mon), "so_mon": sum(m["sl"] for m in mon), "gia_von_uoc": von, "muc_don": km.get("hc_moi_dau"),
				"khach_goc": khach, "khach": khach if vc else None, "voucher": vc, "ngoai_le": ""}
			if cu.name:
				frappe.db.set_value(Q.DT, cu.name, o)
			else:
				import secrets

				frappe.get_doc(dict(o, doctype=Q.DT, ma=secrets.token_urlsafe(18))).insert(ignore_permissions=True)
	return moi


def xet_lai(khach, chon=None):
	"""xet, ghi luôn. Thua khoá của lượt chạy cùng lúc thì làm lại từ đầu trên số mới, tối đa ba lần."""
	for lan in range(3):
		try:
			ra = xet(khach, chon)
			frappe.db.commit()
			return ra
		except (frappe.QueryDeadlockError, frappe.DuplicateEntryError):
			frappe.db.rollback()
			frappe.clear_messages()
			if lan == 2:
				raise


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=30, seconds=600)
def chon_qua(ct=None, mon=None, vong=None):
	"""Khách đủ dấu bấm chọn một món quà ở ngôi sao đích. vong là chuyến trang đang hiện: bấm hai lần hay gửi lại vẫn một quà."""
	from vagabond import thanh_vien as tv
	from vagabond.zalo_kich_ban import ngay_vn

	tv._khong_cache()
	_nd, kh, ly = Q._phien()
	if not kh:
		return {"ok": 0, "ly_do": ly or "chua_dang_nhap"}
	ct, mon, vong = str(ct or "")[:140], str(mon or "")[:140], cint(vong)
	if vong < 1 or ct not in _cac_ct():
		return {"ok": 0, "ly_do": "qua_het_han"}
	from vagabond.khuyen_mai import _doc_ctkm

	m = next((m for m in Q._mon(_doc_ctkm(ct)) if m["ma"] == mon), None)
	if not m:
		return {"ok": 0, "ly_do": "qua_doi_mon"}
	if Q._du_kho({m["ma"]: m["sl"]}):
		xet_lai(kh["name"], (ct, mon, vong))
	r = frappe.db.get_value(Q.DT, {"don": T.khoa(ct, kh["name"], vong)}, ["trang_thai", "voucher", "cau_qua"], as_dict=True)
	if r and r.trang_thai == QT.DA_NHAN and r.voucher:
		return {"ok": 1, "ma": r.voucher, "qua": r.cau_qua, "han": ngay_vn(frappe.db.get_value(Q.VC, r.voucher, "han_dung"))}
	return {"ok": 0, "ly_do": "qua_mon_het"}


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
	"""Cuốn hộ chiếu trên Trang chính: {duong: [{can, co, ngay: [ngày từng dấu], qua, da_doi, moi_dau, het, ct, vong, tu_chon, mon: [{ma, ten, sl, anh, het}]}], cho}.
	cho_ghi là số hành tinh của bill quầy đã thu tiền, chờ ghi sổ. cho 1 là đủ dấu mà quà chưa vào ví và không cần khách chọn. vong khác 0 là chuyến đang chờ khách chọn quà.
	None là không có gì để hiện. Chỉ đọc."""
	from vagabond import khuyen_mai as K
	from vagabond.gia_si_don import khach_si
	from vagabond.zalo_kich_ban import ngay_vn

	try:
		if khach_si(khach):
			return None
		duong = []
		for ten in _cac_ct():
			km = K._doc_ctkm(ten)
			can = cint(km.get("hc_moc"))
			if km["hc_che_do"] != "Tu chay" or can <= 0 or not K._hop_thoi_gian(km)[0] or _doi_chung(khach, km):
				continue
			if not Q.con_luot_khach(km, khach, khoa=False):
				continue  # đủ số lần mỗi khách: không hứa chuyến mới, quà đã nhận nằm ở Ví quà
			xong = sum(1 for tt in _da_co(ten, khach).values() if tt in (QT.DA_NHAN, QT.DA_DUNG, QT.HET_HAN))
			phan = _phan(km)
			con = [Q.con_ngan_sach(ten, k, von, True, khoa=False) for k, _m, von in phan]
			het, tu_chon = not any(con), len(phan) > 1
			if het and not xong:
				continue  # hết ngân sách thì không hứa quà với khách mới nữa
			co, ngay = T.con_duong(dau(khach, km), can, xong)
			mon = Q.anh_ten_mon(ten)
			con_mon = {m[0]["ma"]: c for (_k, m, _v), c in zip(phan, con) if m}
			for m in mon if tu_chon else []:
				m["het"] = 0 if con_mon.get(m["ma"]) and Q._du_kho({m["ma"]: m["sl"]}) else 1
			duong.append({"can": can, "co": co, "cho_ghi": 0 if het or co >= can else _so_cho(khach, km, can, xong), "ngay": [ngay_vn(n) for n in ngay], "qua": QT.cau_qua(phan[0][1]), "da_doi": xong, "moi_dau": flt(km.get("hc_moi_dau")),
				"het": 1 if het else 0, "ct": ten, "vong": (_cho_cap(ten, khach, km, True) or [0])[0] if tu_chon and co >= can else 0, "tu_chon": 1 if tu_chon else 0, "mon": mon})
		return {"duong": duong, "cho": 1 if any(d["co"] >= d["can"] and not d["het"] and not d["tu_chon"] for d in duong) else 0} if duong else None
	except Exception:
		frappe.log_error(title="Hộ chiếu bánh: chưa đọc được dấu của khách", message=frappe.get_traceback())
		return None
