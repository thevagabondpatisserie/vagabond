"""v1337 ca TÍCH HỢP cho sổ xe giao hàng.

Hỏi điều bản giả không trả lời được: các ô mới có thật trên ba doctype, người giữ xe không mang vai giao hàng vẫn khai
được còn người khác thì không, gửi hai lần cùng ảnh chỉ ra một khoản, ảnh riêng tư được gắn vào đúng khoản, khoản từ
chối rời lịch sử xe, tin nhắc không lặp, và KHÔNG có bút toán nào sinh ra. Người dùng, xe, khoản khai đều GIẢ của ca.
"""

import uuid
from unittest.mock import patch

import frappe
from frappe.utils import CallbackManager

from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_bao_tri_838 import DIEM, bo_phan_ca
from vagabond.khung.kiem_that.thu_tai_san_ban_giao_889 import _nguoi


def _anh(tag, i):
	"""Một ảnh riêng tư chưa gắn phiếu nào, do người đang đăng nhập tải lên."""
	f = frappe.get_doc({"doctype": "File", "file_name": "kiem1337-%s-%d.txt" % (tag, i), "is_private": 1, "content": "anh gia %s %d" % (tag, i)})
	f.insert(ignore_permissions=True)
	nen._DA_TAO.append(("File", f.name))
	return f.name, f.file_url


def _bi_chan(ham, *a, **k):
	try:
		ham(*a, **k)
	except (frappe.PermissionError, frappe.ValidationError):
		return True
	return False


@ca("v1337 thật: người giữ xe khai xăng, thay nhớt; gửi lại không ra khoản thứ hai; lịch sử, hạn nhớt, tin nhắc đúng; người khác bị chặn; không có bút toán")
def _vong_doi():
	from vagabond import bao_tri as bt
	from vagabond import kenh_zalo as kz
	from vagabond import so_xe as sx
	from vagabond import tai_san_ban_giao as ts
	from vagabond import van_don as vd

	goc, tag = frappe.session.user, uuid.uuid4().hex[:6]
	u1, nv1 = _nguoi(tag, 1)
	u2, _nv2 = _nguoi(tag, 2)
	bp = bo_phan_ca()
	hn = frappe.utils.nowdate()
	so_gl = frappe.db.count("GL Entry")
	ngay = lambda n: frappe.utils.add_days(hn, n)  # noqa: E731
	try:
		with patch.object(bt, "_diem", return_value=DIEM), patch.object(bt, "_kiem_anh_co", return_value=None):
			m = bt.luu_may(du_lieu={"ten_may": "Xe kiểm %s" % tag, "loai": "Xe tay ga", "nhom": sx.NHOM_XE, "diem": "KIEM838", "bo_phan_dung": bp["quay"],
				"bien_so": "KIEM %s" % tag, "km_dau": "10000", "km_nhot": "1000", "dung_tich_binh": "5", "han_bao_hiem": ngay(3)})
			xe = m["name"]
			frappe.db.sql("update `tabVagabond Thiet Bi` set creation=%s where name=%s", (ngay(-25) + " 08:00:00", xe))
			la("ô xe lưu đủ, không nhắc vệ sinh", (m["bien_so"], m["km_dau"], m["km_nhot"], m["han_bao_hiem"], m["chu_ky_ngay"]),
				("KIEM %s" % tag.upper(), "10000", "1000", ngay(3), 0))
			dung("trùng biển số bị chặn", _bi_chan(bt.luu_may, du_lieu={"ten_may": "Xe khác", "loai": "Xe số", "nhom": sx.NHOM_XE, "diem": "KIEM838",
				"bo_phan_dung": bp["quay"], "bien_so": "kiem %s" % tag}))
			_f, cv = _anh(tag, 9)
			bt.luu_may(name=xe, du_lieu=dict({k: m[k] for k in ("ten_may", "loai", "nhom", "diem", "bo_phan_dung", "bien_so", "km_dau", "km_nhot", "dung_tich_binh", "han_bao_hiem")},
				anh_ca_vet=cv, noi_giu_ca_vet="Tủ hồ sơ giả"))
			la("cà vẹt gắn đúng xe", frappe.db.get_value("File", _f, ["attached_to_doctype", "attached_to_name"]), ("Vagabond Thiet Bi", xe))
			r = ts.ban_giao(may=xe, du_lieu=frappe.as_json({"nhan_vien": nv1, "mon_kem": "Chìa khoá", "anh_giao_1": "/files/kiem1337.jpg", "tu": ""}))
			frappe.set_user(u1)
			dung("chưa nhận xe thì chưa khai được", _bi_chan(vd.tao_chi_phi, sx.XANG, 100000, xe=xe))
			ts.nhan(ma=r["cho"]["ma"], dong_y=1)
			f1, a1 = _anh(tag, 1)
			f2, a2 = _anh(tag, 2)
			cp = vd.tao_chi_phi(sx.XANG, 100000, ngay=ngay(-10), file_url=a1, xe=xe, so_km="10600", so_lit="4,5", anh_km=a2)
			nen._DA_TAO.append(("Chi Phi Shipper", cp))
			la("gửi lại cùng ảnh trả đúng khoản cũ", vd.tao_chi_phi(sx.XANG, 100000, ngay=ngay(-10), file_url=a1, xe=xe, so_km="10600", so_lit="4,5"), cp)
			la("ô trên khoản khai", frappe.db.get_value("Chi Phi Shipper", cp, ["xe", "so_km", "so_lit", "trang_thai", "shipper"]), (xe, "10600", 4.5, "Chờ duyệt", u1))
			la("hai ảnh gắn đúng khoản", [frappe.db.get_value("File", f, "attached_to_name") for f in (f1, f2)], [cp, cp])
			ds = vd.chi_phi_danh_sach()
			la("người giữ xe chỉ thấy khoản của mình", {x["shipper"] for x in ds["rows"]}, {u1})
			la("xe mình giữ đứng đầu danh sách", (ds["xe"][0]["ma"], ds["xe"][0]["cua_toi"]), (xe, 1))
			sx.xem_anh(xe, "anh_ca_vet")
			la("người giữ xe mở được ảnh cà vẹt", bytes(frappe.local.response.filecontent), b"anh gia %s 9" % tag.encode())
			bt.ghi(xe, loai=sx.GHI_KM, du_lieu=frappe.as_json({"so_km": "11200"}))
			ct = bt.chi_tiet(xe)
			muc = {x["k"]: x["tt"] for x in ct["xe"]["muc"]}
			la("chạy 1.200 km, chu kỳ 1.000: trễ nhớt; bảo hiểm còn 3 ngày", (muc["nhot"], muc["bao_hiem"], ct["tt"]), (sx.QUA, sx.SAP, bt.TT_QUA_HAN))
			la("Việc cần làm của người giữ xe", sorted(x["muc"] for x in sx.viec(u1, set()) if x["ma"] == xe), ["bao_hiem", "nhot"])
			frappe.set_user(u2)
			dung("người không giữ xe không khai được", _bi_chan(vd.tao_chi_phi, sx.XANG, 100000, xe=xe))
			dung("người không giữ xe không ghi km được", _bi_chan(bt.ghi, xe, loai=sx.GHI_KM, du_lieu=frappe.as_json({"so_km": "11300"})))
			ct = bt.chi_tiet(xe)
			dung("người không giữ xe không thấy tiền, giấy tờ của xe", not {"tong", "giay", "lich_su"} & set(ct["xe"]) and cv not in frappe.as_json(ct))
			dung("người không giữ xe không mở được ảnh cà vẹt", _bi_chan(sx.xem_anh, xe, "anh_ca_vet"))
			dung("không gắn được ảnh của người khác vào khoản mình", _bi_chan(sx.kiem_anh, a1))
			frappe.set_user(goc)
			# Cờ ca kiểm chặn cả việc ghi sổ tin; ở đây cần sổ tin thật để biết có nhắc lặp không. Việc sau commit bỏ hết, không gì gửi ra ngoài.
			co, frappe.flags.vagabond_kiem_that = frappe.flags.vagabond_kiem_that, False
			try:
				with patch.object(kz, "_bat", return_value=True), patch.object(kz, "_xep", return_value=None), \
						patch.object(frappe.db, "after_commit", CallbackManager()):
					la("lượt nhắc đầu: nhớt, bảo hiểm", sx.nhac(hn, [xe]), 2)
					la("chạy lại trong ngày không nhắc nữa", sx.nhac(hn, [xe]), 0)
			finally:
				frappe.flags.vagabond_kiem_that = co
			la("tin gửi đúng người giữ xe", set(frappe.get_all("Vagabond Tin Kenh", filters={"ma_tin": "kho_xe_giao", "nguon": xe}, pluck="nguoi_giu")), {u1})
			bt.ghi(xe, loai=sx.GHI_DUONG, du_lieu=frappe.as_json({"hang_muc": [sx.HM_NHOT], "so_km": "11250", "so_tien": "150.000"}))
			ct = bt.chi_tiet(xe)
			la("thay nhớt xong thì hết trễ", {x["k"]: x["tt"] for x in ct["xe"]["muc"]}["nhot"], sx.DUNG)
			la("lịch sử gộp đủ ba dòng, chi 12 tháng", (len(ct["xe"]["lich_su"]), ct["xe"]["tong"]["nam_tien"]), (3, 250000))
			# Codex PR 1413: nhật ký máy nằm ngoài khối xe cũng mang tiền, người không giữ xe không được thấy.
			frappe.set_user(u2)
			ct = bt.chi_tiet(xe)
			la("người không giữ xe: nhật ký không có tiền, người làm, ảnh", ([sorted(k for k, v in g.items() if v) for g in ct["ghi"]], ct["chi_phi_nam"], "150000" in frappe.as_json(ct)),
				([["loai_ghi", "luc", "name", "ngay"]] * 2, 0, False))
			frappe.set_user(goc)
			la("Kho vẫn thấy tiền trong nhật ký", max(g["so_tien"] for g in bt.chi_tiet(xe)["ghi"]), 150000)
			# Codex PR 1413 vòng 2: khoản sửa bằng đường lưu chuẩn (Desk, API) cũng phải qua bộ chuẩn hoá.
			d1 = frappe.get_doc("Chi Phi Shipper", cp)
			d1.so_km = "10.650 km"
			dung("lưu thẳng chứng từ với số km lạ bị chặn", _bi_chan(d1.save))
			d1 = frappe.get_doc("Chi Phi Shipper", cp)
			d1.so_km = "10.650"
			d1.save()
			la("lưu thẳng chứng từ thì số km được chuẩn hoá", frappe.db.get_value("Chi Phi Shipper", cp, ["so_km", "so_lit"]), ("10650", 4.5))
			frappe.db.set_value("Chi Phi Shipper", cp, "so_km", "hỏng", update_modified=False)
			la("một dòng hỏng sẵn không làm đứng danh sách máy", [x["name"] for x in bt.tinh_ca_so(ten_may=[xe])], [xe])
			m0 = bt.luu_may(du_lieu={"ten_may": "Xe mới %s" % tag, "loai": "Xe số", "nhom": sx.NHOM_XE, "diem": "KIEM838", "bo_phan_dung": bp["quay"],
				"bien_so": "MOI %s" % tag, "km_dau": "0"})
			la("xe mới 0 km lưu rồi đọc lại vẫn là 0", (m0["km_dau"], m0["xe"]["km_cuoi"]), ("0", 0))
			vd.duyet_chi_phi(cp, "tu_choi", ghi_chu="ca kiểm")
			la("khoản bị từ chối rời lịch sử xe", bt.chi_tiet(xe)["xe"]["tong"]["nam_tien"], 150000)
			la("không có bút toán nào", frappe.db.count("GL Entry"), so_gl)
	finally:
		frappe.set_user(goc)
