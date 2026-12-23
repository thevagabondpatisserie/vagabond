"""v976 Số người mỗi ca riêng của từng bộ phận, trên ERPNext THẬT: tự nhận tới số tối đa, Xếp lịch so với số riêng,
thẻ duyệt nghỉ chỉ đếm người bộ phận đó.

Luật bench #592: người, bộ phận, dòng lịch, yêu cầu do ca tự tạo; cài đặt là khối giả qua patch.
"""

import datetime
import uuid
from unittest.mock import patch

import frappe

from vagabond import cham_cong as cc
from vagabond import lich_tu_chay as lt
from vagabond import tu_lo_lich as tl
from vagabond import yeu_cau_ns as yc
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_nhan_su_them_712 import _cd, _nguoi
from vagabond.khung.kiem_that.thu_tu_lo_lich_953 import _loi


@ca("v976 ca chung cần 5 người, bộ phận cần 1 tối đa 2: người thứ hai còn nhận được, người thứ ba bị chặn; không báo thiếu ảo; duyệt nghỉ chỉ đếm người bộ phận")
def _so_rieng():
	hs, nv, bp, ho = _nguoi(uuid.uuid4().hex[:6], 3)
	cd = _cd(dang_ky_ca=1, dang_ky_truoc_ngay=1, bo_phan={bp: {"phu_trach": [], "toi_da": 1, "tu_lo": 1, "gio_tuan": 48, "can_ca": 1, "toi_da_ca": 2, "ca_can": ["sang-km"]}})
	cd["ca"] = [dict(c, so_nguoi=5) for c in cd["ca"]]
	t = cc.dau_tuan(frappe.utils.getdate(frappe.utils.nowdate())) + datetime.timedelta(days=42)
	toi = [ho[0]]

	def nhan(i, k):
		toi[0] = ho[i]
		ma = tl.nhan_ca(str(t), k)["ma"]
		nen._DA_TAO.append((cc.DT_LICH, ma))
		return ma
	with patch.object(cc, "_cd", lambda: cd), patch.object(cc, "toi", lambda: toi[0]), patch.object(cc, "_hom_nay", lambda: t - datetime.timedelta(days=4)):
		la("chưa ai từng đứng ca nào thì chưa báo", lt.cho_trong(cd, bp, t), [])
		a = nhan(0, "sang-km|d-km")
		la("có người đứng: chỉ sáu ngày còn lại thiếu, ca tối không báo", [(x["ca"], x["thieu"]) for x in lt.cho_trong(cd, bp, t)], [("sang-km", 1)] * 6)
		toi[0] = ho[1]
		x = cc.dang_ky_xem(str(t))["cho"]["%s#sang-km|d-km" % t]
		la("màn Đăng ký ca: đủ mà còn nhận một", (x["thieu"], x["con"], x["ly_do"]), (0, 1, ""))
		nhan(1, "sang-km|d-km")
		toi[0] = ho[2]
		dung("người thứ ba bị chặn", "đủ người" in _loi(tl.nhan_ca, str(t), "sang-km|d-km"))
		dung("ca bộ phận không chọn thì không tự nhận", "đủ người" in _loi(tl.nhan_ca, str(t), "toi-km|d-km"))
		la("Xếp lịch so với số riêng", {c["ma"]: c["so_nguoi"] for c in cc.xep_lich_xem(str(t), "d-km", bp)["ca"]}, {"sang-km": 1, "toi-km": 0})
		khac = _nguoi(uuid.uuid4().hex[:6], 1)[3][0]
		nen._DA_TAO.append((cc.DT_LICH, cc.dong_moi(t, khac, cd["ca"][0], "d-km", cc.DA_GUI).name))
		don = frappe.get_doc({"doctype": yc.DT, "loai": "nghi", "nhan_vien": nv[0], "ho_ten": ho[0].ho_ten, "bo_phan": bp, "ngay": t, "tu_ngay": t, "den_ngay": t, "lich_ca": a,
			"trang_thai": yc.CHO_DUYET, "ly_do": "Ca kiểm"})
		don.flags.vgb_yc = True  # cửa ghi của app (doctype chặn Desk)
		don.insert(ignore_permissions=True)
		nen._DA_TAO.append((yc.DT, don.name))

		def canh_bao(can):
			cd["bo_phan"][bp]["can_ca"] = can
			x = {"ma": don.name, "tt": yc.CHO_DUYET, "loai": "nghi", "luot_cham": ""}  # đủ khoá như dòng thật của màn duyệt (gộp 960 với 962)
			yc._them_thong_tin([x])
			return x.get("canh_bao") or ""
		la("nghỉ một còn một, cần một: không cảnh báo", canh_bao(1), "")
		dung("cần hai: đếm người bộ phận, không tính người bộ phận khác cùng ca", "còn 1/2 người" in canh_bao(2))
