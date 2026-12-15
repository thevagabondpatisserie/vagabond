# -*- coding: utf-8 -*-
"""v822 (anh Việt 15/12/2026): dưới dòng lịch nhận của tab In season ghi thêm câu
"Bánh có thể ngưng nhận đặt do đã nhận đủ đơn hàng mà không thể báo trước".

Ca chốt:
  - bản in sẵn cho máy tìm kiếm có câu đó ngay SAU dòng lịch nhận, chỉ khi có dòng lịch;
  - Marketing đổi được câu ở Biên tập web (khoá mv_ngung_bao), bản in sẵn theo đúng nhãn;
  - trang Vue (mau.js) và bản in sẵn dùng cùng khoá, cùng câu mặc định, sổ nhãn có khoá.
"""
import copy
import datetime
import json
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, gia_lap, la

gia_lap()

from vagabond import in_san_web as s  # noqa: E402

GOC = Path(__file__).resolve().parents[3]
BAY = datetime.datetime(2026, 12, 15, 10, 0)
CAU = "Bánh có thể ngưng nhận đặt do đã nhận đủ đơn hàng mà không thể báo trước"
MUA = {"co": 1, "ten_mua": "Giáng sinh 2026", "den_ngay": "2026-12-31",
	"luat": {"panettone": {"truoc": 3, "thu": [2, 4, 6]}, "buche": {"truoc": 2, "thu": None}},
	"nhom": [
		{"khoa": "GIA001", "ten": "Bánh thử A", "gop": 0, "loai": "panettone", "anh": "", "het": 0, "gia_tu": 300000, "ruot": "",
			"sizes": [{"ma": "GIA001", "nhan": "", "gia": 300000, "con": 5, "het": 0}]},
		{"khoa": "GIA002", "ten": "Bánh thử B", "gop": 0, "loai": "buche", "anh": "", "het": 0, "gia_tu": 500000, "ruot": "",
			"sizes": [{"ma": "GIA002", "nhan": "", "gia": 500000, "con": 5, "het": 0}]}]}


def _html(d, nhan=None):
	nd = {"nhan": nhan or {}}
	return s._than_mua(d, nd, s._chu(nd), BAY)


@ca("v822 tab In season: câu ngưng nhận đặt nằm ngay dưới dòng lịch nhận, đổi được ở Biên tập web")
def _():
	h = _html(MUA)
	la("có câu mặc định", CAU in h, True)
	vt_luat, vt_ngung = h.find('id="muaLuat"'), h.find('id="muaNgung"')
	la("câu đứng ngay sau dòng lịch nhận", 0 < vt_luat < vt_ngung < h.find('id="muaLuoi"'), True)
	la("giữa dòng lịch và câu không chen phần tử khác", h[vt_luat:vt_ngung].count("<div"), 1)
	h2 = _html(MUA, {"mv_ngung_bao": "Câu Marketing <sửa>"})
	la("nhãn Biên tập web thắng, có thoát HTML", ("Câu Marketing &lt;sửa&gt;" in h2, CAU in h2), (True, False))
	la("nhãn để trống thì dùng câu mặc định", CAU in _html(MUA, {"mv_ngung_bao": "  "}), True)
	kl = copy.deepcopy(MUA)
	kl["luat"] = {}
	la("mùa không có lịch nhận thì không hiện câu", 'id="muaNgung"' in _html(kl), False)


@ca("v822 trang Vue và bản in sẵn dùng cùng khoá mv_ngung_bao, cùng câu mặc định; sổ nhãn có khoá")
def _():
	mau = (GOC / "vagabond/public/web_vue/banh/mau.js").read_text(encoding="utf-8")
	dong = [x for x in mau.splitlines() if 'id="muaNgung"' in x]
	la("mau.js có đúng một dòng câu", len(dong), 1)
	la("mau.js: cùng khoá, cùng câu, cùng điều kiện với dòng lịch",
		("t('mv_ngung_bao','%s')" % CAU in dong[0], 'v-if="kho.luatTabMua.value"' in dong[0]), (True, True))
	vt = [i for i, x in enumerate(mau.splitlines()) if 'id="muaLuat"' in x or 'id="muaNgung"' in x]
	la("mau.js: câu đứng ngay dưới dòng lịch", len(vt) == 2 and vt[1] == vt[0] + 1, True)
	so = json.loads((GOC / "vagabond/public/web_order/chu-mac-dinh.json").read_text(encoding="utf-8"))
	la("sổ nhãn có khoá, đúng câu, nhóm Trang đặt bánh",
		(so.get("mv_ngung_bao", {}).get("mac_dinh"), so.get("mv_ngung_bao", {}).get("nhom")), (CAU, "dat_banh"))
