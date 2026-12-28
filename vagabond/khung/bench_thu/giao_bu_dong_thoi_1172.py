"""v1172 (Codex PR 1174): hai người cùng làm một việc trên một phiếu kho, HAI kết nối thật.

1. giao_bu: kho nhận khai thiếu 4, hai người cùng giao bù 4 cho một phiếu xin. Người sau phải thấy phần
   người trước vừa giao: phiếu xin chỉ ghi giao bù 4, không phải 8.
2. tra_ncc: hai người cùng trả 6 trên một dòng nhập 10. Người sau phải thấy chỉ còn 4 và được báo trả quá.

B mở ảnh chụp REPEATABLE READ trước khi A chốt rồi chờ khoá của A. Chỉ hàng rào thời gian là giả; SQL,
khoá, commit chạy thật trên bench dùng một lần của GitHub. Mọi bản ghi là dữ liệu giả.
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
from frappe.utils import flt
from vagabond.khung.bench_thu.kho_tang_243 import _mo, _dong, _dung
from vagabond.khung.bench_thu.do_khoa_476 import cho


def _goi(viec, cfg):
    if viec == 'giao_bu':
        from vagabond import xuat_kho
        return xuat_kho.luu_dieu_chuyen(kho_xuat=cfg['tu'], kho_nhan=cfg['den'], dong=json.dumps([{'ma': cfg['ma'], 'sl': 4}]), yeu_cau=cfg['mr'])['name']
    from vagabond import tra_ncc
    return tra_ncc.luu(phieu=cfg['pr'], ly_do=cfg['ly_do'], dong=json.dumps([{'dong': cfg['dong'], 'sl': 6}]))['name']


def con(viec, vai, folder):
    folder = Path(folder)
    cfg = json.loads((folder / 'cfg.json').read_text())
    _mo()
    frappe.flags.vagabond_kiem_that = 1
    ket = {'vai': vai}
    t = time.monotonic()
    chot = frappe.db.commit
    try:
        frappe.db.sql('set session innodb_lock_wait_timeout=20')
        if vai == 'A':
            dau = frappe.db.count(cfg['dt'], {'docstatus': 1})

            def giu():
                # Chỉ giữ ở lần chốt SAU khi A đã ghi phiếu; lần chốt lấy ảnh chụp mới lúc chưa khoá thì cho qua.
                if frappe.db.count(cfg['dt'], {'docstatus': 1}) > dau and not (folder / 'A.holds').exists():
                    (folder / 'A.holds').touch()
                    cho(folder, 'B.waiting')
                    time.sleep(2)
                return chot()
            with patch.object(frappe.db, 'commit', giu):
                ket['phieu'] = _goi(viec, cfg)
        else:
            cho(folder, 'A.holds')
            ket['thay_truoc'] = frappe.db.count(cfg['dt'], {'docstatus': 1})  # mở ảnh chụp khi A chưa chốt
            (folder / 'B.waiting').touch()
            t = time.monotonic()
            ket['phieu'] = _goi(viec, cfg)
        ket['dat'] = True
    except Exception as e:
        frappe.db.rollback()
        ket.update(dat=False, loi=str(e), traceback=traceback.format_exc())
    finally:
        ket['giay'] = time.monotonic() - t
        _dong()
        (folder / (vai + '.json')).write_text(json.dumps(ket, ensure_ascii=False, indent=2))


def _dung_giao_bu():
    from vagabond import nhan_dieu_chuyen as ndc, phieu_xin
    from vagabond.khung.kiem_that import thu_kho_nen_1172 as t
    ct = t.cong_ty()
    tong, bep, ma = t._kho(ct, 'TONG'), t._kho(ct, 'BEP'), t._mon()
    t._nhap(ct, ma, tong, 50)
    mr = t._xin(ct, tong, bep, [(ma, 10, None, 1)])
    g = t._giao(tong, bep, [(ma, 10)], yeu_cau=mr)['name']
    t._giu_kho(ndc.xac_nhan)(g, json.dumps([{'ma': ma, 'nhan': 6}]))
    _dung([d['con'] for d in phieu_xin.dong_con(phieu=mr)] == [4.0], 'Phiếu xin chờ lại 4 trước khi tranh')
    return {'dt': 'Stock Entry', 'tu': tong, 'den': bep, 'ma': ma, 'mr': mr}


def _dung_tra_ncc():
    from vagabond import tra_ncc
    from vagabond.khung.kiem_that import thu_kho_nen_1172 as t
    from vagabond.khung.kiem_that.gram_bom_252 import _kho_rieng
    ct = t.cong_ty()
    # Kho có tài khoản riêng: ca trước để lại tài khoản 1551, nhập hàng mua vào đó bị chặn đúng luật.
    kho, ma = _kho_rieng(ct, 'TRA1172')[0], t._mon()
    pr = t._pr_nhap(ct, t._ncc(), ma, kho, 10)
    pr.submit()
    ly = tra_ncc.khoi_dong()['ly_do'][0]
    return {'dt': 'Purchase Receipt', 'pr': pr.name, 'dong': pr.items[0].name, 'ma': ma, 'kho': kho,
        'ly_do': ly if isinstance(ly, str) else ly.get('k') or ly.get('ten') or ly.get('ma')}


def _xet_giao_bu(cfg, a, b):
    from vagabond import phieu_xin
    _dung(b['dat'], 'B vẫn chuyển được hàng, không bị chặn: ' + str(b))
    bu = frappe.db.sql("""select d.parent, sum(d.transfer_qty) from `tabStock Entry Detail` d join `tabMaterial Request Item` i
        on i.name = d.vgb_giao_bu_cho where i.parent = %s and d.docstatus = 1 group by d.parent""", cfg['mr'])
    _dung([(p, flt(s)) for p, s in bu] == [(a['phieu'], 4.0)], 'Chỉ phiếu của A là giao bù: ' + str(bu))
    _dung(flt(frappe.db.get_value('Material Request Item', {'parent': cfg['mr']}, phieu_xin.O_SL_BU)) == 4.0, 'Phiếu xin ghi giao bù đúng 4')
    _dung(phieu_xin.dong_con(phieu=cfg['mr']) == [], 'Phiếu xin hết chờ')


def _xet_tra_ncc(cfg, a, b):
    _dung(not b['dat'] and 'vượt quá' in b['loi'], 'B được báo trả quá số còn lại: ' + str(b))
    _dung(frappe.db.count('Purchase Receipt', {'return_against': cfg['pr'], 'docstatus': 1}) == 1, 'Đúng một phiếu trả')
    _dung(flt(frappe.db.get_value('Bin', {'item_code': cfg['ma'], 'warehouse': cfg['kho']}, 'actual_qty')) == 4.0, 'Kho còn 4')


def _mot_viec(viec, dung, xet):
    folder = Path(os.environ['VGB_ARTIFACTS']) / ('dong-thoi-1172-' + viec)
    folder.mkdir()
    _mo()
    try:
        frappe.flags.vagabond_kiem_that = 1  # không gửi tin
        cfg = dung()
        frappe.db.commit()
    finally:
        _dong()
    (folder / 'cfg.json').write_text(json.dumps(cfg))
    ps = []
    try:
        for v in ('A', 'B'):
            ps.append(subprocess.Popen([sys.executable, '-m', __spec__.name, '--con', viec, v, str(folder)]))
        for p in ps:
            _dung(p.wait(timeout=70) == 0, 'Tiến trình trả bằng chứng')
        a, b = [json.loads((folder / (v + '.json')).read_text()) for v in ('A', 'B')]
        print('HAI NGUOI CUNG LUC ' + viec + ' ' + json.dumps([a, b], ensure_ascii=False), flush=True)
        _dung(a['dat'] and a['phieu'], 'A ghi được: ' + str(a))
        _dung(b['giay'] >= 1.5, 'B thật sự đã chờ khoá của A')
        _mo()
        try:
            xet(cfg, a, b)
        finally:
            _dong()
    finally:
        for p in ps:
            if p.poll() is None:
                p.kill()
                p.wait()


def chay():
    _mot_viec('giao_bu', _dung_giao_bu, _xet_giao_bu)
    _mot_viec('tra_ncc', _dung_tra_ncc, _xet_tra_ncc)
    print('PASS v1172 hai người cùng lúc', flush=True)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--con':
        con(*sys.argv[2:])
    else:
        chay()
