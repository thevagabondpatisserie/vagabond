# -*- coding: utf-8 -*-
"""v889: sổ Thiết bị và bảo trì nâng cấp theo ảnh anh Việt duyệt 17/12/2026 (PR #846).

- Bộ phận dùng máy lấy từ Department của Nhân sự qua MỘT nguồn bo_phan_chung (luật lõi).
- Ảnh tem: AI rẻ đọc tem, chuan_tem lọc câu trả lời không tin được.
- Nhóm máy (lọc), loại mới Kho tự gõ kèm nhóm, các bước vệ sinh theo loại rồi theo nhóm.
- Hỏng nhiều lần (Hay hỏng), giờ máy đứng, còn bảo hành, tủ hỏng còn hàng cần chuyển.
- Bản vá v889 chuyển chữ cũ Cửa hàng/Bếp/Kho sang bo_phan_cu.

Dữ liệu giả.
"""
import ast
import datetime
import io
import json
import os
import subprocess
import sys

from vagabond.khung.kiem_thu.nen import ca, dung, la, gia_lap

gia_lap()

if not hasattr(sys.modules["frappe"].utils, "get_url"):
	sys.modules["frappe"].utils.get_url = lambda *a, **k: "https://vagabond.test"

from vagabond import bao_tri as bt  # noqa: E402
from vagabond import bo_phan_chung as bpc  # noqa: E402

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DT = datetime.datetime

# Tệp cũ đã tự đọc Department trước luật 17/12. Chuyển dần sang bo_phan_chung; tệp MỚI không được
# thêm vào đây mà phải gọi bo_phan_chung.ds_bo_phan / ma_hop_le / nhom_tin.
CHO_CHUYEN = {
	"bien_dong_ns.py", "bo_phan_ns.py", "cham_cong.py", "chuyen_ho_so.py", "cong_viec.py",
	"ho_so_nhan_su.py", "moi_nhan_vien.py", "nguoi_dung.py", "nhan_su.py", "onboard.py", "tuyen_dung.py",
}


@ca("v889 bộ phận một nguồn: mọi tệp mới đọc Department qua bo_phan_chung, không hard-code danh sách bộ phận")
def _mot_nguon():
	thay = set()
	for goc, thu_muc, tep in os.walk(GOC):
		thu_muc[:] = [x for x in thu_muc if x not in ("khung", "patches", "public", "__pycache__", "doctype")]
		for t in tep:
			if not t.endswith(".py"):
				continue
			s = io.open(os.path.join(goc, t), encoding="utf-8").read()
			cay = ast.parse(s)
			for n in ast.walk(cay):
				if isinstance(n, ast.Constant) and isinstance(n.value, str) and n.value in ("Department", "tabDepartment"):
					thay.add(t)
				if isinstance(n, ast.Constant) and isinstance(n.value, str) and "`tabDepartment`" in n.value:
					thay.add(t)
	la("chỉ bo_phan_chung và các tệp cũ đang chờ chuyển đọc Department", sorted(thay - CHO_CHUYEN), ["bo_phan_chung.py"])
	s = io.open(os.path.join(GOC, "bao_tri.py"), encoding="utf-8").read()
	dung("bao_tri không còn danh sách bộ phận cứng BO_PHAN_DUNG", "BO_PHAN_DUNG" not in s)
	dung("bao_tri đọc bộ phận qua bo_phan_chung", "bo_phan_chung.ds_bo_phan(" in s and "bo_phan_chung.ma_hop_le()" in s)
	for tep, chu in (("docs/nghiep-vu/quy-tac-da-chot.md", "bo_phan_chung"), ("docs/van-hanh-agent/quy-uoc-code.md", "bo_phan_chung")):
		dung("luật ghi trong %s" % tep, chu in io.open(os.path.join(os.path.dirname(GOC), tep), encoding="utf-8").read())


@ca("v889 bo_phan_chung thuần: tên ngắn, nhóm Zalo theo ô trên Department rồi theo tên, lạ thì Kho")
def _bo_phan_chung():
	la("Bếp", bpc.nhom_tin_goi_y("Bếp - GIẢ"), "Bếp")
	la("Lab bánh", bpc.nhom_tin_goi_y("Lab bánh - GIẢ"), "Bếp")
	la("Pha chế", bpc.nhom_tin_goi_y("Pha chế - GIẢ"), "Bán hàng")
	la("Thu ngân không dấu", bpc.nhom_tin_goi_y("THU NGAN - GIẢ"), "Bán hàng")
	la("Kho", bpc.nhom_tin_goi_y("Kho - GIẢ"), "Kho")
	la("tên lạ về Kho", bpc.nhom_tin_goi_y("Phòng bịa - GIẢ"), "Kho")
	la("ô đã chọn đứng trên tên", bpc.chon_nhom_tin("Bếp", "Pha chế - GIẢ"), "Bếp")
	la("ô có giá trị lạ thì theo tên", bpc.chon_nhom_tin("Bịa", "Pha chế - GIẢ"), "Bán hàng")
	la("ô trống thì theo tên", bpc.chon_nhom_tin("", "Bếp - GIẢ"), "Bếp")
	la("dòng bộ phận", bpc.dong_bo_phan("Quầy - GIẢ", "Quầy - GIẢ", None, 0)["nhom_tin"], "Bán hàng")
	la("ô Department có insert_after", [x.get("insert_after") for x in bpc.TRUONG_MOI["Department"]], ["department_name"])
	la("lựa chọn ô nhóm đúng 3 nhóm", bpc.TRUONG_MOI["Department"][0]["options"].strip().split("\n"), list(bpc.NHOM_TIN))


@ca("v889 tin máy theo nhóm của bộ phận; máy cũ chưa chọn lại đi theo chữ cũ; bản vá chọn đúng một Department trùng tên")
def _tin_va_ban_va():
	la("bộ phận Nhân sự nhóm Bếp", bt.nhom_tin_may("Bếp", "Cửa hàng"), "Bếp")
	la("chưa chọn: Cửa hàng cũ là Bán hàng", bt.nhom_tin_may(None, "Cửa hàng"), "Bán hàng")
	la("không có gì: Kho", bt.nhom_tin_may(None, ""), "Kho")
	la("mã tin", [bt.ma_tin_nhom(x) for x in ("Bếp", "Bán hàng", "Kho")], ["bep_bao_tri", "bh_bao_tri", "kho_bao_tri"])
	ds = [{"ma": "Kho - GIẢ", "ten": "Kho"}, {"ma": "Bếp - GIẢ", "ten": "Bếp"}, {"ma": "Bếp - GIẢ 2", "ten": "BẾP"}]
	la("Kho trùng đúng một", bt.bo_phan_nang("Kho", ds), "Kho - GIẢ")
	la("Bếp trùng hai: để trống", bt.bo_phan_nang("Bếp", ds), None)
	la("Cửa hàng không có: để trống", bt.bo_phan_nang("Cửa hàng", ds), None)
	la("chữ không phải giá trị cũ: không đụng", bt.bo_phan_nang("Kho - GIẢ", ds), None)
	pt = io.open(os.path.join(GOC, "patches.txt"), encoding="utf-8").read().split("\n")
	dung("patches.txt có dòng bản vá v889", "vagabond.patches.v889_bao_tri_bo_phan" in pt)
	dung("bản vá đứng sau dong_bo_cau_truc #v889 (ô bo_phan_cu đã có)",
		pt.index("vagabond.patches.v889_bao_tri_bo_phan") > pt.index("vagabond.patches.dong_bo_cau_truc #v889"))


@ca("v889 phiếu khai máy: bộ phận phải trong danh sách Nhân sự, loại mới phải có nhóm, ảnh tem trong app, bảo hành là ngày")
def _chuan_may():
	diem = {"Q1": "Điểm giả"}
	bp = {"Quầy - GIẢ": {"ma": "Quầy - GIẢ"}}
	goc = {"ten_may": "Máy giả 1", "loai": "Tủ đông", "diem": "Q1", "bo_phan_dung": "Quầy - GIẢ"}
	s, loi = bt.chuan_may(goc, diem, bp)
	la("đủ", (loi, s["nhom"], s["chu_ky_ngay"]), ([], "Tủ lạnh, tủ đông", 30))
	_, loi = bt.chuan_may(goc, diem, {})
	dung("không truyền danh sách bộ phận thì không lưu được (không tự đọc Frappe)", any("bộ phận" in x for x in loi))
	_, loi = bt.chuan_may(dict(goc, bo_phan_dung="Bếp"), diem, bp)
	dung("mã bộ phận ngoài danh sách là lỗi", any("bộ phận" in x for x in loi))
	_, loi = bt.chuan_may(dict(goc, loai="Máy đánh trứng giả"), diem, bp)
	dung("loại mới không có nhóm là lỗi", any("nhóm" in x for x in loi))
	s, loi = bt.chuan_may(dict(goc, loai="Máy đánh trứng giả", nhom="Máy bếp"), diem, bp)
	la("loại mới có nhóm: chu kỳ theo nhóm", (loi, s["loai"], s["nhom"], s["chu_ky_ngay"]), ([], "Máy đánh trứng giả", "Máy bếp", bt.CHU_KY_NHOM["Máy bếp"]))
	s, loi = bt.chuan_may(dict(goc, loai="Tủ đông", nhom="Máy bếp"), diem, bp)
	la("loại có sẵn: nhóm theo loại, không theo nhóm gửi lên", s["nhom"], "Tủ lạnh, tủ đông")
	_, loi = bt.chuan_may(dict(goc, loai="x" * (bt.TOI_DA_LOAI + 1), nhom="Khác"), diem, bp)
	dung("tên loại quá dài là lỗi", any("tối đa" in x for x in loi))
	_, loi = bt.chuan_may(dict(goc, anh_tem="https://ngoai.invalid/t.jpg"), diem, bp)
	dung("ảnh tem đường ngoài là lỗi", any("tem" in x for x in loi))
	_, loi = bt.chuan_may(dict(goc, bao_hanh_toi="mai"), diem, bp)
	dung("ngày bảo hành hỏng là lỗi", any("bảo hành" in x for x in loi))
	s, loi = bt.chuan_may(dict(goc, hang="  Hãng   giả ", so_seri="SR-1", bao_hanh_toi="2027-06-30"), diem, bp)
	la("ô tem gọn", (loi, s["hang"], s["so_seri"], s["bao_hanh_toi"]), ([], "Hãng giả", "SR-1", "2027-06-30"))
	la("mọi loại có sẵn thuộc đúng một nhóm", sorted(set(bt.LOAI_MAY)), sorted(bt.LOAI_MAY))
	j = json.load(io.open(os.path.join(GOC, "vagabond", "doctype", "vagabond_thiet_bi", "vagabond_thiet_bi.json"), encoding="utf-8"))
	ten = [x["fieldname"] for x in j["fields"]]
	for o in ("nhom", "bo_phan_cu", "anh_tem", "hang", "model", "cong_suat", "so_seri", "bao_hanh_toi"):
		dung("doctype có ô %s" % o, o in ten and o in j["field_order"])
	j2 = json.load(io.open(os.path.join(GOC, "vagabond", "doctype", "vagabond_bao_tri", "vagabond_bao_tri.json"), encoding="utf-8"))
	dung("nhật ký có ô can_chuyen_hang", "can_chuyen_hang" in [x["fieldname"] for x in j2["fields"]])


@ca("v889 đọc tem: chỉ nhận chuỗi ngắn, ngày bảo hành hợp lệ, bỏ chữ lạ; câu trả lời hỏng thì không điền gì")
def _chuan_tem():
	t = bt.chuan_tem('```json\n{"ten_may": "Tủ đông giả", "hang": "Hãng <b>giả</b>", "model": "MG-1", "cong_suat": 350, '
		'"so_seri": "null", "bao_hanh_toi": "2027-06-30"}\n```', "2026-12-17")
	la("đọc đủ", t, {"ten_may": "Tủ đông giả", "hang": "Hãng bgiả/b", "model": "MG-1", "cong_suat": "350", "bao_hanh_toi": "2027-06-30"})
	la("hỏng thì rỗng", bt.chuan_tem("không có tem", "2026-12-17"), {})
	la("ngày bảo hành quá 15 năm bị bỏ", bt.chuan_tem('{"bao_hanh_toi": "2099-01-01"}', "2026-12-17"), {})
	la("ngày dạng khác bị bỏ", bt.chuan_tem('{"bao_hanh_toi": "30/06/2027"}', "2026-12-17").get("bao_hanh_toi"), None)
	la("ô kiểu lạ bị bỏ", bt.chuan_tem('{"hang": ["A"], "model": true, "so_seri": {"x": 1}}', "2026-12-17"), {})
	la("chuỗi quá dài bị cắt", len(bt.chuan_tem('{"hang": "%s"}' % ("A" * 500), "2026-12-17")["hang"]), bt.TOI_DA_TEM)
	from vagabond import chi_phi_ai_thuan, doc_so_cong_thuc, mo_hinh_ai
	la("một nguồn tên mô hình đọc ảnh", doc_so_cong_thuc.MO_HINH_DOC, mo_hinh_ai.MO_HINH_DOC_ANH)
	dung("việc AI đọc tem có tên trên màn chi phí AI", bt.VIEC_AI_TEM in chi_phi_ai_thuan.TEN_VIEC)
	s = io.open(os.path.join(GOC, "bao_tri.py"), encoding="utf-8").read()
	dung("đọc tem gọi mô hình chung, không gõ tên mô hình", "mo_hinh_ai.MO_HINH_DOC_ANH" in s and '"claude-' not in s)


@ca("v889 giờ máy đứng, Hay hỏng: báo lại khi đang hỏng không tính thêm lần, chưa sửa tính tới bây giờ, ngoài 90 ngày không tính")
def _thoi_gian_dung():
	bay = DT(2026, 12, 17, 12, 0)
	H, S = bt.GHI_HONG, bt.GHI_SUA
	sk = [(H, DT(2026, 12, 1, 8, 0)), (H, DT(2026, 12, 1, 9, 0)), (S, DT(2026, 12, 1, 18, 0)),
		(S, DT(2026, 12, 5, 8, 0)), (H, DT(2026, 12, 17, 10, 0))]
	la("2 lần, 10 + 2 giờ", bt.thoi_gian_dung(sk, bay), {"lan": 2, "gio": 12, "gio_gan": 2, "hay_hong": 0})
	sk3 = sk + [(H, DT(2026, 11, 1, 8, 0)), (S, DT(2026, 11, 1, 20, 0))]
	la("3 lần trong 90 ngày là Hay hỏng", bt.thoi_gian_dung(sk3, bay)["hay_hong"], 1)
	cu = [(H, DT(2026, 9, 1, 8, 0)), (S, DT(2026, 9, 2, 8, 0))]
	la("ngoài 90 ngày không tính", bt.thoi_gian_dung(cu, bay)["lan"], 0)
	la("rỗng", bt.thoi_gian_dung([], bay), {"lan": 0, "gio": 0, "gio_gan": 0, "hay_hong": 0})
	la("bảo hành tới hết ngày cuối", [bt.con_bao_hanh("2026-12-17", "2026-12-17"), bt.con_bao_hanh("2026-12-16", "2026-12-17"),
		bt.con_bao_hanh("", "2026-12-17")], [True, False, False])


@ca("v889 báo hỏng tủ còn hàng: ghi cần chuyển hàng; máy không phải tủ hay chọn không còn hàng thì không")
def _con_hang():
	s, loi = bt.chuan_ghi("Báo hỏng", {"loi": ["Không lạnh"], "con_hang": bt.CON_HANG}, "2026-12-17")
	la("còn hàng", (loi, s["can_chuyen_hang"]), ([], 1))
	s, _ = bt.chuan_ghi("Báo hỏng", {"loi": ["Không lạnh"], "con_hang": bt.KHONG_CON_HANG}, "2026-12-17")
	la("không còn", s["can_chuyen_hang"], 0)
	s, _ = bt.chuan_ghi("Báo hỏng", {"loi": ["Không lạnh"], "con_hang": "bịa"}, "2026-12-17")
	la("chữ lạ là không", s["can_chuyen_hang"], 0)
	la("bước vệ sinh: loại riêng, rồi nhóm, rồi rỗng", [bool(bt.buoc_ve_sinh("Tủ đông", "Tủ lạnh, tủ đông")),
		bt.buoc_ve_sinh("Máy giả", "Máy bếp") == list(bt.BUOC_NHOM["Máy bếp"]), bt.buoc_ve_sinh("Máy giả", "Bịa")], [True, True, []])
	dung("mọi nhóm có bước vệ sinh", all(bt.BUOC_NHOM.get(n) for n in bt.NHOM_TEN))


@ca("v889 màn app: Báo máy hỏng trong Kiểm kê, chụp tem điền sẵn ô trống, loại mới, bộ phận theo Nhân sự, lọc nhóm, bảo hành, còn hàng")
def _hanh_vi():
	goi = os.path.normpath(os.path.join(os.path.dirname(__file__), "hanh_vi", "bao_tri_tem_889.js"))
	r = subprocess.run(["node", goi], capture_output=True)
	la("node chạy được: " + r.stderr.decode("utf-8")[:300], r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8") or "{}")
	la("không nổ ngầm", k.get("no_nen"), [])
	la("ô Báo máy hỏng nằm trong Kiểm kê, cạnh sổ thiết bị", k.get("kiem_ke"), True)
	la("bấm ô Báo máy hỏng mở danh sách máy", k.get("o_bmh"), 1)
	la("điền từ tem chỉ ô trống", k.get("dien_tem"), {"n": 3, "hang": "Gõ tay", "model": "M1", "ai": ["bao_hanh_toi", "model", "ten_may"]})
	la("chụp tem: gửi đúng ảnh, điền sẵn, có chữ từ tem", k.get("doc_tem"),
		{"goi": "/files/tem-gia.jpg", "hang": "Hãng tem", "model": "MG-1", "bh": "2027-06-30", "tu_tem": True, "anh_tem": "/files/tem-gia.jpg"})
	la("chọn loại theo nhóm, cuối có Loại khác", k.get("sheet_loai"), {"t": "Chọn loại máy", "dau": "Tủ đông|Tủ lạnh, tủ đông", "cuoi": "|"})
	la("loại khác hỏi nhóm", k.get("sheet_nhom"), {"t": "Loại mới thuộc nhóm nào?", "so": 5})
	la("loại khác có ô gõ tên", k.get("loai_moi_o"), True)
	la("bộ phận đúng danh sách Nhân sự kèm nhóm Zalo", k.get("sheet_bp"),
		["Bếp - GIẢ|Bếp|Nhóm Zalo nhận tin: Bếp", "Quầy - GIẢ|Quầy|Nhóm Zalo nhận tin: Bán hàng"])
	la("lưu gửi loại mới kèm nhóm, mã bộ phận, ô tem", k.get("luu"),
		{"loai": "Máy đánh trứng giả", "nhom": "Máy bếp", "bp": "Quầy - GIẢ", "hang": "Hãng tem", "anh_tem": "/files/tem-gia.jpg", "bh": "2027-06-30"})
	la("máy cũ hiện bộ phận khai trước đây", k.get("bp_cu"), True)
	la("chưa có bộ phận: báo khai ở Cài đặt chấm công, không mở hộp rỗng", k.get("bp_rong"), {"mo": 0, "toast": True})
	la("lọc nhóm máy và tìm theo hãng", k.get("loc_nhom"), [True, False, True])
	la("bước vệ sinh: máy chủ, loại, nhóm", k.get("buoc"), ["Từ máy chủ", "Bước tủ giả 1", "Bước lò giả 1", "Bước máy bếp giả"])
	la("bảo hành tới hết ngày cuối", k.get("bh"), [True, False, None])
	la("Báo máy hỏng: danh sách theo điểm rồi tên", k.get("bmh_ds"),
		{"t": "Máy nào bị hỏng?", "thu_tu": ["TB-00001", "TB-00003", "TB-00004", "TB-00002", "TB-00005"]})
	la("chọn máy mở Báo hỏng, tủ hỏi còn hàng, còn bảo hành có thẻ đỏ kèm số seri", k.get("bmh_mo"),
		{"loai": "Báo hỏng", "may": "TB-00004", "con_hang": True, "bao_hanh": True})
	la("còn hàng: nói rõ tin Zalo, không hứa Việc cần làm", k.get("bmh_zalo"), True)
	la("Codex #846: loại tủ mới thêm sau lần tải cài đặt vẫn hỏi còn hàng (nhóm lưu trên máy là nguồn)", k.get("tu_moi_hoi_hang"), True)
	la("Codex #846: khai bộ phận ở Nhân sự rồi bấm lại ô Bộ phận là thấy ngay, không tải lại app", k.get("bp_moi_khai"), ["Kho mới khai"])
	la("Codex #846: lưu loại máy mới thì bỏ cài đặt giữ trong ngày", k.get("cai_bo_sau_loai_moi"), True)
