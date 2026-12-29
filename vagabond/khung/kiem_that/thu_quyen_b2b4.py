"""Nhân sự: dữ liệu giả trong giao dịch bench, không commit hoặc đọc bản ghi thật."""
from unittest.mock import patch
from contextlib import contextmanager
import importlib
import json
from pathlib import Path
import frappe
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.thu_nhan_su_them_712 import _cd
from vagabond.khung.kiem_that.thu_quyen_b2b3 import _tra_ve
from vagabond.khung.kiem_that.thu_quyen_b2b1 import (
    _nguoi_thu, _policy, _chi_mua_fixture, _chi_mua_dem, _chi_mua_chan, _chi_mua_doc_rieng,
)


@nen.ca('B2b4 TD bench: hồ sơ thật cùng công ty, không mở CV hay chấm lại')
def td():
    from vagabond import tuyen_dung as m
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B4-TD-'+frappe.generate_hash(length=10)
        tap={}
        for x in ('A','B'):
            for dt,fields in [
                ('Company',dict(company_name=tag+x,abbr=tag[-5:]+x,default_currency='VND')),
                ('Department',dict(department_name='Bộ phận thử',company=tag+x,is_group=0)),
                (m.VT,dict(tieu_de='Vị trí thử',bo_phan=tag+x,dang_tuyen=1)),
                (m.UV,dict(ho_ten='Ứng viên thử',vi_tri=tag+x,da_an_danh=0,trang_thai='Mới',sdt='0900000000')),
            ]:
                _chi_mua_fixture(dt,tag+x,**fields);tap.setdefault(dt,[]).append(tag+x)
        frappe.set_user(w['khac'])
        with _nguoi_cong_ty(w,tag+'A'),_policy(w,['TD'],scope=['TD']),_dem(),_chi_mua_doc_rieng(tap),patch.object(frappe.db,'commit',side_effect=AssertionError('Không commit')):
            r=m.tong_quan();nen.la('chỉ hồ sơ công ty', [d['name'] for d in r['rows']],[tag+'A'])
            nen.dung('không số điện thoại',all('sdt' not in d for d in r['rows']))
            _chi_mua_chan(m.cham_lai,tag+'A');_chi_mua_chan(m.xem_cv,tag+'A')


@nen.ca('B2b4 KPI, KPICD bench: phiếu cùng công ty, giữ đọc của mình và không mở thao tác')
def kpi():
    from vagabond import kpi as m
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B4-KPI-'+frappe.generate_hash(length=10)
        _chi_mua_fixture('Company',tag,company_name=tag,abbr=tag[-6:],default_currency='VND')
        _chi_mua_fixture('Employee',tag,employee_name='Nhân viên thử',user_id=w['khac'],company=tag,status='Active')
        _chi_mua_fixture(m.DT,tag,nguoi=w['khac'],ten_nguoi='Nhân viên thử',ky='2026-12',trang_thai=m.TT_QUAN_LY,dong_bang=1,hoa_hong=123)
        frappe.set_user(w['khac'])
        with _nguoi_cong_ty(w,tag),_policy(w,['KPI','KPICD','NSCD'],scope=['KPI','KPICD','NSCD']),_dem(),_chi_mua_doc_rieng({'Employee':[tag],m.DT:[tag], 'Vagabond KPI Dong':[], 'File':[]}),patch.object(m,'cau_hinh',return_value={'bo':{},'bac':[]}):
            r=m.danh_sach('2026-12');nen.la('đọc được phiếu',r['ds'][0]['name'],tag)
            nen.dung('danh sách không tiền', 'hoa_hong' not in r['ds'][0])
            nen.la('chi tiết của mình giữ số cũ',m.chi_tiet(tag)['hoa_hong'],123)
            nen.la('cấu hình đã che',m.cai_dat()['chi_doc'],1)
            _chi_mua_chan(m.dung_phieu);_chi_mua_chan(m.luu_cai_dat)
            with patch.object(m,'_doc_chi_tiet',wraps=m._doc_chi_tiet):
                nen.la('phiếu của mình',m.cua_toi('2026-12')['name'],tag)


@nen.ca('B2b4 NSNV, NSMOI bench: hồ sơ hai công ty, chỉ đọc danh sách, không mời hoặc xuất')
def nhan_vien():
    from vagabond import thu_viec as tv, moi_nhan_vien as mn, ho_so_nhan_su as hs, bao_cao_ns as bc
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B4-NV-'+frappe.generate_hash(length=10);tap={}
        for x in ('A','B'):
            for dt,fields in [('Company',dict(company_name=tag+x,abbr=tag[-5:]+x,default_currency='VND')),
                              ('Department',dict(department_name='Bộ phận thử',company=tag+x)),
                              ('Employee',dict(employee_name='Nhân viên thử',company=tag+x,department=tag+x,status='Active')),
                              (hs.DT,dict(ho_ten='Nhân viên thử',bo_phan=tag+x,nhan_vien=tag+x,nguon=mn.NGUON_MOI,trang_thai='Chờ điền'))]:
                _chi_mua_fixture(dt,tag+x,**fields);tap.setdefault(dt,[]).append(tag+x)
        frappe.set_user(w['khac'])
        with _nguoi_cong_ty(w,tag+'A'),_policy(w,['NSNV','NSMOI'],scope=['NSNV','NSMOI']),_dem(),_chi_mua_doc_rieng(tap):
            for f in (tv.nhan_vien,mn.danh_sach):nen.la('đúng công ty',[r['k'] for r in f()['dong']],[tag+'A'])
            _chi_mua_chan(mn.moi);_chi_mua_chan(bc.xuat_excel,'nhan_vien')


@nen.ca('B2b4 NSCD, NSCDC, NSQ bench: bộ phận thật cùng công ty, không mở soạn quyền')
def cai_dat():
    from vagabond import cham_cong as cc, bao_cao_ns as bc, quyen_bo_phan as qb
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B4-CD-'+frappe.generate_hash(length=10)
        _chi_mua_fixture('Company',tag,company_name=tag,abbr=tag[-6:],default_currency='VND')
        _chi_mua_fixture('Department',tag,department_name='Bộ phận thử',company=tag,disabled=0,is_group=0)
        frappe.set_user(w['khac'])
        with _nguoi_cong_ty(w,tag),_policy(w,['NSCD','NSCDC','NSQ'],scope=['NSCD','NSCDC','NSQ']),_dem(),_chi_mua_doc_rieng({'Department':[tag]}):
            for f in (bc.cai_dat_tong_quan,qb.xem,cc.cai_dat_xem,cc.cai_dat_xem_nsq):
                nen.la('cấu hình hẹp',f(),{'chi_doc':1,'bo_phan':[{'ten':tag}]})
            _chi_mua_chan(qb.soan_de_xuat);_chi_mua_chan(qb.xem_truoc);_chi_mua_chan(cc.ds_nguoi_nsq)


@nen.ca('B2b4 NSBD bench: phiếu giả liên kết đúng hồ sơ, không trả lý do nghỉ, không tạo')
def bien_dong():
    from vagabond import bien_dong_ns as bd, ho_so_nhan_su as hs
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B4-BD-'+frappe.generate_hash(length=10);tap={}
        for dt,fields in [('Company',dict(company_name=tag,abbr=tag[-6:],default_currency='VND')),
                          ('Department',dict(department_name='Bộ phận thử',company=tag)),
                          ('Employee',dict(employee_name='Nhân viên thử',company=tag,department=tag,status='Active')),
                          (hs.DT,dict(ho_ten='Nhân viên thử',bo_phan=tag,nhan_vien=tag)),
                          (bd.DT,dict(ho_so=tag,nhan_vien=tag,ho_ten='Nhân viên thử',bo_phan=tag,loai='Nghỉ việc',trang_thai='Chờ duyệt',ly_do='Lý do thử riêng',ngay_hieu_luc='2026-12-01'))]:
            _chi_mua_fixture(dt,tag,**fields);tap.setdefault(dt,[]).append(tag)
        frappe.set_user(w['khac'])
        with _nguoi_cong_ty(w,tag),_policy(w,['NSBD'],scope=['NSBD']),_dem(),_chi_mua_doc_rieng(tap):
            d=bd.ds();nen.la('phiếu thật đọc được',d['dong'][0]['ma'],tag)
            nen.dung('không lý do', 'ly_do' not in d['dong'][0]);_chi_mua_chan(bd.tao)


@nen.ca('B2b4 HSNS ngoài đợt: hồ sơ bắt buộc không bị thu, kể cả chưa xếp bộ phận')
def ho_so_toi():
    from vagabond import ho_so_nhan_su as hs
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B4-HS-'+frappe.generate_hash(length=10)
        _chi_mua_fixture(hs.DT,tag,ho_ten='Nhân viên thử',nguoi_dung=w['khac'])
        frappe.set_user(w['khac'])
        # Chỉ thay dựng giao diện (cấu hình Single ngoài fixture); truy vấn danh tính và get_doc thật.
        with _dem(),patch.object(hs,'_cho_man',side_effect=lambda d:{'ma':d.name,'nguoi':d.nguoi_dung}):
            with _policy(w,[],scope=list(_cua())):nen.la('đúng hồ sơ mình',hs.cua_toi()['ma'],tag)
            with _policy(w,[],scope=['HSNS']):
                nen.la('ảnh cũ cũng không chặn nộp hồ sơ',hs.cua_toi()['ma'],tag)


@nen.ca('B2b4 NSDY, NSXL, NSBC, NSCV, NSBAO bench: đọc bản ghi thử, không mở thêm phạm vi hoặc thao tác')
def pham_vi():
    from vagabond import cham_cong as cc, yeu_cau_ns as yc, cong_viec as cv, ho_so_nhan_su as hs, bao_cao_ns as bc
    from vagabond.khung.kiem_that.thu_nhan_su_them_712 import _cd
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B4-PV-'+frappe.generate_hash(length=10);tap={}
        hn=frappe.utils.nowdate();cd=_cd();hom_truoc=str(frappe.utils.add_days(hn,-1))
        fixtures=[('Company',dict(company_name=tag,abbr=tag[-6:],default_currency='VND')),
                  ('Department',dict(department_name='Bộ phận thử',company=tag,is_group=0,disabled=0)),
                  ('Employee',dict(employee_name='Nhân viên thử',company=tag,department=tag,status='Active',date_of_joining=hn)),
                  (hs.DT,dict(ho_ten='Nhân viên thử',bo_phan=tag,ten_bo_phan='Bộ phận thử',nhan_vien=tag,ngay_bat_dau=hn)),
                  (cc.DT_LICH,dict(nhan_vien=tag,ho_ten='Nhân viên thử',bo_phan=tag,diem='d-km',ngay=hn,trang_thai=cc.DA_GUI,ca='sang-km',ten_ca='Sáng thử',gio_vao='06:00',gio_ra='14:30',nghi_giua=30)),
                  (yc.DT,dict(nhan_vien=tag,ho_ten='Nhân viên thử',bo_phan=tag,diem='d-km',ngay=hn,loai='di_muon',trang_thai=yc.TU_CHOI)),
                  (cv.DT,dict(nhan_vien=tag,nv_xong=tag,ho_ten='Nhân viên thử',ten_viec='Việc thử',bo_phan=tag,diem='d-km',ngay=hom_truoc,trang_thai=cv.XONG,cach='rieng',lich_ca=tag,han_tu=hom_truoc+' 06:00:00',han_den=hom_truoc+' 14:30:00',luc_xong=hom_truoc+' 07:00:00',ten_ca='Sáng thử'))]
        for dt,fields in fixtures:
            _chi_mua_fixture(dt,tag,**fields);tap.setdefault(dt,[]).append(tag)
        # lam_bao_cao đọc cả đánh giá thử việc và ảnh tài khoản qua danh_sach_nv.
        # Khai rõ tập rỗng, không dựa vào nhánh bỏ qua bảng chưa khai của helper.
        tap.update({'Vagabond Danh Gia Thu Viec': [], 'User': [], 'Vagabond Tuan Lich': []})
        # Vai quản lý cũ vẫn đọc đúng bản ghi thật, bản thân quyền ô không cấp vai.
        with _nguoi_cong_ty(w,tag),_dem(),_tra_ve(),_chi_mua_doc_rieng(tap),patch.object(cc,'_cd',return_value=cd),patch.object(cc,'_mau_tho',return_value=[]):
            frappe.set_user(w['kt'])
            with _policy(w,['NSDY','NSXL','NSBC'],scope=['NSDY','NSXL','NSBC'],user=w['kt']):
                nen.dung('đọc đơn thử',any(d['ma']==tag for d in yc.ds_duyet()['dong']))
                nen.dung('đọc lịch thử',any(d['ma']==tag for d in cc.xep_lich_xem(hn,'d-km',tag)['dong']))
                nen.dung('đọc bảng công thử',any(d['ma']==tag for d in cc.bang_cong('hom_nay',hn)['dong']))
            frappe.set_user(w['khac'])
            with _policy(w,['NSDY','NSXL','NSBC','NSCV','NSBAO'],scope=['NSDY','NSXL','NSBC','NSCV','NSBAO']):
                for f in (yc.ds_duyet,cc.xep_lich_xem,cc.bang_cong,cc.gui_lich,cv.cham_diem):_chi_mua_chan(f)
                r=bc.bao_cao_tong_quan();nen.la('báo cáo chỉ bộ phận thử',[d['ma'] for d in r['bo_phan']],[tag]);_chi_mua_chan(bc.xuat_excel,'bao_cao')
                # Hồ sơ do người đang đăng nhập sở hữu, chỉ thay bộ tra danh tính để không sửa User thật.
                with _policy(w,[],scope=['NSCV']),patch.object(cc,'toi',return_value=frappe._dict(nhan_vien=tag,bo_phan=tag)):
                    r=cv.danh_sach(ngay='hom_qua');nen.dung('việc tự lọc của mình',any(d['ma']==tag for d in r['dong']))
                    nen.la('chi tiết việc mình',cv.chi_tiet(tag)['ma'],tag)
                    _chi_mua_chan(cv.cham_diem,tag)


@contextmanager
def _dem():
    dts = ('Employee', 'Vagabond Ho So Nhan Su', 'Vagabond Ung Vien', 'Vagabond KPI Phieu', 'Vagabond Bien Dong NS')
    before = {d: frappe.db.count(d) for d in dts}
    with _chi_mua_dem(), patch.object(frappe.db, 'commit', side_effect=AssertionError('Không commit khi đọc')):
        yield
    nen.la('Số bản ghi nhân sự không đổi', {d: frappe.db.count(d) for d in dts}, before)


def _cua():
    return json.loads((Path(__file__).parents[1]/'kiem_thu/cua_doc_b2b4.json').read_text())['cua']


@nen.ca('B2b4 bench: mọi cửa bị thu, chỉ đọc căn cứ sở hữu rồi chặn dữ liệu và tệp')
def cac_cua():
    from vagabond import cong_viec as cv, kpi
    cua = _cua()
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B4-CUA-'+frappe.generate_hash(length=10)
        _chi_mua_fixture(cv.DT,tag,ten_viec='Việc thử người khác',tep='/private/files/anh-thu.jpg')
        _chi_mua_fixture(kpi.DT,tag,nguoi=w['kt'],ky='2026-12')
        frappe.set_user(w['khac'])
        with _dem(),_policy(w,[],scope=list(cua)),patch.object(cv,'_pham_vi_xem',return_value=((True,set(),set()),None)),patch.object(cv,'_hs',return_value=None):
            for cell, entries in cua.items():
                for mod, fn, args in entries:
                    f=getattr(importlib.import_module('vagabond.'+mod),fn)
                    frappe.is_whitelisted(f)
                    args=dict(args)
                    if mod in ('cong_viec','kpi') and fn in ('chi_tiet','xem_tep'):args['ma']=tag
                    try:frappe.call(f,**args)
                    except frappe.PermissionError as e:
                        nen.la(cell+'.'+fn,str(e),'Bạn chưa được vào mục này.');frappe.clear_messages()
                    else:raise AssertionError('Lọt cửa '+cell+'.'+fn)


@nen.ca('B2b4 rà 1 và 3 bench: thu KPI vẫn chọn người bán, cấu hình con qua cha giữ vai cũ')
def cua_dung_chung():
    from vagabond import kpi, cham_cong as cc, bo_phan_ns as bp
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B4-CHA-'+frappe.generate_hash(length=10)
        _chi_mua_fixture('Department',tag,department_name='Bộ phận thử',disabled=0,is_group=0)
        frappe.set_user(w['kt'])
        tap={'User':[w['kt']], 'Department':[tag], 'Employee':[], 'Has Role':[], 'File':[],
             'Vagabond Ho So Nhan Su':[], 'Vagabond Chuc Danh':[]}
        with _dem(),_chi_mua_doc_rieng(tap),patch.object(cc,'_cd',return_value=_cd()),patch.object(cc,'_mau_tho',return_value=[]),patch.object(cc,'_soat_diem_gan_day',return_value=[]),patch.object(cc,'_ban_cd',return_value=1),patch.object(cc,'_ip',return_value=''),patch.object(kpi,'cau_hinh',return_value=kpi.gop_cau_hinh({})):
            with _policy(w,[],scope=['KPI'],user=w['kt']):
                nen.dung('còn chọn người bán bill',any(r['ma']==w['kt'] for r in kpi.nguoi_dung()['ds']))
            with _policy(w,['NSCD'],scope=['NSCD','NSCDC','NSQ','KPICD','KPI'],user=w['kt']):
                nen.dung('chấm công qua cha',bool(cc.cai_dat_xem()))
                nen.dung('quyền nhân sự qua cha',bool(cc.cai_dat_xem_nsq()))
                nen.dung('KPI qua cha',bool(kpi.cai_dat()))
                nen.dung('bộ chọn bộ phận qua cha',bool(bp.ds_nscdc()))
                nen.dung('bộ chọn người qua cha',bool(cc.ds_nguoi_nscdc()))
                nen.dung('bộ chọn quyền qua cha',bool(cc.ds_nguoi_nsq()))
        frappe.set_user(w['khac'])
        with _dem(),_policy(w,['KPI','NSCD'],scope=['KPI','NSCD','KPICD','NSQ','NSCDC']):
            _chi_mua_chan(kpi.nguoi_dung);_chi_mua_chan(cc.ds_nguoi_nscdc);_chi_mua_chan(cc.ds_nguoi_nsq)
            _chi_mua_chan(kpi.luu_cai_dat)


@contextmanager
def _nguoi_cong_ty(w, cong_ty):
    """Mặc định của tài khoản fixture, dùng khoá company Frappe thực sự đọc."""
    user = w['khac']
    frappe.defaults.set_user_default('company', cong_ty, user=user)
    for name in frappe.get_all('DefaultValue', filters={'parent': user}, pluck='name'):
        nen._DA_TAO.append(('DefaultValue', name))
    frappe.clear_cache(user=user)
    try:
        from vagabond.ncc import _cong_ty_doc
        if frappe.session.user == user:
            nen.la('công ty thật của tài khoản thử', _cong_ty_doc(), cong_ty)
        yield
    finally:
        frappe.clear_cache(user=user)
