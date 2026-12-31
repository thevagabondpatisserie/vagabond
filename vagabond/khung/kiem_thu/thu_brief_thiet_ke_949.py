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
	la("đã duyệt mạng xã hội", q(B.TT_XONG), ["tao_bai", "xem"])
	la("đã duyệt bao bì không tạo bài", q(B.TT_XONG, loai=B.L_BAO_BI), ["xem"])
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
	for v in ("giao", "doi", "tra", "nop", "gd", "xong", "huy", "nhac"):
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
