"""Đơn trong sổ đơn ERP (v965, v975): xem, sửa, xác nhận, huỷ, ghi đã trả, lấy mã QR.

Thay phần Sales từng làm trên Pancake POS. Lên đơn và sửa đơn dùng thẻ Tạo đơn của Chat tư vấn khách
(hop_thu_don, sua_don); tệp này lo đơn không lên từ thẻ. Mọi bước ghi đi qua cua_don.sua. Không lập
chứng từ nào: "Ghi đã trả" chỉ ghi số lên đơn như ô tiền của Pancake, hoá đơn vẫn do kế toán chốt."""

import json

import frappe
from frappe.utils import cint, get_datetime, now_datetime, nowdate

from vagabond import cua_don
from vagabond import don_erp_thuan as t
from vagabond import hop_thu_don as D
from vagabond import huy_don
from vagabond import huy_don_thuan
from vagabond import noi_tien_don
from vagabond import so_don_erp_thuan as S

QUYEN_GHI = ("Sales User", "Sales Manager", "System Manager", "VGB - Quản lý cửa hàng")


def _duoc_ghi():
	return bool(set(QUYEN_GHI) & set(frappe.get_roles()))


def _kiem_ghi():
	if not _duoc_ghi():
		frappe.throw("Chỉ Sales và quản lý cửa hàng lên đơn, sửa đơn được.", frappe.PermissionError)


# Kế toán không lên đơn, sửa đơn, nhưng được ghi lại tổng chuyển khoản của ĐÚNG đơn máy đang nhờ soát (v1389, Codex #1467).
VAI_SOAT = "AP Kiểm soát (FIN)"


def _cho_soat(o):
	return bool((o.get("pancake_chot") or {}).get("chua_ro")) and S.so(o.get("con_thu")) > 0.5


def _duoc_soat(o):
	return _cho_soat(o) and VAI_SOAT in frappe.get_roles()


def _ma(ma):
	ma = str(ma or "").strip().upper()
	if not cua_don.la_ma(ma):
		frappe.throw("Đơn này không nằm trong sổ đơn ERP.")
	return ma


def _doc(ma, khoa=False):
	ma = _ma(ma)
	if khoa:
		frappe.db.sql("select name from `tab%s` where name=%%s for update" % cua_don.DT, (ma,))
	r = frappe.db.get_value(cua_don.DT, ma, ["name", "giao_luc", "modified", "nguon", "owner", "huy_ly_do", "creation"], as_dict=True)
	if not r:
		frappe.throw("Không tìm thấy đơn %s." % ma)
	return r, cua_don.doc(ma)


def _ly_do_khoa(o):
	vd = frappe.db.get_value("Van Don", {"pancake_id": o["id"]}, "trang_thai") or ""
	hd = frappe.db.exists("Sales Invoice", {"custom_pancake_id": o["id"], "docstatus": 1})
	return t.ly_do_khoa(o["status"], vd, 1 if hd else 0)


def _ly_do_khoa_tra(o, vd=None):
	"""Như _ly_do_khoa nhưng cho việc ghi khách đã trả. vd: trạng thái vận đơn vừa đọc dưới khoá, không có thì tự đọc."""
	if vd is None:
		vd = frappe.db.get_value("Van Don", {"pancake_id": o["id"]}, "trang_thai") or ""
	hd = frappe.db.exists("Sales Invoice", {"custom_pancake_id": o["id"], "docstatus": 1})
	return t.ly_do_khoa_tra(o["status"], vd, 1 if hd else 0)


def _khoa_huy(o):
	"""v1149: vì sao không huỷ được, kèm việc làm tiếp. Bảng Huỷ đơn và lúc bấm huỷ cùng hỏi hàm này."""
	vd = frappe.db.get_value("Van Don", {"pancake_id": o["id"]}, "trang_thai") or ""
	hd = frappe.db.exists("Sales Invoice", {"custom_pancake_id": o["id"], "docstatus": 1})
	return huy_don_thuan.cau_khoa(o["status"], vd, 1 if hd else 0)


def _ds_ch():
	"""Cửa hàng đang bật, đúng danh sách màn Quản lý đơn hàng đặt trước dùng để đọc điểm từ ghi chú."""
	from vagabond import so_don

	return so_don._ds_diem()


def _erp(o):
	"""Số đơn đặt trước ERP, tình trạng yêu cầu sản xuất, lỗi chưa vào ERP: cùng nguồn với thẻ ở danh sách."""
	from vagabond import so_don

	tt = o["status"]
	r = {"pancake_id": o["id"], "tt": "da_huy" if tt in S.DA_HUY else "da_giao" if tt == S.TT_DA_NHAN else "cho_giao"}
	so_don._gan_erp([r])
	return {k: r.get(k) or "" for k in ("tt", "so", "erp_loi", "ycsx")} | {"ycsx_phieu": r.get("ycsx_phieu") or []}


def _tra_lai(o):
	"""Khách trả dư: số phải trả lại, hoá đơn đã ghi sổ để lập phiếu Chuyển lại tiền dư, đã có phiếu chưa."""
	from vagabond import hoan_tien
	from vagabond.so_don_thuan import con_tra_lai

	so = con_tra_lai(o["total_price_after_sub_discount"], o["prepaid"])
	if not so or o["status"] in S.DA_HUY:
		return None
	hd = frappe.db.get_value("Sales Invoice", {"custom_pancake_id": o["id"], "docstatus": 1, "is_return": 0}, ["name", "custom_hddt_so"], as_dict=True) or {}
	return {"so": so, "hoa_don": hd.get("name") or "", "hddt": hd.get("custom_hddt_so") or "", "co_phieu": 1 if hoan_tien.don_da_co_phieu([o["id"]]) else 0}


def _don_the(ma, khoa=False):
	"""Đơn chat đã lên của mã này (nơi giữ cách trả Sales chọn), None khi đơn lên từ trang bánh hay lên thẳng sổ đơn."""
	d = frappe.db.get_value(D.DT, {"don_pancake": ma, "trang_thai": "Đã lên đơn"}, ["name", "du_lieu", "hoi_thoai", "tong"], as_dict=True, for_update=khoa)
	return d if d and not D._du_lieu(d).get("don_web") else None


def _khoa_cach(ma, o, tt_cu, khoa=False):
	"""Vì sao chưa đổi được cách trả. khoa=True: đọc dưới khoá, gọi sau khi khoá sổ đơn."""
	from vagabond import onepay, the_so_don, thu_ho_quay

	vd = frappe.db.get_value("Van Don", {"pancake_id": ma}, "trang_thai", for_update=khoa) or ""
	quay = thu_ho_quay.da_thu_theo_don([ma]).get(ma) or {}
	nk = frappe.db.get_value(cua_don.DT, ma, the_so_don.O_NK, for_update=khoa)
	hd = frappe.db.get_value("Sales Invoice", {"custom_pancake_id": ma, "docstatus": 0}, ["vgb_pt_thanh_toan as pt", "vgb_pt_do_may as do_may"], as_dict=True, for_update=khoa)
	return t.khoa_doi_cach(tt_cu, _ly_do_khoa_tra(o, vd), S.so(o["prepaid"]) + S.so(quay.get("so")), t.dang_o_cong(onepay.doc_nhat_ky(nk), now_datetime()), hd)


def _cach(ma, o):
	"""Cách trả đang chọn, các cách đổi sang được và vì sao chưa đổi được, cho mục Thanh toán của bảng xem đơn."""
	from vagabond import hop_thu_thuan as T

	d = _don_the(ma)
	if not d or o["status"] in S.DA_HUY:
		return None
	tt = D._du_lieu(d).get("thanh_toan") or ""
	return {"ma": tt, "ten": T.TEN_TRA.get(tt) or "Chưa chọn", "khoa": _khoa_cach(ma, o, tt),
		"ds": [{"k": k, "ten": ten, "mo_ta": g} for k, ten, g in T.THANH_TOAN if k != T.TANG and (k != "the" or D.the_dung())]}


def _lich_su_tra(r, o):
	"""Từng khoản khách đã trả kèm ngày giờ, để đối chiếu nhanh (Sales xin 01/01/2027). Chỉ đọc."""
	from vagabond import onepay, the_so_don, thu_ho_quay
	from vagabond import thanh_toan_web as tw

	gd = list(o.get("bank_payments") or {})
	vet = frappe.get_all("Comment", filters={"reference_doctype": cua_don.DT, "reference_name": r.name, "content": ["like", "Ghi khách đã trả %"]},
		fields=["content as chu", "creation as luc"], order_by="creation asc", limit_page_length=0)
	# Thẻ quẹt trên link của đơn ghi ở sổ đơn; đơn khách đặt trên web thì quẹt ở trang bánh, nhật ký nằm trên Don Web (v1380).
	the = onepay.doc_nhat_ky(frappe.db.get_value(cua_don.DT, r.name, the_so_don.O_NK))
	web = tw.ten_cua_don(r.name)
	if web:
		the = the + onepay.doc_nhat_ky(frappe.db.get_value(tw.DT, web, tw.O_NK))
	return t.lich_su_tra(o, noi_tien_don.gio_ve(gd), the,
		thu_ho_quay.da_thu_theo_don([r.name]).get(r.name), [dict(v, luc=str(v.luc)[:16]) for v in vet])


def _xem(ma):
	r, o = _doc(ma)
	giao = get_datetime(r.giao_luc) if r.giao_luc else None
	khoa = _ly_do_khoa(o)
	return {"ma": r.name, "p": t.ra_man(o, giao, _ds_ch()), "tt": o["status"], "tt_ten": S.CHU_TT[o["status"]], "khoa": khoa, "khoa_tra": _ly_do_khoa_tra(o),
		"cho_soat": int(_cho_soat(o)), "duoc_soat": int(_duoc_soat(o)),
		"phien_ban": str(get_datetime(r.modified)), "nguon": r.nguon or "", "huy_ly_do": r.huy_ly_do or "", "len_luc": str(r.creation)[:16],
		"tien": {"hang": o["total_price"], "giam": sum(int(S.so(x.get("total_discount"))) for x in o["items"]) + int(S.so(o.get("total_discount"))) - int(S.so(o.get("tien_diem"))),
			"diem": int(S.so(o.get("tien_diem"))), "phi": int(S.so(o.get("shipping_fee"))), "tong": o["total_price_after_sub_discount"], "da_tra": o["prepaid"], "con": o["con_thu"]},
		"tra": [{"k": k, "ten": ten, "so": t.da_tra_cach(o, k)} for k, (_o, ten) in t.CACH_TRA.items()],
		"tu_ngan_hang": int(S.tu_ngan_hang(o)), "noi": noi_tien_don.cua_don_nay(r.name), "lan_tra": _lich_su_tra(r, o), "lan_gan": _lich_su_gan(r.name), "erp": _erp(o), "tra_lai": _tra_lai(o), "cach": _cach(r.name, o)}


def _lich_su_gan(ma):
	"""Vận đơn của đơn được ai gắn người giao, xe, điểm lấy, lúc nào. Chưa có vận đơn thì rỗng."""
	from vagabond import van_don

	ten = frappe.db.get_value("Van Don", {"pancake_id": ma}, "name")
	return van_don.lich_su_gan(frappe.get_doc("Van Don", ten)) if ten else []


def diem_lay_moi(pid, snap):
	"""Ảnh chụp đơn với cửa hàng lấy bánh theo đơn MỚI NHẤT: khách đổi cửa hàng sau khi đặt thì biên nhận không được chỉ khách
	tới cửa hàng cũ. Ghi địa chỉ thay tên vì tên điểm trong app là tên nội bộ. Đơn chưa vào sổ đơn ERP thì giữ nguyên."""
	from vagabond.so_don_thuan import diem_theo_dia_chi, diem_theo_ten

	if not snap.get("tu_lay") or not cua_don.la_ma(pid):
		return snap
	o, ds = cua_don.doc(pid), _ds_ch()
	p = t.ra_man(o, None, ds) if o else {}
	cu = diem_theo_ten(snap.get("diem_lay_ten"), ds) or diem_theo_dia_chi(snap.get("dia_chi"), ds)
	moi = next((d for d in ds if d["ma"] == p.get("cua_hang")), None)
	if not p.get("tu_lay") or not cu or not moi or moi["ma"] == cu or not moi["dia_chi"]:
		return snap
	return dict(snap, diem_lay_ten=moi["dia_chi"], dia_chi=moi["dia_chi"])


@frappe.whitelist()
def mo(ma=None):
	"""Một đơn trong sổ đơn ERP cho bảng xem đơn ở Quản lý đơn hàng đặt trước."""
	from vagabond import don_ve_erp, so_don

	so_don._kiem_quyen()
	don = _xem(ma)
	return {"don": don, "duoc_ghi": 1 if _duoc_ghi() else 0, "gc": don_ve_erp.gc_cua(don["p"].get("mon"), don["p"].get("loi_chuc"))}


def _doc_p(du_lieu):
	p = json.loads(du_lieu) if isinstance(du_lieu, str) else du_lieu
	if not isinstance(p, dict):
		frappe.throw("Nội dung đơn không đọc được. Mở lại màn rồi thử lại.")
	return p


def _than(m, cu):
	from vagabond.don_hang import _hoa_don_pancake

	hd = _hoa_don_pancake({"tax_code": m.get("mst"), "name": m.get("ten_cty"), "address": m.get("dia_chi_cty"), "email": m.get("email_hd")}, True) if m.get("hd") else None
	return t.than_don(m, cu, _ds_ch(), hd)


def _ghi(ham):
	try:
		return ham()
	except S.LoiDon as e:
		frappe.throw(str(e), title="Chưa lưu được đơn")


def _vet(ma, chu):
	frappe.get_doc({"doctype": "Comment", "comment_type": "Info", "reference_doctype": cua_don.DT, "reference_name": ma,
		"content": frappe.utils.escape_html(chu)}).insert(ignore_permissions=True)


def _man_cu(r, o):
	"""Các ô của đơn đang có."""
	return t.ra_man(o, get_datetime(r.giao_luc) if r.giao_luc else None, _ds_ch())


# ---------------------------------------------------------------- sửa bằng thẻ Tạo đơn (sua_don gọi vào)

def _doc_the(du_lieu, m_cu):
	"""Nội dung thẻ gửi lên -> (các ô của đơn, câu lỗi)."""
	p = _doc_p(du_lieu)
	ma = [str((x or {}).get("ma") or "").strip() for x in p.get("mon") or []]
	return t.tu_the(p, m_cu, {k: v["ten"] for k, v in D._gia_mon([x for x in ma if x]).items()})


def _thieu(m, m_cu, p):
	from vagabond import hop_thu_thuan as T

	moi = dict(t.ra_the(m), ly_do_giam=p.get("ly_do_giam") or "")
	return t.thieu_the(T.o_thieu(moi), T.o_thieu(t.ra_the(m_cu)), int(S.so(m.get("giam"))) != int(S.so(m_cu.get("giam"))))


def _tinh_thu(o, m):
	"""Tiền của đơn nếu lưu bản đang sửa: cùng phép với lúc lưu, không ghi gì."""
	than = {"total_discount": max(0, int(S.so(m.get("giam")))), "shipping_fee": max(0, int(S.so(m.get("phi_giao"))))}
	dong = t._dong_gui(m.get("mon"), o["items"])
	if not t._nhu_cu(dong, o["items"]):
		than["items"] = dong
	return _ghi(lambda: cua_don._dung(o, than)[0])


def _tong(o):
	return {"tien_mon": o["total_price"], "phi_khach": int(S.so(o.get("shipping_fee"))), "diem": 0, "tong": o["total_price_after_sub_discount"],
		"giam": sum(int(S.so(x.get("total_discount"))) for x in o["items"]) + int(S.so(o.get("total_discount")))}


def mo_the(ma):
	"""Thẻ Tạo đơn ở chế độ Sửa đơn cho đơn không lên từ thẻ (web, đơn tặng)."""
	from vagabond import nhap_khach

	_kiem_ghi()
	r, o = _doc(ma)
	khoa = _ly_do_khoa(o)
	if khoa:
		frappe.throw(khoa, title="Chưa sửa được đơn %s" % r.name)
	m, kq = _man_cu(r, o), D._the_tao_don(None)
	khach = nhap_khach.tim_theo_sdt(m["sdt"]) or ""
	# Cửa hàng đã đóng không cho chọn mới, trừ khi đơn đang nằm ở đó.
	ch = kq["cua_hang"] + [{"ma": c["ma"], "ten": c.get("ten") or c["ma"], "ngan": c.get("ten_ngan") or c.get("ngan") or "", "dia_chi": c.get("dia_chi") or ""}
		for c in _ds_ch() if c["ma"] == m["cua_hang"] and c["ma"] not in {x["ma"] for x in kq["cua_hang"]}]
	kq.update({"ma": "", "trang_thai": "Nháp", "da_len": [], "p": t.ra_the(m), "tong": _tong(o), "cua_hang": ch, "phien_ban": "",
		"so_dia_chi": D.so_dia_chi_cua(khach) if khach else [],
		"ht": {"kenh": "", "ten_kenh": "", "khach": khach, "ten_kenh_khach": "", "anh": "", "nguon": r.nguon or ""},
		"sua": {"ma": r.name, "ma_don": r.name, "nguon": "ERP", "trong_erp": 1, "don_goc": 1, "tong_cu": o["total_price_after_sub_discount"],
			"da_tra": o["prepaid"], "phien_ban": str(get_datetime(r.modified)), "giu_giam": 0}})
	return kq


def tong_the(ma, du_lieu):
	"""Tổng tiền và ô còn thiếu của bản đang sửa trên thẻ (hop_thu_don.xem_tong)."""
	from vagabond import qua_tang_don

	_kiem_ghi()
	r, o = _doc(ma)
	m_cu = _man_cu(r, o)
	m, loi = _doc_the(du_lieu, m_cu)
	p = _doc_p(du_lieu)
	thieu = _thieu(m, m_cu, p)
	return {"tong": _tong(_tinh_thu(o, m)), "mon": m["mon"], "loi": loi, "thieu": [c for _k, c in thieu], "o_thieu": [k for k, _c in thieu],
		"qua_tang": qua_tang_don.cho_the(p, r.name)}


def _soat_the(r, o, du_lieu):
	"""(các ô mới, thay đổi, câu lỗi) của bản sửa: MỘT nơi cho xem trước và lúc lưu."""
	p, m_cu = _doc_p(du_lieu), _man_cu(r, o)
	m, loi = _doc_the(p, m_cu)
	loi = loi + [c for _k, c in _thieu(m, m_cu, p)] or t.loi_o(m, _ds_ch(), nowdate(), m_cu["ngay"])
	thay = t.thay_doi(m_cu, m)
	if thay and int(S.so(m.get("giam"))) != int(S.so(m_cu["giam"])) and str(p.get("ly_do_giam") or "").strip():
		thay.append("Lý do giảm: %s" % str(p["ly_do_giam"]).strip()[:200])
	return m, thay, loi


def xem_the(ma, du_lieu):
	"""Xem trước bản sửa, không ghi gì. Cùng dạng trả với sua_don.xem_sua."""
	from vagabond import sua_don_thuan as SS

	_kiem_ghi()
	r, o = _doc(ma)
	m, thay, loi = _soat_the(r, o, du_lieu)
	tong = _tinh_thu(o, m)["total_price_after_sub_discount"]
	c = SS.chenh_lech(tong, o["prepaid"])
	return {"thay_doi": thay, "tong_cu": o["total_price_after_sub_discount"], "tong_moi": tong, "da_tra": o["prepaid"], "chenh": c,
		"cau": t.cau_tien(c), "loi": loi}


def luu_the(ma, du_lieu, phien_ban):
	"""Lưu bản sửa từ thẻ. Khoá đơn, kiểm lại mọi điều kiện, so phiên bản."""
	from vagabond import sua_don_thuan as SS

	_kiem_ghi()
	r, o = _doc(ma, khoa=True)
	khoa = _ly_do_khoa(o)
	if khoa:
		frappe.throw(khoa, title="Chưa sửa được")
	if str(phien_ban or "") != str(get_datetime(r.modified)):
		frappe.throw("Đơn vừa được đổi ở máy khác. Mở lại đơn để xem bản mới rồi sửa.", title="Đơn đã đổi")
	m, thay, loi = _soat_the(r, o, du_lieu)
	if loi:
		frappe.throw("<br>".join("- " + x for x in loi), title="Chưa cập nhật được đơn")
	if not thay:
		return {"ok": 1, "khong_doi": 1, "loi_nhan": "Đơn không có gì thay đổi."}
	moi = _ghi(lambda: cua_don.sua(r.name, _than(m, o)))
	_vet(r.name, "Sửa đơn: " + "; ".join(thay))
	tong, c = moi["total_price_after_sub_discount"], SS.chenh_lech(moi["total_price_after_sub_discount"], moi["prepaid"])
	return {"ok": 1, "ma_don": r.name, "tong": tong, "tong_cu": o["total_price_after_sub_discount"], "chenh": c,
		# Khách đã trả trước mà đơn tăng tiền (thường là thêm phí giao): mở luôn mã QR phần còn thiếu.
		"gui_qr": 1 if c["loai"] == "thu_them" else 0,
		"loi_nhan": "Đã cập nhật đơn %s, tổng mới %s. %s" % (r.name, S.vnd(tong), t.cau_tien(c))}


@frappe.whitelist(methods=["POST"])
def doi_trang_thai(ma=None, tt=None, ly_do=None):
	"""Xác nhận hoặc huỷ đơn. Đơn huỷ đã có tiền thì vào màn Đơn huỷ để hoàn cho khách."""
	_kiem_ghi()
	sang = cint(tt)
	if sang == S.TT_HUY:
		huy_don.khoa_don_chat(_ma(ma))
	r, o = _doc(ma, khoa=True)
	loi = t.loi_doi_tt(o["status"], sang, ly_do, _khoa_huy(o) if sang == S.TT_HUY else _ly_do_khoa(o))
	if loi:
		frappe.throw(loi, title="Chưa đổi được")
	if sang == S.TT_XAC_NHAN:
		from vagabond import hop_thu_don

		hop_thu_don.kiem_don_tam(r.name)
	bep = sang == S.TT_HUY and _erp(o)["ycsx"] in huy_don.YC_DA_LEN
	moi = _ghi(lambda: cua_don.sua(r.name, {"status": sang}, ly_do=ly_do if sang == S.TT_HUY else None))
	if sang == S.TT_HUY:
		huy_don.sau_huy(moi, str(ly_do).strip(), bep)
	_vet(r.name, "Huỷ đơn: %s" % ly_do if sang == S.TT_HUY else "Xác nhận đơn")
	if sang == S.TT_XAC_NHAN:
		hop_thu_don.khi_don_xac_nhan(r.name)
	chu = "Đã huỷ đơn %s." % r.name if sang == S.TT_HUY else "Đã xác nhận đơn %s." % r.name
	if sang == S.TT_HUY and o["prepaid"] > 0:
		chu += " Khách đã trả %s, làm hoàn tiền ở màn Đơn đã huỷ chờ hoàn." % S.vnd(o["prepaid"])
	return dict(_xem(r.name), loi_nhan=chu)


@frappe.whitelist(methods=["POST"])
def ghi_da_tra(ma=None, cach=None, so=None):
	"""Ghi tổng số khách đã trả bằng MỘT cách (thay số cũ của cách đó). Tiền chuyển khoản có mã đơn thì
	hệ thống tự ghi, không ghi ở đây."""
	if VAI_SOAT not in frappe.get_roles():
		_kiem_ghi()
	if cach not in t.CACH_TRA:
		frappe.throw("Chọn cách khách trả tiền.")
	from vagabond import van_don

	# Khoá đơn rồi vận đơn, cùng thứ tự với lúc bấm Đã giao: đang bấm Đã giao thì chờ xong rồi đọc trạng thái mới, không ghi chồng khoản đã thu.
	r, o = _doc(ma, khoa=True)
	if cach != "chuyen_khoan" or not _duoc_soat(o):
		_kiem_ghi()
	vd = frappe.db.get_value("Van Don", {"pancake_id": o["id"]}, "trang_thai", for_update=True) or ""
	khoa = _ly_do_khoa_tra(o, vd)
	if khoa:
		frappe.throw(khoa, title="Chưa ghi được")
	ten, so = t.CACH_TRA[cach][1], int(S.so(so))
	than, loi = t.ghi_tra(o, cach, so)
	if loi:
		frappe.throw(loi, title="Chưa ghi được")
	van_don.cap_nhat_thu(_ghi(lambda: cua_don.sua(r.name, than, soat=t.da_soat(than) if cach == "chuyen_khoan" else None)))
	_vet(r.name, "Ghi khách đã trả %s: %s" % (ten, S.vnd(so)))
	return dict(_xem(r.name), loi_nhan="Đã ghi %s %s." % (ten.lower(), S.vnd(so)))


@frappe.whitelist(methods=["POST"])
def doi_cach(ma=None, cach=None):
	"""Đổi cách trả của đơn đã lên, khách chưa trả gì: không phải huỷ đơn lên lại (anh Việt 31/12/2026). Chỉ đổi cách trả
	Sales chọn; tổng tiền, số người giao phải thu, link của đơn giữ nguyên. Khách đã mở trang trả tiền vẫn trả được, tiền về
	muộn vẫn ghi vào đơn như mọi khi. Khoá đơn chat, sổ đơn, vận đơn theo đúng thứ tự các đường khác."""
	from vagabond import hop_thu_thuan as T
	from vagabond import sua_don_thuan, trang_don

	_kiem_ghi()
	ma = _ma(ma)
	huy_don.khoa_don_chat(ma)
	r, o = _doc(ma, khoa=True)
	d = _don_the(ma, khoa=True)
	if not d:
		frappe.throw("Đơn này không lên từ thẻ Tạo đơn nên không có cách trả để đổi.", title="Chưa đổi được")
	# Bản gốc đã lưu, không qua D._du_lieu (hàm đó điền thêm giá, tên từ danh mục).
	p = json.loads(d.du_lieu or "{}") or {}
	cu = p.get("thanh_toan") or ""
	if cach not in T.TEN_TRA or cach == T.TANG or (cach == "the" and not D.the_dung()):
		frappe.throw("Chọn cách khách trả tiền.", title="Chưa đổi được")
	if cach == cu:
		return dict(_xem(ma), loi_nhan="Đơn đang chọn sẵn %s." % T.TEN_TRA[cach])
	khoa = _khoa_cach(ma, o, cu, khoa=True)
	if khoa:
		frappe.throw(khoa, title="Chưa đổi được")
	moi = sua_don_thuan.ghi_lich_su(dict(p, thanh_toan=cach), p, now_datetime(), frappe.session.user, d.tong, d.tong)
	frappe.db.set_value(D.DT, d.name, "du_lieu", json.dumps(moi, ensure_ascii=False))
	vet = "Đổi cách trả: %s thành %s" % (T.TEN_TRA.get(cu) or "chưa chọn", T.TEN_TRA[cach])
	_vet(ma, vet)
	if d.hoi_thoai:
		D._ghi_noi_bo(d.hoi_thoai, "Đơn %s. %s." % (ma, vet))
	trang_don.quen_tien(ma)
	return dict(_xem(ma), loi_nhan="Đã đổi sang %s. %s" % (T.TEN_TRA[cach], "Khách trả khi nhận bánh." if cach == "tien_mat" else "Bấm Mã QR, link để gửi khách."))


@frappe.whitelist(methods=["POST"])
def lay_qr(ma=None, gui_zalo=0):
	"""Link trang của đơn, theo số còn thiếu. gui_zalo=1 thì gửi luôn tin Zalo cho khách. Trên trang khách tự chọn chuyển khoản
	hay thẻ. Đơn chọn Thẻ qua link mà chưa lập được mã QR thì vẫn trả link, khách trả thẻ."""
	from vagabond import hop_thu_don, qr_chuyen_khoan, thanh_toan, trang_don

	_kiem_ghi()
	ma = _ma(ma)
	d = trang_don.don_cua_ma(ma)
	p = hop_thu_don._du_lieu(d) if d else {}
	try:
		c, yc, minh_tinh, s84, ten = thanh_toan.chuan_bi_yeu_cau(ma)
	except Exception:
		if p.get("thanh_toan") != "the":
			raise
		frappe.clear_messages()
		con = hop_thu_don.link_the_cua(d)[0]
		return {"the": 1, "co_the": 1, "link": trang_don.link_don(d, de_tra=True), "so_tien": int(con), "noi_dung": "", "anh": ""}
	ra = {"link": trang_don.link_don(d, de_tra=True) if d else thanh_toan.link_yeu_cau(c, yc), "so_tien": int(yc.so_tien or 0), "noi_dung": yc.noi_dung_ck or ma, "anh": qr_chuyen_khoan.anh(yc.qr_text),
		"co_the": 1 if d and trang_don._link_the(d, p)[1] else 0}
	if cint(gui_zalo):
		kq = thanh_toan._gui_yeu_cau(c, yc, ma, "zalo", minh_tinh, s84, ten)
		ra.update({"da_gui": kq["ok"], "loi_gui": "" if kq["ok"] else (kq["kenh"].get("zalo") or {}).get("loi") or "Zalo chưa nhận tin."})
	return ra
