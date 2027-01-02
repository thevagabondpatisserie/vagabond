# -*- coding: utf-8 -*-
"""v1354 món mới tự lên web, Bếp xác nhận dị ứng (anh Việt 01/01/2027). Phép thuần và khối chip trên app. Dữ liệu giả."""

import os
import shutil
import subprocess

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

gia_lap()

from vagabond import an_toan_mon as at, de_xuat_mon as dx, mon_moi_web as MW  # noqa: E402

CO = lambda co, chua=(): {"co": list(co), "chua_gan": list(chua)}  # noqa: E731
DU = {"di_ung": "sua,trung", "moc_han": "hoan_thien", "han_gio": 48, "bao_quan": "mat"}


@ca("v1354 dị ứng cho khách: chưa ai biết chắc thì KHÔNG nói; Bếp xác nhận rồi thì nói; lệch công thức thì nói cả hai, không bao giờ sót")
def _co():
	la("nhóm", [at.co_cho_khach(*x) for x in (({}, CO(["sua"], ["Kem lạ"])), ({}, CO(["sua"])), ({"co_xn": []}, CO([], ["Kem lạ"])), ({"co_xn": ["trung"]}, CO(["sua"], ["Kem lạ"])), ({"co_xn": ["trung"]}, CO(["sua"])))],
		[None, ["sua"], [], ["trung", "sua"], ["trung", "sua"]])
	tt = at.chuan_hoa({"moc": "hoan_thien", "bao_quan": "mat", "chang": {"chinh": 48}})
	thieu = lambda t, d=CO(["sua"]): at.thieu_cho_khach(t, d)  # noqa: E731
	la("đủ", thieu(tt), [])
	la("trống", thieu({}), ["bảo quản", "hạn dùng"])
	la("thiếu giờ", thieu(dict(tt, chang={})), ["hạn dùng"])
	la("nguyên liệu chưa có nhãn", (thieu(tt, CO([], ["x"])), thieu(dict(tt, co_xn=[]), CO([], ["x"]))), (["dị ứng"], []))
	la("công thức về sau có nhóm chưa xác nhận", thieu(dict(tt, co_xn=["trung"])), ["đối chiếu dị ứng với công thức"])
	la("khoá chỉ có khi đã xác nhận", ("co_xn" in at.chuan_hoa({}), at.chuan_hoa({"co_xn": []})["co_xn"], at.doc_o('{"co_xn": ["sua"]}')["co_xn"]), (False, [], ["sua"]))


@ca("v1354 phiếu đề xuất: phần khách đọc không bắt buộc; giá trị lạ bị từ chối; không ảnh thì không đánh dấu ảnh đăng web; bán mọi kênh lưu trống")
def _phieu():
	tot = {"ten_mon": "Bánh thử nghiệm", "nhom": "Bánh lạnh", "gia_ban": "95.000"}
	s, loi = dx.chuan_phieu(tot)
	la("bỏ trống vẫn gửi được", (loi, [s[o] for o in ("cau_vi", "di_ung", "moc_han", "han_gio", "bao_quan", "kenh_ban", "anh_web")]), ([], ["", "", "", 0, "", "", 0]))
	s, loi = dx.chuan_phieu(dict(tot, cau_vi=" Kem   nhẹ ", kenh_ban="web,quay,la", anh_web=1, **DU))
	la("đủ", (loi, s["cau_vi"], s["di_ung"], s["han_gio"], s["kenh_ban"], s["anh_web"]), ([], "Kem nhẹ", "trung,sua", 48, "quay,web", 0))
	la("đủ kênh", [dx.chuan_kenh(x) for x in ("app_giao,web,quay", "", None, "quay")], ["", "", "", "quay"])
	la("bán ở đâu", [dx.ban_o(*x) for x in (("", "web"), ("quay", "web"), ("quay,web", "web"), (None, "app_giao"))], [True, False, True, True])
	for x in ({"di_ung": "la"}, {"moc_han": "la"}, {"bao_quan": "la"}, {"han_gio": "ba"}, {"moc_han": at.KHAC}):
		nem("sai %s" % x, lambda: at.chuan_xac_nhan(dict(DU, **x)), ValueError)
		dung("phiếu cũng báo", bool(dx.chuan_phieu(dict(tot, **dict(DU, **x)))[1]))
	la("không có nhóm nào khác với chưa chọn", [at.chuan_xac_nhan({"di_ung": x})["di_ung"] for x in ("khong", "")], ["khong", ""])


@ca("v1354 hệ thống chỉ lo bánh của món mới: bánh cũ Marketing đã ẩn, bánh mùa, bánh đang hiện, bánh người đã tự bật tắt thì KHÔNG đụng")
def _lo():
	from vagabond import banh_web as W

	t = "2027-01-05 10:00:00"
	x = lambda **k: MW._tu_lo(dict({"trang_thai": W.DA_AN, "dua_luc": "2026-10-01 08:00:00"}, **k), t)  # noqa: E731
	la("lo", [x(), x(dua_luc="2027-01-05 10:00:01"), x(trang_thai=W.CHO_ANH), x(tu_bat_ngay="2027-01-09"), x(dua_luc=None)], [False, True, True, True, False])
	la("thôi", [x(tu_bat_ngay="2027-01-09", **k) for k in ({"may_thoi_luc": t}, {"mua_vu": 1}, {"trang_thai": W.DANG_HIEN})], [False] * 3)


@ca("v1354 giờ hạn dùng: site có ô giờ của tem thì đọc ô đó, kể cả khi ô trống; site chưa có ô thì đọc số giữ trong ô an toàn")
def _gio():
	tt = at.chuan_hoa({"chang": {"chinh": 24}})
	la("giờ", [at.gio_chinh(r, tt) for r in ({at.O_GIO: 48}, {at.O_GIO: None}, {at.O_GIO: 0}, {})], [48, None, None, 24])


@ca("v1354 thẻ món: việc web xong mà còn chờ ngày tự bật thì có đúng nút Không cần, kèm lời hẹn; hết chờ thì KHÔNG có nút")
def _hen():
	if not shutil.which("node"):
		return
	goc = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
	s = open(os.path.join(goc, "public/js/bep/02-trang-chu.js"), encoding="utf-8").read()
	js = "var h = String, BTB_NUT = '', BTB_NHE = '', BTB_CHIP = {}; function btbTt() { return ''; } function btbBuoc() { return 'BUOC'; }\n" + s[s.index("function btbViecMon("):s.index("/* Màn con của scrNhom: thẻ một món mới")] + """
var x = function (hen) { var t = btbViecMon({ xong: 1, viec: [{ ma: 'V', ten: 'T', bo_phan: 'M', cach: '', chip: 'Đã xong', xong: 1, may: 1, lam: 0, hen: hen }] }); return [(t.match(/data-mv="[a-z]+"/g) || []).join(), t.indexOf('BUOC') > 0]; };
console.log(JSON.stringify([x(1), x(0)]));
"""
	r = subprocess.run(["node", "-e", js], capture_output=True, text=True, timeout=60)
	la("nút", (r.stdout.strip(), r.stderr[:300]), ('[["data-mv=\\"bo\\"",true],["",false]]', ""))


@ca("v1354 màn: chip dị ứng, hạn, bảo quản bật tắt đúng; nhóm công thức đang có thì KHÔNG bỏ được; kênh bán không bỏ hết được")
def _man():
	if not shutil.which("node"):
		return
	goc = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
	s = open(os.path.join(goc, "public/js/bep/96-de-xuat-mon.js"), encoding="utf-8").read()
	ma = s[s.index("function dxmDsUng("):s.index("/* Màn con của btbXemMon")] + s[s.index("function dxmHtmlKenh("):s.index("function dxmHtmlAnhWeb(")]
	js = """
var bao = [], h = String, DXM_CHU = '', DXM = { cai: { kenh: [{ ma: 'quay', ten: 'Q' }, { ma: 'web', ten: 'W' }] }, f: { kenh_ban: '' } };
function posChipNut(a, c, on) { return '<button ' + a + '>' + c + '</button>'; } function dxmNutNho(a, c) { return '<button ' + a + '>' + c + '</button>'; }
function dxmVe() {} function sdHen() {} function toast(c) { bao.push(c); }
""" + ma + """
var dem = 0, eq = function (t, a, b) { if (JSON.stringify(a) !== JSON.stringify(b)) { console.log(t, JSON.stringify(a), JSON.stringify(b)); dem++; } };
var f = { di_ung: '', moc_han: '', han_gio: 0, bao_quan: '' }, gy = { di_ung: ['sua', 'trung'], mon: { ten: 'M', moc_han: 'ra_lo', han_gio: 48, bao_quan: 'mat' } };
var dm = { di_ung: [{ ma: 'sua', ten: 'Sữa' }, { ma: 'trung', ten: 'Trứng' }], moc: [{ ma: 'ra_lo', ten: 'Ra lò' }], gio: [{ gio: 48, phu: '2 ngày' }], bao_quan: [{ ma: 'mat', ten: 'Tủ mát' }] };
var di = function (v, suy) { dxmBatAt(f, v, gy, suy); return f.di_ung; };
eq('ung', [di('di_ung:khong'), di('di_ung:khong'), di('di_ung:sua'), di('di_ung:khong'), di('di_ung:trung'), di('gy_ung:1'), di('di_ung:sua')], ['khong', '', 'sua', 'khong', 'trung', 'trung,sua', 'trung']);
eq('suy', [di('di_ung:trung', ['trung']), di('di_ung:khong', ['trung'])], ['trung', 'trung']);
dxmBatAt(f, 'gy_mon:1', gy); eq('mon', [f.moc_han, f.han_gio, f.bao_quan], ['ra_lo', 48, 'mat']);
dxmBatAt(f, 'han_gio:48', gy); eq('bo gio', f.han_gio, ''); dxmBatAt(f, 'han_gio:48', gy); eq('gio la so', f.han_gio, 48);
var t = dxmHtmlAt(f, dm, gy, []); eq('goi y', [t.indexOf('gy_ung') > 0, t.indexOf('gy_mon') > 0, t.indexOf('aria-pressed="true"') > 0], [true, false, true]);
gy.mon = { ten: 'Croissant', chuan: 1, moc_han: 'ra_lo', han_gio: 720, bao_quan: 'mat' }; f = { di_ung: '', moc_han: '', han_gio: 0, bao_quan: '' };
t = dxmHtmlAt(f, dm, gy, []); eq('de xuat theo nhom', [t.indexOf('đề xuất theo nhóm Croissant: Tủ mát, 30 ngày từ lúc ra lò. Để trống thì dùng số này.') > 0, f.han_gio], [true, 0]);
dxmBatAt(f, 'gy_mon:1', gy); t = dxmHtmlAt(f, dm, gy, []); eq('so ngoai chip van thay', [/han_gio:720" aria-pressed="true">720 giờ .30 ngày./.test(t), t.indexOf('gy_mon')], [true, -1]);
dxmBatKenh('web'); eq('bo web', DXM.f.kenh_ban, 'quay'); dxmBatKenh('quay'); eq('khong bo het', [DXM.f.kenh_ban, bao.length], ['quay', 1]); dxmBatKenh('web'); eq('du', DXM.f.kenh_ban, '');
console.log('HONG ' + dem);
"""
	r = subprocess.run(["node", "-e", js], capture_output=True, text=True, timeout=60)
	la("chip", (r.stdout.strip(), r.stderr[:300]), ("HONG 0", ""))
