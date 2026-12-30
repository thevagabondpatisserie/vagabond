"""v1234 quên Ra ca: hỏi trừ ngày phép hay nghỉ không lương, không nhận đơn bù giờ ra (anh Việt 30/12/2026)."""

import os
import re
import subprocess

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()
from vagabond import cham_cong as cc  # noqa: E402
from vagabond import quen_ra as qr  # noqa: E402

DAY = os.path.dirname(os.path.abspath(__file__))
CD = cc.lay_cai_dat({"tang_ca": 1})
NG, CU = "2027-01-05", "2026-12-30"


def _r(ma="A", ngay=NG, vao="06:00", ra="14:30", bam_vao="05:58", bam_ra=None, **o):
	gio = lambda x: "%s %s:00" % (ngay, x) if x else None
	return dict({"name": ma, "ngay": cc.ngay(ngay), "ten_ca": "Sáng", "gio_vao": vao, "gio_ra": ra, "vao_luc": gio(bam_vao), "ra_luc": gio(bam_ra), "can_ra": 1,
		"he_so": 1, "nghi_giua": 0, "cho_muon": 0, "cho_som": 0, "trang_thai": cc.DA_GUI, "phat_sinh": 0, "loai_nv": "Toàn thời gian"}, **o)


def _tinh(ds, bg="2027-01-06 09:00:00", nghi=()):
	return [(r, cc.tinh_ca(r, CD, bg, "Nghỉ phép năm" if r["name"] in nghi else None)) for r in ds]


@ca("v1234 ca nào phải hỏi: quên Ra ca từ ngày áp dụng; ngày còn ca khác có công, đang làm hay đã nghỉ thì không trừ cả ngày; hai ca cùng quên thì chọn một lần là xong; tắt công tắc, ca cũ thì thôi")
def _hoi():
	h = lambda ds, ma="A", cd=CD, **k: qr.ca_phai_hoi(ma, _tinh(ds, **k), cd)
	tat = dict(CD, hoi_quen_ra=0)
	la("mặc định bật, tắt được", (cc.lay_cai_dat({})["hoi_quen_ra"], cc.lay_cai_dat({"hoi_quen_ra": 0})["hoi_quen_ra"]), (1, 0))
	la("quên ra, ca phát sinh quên ra", (h([_r()]), h([_r(phat_sinh=1, ra="23:59")])), (True, True))
	la("đang trong giờ, có giờ ra, quên vào, không bắt chấm ra", (h([_r()], bg="%s 14:40:00" % NG), h([_r(bam_ra="14:31")]), h([_r(bam_vao=None, bam_ra="14:31")]), h([_r(can_ra=0)])), (False,) * 4)
	la("đã sửa giờ, lần ra trước đó", (h([_r(sua_ra="%s 14:30:00" % NG)]), h([_r(ra_truoc="%s 14:00:00" % NG)])), (False, False))
	b = lambda **o: _r("B", vao="15:00", ra="21:00", **o)
	la("ca kia có công; đang làm; chưa tới", (h([_r(), b(bam_vao="14:58", bam_ra="21:01")]), h([_r(), b(bam_vao="14:58")], bg="%s 20:00:00" % NG), h([_r(bam_vao="02:00", vao="02:00", ra="05:00"), b(bam_vao=None)], bg="%s 14:00:00" % NG)), (False, False, False))
	la("ca kia vào trễ mà đang làm (nhãn Đi muộn), ca kia xong mà đi muộn", (h([_r(), b(bam_vao="15:20")], bg="%s 16:00:00" % NG), h([_r(), b(bam_vao="15:20", bam_ra="21:01")])), (False, False))
	la("ca kia vào trễ rồi cũng quên ra: vẫn hỏi", h([_r(), b(bam_vao="15:20")]), True)
	la("cả hai cùng quên: hỏi; một ca đã thành nghỉ: thôi", (h([_r(), b(bam_vao="14:58")]), h([_r(), b(bam_vao="14:58")], nghi="B")), (True, False))
	la("ca kia bỏ không làm thì vẫn hỏi", h([_r(), b(bam_vao=None)]), True)
	la("ca kia ở ngày khác có công thì vẫn hỏi", h([_r(), _r("C", ngay="2027-01-04", bam_ra="14:31")]), True)
	la("ca cũ, tắt công tắc, mã lạ", (h([_r(ngay=CU)]), h([_r()], cd=tat), h([_r()], ma="X")), (False, False, False))
	la("đúng ngày bắt đầu", (qr.ap_dung(CD, "2026-12-31"), qr.ap_dung(CD, "2026-12-30")), (True, False))


@ca("v1234 còn phép để trừ: cần đủ một ngày ở cả mức năm lẫn mức tháng, đang thử việc thì không")
def _phep():
	la("mọi trường hợp", [qr.con_phep(x) for x in (None, {"con_nam": 1, "con_thang": 1}, {"con_nam": 0.5, "con_thang": 3}, {"con_nam": 5, "con_thang": 0}, {"con_nam": None, "con_thang": None}, {"thu_viec": 1, "con_nam": 4, "con_thang": 3})],
		[False, True, False, False, True, False])


@ca("v1234 đơn bổ sung công xin giờ ra cho ca đã vào mà chưa ra bị trả lại ngay, cả khi không chọn ca; quên Vào ca, quên cả hai đầu, ca cũ, tắt công tắc thì gửi như cũ")
def _tra():
	l = lambda du, ds, bg="2027-01-06 09:00:00", cd=CD: qr.loi_bo_sung(du, ds, cd, bg)
	la("xin giờ ra", l({"gio_ra": "14:30"}, [_r()]), qr.CAU_TRA)
	la("khai cả hai giờ để đẻ ca mới", l({"gio_vao": "06:00", "gio_ra": "14:30"}, [_r("Z", bam_ra="14:31"), _r()]), qr.CAU_TRA)
	la("đã Ra ca rồi vào lại, nghỉ giữa ca: giữ công tới giờ đã bấm", (l({"gio_ra": "16:30"}, [_r(ra_truoc="%s 14:32:00" % NG)]), l({"gio_ra": "14:30"}, [_r(nghi_tu="%s 11:00:00" % NG)])), (qr.CAU_GIU, qr.CAU_GIU))
	la("đang làm mà khai trước giờ ra", l({"gio_ra": "14:30"}, [_r()], bg="%s 10:00:00" % NG), qr.CAU_DANG_MO)
	la("vẫn gửi được", [l({"gio_vao": "06:00"}, [_r(bam_vao=None, bam_ra="14:31")]), l({"gio_vao": "06:00", "gio_ra": "14:30"}, [_r(bam_vao=None)]), l({"gio_ra": "14:30"}, []),
		l({"gio_ra": "14:30"}, [_r(ngay=CU)]), l({"gio_ra": "14:30"}, [_r()], cd=dict(CD, hoi_quen_ra=0)), l({"gio_vao": "06:10"}, [_r()]), l({"gio_ra": "14:30"}, [_r(can_ra=0)])], [""] * 7)


@ca("v1234 màn Chấm công: thẻ hỏi có đúng nút, hỏi lại rồi mới ghi, bấm hai lần chỉ gửi một lượt; hết phép thì chỉ còn nghỉ không lương; điện thoại cũ hỏi đổi máy; đơn máy duyệt có nút từ chối lại")
def _man():
	r = subprocess.run(["node", os.path.join(DAY, "hanh_vi", "quen_ra_1234.js")], capture_output=True, text=True, timeout=120)
	la(r.stdout[-2500:] + r.stderr[-1500:], r.returncode, 0)
	dung("đủ số ca", re.search(r"5 ca dat, 0 ca hong", r.stdout))
