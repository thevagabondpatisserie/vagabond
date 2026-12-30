"""v1234 máy duyệt tăng ca, đi muộn, về sớm: điều kiện bản 2 (anh Việt 30/12/2026). Phép thuần, dữ liệu giả."""

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()
from vagabond import cham_cong as cc  # noqa: E402
from vagabond import may_duyet_ns as md  # noqa: E402
from vagabond import tang_ca as tc  # noqa: E402

CD = cc.lay_cai_dat({"tang_ca": 1})
NG = "2027-01-05"


def _r(ma, vao, ra, bam_vao, bam_ra, **o):
	gio = lambda x: "%s %s:00" % (NG, x) if x else None
	return dict({"name": ma, "ngay": cc.ngay(NG), "gio_vao": vao, "gio_ra": ra, "vao_luc": gio(bam_vao), "ra_luc": gio(bam_ra), "nghi_giua": 0, "can_ra": 1,
		"trang_thai": cc.DA_GUI, "phat_sinh": 0, "loai_nv": "Toàn thời gian"}, **o)


def _q(*ds, cd=CD):
	return md.quy_ngay(list(ds), cd)


def _quyet(q, ma="A", xin=60, con=False, da_ngay=0, thang=0, **cd):
	return md.quyet_tang_ca(ma, xin, q, con, da_ngay, thang, dict(CD, **cd))[:2]


@ca("v1234 quỹ tăng ca là phần quá 8 giờ thật của CẢ NGÀY, chia theo giờ hết ca, không cấp hai lần; trừ nghỉ giữa ca và khoảng vắng; vào trễ thì ăn vào quỹ")
def _quy():
	q = _q(_r("A", "06:00", "09:00", "06:00", "10:00"), _r("B", "11:00", "16:00", "11:00", "17:00"))
	la("hai ca, làm 10 giờ", (q["lam"], q["lich"], q["du"], q["phut"]), (600, 480, True, {"A": 60, "B": 60}))
	q = _q(_r("B", "11:00", "16:00", "12:00", "17:00"), _r("A", "06:00", "09:00", "06:00", "10:00"))
	la("làm 9 giờ thì cả ngày 60 phút, ca hết trước dùng trước", q["phut"], {"A": 60, "B": 0})
	mot = lambda v, r, **o: _q(_r("A", "06:00", "14:30", v, r, nghi_giua=30, **o))
	la("đủ 8 giờ, ở lại 1 giờ", mot("06:00", "15:30")["phut"], {"A": 60})
	la("vào trễ 40 phút", (mot("06:40", "15:30")["lam"], mot("06:40", "15:30")["phut"]), (500, {"A": 20}))
	la("vào trễ 4 giờ rưỡi, ở lại 5 giờ", mot("10:30", "19:30")["phut"], {"A": 30})
	la("vắng 90 phút giữa ca, chỉ trừ phần dư 60", mot("06:00", "15:30", vang='[["%s 10:00:00", "%s 11:30:00"]]' % (NG, NG))["phut"], {"A": 0})
	la("ca phát sinh, lịch ngắn: không áp quỹ", [_q(*x)["du"] for x in ([_r("A", "06:00", "14:30", "06:00", "15:30", nghi_giua=30), _r("P", "18:00", "23:59", "18:00", "20:00", phat_sinh=1)],
		[_r("A", "06:00", "12:00", "06:00", "13:00")])], [False, False])
	la("ca đã huỷ không kể", _q(_r("A", "06:00", "14:30", "06:00", "15:30", nghi_giua=30), _r("H", "15:00", "20:00", "15:00", "20:00", trang_thai=cc.HUY))["lam"], 540)
	la("đã ra rồi vào lại, quên lần cuối: tính tới lần ra đã bấm", _q(_r("A", "06:00", "14:30", "06:00", None, nghi_giua=30, ra_truoc=NG + " 14:30:00"))["lam"], 480)
	qua = _q(_r("A", "14:00", "22:30", "14:00", None, nghi_giua=30, ra_luc="2027-01-06 00:30:00"))
	la("qua nửa đêm thuộc ngày bắt đầu ca", qua["phut"], {"A": 120})


@ca("v1234 quyết đơn tăng ca: đủ điều kiện thì duyệt đúng phần thật, chưa đủ 8 giờ thì trả lại, quá mức hay thiếu bằng chứng thì về người; mức 0 là 0")
def _quyet_tc():
	q = _q(_r("A", "06:00", "14:30", "06:00", "15:30", nghi_giua=30))
	la("đủ", _quyet(q), (md.DUYET, 60))
	la("xin dư thì duyệt phần đúng", _quyet(_q(_r("A", "06:00", "14:30", "06:40", "15:30", nghi_giua=30))), (md.DUYET, 15))
	la("chưa quá 8 giờ", _quyet(_q(_r("A", "06:00", "14:30", "07:00", "15:30", nghi_giua=30))), (md.TRA, 60))
	hai = _q(_r("A", "06:00", "09:00", "06:00", "10:00"), _r("B", "11:00", "16:00", "12:00", "17:00"))
	la("quỹ đã cho ca trước", _quyet(hai, "B"), (md.TRA, 60))
	la("chờ xác nhận, còn ca chưa xong", (_quyet(_q(_r("A", "06:00", "14:30", "06:00", "15:30", nghi_giua=30, cho_xac_nhan=1))), _quyet(q, con=True)), ((md.NGUOI, 60),) * 2)
	la("lịch dưới 8 giờ, ca phát sinh", (_quyet(_q(_r("A", "06:00", "12:00", "06:00", "13:00"))), _quyet(_q(_r("A", "06:00", "14:30", "06:00", "15:30"), _r("P", "18:00", "23:59", "18:00", "19:00", phat_sinh=1)))), ((md.NGUOI, 60),) * 2)
	la("đúng mức ngày rồi quá một bước", (_quyet(q, da_ngay=60), _quyet(q, da_ngay=75)), ((md.DUYET, 60), (md.NGUOI, 60)))
	la("đúng mức tháng rồi quá một bước", (_quyet(q, thang=19 * 60), _quyet(q, thang=19 * 60 + 15)), ((md.DUYET, 60), (md.NGUOI, 60)))
	dai = _q(_r("A", "06:00", "14:30", "06:00", "18:31", nghi_giua=30), )
	la("quá 12 giờ một ngày", (dai["lam"], _quyet(dai, xin=60, may_tc_ngay_gio=4), _quyet(_q(_r("A", "06:00", "14:30", "06:00", "18:30", nghi_giua=30)), may_ngay_gio=11)), (721, (md.NGUOI, 60), (md.NGUOI, 60)))
	la("mức 0", _quyet(q, may_tc_ngay_gio=0), (md.NGUOI, 60))
	la("còn ca khác chưa ra", [md.con_ca([_r("A", "06:00", "10:00", "06:00", "11:00"), _r("B", "15:00", "20:00", None, None, **o)], "A", NG + " " + g) for o, g in (({}, "11:00:00"), ({}, "20:30:00"), ({"trang_thai": cc.HUY}, "11:00:00"))], [True, False, False])


@ca("v1234 bảng công chỉ cho phần tăng ca nằm trong quỹ ngày, tính lại mỗi lần đọc; lịch dưới 8 giờ hoặc ca cũ thì giữ cách tính cũ")
def _doc():
	r = _r("A", "06:00", "14:30", "06:00", "15:30", nghi_giua=30)
	d = {"phut": 60, "he_so": 1.5}
	phut = lambda x, q: tc.tinh(x, CD, d, q).get("tc_phut") or 0
	la("còn đủ", phut(r, _q(r)), 60)
	sua = dict(r, sua_vao=NG + " 06:35:00")
	la("sửa giờ vào trễ 35 phút sau khi duyệt: còn 15 phút", phut(sua, _q(sua)), 15)
	mat = dict(r, sua_vao=NG + " 08:00:00")
	la("không còn đủ 8 giờ", phut(mat, _q(mat)), 0)
	la("không có quỹ, lịch ngắn", (phut(r, None), phut(_r("A", "06:00", "12:00", "06:00", "13:00"), _q(_r("A", "06:00", "12:00", "06:00", "13:00")))), (60, 60))
	la("ngày áp dụng, công tắc", [md.ap_dung(c, n) for c, n in ((CD, "2026-12-30"), (CD, "2026-12-31"), (dict(CD, may_duyet_don=0), NG))], [False, True, False])


@ca("v1234 đi muộn, về sớm: gửi trước giờ vào ca, trong mức phút và số lần thì duyệt; đúng giờ vào ca, quá phút, quá lần thì về người")
def _muon():
	l = _r("A", "06:00", "14:30", None, None)
	k = lambda p=30, lan=0, bg="05:59", **cd: md.quyet_muon_som(l, p, lan, "%s %s:00" % (NG, bg), dict(CD, **cd))[0]
	la("mọi nhánh", [k(), k(lan=1), k(lan=2), k(p=45), k(bg="06:00"), k(may_muon_lan=0), k(may_muon_phut=0)], [md.DUYET, md.DUYET] + [md.NGUOI] * 5)


@ca("v1234 bấm Gửi đi muộn, về sớm hai lần (Codex #1264): cùng ca, cùng số phút thì trả lại đơn đã duyệt, không đẻ đơn thứ hai; khác số phút thì về người")
def _gui_lai():
	from unittest import mock

	class D(dict):
		__getattr__ = dict.get
	from vagabond import yeu_cau_ns as yc
	l = D(_r("A", "06:00", "14:30", None, None), nhan_vien="NV")
	cu = [D(name="D1", so_phut=15, loai="di_muon", trang_thai=yc.DA_DUYET)]
	moc = mock.Mock()
	moc.db.get_value.return_value, moc.db.exists.return_value, moc.db.sql.return_value = l, None, cu

	def nem(cau, *_a):
		raise ValueError(cau)
	moc.throw.side_effect = nem
	with mock.patch.object(yc, "frappe", moc), mock.patch.object(md, "frappe", moc), mock.patch.object(yc.cc, "_cd", lambda: CD), mock.patch.object(yc, "_dong", lambda r, *a: r["name"]), \
			mock.patch.object(yc, "_so_lan_thang", lambda *a: 0), mock.patch.object(yc, "kiem_gui", lambda *a, **k: "đi tiếp"):
		def gui(loai, p):
			try:
				return yc._gui(D(nhan_vien="NV"), loai, {"lich_ca": "A", "so_phut": p}, NG + " 05:00:00")
			except ValueError as e:
				return str(e)
		la("gửi lại, đổi số phút, loại khác", (gui("di_muon", 15), gui("di_muon", "15"), gui("di_muon", 20), gui("nghi", 15)), ("D1", "D1", "đi tiếp", "đi tiếp"))
	with mock.patch.object(md, "frappe", moc), mock.patch("vagabond.tang_ca._ky_khoa", lambda n: False):
		moc.db.sql.side_effect = lambda q, *a, **k: cu if "order by creation" in q else []
		la("máy không duyệt đè đơn đã duyệt", md.xet_muon_som(D(nhan_vien="NV"), "di_muon", l, 20, cc.lay_cai_dat({}), NG + " 05:00:00")[0], md.NGUOI)


@ca("v1234 đơn máy duyệt thì người từ chối lại được, đơn người duyệt thì không; người đã từ chối thì máy không duyệt đè; mức cài đặt giữ số 0 và chặn trong khoảng")
def _dao():
	may = {"loai": "tang_ca", "thong_tin": md.DAU_DUYET + "x"}
	la("nhận ra", [md.may_tu_duyet(x) for x in (may, dict(may, nguoi_duyet_1="a@example.com"), dict(may, thong_tin=""), dict(may, loai="xac_nhan"))], [True, False, False, False])
	la("máy trả thì gửi lại được, người từ chối thì không", (md.da_bi_nguoi_tu_choi([{"thong_tin": md.DAU_TRA + "x"}]), md.da_bi_nguoi_tu_choi([may]), md.da_bi_nguoi_tu_choi([{}]), md.da_bi_nguoi_tu_choi([])), (False, True, True, False))
	cd = cc.lay_cai_dat({"may_tc_ngay_gio": 0, "may_ngay_gio": 20, "may_tc_thang_gio": 99, "may_duyet_don": 0})
	la("cài đặt", (cd["may_tc_ngay_gio"], cd["may_ngay_gio"], cd["may_tc_thang_gio"], cd["may_duyet_don"]), (0, 12, 20, 0))
	dung("câu gộp số lẻ", md.so(1.5) == "1,5" and md.so(2) == "2")


@ca("v1234 đổi điện thoại: chỉ hoãn nhắc người duyệt trong 30 phút chờ máy cũ; máy đã nhường bấm lại thì gửi duyệt như máy mới, không tự đăng ký, không kẹt ở câu từ chối")
def _doi_may():
	from vagabond import doi_may as dm
	from vagabond import nhac_duyet_ns as nd
	r = lambda **o: {k: v for k, v in dict({"loai": "thiet_bi", "thong_tin": dm.CHO_MAY_CU, "creation": NG + " 09:00:00"}, **o).items() if k in nd.COT}     # đúng các cột việc nhắc đọc
	la("hoãn", [dm.dang_cho(r(**o), NG + " " + g) for o, g in (({}, "09:29:59"), ({}, "09:30:00"), ({"thong_tin": ""}, "09:05:00"), ({"thong_tin": dm.KHONG_PHAI}, "09:05:00"), ({"loai": "xac_nhan"}, "09:05:00"))],
		[True, False, False, False, False])
	cu, moi = cc.ma_thiet_bi("c" * 24), cc.ma_thiet_bi("m" * 24)
	ds = [{"ma": cu, "trang_thai": "Đã thay"}, {"ma": moi, "trang_thai": "Đã duyệt"}]
	la("máy đã nhường, máy mới, máy lạ", (cc.tinh_trang_tb(cu, ds), cc.tinh_trang_tb(moi, ds), cc.tinh_trang_tb("la", ds)), ("thay", "dung", "moi"))
	la("app không chặn lượt bấm gửi duyệt", cc.chan_luc_mo_man(cc.CAU_TB_MOI, "thay"), {"chan": "", "gui_tb": 1})
