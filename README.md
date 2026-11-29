# My IPTV

[iptv-org](https://github.com/iptv-org/iptv)에서 **미국 로컬 뉴스·생활 10개 + 일본 방송 10개**만 골라,
하루 두 번(06:00 / 18:00 KST) 자동으로 살아있는지 검사해서 갱신하는 개인 플레이리스트입니다.

## 플레이리스트 주소 (앱에 한 번만 등록)

| 내용 | 주소 |
|---|---|
| 전체 20개 | `https://raw.githubusercontent.com/goodasa/my-iptv/main/playlists/all.m3u` |
| 미국만 | `https://raw.githubusercontent.com/goodasa/my-iptv/main/playlists/us.m3u` |
| 일본만 | `https://raw.githubusercontent.com/goodasa/my-iptv/main/playlists/jp.m3u` |

현재 채널 상태는 [playlists/STATUS.md](playlists/STATUS.md)에서 볼 수 있습니다.

## 기기별 설정

### 갤럭시 폴드3 — OTT Navigator (Play 스토어, 무료)
1. 설치 후 실행 → 설정 → **공급자(Provider) 설정** → **추가** → **플레이리스트(Playlist)**
2. 위의 "전체 20개" 주소 붙여넣기 → 저장
3. 공급자 설정에서 **자동 업데이트**를 켜 두면 끝. 이후엔 앱만 열면 됩니다.

### 맥북 M3 — IPTVnator (무료, 오픈소스)
1. https://github.com/4gray/iptvnator/releases 에서 macOS arm64 `.dmg` 설치
2. **Add playlist → From URL** → "전체 20개" 주소 붙여넣기
3. 다음부터는 앱을 열고 플레이리스트를 누르기만 하면 됩니다.

> 간단히 한 번 보려면 VLC나 IINA에서 "URL 열기"에 같은 주소를 넣어도 됩니다.

## 채널 바꾸기

[channels.json](channels.json)에서 후보를 추가하거나 순서를 바꾸면 됩니다.
- 그룹(section)마다 `quota` 개수만큼, **위에서부터 살아있는 채널**이 담깁니다.
- 담긴 채널이 죽으면 바로 아래 예비 채널이 자동으로 들어옵니다.
- 한 번 실패한 채널은 바로 빼지 않고, **2회 연속 실패**하면 뺍니다(깜빡이는 채널 대비).
- 한국에서 막히는 채널은 후보에 `"skip": "이유"`를 붙이면 건너뜁니다 (예: Localish).
- `match`는 iptv-org 스트림 제목(정규식)입니다. https://iptv-org.github.io 에서 제목을 찾을 수 있습니다.

수정 후 GitHub 저장소의 **Actions → Update playlists → Run workflow**를 누르면 바로 반영됩니다.

## 알아둘 점
- 무료 공개 스트림이라 끊김은 생길 수 있습니다. 하루 2회 검사로 죽은 채널은 빠르게 교체됩니다.
- 검사는 GitHub 서버(미국)에서 돌기 때문에, 한국에서만 막히는 채널은 걸러내지 못할 수 있습니다.
  이상하면 맥에서 `python3 build.py`를 직접 돌려 결과를 비교하세요.
- NHK General / YTS / Sakuranbo는 1080i HEVC(약 14Mbps) 고화질이라 와이파이에서 보는 게 좋습니다.
