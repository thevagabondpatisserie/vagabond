"""v1300 Bảng chấm công lọc và xuất Excel theo chi nhánh, trên ERPNext THẬT: ô chi nhánh của lịch ca có thật, tệp
Excel dựng được, người phụ trách không thấy thêm ai, tệp tính lương không đổi.

Luật bench #592: người, bộ phận, dòng lịch do ca tự tạo; cài đặt là khối giả qua patch; mọi phép đọc lịch bị ép vào
đúng danh sách dòng của ca, không ghi Kỳ công."""

import base64
import io
import json
import uuid
from unittest.mock import patch

import frappe

from vagabond import bao_cao_ns as bc
from vagabond import cham_cong as cc
from vagabond import luong_ky
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_nhan_su_them_712 import _cd, _nguoi
from vagabond.khung.kiem_that.thu_tang_ca_957 import _thu_hai

TAT_CA = (True, set(), set())


@ca("v1300 thật: hai người, hai chi nhánh: lọc từng nơi ra đúng ca, Excel tháng và ngày mở lại được chỉ có ca nơi đó; tệp tính lương giữ đủ; người ngoài phạm vi chọn chi nhánh vẫn không thấy ai")
def _hai_noi():
	from openpyxl import load_workbook
	_hs, nv, bp, ho = _nguoi(uuid.uuid4().hex[:6], 2)
	cd = _cd()
	cd["diem"].append(dict(cd["diem"][0], ma="d-hai", ten="Quầy Hai Thử", phu_trach=""))
	n0 = _thu_hai()
	ma = []
	for ng, h, diem in ((n0, ho[0], "d-km"), (n0, ho[1], "d-hai"), (frappe.utils.add_days(n0, 1), ho[0], "d-hai")):
		m = cc.dong_moi(cc.ngay(ng), h, cd["ca"][0], diem, cc.DA_GUI).name
		nen._DA_TAO.append((cc.DT_LICH, m))
		frappe.db.set_value(cc.DT_LICH, m, {"vao_luc": "%s 06:00:00" % str(ng)[:10], "ra_luc": "%s 14:30:00" % str(ng)[:10]})
		ma.append(m)
	bg, goc, th = cc.luc("%s 23:00:00" % frappe.utils.add_days(n0, 1)), cc.dong_lich, str(n0)[:7]
	pv = [TAT_CA]

	def mo(t):
		return load_workbook(io.BytesIO(base64.b64decode(t["tep"]))).active

	with patch.object(cc, "_cd", lambda: cd), patch.object(cc, "_bay_gio", lambda: bg), patch.object(cc, "quan_ly_cua", lambda *a, **k: pv[0]), \
			patch.object(cc, "_kiem_quan_ly", lambda *a, **k: None), patch.object(cc, "dong_lich", lambda loc, chi_ma=None: goc(loc, ma)):
		doc = lambda diem=None, che_do="thang": cc.bang_cong(che_do, str(n0)[:10], th, diem)  # noqa: E731
		ca_cua = lambda kq: {x["nhan_vien"]: x["tong"]["so_ca"] for x in kq["nguoi"]}  # noqa: E731
		la("không lọc", ca_cua(doc()), {nv[0]: 2, nv[1]: 1})
		la("nơi một", ca_cua(doc("d-km")), {nv[0]: 1})
		la("nơi hai", ca_cua(doc("d-hai")), {nv[0]: 1, nv[1]: 1})
		la("chọn cả hai, trừ một nơi", (ca_cua(doc("d-km|d-hai")), ca_cua(doc("!d-hai"))), ({nv[0]: 2, nv[1]: 1}, {nv[0]: 1}))
		la("hàng lọc", [d["ma"] for d in doc()["ds_diem"]], ["d-km", "d-hai"])
		la("ngày", [x["ma"] for x in doc("d-hai", "hom_nay")["dong"]], [ma[1]])
		t = cc.xuat(th, "d-hai")
		ws = mo(t)
		la("tệp tháng", (t["ten"], ws.max_row, sorted(ws.cell(r, 2).value for r in (3, 4))), ("bang-cong-%s-d-hai.xlsx" % th, 4, sorted(h.ho_ten for h in ho)))
		dung("dòng đầu ghi chi nhánh, nói còn ca nơi khác", "Chi nhánh: Quầy Hai Thử. 1 người còn có ca ở chi nhánh khác" in ws.cell(1, 1).value)
		la("tệp không lọc giữ tên cũ, đủ công", (cc.xuat(th)["ten"], [r.value for r in mo(cc.xuat(th))["D"]][2:]), ("bang-cong-%s.xlsx" % th, [doc()["nguoi"][i]["tong"]["so_ca"] for i in (0, 1)]))
		ng = bc.xuat_excel("cong_ngay", json.dumps({"ngay": str(n0)[:10], "diem": "d-km", "chi": ma}))
		wn = mo(ng)
		la("tệp ngày: khoá dòng nơi khác gửi kèm cũng không lọt", (ng["ten"].endswith("-d-km.xlsx"), ng["so_dong"], wn.cell(3, 1).value), (True, 1, ho[0].ho_ten))
		la("tệp tính lương vẫn đủ ca mọi nơi", sorted(n["tong"]["so_ca"] for n in luong_ky.du_lieu_tep(th, chi_ma=ma, chi_nv=nv)["nguoi"]), [1, 2])
		# v1305: bộ lọc khác của màn. Loại nhân viên đọc từ hồ sơ, tên bộ phận có thật; Excel tuần, tháng theo người đang lọc.
		frappe.db.set_value("Vagabond Ho So Nhan Su", {"nhan_vien": nv[0]}, "loai_nv", "Bán thời gian")
		kq = doc()
		la("loại nhân viên", {x["nhan_vien"]: x["loai_nv"] for x in kq["nguoi"]}[nv[0]], "Bán thời gian")
		la("ngày cũng có loại nhân viên, tên bộ phận", ({x["ma"]: x["loai_nv"] for x in doc(None, "hom_nay")["dong"]}[ma[0]], sorted(kq["ten_bp"])),
			("Bán thời gian", sorted({x["bo_phan"] for x in kq["nguoi"]})))
		tl = cc.xuat(th, chi=json.dumps([nv[1], "KHONG-CO"]), loc=json.dumps({"loai": "Toàn thời gian"}))
		wl = mo(tl)
		la("tệp tháng đang lọc", (tl["ten"], wl.max_row, wl.cell(3, 2).value), ("bang-cong-%s-da-loc.xlsx" % th, 3, ho[1].ho_ten))
		dung("dòng đầu ghi bộ lọc", "Đang lọc: Loại nhân viên: Toàn thời gian. Tệp chỉ gồm người qua bộ lọc" in wl.cell(1, 1).value)
		tu = cc.xuat(tuan=str(n0)[:10])
		wu = mo(tu)
		la("tệp tuần", (tu["ten"], sorted((wu.cell(r, 2).value, wu.cell(r, 4).value) for r in range(3, wu.max_row + 1))),
			("bang-cong-tuan-%s.xlsx" % str(n0)[:10], sorted([(ho[0].ho_ten, 2), (ho[1].ho_ten, 1)])))
		pv[0] = (False, {"Bộ phận khác " + bp}, set())
		la("ngoài phạm vi", (doc("d-hai")["nguoi"], doc()["ds_diem"], cc.bang_cong("hom_nay", str(n0)[:10], None, "d-hai")["dong"]), ([], [], []))
		pv[0] = (False, set(), {"d-km"})
		la("người phụ trách nơi một chọn nơi hai: không mở thêm", (ca_cua(doc()), doc("d-hai")["nguoi"]), ({nv[0]: 1}, []))
