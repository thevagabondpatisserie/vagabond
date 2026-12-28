"""v1138 (anh Việt 28/12/2026): trợ lý nhớ câu Sales sửa, sổ Chi phí AI không sót im lặng.

Anh Việt: "làm cho máy ghi nhớ luôn những lần mà sales bấm sửa từ tin gợi ý của trợ lý ... để không tốn token
cho những lần gợi ý sau".

Ca kiểm tầng khung:
  - phép thuần (tro_ly_tu_lieu_thuan): độ giống câu, câu gốc của Gợi ý cho Sales;
  - Sales chèn câu Gợi ý rồi gửi: máy chủ ghi câu gốc lấy từ gợi ý đang lưu, không lấy chữ máy khách gửi;
  - chi_phi_ai.ghi hỏng thì để lại một dòng Error Log (giãn 6 giờ);
  - màn Chat tư vấn khách chạy thật trong node: chèn câu Gợi ý rồi Gửi thì báo goi_y=1, các đường khác không.

Dữ liệu giả cùng dạng, không đụng site.
"""

import datetime as dt
import json
import os
import subprocess
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

frappe = gia_lap()

from vagabond import tro_ly_tu_lieu_thuan as T  # noqa: E402

DAY = os.path.dirname(os.path.abspath(__file__))


@ca("v1131 độ giống câu: bỏ dấu, bỏ từ đệm; đếm từ chung")
def _do_giong():
	dung("bỏ từ đệm", "shop" not in T.tu_chinh("Shop ơi bánh này để được bao lâu ạ"))
	g, chung = T.do_giong("Panettone bảo quản bao lâu", "panettone bao quan duoc bao lau vay shop")
	dung("không dấu vẫn giống (%.2f, %d)" % (g, chung), g >= 0.6 and chung >= 4)
	la("rỗng", T.do_giong("", "x y z"), (0.0, 0))


@ca("v1131 câu gốc Gợi ý cho Sales: lấy câu hỏi phần còn thiếu giống chữ đã gửi nhất; Sales gõ câu khác hẳn hay gợi ý hỏng thì không ghi")
def _cau_goi_y_goc():
	g = json.dumps({"viec": [{"ma": "gui_mon", "tim": "Panettone"}, {"ma": "hoi_thieu", "cau": "Dạ quý khách nhận bánh ngày nào ạ?"},
		{"ma": "hoi_thieu", "cau": "Dạ quý khách cho xin địa chỉ giao ạ"}]}, ensure_ascii=False)
	la("chọn câu giống nhất", T.cau_goi_y_goc(g, "Dạ anh nhận bánh ngày nào ạ? Em giữ bánh cho anh"), "Dạ quý khách nhận bánh ngày nào ạ?")
	la("câu khác hẳn", T.cau_goi_y_goc(g, "Ok em"), "")
	la("gợi ý hỏng", T.cau_goi_y_goc("{không phải json", "Dạ"), "")
	la("không có gợi ý", T.cau_goi_y_goc(None, "Dạ"), "")
	la("không có câu hỏi thiếu", T.cau_goi_y_goc(json.dumps({"viec": [{"ma": "gui_mon"}]}), "Dạ"), "")


def _gui(goi_y_luu, chu, goi_y=1, du_thao=None):
	from vagabond.khung.kiem_thu.thu_hop_thu_729 import BAY_GIO, CD_BAT, Kho, Moi, _ht_mo

	kho = Kho(CD_BAT)
	_ht_mo(kho)
	kho.bang["Vagabond Hoi Thoai"]["HT-1"]["goi_y"] = goi_y_luu
	if du_thao:
		kho.bang["Vagabond Tin Nhan"][du_thao] = {"doctype": "Vagabond Tin Nhan", "name": du_thao, "hoi_thoai": "HT-1",
			"chieu": "Ra", "noi_dung": "Dạ nháp trợ lý ạ", "trang_thai": "Chờ duyệt", "nguon": "Trợ lý", "luc": BAY_GIO}
	with Moi(kho) as hk, um.patch.object(hk, "_gui_kenh", lambda h, c, msg=None: "mid"):
		hk.gui("HT-1", chu, "k1", du_thao, goi_y=goi_y)
	ra = [r for r in kho.bang["Vagabond Tin Nhan"].values() if r.get("noi_dung") == chu]
	return ra[0].get("ban_tro_ly") or "" if ra else "khong_gui"


@ca("v1131 Sales chèn câu Gợi ý cho Sales, sửa rồi gửi: ghi câu gốc lấy từ gợi ý đang lưu (máy chủ); gõ tay, câu khác hẳn, nháp trợ lý thì không")
def _gui_goi_y():
	g = json.dumps({"viec": [{"ma": "hoi_thieu", "cau": "Dạ quý khách nhận bánh ngày nào ạ?"}]}, ensure_ascii=False)
	la("chèn rồi sửa: ghi câu gốc", _gui(g, "Dạ anh nhận bánh ngày nào ạ?"), "Dạ quý khách nhận bánh ngày nào ạ?")
	la("không có dấu gợi ý: không ghi", _gui(g, "Dạ anh nhận bánh ngày nào ạ?", goi_y=None), "")
	la("câu khác hẳn: không ghi", _gui(g, "Ok em cảm ơn"), "")
	la("hội thoại không còn gợi ý: không ghi", _gui(None, "Dạ anh nhận bánh ngày nào ạ?"), "")
	la("gửi nháp trợ lý: giữ đường cũ (gửi nguyên văn không ghi)", _gui(g, "Dạ nháp trợ lý ạ", du_thao="D1"), "")


@ca("v1131 sổ Chi phí AI: xếp việc ghi hỏng thì để lại một dòng Error Log (giãn 6 giờ), không im lặng; ca bench thì không ghi")
def _chi_phi_sot():
	from vagabond import chi_phi_ai as C
	from vagabond import loi_gian

	ghi = []
	with um.patch.object(C.frappe, "enqueue", side_effect=RuntimeError("hàng đợi lỗi"), create=True), \
			um.patch.object(C, "cong_nhanh", lambda *a: None), \
			um.patch.object(C.frappe, "get_traceback", lambda: "TRACE", create=True), \
			um.patch.object(loi_gian, "ghi", lambda td, nd, gio=None, fr=None: ghi.append((td, nd, gio))):
		C.ghi("tra_loi_khach", "claude-haiku-5-5", {"input_tokens": 10, "output_tokens": 5})
		la("một dòng, giãn 6 giờ", [(x[0], x[2]) for x in ghi], [(C.TIEU_DE_SOT, 6)])
		dung("dòng nói việc và mô hình", ghi and "tra_loi_khach" in ghi[0][1] and "claude-haiku-5-5" in ghi[0][1])
		ghi.clear()
		with um.patch.dict(C.frappe.flags, {"vagabond_kiem_that": 1}):
			C.ghi("tra_loi_khach", "claude-haiku-5-5", {"input_tokens": 10})
		la("ca bench: không ghi Error Log", ghi, [])
	# Codex #1122 vòng 6: dòng giãn (một dòng mỗi 6 giờ, nên chỉ 4 dòng một ngày) vẫn phải hiện trên màn Hôm nay.
	from vagabond import suc_khoe_thuan as S

	lan = dt.datetime(2099, 3, 1, 8, 0)
	g = S.gom_loi_lap([(C.TIEU_DE_SOT, lan + dt.timedelta(hours=6 * i)) for i in range(4)])
	la("4 dòng trong 24 giờ: thành một nhóm lỗi lặp", sorted(g), ["chi_phi_ai"])
	muc, anh, viec = S.loi_lap("chi_phi_ai", g["chi_phi_ai"]) if g.get("chi_phi_ai") else (None, "", "")
	la("mức Ảnh hưởng bộ phận, nói rõ chuyện", (muc, "sổ Chi phí AI" in anh, "(4 lần)" in anh), (S.VUA, True, True))
	dung("có việc cần làm cho kỹ thuật", "Kỹ thuật" in viec)


@ca("v1131 màn Chat tư vấn khách chạy thật trong node: chèn câu Gợi ý rồi Gửi thì báo goi_y=1 (kể cả ô soạn vẽ lại giữa chừng); gõ tay, Bỏ, nháp trợ lý thì không; ô khoá vẫn báo như cũ")
def _man():
	r = subprocess.run(["node", os.path.join(DAY, "hanh_vi", "goi_y_hoc_1131.js")], capture_output=True, text=True, timeout=60)
	kq = json.loads(r.stdout or "{}")
	la("không lỗi", (kq.get("loi"), r.returncode), (None, 0))
	la("chèn rồi sửa, Gửi", kq.get("sua"), [1, "Dạ anh nhận bánh ngày nào ạ?"])
	la("câu sau gõ tay", kq.get("sau"), "")
	la("gõ tay", kq.get("go_tay"), "")
	la("Bỏ rồi gõ câu khác", kq.get("bo"), [True, ""])
	la("gửi nháp trợ lý", kq.get("du_thao"), ["dt1", ""])
	la("ô khoá: báo, không đánh dấu", kq.get("khoa"), [1, False])
	la("Codex #1122: ô soạn vẽ lại giữa chừng vẫn giữ dấu", kq.get("ve_lai"), [1, "Dạ chị nhận bánh hôm nào ạ?"])

