"""v808 (#761, Codex #768): hai máy quầy xin giữ lượt cà thẻ cùng một bill, HAI kết nối thật.

B đọc tờ hoá đơn (mở ảnh chụp REPEATABLE READ) trong lúc A đã ghi lượt nhưng
chưa commit, rồi B gọi `thu_no_quay.bat_dau` và phải chờ khoá hàng của A. Sau
khi A commit, B phải thấy lượt của A (ok 0, đúng phiên của A), không ghi đè.
Chỉ hàng rào thời gian là giả; SQL, khoá hàng, ô lượt và commit chạy thật trên
bench dùng một lần của GitHub. Hoá đơn, khách, tài khoản đều là dữ liệu giả của
lần chạy; cấu hình hình thức thanh toán, quầy, ca được thay trong tiến trình.
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import traceback
from contextlib import ExitStack
from unittest.mock import patch
import frappe
from vagabond.khung.bench_thu.kho_tang_243 import _mo, _dong, _dung
from vagabond.khung.bench_thu.do_khoa_476 import cho


def _canh(cfg):
    from vagabond import thu_no_quay as q, thu_tien as tt
    from vagabond.khung.kiem_that.thu_thu_no_quay_806 import PT_GIA
    st = ExitStack()
    for o, ten, f in [(q, '_kiem_quyen', lambda: None), (q, '_kiem_quay_ca', lambda quay: None),
                      (q, '_ds_pt', lambda: PT_GIA), (q, '_cong_ty', lambda: cfg['cty']),
                      (tt, 'tk_tien_thu', lambda cty, pt: (cfg['tk'], None))]:
        st.enter_context(patch.object(o, ten, f))
    return st


def con(vai, folder):
    folder = Path(folder)
    cfg = json.loads((folder / 'cfg.json').read_text())
    _mo()
    ket = {'vai': vai, 'pid': os.getpid()}
    t = time.monotonic()
    try:
        from vagabond import thu_no_quay as q
        frappe.db.sql('set session innodb_lock_wait_timeout=15')
        ket['isolation'] = frappe.db.sql('select @@tx_isolation')[0][0]
        with _canh(cfg):
            if vai == 'A':
                dat = q._dat_cho

                def giu(si, gia_tri):
                    dat(si, gia_tri)
                    # Lượt đã ghi, khoá hàng còn giữ, CHƯA commit.
                    (folder / 'A.holds').touch()
                    cho(folder, 'B.waiting')
                    time.sleep(2)
                with patch.object(q, '_dat_cho', giu):
                    r = q.bat_dau(cfg['si'], 'KT808', cfg['pt'], 300000, 300000)
            else:
                cho(folder, 'A.holds')
                # Mở ảnh chụp khi lượt của A chưa commit (như _kiem_hd_ton_tai trong cửa).
                ket['anh_chup_thay_luot'] = bool(frappe.db.get_value('Sales Invoice', cfg['si'], q.O_CHO))
                hd = q._hd

                def doi(si, khoa_hang=False, khoa_phieu=None):
                    if khoa_hang:
                        (folder / 'B.waiting').touch()
                    return hd(si, khoa_hang, khoa_phieu)
                t = time.monotonic()
                with patch.object(q, '_hd', doi):
                    r = q.bat_dau(cfg['si'], 'KT808', cfg['pt'], 300000, 300000)
        frappe.db.commit()
        ket.update(dat=True, ok=r.get('ok'), phien=(r.get('cho') or {}).get('phien'), giay=time.monotonic() - t)
    except Exception as e:
        frappe.db.rollback()
        ket.update(dat=False, loai=type(e).__name__, loi=str(e), traceback=traceback.format_exc(),
                   giay=time.monotonic() - t)
    finally:
        _dong()
        (folder / (vai + '.json')).write_text(json.dumps(ket, ensure_ascii=False, indent=2))


def chay():
    folder = Path(os.environ['VGB_ARTIFACTS']) / 'thu-no-dong-thoi-808'
    folder.mkdir()
    ket = {}
    _mo()
    try:
        from vagabond.khung.kiem_that.thu_gom_phap_nhan_576 import _nen, _hd, _khach
        from vagabond.khung.kiem_that.thu_tai_chinh_626 import _tk
        from vagabond.khung.kiem_that.thu_thu_no_quay_806 import SH, _dong as _dong_tt
        cty, tk, _ = _nen()
        si = _hd(tk, cty, 300000, _khach('race808'))
        _dong_tt(si.name, [('Công nợ', 300000)])
        if not frappe.db.exists('Mode of Payment', SH):
            frappe.get_doc({'doctype': 'Mode of Payment', 'mode_of_payment': SH, 'type': 'Bank'}).insert(
                ignore_permissions=True)
        cfg = {'si': si.name, 'cty': cty, 'tk': _tk(cty, '1314', 'Asset'), 'pt': SH}
        frappe.db.commit()
    finally:
        _dong()
    (folder / 'cfg.json').write_text(json.dumps(cfg))
    ps = []
    try:
        for v in ('A', 'B'):
            ps.append(subprocess.Popen([sys.executable, '-m', __spec__.name, '--con', v, str(folder)]))
        for p in ps:
            _dung(p.wait(timeout=70) == 0, 'Tiến trình trả bằng chứng')
        ket = {v: json.loads((folder / (v + '.json')).read_text()) for v in ('A', 'B')}
        a, b = ket['A'], ket['B']
        _dung(a['dat'] and a['ok'] == 1, 'Máy A giữ được lượt: ' + str(a))
        _dung(b['dat'], 'Máy B chạy hết cửa: ' + str(b))
        _dung(not b['anh_chup_thay_luot'], 'Ảnh chụp của B mở TRƯỚC khi A commit (đúng điều kiện cần đo)')
        _dung(b['giay'] >= 1.5, 'B thật sự đã chờ khoá hàng của A')
        _dung(b['ok'] == 0 and b['phien'] == a['phien'], 'B thấy đúng lượt của A, không được giữ lượt mới: ' + str(b))
        _mo()
        try:
            from vagabond import thu_no_quay as q
            o = q.doc_cho(frappe.db.get_value('Sales Invoice', cfg['si'], q.O_CHO))
            _dung(o and o['phien'] == a['phien'], 'Ô lượt sau cùng vẫn là lượt của A: ' + str(o))
        finally:
            _dong()
        print('TRANH LUOT THU NO ' + json.dumps(ket, ensure_ascii=False), flush=True)
        return ket
    finally:
        for p in ps:
            if p.poll() is None:
                p.kill()
                p.wait()
        (Path(os.environ['VGB_ARTIFACTS']) / 'thu-no-dong-thoi-808.json').write_text(
            json.dumps(ket, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--con':
        con(*sys.argv[2:])
    else:
        chay()
