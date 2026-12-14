# 새 리눅스 서버에서 가장 먼저 할 일

**Ubuntu Server LTS · RHEL 9 계열** | 초기 설정 체크리스트

서버를 인수한 관리자가 서비스 개통 전에 확인할 항목입니다. SSH는 터미널에서 원격으로 접속하는 방식입니다. SSH 설정을 바꾸기 전에는 **SSH가 끊겨도 로그인할 수 있는 관리 콘솔**부터 확인하세요.

[비공개 점검 기록 양식](CHECKLIST.md)을 저장소 밖의 접근 제한된 위치에 복사해 서버마다 한 부씩 작성하세요. 명령 출력에는 계정명과 내부 주소가 포함될 수 있습니다. 공개 이슈에는 원본 로그나 작성한 기록을 올리지 마세요.

## 1. 접속이 끊겨도 돌아올 수 있는가

- [ ] 작업 대상과 담당자, 변경 승인 범위, 작업 시간과 원복 시한을 대조합니다.
- [ ] 클라우드 직렬 콘솔, 가상화 관리 콘솔 또는 현장 콘솔에서 실제로 로그인할 수 있는지 확인합니다. 접속 경로가 하나뿐이면 원격 접속 설정 변경을 보류합니다.
- [ ] 현재 SSH 연결을 **세션 A**로 유지합니다. 변경 전 설정 파일과 추가 설정 조각, 방화벽 정책을 비공개로 보관합니다. 원복 담당자와 복구 방법을 정합니다.
- [ ] 아래 명령을 대상 서버에서 하나씩 실행합니다. `sudo`는 허가받은 계정만 사용하세요. 명령 또는 권한이 없으면 ‘미확인’으로 기록합니다.

```bash
cat /etc/os-release
hostnamectl
uname -r
id
sudo -l
systemctl --failed --no-pager
```

배포판과 버전, 호스트 이름, 실행 중인 커널, 계정 권한이 인수 문서와 일치하는지 확인합니다. 예상하지 못한 관리자 권한이나 실패한 서비스는 원인을 확인할 때까지 남겨 둡니다.

## 2. SSH와 관리자 계정

- [ ] 개인별 운영 계정과 승인된 키가 준비됐는지 확인합니다. 최초 접속 시 호스트 키 지문을 관리 콘솔 등 독립된 경로와 대조합니다.
- [ ] 서버에서 설정 문법을 검사하고 실제 적용될 기본값을 확인합니다. `sshd -t`가 실패하면 변경을 적용하지 마세요. `sshd -T`의 기본 출력은 사용자·주소별 `Match` 조건을 모두 반영하지 않습니다.
- [ ] Ubuntu에서는 `ssh.service`와 환경에 따라 `ssh.socket`도 확인합니다. RHEL 9에서는 `sshd.service`를 확인하세요. 활성화 방식에 따라 서비스 하나의 상태만으로 수신 여부를 판단하기 어렵습니다.

```bash
sudo sshd -t
sudo sshd -T | grep -E '^(port|permitrootlogin|passwordauthentication|pubkeyauthentication|kbdinteractiveauthentication) '
systemctl list-units --all 'ssh*' --no-pager
```

**접속 시험** · 관리용 PC의 다른 터미널에서 기존 연결을 공유하지 않는 **세션 B**를 엽니다. 아래는 예시입니다. 계정과 호스트, 필요하면 포트를 승인된 실제 값으로 바꾸세요.

```bash
ssh -o ControlPath=none admin@server.example.invalid
```

- [ ] B에서 `id`와 `sudo -l`로 계정과 필요한 권한을 확인합니다. 새 키로 접속할 수 있는지 확인하기 전에는 기존 인증 수단을 제거하지 않습니다.
- [ ] 승인된 SSH 또는 방화벽 변경을 한 종류씩 적용한 뒤 매번 **새 연결**로 재시험합니다. 이미 열려 있던 터미널에서 입력이 되는 것만으로 통과 처리하지 않습니다.
- [ ] 새 연결이 실패하면 추가 변경을 멈춥니다. A 또는 콘솔에서 직전 설정과 규칙을 복원하고 SSH 문법 검사 후 운영 절차에 따라 다시 적용합니다. 새 연결과 권한이 정상임을 확인하고 A를 닫습니다.

참고 문서 · [Ubuntu OpenSSH](https://ubuntu.com/server/docs/how-to/security/openssh-server/) · [OpenSSH 서버 검사 옵션](https://man.openbsd.org/sshd) · [클라이언트 연결 공유 설정](https://man.openbsd.org/ssh_config)

## 3. 네트워크와 방화벽

```bash
ip -brief address
ip route show
ip -6 route show
sudo ss -lntup
```

- [ ] 기본 경로, IPv4·IPv6 주소와 이름 해석이 설계와 같은지 확인합니다. 로컬 수신 목록을 승인된 서비스와 대조하고 불필요한 항목은 담당자에게 확인합니다.
- [ ] 관리망에서 접속 가능한 경로를 먼저 확인합니다. 호스트 방화벽과 클라우드 보안 그룹, 상위 방화벽을 각각 확인하세요. 호스트 상태만으로 외부 접근 가능 여부를 단정하지 않습니다.

**Ubuntu LTS** · UFW를 사용하는 경우 정책과 허용 범위를 확인합니다. AppArmor는 프로그램별 접근 제한 상태를 확인합니다.

```bash
sudo ufw status verbose
sudo aa-status
```

**RHEL 9 계열** · firewalld를 사용하는 경우 실제 인터페이스의 영역과 실행 중인 규칙, 재시작 후 남을 영구 규칙을 대조합니다. SELinux 동작 모드가 승인 기준과 일치하는지 확인합니다.

```bash
sudo firewall-cmd --get-active-zones
sudo firewall-cmd --list-all-zones
sudo firewall-cmd --permanent --list-all-zones
getenforce
```

방화벽 도구가 비활성이면 실제 관리 주체를 확인하세요. 여러 관리 도구를 동시에 켜거나 장애 원인 확인 없이 보안 통제를 끄지 마세요.

참고 문서 · [Ubuntu UFW](https://ubuntu.com/server/docs/how-to/security/firewalls/) · [AppArmor](https://ubuntu.com/server/docs/how-to/security/apparmor/) · [RHEL 방화벽](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html-single/configuring_firewalls_and_packet_filters/index) · [SELinux](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html-single/using_selinux/index)

## 4. 보안 패치와 재시작 계획

- [ ] 배포판 지원 기간과 패키지 저장소, 폐쇄망 미러의 마지막 동기화 시각을 확인합니다. 조회 결과가 비어 있어도 정보가 오래됐거나 저장소 접근이 실패했다면 ‘미확인’입니다.

**Ubuntu LTS** · 아래 목록에는 일반 업데이트도 포함됩니다. 보안 공지 및 자동 업데이트 기록과 함께 검토하세요. 목록은 현재 로컬 패키지 색인을 사용합니다.

```bash
apt list --upgradable
systemctl list-timers --all 'apt-*' --no-pager
sudo journalctl -u unattended-upgrades -n 20 --no-pager
```

**RHEL 9 계열** · 패키지 저장소와 보안 공지 제공 여부를 확인합니다. 아래 조회는 저장소에 접속해 캐시를 갱신할 수 있습니다. 호환 배포판은 제공하는 공지와 등록 방식이 다를 수 있습니다.

```bash
dnf repolist
dnf updateinfo list updates security
```

- [ ] 보안 패치 적용 담당자와 재부팅 가능 시간을 정합니다. 재부팅은 기존 SSH 연결을 끊으므로 별도 승인과 콘솔을 확보한 뒤 진행하세요. 적용 후 커널·미적용 패치·실패한 서비스·새 SSH 연결·업무 기능을 다시 확인합니다.

참고 문서 · [Ubuntu 자동 업데이트](https://ubuntu.com/server/docs/how-to/software/automatic-updates/) · [RHEL 보안 업데이트](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html-single/managing_and_monitoring_security_updates/index)

## 5. 시간, 저장 공간 및 로그

- [ ] 시간대와 동기화 상태를 확인합니다. Ubuntu는 설치 버전에 따라 시간 동기화 서비스가 다릅니다. RHEL 9 등 chrony를 쓰는 서버는 아래 두 번째 묶음에서 선택된 시간 원본과 오차도 확인합니다.

```bash
timedatectl status
systemctl list-units --all 'chrony*' 'systemd-timesyncd*' --no-pager
```

```bash
chronyc tracking
chronyc sources -v
```

- [ ] 데이터 볼륨이 약정한 위치에 실제로 연결되어 있고 재부팅 시에도 유지되는지 확인합니다. 루트와 로그 경로의 여유 공간, 파일 개수 한도인 inode 사용률도 점검합니다. 데이터 볼륨이 빠져 있다면 쓰기 작업을 보류합니다.
- [ ] 부팅 이후 오류, 로그 저장 용량, 보관 기간과 중앙 로그 수신 여부를 확인합니다. 권한 부족으로 일부 로그만 보이는 경우 결과를 확정하지 마세요.

```bash
lsblk -f
findmnt --real
findmnt --verify
df -hT
df -i
sudo journalctl -b -p err -n 30 --no-pager
sudo journalctl --disk-usage
```

참고 문서 · [Ubuntu 시간 동기화](https://ubuntu.com/server/docs/how-to/networking/chrony-client/) · [RHEL 기본 시스템 설정](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html-single/configuring_basic_system_settings/index)

## 6. 복원 시험과 인수인계

- [ ] 설정·업무 데이터·데이터베이스의 백업 대상, 보관 위치, 암호화 키 관리 책임자와 보존 기간을 점검합니다. 허용 가능한 데이터 손실 시간과 복구 목표 시간을 합의합니다.
- [ ] **격리된 별도 위치**에 표본을 복원합니다. 원본을 덮어쓰지 말고 파일 무결성, 소유권·권한 및 응용 프로그램에서 읽을 수 있는지 확인합니다. 복구 소요 시간과 복원 시점을 기록합니다.
- [ ] 모니터링의 최근 수집 시각과 시험 알림 수신을 확인합니다. 미해결 항목마다 담당자와 기한을 남기고 서비스 책임자가 인수 여부를 결정합니다.
- [ ] 콘솔 복구, 관리자 재접속, 필수 볼륨, 복원 시험 중 미확인 항목은 자동으로 통과 처리하지 않습니다. 보류 또는 예외 승인을 [점검 기록](CHECKLIST.md)에 남깁니다.
