from vagabond.danh_ba_o import tinh_o
"""Ca kiểm v706: sửa Nhân sự theo ảnh anh Việt 01/12/2026.

Điểm làm hiện mạng đã lấy, tên Wifi, tọa độ; Bộ phận thêm, sửa, người thuộc bộ phận; đường lùi
của app (Back về đúng màn trước); nút Chấm công luôn có; nhân viên tự đăng ký ca; Quyền nhân sự
gán từng nút cho từng người. Dữ liệu trong ca là dữ liệu giả.
"""

import re
from pathlib import Path
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import cham_cong as cc
from vagabond import bo_phan_ns as bpn
from vagabond import thu_viec as tv

GOC = Path(__file__).resolve().parents[3]
BEP = GOC / "vagabond" / "public" / "js" / "bep"


def _cd(**k):
	cd = cc.lay_cai_dat({})
	cd.update(k)
	return cd


@ca("v706 Điểm làm: giữ tên Wifi; màn gửi danh sách địa chỉ mạng thì lưu đúng danh sách (bỏ được); không gửi thì giữ cũ")
def _diem():
	loi, d = cc.chuan_diem({"ma": "d1", "ten": "Điểm Mẫu", "ten_wifi": "  Wifi   Mẫu ", "ip": ["198.51.100.4"], "vi_do": 10.7, "kinh_do": 106.6})
	la("tên Wifi gọn", (loi, d["ten_wifi"]), ("", "Wifi Mẫu"))
	cu = {"diem": [{"ma": "d1", "ten": "Điểm Mẫu", "ip": ["198.51.100.4", "203.0.113.7"]}]}
	loi, moi = cc.kiem_cai_dat({"diem": [{"ma": "d1", "ten": "Điểm Mẫu", "ip": ["203.0.113.7"]}]}, cu)
	la("bỏ một địa chỉ", moi["diem"][0]["ip"], ["203.0.113.7"])
	loi, moi = cc.kiem_cai_dat({"diem": [{"ma": "d1", "ten": "Điểm Mẫu"}]}, cu)
	la("không gửi thì giữ", moi["diem"][0]["ip"], ["198.51.100.4", "203.0.113.7"])
	nguon = (GOC / "vagabond" / "cham_cong.py").read_text()
	x = nguon[nguon.index("def cai_dat_xem("):nguon.index("def cai_dat_luu(")]
	dung("màn cài đặt nhận địa chỉ mạng", 'd.pop("ip"' not in x and '"ip_hien_tai": _ip()' in x)


@ca("v706 Bộ phận: kiểm tên (trống, trùng không dấu, có ' - '), khoá người, chia thêm bỏ, gộp nhân viên với tài khoản chưa có hồ sơ")
def _bo_phan():
	la("trống", bpn.kiem_ten("  ", [])[0] != "", True)
	la("trùng không dấu", bpn.kiem_ten("pha che", ["Pha chế"])[0] != "", True)
	la("có đuôi", bpn.kiem_ten("Pha chế - TV", [])[0] != "", True)
	la("gọn khoảng trắng", bpn.kiem_ten("  Pha   chế ", ["Phục vụ"]), ("", "Pha chế"))
	la("khoá", [bpn.kiem_khoa(x) for x in ("E:EMP-1", "U:a@example.com", "X:1", "E:", "E:a b")], [True, True, False, False, False])
	la("chia", bpn.chia_doi(["E:1", "E:2"], ["E:2", "U:3"]), (["U:3"], ["E:1"]))
	g = bpn.gom_nguoi([{"ma": "EMP-1", "ten": "Bảo", "bo_phan": "BP1", "nguoi_dung": "a@example.com"}],
		[{"ma": "a@example.com", "ten": "Bảo", "bo_phan": "BP9"}, {"ma": "c@example.com", "ten": "An", "bo_phan": ""}])
	la("tài khoản đã nối không lặp, xếp theo tên", [x["k"] for x in g], ["U:c@example.com", "E:EMP-1"])
	n = (GOC / "vagabond" / "bo_phan_ns.py").read_text()
	l = n[n.index("def _luu("):]
	dung("khoá tên rồi mới đọc người", n.index("get_lock") < n.index("def _luu(") and l.index("_nguoi(chi)") > 0)
	dung("đổi cả hồ sơ nhân viên và tài khoản app", "Employee\", ma, \"department\"" in n and "custom_phong_ban" in n)
	dung("ngừng dùng khi còn người thì chặn", "if not dung and ds_k" in l)


@ca("v706 Quyền nhân sự: chuẩn khối quyen, phạm vi theo đúng nút; quan_ly_cua cộng phạm vi gán; Nhân viên theo phạm vi")
def _quyen():
	loi, q = cc.chuan_quyen({"a@example.com": {"duyet": 1, "bo_phan": ["BP2", "BP2"]}, "b@example.com": {"duyet": 0}})
	la("bỏ người không còn nút, bỏ trùng bộ phận", (loi, q), ("", {"a@example.com": {"duyet": 1, "xep_lich": 0, "bang_cong": 0, "nhan_vien": 0, "bo_phan": ["BP2"]}}))
	la("tài khoản sai", cc.chuan_quyen({"a b": {"duyet": 1}})[0] != "", True)
	la("bộ phận sai", cc.chuan_quyen({"a@example.com": {"duyet": 1, "bo_phan": "BP"}})[0] != "", True)
	la("phạm vi", [cc.pham_vi_quyen(q, "a@example.com", "duyet"), cc.pham_vi_quyen(q, "a@example.com", "xep_lich"),
		cc.pham_vi_quyen(q, "a@example.com"), cc.pham_vi_quyen(q, "x@example.com")], [{"BP2"}, None, {"BP2"}, None])
	la("trống bộ phận là toàn tiệm", cc.pham_vi_quyen({"a": {"bang_cong": 1, "bo_phan": []}}, "a", "bang_cong"), True)
	cd = _cd(quyen=q, bo_phan={"BP1": {"phu_trach": ["a@example.com"]}})
	with patch.object(cc, "_cd", return_value=cd):
		la("duyệt: phụ trách cộng gán", cc.quan_ly_cua(set(), "a@example.com", "duyet"), (False, {"BP1", "BP2"}, set()))
		la("xếp lịch: chỉ phụ trách", cc.quan_ly_cua(set(), "a@example.com", "xep_lich"), (False, {"BP1"}, set()))
		la("người chỉ có gán", cc.la_quan_ly(set(), "x@example.com", "duyet"), False)
		la("Kế toán luôn toàn tiệm", cc.quan_ly_cua({"Accounts Manager"}, "x@example.com", "duyet")[0], True)
	with patch.object(cc, "_cd", return_value=_cd(quyen={"n@example.com": {"nhan_vien": 1, "bo_phan": ["BP1"]}})):
		la("phạm vi Nhân viên", [cc.pham_vi_nv(set(), "n@example.com"), cc.pham_vi_nv(set(), "x@example.com")], [{"BP1"}, None])
	kq = {"dong": [{"bo_phan": "BP1"}, {"bo_phan": "BP2"}], "hom_nay": "2026-12-01"}
	la("lọc ô Nhân viên", [d["bo_phan"] for d in tv.loc_nv_theo_pham_vi(kq, {"BP1"})["dong"]], ["BP1"])
	la("toàn tiệm giữ nguyên", len(tv.loc_nv_theo_pham_vi(kq, True)["dong"]), 2)
	n = (GOC / "vagabond" / "cham_cong.py").read_text()
	for ham, chuc in (("xep_lich_xem", "xep_lich"), ("xep_them", "xep_lich"), ("xep_bo", "xep_lich"), ("gui_lich", "xep_lich"),
			("xep_nhan", "xep_lich"), ("bang_cong", "bang_cong"), ("sua_gio", "bang_cong")):
		t = n[n.index("\ndef %s(" % ham):]
		t = t[:t.index("\ndef ", 5)]
		dung("%s kiểm đúng nút" % ham, '_kiem_quan_ly("%s")' % chuc in t and "_kiem_quan_ly()" not in t)
	y = (GOC / "vagabond" / "yeu_cau_ns.py").read_text()
	dung("duyệt theo nút duyet", 'quan_ly_cua(vai, chuc="duyet")' in y and '_kiem_quan_ly("duyet")' in y)


@ca("v706 Đăng ký ca: lựa chọn theo bộ phận và điểm; chặn qua hạn, ngoài tuần, trùng giờ với lịch, ngày nghỉ; các ca đăng ký được trùng giờ nhau (v1363); đăng ký không chặn xếp lịch")
def _dang_ky():
	cd = _cd(diem=[{"ma": "d1", "ten": "Điểm Mẫu", "hoat_dong": 1}, {"ma": "d2", "ten": "Điểm Hai", "hoat_dong": 1}],
		ca=[{"ma": "fs", "ten": "Full Sáng", "vao": "06:00", "ra": "14:30", "hoat_dong": 1, "diem": ["d1"], "bo_phan": []},
			{"ma": "ft", "ten": "Full Tối", "vao": "14:00", "ra": "22:00", "hoat_dong": 1, "diem": [], "bo_phan": ["BP1"]},
			{"ma": "x", "ten": "Bếp", "vao": "05:00", "ra": "13:00", "hoat_dong": 1, "diem": [], "bo_phan": ["BP9"]}])
	lc = cc.lua_chon_dang_ky(cd, "BP1")
	la("lựa chọn", [x["k"] for x in lc], ["fs|d1", "ft|d1", "ft|d2"])
	tuan, hn = "2026-12-07", "2026-12-01"
	la("hợp lệ", cc.kiem_dang_ky([{"ngay": "2026-12-08", "k": "fs|d1"}], tuan, hn, 1, lc, [], set())[0], "")
	dung("qua hạn trước 1 ngày", "hạn" in cc.kiem_dang_ky([{"ngay": "2026-12-01", "k": "fs|d1"}], "2026-11-30", hn, 1, lc, [], set())[0])
	dung("ngoài tuần", cc.kiem_dang_ky([{"ngay": "2026-12-14", "k": "fs|d1"}], tuan, hn, 1, lc, [], set())[0] != "")
	dung("ca lạ", cc.kiem_dang_ky([{"ngay": "2026-12-08", "k": "x|"}], tuan, hn, 1, lc, [], set())[0] != "")
	loi, m2 = cc.kiem_dang_ky([{"ngay": "2026-12-08", "k": "fs|d1"}, {"ngay": "2026-12-08", "k": "ft|d1"}], tuan, hn, 1, lc, [], set())
	la("v1363: hai ca trùng giờ nhau vẫn đăng ký được", (loi, [x["k"] for x in m2 or []]), ("", ["fs|d1", "ft|d1"]))
	nhieu = [dict(lc[0], k="c%d|d1" % i, ca="c%d" % i) for i in range(6)]
	tat = [{"ngay": "2026-12-%02d" % d, "k": x["k"]} for d in range(7, 14) for x in nhieu]
	la("v1363: chọn mọi ca cả tuần không bị chặn số lượng", (cc.kiem_dang_ky(tat, tuan, hn, 1, nhieu, [], set())[0], len(tat)), ("", 42))
	lich = [{"ma": "L1", "ngay": "2026-12-09", "gio_vao": "13:00", "gio_ra": "18:00", "ten_ca": "Ca Chiều", "trang_thai": cc.DA_GUI}]
	dung("trùng lịch đã xếp", "Ca Chiều" in cc.kiem_dang_ky([{"ngay": "2026-12-09", "k": "ft|d1"}], tuan, hn, 1, lc, lich, set())[0])
	dung("ngày nghỉ", "nghỉ" in cc.kiem_dang_ky([{"ngay": "2026-12-10", "k": "fs|d1"}], tuan, hn, 1, lc, [], {"2026-12-10"})[0])
	la("chọn trùng một ô thì gộp", len(cc.kiem_dang_ky([{"ngay": "2026-12-08", "k": "fs|d1"}] * 2, tuan, hn, 1, lc, [], set())[1]), 1)
	la("0 ngày: hôm nay được", cc.kiem_dang_ky([{"ngay": "2026-12-01", "k": "fs|d1"}], "2026-11-30", hn, 0, lc, [], set())[0], "")
	moi = {"ngay": "2026-12-08", "gio_vao": "06:00", "gio_ra": "14:30", "nhan_vien": "E1"}
	la("đăng ký không chặn xếp lịch", cc.trung_gio(moi, [dict(moi, ma="L2", trang_thai=cc.DANG_KY)]), None)
	def dk(ma, nv, vao, ra, n="2026-12-08", tt=cc.DANG_KY):
		return {"ma": ma, "nhan_vien": nv, "ngay": n, "gio_vao": vao, "gio_ra": ra, "trang_thai": tt}
	ds = [dk("S", "E1", "07:00", "15:30"), dk("C", "E1", "14:00", "22:30"), dk("T", "E1", "15:30", "22:00"), dk("S2", "E2", "07:00", "15:30"), dk("C9", "E1", "14:00", "22:30", "2026-12-09")]
	la("v1363: nhóm trùng giờ theo từng người, ca nối nhau không trùng", {k: [x["ma"] for x in v] for k, v in cc.dang_ky_trung(ds).items()},
		{"S": ["C"], "C": ["S", "T"], "T": ["C"]})
	la("v1363: đã xếp ca sáng thì đăng ký cùng giờ hết chờ, người khác và ngày khác còn", [x["ma"] for x in cc.dang_ky_con_cho(ds, [dk("L", "E1", "07:00", "15:30", tt=cc.NHAP)])], ["T", "S2", "C9"])
	la("v1363: ca đã huỷ không làm hết chờ", len(cc.dang_ky_con_cho(ds, [dk("L", "E1", "07:00", "15:30", tt=cc.HUY)])), 5)
	la("cài đặt mặc định", (cc.lay_cai_dat({})["dang_ky_ca"], cc.lay_cai_dat({})["dang_ky_truoc_ngay"]), (1, 1))
	la("tắt đăng ký", cc.kiem_cai_dat({"dang_ky_ca": 0, "dang_ky_truoc_ngay": 3}, {})[1]["dang_ky_ca"], 0)
	n = (GOC / "vagabond" / "cham_cong.py").read_text()
	g = n[n.index("\ndef dang_ky_gui("):]
	g = g[:g.index("\ndef ", 5)]
	dung("khoá người rồi mới đọc lịch", g.index("for update") < g.index("dong_lich("))
	m = n[n.index("\ndef _nhan_mot("):]
	m = m[:m.index("\ndef ", 5)]
	dung("nhận: khoá dòng, kiểm phạm vi, trùng giờ, nghỉ", all(x in m for x in ("for update", "_trong_pham_vi", "trung_gio(", "nghi_trong(")))
	dung("Gửi lịch chỉ gửi Nháp", 'trang_thai": NHAP})' in n[n.index("\ndef gui_lich("):n.index("\ndef gui_lich(") + 900])


ROUTE_NHAN_DIEN = re.compile(r"""frame\([^,]+,\s*'<div class="emp"><div class="e1">⏳""")


def _quet_lui():
	"""Mở màn chi tiết (hàm vẽ màn chờ "Đang mở...") ngay trong một cú bấm hay một dòng Việc cần
	làm mà không qua go(): màn mới đè lên màn cũ cùng một nấc, Back bay quá một màn."""
	tep = {p.name: p.read_text() for p in sorted(BEP.glob("*.js"))}
	ham = set()
	for s in tep.values():
		for m in re.finditer(r"\n(?:async )?function ([A-Za-z0-9_]+)\([^)]*\) \{\n((?:.*\n){0,6})", s):
			if ROUTE_NHAN_DIEN.search(m.group(2)):
				ham.add(m.group(1))
	sai = []
	for ten, s in tep.items():
		dang_o = ""
		for i, dong in enumerate(s.split("\n"), 1):
			m0 = re.match(r"(?:async )?function ([A-Za-z0-9_]+)\(", dong)
			if m0:
				dang_o = m0.group(1)
			for n in ham:
				if n == dang_o:
					continue  # nút Tải lại ngay trong chính màn đó
				for m in re.finditer(r"(?<![A-Za-z0-9_.])" + n + r"\(", dong):
					if re.search(r"function " + n + r"\(", dong):
						continue
					truoc = dong[:m.start()]
					if "go(" in truoc or "reset(" in truoc:
						continue
					if re.search(r"\.onclick = function \(\) \{ " + n + r"\(", dong) or re.search(r"^\s*if \(l === '[a-z_]+'\) return " + n + r"\(", dong):
						sai.append("%s:%d %s" % (ten, i, dong.strip()[:90]))
	return sai


@ca("v706 rà đường lùi cả app: mở màn chi tiết từ một dòng danh sách hay từ Việc cần làm phải qua go() (Back về đúng màn trước)")
def _duong_lui():
	la("không còn chỗ mở chi tiết đè màn", _quet_lui(), [])
	c = (BEP / "91-cai-dat-cham-cong.js").read_text()
	dung("Cài đặt chấm công: nhóm và mục đi qua go", "go(scrCdcNhom)" in c and "go(scrCdcMot)" in c and "cdcVeMot(); return; }" not in c.split("data-cdcmot")[1][:200])


@ca("v706 trang chủ: mục Của tôi luôn có Chấm công, Lịch làm việc, Đăng ký ca; ô Duyệt, Xếp lịch, Bảng chấm công theo từng quyền; có ô Quyền nhân sự")
def _trang_chu():
	s = (BEP / "02-trang-chu.js").read_text()
	dung('Của tôi không cần hồ sơ', {'NSCC','NSLV','NSDK'} <= set(tinh_o([], {'cham_cong': {}})))
	for field, ma in [('duyet','NSDY'),('xep','NSXL'),('bang','NSBC')]:
		dung('ô theo quyền '+ma, ma in tinh_o([], {'cham_cong': {'ql':1,field:1}}))
		dung('cờ tắt không bị thay mặc định '+ma, ma not in tinh_o([], {'cham_cong': {'ql':1,field:0}}))
	dung("ô Quyền nhân sự", "go(scrQuyenNs)" in (BEP / "94-nhan-su-them.js").read_text() and "if (k === 'NSQ') return go(scrQuyenNs);" in s)
	d = (GOC / "vagabond" / "duong_app.py").read_text()
	dung("địa chỉ màn", '("NSDK", "Đăng ký ca", "dang-ky-ca")' in d and '("NSQ", "Quyền nhân sự", "quyen-nhan-su")' in d)


@ca("Codex #640: Đăng ký ca gửi kèm ca đã qua hạn mà máy chủ đang giữ thì bỏ ra trước khi kiểm; ca qua hạn KHÔNG có sẵn vẫn bị chặn")
def _bo_chon_giu():
	chon = [{"ngay": "2026-12-07", "k": "fs|d1"}, {"ngay": "2026-12-10", "k": "fs|d1"}]
	la("bỏ ca đang giữ", cc.bo_chon_da_giu(chon, ["2026-12-07#fs|d1"]), [{"ngay": "2026-12-10", "k": "fs|d1"}])
	la("không giữ thì để nguyên", cc.bo_chon_da_giu(chon, []), chon)
	la("khác điểm là ca khác", cc.bo_chon_da_giu(chon, ["2026-12-07#fs|d2"]), chon)
	cd = _cd(ca=[{"ma": "fs", "ten": "Full Sáng", "vao": "06:00", "ra": "14:30", "hoat_dong": 1, "diem": ["d1"], "bo_phan": []}],
		diem=[{"ma": "d1", "ten": "Điểm Mẫu", "hoat_dong": 1}])
	lc = cc.lua_chon_dang_ky(cd, "BP1")
	loi, _m = cc.kiem_dang_ky(cc.bo_chon_da_giu(chon, []), "2026-12-07", "2026-12-07", 1, lc, [], set())
	dung("ca qua hạn mới vẫn bị chặn", "qua hạn" in loi)
	loi, m = cc.kiem_dang_ky(cc.bo_chon_da_giu(chon, ["2026-12-07#fs|d1"]), "2026-12-07", "2026-12-07", 1, lc, [], set())
	la("bỏ ca giữ rồi thì qua", (loi, [x["ngay"] for x in m]), ("", ["2026-12-10"]))


@ca("Codex #640: đổi tên bộ phận thì mã mới thay mã cũ trong Cài đặt chấm công (phụ trách, ca áp dụng, Quyền nhân sự); bộ phận bếp không đổi tên làm mất bếp")
def _doi_ma_bo_phan():
	tho = {"bo_phan": {"BP1 - TV": {"phu_trach": ["ql@example.com"], "toi_da": 1}, "BP2 - TV": {"phu_trach": [], "toi_da": 1}},
		"ca": [{"ma": "fs", "bo_phan": ["BP1 - TV", "BP2 - TV"]}, {"ma": "ft", "bo_phan": []}, {"ma": "fx", "bo_phan": ["BP1 - TV", "BPM - TV"]}],
		"quyen": {"a@example.com": {"duyet": 1, "bo_phan": ["BP1 - TV"]}, "b@example.com": {"duyet": 1, "bo_phan": ["BPM - TV", "BP1 - TV"]}}}
	moi, doi = cc.doi_ma_bo_phan_cd(tho, "BP1 - TV", "BPM - TV")
	dung("có đổi", doi)
	la("phụ trách theo mã mới", sorted(moi["bo_phan"]), ["BP2 - TV", "BPM - TV"])
	la("giữ người phụ trách", moi["bo_phan"]["BPM - TV"]["phu_trach"], ["ql@example.com"])
	la("ca áp dụng", [c["bo_phan"] for c in moi["ca"]], [["BPM - TV", "BP2 - TV"], [], ["BPM - TV"]])
	la("quyền", [moi["quyen"][u]["bo_phan"] for u in ("a@example.com", "b@example.com")], [["BPM - TV"], ["BPM - TV"]])
	la("không đụng khối gốc", tho["ca"][0]["bo_phan"], ["BP1 - TV", "BP2 - TV"])
	la("không có mã cũ thì không đổi", cc.doi_ma_bo_phan_cd(tho, "BPX - TV", "BPY - TV")[1], False)
	la("bếp Pastry đổi tên vẫn giữ đầu tên thì qua", bpn.kiem_doi_ten_bep("Bếp Pastry - TV", "Bếp Pastry ca sáng"), "")
	dung("bếp Pastry đổi tên mất đầu tên thì chặn", "Bếp Pastry" in bpn.kiem_doi_ten_bep("Bếp Pastry - TV", "Pastry"))
	la("bộ phận không phải bếp đổi tự do", bpn.kiem_doi_ten_bep("Phục vụ - TV", "Bếp Baker"), "")
	src = (GOC / "vagabond" / "bo_phan_ns.py").read_text()
	i = src.index("ma = rename_doc(")
	dung("đổi tên xong gọi _doi_ten_kem cùng giao dịch", "_doi_ten_kem(cu_ma, ma)" in src[i:i + 300])
	k = src[src.index("def _doi_ten_kem"):src.index("def luu(")]
	dung("_doi_ten_kem đổi tên ở hồ sơ, tài khoản và cài đặt", "set ten_bo_phan=" in k and "set custom_bo_phan=" in k and "cc.doi_ten_bo_phan(cu, ma)" in k)


@ca("Codex #640 vòng 2: ca chỉ áp ở điểm đã tắt thì không còn là lựa chọn đăng ký (không rơi thành ca không điểm); ca không giới hạn điểm vẫn theo các điểm đang bật")
def _ca_diem_tat():
	ca = lambda ma, diem: {"ma": ma, "ten": ma, "vao": "06:00", "ra": "14:30", "hoat_dong": 1, "diem": diem, "bo_phan": []}
	cd = _cd(ca=[ca("a", ["dA"]), ca("b", []), ca("c", ["dA", "dB"])],
		diem=[{"ma": "dA", "ten": "Điểm A", "hoat_dong": 0}, {"ma": "dB", "ten": "Điểm B", "hoat_dong": 1}])
	la("điểm A tắt", [x["k"] for x in cc.lua_chon_dang_ky(cd, "BP1")], ["b|dB", "c|dB"])
	cd = _cd(ca=[ca("a", ["dA"]), ca("b", [])], diem=[{"ma": "dA", "ten": "Điểm A", "hoat_dong": 0}])
	la("không còn điểm nào bật: chỉ ca không giới hạn điểm", [x["k"] for x in cc.lua_chon_dang_ky(cd, "BP1")], ["b|"])
