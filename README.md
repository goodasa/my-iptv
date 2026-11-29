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

### 맥북 M3 — IINA + "My IPTV" 실행 아이콘
주소를 붙여넣을 필요 없이 **아이콘 한 번 클릭**으로 IINA가 플레이리스트를 열고, 창이 **항상 맨 위**에 뜹니다.

```bash
zsh mac/make-launcher.sh        # ~/Applications/My IPTV.app 생성 (all / us / jp 선택 가능)
```
- Spotlight(⌘+Space)에서 "My IPTV" 검색 → 실행. Finder의 ~/Applications 에서 Dock으로 끌어다 두면 더 편합니다.
- 채널 넘기기: 재생 중 IINA 플레이리스트 패널에서 고르거나 다음/이전 항목으로 이동.
- 맨 위 고정을 끄고 싶을 땐 IINA 메뉴/컨트롤바의 "Float on Top"을 토글하세요.
- 일본 민방 4개(NTV·아사히·후지·도쿄)는 Referer 헤더가 필요한데 IINA는 m3u 안의 설정을 무시합니다.
  실행 아이콘이 `--mpv-referrer`로 대신 넣어주므로, **IINA에서 URL을 직접 열면 이 4개는 안 나옵니다.**

### 갤럭시 폴드3 — VLC (Play 스토어, 무료·광고 없음·오픈소스)
1. VLC 실행 → 아래 **더보기(More)** → **새 스트림(New stream)**
2. "전체 20개" 주소 붙여넣기 → 재생
3. 한 번 넣은 주소는 같은 화면의 **최근 스트림 기록**에 남으니, 다음부터는 그걸 누르면 됩니다.
4. 재생 화면의 **재생목록 아이콘**에서 채널(20개)을 골라 넘깁니다.

> VLC는 채널 로고·편성표 같은 "TV 앱" 화면은 없고, 재생목록 형태입니다.
> 일본 민방 4개가 VLC에서 안 나오면(Referer 미적용) 알려주세요.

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
