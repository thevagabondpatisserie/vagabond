"""v1073 (Codex #1052): hai yêu cầu bánh chụp hình khác nhau cùng xin một mã, kho còn MỘT cái, HAI kết nối thật.

B mở ảnh chụp REPEATABLE READ trước khi A chốt, rồi soạn cho yêu cầu của mình trong lúc A đã soạn mà chưa
chốt. B phải chờ khoá kho của A, đọc lại thấy phiếu nháp của A và KHÔNG soạn. Chỉ hàng rào thời gian là giả;
SQL, khoá, commit chạy thật trên bench dùng một lần của GitHub. Kho, mã hàng, yêu cầu là dữ liệu giả.
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import traceback
from unittest.mock import patch
import frappe
from frappe.utils import nowdate
from vagabond.khung.bench_thu.kho_tang_243 import _mo, _dong, _dung
from vagabond.khung.bench_thu.do_khoa_476 import cho


def con(vai, folder):
    folder = Path(folder)
    cfg = json.loads((folder / 'cfg.json').read_text())
    _mo()
    ket = {'vai': vai}
    t = time.monotonic()
    try:
        from vagabond import banh_chup_hinh as c
        frappe.db.sql('set session innodb_lock_wait_timeout=20')
        if vai == 'A':
            soan = c._soan

            def giu(ten, can_du=True):
                r = soan(ten, can_du)
                (folder / 'A.holds').touch()
                cho(folder, 'B.waiting')
                time.sleep(2)
                return r
            with patch.object(c, '_soan', giu):
                ket['phieu'] = c._soan_rieng(cfg['A'])
        else:
            cho(folder, 'A.holds')
            # Ảnh chụp của B mở khi phiếu của A chưa chốt.
            ket['thay_truoc'] = frappe.db.count('Stock Entry', {'from_warehouse': cfg['kho'], 'purpose': 'Material Issue'})
            (folder / 'B.waiting').touch()
            t = time.monotonic()
            ket['phieu'] = c._soan_rieng(cfg['B'])
        ket.update(dat=True, giay=time.monotonic() - t)
    except Exception as e:
        frappe.db.rollback()
        ket.update(dat=False, loi=str(e), traceback=traceback.format_exc())
    finally:
        _dong()
        (folder / (vai + '.json')).write_text(json.dumps(ket, ensure_ascii=False, indent=2))


def chay():
    folder = Path(os.environ['VGB_ARTIFACTS']) / 'chup-hinh-dong-thoi-1073'
    folder.mkdir()
    ket = {}
    _mo()
    try:
        from vagabond import banh_chup_hinh as c
        from vagabond.khung.kiem_that.nen import cong_ty
        from vagabond.khung.kiem_that.thu_hach_toan_kho_542 import _tk, _tt_bep
        from vagabond.khung.kiem_that.thu_ma_cap_so import _mon_thu
        from vagabond.khung.kiem_that.thu_tra_thieu_639 import _kho, _nhap
        frappe.flags.vagabond_kiem_that = 1  # không gửi tin
        ct = cong_ty()
        _tk(ct, '641', 'Chi phí bán hàng', 'Expense')
        _tt_bep(ct, 'Marketing')
        kho, banh = _kho(ct, 'RACE'), _mon_thu('KT1073-RACE-' + frappe.generate_hash(length=8))
        _nhap(ct, banh, kho, 1)
        cfg = {'kho': kho}
        for v in ('A', 'B'):
            mr = frappe.get_doc(dict(doctype=c.MR, material_request_type='Manufacture', company=ct, transaction_date=nowdate(),
                schedule_date=nowdate(), set_warehouse=kho, vgb_muc_dich=c.CHUP_HINH,
                items=[dict(item_code=banh, qty=1, warehouse=kho, schedule_date=nowdate())]))
            mr.insert(ignore_permissions=True)
            mr.submit()
            cfg[v] = mr.name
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
        _dung(a['dat'] and a['phieu'], 'A soạn được: ' + str(a))
        _dung(b['dat'], 'B chạy hết: ' + str(b))
        _dung(b['thay_truoc'] == 0, 'Ảnh chụp của B mở trước khi A chốt')
        _dung(b['giay'] >= 1.5, 'B thật sự đã chờ khoá kho của A')
        _dung(not b['phieu'], 'B không được hứa cái bánh A đã giữ: ' + str(b))
        _mo()
        try:
            _dung(frappe.db.count('Stock Entry', {'from_warehouse': cfg['kho'], 'purpose': 'Material Issue'}) == 1, 'Đúng một phiếu nháp')
        finally:
            _dong()
        print('TRANH BANH CHUP HINH ' + json.dumps(ket, ensure_ascii=False), flush=True)
        return ket
    finally:
        for p in ps:
            if p.poll() is None:
                p.kill()
                p.wait()
        (Path(os.environ['VGB_ARTIFACTS']) / 'chup-hinh-dong-thoi-1073.json').write_text(json.dumps(ket, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--con':
        con(*sys.argv[2:])
    else:
        chay()
