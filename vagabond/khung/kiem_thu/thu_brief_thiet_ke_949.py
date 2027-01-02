"""v949 Brief thiết kế: phép thuần và màn /bep chạy thật trong node (dữ liệu giả)."""
import json
import os
import subprocess

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import brief_thiet_ke as B

HN = "2026-12-22"


def _d(**x):
	return B.chuan(dict({"loai": B.L_MXH, "ten": "Bài mẫu", "co": ["post"], "chu_bat_buoc": "Chữ mẫu", "han": "2026-12-24"}, **x))


@ca("v949 brief đủ ô theo từng loại mới gửi được")
def _thieu():
	la("đủ", B.thieu(_d(), HN), [])
	la("chưa chọn loại", B.thieu(B.chuan({}), HN), ["Chọn loại thiết kế"])
	la("mạng xã hội thiếu khổ", B.thieu(_d(co=[]), HN), ["Chọn khổ ảnh"])
	la("khổ của loại khác không tính", B.thieu(_d(co=["v916"]), HN), ["Chọn khổ ảnh"])
	la("bao bì cần đủ ba cạnh", B.thieu(_d(loai=B.L_BAO_BI, dai="24", rong="24", cao="0"), HN), ["Điền đủ Dài, Rộng, Cao của hộp"])
	la("bao bì số lẻ dấu phẩy", _d(loai=B.L_BAO_BI, dai="24,5", rong="10", cao="3")["dai"], 24.5)
	la("in ấn cần khổ", B.thieu(_d(loai=B.L_IN, dung_cho="Tiệm dùng"), HN), ["Điền khổ cần in"])
	la("in ấn phải chọn in cho ai", B.thieu(_d(loai=B.L_IN, co_khac="A5"), HN), ["Chọn In cho ai: tiệm dùng, để tặng hay in cho đơn khách"])
	la("bao bì mặc định tiệm dùng, bỏ đơn khách", (_d(loai=B.L_BAO_BI, don_khach="X")["dung_cho"], _d(loai=B.L_BAO_BI, don_khach="X")["don_khach"]), ("Tiệm dùng", ""))
	la("hạn hôm nay được", B.thieu(_d(han=HN), HN), [])
	la("hạn đã qua bị chặn", B.thieu(_d(han="2026-12-21"), HN), ["Ngày Cần xong trước đã qua, chọn ngày từ hôm nay"])
	la("sửa brief quá hạn, giữ hạn cũ", B.thieu(_d(han="2026-12-21"), HN, "2026-12-21"), [])
	d = _d(loai=B.L_VIDEO, co="v916", dai="9", nha_in="NCC", chat_lieu="giấy", thoi_luong="30")
	la("ô không thuộc loại bị bỏ", (d["dai"], d["nha_in"], d["chat_lieu"], d["thoi_luong"]), (0, None, "", 30))


@ca("v949 ai làm được gì ở từng bước, người làm không tự duyệt")
def _quyen():
	def q(tt, user="mkt", loai=B.L_MXH, soan=1, duyet=1, gd=0):
		r = B.quyen({"trang_thai": tt, "nguoi_lam": "ds", "loai": loai}, user, soan, duyet, gd)
		return sorted(k for k, v in r.items() if v)
	la("designer không vai, chờ nhận", q(B.TT_CHO_NHAN, "ds", soan=0, duyet=0), ["nhan", "nop", "xem"])
	la("designer lúc chờ duyệt chỉ xem", q(B.TT_DUYET, "ds", soan=0, duyet=0), ["xem"])
	la("designer lúc cần sửa", q(B.TT_SUA, "ds", soan=0, duyet=0), ["danh_dau", "nop", "xem"])
	la("người ngoài không xem", q(B.TT_LAM, "khac", soan=0, duyet=0), [])
	la("Marketing duyệt", q(B.TT_DUYET), ["duyet", "huy", "xem"])
	la("Marketing tự làm không tự duyệt", q(B.TT_DUYET, "ds"), ["huy", "xem"])
	dung("giám đốc tự làm vẫn duyệt được", "duyet" in q(B.TT_DUYET, "ds", gd=1))
	dung("Marketing không duyệt bước giám đốc", "duyet" not in q(B.TT_GD, loai=B.L_BAO_BI))
	la("đã duyệt mạng xã hội", q(B.TT_XONG), ["nop_goc", "tao_bai", "xem"])
	la("đã duyệt bao bì không tạo bài", q(B.TT_XONG, loai=B.L_BAO_BI), ["xem"])
	la("v1314 bao bì, in ấn đã duyệt không nhận tệp ngoài bản duyệt, video thì nhận", ["nop_goc" in q(B.TT_XONG, "ds", loai=x) for x in B.LOAI], [True, False, True, False])
	la("v1314 designer đã được duyệt: chỉ nộp thêm tệp gốc, không nộp bản mới", q(B.TT_XONG, "ds", soan=0, duyet=0), ["nop_goc", "xem"])
	la("v1314 người ngoài không nộp được tệp gốc", q(B.TT_XONG, "khac", soan=0, duyet=0), [])
	la("v1314 chưa duyệt thì chưa có ô tệp gốc", [x for x in B.TRANG_THAI if "nop_goc" in q(x, "ds")], [B.TT_XONG])
	la("đã huỷ là hết", q(B.TT_HUY), ["xem"])
	la("sau duyệt", [B.sau_duyet(x, False) for x in B.LOAI], [B.TT_XONG, B.TT_GD, B.TT_GD, B.TT_XONG])
	la("giám đốc duyệt thẳng", [B.sau_duyet(x, True) for x in B.LOAI], [B.TT_XONG] * 4)


@ca("v949 quá hạn, khoảng ngày, link, tin, xếp người")
def _phu():
	la("quá hạn", B.qua_han(B.TT_LAM, "2026-12-20", HN), 2)
	la("hạn hôm nay chưa quá", B.qua_han(B.TT_LAM, HN, HN), 0)
	la("đã duyệt thì thôi", B.qua_han(B.TT_XONG, "2026-12-01", HN), 0)
	la("tuần này", [str(x) for x in B.khoang_han("tuan_nay", "2026-12-27")], ["2026-12-21", "2026-12-27"])
	la("tháng này cuối tháng 12", [str(x) for x in B.khoang_han("thang_nay", "2026-12-31")], ["2026-12-01", "2026-12-31"])
	la("tháng hai", [str(x) for x in B.khoang_han("thang_nay", "2027-02-28")], ["2027-02-01", "2027-02-28"])
	la("link tốt", B.chuan_link(" https://drive.example/abc "), "https://drive.example/abc")
	la("link xấu", [B.chuan_link(x) for x in ("javascript:alert(1)", "https://a b", "https://a.vn/\"x", "")], [""] * 4)
	la("ô đã đổi", B.khac({"ten": "A", "han": "2026-12-22"}, {"ten": "A", "han": "2026-12-23"}), ["Cần xong trước"])
	la("designer lên đầu", [x["ten"] for x in B.xep_nguoi([{"ten": "A"}, {"ten": "B", "bo_phan": "Marketing"}, {"ten": "C", "chuc_danh": "Graphic Designer"}])], ["C", "B", "A"])
	for v in ("giao", "doi", "tra", "nop", "gd", "xong", "tep_goc", "huy", "nhac", "cho_lam"):
		td, _x = B.tin(v, _d())
		dung("tin %s có tên việc" % v, "Bài mẫu" in td)
	la("đang ở đâu", [B.giu(x) for x in B.TRANG_THAI], ["Designer", "Designer", "Marketing", "Designer", "Giám đốc", "", ""])


@ca("v949 báo tin nhận cả dòng get_all (frappe._dict) lẫn phiếu, bước giám đốc dùng đúng mã tin")
def _bao():
	import unittest.mock as um

	class _Dong(dict):
		"""Như frappe._dict: hỏi thuộc tính không có thì trả None."""
		__getattr__ = dict.get

	class _Phieu:
		def as_dict(self):
			return {"name": "BTK-GIA", "ten": "Giả", "loai": B.L_BAO_BI, "trang_thai": B.TT_GD, "han": HN, "dai": 1, "rong": 1, "cao": 1}

	goi = []
	with um.patch("vagabond.kenh_zalo.bao", lambda *a, **k: goi.append((k["ma_tin"], k["nguoi_giu"], k["nguon"]))), um.patch.object(B, "_link", lambda ma: ma):
		B._bao(_Dong(name="BTK-GIA", ten="Giả", loai=B.L_MXH, trang_thai=B.TT_LAM, han=HN), "nhac", ["ds@vagabond.invalid"], khoa="k")
		B._bao(_Phieu(), "gd", ["gd@vagabond.invalid"])
		B._bao(_Phieu(), "gd", [None, ""])
	la("tin đúng mã, đúng người, đúng bước", goi, [("mkt_brief", [["ds@vagabond.invalid"]], "BTK-GIA|" + B.TT_LAM), ("bgd_brief_cho_duyet", [["gd@vagabond.invalid"]], "BTK-GIA|" + B.TT_GD)])


@ca("v1421 người làm chỉ bị báo, bị nhắc thứ Hai tới thứ Sáu; người duyệt như cũ; cuối tuần không mất tin duyệt, huỷ")
def _trong_tuan():
	import unittest.mock as um
	sau, bay, cn, hai = "2027-01-01", "2027-01-02", "2027-01-03", "2027-01-04"
	la("nhắc việc chưa tới hạn", [B.nhac_gi(B.TT_CHO_NHAN, "2027-01-08", x) for x in (sau, bay, cn, hai)], [("cho_lam", B.TT_CHO_NHAN), None, None, ("cho_lam", B.TT_CHO_NHAN)])
	la("quá hạn cuối tuần dồn sang thứ Hai", [B.nhac_gi(B.TT_LAM, bay, x) for x in (bay, cn, hai)], [None, None, ("nhac", "Quá hạn 2 ngày, " + B.TT_LAM.lower())])
	la("hạn hôm nay", B.nhac_gi(B.TT_SUA, hai, hai), ("nhac", "Hạn là hôm nay, " + B.TT_SUA.lower()))
	la("chờ duyệt: tới hạn mới nhắc, cả cuối tuần", [B.nhac_gi(B.TT_DUYET, bay, x) for x in (sau, bay)], [None, ("nhac", "Hạn là hôm nay, " + B.TT_DUYET.lower())])
	la("đã đóng thì thôi", [B.nhac_gi(x, sau, hai) for x in (B.TT_XONG, B.TT_HUY)], [None, None])
	d = {"name": "BTK-GIA", "ten": "Giả", "loai": B.L_VIDEO, "trang_thai": B.TT_CHO_NHAN, "han": hai, "nguoi_lam": "ds"}

	def bao(hn):
		goi = []
		with um.patch("vagabond.kenh_zalo.bao", lambda *a, **k: goi.append(k["nguoi_giu"][0])), um.patch.object(B, "_link", lambda ma: ma), um.patch.object(B, "_hom_nay", lambda: B.ngay(hn)):
			for v in ("giao", "doi", "tra", "nhac", "cho_lam", "xong", "huy"):
				B._bao(d, v, ["ds", "mkt"] if v == "tra" else ["ds"])
		return goi
	la("thứ Bảy, Chủ nhật: chỉ người giao nhận tin trả lại, người làm chỉ nhận duyệt và huỷ", [bao(bay), bao(cn)], [[["mkt"], ["ds"], ["ds"]]] * 2)
	la("thứ Hai báo đủ", len(bao(hai)), 7)


@ca("v949 màn Brief thiết kế chạy thật: gửi, ghim, nộp, trả lại, duyệt, mở từ tin Zalo")
def _man():
	goc = os.path.dirname(os.path.abspath(__file__))
	r = subprocess.run(["node", os.path.join(goc, "hanh_vi", "brief_thiet_ke_949.js")], capture_output=True, timeout=60)
	la("node chạy được: " + r.stderr.decode("utf-8")[-600:], r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8"))
	la("địa chỉ", k["dia_chi"], ["BTK-26-12-0001", "", "", ""])
	la("danh sách mở sẵn Đang mở", k["ds_tham"], "mo")
	dung("dòng có trạng thái và chỗ đang giữ", all(x in k["ds_html"] for x in ("Cần sửa", "Quá hạn 2 ngày", "Đang ở: Designer")))
	la("designer không có nút Brief mới", k["ds_nut_ds"], False)
	la("form trống không gửi", k["form_thieu"], [0, "Còn thiếu: Tên việc, Đăng ở đâu, Chữ bắt buộc có, Cần xong trước."])
	la("tự chọn designer", k["nguoi_mac_dinh"], "ds@vagabond.invalid")
	la("gửi đúng dữ liệu, bấm hai lần một lượt", k["gui"], {"so": 1, "ten": "Bài mẫu", "co": ["post"], "nguoi": "ds@vagabond.invalid", "khoa": True})
	la("đổi loại giữ chữ đã gõ", k["doi_loai"], "Giữ chữ này")
	la("đóng app lúc đang gửi, mở nháp vẫn gửi, cùng khoá lượt gửi", k["nhap_gui_lai"], [1, True])
	la("người khác vừa đổi: giữ chữ đang sửa, lấy ô mình chưa đụng, chưa xoá nháp, báo ô cả hai cùng đổi", k["xung_dot_form"], ["Tôi đang sửa", "Người khác", 0, True])
	la("lưu lần hai theo bản mới", k["luu_lai"], [9, "Tôi đang sửa", "Người khác"])
	la("góp ý gửi hỏng thì chữ còn, gửi được thì bỏ", [k["gop_y_con"], k["gop_y_xong"]], ["chữ dài vừa gõ", ""])
	la("ghim đúng chỗ chạm", k["ghim"], {"x": 25, "y": 50, "tep": "T1", "vong": 1, "chu": "sáng hơn"})
	la("designer chạm ảnh không ghim", k["ghim_ds"], 0)
	la("ghim bản trước đặt lên ảnh bản mới", k["ghim_ke"], {"T2": [1, 2]})
	la("góp ý sửa ở bản cũ không theo nữa", k["ghim_cu"], [2])
	la("nộp tệp và link", k["nop"], {"tep": ["F1"], "link": "https://drive.example/a", "ban_luu": 5})
	la("nộp xong thì hết tệp chờ", k["nop_sach"], [0, ""])
	la("bản cũ không ghi đè tệp đã chọn", k["xung_dot_giu"], [1, "Brief vừa đổi ở máy khác, đã nạp bản mới. Xem lại rồi bấm tiếp."])
	la("trả lại", k["tra"], "sửa giúp")
	la("bao bì nói rõ chuyển giám đốc", k["duyet_hoi"], "Bản này chuyển giám đốc duyệt cuối.")
	la("trả lời muộn không vẽ đè", k["muon"], True)
	la("rời form lúc đang gửi: không dựng, không lùi màn", k["roi"], [True, True, "Việc này đã có brief do Mẫu gửi nên không gửi thêm."])
	la("v1314 đã duyệt: có ô chọn tệp gốc, không có nút nộp bản mới", k["goc_trong"], [True, False, False, True])
	la("v1314 nộp hỏng thì tệp vừa chọn còn", k["goc_hong"], [1, True])
	la("v1314 nộp đúng đường tệp gốc, bản duyệt vẫn đứng riêng", k["goc_nop"], [["F9"], 5, 0, 0, True, True, False])
	la("v1314 bỏ tệp nộp nhầm", k["goc_bo"], "G1")
	la("v1314 Marketing bấm nộp giúp mới mở ô, vẫn có Tạo bài đăng", k["goc_mkt"], [False, True, True])
	la("v1314 người chỉ xem: thấy tệp, không có nút sửa", k["goc_xem"], [True, False, False])
	la("v1314 tên theo loại", k["goc_loai"], ["Ảnh gốc để đăng", "Video gốc để đăng"])
	la("v1314 video gốc phát được, báo ngày xoá", k["goc_video"], [True, True])
	la("v1314 30 tệp: nút chọn đứng trước danh sách, chỉ hiện 3 tệp mới nhất, bấm mới mở hết, thu lại được", k["goc_nhieu"], [True, 3, "G30", 30, 3])
	la("v1314 người chỉ xem: bản đã duyệt đứng trước tệp gốc", k["goc_nhieu_xem"], [True, 3])
	la("v1314 tạo bài khi brief nhiều ảnh hơn chỗ của bài: báo số ảnh còn lại", k["goc_bai_du"], ["Bài đã đủ số ảnh, còn 10 ảnh trong brief chưa đưa vào. Muốn dùng thì bỏ bớt ảnh trong bài rồi tải ảnh đó lên.", "Bài dùng 20 ảnh gốc để đăng."])
	la("v1314 video gốc đã tự xoá: người làm bỏ được, người chỉ xem thì không", k["goc_het_han"], [True, False])


@ca("v1314 brief nhiều ảnh hơn chỗ của bài đăng vẫn tạo được bài, báo số ảnh chưa đưa vào")
def _bai_du_anh():
	from types import SimpleNamespace as O
	from unittest import mock as um
	from vagabond import bai_dang as bd

	def chay(so, hong=0):
		tep = [O(name="g%d" % i, vong=1, loai=B.T_GOC, ten_tep="a.jpg", file_url="/private/files/%d" % i) for i in range(so)]
		for t in tep:
			t.get = lambda k, t=t: getattr(t, k, None)
		doc = O(name="BRF-GIA", tep=tep, vong=1, co="post", ten="Bài mẫu", bai_dang="")
		co = []
		bai = {"name": "BD-GIA", "ban_luu": 1, "anh": co}

		def them(ma, ban_luu, url):
			if len(co) >= bd.TOI_DA_ANH_BAI:
				raise ValueError("Một bài tối đa")
			co.append(url)
			return {"bai": bai}

		dem = []

		def mo(a, *k):
			if not isinstance(a, dict):
				return O(get_content=lambda: b"x")
			dem.append(1)
			return O(insert=lambda **k: None, file_url="/files/%d" % len(dem))
		with um.patch.multiple(B, _doc_khoa=lambda ma: doc, _kiem=lambda *a: None, _luu=lambda *a: None, _cho_man=lambda d, **k: k), \
				um.patch.multiple(bd, tao=lambda **k: {"bai": bai}, luu=lambda *a: {"bai": bai}, them_anh=them,
					_do_anh=lambda u: {"rong": 0 if len(dem) <= hong else 9}), um.patch.object(B.frappe, "get_doc", mo, create=True):
			k = B.tao_bai("BRF-GIA")
		return len(co), k["anh_goc"], k["du_anh"], k["bo_anh"], doc.bai_dang
	la("20 ảnh vào đủ", chay(20), (20, 20, 0, 0, "BD-GIA"))
	la("21 ảnh: còn một ảnh chưa đưa vào", chay(21), (20, 20, 1, 0, "BD-GIA"))
	la("30 ảnh: còn mười ảnh", chay(30), (20, 20, 10, 0, "BD-GIA"))
	la("ảnh hỏng không chiếm chỗ", chay(22, 2), (20, 20, 0, 2, "BD-GIA"))


@ca("v1314 bài đăng lấy ảnh gốc khi có, không lẫn ảnh gốc của bản cũ; video gốc có hạn xoá riêng")
def _tep_goc():
	from vagabond import video_brief as V
	t = lambda n, v, loai, ten="a.jpg", luc="2026-12-28 10:00:00": {"name": n, "vong": v, "loai": loai, "ten_tep": ten, "file_url": "/private/files/" + n, "luc": luc}
	duyet, cu, goc, psd = t("d", 2, B.T_NOP), t("cu", 1, B.T_GOC), t("g", 2, B.T_GOC), t("p", 2, B.T_GOC, "a.psd")
	ten = lambda ds: [x["name"] for x in B.anh_dang(ds, 2)]
	la("chưa có ảnh gốc thì lấy ảnh duyệt", ten([duyet, cu]), ["d"])
	la("có ảnh gốc thì chỉ lấy ảnh gốc", ten([duyet, cu, goc]), ["g"])
	la("tệp gốc của đúng bản đã duyệt, không gồm bản cũ", [x["name"] for x in B.tep_goc([duyet, cu, goc, psd], 2)], ["g", "p"])
	la("chỉ có tệp PSD thì vẫn lấy ảnh duyệt", ten([duyet, psd]), ["d"])
	day = [t("x%d" % i, 2, B.T_GOC) for i in range(B.TOI_DA_GOC)]
	het = [dict(x, file_url="", ten_tep="g.mp4") for x in day]
	la("đủ 30 thì thêm nữa là quá; 30 video đã tự xoá không chiếm chỗ; link vẫn tính", [B.qua_tep_goc(x, 2) for x in (day, day + [goc], het + [goc], day + [dict(goc, file_url="", link="https://a.example")])], [False, True, False, True])
	d = {"trang_thai": B.TT_XONG, "vong": 2, "duyet_luc": "2026-12-20 10:00:00", "doi_luc": "2026-12-20 10:00:00"}
	vd = [t("v2", 2, B.T_NOP, "a.mp4"), t("vg", 2, B.T_GOC, "g.mp4", "2026-12-28 23:59:00")]
	la("video gốc nộp muộn không mất ngay đêm đó", V.can_xoa(d, vd, [], "2027-01-03"), ["v2"])
	la("đủ 7 ngày từ lúc nộp thì xoá", V.can_xoa(d, vd, [], "2027-01-04"), ["v2", "vg"])
	la("bị trả lại rồi mở tiếp: video gốc cũ vẫn theo hạn của nó", V.can_xoa(dict(d, trang_thai=B.TT_DUYET, vong=3), vd, [], "2027-01-04"), ["vg"])
