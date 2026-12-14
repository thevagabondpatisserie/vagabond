# -*- coding: utf-8 -*-
"""v809 (Khải 14/12/2026): ô "Bếp phụ trách" của Món và Nhóm hàng có thêm lựa chọn D1.

Dữ liệu giả cùng dạng (MON-x, NHOM-x). Kiểm:
  - chèn lựa chọn giữ nguyên thứ tự, dòng trống đầu, lựa chọn cũ; chạy hai lượt không trùng;
  - site chưa có ô thì bỏ qua, không tạo ô, không ghi Món hay Nhóm hàng nào;
  - ô trên Món ưu tiên hơn nhóm ở máy chủ, kể cả khi là D1 (không có kho bếp);
  - D1 không định tuyến kho Baker/Pastry, không đổi phân loại tin bếp BC18.
"""

import io
import os
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import bep_phu_trach as bpt  # noqa: E402
from vagabond import kho_san_xuat as ks  # noqa: E402

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
CU = "\nBếp Pastry\nBếp Baker\nBếp Lab"


@ca("v809 chèn D1 vào cuối, giữ dòng trống đầu và thứ tự cũ; lượt hai không đổi gì")
def _them():
	moi, them = bpt.them_lua_chon(CU)
	la("lượt một", (moi, them), (CU + "\nD1", ["D1"]))
	la("lượt hai giữ nguyên", bpt.them_lua_chon(moi), (moi, []))
	la("đã có D1 có khoảng trắng: không thêm trùng", bpt.them_lua_chon(CU + "\n D1 ")[1], [])
	la("ô rỗng", bpt.them_lua_chon(None), ("\nD1", ["D1"]))
	la("mọi lựa chọn cũ còn đủ, đúng thứ tự", moi.split("\n")[:4], CU.split("\n"))
	# Site bổ sung lựa chọn lạ (trước hoặc sau D1): giữ nguyên, không xoá, không xếp lại.
	la_truoc = "\nBếp Pastry\nBếp Lạ A\nBếp Baker\nBếp Lab"
	la("lựa chọn lạ có trước D1: giữ, chỉ thêm D1 cuối", bpt.them_lua_chon(la_truoc), (la_truoc + "\nD1", ["D1"]))
	la_sau = CU + "\nD1\nBếp Lạ B"
	la("lựa chọn lạ thêm sau D1: lượt sau không đổi gì", bpt.them_lua_chon(la_sau), (la_sau, []))


class _Db:
	def __init__(self, cf):
		self.cf = cf          # {dt: {"name":..., "options":...}}
		self.ghi = []

	def get_value(self, dt, loc, truong):
		if dt == "Custom Field" and isinstance(loc, dict):
			x = self.cf.get(loc["dt"])
			return x["name"] if x and loc["fieldname"] == bpt.O_BEP else None
		if dt == "Custom Field":
			for x in self.cf.values():
				if x["name"] == loc:
					return x[truong]
		raise AssertionError("đọc lạ %s %s" % (dt, loc))

	def set_value(self, dt, ten, truong, gia_tri):
		self.ghi.append((dt, ten, truong))
		for x in self.cf.values():
			if x["name"] == ten:
				x[truong] = gia_tri


def _frappe(db):
	f = um.MagicMock()
	f.db = db
	f.clear_cache = lambda **k: None
	f.log_error = lambda *a, **k: (_ for _ in ()).throw(AssertionError("không được lỗi"))
	return f


@ca("v809 migrate hai lượt: chỉ ghi options của hai Custom Field một lần, không ghi Món hay Nhóm hàng")
def _dung_hai_luot():
	db = _Db({"Item": {"name": "Item-custom_bep_phu_trach", "options": CU},
		"Item Group": {"name": "Item Group-custom_bep_phu_trach", "options": CU}})
	with um.patch.object(bpt, "frappe", _frappe(db)):
		la("lượt một", bpt.dung(), {"Item": ["D1"], "Item Group": ["D1"]})
		la("lượt hai", bpt.dung(), {"Item": [], "Item Group": []})
	la("chỉ ghi hai lần, đều vào ô options của Custom Field",
		db.ghi, [("Custom Field", "Item-custom_bep_phu_trach", "options"),
			("Custom Field", "Item Group-custom_bep_phu_trach", "options")])
	la("options cuối", [x["options"] for x in db.cf.values()], [CU + "\nD1"] * 2)


@ca("v809 site chưa có ô Bếp phụ trách: bỏ qua, không tạo ô mới, không ghi gì")
def _chua_co_o():
	db = _Db({})
	with um.patch.object(bpt, "frappe", _frappe(db)):
		la("không thêm gì", bpt.dung(), {"Item": [], "Item Group": []})
	la("không ghi", db.ghi, [])
	s = io.open(os.path.join(GOC, "vagabond", "bep_phu_trach.py"), encoding="utf-8").read()
	dung("không tạo Custom Field", "create_custom_field" not in s and "insert(" not in s)


class _DbHong(_Db):
	"""set_value của đúng một Custom Field ném lỗi; get_traceback, log_error chạy như thật (trả bình thường)."""
	def __init__(self, cf, hong):
		_Db.__init__(self, cf)
		self.hong = hong

	def set_value(self, dt, ten, truong, gia_tri):
		if ten == self.hong:
			raise RuntimeError("ghi Custom Field hỏng")
		_Db.set_value(self, dt, ten, truong, gia_tri)


def _hai_o():
	return {"Item": {"name": "Item-custom_bep_phu_trach", "options": CU},
		"Item Group": {"name": "Item Group-custom_bep_phu_trach", "options": CU}}


@ca("v809 ghi Custom Field hỏng (ô thứ nhất hoặc thứ hai): migrate báo hỏng, không nuốt lỗi; vẫn thử ô còn lại, Error Log đủ")
def _loi_ghi():
	for hong, con_lai in (("Item-custom_bep_phu_trach", "Item Group"), ("Item Group-custom_bep_phu_trach", "Item")):
		db = _DbHong(_hai_o(), hong)
		f = _frappe(db)
		nhat_ky = []
		f.get_traceback = lambda: "Traceback ... RuntimeError"
		f.log_error = lambda *a, **k: nhat_ky.append(a)   # như log_error thật: ghi rồi trả về bình thường
		bat = None
		with um.patch.object(bpt, "frappe", f):
			try:
				bpt.dung()
			except RuntimeError as e:
				bat = str(e)
		la(hong + ": lỗi đi ra ngoài after_migrate", bat, "ghi Custom Field hỏng")
		la(hong + ": Error Log một dòng đúng ô", [a[1] for a in nhat_ky], ["bep_phu_trach: them lua chon " + hong.split("-")[0]])
		la(hong + ": ô còn lại vẫn được thêm D1", db.cf[con_lai]["options"], CU + "\nD1")
		la(hong + ": ô hỏng giữ nguyên", [x["options"] for x in db.cf.values() if x["name"] == hong], [CU])


def _ks_frappe(o_mon, nhom, bep_nhom):
	f = um.MagicMock()

	def gv(dt, ma, truong):
		assert dt == "Item"
		return {"custom_bep_phu_trach": o_mon, "item_group": nhom}[truong]
	f.db.get_value = gv
	f.get_all = lambda *a, **k: [{"name": nhom, "parent_item_group": "", "custom_bep_phu_trach": bep_nhom}]
	return f


@ca("v809 máy chủ: ô trên Món ưu tiên hơn nhóm, kể cả D1 hay Bếp Lab (không leo lên nhóm Baker)")
def _uu_tien_mon():
	def bep(o_mon, bep_nhom="Bếp Baker"):
		with um.patch.object(ks, "frappe", _ks_frappe(o_mon, "NHOM-A", bep_nhom)):
			return ks._bep_cua_mon("MON-1")
	la("Món D1, nhóm Baker: không phải bếp có kho", bep("D1"), None)
	la("Món Bếp Lab, nhóm Baker: giữ của món", bep("Bếp Lab"), None)
	la("Món Bếp Pastry, nhóm Baker", bep("Bếp Pastry"), "pastry")
	la("Món trống: theo nhóm như cũ", bep(""), "baker")
	la("Món None: theo nhóm như cũ", bep(None), "baker")
	la("Món chỉ khoảng trắng: theo nhóm", bep("  "), "baker")
	la("nhóm D1, món trống: không có kho bếp", bep("", "D1"), None)
	la("D1 không thành mã bếp", ks.bep_tu_chuoi("D1"), None)
	dung("bảng bếp có kho vẫn chỉ Baker, Pastry", sorted(ks.BEP) == ["baker", "pastry"])


@ca("v809 nhóm gần nhất đã khai thì quyết: nhóm con D1, nhóm cha Baker -> không rơi về Baker (Codex 14/12)")
def _nhom_gan_nhat():
	bep_cua = {"NHOM-CHA": "Bếp Baker", "NHOM-CON": "D1"}
	cha = {"NHOM-CON": "NHOM-CHA", "NHOM-CHAU": "NHOM-CON"}
	la("nhóm con D1", ks.bep_theo_nhom("NHOM-CON", bep_cua, cha), None)
	la("nhóm cháu trống, con D1, cha Baker", ks.bep_theo_nhom("NHOM-CHAU", bep_cua, cha), None)
	la("nhóm con trống thì leo lên cha Baker như cũ", ks.bep_theo_nhom("NHOM-CON", {"NHOM-CHA": "Bếp Baker"}, cha), "baker")
	la("nhóm con khoảng trắng thì leo lên", ks.bep_theo_nhom("NHOM-CON", {"NHOM-CHA": "Bếp Baker", "NHOM-CON": " "}, cha), "baker")
	la("vòng lặp nhóm không treo", ks.bep_theo_nhom("A", {}, {"A": "B", "B": "A"}), None)

	def mon(o_mon):
		f = um.MagicMock()
		f.db.get_value = lambda dt, ma, t: {"custom_bep_phu_trach": o_mon, "item_group": "NHOM-CON"}[t]
		f.get_all = lambda *a, **k: [{"name": "NHOM-CON", "parent_item_group": "NHOM-CHA", "custom_bep_phu_trach": "D1"},
			{"name": "NHOM-CHA", "parent_item_group": "", "custom_bep_phu_trach": "Bếp Baker"}]
		with um.patch.object(ks, "frappe", f):
			return ks._bep_cua_mon("MON-2")
	la("Món trống, nhóm con D1, nhóm cha Baker: không phải Baker", mon(""), None)
	la("Món Pastry vẫn thắng", mon("Bếp Pastry"), "pastry")


@ca("v809 tin bếp BC18: món D1 không gửi bếp Baker/Pastry (vào danh sách kế toán như cũ)")
def _bc18():
	la("D1 -> không bếp", {"baker": "Baker", "pastry": "Pastry"}.get(ks.bep_tu_chuoi("D1") or "", ""), "")
	s = io.open(os.path.join(GOC, "vagabond", "tin_hao_hut.py"), encoding="utf-8").read()
	dung("tin_hao_hut vẫn dùng bảng hai bếp", 'MA_BEP_MON = {"baker": "Baker", "pastry": "Pastry"}' in s)
	from vagabond import cong_thuc as ct
	la("tab công thức: nhánh Nước vẫn là Quầy Bar", ct.phan_tab(True, "D1", "Cacao"), "bar")


@ca("v809 after_migrate gọi bep_phu_trach.dung; app không thêm D1 vào bếp nhận phiếu yêu cầu")
def _noi():
	s = io.open(os.path.join(GOC, "vagabond", "hooks.py"), encoding="utf-8").read()
	dung("đăng ký after_migrate", 'after_migrate.append("vagabond.bep_phu_trach.dung")' in s)
	js = io.open(os.path.join(GOC, "vagabond", "public", "js", "bep", "01-khung-app.js"), encoding="utf-8").read()
	dung("BEPS (ô Bếp nhận yêu cầu) giữ ba bếp", "var BEPS = ['Bếp Pastry', 'Bếp Baker', 'Bếp Lab'];" in js)
	# Chốt chặn (dò mã nguồn, không phải kiểm hành vi): bếp của MÓN không được chảy sang ô
	# Bếp nhận yêu cầu của phiếu. Hôm nay ô đó chỉ lấy từ bộ phận người lập (myKitchen) hoặc
	# chip BEPS; autoKitchen (đọc bếp của món) không nơi nào gọi. Ai nối nó vào thì ca đỏ, vì
	# D1 chưa có trong lựa chọn của Material Request.custom_bep_nhan.
	import glob
	goi = [p for p in glob.glob(os.path.join(GOC, "vagabond", "public", "js", "bep", "*.js"))
		if "autoKitchen(" in io.open(p, encoding="utf-8").read().replace("function autoKitchen(", "")]
	la("không màn nào gọi autoKitchen", goi, [])
	tp = io.open(os.path.join(GOC, "vagabond", "public", "js", "bep", "04-tao-phieu.js"), encoding="utf-8").read()
	gan = [d.strip() for d in tp.split("\n") if "bep_nhan =" in d]
	dung("bep_nhan chỉ gán từ myKitchen hoặc chip BEPS", len(gan) == 2 and "myKitchen()" in gan[0] and "o.value" in gan[1])
	ks_s = io.open(os.path.join(GOC, "vagabond", "kho_san_xuat.py"), encoding="utf-8").read()
	dung("phiếu xin máy lập chỉ gán bếp nhận khi có trong options", "if bep_nhan in (meta.get_field(\"custom_bep_nhan\").options" in ks_s)


@ca("v809 ca bench chung không sửa Custom Field dùng chung; phép thử migrate chỉ ở CI riêng có khoá")
def _cach_ly():
	kt = io.open(os.path.join(GOC, "vagabond", "khung", "kiem_that", "thu_bep_phu_trach_808.py"), encoding="utf-8").read()
	dong = [d for d in kt.split("\n") if not d.lstrip().startswith("#")]
	ma = "\n".join(dong[dong.index('"""', 1) + 1:]) if '"""' in dong[1:] else "\n".join(dong)
	dung("ca bench không gọi bpt.dung()", "bpt.dung(" not in ma)
	dung("ca bench không ghi Custom Field", 'set_value("Custom Field"' not in ma and "Custom Field\", ten" not in ma)
	dung("ca bench tra bếp trên cây nhóm của riêng ca, lọc trong truy vấn", 'filters={"name": ["in", cua_ca]}' in ma
		and "ks._cay_nhom_hang = _cay_cua_ca" in ma and "frappe.get_all = _get_all_chan" in ma)
	dung("ca bench ghi nhận và báo đỏ mọi get_all Item Group không lọc", 'la("không lượt đọc Item Group nào thiếu bộ lọc", doc_rong, [])' in ma)
	st = io.open(os.path.join(GOC, "vagabond", "khung", "staging", "bep_d1_ci.py"), encoding="utf-8").read()
	dung("phép thử sửa options ở CI riêng gọi khoa() trước mọi ghi", st.index("khoa()") < st.index("set_value("))
	sh = io.open(os.path.join(GOC, "vagabond", "khung", "staging", "chay_web_ci.sh"), encoding="utf-8").read()
	dung("CI chạy fixture và ảnh D1, lỗi làm đỏ cổng", "bep_d1_ci 2>&1" in sh and "chup_bep_d1.cjs || hong=1" in sh)
