"""v948 Bill bếp: ca tích hợp THẬT trên ERPNext (không ghi sổ kế toán, không ghi kho).

Hỏi điều bản giả không trả lời được: gửi và huỷ Yêu cầu sản xuất THẬT thì hàng đợi đúng chưa, giao
việc cho chương trình in, mất tích rồi giao lại, in lại, phân quyền, khoá. Cài đặt khoá chạy trên
tên giả (singles_rieng). Máy in của ca là dữ liệu giả đưa vào `_may_dang_bat`, không đụng cấu hình máy
in của site; mọi hàm quét hàng đợi nhận danh sách phiếu của ca (_PHIEU), không đụng bill thật.
"""

import base64
import uuid
from unittest.mock import patch

import frappe
from frappe.utils import add_days, add_to_date, now_datetime, nowdate

from vagabond import in_bep
from vagabond import in_bep_thuan as t
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_ma_cap_so import _mon_thu

P, B, L = t.CAC_BEP


_PHIEU = []  # phiếu của ca đang chạy
_MAY = {}    # máy in giả của ca đang chạy


def rieng(**bat):
	"""Ca chạy với đúng các máy in giả nêu ở đây. Bill NGOÀI ca được dựng sẵn (đang chờ, cũ 90 ngày
	đã xong) và phải còn nguyên sau ca: bằng chứng hàm quét không chạm dữ liệu của site."""
	def boc(ham):
		def chay():
			_PHIEU.clear()
			_MAY.clear()
			for bep, ip in bat.items():
				_MAY[{"p": P, "b": B}[bep]] = frappe._dict(ip=ip, cong=9100, keu=1)
			ngoai = [in_bep._them("KT948-NGOAI-" + uuid.uuid4().hex[:8], P, t.MOI) for _ in range(2)]
			frappe.db.sql("update `tabVagabond Bill Bep` set creation = %s where name in %s", (add_days(now_datetime(), -90), ngoai))
			frappe.db.sql("update `tabVagabond Bill Bep` set trang_thai = %s where name = %s", (t.DA, ngoai[1]))

			def chup():
				bill = frappe.db.sql("select * from `tabVagabond Bill Bep` where name in %s order by name", (ngoai,))
				return bill, frappe.db.sql("select * from `tabVagabond May In Bep` order by name")

			truoc = chup()
			with patch.object(in_bep, "_may_dang_bat", lambda: dict(_MAY)):
				ham()
			la("bill ngoài ca và cấu hình máy in của site giữ nguyên", chup(), truoc)
		return chay
	return boc


def _giao(luc=None):
	return in_bep._giao_viec(luc or now_datetime(), chi=_PHIEU)


def _phieu(bep, ngay=None, so_mon=1, gui=True):
	from vagabond.khung.kiem_that.thu_tra_thieu_639 import _kho, _luu

	ct, tag = cong_ty(), uuid.uuid4().hex[:4].upper()
	kho = _kho(ct, "YC")
	ngay = ngay or nowdate()
	mr = frappe.get_doc(dict(doctype="Material Request", material_request_type="Manufacture", company=ct,
		transaction_date=min(str(ngay), nowdate()), schedule_date=ngay, set_warehouse=kho, custom_bep_nhan=bep,
		items=[dict(item_code=_mon_thu("KT948-%d-%s" % (i, tag)), qty=i + 1, warehouse=kho, schedule_date=ngay) for i in range(so_mon)]))
	_luu(mr)
	_PHIEU.append(mr.name)
	if gui:
		mr.submit()
	return mr


def _bill(mr):
	return frappe.get_all(in_bep.BILL, filters={"phieu": mr.name}, fields=["name", "bep", "loai", "lan", "trang_thai", "loi", "nghi_trung"],
		order_by="bep, loai, lan", limit_page_length=0)


def _tt(mr):
	return [(b.bep, b.loai, b.lan, b.trang_thai) for b in _bill(mr)]


def _xong(v):
	return in_bep._ghi_ket_qua({"id": v["id"], "giao": v["giao"], "ok": 1})


@ca("v948 gửi Yêu cầu sản xuất thật: vào đúng bếp đang bật máy; phiếu nháp và phiếu loại khác không ra bill; giao việc rồi báo đã in")
@rieng(p="192.168.1.50", b="192.168.1.51")
def _gui():
	la("phiếu nháp chưa có bill", _tt(_phieu(P, gui=False)), [])
	la("bếp chưa có máy", _tt(_phieu(L)), [])
	mr = _phieu(P, so_mon=12)
	hai = _phieu("Cả hai bếp")
	la("đúng bếp mình", _tt(mr), [(P, t.MOI, 1, t.CHO)])
	la("cả hai bếp", sorted(x[0] for x in _tt(hai)), sorted([P, B]))
	viec = _giao()
	la("giao đủ ba bill", len(viec), 3)
	la("đúng máy in", sorted((v["bep"], v["ip"], v["cong"]) for v in viec),
		sorted([(P, "192.168.1.50", 9100)] * 2 + [(B, "192.168.1.51", 9100)]))
	dung("lệnh máy in thật", all(base64.b64decode(v["lenh"]).startswith(b"\x1b@\x1dv0") for v in viec))
	la("đang in thì không giao tiếp cho máy khác", _giao(), [])
	khoi = in_bep.khoi_bill(frappe.get_doc(in_bep.BILL, _bill(mr)[0].name))
	la("bill đủ 12 món", len([k for k in khoi if k[0] == "mon"]), 12)
	la("cần hôm nay là GẤP", khoi[0], ("dai", "GẤP"))
	for v in viec:
		_xong(v)
	la("đã in", {x[3] for x in _tt(mr) + _tt(hai)}, {t.DA})


@ca("v948 chương trình in mất tích: hết hạn thì giao lại kèm lời nhắc; báo hỏng của lượt cũ không phá lượt mới; hết giấy thì thử lại sau")
@rieng(p="192.168.1.50")
def _giao_lai():
	mr = _phieu(P)
	v1 = _giao()[0]
	luc = add_to_date(now_datetime(), seconds=in_bep.GIU_VIEC + 5)
	v2 = _giao(luc)[0]
	la("cùng bill, lượt giao khác", (v1["id"] == v2["id"], v1["giao"] == v2["giao"]), (True, False))
	la("đánh dấu có thể đã ra giấy", _bill(mr)[0].nghi_trung, 1)
	in_bep._ghi_ket_qua({"id": v1["id"], "giao": v1["giao"], "ok": 0, "loi": "cũ"})
	la("lượt cũ báo hỏng không đổi gì", _tt(mr), [(P, t.MOI, 1, t.DANG)])
	in_bep._ghi_ket_qua({"id": v2["id"], "giao": v2["giao"], "ok": 0, "loi": "Máy in hết giấy"})
	la("hết giấy thì chờ in lại", (_bill(mr)[0].trang_thai, _bill(mr)[0].loi), (t.CHO, "Máy in hết giấy"))
	la("chưa tới giờ thử lại", _giao(), [])
	v3 = _giao(add_to_date(now_datetime(), seconds=in_bep.THU_LAI + 5))[0]
	_xong(v1)
	la("lượt cũ báo ĐÃ IN thì nhận, giấy đã ra thật", _tt(mr), [(P, t.MOI, 1, t.DA)])
	in_bep._ghi_ket_qua({"id": v3["id"], "giao": v3["giao"], "ok": 0, "loi": "muộn"})
	la("báo hỏng muộn không kéo bill đã in về chờ", _tt(mr), [(P, t.MOI, 1, t.DA)])


@ca("v948 huỷ phiếu: chưa in thì bỏ, đã in thì ra bill HUỶ; huỷ không bị chặn")
@rieng(p="192.168.1.50")
def _huy():
	chua = _phieu(P)
	chua.cancel()
	la("chưa in: bỏ, không tờ nào", _tt(chua), [(P, t.MOI, 1, t.BO)])
	roi = _phieu(P)
	_xong(_giao()[0])
	roi.cancel()
	la("đã in: thêm bill huỷ", sorted(_tt(roi)), sorted([(P, t.MOI, 1, t.DA), (P, t.HUY, 1, t.CHO)]))
	v = _giao()
	la("bill huỷ được giao", len(v), 1)
	la("dải HUỶ", in_bep.khoi_bill(frappe.get_doc(in_bep.BILL, v[0]["id"]))[0], ("dai", "HUỶ"))
	_xong(v[0])
	in_bep.in_lai(v[0]["id"])
	la("in lại phiếu đã huỷ vẫn là bill HUỶ", [x for x in _tt(roi) if x[3] == t.CHO], [(P, t.HUY, 2, t.CHO)])


@ca("v948 qua ngày cần từ hôm trước thì không in bù; phiếu lỗi hàng đợi không chặn ghi sổ")
@rieng(p="192.168.1.50")
def _qua_ngay():
	cu, con = _phieu(P), _phieu(P, add_days(nowdate(), 1))
	for mr, ngay in ((cu, add_days(nowdate(), -1)), (con, nowdate())):
		frappe.db.set_value("Material Request", mr.name, "schedule_date", ngay, update_modified=False)
		frappe.db.sql("update `tabVagabond Bill Bep` set creation = %s where phieu = %s", (add_days(now_datetime(), -1), mr.name))
	v = _giao()
	la("chỉ in phiếu còn hạn", [frappe.db.get_value(in_bep.BILL, x["id"], "phieu") for x in v], [con.name])
	la("phiếu cũ bỏ qua có lý do", (_bill(cu)[0].trang_thai, _bill(cu)[0].loi), (t.BO, "Đã qua ngày cần"))
	loi = []
	with patch.object(in_bep, "_them", side_effect=ValueError("hỏng thử")), patch.object(frappe, "log_error", lambda *a, **k: loi.append(1)):
		mr = _phieu(P)
	la("phiếu vẫn ghi sổ, lỗi được ghi lại", (mr.docstatus, len(loi)), (1, 1))


@ca("v948 in lại: bấm hai lần chỉ thêm một tờ; bếp tắt máy thì báo cách gỡ; vai ngoài bếp bị chặn")
@rieng(p="192.168.1.50")
def _in_lai():
	mr = _phieu(P)
	ten = _bill(mr)[0].name
	la("đang chờ thì không xếp thêm", in_bep.in_lai(ten)["xep"], 0)
	_xong(_giao()[0])
	la("lần đầu xếp, lần hai không", (in_bep.in_lai(ten)["xep"], in_bep.in_lai(ten)["xep"]), (1, 0))
	la("một tờ mới lần 2", _tt(mr), [(P, t.MOI, 1, t.DA), (P, t.MOI, 2, t.CHO)])
	bep = "Bếp thử " + uuid.uuid4().hex[:6]  # bếp riêng của ca: màn và cài đặt chỉ đọc, ghi dòng của ca
	in_bep._them(mr.name, bep, t.MOI)
	d = in_bep.danh_sach(bep=bep)["ds"]
	la("màn thấy đúng bill, có tên món", (len(d), d[0].phieu, d[0].so_mon, bool(d[0].mon)), (1, mr.name, 1, True))

	def chan(ham, *a):
		try:
			ham(*a)
			return ""
		except frappe.ValidationError as e:
			return str(e)
		except frappe.PermissionError:
			return "quyền"

	_MAY.clear()
	dung("tắt máy", "đang tắt" in chan(in_bep.in_lai, ten))
	with patch.object(in_bep.t, "CAC_BEP", (bep,)):
		dung("địa chỉ ngoài mạng", "mạng của bếp" in chan(in_bep.luu_may, bep, 1, "8.8.8.8", 1))
		dung("bật mà chưa có địa chỉ", "Chọn địa chỉ" in chan(in_bep.luu_may, bep, 1, "", 1))
		la("lưu được, đọc lại đúng", in_bep.luu_may(bep, 1, "192.168.1.60", 0)["may"], [{"bep": bep, "bat": 1, "ip": "192.168.1.60", "cong": 9100, "keu": 0}])
		la("tắt rồi vẫn nhớ địa chỉ", in_bep.luu_may(bep, 0, "192.168.1.60", 1)["may"], [{"bep": bep, "bat": 0, "ip": "192.168.1.60", "cong": 9100, "keu": 1}])
	frappe.db.delete(in_bep.MAY, {"name": bep})
	dung("bếp lạ không lưu được", "Không có bếp này" in chan(in_bep.luu_may, bep, 0, "", 1))
	# Codex #929: sổ bill thử bị dọn một phần thì In thử vẫn xếp được, bấm mấy lần cũng ra bấy nhiêu tờ.
	_MAY[bep] = frappe._dict(ip="192.168.1.60", cong=9100, keu=1)
	in_bep.in_thu(bep)
	in_bep.in_thu(bep)
	thu = frappe.get_all(in_bep.BILL, filters={"bep": bep, "loai": t.THU}, order_by="creation asc", pluck="name")
	frappe.db.delete(in_bep.BILL, {"name": thu[0]})
	in_bep.in_thu(bep)
	la("ba lần bấm, một dòng đã dọn", frappe.db.count(in_bep.BILL, {"bep": bep, "loai": t.THU}), 2)
	with patch.object(in_bep, "_vai", lambda: {"Sales User"}):
		la("vai khác", [chan(in_bep.danh_sach, None, bep), chan(in_bep.in_lai, ten), chan(in_bep.in_thu, P), chan(in_bep.tao_khoa)], ["quyền"] * 4)
	with patch.object(in_bep, "_vai", lambda: {"Manufacturing User"}):
		la("người bếp xem được, không cài và không tạo khoá", [chan(in_bep.danh_sach, None, bep), chan(in_bep.luu_may, P, 0, "", 1), chan(in_bep.tao_khoa)], ["", "quyền", "quyền"])


@ca("v948 khoá chương trình in: chưa tạo, sai, khoá cũ đều bị chặn; khoá mới chạy; hệ thống chỉ lưu bản băm")
@rieng(p="192.168.1.50")
def _khoa():

	def thu(khoa):
		with patch.object(in_bep.frappe, "get_request_header", lambda *a, **k: khoa), patch.object(in_bep.frappe.local, "request", object(), create=True):
			try:
				in_bep._kiem_hop()
				return True
			except frappe.AuthenticationError:
				return False

	la("chưa tạo khoá", (thu(""), thu("x" * 43)), (False, False))
	k1 = in_bep.tao_khoa()["khoa"]
	la("đúng, sai, trống", (thu(k1), thu(k1[:-1] + "!"), thu("")), (True, False, False))
	k2 = in_bep.tao_khoa()["khoa"]
	la("khoá cũ hết dùng", (thu(k1), thu(k2)), (False, True))
	dung("không lưu khoá thô", frappe.db.get_single_value(in_bep.HOP, "khoa_bam") not in (k1, k2, None, ""))


@ca("v948 bill kẹt quá 5 phút thì báo một tin cho bếp đó, bill mới chưa báo; dọn sổ chỉ xoá dòng cũ đã xong")
@rieng(p="192.168.1.50")
def _ket():
	from vagabond import kenh_zalo

	cu, moi = _phieu(P), _phieu(P)
	frappe.db.sql("update `tabVagabond Bill Bep` set creation = %s where phieu = %s", (add_to_date(now_datetime(), minutes=-6), cu.name))
	tin = []
	with patch.object(kenh_zalo, "bao", lambda *a, **k: tin.append((a, k))):
		in_bep.kiem_ket(chi=_PHIEU)
	la("một tin", len(tin), 1)
	chu = "\n".join(tin[0][0][3])
	dung("nêu phiếu kẹt, không nêu phiếu mới", cu.name in chu and moi.name not in chu)
	la("khoá theo bill cũ nhất, tin bếp đang nhận", (tin[0][1]["khoa"], tin[0][1]["ma_tin"]), ("bill-bep-ket:" + _bill(cu)[0].name, "bep_ycsx_moi"))
	frappe.db.sql("update `tabVagabond Bill Bep` set creation = %s where phieu in (%s, %s)", (add_days(now_datetime(), -90), cu.name, moi.name))
	frappe.db.set_value(in_bep.BILL, _bill(cu)[0].name, "trang_thai", t.DA)
	in_bep.don_so(chi=_PHIEU)
	la("xoá dòng đã xong, giữ dòng còn chờ", (len(_bill(cu)), len(_bill(moi))), (0, 1))


nen.cai_dat_rieng_cho_tep(__name__, in_bep.HOP)
