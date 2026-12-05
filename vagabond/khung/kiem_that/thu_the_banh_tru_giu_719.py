"""v719 bench: chỗ giữ bánh của đơn web đọc bằng SQL thật, và đơn web đi theo đúng đơn Pancake của nó.

Không đọc, không sửa bản ghi thật (luật bench #592): mọi đơn web của ca nhận
bánh năm 2099, và các phép đọc được đặt "hôm nay" là một ngày năm 2099, nên cửa
sổ ngày của câu SQL chỉ chứa bản ghi của ca. Mỗi ca chốt lại điều đó bằng cách
so toàn bộ kết quả đọc với đúng các đơn ca vừa tạo. Đơn Pancake trong ca là dữ
liệu GIẢ dựng tại chỗ, không gọi Pancake. Ca không gọi doi_chieu() hay chay()
(hai hàm đó commit theo từng đơn); ca gọi ap_dung(), bước làm việc thật bên trong.
"""
import json
from datetime import date

import frappe

from vagabond import doi_chieu_don_web as dc
from vagabond import don_web
from vagabond import giu_ton_web as g
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la

NAY = date(2099, 1, 10)
MA_A, MA_B = "KT719-A", "KT719-B"


def _don_web(ngay, dong, pid, da_dem=False, trang_thai="Da nhan"):
	snap = {"mon": [], "nguoi_dat": {"ho_ten": "Khách kiểm 719", "dien_thoai": "0909719719"}, "thanh_toan": "atm",
		"phi": {"trang_thai": "tu_lay", "phi_khach": 0}, "gioi_thieu_sdt": "", g.O: {"dong": dong, "da_dem": da_dem}}
	b = don_web.tao_ban_ghi("KiemThat719" + frappe.generate_hash(length=16), {
		"ho_ten": "Khách kiểm 719", "dien_thoai": "0909719719", "ngay_nhan": ngay + " 10:00:00", "tu_lay": 1,
		"thanh_toan": "atm", "tien_banh": 100000, "phi_khach": 0, "phi_ahamove": 0, "tiem_chiu_phi": 0,
		"mien_phi_giao": 0, "trang_thai_phi": "tu_lay", "khoa_chong_trung": "kt719" + frappe.generate_hash(length=20),
		"snapshot": json.dumps(snap, ensure_ascii=False)})
	_DA_TAO.append((b.doctype, b.name))
	frappe.db.set_value(don_web.DOCTYPE, b.name, {"trang_thai": trang_thai, "pancake_id": pid, "pancake_display_id": pid}, update_modified=False)
	return b.name


def _pc(pid, status, ngay, **hang):
	return {"id": pid, "status": status, "estimate_delivery_date": ngay,
		"items": [{"variation_info": {"display_id": m.replace("_", "-")}, "quantity": n} for m, n in hang.items()]}


def _doc(ten):
	r = frappe.db.get_value(don_web.DOCTYPE, ten, ["trang_thai", "ly_do", "snapshot", g.O_NGAY], as_dict=True)
	return r.trang_thai, r.ly_do or "", json.loads(r.snapshot or "{}").get(g.O), str(r.get(g.O_NGAY) or "")[:10]


@ca("v719 bench: chua_dem đọc bằng SQL thật theo cột ngày nguồn có chỉ mục; chỉ đơn còn hiệu lực và chưa đếm; cửa sổ từ hôm nay tới ngày thứ ba")
def _chua_dem():
	la("trước khi tạo: cửa sổ năm 2099 không có bản ghi nào (không đụng đơn thật)", g.chua_dem(NAY), {})
	_don_web("2099-01-11", {MA_A: 1}, "KT719-P1")
	_don_web("2099-01-12", {MA_A: 2, MA_B: 1}, "KT719-P2")
	_don_web("2099-01-12", {MA_A: 5}, "KT719-P3", da_dem=True)
	_don_web("2099-01-12", {MA_A: 9}, "KT719-P4", trang_thai="Da huy")
	_don_web("2099-01-14", {MA_A: 7}, "KT719-P5")
	la("cột ngày nguồn do máy ghi lúc tạo đơn", frappe.db.count(don_web.DOCTYPE, {g.O_NGAY: ["between", ["2099-01-11", "2099-01-14"]]}), 5)
	theo = g.chua_dem(NAY)
	la("đúng các đơn của ca: bỏ đơn đã đếm, đơn đã huỷ, đơn ngày thứ tư", theo, {"2099-01-11": {MA_A: 1}, "2099-01-12": {MA_A: 2, MA_B: 1}})
	la("ngày mai trừ 1", g.giu_cho_ngay(theo, date(2099, 1, 11), NAY), {MA_A: 1})
	la("ngày kia trừ đơn của cả ba ngày tới", g.giu_cho_ngay(theo, date(2099, 1, 12), NAY), {MA_A: 3, MA_B: 1})


@ca("v719 bench hướng B: Pancake xoá đơn thì đơn web lưu thật sang Đã huỷ và thôi giữ bánh; đơn Đã ghi sổ giữ trạng thái, chỉ nhả chỗ giữ; đơn khác mã không đụng")
def _huy():
	khong_rf = lambda ma, ng: False
	a = _don_web("2099-01-12", {MA_A: 1}, "KT719-H1")
	b = _don_web("2099-01-12", {MA_A: 2}, "KT719-H2", trang_thai="Da ghi so")
	c = _don_web("2099-01-12", {MA_A: 4}, "KT719-H3")
	la("trước: ba đơn giữ 7", g.chua_dem(NAY), {"2099-01-12": {MA_A: 7}})
	la("đơn Pancake khác mã: không kết luận", dc.ap_dung(a, _pc("KT719-KHAC", 7, "2099-01-12T03:00:00"), NAY, khong_rf), "")
	la("xoá bên Pancake (7)", dc.ap_dung(a, _pc("KT719-H1", 7, "2099-01-12T03:00:00", KT719_A=1), NAY, khong_rf), "huy")
	tt, ly_do, _giu, _ng = _doc(a)
	la("đơn web Đã huỷ kèm lý do của máy", (tt, ly_do), ("Da huy", dc.LY_DO_HUY))
	la("huỷ bên Pancake (6) với đơn Đã ghi sổ", dc.ap_dung(b, _pc("KT719-H2", 6, "2099-01-12T03:00:00", KT719_A=2), NAY, khong_rf), "nha")
	la("đơn Đã ghi sổ giữ trạng thái, hết chỗ giữ, cột ngày nguồn trống", _doc(b), ("Da ghi so", "", None, ""))
	la("sau: chỉ còn đơn thứ ba giữ 4", g.chua_dem(NAY), {"2099-01-12": {MA_A: 4}})
	la("chạy lại: không đổi gì thêm", (dc.ap_dung(a, _pc("KT719-H1", 7, "2099-01-12T03:00:00"), NAY, khong_rf),
		dc.ap_dung(b, _pc("KT719-H2", 6, "2099-01-12T03:00:00"), NAY, khong_rf)), ("", ""))
	dung("đơn thứ ba không bị đụng", _doc(c)[0] == "Da nhan")


@ca("v719 bench: sửa món và dời ngày bên Pancake thì chỗ giữ và cột ngày nguồn trong cơ sở dữ liệu đổi theo; lần lưu sau của đơn không ghi đè chỗ giữ mới")
def _doi():
	khong_rf = lambda ma, ng: False
	a = _don_web("2099-01-12", {MA_A: 1, MA_B: 1}, "KT719-D1")
	la("không đổi gì thì không ghi", dc.ap_dung(a, _pc("KT719-D1", 1, "2099-01-12T03:00:00", KT719_A=1, KT719_B=1), NAY, khong_rf), "")
	la("sửa món: A lên 3, bỏ B", dc.ap_dung(a, _pc("KT719-D1", 1, "2099-01-12T03:00:00", KT719_A=3), NAY, khong_rf), "doi")
	la("chỗ giữ theo món mới", g.chua_dem(NAY), {"2099-01-12": {MA_A: 3}})
	la("dời sang 13/01", dc.ap_dung(a, _pc("KT719-D1", 1, "2099-01-13T03:00:00", KT719_A=3), NAY, khong_rf), "doi")
	la("bản ghi: trạng thái giữ nguyên, chỗ giữ và cột ngày nguồn sang ngày mới", _doc(a),
		("Da nhan", "", {"dong": {MA_A: 3}, "da_dem": False, "ngay_nguon": "2099-01-13"}, "2099-01-13"))
	la("ngày 12 thôi trừ, ngày 13 trừ 3", g.chua_dem(NAY), {"2099-01-13": {MA_A: 3}})
	# Lần lưu sau của chính đơn đó (Sales ghi chú, đối soát) đi qua bao_ve: không được trả chỗ giữ về bản cũ.
	d = frappe.get_doc(don_web.DOCTYPE, a)
	d.flags.ignore_permissions = True
	d.ly_do = "ghi chú kiểm 719"
	d.save(ignore_permissions=True)
	la("sau lần lưu khác: chỗ giữ mới còn nguyên", _doc(a)[2:], ({"dong": {MA_A: 3}, "da_dem": False, "ngay_nguon": "2099-01-13"}, "2099-01-13"))
	la("dời ra ngoài ba ngày tới: thôi tính vào cửa sổ, vẫn nhớ ngày mới", (dc.ap_dung(a, _pc("KT719-D1", 1, "2099-02-20T03:00:00", KT719_A=3), NAY, khong_rf),
		g.chua_dem(NAY), _doc(a)[3]), ("doi", {}, "2099-02-20"))


@ca("v720 bench (Codex #658 P2): bỏ món rồi thêm lại qua hai lượt ap_dung trên bản ghi thật thì suất được giữ lại; khối goc lưu trong cơ sở dữ liệu và còn sau một lần lưu khác")
def _bo_roi_them_lai():
	khong_rf = lambda ma, ng: False
	a = _don_web("2099-01-12", {MA_A: 1, MA_B: 1}, "KT719-G1")
	la("bỏ A", dc.ap_dung(a, _pc("KT719-G1", 1, "2099-01-12T03:00:00", KT719_B=1), NAY, khong_rf), "doi")
	la("chỉ còn giữ B", g.chua_dem(NAY), {"2099-01-12": {MA_B: 1}})
	d = frappe.get_doc(don_web.DOCTYPE, a)
	d.flags.ignore_permissions = True
	d.ly_do = "ghi chú kiểm 720"
	d.save(ignore_permissions=True)
	goc = json.loads(frappe.db.get_value(don_web.DOCTYPE, a, "snapshot")).get(g.O_GOC)
	la("goc còn sau lần lưu khác, nhớ cả A", (goc or {}).get("ma"), {MA_A: {"k": "o", "n": "2099-01-12"}, MA_B: {"k": "o", "n": "2099-01-12"}})
	la("thêm lại A", dc.ap_dung(a, _pc("KT719-G1", 1, "2099-01-12T03:00:00", KT719_A=1, KT719_B=1), NAY, khong_rf), "doi")
	la("giữ lại cả A", g.chua_dem(NAY), {"2099-01-12": {MA_A: 1, MA_B: 1}})
