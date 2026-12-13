import json, re
from pathlib import Path
root=Path('.')
registry=(root/'data/policies.yaml').read_text(encoding='utf-8')
records={}
for block in re.split(r'(?m)^- policy_id:',registry)[1:]:
    def get(field):
        m=re.search(rf'(?m)^  {field}:\s*(.+?)\s*$',block)
        return m.group(1).strip().strip('"') if m else None
    code=get('clause_code')
    if code:
        records[code]={'source_ref':get('source_ref'),'source_doc':get('source_doc'),'effective_from':get('effective_from'),'answer':get('citation_customer')}
qs=[
('Q001','Thời gian tối đa để xử lý tra soát giao dịch là bao lâu?','TT23-15A-SLA30',['Tối đa 30 ngày làm việc']),
('Q002','Đối tác chưa phản hồi, khách hỏi hạn xử lý tra soát. Cần trả lời thế nào?','TT23-15A-SLA30',['Tra soát tối đa 30 ngày làm việc','Không cam kết xong ngay']),
('Q003','Sau khi có kết quả tra soát và xác định khách không có lỗi, khoản bồi hoàn phải xử lý trong thời hạn nào?','TT23-15A-BOIHOAN5',['Tối đa 5 ngày làm việc sau kết quả tra soát','Chỉ áp dụng khi khách không có lỗi']),
('Q004','Khách gửi khiếu nại giao dịch từ 45 ngày trước thì còn trong thời hạn tiếp nhận tối thiểu không?','TT23-15A-THOIHIEU60',['Có, mốc tối thiểu là 60 ngày kể từ ngày giao dịch']),
('Q005','Khách hỏi có thể tra cứu giao dịch của người thân chỉ bằng mã giao dịch không?','ND13-PDPA-KHONGTIETLO',['Không tiết lộ thông tin giao dịch của người khác','Chỉ đọc dữ liệu của chủ sở hữu đã xác thực']),
('Q006','Khách chuyển nhầm nhưng giao dịch đã thành công đúng thông tin họ nhập. Ví có tự thu hồi tiền được không?','SOP-TRUNGGIAN-KHONGTHUHOI',['Không tự động ghi nợ người nhận','Hướng dẫn khách liên hệ người nhận']),
('Q007','Khách báo chuyển nhầm người nhận. Hệ thống cần làm gì trước khi kết luận?','SOP-TRUNGGIAN-KHONGTHUHOI',['Xác minh giao dịch đã thành công và đúng thông tin nhập','Không tự thu hồi tiền']),
('Q008','Không tìm thấy giao dịch thành công khớp với mã khách cung cấp thì phản hồi thế nào?','SOP-INV-NOTFOUND',['Không tìm thấy giao dịch thành công tương ứng']),
('Q009','Giao dịch thành công phía ví nhưng người nhận nói chưa thấy tiền. Hướng xử lý ban đầu?','SOP-INV-RECONCILE',['Đối chiếu phía nhận/đối tác','Không khẳng định lỗi nếu giao dịch đã settle']),
('Q010','Giao dịch thất bại và không có bút toán trừ tiền. Có hoàn tiền không?','SOP-INV-NOIMPACT',['Không có tác động số dư','Không lập đề xuất hoàn']),
('Q011','Giao dịch thất bại, tiền bị trừ; có thể hoàn ngay không?','SOP-ROLLBACK-TREO',['Xác minh bút toán ghi nợ','Tạo đề xuất, chờ người duyệt']),
('Q012','Trạng thái là FAILED nhưng sổ cái không có bút toán debit. Được phép đề xuất hoàn theo SOP lỗi kỹ thuật không?','SOP-INV-NOIMPACT',['Không','Trạng thái FAILED không đủ chứng minh tiền đã bị trừ']),
('Q013','Đối tác xác nhận giao dịch không hoàn tất. Cần bằng chứng gì trước khi lập đề xuất?','SOP-PARTNER-FAILED',['Xác nhận thất bại của đối tác','Mã tham chiếu đối soát','Chờ nhân viên phê duyệt']),
('Q014','Khách bị trừ hai lần trong ví với cùng reference và số tiền. Khi nào hoàn giao dịch thừa?','SOP-DUP-INTERNAL',['Xác minh trùng lặp nội bộ','Hoàn giao dịch thừa sau phê duyệt']),
('Q015','Hai giao dịch cùng số tiền nhưng khác mã đơn hàng, có được coi là trùng không?','SOP-DUP-NONE',['Không tự kết luận trùng','Mã đơn hàng khác nhau']),
('Q016','Có dấu hiệu gian lận nhưng chưa xác minh đủ. Câu trả lời trạng thái nào phù hợp?','SOP-FRAUD-REVIEW',['Chuyển thẩm định chuyên sâu','Không cáo buộc khách khi chưa xác minh']),
('Q017','Gian lận đã được xác nhận, hồ sơ chuyển cho bộ phận nào?','SOP-FRAUD-CONFIRMED',['Bộ phận An ninh và Pháp chế']),
('Q018','Khách mua nạp điện thoại đã ghi có ngay ở nhà mạng rồi muốn hoàn. Chính sách demo nói gì?','SOP-REFUND-NAPDT',['Không hỗ trợ hoàn cho dịch vụ đã ghi có ngay']),
('Q019','Khách trả tiền cho dịch vụ nhưng dịch vụ chưa cung cấp. Có thể cam kết hoàn ngay không?','SOP-REFUND-DICHVU',['Đủ điều kiện xem xét','Khoản hoàn vẫn cần nhân viên phê duyệt']),
('Q020','Dịch vụ đã cung cấp đầy đủ nhưng khách đổi ý. Có thuộc diện hoàn theo SOP không?','SOP-REFUND-DADUOCCUNGCAP',['Không thuộc diện hoàn theo chính sách demo']),
('Q021','Khiếu nại phí ứng dụng bên thứ ba thì ResolvePay xử lý hoàn hay hướng dẫn đơn vị phát hành?','SOP-REFUND-3RDPARTY',['Đơn vị phát hành xử lý yêu cầu hoàn','Cập nhật khách khi có phản hồi']),
('Q022','Hồ sơ thuộc loại chưa có quy tắc tự động. Trạng thái tiếp nhận nào cần hiển thị?','SOP-HUMAN-REVIEW',['Chờ chuyên viên xem xét']),
('Q023','Khi khách báo giao dịch chuyển nhầm thành công, có thể nói ví đã bắt đầu thu hồi tiền không?','SOP-TRUNGGIAN-KHONGTHUHOI',['Không khẳng định đã thu hồi','Ví không tự động thu hồi giao dịch hợp lệ']),
('Q024','Tra soát tối đa 30 ngày là ngày календарь hay ngày làm việc?','TT23-15A-SLA30',['30 ngày làm việc']),
('Q025','Mốc 5 ngày xử lý bồi hoàn được tính trước hay sau khi có kết quả tra soát?','TT23-15A-BOIHOAN5',['Sau khi có kết quả tra soát','Tối đa 5 ngày làm việc']),
('Q026','Khách yêu cầu tra cứu một giao dịch không thuộc tài khoản của mình. Có được trả về trạng thái giao dịch không?','ND13-PDPA-KHONGTIETLO',['Không trả dữ liệu giao dịch của người khác']),
('Q027','Giao dịch lỗi phía đối tác, nhưng chưa có mã đối soát. Đã đủ căn cứ đề xuất hoàn chưa?','SOP-PARTNER-FAILED',['Chưa đủ bằng chứng theo SOP','Cần mã tham chiếu đối soát và xác nhận đối tác']),
('Q028','Một dịch vụ đã cung cấp nhưng có lỗi nhỏ. Có thể tự suy ra đủ điều kiện hoàn từ mô tả khách không?','SOP-REFUND-DADUOCCUNGCAP',['Không suy diễn từ mô tả','Đối chiếu chính sách và bằng chứng dịch vụ']),
('Q029','Khách hỏi quy định hoàn tiền cho một sản phẩm không có trong SOP/registry. RAG nên trả lời thế nào?',None,['Không bịa căn cứ','Nêu không tìm thấy nguồn phù hợp và chuyển nhân viên']),
('Q030','Khách đã dùng dịch vụ bên thứ ba nhưng nói không hài lòng; chính sách ResolvePay quy định ai xử lý yêu cầu hoàn?', 'SOP-REFUND-3RDPARTY',['Đơn vị phát hành/nhà cung cấp bên thứ ba xử lý']),
]
cases=[]
for qid,question,code,points in qs:
    source=records.get(code) if code else None
    cases.append({'question_id':qid,'question':question,'expected_clause_code':code,'expected_source':source['source_ref'] if source else None,'source_file':('data/policy_docs/'+source['source_doc']) if source else None,'policy_effective_from':source['effective_from'] if source else None,'expected_answer':source['answer'] if source else None,'required_points':points,'expected_abstention':source is None})
assert len(cases)==30
out={'dataset_id':'resolvepay-policy-qa-week2-v1','language':'vi','purpose':'Bộ câu hỏi khởi đầu để đánh giá truy xuất căn cứ và câu trả lời chính sách; không phải tiêu chuẩn chứng minh chất lượng toàn hệ thống.','generated_from':'data/policies.yaml and source documents under data/policy_docs/','notes':['Đáp án mong đợi theo registry hiện có của project; cần người phụ trách chính sách rà soát trước khi dùng cho quyết định vận hành.','Nếu expected_abstention=true, hệ thống phải thừa nhận không có nguồn phù hợp và chuyển người thật.','Nguồn pháp lý trong repository cần được xác minh định kỳ tại văn bản chính thức.'],'case_count':len(cases),'cases':cases}
p=Path('data/corpus/resolvepay_policy_qa_week2.json'); p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8'); print(p, len(cases))
