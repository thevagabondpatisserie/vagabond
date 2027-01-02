# -*- coding: utf-8 -*-
"""v1418: thông tin lương, thưởng, hoa hồng chỉ kế toán trưởng và giám đốc xem (anh Việt 02/01/2027).

Phần thuần, phép giấu và lời hứa "mọi hàm đọc phiếu chi đều lọc". Hành vi màn ở hanh_vi/luong_kin_1418.js, quyền
trên ERPNext thật ở kiem_that/thu_luong_kin_1418.py. Dữ liệu giả.
"""
import ast
import subprocess
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from vagabond import de_nghi_chi as dc
from vagabond import kpi
from vagabond import luong_kin as lk
from vagabond import ttnb_thuong as tt
from vagabond.khung.kiem_thu.nen import ca, dung, la

GOC = Path(__file__).resolve().parents[2]
KTT, GD = {"AP Kiểm soát (FIN)", "Accounts Manager"}, {"AP Giám đốc"}
# Vai thật trên site của người không được xem: kế toán giá thành, mua hàng, quản lý cửa hàng, nhân viên.
BI_CHAN = ({"Accounts Manager", "Accounts User", "Kế toán"}, {"AP Officer", "Purchase Manager"}, {"Sales Manager"}, {"Employee"}, set())


def _fr(user, vai):
	"""frappe giả: đúng ba thứ luong_kin dùng ngoài CSDL."""
	return SimpleNamespace(session=SimpleNamespace(user=user), get_roles=lambda u=None: list(vai),
		db=SimpleNamespace(escape=lambda x: "'%s'" % x), PermissionError=PermissionError, throw=_nem)


def _nem(cau, loai=Exception):
	raise loai(cau)


@ca("v1418 phiếu kín: loại thưởng, khoản phân loại lương thưởng, tên nói rõ lương; tên người, số lượng, quà thì không")
def _kin():
	la("loại", lk.NV_THUONG, dc.NV_THUONG)
	la("phân loại có thật trong danh mục phiếu chi", [x for x in lk.PL_LUONG if x not in dc.PHAN_LOAI + dc.PL_TAM_UNG], [])
	dung("thưởng", lk.la_kin(dc.NV_THUONG, [""], []))
	for p in lk.PL_LUONG:
		dung(p, lk.la_kin("Chi phí", ["Chi mẫu"], ["Vận chuyển", p]))
	for t in ("Trả lương nhân viên thời vụ", "Lương tháng 12", "Chi phí lương ca đêm", "Thưởng nóng cho các bạn", "Tiền thưởng lễ", "ứng lương",
		"Trả Lương tháng 12", "Chi phí Lương ca đêm", "Tiền Lương", "Trả Lương", "Bù Lương tháng 12", "TRẢ LƯƠNG NHÂN VIÊN", "Chi Lương kỳ 1", "Lương T12", "Trả Lương cho nhân viên"):
		dung(t, lk.la_kin("Chi phí", [t], ["Khác"]))
		dung("khoản thứ hai: " + t, lk.phieu_la_kin({"loai_nghiep_vu": "Chi phí", "ten_khoan_chi": "Mua đá", "cac_khoan": [{"noi_dung": "Mua đá"}, {"noi_dung": t}]}))
	for t in ("Hoàn tiền anh Lương mua đá", "Bù số lượng bột", "Mua quà thưởng khách", "Chất lượng nước", "Trả Lương tiền xe", "Trả anh Lương", "", None):
		dung("không kín: %s" % t, not lk.la_kin("Chi phí", [t], ["Vận chuyển", None]))


@ca("v1418 ai mở được: thưởng chỉ kế toán trưởng, giám đốc; phiếu chi lương thêm chính người lập; phiếu thường như cũ")
def _mo():
	for v in (KTT, GD, {"Giám đốc"}, {"System Manager"}):
		la("được xem %s" % sorted(v), [lk.duoc_mo(v, x, True, False) for x in (dc.NV_THUONG, "Chi phí")], [True, True])
	for v in BI_CHAN:
		la("chặn %s" % sorted(v), [lk.duoc_mo(v, dc.NV_THUONG, True, False), lk.duoc_mo(v, dc.NV_THUONG, True, True),
			lk.duoc_mo(v, "Chi phí", True, False), lk.duoc_mo(v, "Chi phí", True, True), lk.duoc_mo(v, "Chi phí", False, False)],
			[False, False, False, True, True])
		la("không lập được phiếu thưởng", bool(v & tt.vai_lap()), False)


@ca("v1418 duyệt phiếu kín: Mua hàng, kế toán giá thành không giữ bước nào; giám đốc và kế toán trưởng giữ thay, không bước nào bị bỏ trống")
def _buoc():
	d = lambda t, v, kin: bool(dc.duoc_duyet_khong(t, v, False, kin)[0])  # noqa: E731
	mua, kt = {"AP Officer", "Purchase Manager"}, {"Accounts Manager"}
	la("phiếu thường như cũ", [d(dc.TT_CHO_DUYET, mua, False), d(dc.TT_CHO_KE_TOAN, kt, False) == d(dc.TT_CHO_KE_TOAN, kt, 0)], [True, True])
	for t in (dc.TT_CHO_DUYET, dc.TT_CHO_GIAM_DOC, dc.TT_CHO_KE_TOAN):
		la("bước %s, người không được xem" % t, [d(t, v, True) for v in BI_CHAN], [False] * len(BI_CHAN))
		dung("bước %s có người giữ" % t, d(t, KTT, True) or d(t, GD, True))
	la("mỗi bước đúng người", [(d(t, GD, True), d(t, KTT, True)) for t in (dc.TT_CHO_DUYET, dc.TT_CHO_GIAM_DOC, dc.TT_CHO_KE_TOAN)],
		[(True, False), (True, False), (False, True)])


@ca("v1418 giấu khỏi danh sách: màn Thanh toán nội bộ không hiện phiếu thưởng với bất kỳ ai; người lập vẫn thấy phiếu chi lương của mình")
def _an():
	ds = [SimpleNamespace(name="T", loai=dc.NV_THUONG, nguoi_tao="a"), SimpleNamespace(name="L", loai="Chi phí", nguoi_tao="a"),
		SimpleNamespace(name="M", loai="Chi phí", nguoi_tao="b")]
	def an(user, vai, **k):
		with patch.object(lk, "frappe", _fr(user, vai)), patch.object(lk, "phieu_kin", lambda: ds):
			return lk.ma_an(**k)
	la("giám đốc ở màn Thanh toán nội bộ", an("gd", GD, man_chi=True), ["T"])
	la("giám đốc nơi khác", an("gd", GD), [])
	la("người lập", an("a", {"AP Officer"}), ["T", "M"])
	la("việc chờ duyệt: cả phiếu mình lập", an("a", {"AP Officer"}, ca_cua_minh=True), ["T", "L", "M"])
	la("người khác", an("c", {"Accounts Manager"}, man_chi=True), ["T", "L", "M"])
	with patch.object(lk, "frappe", _fr("c", {"Accounts Manager"})), patch.object(lk, "phieu_kin", lambda: ds):
		la("điều kiện cho Desk, API", lk.dieu_kien_phieu("c"), "`tabVagabond De Nghi Chi`.name not in ('T', 'L', 'M')")
		la("dòng con", lk.dieu_kien_dong("c"), "`tabVagabond De Nghi Chi Dong`.parent not in ('T', 'L', 'M')")
		la("KPI chỉ của mình", lk.dieu_kien_kpi("c"), "`tabVagabond KPI Phieu`.nguoi = 'c'")
		la("mở phiếu", [lk.co_quyen_phieu({"loai_nghiep_vu": dc.NV_THUONG, "nguoi_tao": "c"}, user="c"),
			lk.co_quyen_phieu({"loai_nghiep_vu": "Chi phí", "nguoi_tao": "a", "cac_khoan": [{"phan_loai": "Tiền lương"}]}, user="c"),
			lk.co_quyen_phieu({"loai_nghiep_vu": "Chi phí", "nguoi_tao": "a"}, user="c")], [False, False, True])
		la("KPI", [lk.co_quyen_kpi({"nguoi": "c"}, user="c"), lk.co_quyen_kpi({"nguoi": "a"}, user="c")], [True, False])
	with patch.object(lk, "frappe", _fr("gd", GD)), patch.object(lk, "phieu_kin", lambda: ds):
		la("giám đốc không bị lọc", [lk.dieu_kien_phieu("gd"), lk.dieu_kien_dong("gd"), lk.dieu_kien_kpi("gd"), lk.dieu_kien_kpi_dong("gd")], [""] * 4)


@ca("v1418 phiếu KPI: quản lý trực tiếp chỉ chấm phiếu tiêu chí của người mình, không thấy tiền; kế toán giá thành không mở")
def _kpi():
	la("một nguồn vai", kpi.VAI_KE_TOAN | {"System Manager"}, set(lk.VAI_KE_TOAN_TRUONG))
	def muc(user, vai, nguoi, bo):
		with patch.object(kpi, "frappe", _fr(user, vai)), patch.object(kpi, "_vai", lambda: set(vai)), \
				patch.object(kpi, "_quan_ly_cua", lambda n: "ql"):
			return kpi.muc_xem(nguoi, bo)
	la("chính chủ", muc("a", set(), "a", "hh_sales"), 2)
	la("kế toán trưởng, giám đốc", [muc("x", v, "a", "hh_sales") for v in (KTT, GD)], [2, 2])
	la("quản lý trực tiếp", [muc("ql", {"Sales Manager"}, "a", b) for b in ("sales", "tu_khai", "hh_sales", "gioi_thieu")], [1, 0, 0, 0])
	la("quản lý khác, kế toán giá thành, mua hàng", [muc("k", v, "a", "sales") for v in BI_CHAN], [0] * len(BI_CHAN))


@ca("v1418 tin nhắn, chuông của phiếu kín không mang nội dung")
def _tin():
	la("tên phiếu", [dc._ten_tin(x) for x in ({"loai_nghiep_vu": dc.NV_THUONG}, {"ten_khoan_chi": "Trả lương tháng 12"}, {"ten_khoan_chi": "Mua đá"})],
		["Phiếu thưởng", "Phiếu chi lương", "Đề nghị chi"])


@ca("v1418 việc được giao và tin chuông cũ còn chép số tiền: người bị chặn không đọc lại được, kể cả qua Desk; phiếu khác vẫn đủ")
def _tin_cu():
	from vagabond import chuong, giao_viec
	ds = [SimpleNamespace(name="L", loai="Chi phí", nguoi_tao="a")]
	viec = [{"reference_type": lk.DT, "reference_name": "L", "description": "L · 120.000 đ"}] * 60 + [
		{"reference_type": lk.DT, "reference_name": "M", "description": "M"}, {"reference_type": "Task", "reference_name": "L", "description": "khác"}]
	for user, vai, con in (("c", {"Accounts Manager"}, 2), ("a", {"AP Officer"}, 62), ("gd", GD, 62)):
		loc = []
		def doc(dt, **k):
			loc.append(k.get("filters"))
			return viec if dt == "ToDo" else []
		fr = _fr(user, vai)
		fr.get_all = doc
		with patch.object(lk, "frappe", fr), patch.object(lk, "phieu_kin", lambda: ds), patch.object(giao_viec, "frappe", fr), \
				patch.object(chuong, "frappe", fr), patch.dict("sys.modules", {"vagabond.ban_hang": SimpleNamespace(_kiem_quyen=lambda: None)}), \
				patch.object(chuong, "now_datetime", lambda: "2026-08-15 10:00:00"), patch.object(chuong, "add_days", lambda a, b: a):
			la("%s, việc được giao" % user, len(giao_viec.cua_toi(99)["dong"]), con)
			la("%s, cắt số dòng sau khi lọc" % user, len(giao_viec.cua_toi(50)["dong"]), min(con, 50))
			loc.clear()
			chuong._doc_tin(["kt_de_nghi_chi"])
			la("%s, chuông" % user, [["nguon", "not in", ["L"]] in x for x in loc], [con == 2] * 2)
			la("%s, Desk" % user, [bool(lk.dieu_kien_viec(user)), bool(lk.dieu_kien_tin(user)),
				lk.co_quyen_viec(viec[0], user=user), lk.co_quyen_viec(viec[-1], user=user), lk.co_quyen_tin({"nguon": "L"}, user=user),
				lk.co_quyen_tin({"nguon": ""}, user=user)], [con == 2, con == 2, con != 2, True, con != 2, True])


@ca("v1418 cửa đối soát sao kê dùng chung: biết mã phiếu lương cũng không đọc được tiền, không khớp, không bỏ bộ; kết quả cả mẻ không kể phiếu kín")
def _doi_soat():
	from vagabond import bo_sao_ke_luong as bsk, doi_soat_sepay as dss
	phieu = {"L": {"loai_nghiep_vu": "Chi phí", "ten_khoan_chi": "Trả lương tháng 12", "nguoi_tao": "a", "tong_tien": 1234567},
		"M": {"loai_nghiep_vu": "Chi phí", "ten_khoan_chi": "Mua đá", "nguoi_tao": "a", "tong_tien": 20000}}
	class DaQua(Exception):
		pass
	def qua(*a, **k):
		raise DaQua
	cua = {"ung_vien": lambda m: dss.ung_vien("ttnb", m), "khop_tay": lambda m: dss.khop_tay("ttnb", m, "GD"),
		"tu_dong": lambda m: dss.tu_dong("ttnb", m), "bo": lambda m: bsk.bo("ttnb", m), "khop": lambda m: bsk.khop("ttnb", m, [])}
	for user, vai, chan in (("c", {"Sales Manager"}, True), ("a", {"AP Officer"}, False), ("gd", GD, False)):
		fr = _fr(user, vai)
		fr.db.exists, fr.get_doc = (lambda dt, m: m in phieu), (lambda dt, m, **k: phieu[m])
		with patch.object(lk, "frappe", fr), patch.object(dc, "frappe", fr), patch.object(dss, "_cong_chung", lambda: None), \
				patch.object(dss, "nap_so", lambda: None), patch.object(dss, "frappe", SimpleNamespace(get_doc=qua, get_all=qua, throw=_nem)), \
				patch.object(bsk, "frappe", SimpleNamespace(get_doc=qua, throw=_nem)), patch.object(bsk, "_khop", qua):
			for ten, goi in cua.items():
				for m in ("L", "M"):
					try:
						goi(m)
						kq = "xong"
					except PermissionError:
						kq = "chặn"
					except DaQua:
						kq = "qua cửa"
					la("%s %s %s" % (user, ten, m), kq, "chặn" if chan and m == "L" else "qua cửa")
		with patch.object(lk, "frappe", fr), patch.object(lk, "phieu_kin", lambda: [SimpleNamespace(name="L", loai="Chi phí", nguoi_tao="a")]):
			la("%s, kết quả mẻ" % user, lk.bo_ket_qua_khop([{"phieu": "L"}, {"phieu": "M"}], []), ([{"phieu": "M"}] if chan else [{"phieu": "L"}, {"phieu": "M"}], []))


# Hàm đọc nhiều phiếu chi hoặc phiếu KPI mà KHÔNG cần lọc, kèm lý do. Thêm hàm đọc mới thì lọc bằng luong_kin,
# hoặc ghi lý do vào đây.
KHONG_CAN_LOC = {
	"cong_ncc.py:*": "bảng đối chiếu công nợ nhà cung cấp, không phải phiếu chi",
	"kpi.py:_don_da_gan": "chỉ chặn một đơn gán cho hai người",
	"luong_kin.py:phieu_kin": "chính nguồn lọc",
	"ttnb_thuong.py:dong_man": "trả rỗng khi không phải vai_lap()",
	"ttnb_thuong.py:cua_thang": "nguồn của tệp tính lương, không trả ra màn",
	"ttnb_thuong.py:_da_thuong": "chỉ người lập phiếu thưởng gọi",
	"de_nghi_chi.py:_tong_hoan_ung": "một tổng của phiếu tạm ứng đã mở được",
	"de_nghi_chi.py:chuyen_phieu_mot_dong": "bản vá cũ, không trả ra màn",
	"de_nghi_chi.py:_gd_da_chiem_ttnb": "chỉ mã giao dịch đã bị chiếm",
	"de_nghi_chi.py:_phieu_cho_chi": "máy khớp sao kê, màn chỉ nhận mã phiếu",
	"kpi.py:_rut_khoi_luong": "kiểm phiếu kỳ sau trước khi rút, chỉ trả câu báo",
	"ttnb_may_soat.py:soat": "nhận mã đã lọc từ cho_man, chi_tiet",
	"ttnb_may_soat.py:doc_phieu": "việc nền, không trả ra màn",
	"bao_tri.py:ds_de_nghi_chi": "chỉ phiếu chính mình lập, không phải phiếu thưởng",
	"giay_nop.py:_phieu_con": "màn của giám đốc",
	"hoan_ung_noi_bo.py:*": "ghi sổ hồ sơ chi, không trả danh sách",
	"doi_chieu_app.py:*": "chỉ trạng thái phiếu đã nối",
	"ho_so_tt.py:_ma_doc_cong_ty": "chỉ so công ty",
	"hoa_hong_lap.py:*": "máy lập phiếu, không trả ra màn",
}


@ca("v1418 mọi hàm đọc danh sách phiếu chi, phiếu KPI đều lọc qua luong_kin hoặc có lý do ghi sẵn")
def _quet():
	dau = ("Vagabond De Nghi Chi", "Vagabond KPI Phieu", "Vagabond KPI Dong")
	lo, gap = [], 0
	for f in sorted(GOC.glob("*.py")):
		src = f.read_text(encoding="utf-8")
		if not any(x in src for x in dau + ("dc.DT", "dn.DT", "kpi.DT")):
			continue
		for n in ast.parse(src).body:
			if not isinstance(n, ast.FunctionDef):
				continue
			than = ast.get_source_segment(src, n)
			rieng = f.name in ("de_nghi_chi.py", "kpi.py")
			doc = any(k in than for k in ('get_all("%s' % dau[0], 'get_all("%s' % dau[1], "get_all(dc.DT,", "get_all(dn.DT,", "get_all(\n\t\tdn.DT",
				"get_all(kpi.DT,", "from `tab%s` " % dau[0], "from `tab%s` " % dau[1])) or (rieng and ("get_all(DT," in than or "get_all(\n\t\tDT," in than))
			if not doc:
				continue
			gap += 1
			if not any(k in than for k in ("luong_kin.", "muc_xem(")) and not {"%s:%s" % (f.name, n.name), f.name + ":*"} & set(KHONG_CAN_LOC):
				lo.append("%s:%s" % (f.name, n.name))
	dung("phép quét còn thấy hàm đọc (%d)" % gap, gap >= 12)
	la("hàm đọc chưa lọc", lo, [])


@ca("v1418 móc quyền đã nối cho phiếu, việc được giao, sổ tin; loại Thưởng không còn ở danh mục Đề nghị chi")
def _moc():
	from vagabond import hooks
	la("danh sách", [hooks.permission_query_conditions.get(x, "").rsplit(".", 1)[-1] for x in (lk.DT, lk.DT_DONG, lk.DT_KPI, lk.DT_KPI_DONG, "ToDo", "Vagabond Tin Kenh")],
		["dieu_kien_phieu", "dieu_kien_dong", "dieu_kien_kpi", "dieu_kien_kpi_dong", "dieu_kien_viec", "dieu_kien_tin"])
	la("từng phiếu", [hooks.has_permission.get(x, "").rsplit(".", 1)[-1] for x in (lk.DT, lk.DT_KPI, "ToDo", "Vagabond Tin Kenh")],
		["co_quyen_phieu", "co_quyen_kpi", "co_quyen_viec", "co_quyen_tin"])


@ca("v1418 màn: Biến động nhân sự có phiếu thưởng khi máy chủ cho, mở ra đúng phiếu và quay về đúng chỗ; Đề nghị chi không còn loại thưởng")
def _man():
	r = subprocess.run(["node", str(Path(__file__).parent / "hanh_vi" / "luong_kin_1418.js")], capture_output=True, text=True, timeout=60)
	dung((r.stdout + r.stderr)[-1500:], r.returncode == 0)
