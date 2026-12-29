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
            # Không lồng hai chính sách: lượt trong nhả ra là xoá luôn bộ nhớ của lượt ngoài.
            with _policy(w,[],scope=['NSCV']),patch.object(cc,'toi',return_value=frappe._dict(nhan_vien=tag,bo_phan=tag)):
                r=cv.danh_sach(ngay='hom_qua');nen.dung('việc tự lọc của mình',any(d['ma']==tag for d in r['dong']))
                nen.la('chi tiết việc mình',cv.chi_tiet(tag)['ma'],tag)
                with patch.object(cc,'quan_ly_cua',return_value=(True,set(),set())):
                    r=cv.danh_sach(ngay='hom_qua');nen.dung('quản lý mất ô vẫn thấy việc mình',any(d['ma']==tag for d in r['dong']));nen.la('không còn quyền quản lý',r['ql'],0)
                _chi_mua_chan(cv.cham_diem,tag)


@contextmanager
def _dem():
    dts = ('Employee', 'Vagabond Ho So Nhan Su', 'Vagabond Ung Vien', 'Vagabond KPI Phieu', 'Vagabond Bien Dong NS', 'Sales Invoice', 'Stock Entry', 'Stock Ledger Entry', 'Bank Transaction', 'Item', 'Item Price', 'Bank Account', 'Error Log')
    before = {d: frappe.db.count(d) for d in dts}
    with _chi_mua_dem(), patch.object(frappe.db, 'commit', side_effect=AssertionError('Không commit khi đọc')):
        yield
    nen.la('Số bản ghi nghiệp vụ không đổi', {d: frappe.db.count(d) for d in dts}, before)


def _cua():
    return json.loads((Path(__file__).parents[1]/'kiem_thu/cua_doc_b2b4.json').read_text())['cua']


def _cua_cai_dat():
    return json.loads((Path(__file__).parents[1]/'kiem_thu/cua_doc_b2b4.json').read_text())['cai_dat']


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
                    frappe.is_whitelisted(getattr(f,'_vgb_goc',f))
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
    # Lưu Employee thì ERPNext tự khoá User Permission về công ty của hồ sơ đó,
    # và khoá này thắng mặc định. Trỏ tạm sang công ty của ca rồi trả lại.
    khoa = frappe.db.sql("select name, for_value from `tabUser Permission` where user=%s and allow='Company'", user)
    for name, _ in khoa:
        frappe.db.set_value('User Permission', name, 'for_value', cong_ty, update_modified=False)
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
        for name, cu in khoa:
            frappe.db.set_value('User Permission', name, 'for_value', cu, update_modified=False)
        frappe.clear_cache(user=user)


@nen.ca('B2b4 CDTDH bench: đọc cấu hình giả, không lưu, không đổi chứng từ hoặc GL')
def cdtdh():
    from vagabond import viec_tu_dong as m
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B4-TDH-'+frappe.generate_hash(length=10)
        _chi_mua_fixture(m.BANG,tag,parent=m.CAI_DAT,parenttype=m.CAI_DAT,parentfield=m.TRUONG_BANG,
                         ma=m.VIEC[0]['ma'],bat=0,gio='08:15')
        frappe.set_user(w['khac'])
        with _policy(w,['CDTDH'],scope=['CDTDH']),_dem(),_chi_mua_doc_rieng({m.BANG:[tag]}),patch.object(m,'_tinh_hinh',side_effect=AssertionError('Không đọc việc riêng')),patch.object(frappe.db,'commit',side_effect=AssertionError('Không commit')):
            d=m.ds();nen.la('chỉ đọc',d['chi_doc'],1);nen.dung('có cấu hình',bool(d['dong']))
            _chi_mua_chan(m.luu,m.VIEC[0]['ma'])


@contextmanager
def _cai_dat_thu(mod,values):
    """Giá trị thật trong tabSingles mang tên giả, không đọc cài đặt tiệm."""
    from contextlib import ExitStack
    dt='Vagabond Settings'
    with nen.singles_rieng(dt),ExitStack() as st:
        for key,value in values.items():frappe.db.set_single_value(dt,key,value)
        if hasattr(mod,'cfg_o'):st.enter_context(patch.object(mod,'cfg_o',side_effect=lambda key:frappe.db.get_single_value(dt,key)))
        if hasattr(mod,'cfg'):st.enter_context(patch.object(mod,'cfg',side_effect=lambda:frappe._dict({key:frappe.db.get_single_value(dt,key) for key in values})))
        st.enter_context(patch.object(frappe.db,'commit',side_effect=AssertionError('Không commit')))
        yield


@nen.ca('B2b4 CDDB bench: đọc điểm giả, vẫn từ chối lưu và giữ bộ chọn')
def cddb():
    from vagabond import diem_ban as m
    with _nguoi_thu() as w,_cai_dat_thu(m,{m.TRUONG:json.dumps([{'ma':'THU','ten':'Điểm thử','bat':1}])}):
        frappe.set_user(w['khac'])
        with _policy(w,['CDDB'],scope=['CDDB','BGDB']),_dem():
            nen.la('đọc điểm',m.danh_sach_cddb()['dong'][0]['ten'],'Điểm thử')
            _chi_mua_chan(m.luu,[])
        with _policy(w,[],scope=['CDDB','BGDB']),_dem():
            nen.la('quầy còn điểm',m.ds()[0]['ma'],'THU')


@nen.ca('B2b4 BGDB bench: đọc giá giả đang áp dụng, không lưu giá hoặc đổi GL')
def bgdb():
    from vagabond import diem_ban as m
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B4-GIA-'+frappe.generate_hash(length=10)
        _chi_mua_fixture('Item',tag,item_name='Bánh thử',item_group='Products',stock_uom='Nos',is_sales_item=1)
        _chi_mua_fixture('Price List',tag,price_list_name=tag,selling=1,buying=0,currency='VND',enabled=1)
        _chi_mua_fixture('Item Price',tag,item_code=tag,price_list=tag,price_list_rate=125000,selling=1,currency='VND')
        with _cai_dat_thu(m,{m.TRUONG:json.dumps([{'ma':'THU','ten':'Điểm thử','bang_gia':tag,'bat':1}])}):
            frappe.set_user(w['khac'])
            with _policy(w,['BGDB'],scope=['BGDB','CDDB']),_dem(),_chi_mua_doc_rieng({'Item Price':[tag],'Item':[tag]}):
                r=m.bang_gia_diem('THU');nen.la('tên món',r['dong'][0]['ten'],'Bánh thử')
                _chi_mua_chan(m.luu_gia,'THU',[])


@nen.ca('B2b4 CDKS bench: cấu hình giả đọc được, lưu và xem chứng từ vẫn bị chặn')
def cdks():
    from vagabond import chung_tu as m
    with _nguoi_thu() as w,_cai_dat_thu(m,{'khoa_so_ngay':7,'khoa_so_den':'2026-12-01'}):
        frappe.set_user(w['khac'])
        with _policy(w,['CDKS'],scope=['CDKS']),_dem():
            nen.la('chỉ đọc',m.cai_dat_khoa_so()['chi_doc'],1)
            nen.la('không chứng từ riêng',m.ds_to_dang_mo(),[])
            _chi_mua_chan(m.luu_khoa_so,1)


@nen.ca('B2b4 CDPT bench: phương thức giả, không lưu, quầy vẫn tra được')
def cdpt():
    from vagabond import pt_thanh_toan as m
    data=[{'ten':'Thẻ thử','dung':1,'bat':1,'nhan':'Mã thẻ','vd':'123000'}]
    with _nguoi_thu() as w,_cai_dat_thu(m,{m.TRUONG:json.dumps(data)}):
        frappe.set_user(w['khac'])
        with _policy(w,['CDPT'],scope=['CDPT']),_dem():
            nen.la('đọc phương thức',m.danh_sach()['dong'][0]['ten'],'Thẻ thử');_chi_mua_chan(m.luu,[])
        with _policy(w,[],scope=['CDPT']),_dem():nen.dung('quầy vẫn tra',bool(m.bang_tham_chieu()))


@nen.ca('B2b4 CDTK bench: tài khoản giả bị che, không lưu; QR vẫn dùng cấu hình cũ')
def cdtk():
    from vagabond import tai_khoan as m
    data={'mac_dinh':{'bank':'970422','stk':'000000000001','ten':'Tài khoản thử'},'theo_nguon':[]}
    with _nguoi_thu() as w,_cai_dat_thu(m,{m.TRUONG:json.dumps(data)}):
        frappe.set_user(w['khac'])
        with _policy(w,['CDTK'],scope=['CDTK']),_dem():
            r=m.danh_sach_cdtk();nen.la('chỉ đọc',r['chi_doc'],1)
            nen.dung('không số tài khoản','000000000001' not in json.dumps(r));_chi_mua_chan(m.luu)
        with _policy(w,[],scope=['CDTK']),_dem():nen.la('QR còn số',m.tk_cho()['stk'],'000000000001')


@nen.ca('B2b4 CDSP bench: nhóm sản phẩm giả, không mở mã hoặc ghi sổ')
def cdsp():
    from vagabond import danh_muc as m
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B4-NHOM-'+frappe.generate_hash(length=10)
        _chi_mua_fixture('Item Group',tag,item_group_name=tag,is_group=0)
        frappe.set_user(w['khac'])
        with _policy(w,['CDSP'],scope=['CDSP']),_dem(),_chi_mua_doc_rieng({'Item Group':[tag]}):
            nen.la('nhóm thật',m.cai_dat()['dong'][0]['ten'],tag);_chi_mua_chan(m.tao)
            _chi_mua_chan(m.xem_truoc);_chi_mua_chan(m.gan_day)


@nen.ca('B2b4 CDMI bench: máy in giả chỉ xem, không lưu hoặc căn tem')
def cdmi():
    from vagabond import may_in as m
    with _nguoi_thu() as w,_cai_dat_thu(m,{m.TRUONG:json.dumps([{'ten':'Máy thử','bat':1,'kho':'80mm','qz':'Kết nối thử'}])}):
        frappe.set_user(w['khac'])
        with _policy(w,['CDMI'],scope=['CDMI']),_dem():
            r=m.danh_sach();nen.la('máy in',r['dong'][0]['ten'],'Máy thử')
            _chi_mua_chan(m.luu);_chi_mua_chan(m.luu_can_tem)
        with _policy(w,[],scope=['CDMI']),_dem():nen.la('poll giữ cấu hình',m.ds()[0]['qz'],'Kết nối thử')


@nen.ca('B2b4 CDMU bench: đọc mẫu giả, từ chối lưu và trả mặc định, in bill giữ nguyên')
def cdmu():
    from vagabond import mau_in_quay as m
    data={'chung':{'hoa_don':{'co_chu':13,'chan_trang':'Nội dung thử riêng'}}}
    with _nguoi_thu() as w,_cai_dat_thu(m,{m.TRUONG:json.dumps(data)}):
        frappe.set_user(w['khac'])
        with _policy(w,['CDMU'],scope=['CDMU']),_dem():
            r=m.danh_sach();nen.dung('có thông số',bool(r['dong']))
            nen.dung('che nội dung riêng','Nội dung thử riêng' not in json.dumps(r,ensure_ascii=False))
            _chi_mua_chan(m.luu);_chi_mua_chan(m.tra_mac_dinh)
        with _policy(w,[],scope=['CDMU']),_dem():nen.la('in bill vẫn theo mẫu',m.theo_diem()['hoa_don']['co_chu'],13)


@nen.ca('B2b4 CDQQ bench: chỉ đọc quyền quầy từ cấu hình giả, không đổi mức')
def cdqq():
    from vagabond import quyen_quay as m
    with _nguoi_thu() as w,_cai_dat_thu(m,{m.TRUONG:'duyet'}):
        frappe.set_user(w['khac'])
        with _policy(w,['CDQQ'],scope=['CDQQ']),_dem():
            nen.la('chỉ đọc',m.cai_dat()['chi_doc'],1);_chi_mua_chan(m.luu)
        with _policy(w,[],scope=['CDQQ']),_dem():nen.la('quầy vẫn đòi duyệt',m.muc(),'duyet')


@nen.ca('B2b4 CDHT bench: hạng giả không có ảnh hoặc số khách; thêm ô không sửa hạng')
def cdht():
    from vagabond import khach_hang as m,diem_han as dh
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B4-HANG-'+frappe.generate_hash(length=10)
        _chi_mua_fixture('Vagabond Hang Khach',tag,ten_hang='Hạng thử',giam_gia=5,tich_diem=1,bat=1)
        frappe.set_user(w['khac'])
        with _policy(w,['CDHT'],scope=['CDHT']),_dem(),_chi_mua_doc_rieng({'Vagabond Hang Khach':[tag]}):
            nen.la('tên hạng',m.cai_dat_hang_cdht()['dong'][0]['ten'],'Hạng thử')
            _chi_mua_chan(m.luu_hang);_chi_mua_chan(dh.luu_cai_dat)
            _chi_mua_chan(m.xet_lai);_chi_mua_chan(dh.het_han)


@nen.ca('B2b4 CDCN bench: chỉ đọc cấu hình giả, không chạy tay hoặc sửa, GL không đổi')
def cdcn():
    from vagabond import ban_hang as m,hddt_cho_xuat
    with _nguoi_thu() as w,_cai_dat_thu(m,{'tu_ghi_so_bat':0,'tu_ghi_so_gio':'22:30','tu_ghi_so_nhat_ky':'Nội dung thử riêng'}):
        frappe.set_user(w['khac'])
        with _policy(w,['CDCN'],scope=['CDCN']),_dem():
            r=m.cai_dat_cuoi_ngay();nen.la('giữ tắt',r['dong'][0]['tt'],'Đang tắt')
            _chi_mua_chan(m.luu_cai_dat_cuoi_ngay);_chi_mua_chan(m.chay_cuoi_ngay_ngay_bay_gio)
            _chi_mua_chan(m.kiem_ky_hieu_hddt)
            _chi_mua_chan(hddt_cho_xuat.xu_ly_ngay_cu,'2026-12-01')


@nen.ca('B2b4 CDKHO bench: đọc ngưỡng giả, không lưu, ngưỡng nhận hàng giữ nguyên')
def cdkho():
    from vagabond import kho_cai_dat as m
    with _nguoi_thu() as w,_cai_dat_thu(m,{m.TRUONG:'{"dung_sai_thua":3,"hsd_toi_thieu_chung":10}'}):
        frappe.set_user(w['khac'])
        with _policy(w,['CDKHO'],scope=['CDKHO']),_dem():
            nen.la('chỉ đọc',m.danh_sach()['chi_doc'],1);_chi_mua_chan(m.luu)
        with _policy(w,[],scope=['CDKHO']),_dem():nen.la('ngưỡng còn nguyên',m.doc()['dung_sai_thua'],3)


@nen.ca('B2b4 CDTL bench: cấu hình giả không giải mã khoá hoặc gọi mô hình, không lưu')
def cdtl():
    from vagabond import tro_ly as m
    with _nguoi_thu() as w,_cai_dat_thu(m,{'tro_ly_bat':1,'tro_ly_luot_ngay':10,'tro_ly_luot_thang':100}):
        frappe.set_user(w['khac'])
        with _policy(w,['CDTL'],scope=['CDTL']),_dem(),patch.object(m,'key',side_effect=AssertionError('Không đọc khoá')):
            nen.la('chỉ đọc',m.cai_dat()['chi_doc'],1);nen.la('không gọi mô hình',m.danh_sach_mo_hinh()['ds'],[])
            _chi_mua_chan(m.luu_cai_dat)


@nen.ca('B2b4 CDSE bench: cấu hình giả không trả khoá hoặc giao dịch, không nạp bù')
def cdse():
    from vagabond import sepay as m
    with _nguoi_thu() as w,_cai_dat_thu(m,{'sepay_bat':1}):
        frappe.set_user(w['khac'])
        with _policy(w,['CDSE'],scope=['CDSE']),_dem(),patch.object(m,'key',side_effect=AssertionError('Không đọc khoá')):
            nen.la('chỉ đọc',m.tinh_trang()['chi_doc'],1);nen.la('không trả khoá',m.soi_khoa()['chi_doc'],1)
            _chi_mua_chan(m.dat_khoa);_chi_mua_chan(m.nap_bu)


@nen.ca('B2b4 NHAPSK bench: tài khoản giả đúng công ty, không xem tệp hoặc nhập sao kê')
def nhapsk():
    from vagabond import nhap_sao_ke as m
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B4-SK-'+frappe.generate_hash(length=10)
        for x in ('A','B'):
            _chi_mua_fixture('Company',tag+x,company_name=tag+x,abbr=tag[-5:]+x,default_currency='VND')
            _chi_mua_fixture('Bank Account',tag+x,company=tag+x,is_company_account=1,disabled=0,bank='Ngân hàng thử',bank_account_no='000000000001')
        frappe.set_user(w['khac'])
        with _nguoi_cong_ty(w,tag+'A'),_policy(w,['NHAPSK'],scope=['NHAPSK']),_dem(),_chi_mua_doc_rieng({'Bank Account':[tag+'A',tag+'B']}):
            r=m.danh_sach_tai_khoan();nen.la('chỉ một tài khoản',len(r['dong']),1)
            nen.dung('che số','000000000001' not in json.dumps(r));_chi_mua_chan(m.xem_truoc,'TEP-THU',tag+'A');_chi_mua_chan(m.nap,'TEP-THU',tag+'A')


@nen.ca('B2b4 CDZRDS bench: người giả cùng công ty, không mã Zalo hoặc nhắc người khác')
def cdzrds():
    from vagabond import zalo_rieng as m,nguoi_giu as ng
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B4-ZALO-'+frappe.generate_hash(length=10)
        for x in ('A','B'):
            _chi_mua_fixture('Company',tag+x,company_name=tag+x,abbr=tag[-5:]+x,default_currency='VND')
            _chi_mua_fixture('Employee',tag+x,employee_name='Người thử '+x,company=tag+x,status='Active',user_id=w['khac'] if x=='A' else w['nv'])
        frappe.set_user(w['khac'])
        with _nguoi_cong_ty(w,tag+'A'),_policy(w,['CDZRDS'],scope=['CDZRDS']),_dem(),_chi_mua_doc_rieng({'Employee':[tag+'A',tag+'B'],m.DT:[]}):
            nen.la('chỉ cùng công ty',[r['ten'] for r in m.danh_sach()['dong']],['Người thử A'])
            nen.la('mảng chỉ đọc',ng.danh_sach_mang()['chi_doc'],1)
            _chi_mua_chan(m.nhac_chua_noi);_chi_mua_chan(ng.luu_mang)


@nen.ca('B2b4 CDWEB bench: số món từ bản ghi giả, không đọc khoá hoặc đồng bộ')
def cdweb():
    from vagabond import web_dong_bo as m
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B4-WEB-'+frappe.generate_hash(length=10)
        _chi_mua_fixture('Item',tag,item_name='Bánh thử',item_group='Products',stock_uom='Nos',is_sales_item=1)
        frappe.set_user(w['khac'])
        with _policy(w,['CDWEB'],scope=['CDWEB']),_dem(),patch.object(m,'_ma_dang_len_web',side_effect=lambda **kw:{'hom_nay':frappe.get_all('Item',filters={'name':tag},pluck='name')}),patch.object(m,'key',side_effect=AssertionError('Không đọc khoá')):
            nen.la('một món thật',m.tinh_hinh()['dong'][1]['phu'],'1 sản phẩm');_chi_mua_chan(m.dong_bo)


@nen.ca('B2b4 cài đặt bench: mọi cửa bị thu chặn trước dữ liệu; chứng từ và GL không đổi')
def cai_dat_bi_thu():
    from vagabond import quyen_vao
    cua=_cua_cai_dat()
    entries=[(cell,getattr(importlib.import_module('vagabond.'+mod),fn),args)
             for cell,rows in cua.items() for mod,fn,args in rows]
    with _nguoi_thu() as w:
        frappe.set_user(w['khac'])
        with _policy(w,[],scope=list(cua)),_dem():
            quyen_vao._danh_tinh(w['khac'])  # danh tính người xem đọc trước, một lần mỗi yêu cầu
            for cell,f,args in entries:
                frappe.is_whitelisted(getattr(f,'_vgb_goc',f))
                with patch.object(frappe,'get_all',side_effect=AssertionError('Đọc trước cửa')),patch.object(frappe,'get_doc',side_effect=AssertionError('Đọc trước cửa')),patch.object(frappe.db,'get_value',side_effect=AssertionError('Đọc trước cửa')):
                    try:frappe.call(f,**args)
                    except frappe.PermissionError as e:
                        nen.la(cell+'.'+f.__name__,str(e),'Bạn chưa được vào mục này.');frappe.clear_messages()
                    else:raise AssertionError('Lọt cửa '+cell+'.'+f.__name__)
