"""Cửa cài đặt: so nền có dữ liệu, chỉ đọc và giữ các lối vận hành."""
import ast
import copy
import importlib
import json
import types
import sys
from contextlib import contextmanager, ExitStack
from pathlib import Path
from unittest.mock import patch
import frappe
from vagabond.khung.kiem_thu.nen import ca
from vagabond.khung.kiem_thu.thu_quyen_b2b4_1 import _world, CU_12
from vagabond.khung.kiem_thu.thu_quyen_chi_mua import bi_chan, Dong


def nen_cu(mod):
    data=json.loads(Path(__file__).with_name('mau_b2b4_2.json').read_text())
    old=types.ModuleType('nen_cai_dat');old.__dict__.update(mod.__dict__)
    exec('\n\n'.join(data[mod.__name__.split('.')[-1]].values()),old.__dict__)
    return old


def rieng_tu(d):
    text=json.dumps(d,ensure_ascii=False,default=str)
    for secret in ('987654321', 'BI-MAT-THU', 'kin@example.invalid', '0900000000', '/private/files/thu.pdf'):
        assert secret not in text,(secret,d)
    assert d['chi_doc']==1
    assert d['dong']


@ca('B2b4 CDTDH: nền có cấu hình, thu trước đọc, thêm không soi việc hoặc mở lưu')
def cdtdh():
    with patch.object(frappe.utils, "get_url", return_value="https://thu.invalid", create=True):
        from vagabond import viec_tu_dong as m
    row=next(iter(m.VIEC));data=[Dong(ma=row['ma'],bat=0,gio='08:15')]
    for scope in ([],CU_12):
        out=[]
        for obj in (nen_cu(m),m):
            with _world(scope=scope,roles=['Stock Manager']),patch.object(frappe,'get_all',return_value=copy.deepcopy(data)) as read,patch.dict(obj.__dict__,{'_tinh_hinh':lambda c:('Có việc thử','g')}):
                d=obj.ds();assert d['viec'];out.append((d,read.call_args_list))
        assert out[0]==out[1]
        with _world(scope=scope):assert bi_chan(m.ds)==bi_chan(nen_cu(m).ds)
    with _world(scope=['CDTDH']),patch.object(m,'_doc_bang',side_effect=AssertionError('Đọc trước cửa')):
        assert bi_chan(m.ds)[1]=='Bạn chưa được vào mục này.'
    with _world(['CDTDH'],scope=['CDTDH']),patch.object(frappe,'get_all',return_value=data),patch.object(m,'_tinh_hinh',side_effect=AssertionError('Đọc việc riêng')):
        rieng_tu(m.ds());bi_chan(m.luu,row['ma'],bat=1)
    with _world(scope=['CDTDH']),patch.object(frappe,'get_all',return_value=data):
        assert m.cau_hinh()[row['ma']]['bat']==0


@contextmanager
def du_lieu(mod,values):
    calls=[]
    with ExitStack() as st:
        for key,val in values.items():
            st.enter_context(patch.object(mod,key,side_effect=lambda *a,v=val,k=key,**kw:(calls.append((k,a,kw)),copy.deepcopy(v))[1]))
        st.enter_context(patch.object(frappe,'get_all',side_effect=lambda *a,**kw:(calls.append(('all',a,kw)),[Dong(name='Dòng thử',company='CT-A',full_name='Người thử')])[1]))
        st.enter_context(patch.object(frappe.db,'sql',side_effect=lambda *a,**kw:(calls.append(('sql',a,kw)),[])[1]))
        st.enter_context(patch.object(frappe.db,'set_value',side_effect=AssertionError('Ghi bù')))
        st.enter_context(patch.object(frappe.db,'commit',side_effect=AssertionError('Commit khi đọc')))
        yield calls


@contextmanager
def cua_ban():
    from vagabond.khung.kiem_thu.thu_quyen_ncc_no import cua_ban_that
    with cua_ban_that():
        m=importlib.import_module('vagabond.ban_hang')
        m.__file__=str(Path('vagabond/ban_hang.py').resolve())
        m._cong_ty=lambda:'CT-A'
        m._nguon_don=lambda:[]
        m._ngay_so_hddt_moi_nhat=lambda: (_ for _ in ()).throw(AssertionError('Đọc hoá đơn trước quyền'))
        from vagabond import thue_ban_ra
        import re
        m.__dict__.update(cint=frappe.utils.cint,re=re,thue_ban_ra=thue_ban_ra,
                          cfg=lambda:{},_hddt_diem_dang_bat=lambda:[],_diem_ban_hddt=lambda:[])
        src=Path('vagabond/ban_hang.py').read_text()
        for n in ast.parse(src).body:
            if isinstance(n,ast.FunctionDef) and n.name in ('cai_dat_cuoi_ngay','_doc_cai_dat_cuoi_ngay','luu_cai_dat_cuoi_ngay','chay_cuoi_ngay_ngay_bay_gio','kiem_ky_hieu_hddt','_gio_hop_le'):
                exec(ast.get_source_segment(src,n),m.__dict__)
            if isinstance(n,ast.Assign) and any(getattr(x,'id','')=='QUYEN_SUA_NGAY' for x in n.targets):exec(ast.get_source_segment(src,n),m.__dict__)
        yield


@cua_ban()
def thu_cau_hinh(cell,mod,fn,old_fn,values,write,roles=('Sales User',),parents=(),args=None):
    m=importlib.import_module('vagabond.'+mod);args=args or {}
    for scope in ([],CU_12):
        out=[]
        for obj,name in ((nen_cu(m),old_fn),(m,fn)):
            with _world(scope=scope,roles=roles),du_lieu(obj,values) as calls:
                d=getattr(obj,name)(**args);assert d;out.append((d,calls))
        assert out[0]==out[1],(cell,out)
        with _world(scope=scope):assert bi_chan(getattr(m,fn),**args)==bi_chan(getattr(nen_cu(m),old_fn),**args)
    scope=[cell]+list(parents)
    with _world(scope=scope),patch.object(frappe,'get_all',side_effect=AssertionError('Đọc trước cửa')),patch.object(frappe.db,'sql',side_effect=AssertionError('SQL trước cửa')):
        assert bi_chan(getattr(m,fn),**args)[1]=='Bạn chưa được vào mục này.'
    with _world([cell],scope=scope),du_lieu(m,values):
        frappe.throw.reset_mock()
        d=getattr(m,fn)(**args);rieng_tu(d)
        assert frappe.throw.call_count==0,cell+' không tạo thông báo lỗi khi đọc được'
        for name,kw in write:bi_chan(getattr(m,name),**kw)
    # Lõi dùng chung giữ vai cũ khi ô bị thu.
    with _world(scope=scope,roles=roles),du_lieu(m,values):
        core=getattr(m,old_fn if old_fn!=fn else '_doc_'+fn)
        assert core(**args)
    return d


@ca('B2b4 CDDB: giữ bộ chọn điểm của phiếu hoàn, Desk và quầy; thêm ô không lộ người')
def cddb():
    thu_cau_hinh('CDDB','diem_ban','danh_sach_cddb','danh_sach',
        {'ds':[{'ma':'D-A','ten':'Điểm thử','ten_ngan':'Điểm thử','bat':1,'nhan_vien':['kin@example.invalid']}],
         'nguon_co_san':[], 'goi_y_nhan_vien':{}, '_nguoi_dung_he':[]},[('luu',{'diem':'[]'})],parents=['BGDB'])


@ca('B2b4 BGDB: giá đang áp dụng, không ảnh hoặc số bán khác công ty; quầy giữ lõi giá')
@cua_ban()
def bgdb():
    from vagabond import diem_ban as m
    d=dict(ma='D-A',ten='Điểm thử',ten_ngan='Điểm thử',bang_gia='Bảng thử',quay='')
    rows=[Dong(item_code='MON-A',price_list_rate=125000,valid_from='',valid_upto='',modified='2026-12-01')]
    values={'ds':[d], '_diem_co_bang':d, '_dong_gia_diem':rows, '_hom_nay':'2026-12-29'}
    with patch.object(frappe.db,'get_value',return_value='Bánh thử'):
        # Nền có món bán thực, lõi đọc giá thật.
        for scope in ([],CU_12):
            results=[]
            for obj in (nen_cu(m),m):
                with _world(scope=scope,roles=['Sales User']),du_lieu(obj,values) as calls,patch.object(frappe,'get_all',return_value=[Dong(name='MON-A',item_name='Bánh thử',item_group='Bánh',standard_rate=100000,image='')]):
                    results.append((obj.bang_gia_diem('D-A'),calls))
            assert results[0]==results[1]
        with _world(['BGDB'],scope=['BGDB','CDDB']),du_lieu(m,values),patch.object(frappe,'get_all',return_value=[Dong(name='MON-A',item_name='Bánh thử')]):
            r=m.bang_gia_diem('D-A');rieng_tu(r);assert r['dong'][0]['ten']=='Bánh thử'
            bi_chan(m.luu_gia,'D-A',[])
            bi_chan(m.xuat_excel_gia,'D-A')
        with _world(scope=['BGDB','CDDB']),patch.object(m,'ds',side_effect=AssertionError('Đọc trước cửa')):
            assert bi_chan(m.bang_gia_diem,'D-A')[1]=='Bạn chưa được vào mục này.'
        with _world(scope=['BGDB','CDDB']),patch.object(m,'_dong_gia_diem',return_value=rows):
            assert m.gia_dang_ap(rows,'2026-12-29')=={'MON-A':125000}


@ca('B2b4 CDKS: chỉ cấu hình, không mở chứng từ, giữ khoá sổ vận hành')
def cdks():
    from vagabond import chung_tu as m
    with patch.object(frappe.db,'count',return_value=2,create=True):
        thu_cau_hinh('CDKS','chung_tu','cai_dat_khoa_so','cai_dat_khoa_so',{'cfg':{'khoa_so_ngay':7,'khoa_so_den':'2026-12-01'},'ngay_khoa':'2026-12-01'},[('luu_khoa_so',{'so_ngay':1})],roles=['Accounts User'])
    with _world(scope=['CDKS']):assert bi_chan(m.ds_to_dang_mo)[1]=='Bạn chưa được vào mục này.'
    with _world(['CDKS'],scope=['CDKS']),patch.object(frappe,'get_all',side_effect=AssertionError('Chứng từ riêng')):assert m.ds_to_dang_mo()==[]


@ca('B2b4 CDPT: so nền phương thức có dòng; thu không làm hỏng tham chiếu quầy')
def cdpt():
    from vagabond import pt_thanh_toan as m
    thu_cau_hinh('CDPT','pt_thanh_toan','danh_sach','danh_sach',{'ds':[{'ten':'Thẻ thử','dung':1,'vd':'987654321'}]},[('luu',{'pt':[]})])
    with _world(scope=['CDPT']),patch.object(m,'cfg_o',return_value='[{"ten":"Thẻ thử","dung":1,"bat":1,"nhan":"Mã thẻ","vd":"987654321"}]'):
        assert m.bang_tham_chieu()['Thẻ thử']['vd']=='987654321'


@ca('B2b4 CDTK: che tài khoản; Desk, bộ chọn, QR vẫn giữ quyền cũ')
def cdtk():
    from vagabond import tai_khoan as m,diem_ban
    data={'mac_dinh':{'bank':'970422','stk':'987654321','ten':'Người thử'},'theo_nguon':[],'rieng_don':[]}
    with patch.object(diem_ban,'ds',return_value=[]):
        thu_cau_hinh('CDTK','tai_khoan','danh_sach_cdtk','danh_sach',{'cai':data},[('luu',{})])
        with _world(scope=['CDTK']),patch.object(m,'cai',return_value=data):
            assert m.tk_cho()['stk']=='987654321'
            assert m.bang_theo_nguon([{'v':'Quầy thử'}])['Quầy thử']['stk']=='987654321'


@ca('B2b4 CDSP: thêm ô chỉ đọc nhóm, không cấp mã hay đồng bộ, giữ lõi mở mã')
def cdsp():
    naming=types.ModuleType("frappe.model.naming");naming.getseries=lambda *a: (_ for _ in ()).throw(AssertionError("Cấp số khi đọc"))
    old=sys.modules.get("frappe.model.naming")
    sys.modules["frappe.model.naming"]=naming
    try:importlib.import_module("vagabond.danh_muc")
    finally:
        if old is None:sys.modules.pop("frappe.model.naming",None)
        else:sys.modules["frappe.model.naming"]=old
    from vagabond import danh_muc as m,diem_ban
    with patch.object(diem_ban,'diem_co_gia_rieng',return_value=[]),patch.object(m.mua_bao_bi,'cai_dat',return_value={}),patch.object(m,'_co_truong',return_value=True):
        thu_cau_hinh('CDSP','danh_muc','cai_dat','cai_dat',{},[('tao',{}),('day_sang_pancake',{'item_code':'THU'}),('kiem_ma_tren_pancake',{'item_code':'THU'})])
    with cua_ban(),_world(scope=['CDSP']):
        for fn in (m.xem_truoc,m.gan_day):assert bi_chan(fn)[1]=='Bạn chưa được vào mục này.'
    with cua_ban(),_world(['CDSP'],scope=['CDSP']),patch.object(frappe,'get_all',side_effect=AssertionError('Dựng danh mục')):
        bi_chan(m.xem_truoc);bi_chan(m.gan_day)


@ca('B2b4 CDMI: thêm ô không dò máy; thu ô không chặn sổ máy hoặc căn tem vận hành')
def cdmi():
    from vagabond import may_in as m,diem_ban
    rows=[{'ten':'Máy thử','kho':'80mm','bat':1,'qz':'BI-MAT-THU','so_seri':'987654321'}]
    with patch.object(diem_ban,'ds',return_value=[]):
        thu_cau_hinh('CDMI','may_in','danh_sach','danh_sach',{'ds':rows,'can_tem':{}},[('luu',{}),('luu_can_tem',{})])
    with _world(scope=['CDMI']),patch.object(m,'cfg_o',return_value=json.dumps(rows)):
        assert m.ds()[0]['qz']=='BI-MAT-THU'


@ca('B2b4 CDMU: chỉ xem thông số mẫu, không in thử; thu ô vẫn in theo điểm')
def cdmu():
    from vagabond import mau_in_quay as m,diem_ban
    data=m.chuan_het({'chung':{'hoa_don':{'chan_trang':'BI-MAT-THU'}}})
    with patch.object(diem_ban,'ds',return_value=[]):
        thu_cau_hinh('CDMU','mau_in_quay','danh_sach','danh_sach',{'het':data},[('luu',{}),('tra_mac_dinh',{})])
    with _world(scope=['CDMU']),patch.object(m,'het',return_value=data):
        assert m.theo_diem('THU')['hoa_don']['chan_trang']=='BI-MAT-THU'


@ca('B2b4 CDQQ: chỉ đọc mức quyền, không đổi quyền quầy; muc giữ nguyên')
def cdqq():
    from vagabond import quyen_quay as m
    thu_cau_hinh('CDQQ','quyen_quay','cai_dat','cai_dat',{'muc':'duyet'},[('luu',{})])
    with _world(scope=['CDQQ']),patch.object(m,'cfg_o',return_value='duyet'):assert m.muc()=='duyet'


@ca('B2b4 CDHT: thêm ô không đọc ảnh hay số khách, khách và quầy giữ bảng hạng')
@cua_ban()
def cdht():
    from vagabond import khach_hang as m
    thu_cau_hinh('CDHT','khach_hang','cai_dat_hang_cdht','cai_dat_hang',{},[('luu_hang',{}),('xet_lai',{})])
    values={'_cd':{'cach':'cuon','han_thang':12,'ngay_chot':''},'_o_diem':{'quy_doi':1,'tran_pt':10,'bill_toi_thieu':0,'otp_giay':60,'gia_lap':0,'mau_zns':'BI-MAT-THU'},'_ha_tung_bac':1}
    thu_cau_hinh('CDHT','diem_han','cai_dat','cai_dat',values,[('luu_cai_dat',{})],roles=['Accounts Manager'])
    with _world(scope=['CDHT'],roles=['Sales User']),patch.object(frappe,'get_all',return_value=[Dong(ten_hang='Hạng thử',bat=1)]):
        assert m.ds_hang()


@ca('B2b4 CDCN: thêm ô không đọc nhật ký, gọi hoá đơn hoặc chạy ghi sổ')
@cua_ban()
def cdcn():
    from vagabond import thue_ban_ra
    with patch.object(thue_ban_ra,'tom_tat_cai_dat',return_value={'den':'2026-12-31'}),patch.object(frappe,'get_doc',return_value=Dong(enabled=1,nguon='Nguồn thử',tu_ky_hang_loat=1)):
        thu_cau_hinh('CDCN','ban_hang','cai_dat_cuoi_ngay','cai_dat_cuoi_ngay',{'cfg':{'tu_ghi_so_bat':0,'tu_ghi_so_gio':'22:30','tu_ghi_so_nhat_ky':'BI-MAT-THU'},'_diem_ban_hddt':[{'ma':'THU','ten':'Điểm thử','quay':'THU','nguon':['Nguồn thử']}],'_hddt_diem_dang_bat':['THU']},[('luu_cai_dat_cuoi_ngay',{}),('chay_cuoi_ngay_ngay_bay_gio',{}),('kiem_ky_hieu_hddt',{})])


@ca('B2b4 CDKHO: thêm chỉ đọc, thu ô không đổi ngưỡng lúc nhận hàng')
def cdkho():
    from vagabond import kho_cai_dat as m
    thu_cau_hinh('CDKHO','kho_cai_dat','danh_sach','danh_sach',{'doc':{'dung_sai_thua':5,'dung_sai_thieu':5,'hsd_toi_thieu_chung':10},'_tran_erpnext':5},[('luu',{})])
    with _world(scope=['CDKHO']),patch.object(m,'cfg_o',return_value='{"hsd_toi_thieu_chung":10}'),patch.object(frappe.db,'get_value',return_value=0):
        assert m.hsd_toi_thieu_cua('THU')==10


def nhap_mod(name):
    """Nạp mô đun thật; chỉ vận chuyển HTTP giả luôn ném lỗi, không có mạng."""
    old=sys.modules.get('requests');net=types.ModuleType('requests')
    net.Timeout=type('Timeout',(Exception,),{});net.ConnectionError=type('ConnectionError',(Exception,),{})
    def chan(*a,**k):raise AssertionError('Gọi mạng khi chỉ đọc')
    net.get=net.post=net.request=chan
    sys.modules['requests']=net
    try:
        with patch.object(frappe.utils,'get_url',return_value='https://thu.invalid',create=True):
            return importlib.import_module('vagabond.'+name)
    finally:
        if old is None:sys.modules.pop('requests',None)
        else:sys.modules['requests']=old


@ca('B2b4 CDTL: không giải mã khoá, không hỏi mô hình hoặc Zalo khi chỉ đọc')
def cdtl():
    m=nhap_mod('tro_ly')
    values={'cfg':{'tro_ly_bat':1,'tro_ly_mo_hinh':'mô hình thử'},'key':'BI-MAT-THU',
            '_dem':2,'_canh_bao_mo_hinh':None,'_zalo':types.SimpleNamespace(trang_thai=lambda:{})}
    thu_cau_hinh('CDTL','tro_ly','cai_dat','cai_dat',values,[('luu_cai_dat',{})],roles=['Giám đốc'])
    with _world(['CDTL'],scope=['CDTL']),patch.object(m,'key',side_effect=AssertionError('Giải mã khoá')),patch.object(m,'_zalo',side_effect=AssertionError('Đọc Zalo')),patch.object(m,'cfg',return_value={'tro_ly_bat':1}):
        rieng_tu(m.cai_dat());assert m.danh_sach_mo_hinh()['ds']==[]
    with _world(scope=['CDTL']):assert bi_chan(m.danh_sach_mo_hinh)[1]=='Bạn chưa được vào mục này.'


@ca('B2b4 CDSE: không lộ cả đuôi khoá, tài khoản hoặc nhật ký, không nạp giao dịch')
def cdse():
    m=nhap_mod('sepay')
    with patch.object(frappe.utils,'get_url',return_value='https://thu.invalid',create=True),patch.object(frappe,'get_doc',return_value=Dong(enabled=1,last_error='BI-MAT-THU')):
        thu_cau_hinh('CDSE','sepay','tinh_trang','tinh_trang',{'cfg':{'sepay_bat':1},'_khoa_that':'BI-MAT-THU','key':'BI-MAT-THU','_ban_do':{},'_xung_dot_ban_do':[]},[('dat_khoa',{}),('nap_bu',{})],roles=['Accounts User'])
    with _world(['CDSE'],scope=['CDSE']),patch.object(m,'key',side_effect=AssertionError('Giải mã khoá')),patch.object(m,'_khoa_that',side_effect=AssertionError('Giải mã khoá')),patch.object(m,'cfg',return_value={'sepay_bat':1}):
        rieng_tu(m.tinh_trang());assert 'BI-MAT-THU' not in json.dumps(m.soi_khoa())
    with _world(scope=['CDSE']):assert bi_chan(m.soi_khoa)[1]=='Bạn chưa được vào mục này.'


@ca('B2b4 NHAPSK: chỉ tài khoản công ty đã che, không đọc tệp hoặc tải lên')
@cua_ban()
def nhapsk():
    from vagabond import nhap_sao_ke as m
    with patch('vagabond.ncc._cong_ty_doc',return_value='CT-A'):
        thu_cau_hinh('NHAPSK','nhap_sao_ke','danh_sach_tai_khoan','danh_sach_tai_khoan',{},[('xem_truoc',{'file_url':'/private/files/thu.pdf','tai_khoan':'THU'}),('nap',{'file_url':'/private/files/thu.pdf','tai_khoan':'THU'})])
    def read(dt,**kw):
        assert kw['filters']=={'company':'CT-A','is_company_account':1,'disabled':0}
        assert kw['fields']==['bank'];return [Dong(bank='Ngân hàng thử')]
    with _world(['NHAPSK'],scope=['NHAPSK']),patch('vagabond.ncc._cong_ty_doc',return_value='CT-A'),patch.object(frappe,'get_all',side_effect=read),patch.object(m,'_doc_tep',side_effect=AssertionError('Đọc tệp')):
        rieng_tu(m.danh_sach_tai_khoan());bi_chan(m.xem_truoc,'THU','THU')
    with _world(scope=['NHAPSK']):assert bi_chan(m.xem_truoc,'THU','THU')[1]=='Bạn chưa được vào mục này.'


@ca('B2b4 CDZRDS: chỉ nhân sự cùng công ty, không liên hệ, mã Zalo hoặc nhắc tin')
def cdzrds():
    from vagabond import zalo_rieng as m,nguoi_giu as ng
    from vagabond.khung.kiem_thu.thu_quyen_b2b4_1 import data_ns
    rows={'Employee':[Dong(company='CT-A',status='Active',employee_name='Người thử A',user_id='a@example.invalid'),Dong(company='CT-B',status='Active',employee_name='Người thử B',user_id='b@example.invalid')],m.DT:[Dong(user='a@example.invalid',bat=1,chat_id='987654321',loi_cuoi='BI-MAT-THU')]}
    with _world(['CDZRDS'],scope=['CDZRDS']),data_ns(rows),patch.object(m,'_co_bang',return_value=True):
        r=m.danh_sach();rieng_tu(r);assert [x['ten'] for x in r['dong']]==['Người thử A'];bi_chan(m.nhac_chua_noi)
        rieng_tu(ng.danh_sach_mang());bi_chan(ng.luu_mang,{})
    for obj,name in ((m,'danh_sach'),(ng,'danh_sach_mang')):
        with _world(scope=['CDZRDS']),patch.object(frappe,'get_all',side_effect=AssertionError('Đọc trước cửa')):
            assert bi_chan(getattr(obj,name))[1]=='Bạn chưa được vào mục này.'
    # Nền danh sách quản lý giữ nguyên SQL và lỗi, không gác nhịp nhắc.
    values={'_co_bang':False,'_cot_phong_ban':'phong_ban','_link_bot':'https://thu.invalid'}
    with patch.object(frappe.utils,'today',return_value='2026-12-29',create=True):
        for scope in ([],CU_12):
            result=[]
            for obj in (nen_cu(m),m):
                with _world(scope=scope,roles=['Quản lý cửa hàng']),du_lieu(obj,values),patch.object(frappe.db,'sql',return_value=[Dong(name='kin@example.invalid',full_name='Người thử',phong_ban='Bếp')]) as query:
                    r=obj.danh_sach();assert r['ds'];result.append((r,query.call_args_list))
            assert result[0]==result[1]
    thu_cau_hinh('CDZRDS','nguoi_giu','danh_sach_mang','danh_sach_mang',{'doc':{}},[('luu_mang',{})],roles=['Quản lý cửa hàng'])


@ca('B2b4 CDWEB: chỉ số sản phẩm, không đọc khoá, nhật ký hoặc đồng bộ')
def cdweb():
    from vagabond import web_dong_bo as m
    values={'cfg':Dong(pancake_shop_id='THU'),'key':'BI-MAT-THU','_ma_dang_len_web':{'hom_nay':['MON-A'],'quay':['MON-B']},'_doc_lan_cuoi':{'loi':'BI-MAT-THU'}}
    thu_cau_hinh('CDWEB','web_dong_bo','tinh_hinh','tinh_hinh',values,[('dong_bo',{})])
    with _world(['CDWEB'],scope=['CDWEB']),patch.object(m,'_ma_dang_len_web',return_value={'hom_nay':['A','A','B']}) as read,patch.object(m,'key',side_effect=AssertionError('Đọc khoá')),patch.object(m,'_doc_lan_cuoi',side_effect=AssertionError('Đọc nhật ký')):
        r=m.tinh_hinh();rieng_tu(r);assert r['dong'][1]['phu']=='2 sản phẩm';read.assert_called_once_with(ghi_loi=False)


def cua_doc():
    return json.loads(Path(__file__).with_name('cua_doc_b2b4.json').read_text())['cai_dat']


@ca('B2b4 cài đặt: mọi cửa trực tiếp chặn trước dữ liệu, kể cả người còn vai cũ')
@cua_ban()
def cac_cua():
    cdsp()  # Nạp danh_muc với naming giả, không cấp số; ca nền độc lập đã kiểm.
    for entries in cua_doc().values():
        for mod,fn,args in entries:
            m=nhap_mod(mod)
            with _world(scope=list(cua_doc()),roles=['Sales User','Accounts User','Quản lý cửa hàng']),patch.object(frappe,'get_all',side_effect=AssertionError('Đọc trước cửa')),patch.object(frappe,'get_doc',side_effect=AssertionError('Đọc hồ sơ trước cửa')),patch.object(frappe.db,'get_value',side_effect=AssertionError('Đọc giá trị trước cửa')),patch.object(frappe.db,'sql',side_effect=AssertionError('SQL trước cửa')):
                assert bi_chan(getattr(m,fn),**args)[1]=='Bạn chưa được vào mục này.',(mod,fn)


@ca('B2b4 cài đặt: cửa thật đọc đúng một dấu mỗi yêu cầu, bản cũ giữ lỗi vai')
@cua_ban()
def dau_mot_lan():
    from vagabond import quyen_hieu_luc as h
    for entries in cua_doc().values():
        for mod,fn,args in entries:
            m=nhap_mod(mod)
            for state in ({'da_tung_bat':False,'the_he':0,'ban':'','pham_vi':[]},{'da_tung_bat':True,'the_he':1,'ban':'BAN-THU','pham_vi':sorted(CU_12)}):
                calls=[]
                def sql(query,*a,**kw):
                    if 'tabSingles' in query and 'trang_thai_json' in str(a):
                        calls.append(query);return [(json.dumps(state),)]
                    raise AssertionError('SQL ngoài dấu trước quyền')
                with patch.object(frappe,'PermissionError',PermissionError,create=True),patch.object(frappe.local,'_vgb_b3a_dau',None,create=True),patch.object(frappe.db,'sql',side_effect=sql),patch.object(frappe,'get_roles',return_value=[]),patch.object(h,'doc_ban',side_effect=AssertionError('Tải bản ngoài phạm vi')),patch.object(frappe,'get_all',side_effect=AssertionError('Đọc trước quyền')):
                    for _ in range(2):bi_chan(getattr(m,fn),**args)
                    assert len(calls)==1,(mod,fn,calls)


@ca('B2b4 cài đặt: màn con vẫn đi qua cha, cả hai bị thu mới chặn')
@cua_ban()
def man_cha():
    from vagabond import diem_ban as m
    for fn,cha in [('danh_sach_cddb','BGDB'),('bang_gia_diem','CDDB')]:
        args={} if fn=='danh_sach_cddb' else {'ma':'THU'}
        core='danh_sach' if fn=='danh_sach_cddb' else '_doc_bang_gia_diem'
        with _world([cha],scope=['CDDB','BGDB'],roles=['Sales User']),patch.object(m,core,return_value={'diem':[{'ten':'Điểm thử'}]}):
            assert getattr(m,fn)(**args)['diem']


@ca('B2b4 cài đặt: màn sản phẩm thật chỉ đọc, không nút ghi hoặc tệp')
def man():
    import subprocess
    subprocess.run(['node','vagabond/khung/kiem_thu/hanh_vi/quyen_b2b4_2.cjs'],check=True)


@ca('B2b4 cài đặt: đủ 18 ô, kiểm kê theo màn thật và toàn bộ cửa phụ')
def kiem_ke():
    import os,subprocess
    from vagabond.quyen_vao_thuan import O_THU_DUOC
    d=json.loads(Path(__file__).with_name('cua_doc_b2b4.json').read_text())
    expected=set('CDTDH CDDB BGDB CDKS CDPT CDTK CDSP CDMI CDMU CDQQ CDHT CDCN CDKHO CDTL CDSE NHAPSK CDZRDS CDWEB'.split())
    assert set(d['cai_dat'])==expected and expected<=O_THU_DUOC
    assert not (set('HNGD CDLOI PTDON PTCH QLND QLQ VCL'.split()) & O_THU_DUOC)
    for root,row in d['man_cai_dat'].items():
        env=dict(os.environ,VGB_QUET_ROOTS=json.dumps([root]),VGB_QUET_STOP=json.dumps(row['ranh_man']))
        actual=json.loads(subprocess.check_output(['node',str(Path(__file__).with_name('quet_cua_b2a.cjs'))],env=env,text=True))[root]
        assert row['da_ra'] and row['api']==actual['apis'] and row['chua_ro']==actual['unknown'],root
        assert all(a in d['api'] for a in actual['apis'])


@ca('B2b4 cài đặt: mọi thao tác của màn vẫn từ chối người chỉ thêm ô')
@cua_ban()
def cac_cua_ghi():
    import inspect
    cdsp()
    d=json.loads(Path(__file__).with_name('cua_doc_b2b4.json').read_text())
    apis={a for r in d['man_cai_dat'].values() for a in r['api'] if d['api'][a]['loai']=='ghi'}
    for api in sorted(apis):
        mod,fn=api[len('vagabond.'):].rsplit('.',1)
        m=nhap_mod(mod);f=getattr(m,fn)
        args={n:'THU' for n,p in inspect.signature(f).parameters.items() if p.default is inspect.Parameter.empty and p.kind not in (p.VAR_POSITIONAL,p.VAR_KEYWORD)}
        if mod=='chung_tu' and 'doctype' in args:args['doctype']='Sales Invoice'
        with _world(list(cua_doc()),scope=list(cua_doc())),patch.object(frappe,'get_all',side_effect=AssertionError('Đọc trước quyền ghi')),patch.object(frappe,'get_doc',side_effect=AssertionError('Đọc trước quyền ghi')),patch.object(frappe.db,'set_value',side_effect=AssertionError('Ghi dữ liệu')):
            error=bi_chan(f,**args)
            assert any(x in error[1].lower() for x in ('quyền','chỉ ','kế toán','nhập sao kê')), (api,error)


@ca('B2b4 cấu hình hỏng: người thêm ô không ghi cả Error Log, luồng cũ vẫn ghi lỗi')
@cua_ban()
def cau_hinh_hong():
    for cell,mod,fn,reader in [('CDDB','diem_ban','danh_sach_cddb','ds'),
                             ('BGDB','diem_ban','bang_gia_diem','ds'),
                             ('CDTK','tai_khoan','danh_sach_cdtk','cai'),
                             ('CDMI','may_in','danh_sach','ds'),
                             ('CDPT','pt_thanh_toan','danh_sach','ds'),
                             ('CDMU','mau_in_quay','danh_sach','het')]:
        m=nhap_mod(mod)
        with _world([cell],scope=list(cua_doc())),patch.object(m,'cfg_o',return_value='{cấu hình thử hỏng'),patch.object(frappe,'get_all',return_value=[]),patch.object(frappe,'log_error') as log,patch.object(frappe,'get_traceback',return_value='Lỗi giả',create=True):
            args={'ma':''} if cell=='BGDB' else {}
            result=getattr(m,fn)(**args);assert result['chi_doc']==1
            assert log.call_count==0,(cell,'Không ghi Error Log khi chỉ đọc')
            if cell=='CDMI':assert 'tem_40x30' not in json.dumps(result)
            getattr(m,reader)();assert log.call_count==1,(cell,'Giữ ghi lỗi của luồng cũ')


@ca('B2b4 xem thử: không mở dữ liệu hay thực thi; lõi và lịch hạng giữ đường cũ')
@cua_ban()
def xem_thu():
    cases=[('diem_han','het_han','CDHT',{},'chay_that',1),
           ('khach_hang','xet_lai','CDHT',{},'ap',1),
           ('sepay','nap_bu','CDSE',{},'that',1),
           ('hddt_cho_xuat','xu_ly_ngay_cu','CDCN',{'ngay':'2026-12-01'},'chay_thu',0)]
    snapshot=json.loads(Path(__file__).with_name('mau_b2b4_2.json').read_text())
    for mod,fn,cell,args,flag,value in cases:
        m=nhap_mod(mod);f=getattr(m,fn)
        # Thân lõi giữ nguyên từng câu, kể cả kiểm vai và thứ tự truy vấn cũ.
        def body(source,name):
            n=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name==name)
            rows=n.body
            if isinstance(rows[0],ast.Expr) and isinstance(rows[0].value,ast.Constant) and isinstance(rows[0].value.value,str):rows=rows[1:]
            return [ast.dump(r) for r in rows]
        assert body(Path(m.__file__).read_text(),'_doc_'+fn)==body(snapshot[mod][fn],fn)
        for scope in ([],CU_12):
            with _world(scope=scope):assert bi_chan(f,**args)==bi_chan(getattr(nen_cu(m),fn),**args)
            with _world(scope=scope),patch.object(m,'_doc_'+fn,return_value={'dong':[{'ten':'Dòng thử'}]}) as core:
                assert f(**args)['dong'];assert core.call_count==1
        with _world([cell],scope=list(cua_doc())),patch.object(frappe,'get_all',side_effect=AssertionError('Đọc trước vai')),patch.object(frappe,'get_doc',side_effect=AssertionError('Đọc trước vai')):
            bi_chan(f,**args);bi_chan(f,**dict(args,**{flag:value}))
        with _world(scope=list(cua_doc())),patch.object(m,'_doc_'+fn,return_value={'ok':1}) as core:
            assert f(**dict(args,**{flag:value}))=={'ok':1}
            assert core.call_count==1  # Chỉ cửa xem thử bị thu, không gác thực thi.
    from vagabond import khach_hang,diem_han
    with _world(scope=['CDHT']),patch.object(khach_hang,'_doc_xet_lai',side_effect=[{'tong':1},{'da_ap':1}]) as core:
        khach_hang.xet_lai_tu_dong();assert core.call_args_list[0].kwargs=={'ap':0,'so_khach':1};assert core.call_args_list[1].kwargs=={'ap':1,'so_khach':1}
    with _world(scope=['CDHT']),patch.object(diem_han,'_cd',return_value={'cach':'Cuon'}),patch.object(frappe,'set_user',create=True),patch.object(diem_han,'_doc_het_han',return_value={}) as core:
        diem_han.het_han_tu_dong();core.assert_called_once_with(chay_that=1)
