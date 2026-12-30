"""v712 Nhân sự bổ sung trên ERPNext THẬT: mẫu lịch, nhắc quên chấm công, phép còn, báo cáo, tệp Excel.

Tầng khung chốt phép thuần. Tầng này hỏi điều bản giả không trả lời được: xếp theo mẫu hai lần có
tạo ca trùng trong bảng Lịch ca thật không; người nghỉ việc, người đã duyệt nghỉ có bị bỏ qua không;
dấu "đã nhắc" ghi và đọc lại đúng nên mỗi đầu chỉ nhắc một lần; số phép đọc từ yêu cầu thật; tệp
Excel dựng được bằng make_xlsx thật và chỉ gồm người trong phạm vi.

Luật bench #592: dữ liệu giả, mã ngẫu nhiên, điểm lưu của nen.py. Ca tự tạo MỘT bộ phận riêng (không
dùng bộ phận có sẵn trên site) nên mọi phép đọc lịch theo bộ phận chỉ thấy dòng của ca; cài đặt chấm
công và kho mẫu lịch là khối giả truyền qua patch (không đọc, không ghi Cài đặt nhân sự thật); việc
nền, bảng công, báo cáo, danh sách duyệt đều nhận đúng danh sách bản ghi của ca (chi_ma, chi_*).
"""

import base64
import datetime
import io
import json
import uuid
from unittest.mock import patch

import frappe

from vagabond import bao_cao_ns as bc
from vagabond import cham_cong as cc
from vagabond import chuyen_ho_so as ch
from vagabond import ho_so_nhan_su as hs_m
from vagabond import yeu_cau_ns as yc
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_cham_cong_703 import _dong, _tep

TAT_CA = (True, set(), set())


def _bo_phan_rieng(tag):
	goc = frappe.db.get_value("Department", {"is_group": 1}, "name") or "All Departments"
	d = frappe.get_doc({"doctype": "Department", "department_name": "KT712 Bộ phận thử " + tag, "parent_department": goc,
		"company": nen.cong_ty()})
	d.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Department", d.name))
	return d.name


def _nguoi(tag, so):
	"""`so` người giả trong một bộ phận riêng của ca. Trả (hồ sơ, Employee, bộ phận, hồ sơ dạng dict)."""
	bp = _bo_phan_rieng(tag)
	ds = [_dong("KM%s%d" % (tag, i), "Kiểm Thử Mẫu Lịch %s %d" % (tag, i), "km%s%d@example.com" % (tag, i)) for i in range(so)]
	kq = ch.lam_chuyen(_tep(ds), json.dumps([d[1] for d in ds]), json.dumps({"SERVER-KT": bp}), chi_hs=[])
	hs, nv = [], []
	for t in kq["tao"]:
		hs.append(t["ho_so"])
		nv.append(t["nhan_vien"])
		nen._DA_TAO.append((hs_m.DT, t["ho_so"]))
		nen._DA_TAO.append(("Employee", t["nhan_vien"]))
	ho = [frappe._dict(frappe.db.get_value(hs_m.DT, x, ["name", "nhan_vien", "ho_ten", "bo_phan", "loai_nv"], as_dict=True)) for x in hs]
	return hs, nv, bp, ho


def _cd(**them):
	cd = cc.lay_cai_dat({"may_duyet_don": 0})     # ca cũ kiểm đường người duyệt; máy duyệt có ca riêng (1232)
	cd.update({"diem": [{"ma": "d-km", "ten": "Điểm Kiểm Thử", "ip": [], "vi_do": None, "kinh_do": None, "ban_kinh": 100, "hoat_dong": 1, "phu_trach": ""}],
		"ca": [{"ma": "sang-km", "ten": "Sáng Kiểm Thử", "vao": "06:00", "ra": "14:30", "nghi_giua": 30, "cho_muon": 5, "cho_som": 0, "can_ra": 1,
			"he_so": 1, "so_nguoi": 1, "diem": [], "bo_phan": [], "hoat_dong": 1},
			{"ma": "toi-km", "ten": "Tối Kiểm Thử", "vao": "14:30", "ra": "21:00", "nghi_giua": 0, "cho_muon": 0, "cho_som": 0, "can_ra": 1,
			"he_so": 1, "so_nguoi": 1, "diem": [], "bo_phan": [], "hoat_dong": 1}],
		"loai_nghi": [{"ma": "pn-km", "ten": "Phép năm thử", "co_luong": 1, "ngay_nam": 1, "toi_da_thang": None, "hoat_dong": 1, "ap_dung": ""}]})
	cd.update(them)
	return cd


def _lich_cua(nv, d0, d1):
	return frappe.get_all(cc.DT_LICH, filters={"nhan_vien": ["in", nv], "ngay": ["between", [d0, d1]]},
		fields=["name", "ngay", "ca", "nhan_vien", "trang_thai"], order_by="ngay asc", limit_page_length=0)


def _ghi_nho(ds):
	for r in ds:
		nen._DA_TAO.append((cc.DT_LICH, r.name))


@ca("v712 mẫu lịch trên ERPNext thật: lưu tuần đã xếp thành mẫu; xếp theo mẫu sang tuần khác ra đúng ngày và chỉ là Nháp; xếp LẦN HAI không tạo ca trùng; người đã duyệt nghỉ và người đã nghỉ việc bị bỏ qua, có kể lý do; mẫu của bộ phận khác không dùng được; ngoài phạm vi bị chặn; hai trường mới có trên doctype")
def _mau_lich():
	tag = uuid.uuid4().hex[:6]
	hs, nv, bp, ho = _nguoi(tag, 3)
	cd = _cd()
	kho = {"ds": []}
	hn = frappe.utils.getdate(frappe.utils.nowdate())
	t1 = cc.dau_tuan(hn) + datetime.timedelta(days=28)
	t2, t3 = t1 + datetime.timedelta(days=7), t1 + datetime.timedelta(days=14)
	dung("doctype có trường mẫu lịch và hai dấu đã nhắc", frappe.get_meta(cc.DT_CD).has_field("mau_lich")
		and frappe.get_meta(cc.DT_LICH).has_field("nhac_vao") and frappe.get_meta(cc.DT_LICH).has_field("nhac_ra"))
	with patch.object(cc, "_cd", lambda: cd), patch.object(cc, "quan_ly_cua", lambda *a, **k: TAT_CA), \
			patch.object(cc, "_mau_tho", lambda: list(kho["ds"])), patch.object(cc, "_ghi_mau", lambda ds: kho.update(ds=list(ds))):
		for thu, ma_ca, n in ((0, "sang-km", nv[0]), (2, "toi-km", nv[1]), (6, "sang-km", nv[2])):
			nen._DA_TAO.append((cc.DT_LICH, cc._xep_them(str(t1 + datetime.timedelta(days=thu)), ma_ca, n, "d-km")["ma"]))
		r = cc.luu_mau_lich("Tuần thường", str(t1), "d-km", bp)
		la("lưu mẫu ba ca", (r["ok"], r["thay"], r["so_ca"], len(r["mau"])), (1, 0, 3, 1))
		ma = r["mau"][0]["ma"]
		la("lưu lại trùng tên là thay, không thêm", (cc.luu_mau_lich("tuần thường", str(t1), "d-km", bp)["thay"], len(kho["ds"]), kho["ds"][0]["ma"]), (1, 1, ma))
		la("màn Xếp lịch thấy mẫu", [(x["ten"], x["so_ca"]) for x in cc.xep_lich_xem(str(t2), "d-km", bp)["mau"]], [("tuần thường", 3)])

		x1 = cc.xep_theo_mau(ma, str(t2), "d-km", bp)
		ds2 = _lich_cua(nv, t2, t2 + datetime.timedelta(days=6))
		_ghi_nho(ds2)
		la("lần một: xếp đủ ba ca", (x1["da"], x1["bo"]), (3, 0))
		la("đúng ngày, đúng ca, đúng người, đều là Nháp", [(str(x.ngay), x.ca, x.nhan_vien, x.trang_thai) for x in ds2],
			[(str(t2), "sang-km", nv[0], cc.NHAP), (str(t2 + datetime.timedelta(days=2)), "toi-km", nv[1], cc.NHAP),
			(str(t2 + datetime.timedelta(days=6)), "sang-km", nv[2], cc.NHAP)])
		x2 = cc.xep_theo_mau(ma, str(t2), "d-km", bp)
		la("lần hai: không xếp thêm ca nào, kể đủ ba lý do", (x2["da"], x2["bo"], len(x2["ly_do"])), (0, 3, 3))
		la("bảng Lịch ca vẫn ba dòng", len(_lich_cua(nv, t2, t2 + datetime.timedelta(days=6))), 3)

		# Tuần thứ ba: người thứ hai đã được duyệt nghỉ đúng ngày có ca trong mẫu; người thứ ba đã nghỉ việc.
		ngay_nghi = t3 + datetime.timedelta(days=2)
		y = yc._gui(ho[1], "nghi", {"loai_nghi": "pn-km", "tu_ngay": str(ngay_nghi), "den_ngay": str(ngay_nghi), "ly_do": "Việc nhà"},
			bay_gio="%s 05:00:00" % hn)
		nen._DA_TAO.append((yc.DT, y["ma"]))
		frappe.db.set_value(yc.DT, y["ma"], "trang_thai", yc.DA_DUYET)
		frappe.db.set_value("Employee", nv[2], {"status": "Left", "relieving_date": hn})
		x3 = cc.xep_theo_mau(ma, str(t3), "d-km", bp)
		ds3 = _lich_cua(nv, t3, t3 + datetime.timedelta(days=6))
		_ghi_nho(ds3)
		la("tuần có người nghỉ: xếp một, bỏ hai", (x3["da"], x3["bo"], [x.nhan_vien for x in ds3]), (1, 2, [nv[0]]))
		dung("lý do có ngày và nói đã duyệt nghỉ", any(ngay_nghi.strftime("%d/%m") in c and "duyệt nghỉ" in c for c in x3["ly_do"]))
		dung("lý do nói không còn làm", any("đang làm" in c for c in x3["ly_do"]))

		for sai in ((ma, "d-km", "Bộ phận khác " + tag), ("khong-co-" + tag, "d-km", bp)):
			try:
				cc.xep_theo_mau(sai[0], str(t1 + datetime.timedelta(days=21)), sai[1], sai[2])
				dung("mẫu lạ hoặc mẫu của bộ phận khác phải bị chặn", False)
			except frappe.ValidationError:
				frappe.clear_messages()
		la("xoá mẫu", (cc.xoa_mau_lich(ma, "d-km", bp)["mau"], kho["ds"]), ([], []))
	with patch.object(cc, "_cd", lambda: cd), patch.object(cc, "quan_ly_cua", lambda *a, **k: (False, set(), set())), \
			patch.object(cc, "_mau_tho", lambda: list(kho["ds"])), patch.object(cc, "_ghi_mau", lambda ds: kho.update(ds=list(ds))):
		for goi in (lambda: cc.luu_mau_lich("Lén lưu", str(t1), "d-km", bp), lambda: cc.xep_theo_mau(ma, str(t2), "d-km", bp)):
			try:
				goi()
				dung("người ngoài phạm vi phải bị chặn", False)
			except frappe.PermissionError:
				frappe.clear_messages()
	la("người ngoài phạm vi không lưu được mẫu nào", kho["ds"], [])


@ca("v712 nhắc quên chấm công trên ERPNext thật: công tắc tắt thì không làm gì; tin không ghi được vào sổ thì gỡ dấu để lượt sau nhắc lại; bật thì một tin cho hai người cùng ca, dấu đã nhắc ghi xuống dòng lịch; chạy lại KHÔNG nhắc lần hai; người đã duyệt nghỉ không bị nhắc; người làm hai ca nối tiếp không bị nhắc ở điểm nối, hết ca sau mới nhắc ra, cũng một lần")
def _nhac():
	from vagabond import kenh_zalo
	tag = uuid.uuid4().hex[:6]
	hs, nv, bp, ho = _nguoi(tag, 3)
	hn = frappe.utils.getdate(frappe.utils.nowdate())
	nay = str(hn)
	tin = []
	bat, tat = _cd(nhac_quen_cham=1, nhac_sau_phut=15), _cd()

	def ghi(loai, chu_de, td, dong, **kw):
		tin.append({"td": td, "dong": dong, "ma_tin": kw.get("ma_tin"), "khoa": kw.get("khoa"), "link": kw.get("link"), "loai": loai,
			"kiem": kw.get("kiem"), "nguon": kw.get("nguon")})
		return ["tin-gia-%d" % len(tin)]

	# co_nhom_nhan giả là có nhóm: ca không đọc cài đặt nhóm Zalo thật của site.
	with patch.object(cc, "quan_ly_cua", lambda *a, **k: TAT_CA), patch.object(kenh_zalo, "bao_hoac_ghi_loi", ghi), \
			patch.object(kenh_zalo, "co_nhom_nhan", lambda *a, **k: True):
		with patch.object(cc, "_cd", lambda: bat):
			ma = [cc._xep_them(nay, "sang-km", n, "d-km")["ma"] for n in nv]
			# Người thứ nhất làm hai ca nối tiếp (06:00 - 14:30 rồi 14:30 - 21:00).
			mt = cc._xep_them(nay, "toi-km", nv[0], "d-km")["ma"]
			for m in ma + [mt]:
				nen._DA_TAO.append((cc.DT_LICH, m))
			cc.gui_lich(nay, "d-km", bp)
			ca_cua = ma + [mt]
			y = yc._gui(ho[2], "nghi", {"loai_nghi": "pn-km", "lich_ca": ma[2], "ly_do": "Việc nhà"}, bay_gio="%s 04:00:00" % nay)
			nen._DA_TAO.append((yc.DT, y["ma"]))
			frappe.db.set_value(yc.DT, y["ma"], "trang_thai", yc.DA_DUYET)
		with patch.object(cc, "_cd", lambda: tat):
			la("công tắc tắt", (cc.nhac_quen_cham(chi_ma=ca_cua, bay_gio="%s 06:20:00" % nay), tin), ({"nhac": 0}, []))
		with patch.object(cc, "_cd", lambda: bat):
			la("06:10 chưa tới giờ nhắc", cc.nhac_quen_cham(chi_ma=ca_cua, bay_gio="%s 06:10:00" % nay), {"nhac": 0})
			with patch.object(kenh_zalo, "bao_hoac_ghi_loi", lambda *a, **k: []):
				la("tin không ghi được vào sổ: không tính là đã nhắc", cc.nhac_quen_cham(chi_ma=ca_cua, bay_gio="%s 06:20:00" % nay), {"nhac": 0})
			la("và dấu đã nhắc được gỡ để lượt sau nhắc lại", [int(frappe.db.get_value(cc.DT_LICH, m, "nhac_vao") or 0) for m in ma], [0, 0, 0])
			la("06:20 nhắc hai người (người đã duyệt nghỉ thì không)", cc.nhac_quen_cham(chi_ma=ca_cua, bay_gio="%s 06:20:00" % nay), {"nhac": 2})
			la("một tin", len(tin), 1)
			la("tiêu đề và mã tin", (tin[0]["td"], tin[0]["ma_tin"], tin[0]["loai"]), ("2 người chưa chấm vào Sáng Kiểm Thử (vào ca 06:00)", "ns_quen_cham", "viec"))
			dung("tin có đủ hai tên, không có người nghỉ", all(any(h.ho_ten in d for d in tin[0]["dong"]) for h in ho[:2])
				and not any(ho[2].ho_ten in d for d in tin[0]["dong"]))
			dung("đường dẫn là màn Chấm công của app, không phải Desk", "/bep/cham-cong" in tin[0]["link"] and "/app/" not in tin[0]["link"])
			la("dấu đã nhắc ghi xuống đúng dòng", [int(frappe.db.get_value(cc.DT_LICH, m, "nhac_vao") or 0) for m in ma], [1, 1, 0])
			# Tin bị giữ qua giờ im: kênh Zalo hỏi lại bằng đúng nguồn ghi trong tin. Bộ phận của ca là
			# riêng, nhưng hàm đọc theo ngày và mã ca nên ca dùng mã ca riêng (sang-km) để không lẫn dòng thật.
			la("nguồn của tin", (tin[0]["kiem"], tin[0]["nguon"]), ("quen_cham", "vao|%s|sang-km|06:00|14:30" % nay))
			with patch.object(cc, "_bay_gio", lambda: cc.luc("%s 08:00:00" % nay)):
				la("08:00 còn người chưa vào: tin vẫn gửi", cc.con_quen_cham(tin[0]["nguon"]), True)
			with patch.object(cc, "_bay_gio", lambda: cc.luc("%s 15:00:00" % nay)):
				la("ca đã hết: tin nhắc vào bị bỏ", cc.con_quen_cham(tin[0]["nguon"]), False)
			la("chạy lại không nhắc lần hai", (cc.nhac_quen_cham(chi_ma=ca_cua, bay_gio="%s 06:25:00" % nay), len(tin)), ({"nhac": 0}, 1))
			frappe.db.set_value(cc.DT_LICH, ma[0], "vao_luc", "%s 06:30:00" % nay)
			la("14:50 điểm nối hai ca: người đang làm nối không bị nhắc ra ca sáng, không bị nhắc vào ca tối",
				(cc.nhac_quen_cham(chi_ma=ca_cua, bay_gio="%s 14:50:00" % nay), len(tin)), ({"nhac": 0}, 1))
			la("21:20 hết ca tối chưa chấm ra: nhắc ra ca tối", (cc.nhac_quen_cham(chi_ma=ca_cua, bay_gio="%s 21:20:00" % nay), len(tin)), ({"nhac": 1}, 2))
			la("tin nhắc ra", tin[1]["td"], "1 người chưa chấm ra Tối Kiểm Thử (hết ca 21:00)")
			la("nhắc ra cũng một lần, dấu nằm ở ca tối", (cc.nhac_quen_cham(chi_ma=ca_cua, bay_gio="%s 21:25:00" % nay), len(tin),
				[int(frappe.db.get_value(cc.DT_LICH, m, "nhac_ra") or 0) for m in ca_cua]), ({"nhac": 0}, 2, [0, 0, 0, 1]))
			with patch.object(cc, "_bay_gio", lambda: cc.luc("%s 21:30:00" % nay)):
				la("tin nhắc ra ca tối bị giữ qua giờ im: 21:30 vẫn còn việc", cc.con_quen_cham(tin[1]["nguon"]), True)
			dung("hai tin mang hai khoá khác nhau", tin[0]["khoa"] != tin[1]["khoa"])


@ca("v712 phép còn, báo cáo và tệp Excel trên ERPNext thật: ngày đã duyệt mới trừ phép, ngày chờ duyệt đứng riêng; hết phép thì KHÔNG tạo được đơn (mặc định), tắt công tắc thì gửi được và người duyệt thấy câu vượt mức; tệp đơn đã duyệt có lý do; báo cáo đếm đúng quân số, người nghỉ việc, ngày phép của bộ phận; tệp Excel mở lại được, dòng đầu ghi Chưa khoá kỳ, người ngoài phạm vi nhận tệp rỗng")
def _phep_bao_cao_xuat():
	from openpyxl import load_workbook
	tag = uuid.uuid4().hex[:6]
	hs, nv, bp, ho = _nguoi(tag, 3)
	cd = _cd()
	hn = frappe.utils.getdate(frappe.utils.nowdate())
	nay = str(hn)
	sang = "%s 05:00:00" % nay
	with patch.object(cc, "_cd", lambda: cd), patch.object(cc, "quan_ly_cua", lambda *a, **k: TAT_CA), \
			patch.object(yc, "_pham_vi_duyet", lambda: (TAT_CA, True)):
		du = {"loai_nghi": "pn-km", "tu_ngay": nay, "den_ngay": nay, "ly_do": "Việc nhà"}
		y1 = yc._gui(ho[0], "nghi", dict(du), bay_gio=sang)["ma"]
		nen._DA_TAO.append((yc.DT, y1))
		p = yc.phep_cua(ho[0], hn)[0]
		la("đang chờ duyệt: chưa trừ phép, đứng riêng", (p["con_nam"], p["da_nam"], p["cho_duyet"]), (1, 0, 1))
		frappe.db.set_value(yc.DT, y1, "trang_thai", yc.DA_DUYET)
		p = yc.phep_cua(ho[0], hn)[0]
		la("đã duyệt: trừ phép; màn gửi biết đang chặn", (p["con_nam"], p["da_nam"], p["cho_duyet"], p["chan_nam"], p["chan_thang"]), (0, 1, 0, 1, 1))
		truoc = frappe.db.count(yc.DT, {"nhan_vien": nv[0]})
		try:
			yc._gui(ho[0], "nghi", dict(du), bay_gio=sang)
			dung("hết phép phải bị chặn", False)
		except frappe.ValidationError as e:
			frappe.clear_messages()
			dung("câu chặn nói hết phép", "hết phép năm" in str(e))
		la("không tạo thêm đơn nào", frappe.db.count(yc.DT, {"nhan_vien": nv[0]}), truoc)
	cd_tat = dict(cd, chan_het_phep=0)
	with patch.object(cc, "_cd", lambda: cd_tat), patch.object(cc, "quan_ly_cua", lambda *a, **k: TAT_CA), \
			patch.object(yc, "_pham_vi_duyet", lambda: (TAT_CA, True)):
		la("tắt công tắc: màn gửi biết không chặn", yc.phep_cua(ho[0], hn)[0]["chan_nam"], 0)
		y2 = yc._gui(ho[0], "nghi", dict(du, ly_do="Đưa con đi khám"), bay_gio=sang)["ma"]
		nen._DA_TAO.append((yc.DT, y2))
		la("tắt công tắc: hết phép vẫn gửi được, vào hàng chờ duyệt", frappe.db.get_value(yc.DT, y2, "trang_thai"), yc.CHO_DUYET)
		d = [x for x in yc.lam_ds_duyet("cho", chi_ma=[y1, y2])["dong"] if x["ma"] == y2][0]
		dung("người duyệt thấy số còn", "còn 0/1 ngày trong năm" in d.get("phu", ""))
		dung("người duyệt thấy câu vượt mức", "chỉ còn 0 ngày trong năm" in d.get("canh_bao", ""))
		frappe.db.set_value(yc.DT, y2, "trang_thai", yc.DA_DUYET)
		don = [x for x in yc.lam_ds_duyet("da_duyet", chi_ma=[y1, y2])["dong"] if x["ma"] == y2]
		bx = bc.don_xuat(don, hn, hn)
		la("tệp đơn đã duyệt có cột Lý do và đúng lý do của đơn", (bx[1][5], bx[2][5]), ("Lý do", "Đưa con đi khám"))
	with patch.object(cc, "_cd", lambda: cd), patch.object(cc, "quan_ly_cua", lambda *a, **k: TAT_CA), \
			patch.object(yc, "_pham_vi_duyet", lambda: (TAT_CA, True)):

		ma = [cc._xep_them(nay, "sang-km", n, "d-km")["ma"] for n in nv[1:]]
		for m in ma:
			nen._DA_TAO.append((cc.DT_LICH, m))
		cc.gui_lich(nay, "d-km", bp)
		frappe.db.set_value(cc.DT_LICH, ma[0], {"vao_luc": "%s 06:00:00" % nay, "ra_luc": "%s 14:30:00" % nay})
		frappe.db.set_value("Employee", nv[2], {"status": "Left", "relieving_date": hn})
		toi = "%s 22:00:00" % nay
		r = bc.lam_bao_cao(None, None, chi_hs=hs, chi_nv=nv, chi_lich=ma, chi_yc=[y1, y2], bay_gio=toi, cd=cd)
		la("báo cáo chỉ có bộ phận của ca", [x["ma"] for x in r["bo_phan"]], [bp])
		b = r["bo_phan"][0]
		la("quân số hai (một người đã nghỉ), nghỉ việc một, phép đã duyệt hai ngày (hai đơn đã duyệt)", (b["quan_so"], b["nghi"], b["phep"]), (2, 1, 2))
		dung("có giờ công của ca đã chấm đủ", b["gio_cong"] > 0)
		la("tổng khớp dòng", (r["tong"]["quan_so"], r["tong"]["nghi"], r["tong"]["phep"]), (2, 1, 2))
		la("lọc điểm không có lịch: giờ công về 0, quân số giữ nguyên", [(x["quan_so"], x["gio_cong"]) for x in
			bc.lam_bao_cao(None, "d-km", chi_hs=hs, chi_nv=nv, chi_lich=[], chi_yc=[], bay_gio=toi, cd=cd)["bo_phan"]], [(2, 0)])

		kq = cc.lam_bang_cong("hom_nay", nay, chi_ma=ma, bay_gio=toi)
		tep = bc._tep(bc.bang_ngay_xuat(kq["dong"], kq["ngay"]), "cham-cong-thu.xlsx", "Cham cong ngay")
		ws = load_workbook(io.BytesIO(base64.b64decode(tep["tep"]))).active
		la("tệp ngày mở lại được", (ws.cell(1, 1).value, ws.cell(2, 1).value, ws.max_row, tep["so_dong"]),
			("Bảng chấm công ngày %s" % hn.strftime("%d/%m/%Y"), "Họ tên", 4, 2))
		# Bảng theo người lấy ở chế độ tuần: chế độ tháng đọc bản ghi Kỳ công thật của site, ca không đụng tới.
		tuan = cc.lam_bang_cong("tuan", nay, chi_ma=ma, bay_gio=toi)
		bx = cc.bang_xuat(tuan["nguoi"], {}, cc.ghi_chu_ky(nay[:7], {}))
		ws2 = load_workbook(io.BytesIO(base64.b64decode(bc._tep(bx, "bang-cong-thu.xlsx", "Bang cong")["tep"]))).active
		dung("tệp tháng: dòng đầu ghi Chưa khoá kỳ", "Chưa khoá kỳ" in str(ws2.cell(1, 1).value))
		la("tệp theo người: dòng hai là tiêu đề cột, hai người", (ws2.cell(2, 1).value, ws2.max_row), ("Mã nhân viên", 4))
	with patch.object(cc, "_cd", lambda: cd), patch.object(cc, "quan_ly_cua", lambda *a, **k: (False, {"Bộ phận khác " + tag}, set())):
		la("người chỉ quản bộ phận khác: bảng ngày không có dòng nào của bộ phận này", cc.lam_bang_cong("hom_nay", nay, chi_ma=ma, bay_gio=toi)["dong"], [])
		la("và bảng theo người cũng vậy", cc.lam_bang_cong("tuan", nay, chi_ma=ma, bay_gio=toi)["nguoi"], [])
