# SDN Load Balancing – Ryu, Mininet và OpenFlow

## 1. Giới thiệu

Dự án xây dựng hệ thống cân bằng tải cho cụm Web Server trên mạng
Software-Defined Networking (SDN).

Hệ thống sử dụng:
- Mininet: giả lập mạng.
- Open vSwitch (OVS): switch hỗ trợ OpenFlow.
- Ryu: SDN Controller.
- Nginx: Web Server.
- ApacheBench (ab), iperf: công cụ kiểm thử.

Ba thuật toán cân bằng tải được triển khai:
- Round Robin (RR).
- Weighted Round Robin (WRR).
- Least Connections (LC).

Mục tiêu là đánh giá cách các thuật toán phân phối request đến ba Web Server
trong điều kiện tài nguyên đồng đều và tài nguyên không đồng đều.

## 2. Kiến trúc hệ thống

Topology gồm 5 host và 1 switch:

| Thành phần | Địa chỉ IP | Vai trò |
|---|---|---|
| h1 | 10.0.0.1 | Client 1 |
| h2 | 10.0.0.2 | Web Server 1 |
| h3 | 10.0.0.3 | Web Server 2 |
| h4 | 10.0.0.4 | Web Server 3 |
| h5 | 10.0.0.5 | Client 2 |
| VIP | 10.0.0.100 | Địa chỉ dịch vụ ảo |

Các Web Server chạy Nginx trên cổng TCP 80.

Client truy cập dịch vụ thông qua địa chỉ VIP:

    http://10.0.0.100/

Ryu Controller xử lý yêu cầu, lựa chọn backend và cài đặt các luật
OpenFlow để chuyển tiếp lưu lượng qua switch.

## 3. Cấu trúc thư mục

    sdn-load-balancer/
    ├── algorithms/
    │   └── .gitkeep
    ├── config/
    │   ├── config.py
    │   ├── nginx-h2.conf
    │   ├── nginx-h3.conf
    │   └── nginx-h4.conf
    ├── controller/
    │   ├── __init__.py
    │   ├── l2_switch.py
    │   ├── load_balancer.py
    │   ├── load_balancer_rr.py
    │   ├── load_balancer_wrr.py
    │   └── monitor.py
    ├── experiments/
    │   └── .gitkeep
    ├── results/
    │   ├── BANDWIDTH_K2.txt
    │   ├── LC_K2.txt
    │   ├── RR_K2.txt
    │   ├── SUMMARY_K2.txt
    │   └── WRR_K2.txt
    ├── topology/
    │   ├── __init__.py
    │   └── topology.py
    ├── cleanup.sh
    ├── setup.sh
    ├── start.sh
    ├── stop.sh
    ├── INTERFACE.md
    ├── README.md
    └── .gitignore

## 4. Môi trường triển khai

Môi trường đã sử dụng trong quá trình thực nghiệm:

| Thành phần | Phiên bản / cấu hình |
|---|---|
| Hệ điều hành | Ubuntu trên VMware |
| Mininet | 2.3.0 |
| Open vSwitch | 2.17.12 |
| Ryu | 4.34 |
| Python | 3.10 |
| Web Server | Nginx |

Lưu ý:
- Mininet sử dụng Python hệ thống: /usr/bin/python3.
- Ryu được cài đặt trong virtual environment: ~/ryu-env.
- Các lệnh Mininet được thực hiện trong terminal của Ubuntu hoặc tại
  dấu nhắc mininet> tùy theo hướng dẫn bên dưới.

## 5. Cài đặt và chuẩn bị môi trường

Di chuyển đến thư mục dự án:

    cd ~/sdn-load-balancer

Cấp quyền thực thi cho các script:

    chmod +x setup.sh start.sh stop.sh cleanup.sh

Chạy script thiết lập môi trường:

    ./setup.sh

Kiểm tra các thành phần:

    /usr/bin/python3 --version
    ~/ryu-env/bin/ryu-manager --version
    sudo mn --version
    sudo ovs-vsctl show

Nếu quá trình cài đặt sử dụng apt gặp lỗi DNS hoặc không có kết nối mạng,
cần kiểm tra kết nối mạng của Ubuntu VM và VMware trước khi chạy lại setup.sh.

## 6. Cấu hình tài nguyên Web Server

Topology hỗ trợ thay đổi cấu hình tài nguyên thông qua tham số MODE.

### 6.1. Chế độ EQUAL

Ba Web Server được cấu hình tài nguyên tương đương:

| Server | CPU quota mục tiêu | Bandwidth |
|---|---:|---:|
| h2 | 0.8 CPU | 20 Mbps |
| h3 | 0.8 CPU | 20 Mbps |
| h4 | 0.8 CPU | 20 Mbps |

### 6.2. Chế độ K2

Ba Web Server được cấu hình tài nguyên theo tỷ lệ 3:2:1:

| Server | CPU quota mục tiêu | Bandwidth |
|---|---:|---:|
| h2 | 0.6 CPU | 30 Mbps |
| h3 | 0.4 CPU | 20 Mbps |
| h4 | 0.2 CPU | 10 Mbps |

CPU được giới hạn bằng CPULimitedHost.
Băng thông được giới hạn bằng TCLink.

Lưu ý: Giá trị CPU trong topology đã được hiệu chỉnh theo máy ảo có
2 CPU logic để đạt quota mục tiêu như bảng trên.

## 7. Khởi chạy hệ thống

Mở terminal Ubuntu tại thư mục dự án:

    cd ~/sdn-load-balancer

### 7.1. Chạy chế độ EQUAL

    ./start.sh EQUAL

### 7.2. Chạy chế độ K2

    ./start.sh K2

Script start.sh thực hiện:
1. Kiểm tra tiến trình Ryu và Mininet hiện có.
2. Khởi chạy Ryu Controller.
3. Khởi chạy topology Mininet theo chế độ đã chọn.
4. Khởi tạo các Web Server Nginx trong namespace tương ứng.

Khi khởi động thành công, cần thấy các thông báo tương tự:

    [OK] h2: Nginx running at 10.0.0.2:80
    [OK] h3: Nginx running at 10.0.0.3:80
    [OK] h4: Nginx running at 10.0.0.4:80
    All Web Servers are ready!

## 8. Kiểm thử chức năng

Các lệnh trong phần này được nhập tại dấu nhắc mininet>.

### 8.1. Kiểm tra kết nối giữa các host

    mininet> pingall

Kết quả mong đợi:

    *** Results: 0% dropped

### 8.2. Kiểm tra từng Web Server

    mininet> h1 curl -i http://10.0.0.2/
    mininet> h1 curl -i http://10.0.0.3/
    mininet> h1 curl -i http://10.0.0.4/

Các backend cần phản hồi HTTP 200.

### 8.3. Kiểm tra truy cập VIP

    mininet> h1 curl -i http://10.0.0.100/
    mininet> h5 curl -i http://10.0.0.100/

Client cần truy cập được dịch vụ qua VIP và nhận nội dung từ backend.

### 8.4. Kiểm tra phân phối request

Ví dụ gửi 30 request tuần tự tới VIP:

    mininet> h1 sh -c 'for i in $(seq 1 30); do curl -s -H "Connection: close" http://10.0.0.100/; done'

Theo dõi log controller để xác định backend được lựa chọn và số request
được chuyển tới từng Web Server.

## 9. Kiểm thử tài nguyên và hiệu năng

### 9.1. Kiểm tra CPU quota

Trên hệ thống sử dụng cgroup v1, kiểm tra quota của từng host:

    mininet> sh cat /sys/fs/cgroup/cpu,cpuacct/h2/cpu.cfs_quota_us
    mininet> sh cat /sys/fs/cgroup/cpu,cpuacct/h3/cpu.cfs_quota_us
    mininet> sh cat /sys/fs/cgroup/cpu,cpuacct/h4/cpu.cfs_quota_us

CPU quota được tính bằng:

    CPU quota = cpu.cfs_quota_us / cpu.cfs_period_us

### 9.2. Kiểm tra băng thông bằng iperf

    mininet> iperf h1 h2
    mininet> iperf h1 h3
    mininet> iperf h1 h4

Đối chiếu băng thông đo được với cấu hình của chế độ EQUAL hoặc K2.

### 9.3. Benchmark HTTP bằng ApacheBench

Kiểm tra ApacheBench:

    mininet> h1 which ab

Đo hiệu năng từng backend với 1.000 request và 50 kết nối đồng thời:

    mininet> h1 ab -n 1000 -c 50 http://10.0.0.2/
    mininet> h1 ab -n 1000 -c 50 http://10.0.0.3/
    mininet> h1 ab -n 1000 -c 50 http://10.0.0.4/

Các chỉ số cần ghi nhận:
- Complete requests.
- Failed requests.
- Requests per second.
- P50 latency.
- P95 latency.
- P99 latency.

Nên lặp lại phép đo nhiều lần trong cùng điều kiện và sử dụng giá trị
trung bình để hạn chế ảnh hưởng của biến động môi trường máy ảo.

## 10. Kiểm tra Controller và OpenFlow

Log controller được lưu tại:

    logs/controller.log

Xem các dòng log cuối:

    tail -n 50 logs/controller.log

Theo dõi log liên tục:

    tail -f logs/controller.log

Các nội dung cần quan sát:
- Switch kết nối tới Ryu Controller.
- Controller xử lý yêu cầu ARP cho VIP.
- Controller lựa chọn backend.
- Địa chỉ IP/MAC được chuyển đổi phù hợp ở hai chiều.
- Các flow được cài đặt trên switch.
- Flow hết hạn và connection được giải phóng.

Có thể kiểm tra flow trên switch bằng:

    sudo ovs-ofctl -O OpenFlow10 dump-flows s1

Lệnh cần được chạy từ terminal Ubuntu khi topology đang hoạt động.

## 11. Dừng hệ thống

Tại cửa sổ Mininet:

    mininet> exit

Sau khi quay về terminal Ubuntu, dừng controller:

    cd ~/sdn-load-balancer
    ./stop.sh

Nếu còn tài nguyên Mininet sót lại, có thể thực hiện cleanup sau khi
đã dừng topology:

    ./cleanup.sh

Lưu ý:
- Không chạy cleanup khi topology Mininet vẫn đang được sử dụng.
- cleanup có thể tác động đến các môi trường Mininet khác đang chạy.
- Không dừng các container ONOS đang phục vụ môi trường thí nghiệm khác.
- Nếu start.sh báo Ryu Controller đang chạy, kiểm tra controller cũ
  trước khi khởi động lại.

Kiểm tra tiến trình Ryu:

    pgrep -af ryu-manager

## 12. Kết quả thực nghiệm

Các file kết quả được lưu trong thư mục results/:

| File | Nội dung |
|---|---|
| RR_K2.txt | Kết quả thuật toán Round Robin trong K2 |
| WRR_K2.txt | Kết quả thuật toán Weighted Round Robin trong K2 |
| LC_K2.txt | Kết quả thuật toán Least Connections trong K2 |
| SUMMARY_K2.txt | Tổng hợp kết quả K2 |
| BANDWIDTH_K2.txt | Kết quả đo băng thông K2 |

Các kết quả thực nghiệm cần được phân tích trong báo cáo cuối,
bao gồm phân phối request, CPU quota, bandwidth và HTTP response time.

## 13. Hạn chế của thử nghiệm

- Least Connections sử dụng số flow đang hoạt động để xấp xỉ số kết nối.
  Số liệu phụ thuộc vào timeout và cơ chế quản lý flow của controller.
- Benchmark với nội dung HTML tĩnh chưa chắc tạo đủ tải để thể hiện
  khác biệt hiệu năng giữa các cấu hình tài nguyên.
- Kết quả đo trong máy ảo chịu ảnh hưởng của CPU, bộ nhớ và tải nền.
- Không nên kết luận hiệu năng chỉ dựa trên một lần chạy.
- Các kịch bản chưa được thực hiện cần được ghi rõ là hướng thử nghiệm
  hoặc công việc mở rộng, không trình bày như kết quả đã hoàn thành.

## 14. Tổng kết

Dự án triển khai hệ thống cân bằng tải Web Server trên nền tảng SDN
với Ryu Controller, Open vSwitch và Mininet.

Hệ thống sử dụng VIP 10.0.0.100 để cung cấp điểm truy cập chung cho
các client. Ba thuật toán RR, WRR và LC được triển khai để nghiên cứu
cách phân phối lưu lượng tới cụm ba Web Server.

Các phép kiểm tra chức năng, kết nối mạng, cấu hình CPU, băng thông
và benchmark HTTP được sử dụng để đánh giá hoạt động của hệ thống.
