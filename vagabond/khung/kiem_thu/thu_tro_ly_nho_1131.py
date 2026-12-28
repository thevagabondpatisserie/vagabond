"""v1131 (anh Việt 28/12/2026): trợ lý nhớ câu Sales sửa, dùng lại câu mẫu đã duyệt, sổ Chi phí AI không sót im lặng.

Anh Việt: "làm cho máy ghi nhớ luôn những lần mà sales bấm sửa từ tin gợi ý của trợ lý ... để không tốn token
cho những lần gợi ý sau".

Ca kiểm tầng khung:
  - phép thuần (tro_ly_tu_lieu_thuan): độ giống câu, đổi xưng hô câu mẫu, chọn câu mẫu dùng lại (cùng món,
    chủ đề tĩnh, một câu hỏi, không hoà), câu gốc của Gợi ý cho Sales;
  - soạn câu trên kho giả: Tư liệu mới bật và khách hỏi gần trùng câu mẫu đã duyệt thì KHÔNG gọi AI; tắt, hay
    khách hỏi món khác, thì gọi AI như cũ;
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
CAU_PAN = {"name": "CM-1", "chu_de": "bao_quan", "cau_khach": "Panettone bảo quản được bao lâu vậy shop",
	"cau": "Dạ Panettone để nhiệt độ phòng 3 ngày, ngăn mát 7 ngày ạ. Chị dùng trong tuần là ngon nhất ạ."}
CAU_QUAN = {"name": "CM-2", "chu_de": "thong_tin_quan", "cau_khach": "Tiệm mở cửa mấy giờ tới mấy giờ vậy",
	"cau": "Dạ tiệm mở cửa từ 7 giờ tới 21 giờ mỗi ngày ạ."}


@ca("v1131 độ giống câu: bỏ dấu, bỏ từ đệm; đếm từ chung")
def _do_giong():
	dung("bỏ từ đệm", "shop" not in T.tu_chinh("Shop ơi bánh này để được bao lâu ạ"))
	g, chung = T.do_giong("Panettone bảo quản bao lâu", "panettone bao quan duoc bao lau vay shop")
	dung("không dấu vẫn giống (%.2f, %d)" % (g, chung), g >= 0.6 and chung >= 4)
	la("rỗng", T.do_giong("", "x y z"), (0.0, 0))


@ca("v1131 đổi xưng hô câu mẫu: không có anh, chị thì giữ; một kiểu thì đổi đúng hoa thường; lẫn hai kiểu hay chưa rõ khách thì không dùng")
def _doi_xung():
	la("không xưng", T.doi_xung("Dạ tiệm mở cửa từ 7 giờ ạ.", "quý khách"), "Dạ tiệm mở cửa từ 7 giờ ạ.")
	la("chị sang anh", T.doi_xung("Dạ chị dùng trong tuần ạ. Chị cần thêm gì ạ?", "anh"), "Dạ anh dùng trong tuần ạ. Anh cần thêm gì ạ?")
	la("anh sang chị", T.doi_xung("Dạ anh nhé", "chị"), "Dạ chị nhé")
	la("giữ nguyên khi trùng", T.doi_xung("Dạ chị nhé", "chị"), "Dạ chị nhé")
	la("chưa rõ khách: không dùng (không viết anh/chị)", T.doi_xung("Dạ chị nhé", "quý khách"), None)
	la("lẫn hai kiểu: không dùng", T.doi_xung("Dạ anh chị nhé", "anh"), None)
	dung("không đổi chữ chứa 'anh' (nhanh, bánh)", T.doi_xung("Dạ bánh giao nhanh ạ", "chị") == "Dạ bánh giao nhanh ạ")


@ca("v1131 chọn câu mẫu dùng lại: câu khách trùng dãy từ (chỉ khác dấu, viết tắt, xưng hô, tiếng gọi), chủ đề tĩnh, một câu hỏi; khác món, số, đơn vị, điều kiện, phủ định, thứ tự hay hoà hai câu thì gọi AI")
def _cau_dung_lai():
	ds = [CAU_PAN, CAU_QUAN, {"name": "CM-3", "chu_de": "hoi_gia", "cau_khach": "Panettone bảo quản được bao lâu vậy shop",
		"cau": "Dạ 780.000đ ạ"}]
	x = T.cau_dung_lai("Panettone bảo quản được bao lâu vậy em", 1, ds, "anh")
	la("cùng món: dùng câu mẫu, đổi sang anh", (x or {}).get("cau"), CAU_PAN["cau"].replace("Chị", "Anh"))
	la("chủ đề lấy từ câu mẫu", (x or {}).get("chu_de"), "bao_quan")
	la("món khác (Bûche) không dùng câu Panettone", T.cau_dung_lai("Bûche Noël bảo quản bao lâu vậy em", 1, ds, "anh"), None)
	la("hỏi chung không dùng câu về một món", T.cau_dung_lai("Bánh bảo quản được bao lâu vậy shop", 1, ds, "anh"), None)
	la("khách nhắn hai tin liền: gọi AI", T.cau_dung_lai("Panettone bảo quản được bao lâu vậy em", 2, ds, "anh"), None)
	la("câu dài: gọi AI", T.cau_dung_lai("Panettone bảo quản bao lâu " + "x " * 100, 1, ds, "anh"), None)
	la("chủ đề không tĩnh (hỏi giá) không dùng", T.cau_dung_lai("Panettone bảo quản được bao lâu vậy em", 1, ds[2:], "anh"), None)
	la("không đủ giống", T.cau_dung_lai("Panettone có ship Thủ Đức không", 1, ds, "anh"), None)
	hoa = [CAU_PAN, dict(CAU_PAN, name="CM-9", cau="Dạ Panettone dùng trong 3 ngày ạ.")]
	la("hai câu giống ngang nhau, chữ khác: không chọn", T.cau_dung_lai("Panettone bảo quản được bao lâu vậy em", 1, hoa, "anh"), None)
	la("hai câu trùng chữ thì vẫn dùng", (T.cau_dung_lai("Panettone bảo quản được bao lâu vậy em", 1, [CAU_PAN, dict(CAU_PAN, name="CM-8")],
		"chị") or {}).get("cau"), CAU_PAN["cau"])
	la("không món: câu tiệm mở cửa", (T.cau_dung_lai("Tiệm mở cửa mấy giờ tới mấy giờ vậy ạ", 1, ds, "quý khách") or {}).get("cau"), CAU_QUAN["cau"])
	# Codex #1122: số một chữ số (3 ngày, 7 ngày) phải được giữ và đối chiếu, không dùng câu 3 ngày cho câu hỏi 7 ngày.
	ba = dict(CAU_PAN, cau_khach="Panettone bảo quản 3 ngày được không shop")
	la("khác số ngày: gọi AI", T.cau_dung_lai("Panettone bảo quản 7 ngày được không", 1, [ba], "chị"), None)
	la("thêm số mà câu mẫu không có: gọi AI", T.cau_dung_lai("Panettone bảo quản 2 tuần được không shop", 1,
		[dict(CAU_PAN, cau_khach="Panettone bảo quản được bao lâu tuần được không shop")], "chị"), None)
	la("cùng số: dùng", (T.cau_dung_lai("Panettone bảo quản 3 ngày được không", 1, [ba], "chị") or {}).get("cau"), CAU_PAN["cau"])
	# Codex #1122 vòng 2: cùng số, khác đơn vị (ngày, tuần) hay khác bất kỳ từ chính nào khách gõ thì gọi AI.
	la("3 ngày khác 3 tuần: gọi AI", T.cau_dung_lai("Panettone bảo quản 3 tuần được không", 1, [ba], "chị"), None)
	la("khách thêm từ chính câu mẫu không có (ngăn đông): gọi AI",
		T.cau_dung_lai("Panettone bảo quản ngăn đông được bao lâu vậy shop", 1, [CAU_PAN], "chị"), None)
	la("câu mẫu có điều kiện khách không nói (ngăn đông): gọi AI", T.cau_dung_lai("Panettone bảo quản được bao lâu vậy shop", 1,
		[dict(CAU_PAN, cau_khach="Panettone bảo quản ngăn đông được bao lâu vậy shop")], "chị"), None)
	# Codex #1122 vòng 3: chỉ một từ khác (chưa cắt / cắt, có / không) cũng là điều kiện khác. Luật: tập từ chính phải TRÙNG.
	chua_cat = dict(CAU_PAN, cau_khach="Panettone chưa cắt bảo quản được bao lâu")
	la("câu mẫu chưa cắt, khách hỏi đã cắt: gọi AI", T.cau_dung_lai("Panettone cắt rồi bảo quản được bao lâu", 1, [chua_cat], "chị"), None)
	la("câu mẫu chưa cắt, khách hỏi cắt (dư đúng một từ): gọi AI", T.cau_dung_lai("Panettone cắt bảo quản được bao lâu", 1, [chua_cat], "chị"), None)
	la("khách hỏi đúng chưa cắt: dùng", (T.cau_dung_lai("Panettone chưa cắt bảo quản được bao lâu ạ", 1, [chua_cat], "chị") or {}).get("cau"), CAU_PAN["cau"])
	# Codex #1122 vòng 4 và rà QA: phép so theo TẬP từ làm mất phủ định và thứ tự. Luật: dãy từ (đúng thứ tự, đủ số lần)
	# phải trùng, chỉ bỏ dấu, xưng hô, tiếng gọi.
	tu_lanh = dict(CAU_PAN, cau_khach="Panettone để tủ lạnh được không")
	la("thêm phủ định (không để tủ lạnh): gọi AI", T.cau_dung_lai("Panettone không để tủ lạnh được không", 1, [tu_lanh], "chị"), None)
	dao = dict(CAU_PAN, cau_khach="Panettone để ngoài 1 ngày, để tủ lạnh 3 ngày được không?")
	la("đảo số giữa hai điều kiện: gọi AI", T.cau_dung_lai("Panettone để ngoài 3 ngày, để tủ lạnh 1 ngày được không?", 1, [dao], "chị"), None)
	la("trùng thật, khác dấu, xưng, tiếng gọi: dùng", (T.cau_dung_lai("panettone de tu lanh duoc khong a shop oi", 1, [tu_lanh], "chị") or {}).get("cau"), CAU_PAN["cau"])
	la("viết tắt ko, dc vẫn trùng: dùng", (T.cau_dung_lai("Panettone để tủ lạnh dc ko em", 1, [tu_lanh], "chị") or {}).get("cau"), CAU_PAN["cau"])
	la("câu quá ngắn (dưới 3 từ) không dùng lại dù trùng", T.cau_dung_lai("Bảo quản?", 1, [dict(CAU_PAN, cau_khach="Bảo quản?")], "chị"), None)
	dung("giữ số một chữ số", {"3", "7"} <= T.tu_chinh("3 ngày hay 7 ngày"))
	la("chưa rõ khách mà câu có chị: gọi AI", T.cau_dung_lai("Panettone bảo quản được bao lâu vậy em", 1, ds, "quý khách"), None)


@ca("v1131 câu gốc Gợi ý cho Sales: lấy câu hỏi phần còn thiếu giống chữ đã gửi nhất; Sales gõ câu khác hẳn hay gợi ý hỏng thì không ghi")
def _cau_goi_y_goc():
	g = json.dumps({"viec": [{"ma": "gui_mon", "tim": "Panettone"}, {"ma": "hoi_thieu", "cau": "Dạ quý khách nhận bánh ngày nào ạ?"},
		{"ma": "hoi_thieu", "cau": "Dạ quý khách cho xin địa chỉ giao ạ"}]}, ensure_ascii=False)
	la("chọn câu giống nhất", T.cau_goi_y_goc(g, "Dạ anh nhận bánh ngày nào ạ? Em giữ bánh cho anh"), "Dạ quý khách nhận bánh ngày nào ạ?")
	la("câu khác hẳn", T.cau_goi_y_goc(g, "Ok em"), "")
	la("gợi ý hỏng", T.cau_goi_y_goc("{không phải json", "Dạ"), "")
	la("không có gợi ý", T.cau_goi_y_goc(None, "Dạ"), "")
	la("không có câu hỏi thiếu", T.cau_goi_y_goc(json.dumps({"viec": [{"ma": "gui_mon"}]}), "Dạ"), "")


def _soan(bat, khach, cau_mau):
	"""Soạn câu trên kho giả (khung thu_tro_ly_810._soan). Trả (câu nháp, số lần đọc câu AI trả)."""
	from vagabond import hop_thu_tro_ly as tl
	from vagabond import tro_ly_tu_lieu as TL
	from vagabond.khung.kiem_thu import thu_tro_ly_810 as C

	kho = C._kho()
	kho.cd["tl_tu_lieu_moi"] = bat
	doc = []
	goc = tl.t.doc_tra_loi_tro_ly

	def dem(*a, **k):
		doc.append(1)
		return goc(*a, **k)
	ai = {"tra_loi": "Câu AI soạn ạ.", "chu_de": "bao_quan", "can_nguoi": False}
	with um.patch.object(tl.t, "doc_tra_loi_tro_ly", dem), um.patch.object(TL, "cau_mau_dung_lai", lambda tran=200: cau_mau), \
			um.patch.object(TL, "dung_hai_phan", lambda *a, **k: (("", "TƯ LIỆU GIẢ\n"), [])), \
			um.patch.object(tl, "_mon_tro_ly", lambda: [frappe._dict(ma="P1", ten="Panettone Classic"),
				frappe._dict(ma="B1", ten="Bûche Noël Chocolat")]):
		C._soan(kho, ai, [khach], xung="anh")
	nhap = [r for r in kho.bang["Vagabond Tin Nhan"].values() if r.get("nguon") == "Trợ lý"]
	return nhap, len(doc)


@ca("v1131 soạn câu: Tư liệu mới bật và khách hỏi trùng câu khách của câu mẫu đã duyệt thì dùng thẳng, KHÔNG gọi AI; tắt hay món khác thì gọi AI")
def _soan_dung_lai():
	nhap, doc = _soan(1, "Panettone bảo quản được bao lâu vậy em", [CAU_PAN])
	la("bật: không đọc câu AI", doc, 0)
	la("bật: câu nháp là câu mẫu đổi xưng", [x["noi_dung"] for x in nhap], [CAU_PAN["cau"].replace("Chị", "Anh")])
	la("bật: ghi dựa trên câu mẫu", nhap[0]["dua_tren"] if nhap else None, "Câu mẫu đã duyệt (dùng lại, không gọi AI)")
	la("bật: chủ đề của câu mẫu", nhap[0]["chu_de"] if nhap else None, "bao_quan")
	nhap, doc = _soan(0, "Panettone bảo quản được bao lâu vậy em", [CAU_PAN])
	la("tắt: gọi AI như cũ", (doc, [x["noi_dung"] for x in nhap]), (1, ["Câu AI soạn ạ."]))
	nhap, doc = _soan(1, "Bûche Noël bảo quản bao lâu vậy em", [CAU_PAN])
	la("món khác: gọi AI", (doc, [x["noi_dung"] for x in nhap]), (1, ["Câu AI soạn ạ."]))
	tu_lanh = dict(CAU_PAN, cau_khach="Panettone để tủ lạnh được không")
	nhap, doc = _soan(1, "Panettone không để tủ lạnh được không", [tu_lanh])
	la("Codex #1122 vòng 4: thêm phủ định thì gọi AI", (doc, [x["noi_dung"] for x in nhap]), (1, ["Câu AI soạn ạ."]))
	dao = dict(CAU_PAN, cau_khach="Panettone để ngoài 1 ngày, để tủ lạnh 3 ngày được không?")
	nhap, doc = _soan(1, "Panettone để ngoài 3 ngày, để tủ lạnh 1 ngày được không?", [dao])
	la("rà QA: đảo số giữa hai điều kiện thì gọi AI", (doc, [x["noi_dung"] for x in nhap]), (1, ["Câu AI soạn ạ."]))

	def hong(tran=200):
		raise RuntimeError("bảng câu mẫu lỗi")
	from vagabond import tro_ly_tu_lieu as TL

	with um.patch.object(TL, "cau_mau_dung_lai", hong):
		from vagabond import hop_thu_tro_ly as tl

		la("đọc câu mẫu lỗi: trả None để gọi AI", tl._dung_lai([frappe._dict(chieu="Vào", noi_dung="x")], "anh"), None)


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


_ = dt
