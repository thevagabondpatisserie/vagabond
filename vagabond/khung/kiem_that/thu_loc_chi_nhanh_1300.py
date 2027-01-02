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

from vagabond import bang_cong_ngay
from vagabond import bang_ns
from vagabond import bao_cao_ns as bc
from vagabond import cham_cong as cc
from vagabond import luong_ky
from vagabond import yeu_cau_ns as yc
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_nhan_su_them_712 import _cd, _nguoi
from vagabond.khung.kiem_that.thu_tang_ca_957 import _thu_hai

TAT_CA = (True, set(), set())


def _o(wb, ten, *ngay):
	"""Các ô ngày của một người trên trang theo ngày."""
	ws = wb.worksheets[0]
	cot = {str(c.value)[:10]: c.column for c in ws[9] if hasattr(c.value, "year")}
	hang = [r for r in range(11, ws.max_row + 1) if ws.cell(r, 4).value == ten]
	return [ws.cell(hang[0], cot[str(d)[:10]]).value for d in ngay] if len(hang) == 1 else "có %d dòng" % len(hang)


def _theo_ngay(so, th, n0, nv, ho, ma, nghi_ky, nghi_goc):
	"""v1352 trên cơ sở dữ liệu thật: trang đầu mỗi ngày một cột, tải khi CHƯA khoá kỳ, cùng số với màn và với tệp tính lương."""
	n1, d0 = frappe.utils.add_days(n0, 1), cc.ngay(th + "-01")
	for x in nv:
		frappe.db.set_value("Employee", x, {"date_of_joining": "2020-01-01", "final_confirmation_date": "2020-03-01"})
		frappe.db.set_value("Vagabond Ho So Nhan Su", {"nhan_vien": x}, "loai_nv", "Toàn thời gian")
	wb = so(cc.xuat(th))
	la("hai trang", wb.sheetnames, ["%s %s" % (th[5:], th[:4]), "Tong hop"])
	dung("ghi chưa khoá kỳ", "Chưa khoá kỳ" in wb.worksheets[0]["A3"].value)
	gio = {x["ma"]: x["gio_cong"] for n in cc.lam_bang_cong("thang", thang=th)["nguoi"] for x in n["dong"]}
	dung("có giờ công", gio[ma[0]] > 0)
	la("ô ngày là giờ của ca ngày đó", (_o(wb, ho[0].ho_ten, n0, n1), _o(wb, ho[1].ho_ten, n0)), ([gio[ma[0]], gio[ma[2]]], [gio[ma[1]]]))
	cham = bang_ns.du_lieu(th, chi_ma=ma, chi_nv=nv)["cham"]
	la("cùng số với tệp tính lương", [cham[nv[0]][cc.ngay(d).day] for d in (n0, n1)], [gio[ma[0]], gio[ma[2]]])
	la("lọc chi nhánh: chỉ giờ nơi đó", _o(so(cc.xuat(th, "d-km")), ho[0].ho_ten, n0, n1)[0], gio[ma[0]])
	tuan = so(cc.xuat(tuan=str(n0)[:10]))
	la("tuần bảy cột ngày", (len([c for c in tuan.worksheets[0][9] if hasattr(c.value, "year")]), _o(tuan, ho[0].ho_ten, n0)), (7, [gio[ma[0]]]))
	# Ngày lễ người hai không có ca thì ghi PH; người một có ca ngày đó, kể cả ở chi nhánh không lọc, thì không.
	with patch.object(cc, "_cd", lambda goc=cc._cd: dict(goc(), ngay_le=[str(n1)[:10]])), patch.object(cc, "_hom_nay", lambda: cc.ngay(n1)):
		le = so(cc.xuat(th))
		la("lễ", (_o(le, ho[1].ho_ten, n1), _o(le, ho[0].ho_ten, n1)), (["PH"], [gio[ma[2]]]))
		dung("có ca ở nơi khác thì không ghi PH", _o(so(cc.xuat(th, "d-km")), ho[0].ho_ten, n1) != ["PH"])
	# Quên chấm ra: ô ghi dấu hỏi.
	with patch.object(cc, "_bay_gio", lambda: cc.luc("%s 23:00:00" % frappe.utils.add_days(n0, 3))):
		frappe.db.set_value(cc.DT_LICH, ma[1], {"ra_luc": None, "can_ra": 1})
		la("quên chấm ra", _o(so(cc.xuat(th)), ho[1].ho_ten, n0), ["?"])
		frappe.db.set_value(cc.DT_LICH, ma[1], {"ra_luc": "%s 14:30:00" % str(n0)[:10]})
	# Nghỉ cả tháng, không có ca nào: vẫn có dòng khi người xem cả tiệm xuất đủ, không có khi đang lọc.
	doc = frappe.get_doc({"doctype": yc.DT, "loai": "nghi", "nhan_vien": nv[1], "ho_ten": ho[1].ho_ten, "bo_phan": ho[1].bo_phan, "ngay": d0, "tu_ngay": d0,
		"den_ngay": d0, "loai_nghi": "pn", "ten_loai_nghi": "Nghỉ phép năm", "ly_do": "Ca thử", "trang_thai": yc.DA_DUYET, "ban_luu": 0})
	doc.flags.vgb_yc = True
	doc.insert(ignore_permissions=True)
	nen._DA_TAO.append((yc.DT, doc.name))
	dung("đọc được người nghỉ trong kỳ", nv[1] in nghi_goc(d0, cc.cuoi_thang(d0)) and nv[0] not in nghi_goc(d0, d0))
	nghi_ky.add(nv[1])
	frappe.db.set_value(cc.DT_LICH, ma[1], "trang_thai", cc.HUY)
	la("nghỉ cả kỳ vẫn có dòng", _o(so(cc.xuat(th)), ho[1].ho_ten, d0), ["AL"])
	la("đang lọc thì không thêm", _o(so(cc.xuat(th, chi=json.dumps([nv[0]]))), ho[1].ho_ten, d0), "có 0 dòng")
	frappe.db.set_value(cc.DT_LICH, ma[1], "trang_thai", cc.DA_GUI)
	nghi_ky.clear()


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
	pv, nghi_ky, nghi_goc = [TAT_CA], set(), bang_cong_ngay._nghi_ca_ky

	def so(t):
		return load_workbook(io.BytesIO(base64.b64decode(t["tep"])))

	def mo(t):   # v1352: tệp tháng, tuần có trang số tổng đứng sau trang theo ngày
		wb = so(t)
		return wb["Tong hop"] if "Tong hop" in wb.sheetnames else wb.active

	with patch.object(cc, "_cd", lambda: cd), patch.object(cc, "_bay_gio", lambda: bg), patch.object(cc, "quan_ly_cua", lambda *a, **k: pv[0]), \
			patch.object(cc, "_kiem_quan_ly", lambda *a, **k: None), patch.object(cc, "dong_lich", lambda loc, chi_ma=None: goc(loc, ma)), \
			patch.object(bang_cong_ngay, "_nghi_ca_ky", lambda a, b: nghi_ky & set(nv)):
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
		_theo_ngay(so, th, n0, nv, ho, ma, nghi_ky, nghi_goc)
		pv[0] = (False, {"Bộ phận khác " + bp}, set())
		la("ngoài phạm vi", (doc("d-hai")["nguoi"], doc()["ds_diem"], cc.bang_cong("hom_nay", str(n0)[:10], None, "d-hai")["dong"]), ([], [], []))
		pv[0] = (False, set(), {"d-km"})
		la("người phụ trách nơi một chọn nơi hai: không mở thêm", (ca_cua(doc()), doc("d-hai")["nguoi"]), ({nv[0]: 1}, []))
