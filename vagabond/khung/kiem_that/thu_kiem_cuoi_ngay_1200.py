# -*- coding: utf-8 -*-
"""v1200 trên ERPNext thật: đếm bánh cuối ngày ở quầy và ở tủ Sales, nối số Nhận bánh, chốt sang ngày mai.

Câu tầng khung không trả lời được: các ô mới có thật trên doctype và sống qua lần lưu không; người không có quyền
có bị chặn không; các câu đọc đơn, bill ở phần Xem chỗ lệch có đúng cột không; cả luồng có sinh dòng sổ kho hay
sổ cái nào không (phải KHÔNG).

Điểm bán, kho, món, đơn dựng riêng trong ca; số đã bán giả ở đúng cửa kiem_kho.da_ban. Dữ liệu giả.
"""

import json
from unittest.mock import patch

import frappe
from frappe.utils import add_days, cint, get_datetime, getdate, nowdate

from vagabond import diem_ban, kiem_banh, kiem_cuoi_ngay as K, kiem_kho, mua_vu, nhan_banh as nb
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, cau_loi, chu_thu, dung, la
from vagabond.khung.kiem_that.thu_bao_bi_sx_1015 import _luu, _mon
from vagabond.khung.kiem_that.thu_cong_thuc_hop_1073 import _nhom
from vagabond.khung.kiem_that.thu_kiem_banh_document import _bang_moi
from vagabond.khung.kiem_that.thu_quyen_bep_lam_764 import _nguoi
from vagabond.khung.kiem_that.thu_tem_nhan_banh_1091 import _kho


def _so_cai():
	return frappe.db.count("GL Entry"), frappe.db.count("Stock Ledger Entry")


def _chan(ham, *a, **k):
	try:
		ham(*a, **k)
	except (frappe.ValidationError, frappe.PermissionError) as e:
		return cau_loi(e) or type(e).__name__
	return ""


def _nho(ten):
	"""Ghi tên phiếu vào sổ dọn của khung."""
	_DA_TAO.append((kiem_kho.DT, ten))


@ca("v1200 quầy: Nhận bánh tự vào đợt nhập, đếm kín, bán tiếp không thành lệch, chốt sang ngày mai đúng số, không sinh bút toán")
def _quay():
	kho, ngay, mai = _kho("Kho quầy thử"), nowdate(), add_days(nowdate(), 1)
	q = {"ma": "K" + chu_thu(6).upper(), "ten": "Quầy thử", "ten_ngan": "Quầy thử", "quay": 1, "bat": 1, "kho_tang": kho}
	a, b = [_mon("%s thử %s" % (t, chu_thu()), _nhom(nb.GOC_HANG)) for t in ("Bánh một", "Bánh hai")]
	ban, so_cai = {}, _so_cai()
	with patch.object(diem_ban, "ds", lambda chi_bat=False: [q]), patch.object(kiem_kho, "da_ban", lambda d, n: dict(ban) if str(n) == str(ngay) else {}):
		ten = kiem_kho.ten_phieu(q["ma"], ngay)
		doc = kiem_kho._lay_hoac_tao(q["ma"], ngay)
		_nho(doc.name); _nho(kiem_kho.ten_phieu(q["ma"], mai))
		doc.append("dong", {"ma_hang": b, "ten_banh": "Bánh hai", "nhap_1": 4, "theo_doi": 1})
		doc.save(ignore_permissions=True)

		nb.ghi_nhan(ngay, kho, cac_dong=json.dumps([{"ma_hang": a, "so_luong": 8}, {"ma_hang": b, "so_luong": 4}]))
		dong = lambda: {r.ma_hang: r for r in frappe.get_doc(kiem_kho.DT, ten).dong}
		la("món mới có ngay đợt 1", cint(dong()[a].nhap_1), 8)
		la("ô quầy gõ tay không bị cộng đè", (cint(dong()[b].nhap_1), cint(dong()[b].nhap_2)), (4, 0))
		m = {x["ma_hang"]: x for x in kiem_kho.bang(q["ma"], ngay)["dong"]}
		la("hỏi cùng chuyến", m[b].get("cho_tra_loi"), [{"dot": 1, "so": 4}])
		la("nhãn lấy từ Nhận bánh", m[a]["tu_nhan"], ["nhap_1"])
		K.tra_loi_chuyen(q["ma"], ngay, b, 1, "nhap_1")
		nb.sua_so(ngay, kho, b, 1, 5)
		la("cùng chuyến: sửa bên Nhận bánh thì đợt đổi theo", cint(dong()[b].nhap_1), 5)
		kiem_kho.bang(q["ma"], ngay)
		la("mở lại bảng không cộng thêm", (cint(dong()[a].nhap_1), cint(dong()[b].nhap_1)), (8, 5))

		ban[a] = 2
		p = {x["ma"]: x for x in K.phieu_dem(q["ma"], ngay)["dong"]}
		la("chưa đếm thì không có số máy", (p[a]["ket"], [x["so"] for x in p[a]["lo"]]), (None, [None]))
		dung("câu trả lời không có số còn", "co_the_ban" not in json.dumps(p) and "da_ban" not in json.dumps(p))
		# v1299: từ 20:00 món chưa đếm không có số Còn ở bảng, ở câu trả lời khi sửa ô, ở khối Món trên sàn.
		toi = get_datetime("%s 20:00:00" % ngay)
		with patch.object(kiem_kho, "now_datetime", lambda: toi):
			m = {x["ma_hang"]: x for x in kiem_kho.bang(q["ma"], ngay)["dong"]}
			la("giấu cả hai món", [(m[x]["an_con"], m[x]["co_the_ban"], m[x]["da_ban"]) for x in (a, b)], [(1, None, None)] * 2)
			la("mã giấu", kiem_kho.ma_an_con(q["ma"], ngay), {a, b})
			la("sửa ô khác cũng không lộ", kiem_kho.luu_o(q["ma"], ngay, a, "hong", 0)["co_the_ban"], None)
			la("màn bán hàng vẫn có số", kiem_kho.con_lai(q["ma"], ngay).get(a), 6)
			K.luu_dem(q["ma"], ngay, json.dumps([{"ma": a, "so": {"kiem_tay": 6}}]))
			m = {x["ma_hang"]: x for x in kiem_kho.bang(q["ma"], ngay)["dong"]}
			la("đếm món a thì chỉ món a hiện", [m[x]["co_the_ban"] for x in (a, b)], [6, None])
			la("mã còn giấu", kiem_kho.ma_an_con(q["ma"], ngay), {b})
		# v1337: món đếm từ sáng thì tối phải đếm lại, không lộ số qua lần đếm cũ; chốt hỏi lại mà chưa ghi gì.
		sang = get_datetime("%s 10:18:00" % ngay)
		with patch.object(kiem_kho, "now_datetime", lambda: toi), patch.object(K, "now_datetime", lambda: toi):
			p = frappe.get_doc(kiem_kho.DT, ten)
			for r in p.dong:
				if r.ma_hang == a:
					r.dem_luc = sang
			p.save(ignore_permissions=True)
			m = {x["ma_hang"]: x for x in kiem_kho.bang(q["ma"], ngay)["dong"]}[a]
			la("bảng: chỉ còn giờ đếm cũ", (m["an_con"], m["co_the_ban"], m["da_kiem"], m["kiem_tay"], m["dem_som"]), (1, None, 0, 0, "10:18"))
			m = {x["ma"]: x for x in K.phieu_dem(q["ma"], ngay)["dong"]}[a]
			la("tấm đếm: như chưa đếm", (m["ket"], m["lo"][0]["so"], m["dem_lai"]), (None, None, "10:18"))
			la("số đếm cũ còn nguyên trong phiếu", (cint(dong()[a].da_kiem), cint(dong()[a].kiem_tay)), (1, 6))
			m = kiem_kho.chot(q["ma"], ngay)
			la("chốt hỏi lại, phiếu vẫn mở", (m.get("dem_lai"), frappe.db.get_value(kiem_kho.DT, ten, "tinh_trang")), (1, kiem_kho.TT_BAN))
			K.luu_dem(q["ma"], ngay, json.dumps([{"ma": a, "so": {"kiem_tay": 6}}]))
			la("đếm lại xong hiện số", {x["ma_hang"]: x for x in kiem_kho.bang(q["ma"], ngay)["dong"]}[a]["co_the_ban"], 6)
		kq = {x["ma"]: x for x in K.luu_dem(q["ma"], ngay, json.dumps([{"ma": a, "so": {"kiem_tay": 6}}, {"ma": b, "so": {"kiem_tay": 0}}]))["dong"]}
		la("món a khớp, món b thiếu 5", (kq[a]["ket"]["lech"], kq[b]["ket"]["lech"], kq[b]["ket"]["may"]), (0, -5, 5))
		ban[a] = 5
		kiem_kho.bang(q["ma"], ngay)
		r = dong()[a]
		la("bán thêm 3 sau lúc đếm", (cint(r.co_the_ban), cint(r.lech), kiem_kho.sau_dem(r)), (3, 0, 3))
		dung("đọc được chỗ lệch thật (đơn, bill)", isinstance(K.cho_lech(q["ma"], ngay, b)["ds"], list))
		K.luu_ly_do(q["ma"], ngay, b, "hong")
		la("lý do", dong()[b].ly_do_lech, "hong")
		dung("lý do lạ bị từ chối", _chan(K.luu_ly_do, q["ma"], ngay, b, "la la"))
		dung("số sai bị từ chối", _chan(K.luu_dem, q["ma"], ngay, json.dumps([{"ma": a, "so": {"kiem_tay": "-1"}}])))
		la("số cũ còn nguyên", cint(dong()[a].kiem_tay), 6)
		kq = kiem_kho.luu_o(q["ma"], ngay, b, "nhap_2", 2)
		la("v1206 quầy nhận thêm sau lúc đếm: bỏ số đếm cũ", (kq.get("dem_lai"), cint(dong()[b].da_kiem), cint(dong()[b].nhap_2)), (1, 0, 2))
		kiem_kho.chot(q["ma"], ngay, dong_y_som=1)
		la("tồn ngày mai", {r.ma_hang: cint(r.ton_dau) for r in frappe.get_doc(kiem_kho.DT, kiem_kho.ten_phieu(q["ma"], mai)).dong if r.ma_hang in (a, b)}.get(a), 3)
		dung("đã chốt thì không đếm nữa", "đã chốt" in _chan(K.luu_dem, q["ma"], ngay, json.dumps([{"ma": a, "so": {"kiem_tay": 1}}])))
		nb.sua_so(ngay, kho, a, 1, 20)
		la("đã chốt thì sổ nhận sửa cũng không đụng bảng", cint(dong()[a].nhap_1), 8)
		la("dòng ở màn Hôm nay", (K.tong_quan(ngay) or {}).get("mau") in ("g", "y"), True)
	la("không sinh dòng sổ cái, sổ kho nào", _so_cai(), so_cai)


def _van_don(ma_don, ma, trang_thai, **k):
	d = frappe.get_doc(dict({"doctype": "Van Don", "pancake_id": ma_don, "ma_don": ma_don, "ngay_giao": nowdate(), "trang_thai": trang_thai,
		"khach": "Khách Thử", "dia_chi": "1 Đường Giả", "kenh": "Shipper nội bộ", "mon": [{"ma_hang": ma, "ten": "Bánh thử", "so_luong": 1}]}, **k))
	d.flags.ignore_mandatory = True
	return _luu(d)


@ca("v1200 tủ Sales: đơn chưa ai chở còn trong tủ, đếm ra lệch đúng, chuyển sang ngày mai theo số đếm; người không có vai bị chặn")
def _sales():
	b, ma = _bang_moi()
	b.append("dong", {"ma_hang": ma, "ten_banh": "Bánh thử", "ton_d1": 3, "sx": 5, "da_dat": 2, "nsx_d1": add_days(b.ngay, -1)})
	x1, x2 = "KTA" + chu_thu(6), "KTB" + chu_thu(6)
	b.don_trong_ngay = json.dumps([[x1, ma, 1, 1], [x2, ma, 1, 1]])
	b.insert(ignore_permissions=True)
	_DA_TAO.append((b.doctype, b.name))
	_van_don(x1, ma, "Chờ giao")
	_van_don(x2, ma, "Đã giao")
	so_cai, ngay = _so_cai(), str(b.ngay)
	# Bảng thử nằm ở ngày xa nên coi ngày đó là hôm nay của ca.
	# v1229: tấm Đếm bánh có thêm bánh mùa, ca này không được đọc mùa thật của site.
	with patch.object(K, "getdate", lambda *a: getdate(*a) if a and a[0] is not None else getdate(ngay)), patch.object(mua_vu, "mua_dang_chay", lambda *a: []):
		p = [x for x in K.phieu_dem("SALES", ngay)["dong"] if x["ma"] == ma][0]
		la("chưa đếm: hai ngày làm, không số máy", (p["ket"], [x["o"] for x in p["lo"]]), (None, ["dem_d1", "dem_sx"]))
		dung("thiếu một ngày làm thì chưa ghi", "nhiều ngày làm" in _chan(K.luu_dem, "SALES", ngay, json.dumps([{"ma": ma, "so": {"dem_sx": 5}}])))
		k = [x for x in K.luu_dem("SALES", ngay, json.dumps([{"ma": ma, "so": {"dem_d1": 1, "dem_sx": 5}}]))["dong"] if x["ma"] == ma][0]["ket"]
		la("vào tủ 8, đã đi 1, còn 7, đếm 6", (k["may"], k["dem"], k["lech"]), (7, 6, -1))
		d = frappe.get_doc("Kiem Banh Ngay", b.name).dong[0]
		la("ô ghi thật trong cơ sở dữ liệu", (cint(d.da_dem), cint(d.dem_d1), cint(d.dem_sx), cint(d.dem_roi), cint(d.chua_roi), d.dem_boi), (1, 1, 5, 1, 1, frappe.session.user))
		la("ô tồn và Bếp làm giữ nguyên", (cint(d.ton_d1), cint(d.sx), cint(d.co_the_ban)), (3, 5, 6))
		la("ngày mai: 6 cái, bớt 1 bánh khách chưa lấy", [x[1] for x in kiem_banh.chuyen_ton(d, getdate(ngay), 2)], [0, 0, 5])
		chu = json.dumps(K.cho_lech("SALES", ngay, ma)["ds"], ensure_ascii=False)
		dung("đọc được chỗ lệch: " + chu, isinstance(chu, str))
		with patch.object(K, "_mo", lambda *a, **k: frappe.get_doc("Kiem Banh Ngay", b.name)):
			chu = json.dumps(K.cho_lech("SALES", nowdate(), ma)["ds"], ensure_ascii=False)
		dung("chỉ đúng đơn chưa bấm giao, bỏ đơn đã giao: " + chu, x1 in chu and x2 not in chu)
		doc = frappe.get_doc("Kiem Banh Ngay", b.name)
		x4 = "KTD" + chu_thu(6)
		v4 = _van_don(x4, ma, "Đang giao", roi_bep_luc=frappe.utils.now_datetime())
		doc.don_trong_ngay = json.dumps([[x4, ma, 1, 1]])
		frappe.db.set_value("Van Don", v4.name, "trang_thai", "Huỷ")
		kiem_banh.dat_chua_roi(doc)
		la("huỷ vận đơn sau khi bánh đi: đã rời tủ", cint(doc.dong[0].chua_roi), 0)
		frappe.db.set_value("Van Don", v4.name, "roi_bep_luc", None)
		kiem_banh.dat_chua_roi(doc)
		la("huỷ vận đơn khi bánh chưa đi: còn trong tủ", cint(doc.dong[0].chua_roi), 1)
		x3 = "KTC" + chu_thu(6)
		_van_don(x3, ma, "Không giao được", roi_bep_luc=frappe.utils.now_datetime(), ly_do_loi="Khách thử không nghe máy")
		la("không giao được sau khi đi: đã rời tủ", [(x["ma"], x["roi"]) for x in K._don_van_don(nowdate(), nowdate(), ma, ("Không giao được",))], [(x3, 1)])
		la_ai, truoc = _nguoi("khong-vai", []), frappe.session.user
		try:
			frappe.set_user(la_ai)
			dung("người không có vai không ghi được", _chan(K.luu_dem, "SALES", ngay, json.dumps([{"ma": ma, "so": None}])))
			luot = K._luot
			K._luot = lambda: dung("người không có vai không được tốn lượt đọc ảnh", False)
			try:
				for ham, them in ((K.doc_phieu, ("/private/files/x.jpg",)), (K.phieu_dem, ()), (K.cho_lech, (ma,)), (K.luu_ly_do, (ma, "hong"))):
					dung("người không có vai bị chặn vì quyền: " + ham.__name__, "chưa có quyền" in _chan(ham, "SALES", ngay, *them))
			finally:
				K._luot = luot
		finally:
			frappe.set_user(truoc)
		la("số đếm còn nguyên", cint(frappe.db.get_value("Kiem Banh Dong", d.name, "dem_sx")), 5)
		doc = frappe.get_doc("Kiem Banh Ngay", b.name)
		doc.dong[0].sx = 9
		doc.save(ignore_permissions=True)
		x = frappe.get_doc("Kiem Banh Ngay", b.name).dong[0]
		la("v1206 bếp làm thêm sau lúc đếm: bỏ số đếm cũ", (cint(x.sx), cint(x.da_dem), cint(x.dem_sx), x.dem_luc), (9, 0, 0, None))
	la("không sinh dòng sổ cái, sổ kho nào", _so_cai(), so_cai)
