// Ca nạp lẻ màn: chế độ chưa hiệu lực như main.
module.exports = g => Object.assign(g, {qvHieuLuc:()=>false,qvChan:()=>false,qvLoi:()=>false,qvCo:(ma,cu)=>cu,qvGhi:()=>true});
// v1343: nút Xem các lần thử ở phiếu Món thử hỏi quyền ô Món đang thử; ca nạp lẻ màn không có trang chủ.
var gan = module.exports;
module.exports = g => { if (!g.tcCo) g.tcCo = () => true; return gan(g); };
