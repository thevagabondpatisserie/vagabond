# -*- coding: utf-8 -*-
"""v1252 (anh Việt 30/12/2026): người chấm Ca phát sinh được báo tháng này còn phải làm bao nhiêu tiếng. Dữ liệu giả."""
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()
import frappe  # noqa: E402

from vagabond import bao_cham_cong as b  # noqa: E402
from vagabond import cham_cong as cc  # noqa: E402
from vagabond import gio_thang as g  # noqa: E402

CD = {"gio_chuan_phat_sinh": 8}
P = {"thang": "2027-01", "gio": 149.25, "can": 216.0, "thieu": 66.75, "gio_thang": 216}
PS = {"phat_sinh": 1, "he_so": 1}
LICH = {"phat_sinh": 0, "he_so": 1}


def _x(ps=18, lich=(), dang=0, bg="2027-01-23 16:47:00", **p):
	tinh = [(PS, {"k": "dung_gio"})] * ps + [(LICH, {"k": k}) for k in lich] + [(PS, {"k": "dang_lam"})] * dang
	return g.them(dict(P, **p), tinh, CD, bg)


@ca("v1252 câu báo: đã làm bao nhiêu, còn phải làm bao nhiêu tiếng, còn mấy ngày; ngày cuối tháng; đủ giờ; đang trong ca thì nói rõ chưa tính")
def _cau():
	la("còn thiếu", g.cau(_x()), "Tháng 1: đã làm 149,25/216 tiếng, còn phải làm 66,75 tiếng trong 8 ngày nữa.")
	la("ngày cuối", g.cau(_x(bg="2027-01-31 17:00:00")), "Tháng 1: đã làm 149,25/216 tiếng, còn phải làm 66,75 tiếng, hôm nay là ngày cuối tháng.")
	la("ca đêm cuối tháng ra lúc rạng sáng tháng sau", _x(bg="2027-02-01 00:40:00")["ngay_con"], 0)
	la("đủ", g.cau(_x(gio=220.0, thieu=0.0)), "Tháng 1: đã làm 220/216 tiếng, đã đủ giờ.")
	la("đang làm", g.cau(_x(dang=1)).endswith("ngày nữa. Chưa tính ca đang làm."), True)
	la("có ngày nghỉ đã duyệt", g.cau(dict(_x(), co_nghi=1)).endswith("Chưa trừ ngày nghỉ đã duyệt."), True)
	la("tháng có lễ", (g.cau(dict(_x(), co_nghi=1, co_le=1)).split("nữa.")[1], "Chưa trừ" in g.cau(dict(_x(gio=216.0, thieu=0.0), co_le=1))), (" Chưa trừ ngày lễ, ngày nghỉ đã duyệt.", False))
	la("vào làm giữa tháng: không bảo làm đủ chuẩn cả tháng", (g.cau(dict(_x(), moi_vao=1)), g.ngan(dict(_x(), moi_vao=1))),
		("Tháng 1: đã làm 149,25 tiếng ca phát sinh.", "tháng 1 đã làm 149,25 tiếng"))
	la("thiếu vài phút vẫn ra số khác 0", "còn phải làm 0,02 tiếng" in g.cau(_x(thieu=0.02)), True)


@ca("v1252 ai được báo: ca phát sinh nhiều hơn ca có lịch; người làm theo lịch lỡ một ca phát sinh thì không; ca đã xếp chưa làm tới được trừ ra; ca huỷ không đếm")
def _ai():
	x = _x(ps=1, lich=["dung_gio"] * 12 + ["sap_toi"] * 3)
	la("làm theo lịch: không báo", (x["chinh"], g.cau(x), g.ngan(x)), (0, "", ""))
	la("bằng nhau: không báo", _x(ps=3, lich=["dung_gio"] * 3)["chinh"], 0)
	x = _x(lich=["sap_toi", "sap_toi", "huy", "dung_gio"])
	la("hai ca sắp tới trừ 16 tiếng", (x["da_xep"], x["con"]), (16.0, 50.75))
	dung("nói rõ ngoài ca đã xếp", "còn phải làm 50,75 tiếng ngoài ca đã xếp" in g.cau(x))
	dung("ca đã xếp lấp hết", "phần còn lại đã có ca xếp sẵn" in g.cau(_x(lich=["sap_toi"] * 9)))
	la("ca huỷ không làm đổi cách nhận ra", _x(ps=2, lich=["huy"] * 9)["chinh"], 1)
	la("tháng 12/2026 còn giờ nằm ở iPOS: chưa báo", (_x(thang="2026-12", bg="2026-12-31 17:00:00")["chinh"], g.cau(_x(thang="2026-12", bg="2026-12-31 17:00:00"))), (0, ""))
	la("tháng chưa có ca phát sinh", (g.cau(None), g.ngan(None)), ("", ""))


@ca("v1252 (Codex #1287) ca có lịch vào muộn đang làm vẫn được trừ như ca vào đúng giờ; làm xong thì thôi; phần thiếu nằm ở ca đã xếp thì không nói đủ giờ")
def _codex():
	cd = dict(cc.MAC_DINH, gio_chuan_phat_sinh=8)
	r = {"ngay": "2027-01-23", "gio_vao": "08:00", "gio_ra": "16:00", "vao_luc": "2027-01-23 08:10:00", "ra_luc": None, "can_ra": 1,
		"cho_muon": 5, "phat_sinh": 0, "he_so": 1, "trang_thai": cc.DA_GUI}

	def xep(r, luc):
		t = cc.tinh_ca(r, cd, luc)
		return t["k"], g.them(dict(P), [(PS, {"k": "dung_gio"})] * 18 + [(r, t)], cd, luc)["da_xep"]
	la("vào muộn, đang làm", xep(r, "2027-01-23 09:00:00"), ("di_muon", 8.0))
	la("vào đúng giờ, đang làm", xep(dict(r, vao_luc="2027-01-23 08:00:00"), "2027-01-23 09:00:00"), ("dang_lam", 8.0))
	la("vào muộn, đã ra", xep(dict(r, ra_luc="2027-01-23 16:00:00"), "2027-01-23 16:05:00"), ("di_muon", 0.0))
	x = _x(gio=208.0, thieu=8.0, lich=["sap_toi"])
	la("còn một ca đã xếp", (x["con"], g.ngan(x), g.tin(x, "", "")[0]), (0.0, "tháng 1 còn ca đã xếp", "Còn ca đã xếp"))
	x = _x(gio=216.0, thieu=0.0)
	la("vào muộn, bấm ra sớm nên chưa đủ giờ nghỉ, ra 0 giờ công: ca đã xong, không trừ nữa",
		xep(dict(r, ra_luc="2027-01-23 08:20:00", nghi_giua=30), "2027-01-23 09:00:00")[1], 0.0)
	la("đủ thật", (g.ngan(x), g.tin(x, "", "")[0]), ("tháng 1 đủ giờ", "Đủ giờ tháng 1"))


@ca("v1252 chuẩn tháng theo ngày nghỉ từng người: khớp cột Công chuẩn Adecco (21 và 25 công kiểu tháng 11), tháng 1/2027 là 21 và 26 công; tháng 12/2026 về trước giữ cách cũ; ngày nghỉ khai từ tháng nào áp từ tháng đó")
def _nghi_tuan():
	import datetime

	from vagabond import nghi_tuan_ns as nt

	la("tháng 30 ngày có 5 Chủ Nhật", [nt.ngay_cong(datetime.date(2026, 11, 1), 30, n) for n in (1, 2)], [25, 21])
	la("tháng 1/2027", [(cc.chuan_thang_ps("2027-01", CD, n)["ngay_cong"], cc.chuan_thang_ps("2027-01", CD, n)["gio_thang"]) for n in (1, 2, None)], [(26, 208), (21, 168), (26, 208)])
	la("tháng cũ không đổi dù khai 2 ngày", cc.chuan_thang_ps("2026-12", CD, 2)["gio_thang"], 216)
	x = {"moc": nt.moc('{"2027-01": 2, "2027-03": 1}'), "onboard": nt.HAI_NGAY}
	la("theo mốc", [nt.so_ngay(x, t) for t in ("2027-01", "2027-02", "2027-03", "2028-01")], [2, 2, 1, 1])
	la("chưa khai thì theo phiếu Onboard, không phiếu thì một ngày", (nt.so_ngay({"moc": {}, "onboard": nt.HAI_NGAY}, "2027-01"), nt.so_ngay(None, "2027-01")), (2, 1))
	la("ô hỏng coi như chưa khai", [nt.moc(v) for v in (None, "", "[1]", "hỏng", '{"2027-01": 9}')], [{}] * 5)
	tuan = [{"ngay": "2027-01-%02d" % d, "vao": "08:30"} for d in (4, 5, 6, 7, 8, 11, 12, 13)]
	la("gợi ý hai ngày; ít ngày hoặc có Thứ Bảy thì không", (nt.goi_y(tuan), nt.goi_y(tuan[:7]), nt.goi_y(tuan + [{"ngay": "2027-01-09", "vao": "08:30"}])), (2, 0, 0))
	m = nt.cho_man(None, "2026-12", tuan, CD)
	la("xem tháng 12 thì đổi áp từ tháng 1", (m["so"], m["khai"], m["tu"], m["goi_y"], m["can"]), (1, 0, "2027-01", 2, {"1": 208, "2": 168}))
	la("đã khai thì thôi gợi ý", nt.cho_man({"moc": {"2027-01": 1}}, "2027-01", tuan, CD)["goi_y"], 0)


@ca("v1252 (Codex #1287) phiếu Onboard đề xuất lại: chuẩn đã duyệt giữ nguyên; duyệt lại đổi ngày nghỉ thì áp từ tháng đó, tháng cũ không đổi; đổi ô khác không đè số khai tay")
def _nho_onboard():
	from vagabond import nghi_tuan_ns as nt

	ngay_ = lambda tho, *th: [nt.so_ngay({"moc": nt.moc(tho), "onboard": nt.da_nho(tho)}, t) for t in th]  # noqa: E731
	a = nt.ghi_ob("", nt.HAI_NGAY, "2027-03")
	la("ghi lại giá trị đang áp, từ đầu", ngay_(a, "2027-01", "2027-03"), [2, 2])
	la("duyệt lại không đổi ngày nghỉ", nt.ghi_ob(a, nt.HAI_NGAY, "2027-04"), None)
	b1 = nt.ghi_ob(a, "Nghỉ chủ nhật", "2027-04")
	la("đổi sang một ngày từ tháng 4", ngay_(b1, "2027-03", "2027-04"), [2, 1])
	tay = nt.ghi_ob('{"2027-02": 1}', nt.HAI_NGAY, "2027-03")
	la("đã khai tay: chỉ ghi nhớ", (ngay_(tay, "2027-02", "2027-05"), nt.da_nho(tay)), ([1, 1], nt.HAI_NGAY))
	ths = ["2027-%02d" % i for i in range(1, 8)]
	hong = []
	for cu in ("Nghỉ chủ nhật", "Nghỉ xoay ca", nt.HAI_NGAY):
		for moi in ("Nghỉ chủ nhật", "Nghỉ xoay ca", nt.HAI_NGAY):
			for tay in ("", '{"2027-01": 1}', '{"2027-03": 1}', '{"2027-03": 2}', '{"2027-06": 2}'):
				t0 = nt.ghi_ob(tay, cu, "2027-02")
				t1 = nt.ghi_ob(t0, moi, "2027-04") or t0
				if ngay_(t1, *ths[:3]) != ngay_(t0, *ths[:3]) or cu != moi and ngay_(t1, "2027-04", "2027-07") != [2 if moi == nt.HAI_NGAY else 1] * 2:
					hong.append((cu, moi, tay))
	la("duyệt lại từ tháng 4, mọi cặp ngày nghỉ và số khai tay: tháng 1 tới 3 giữ nguyên, từ tháng 4 theo phiếu mới", hong, [])
	la("phiếu không có ngày nghỉ", nt.ghi_ob("", "", "2027-03"), None)
	mot = nt.ghi_ob("", "Nghỉ xoay ca", "2027-03")
	la("một ngày: không tính là đã khai nên vẫn gợi ý được", (nt.moc(mot), ngay_(mot, "2027-05")), ({}, [1]))


@ca("v1252 (rà #1287) Ca phát sinh đầu tiên của tháng còn đang làm: từ tháng 1/2027 màn Chấm công có câu theo chuẩn từng người; tháng 12/2026 và người làm theo lịch thì không có số nào, không hiện còn thiếu cả tháng")
def _ca_dau():
	from vagabond import nghi_tuan_ns as nt

	def doc(ng, so=1, lich=0):
		ds = [frappe._dict(ngay=ng, phat_sinh=1, he_so=1)] + [frappe._dict(ngay=ng, phat_sinh=0, he_so=1)] * lich
		kq = lambda ds, *a: [(r, {"k": "dang_lam" if r.phat_sinh else "sap_toi", "ps": 0, "gio": 0, "cong": 0}) for r in ds]  # noqa: E731

		class Db:
			def get_value(self, *a, **k):
				return None
		from vagabond import yeu_cau_ns
		with patch.object(cc, "dong_lich", lambda loc: ds), patch.object(cc, "tinh_nhieu", kq), patch.object(frappe, "db", Db(), create=True), \
				patch.object(nt, "cua", lambda nv: {"NV1": {"moc": {"2026-01": so}}}), patch.object(yeu_cau_ns, "nghi_trong", lambda *a: []):
			return cc.ps_thang_cua("NV1", ng, dict(cc.MAC_DINH, gio_chuan_phat_sinh=8), "%s 09:00:00" % ng)
	la("31/12/2026: không có số", doc("2026-12-31"), None)
	for so, can in ((1, 208), (2, 168)):
		c = doc("2027-01-01", so)["cau"]
		la("01/01/2027 nghỉ %d ngày" % so, ("đã làm 0/%d tiếng, còn phải làm %d tiếng" % (can, can) in c, "Chưa tính ca đang làm." in c), (True, True))
	la("người làm theo lịch, lỡ một ca phát sinh", doc("2027-01-04", lich=3), None)


@ca("v1252 thông báo: số tiếng đứng đầu, tiêu đề không quá 20 chữ; tin giám đốc ghi số tiếng ngay sau chữ Ca phát sinh, quản lý thì không")
def _tin():
	la("thân", g.tin(_x(), "08:39", "16:47"), ("Còn 66,75 tiếng",
		"Tháng 1: đã làm 149,25/216 tiếng, còn phải làm 66,75 tiếng trong 8 ngày nữa.\nCa vừa xong: vào 08:39, ra 16:47"))
	for x in (_x(), _x(gio=0.0, thieu=216.0), _x(thieu=0.0), dict(_x(), moi_vao=1)):
		dung("tiêu đề ngắn", len(g.tin(x, "", "")[0]) <= 20)
	r = {"ten_ca": "Ca phát sinh", "gio_vao": "08:39", "gio_ra": "23:59", "vao_luc": "2027-01-23 08:39:00", "phat_sinh": 1}
	l = {"loai": "Ra ca", "luc": "2027-01-23 16:47:00", "ho_ten": "Trần Mẫu An"}
	la("giám đốc", b.soan(l, [r], "Bộ Phận Mẫu", "Điểm Một", [{}], "", g.ngan(_x()))[1].split("\n")[1], "Ca phát sinh, tháng 1 còn 66,75 tiếng")
	la("không có số thì như cũ", b.soan(l, [r], "Bộ Phận Mẫu", "Điểm Một", [{}])[1].split("\n")[1], "Ca phát sinh")


@ca("v1252 gửi: chính người ra ca nhận dù không quản lý nào nhận; chỉ giám đốc thấy số tiếng; Vào ca, ca có lịch thì không gửi; đọc số hỏng thì tin cũ vẫn đi")
def _gui():
	from vagabond import onboard, thong_bao

	D = frappe._dict
	r = D(name="L1", nhan_vien="NV1", ngay="2027-01-23", bo_phan="BP", diem="d1", ten_ca="Ca phát sinh", gio_vao="08:39", gio_ra="23:59",
		vao_luc="2027-01-23 08:39:00", ra_luc="2027-01-23 16:47:00", phat_sinh=1)
	l = D(name="LC1", loai="Ra ca", luc="2027-01-23 16:47:00", ho_ten="Trần Mẫu An", nhan_vien="NV1", nguoi_dung="nv@x.test", lich_ca="L1", diem="d1")
	goi, loi = {}, []

	class Db:
		def get_value(self, dt, *a, **k):
			return 1 if dt == "User" else l

	def bam(gd, ql, doc=lambda *a, **k: _x()):
		goi.clear()
		cd = {"bo_phan": {"BP": {"phu_trach": ql}}, "quyen": {}, "diem": [{"ma": "d1", "ten": "Điểm Một", "phu_trach": ""}]}
		with patch.object(frappe, "db", Db(), create=True), patch.object(frappe, "log_error", lambda *a, **k: loi.append(a[-1]), create=True), \
				patch.object(frappe, "get_traceback", lambda *a: "", create=True), patch.object(cc, "_cd", lambda: cd), \
				patch.object(cc, "dong_lich", lambda loc: [r]), patch.object(cc, "tinh_nhieu", lambda x, *a: [(y, {}) for y in x]), \
				patch.object(cc, "ps_thang_cua", doc), patch.object(b, "_da_tat", lambda u: 0), patch.object(b, "_con_sot", lambda x: ""), \
				patch.object(b, "_giam_doc", lambda: set(gd)), patch.object(onboard, "_ten_bp", lambda x: "Bộ Phận Mẫu"), \
				patch.object(thong_bao, "gui", lambda u, td, than, duong, tag, giu_phut=None: goi.update({u: (td, than, duong)}) or {"gui": 1}):
			return b.gui_tin("LC1", ["L1"])
	la("không ai quản lý: nhân viên vẫn nhận, không đếm vào số người quản lý", (bam([], []), sorted(goi), goi["nv@x.test"][0], goi["nv@x.test"][2]),
		(0, ["nv@x.test"], "Còn 66,75 tiếng", "/cham-cong"))
	bam(["gd@x.test"], ["ql@x.test"])
	la("giám đốc có số, quản lý không", ("còn 66,75 tiếng" in goi["gd@x.test"][1], "tiếng" in goi["ql@x.test"][1]), (True, False))

	def hong(*a, **k):
		raise RuntimeError("giả hỏng")
	la("đọc hỏng: tin giám đốc vẫn đi, có ghi lỗi", (bam(["gd@x.test"], [], hong), sorted(goi), loi), (1, ["gd@x.test"], ["gio_thang: doc so tieng"]))
	l.update({"loai": "Vào ca"})
	bam(["gd@x.test"], [])
	la("Vào ca: không gửi nhân viên", sorted(goi), ["gd@x.test"])
	l.update({"loai": "Ra ca"})
	r.update({"phat_sinh": 0})
	bam(["gd@x.test"], [])
	la("ca có lịch: không gửi nhân viên", sorted(goi), ["gd@x.test"])
