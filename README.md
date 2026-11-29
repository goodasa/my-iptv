# My IPTV

[iptv-org](https://github.com/iptv-org/iptv)에서 **미국 로컬 뉴스·생활 10개 + 일본 방송 10개**만 골라,
하루 두 번(06:00 / 18:00 KST) 자동으로 살아있는지 검사해서 갱신하는 개인 플레이리스트입니다.

## 플레이리스트 주소 (앱에 한 번만 등록)

| 내용 | 주소 |
|---|---|
| 전체 20개 | `https://raw.githubusercontent.com/goodasa/my-iptv/main/playlists/all.m3u` |
| 미국만 | `https://raw.githubusercontent.com/goodasa/my-iptv/main/playlists/us.m3u` |
| 일본만 | `https://raw.githubusercontent.com/goodasa/my-iptv/main/playlists/jp.m3u` |
| Kodi 전용 (전체 20개) | `https://raw.githubusercontent.com/goodasa/my-iptv/main/playlists/kodi.m3u` |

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

### 갤럭시 폴드3 — Kodi (Play 스토어, 무료·광고 없음·오픈소스) ← 추천
VLC는 m3u 안의 Referer 설정을 무시해서 일본 민방 4개(NTV·아사히·후지·도쿄)가 안 나옵니다.
Kodi용 주소(`kodi.m3u`)는 헤더를 주소 안에 직접 넣어두어서 20개 모두 재생됩니다.

**Kodi 전용 주소:** `https://raw.githubusercontent.com/goodasa/my-iptv/main/playlists/kodi.m3u`

1. Play 스토어에서 **Kodi** (XBMC Foundation) 설치 → 실행
2. **애드온(Add-ons)** → **다운로드(Download)** → **PVR 클라이언트** → **PVR IPTV Simple Client** → **설치**
3. 설치된 애드온 → **설정(Configure)** → 일반(General)
   - 위치(Location): **원격 경로(Remote path)**
   - M3U 플레이리스트 URL: 위의 Kodi 전용 주소
4. 확인 → Kodi 재시작 → 메인 메뉴 **TV** → 채널 목록에서 선택
5. 이후로는 Kodi → TV만 누르면 됩니다. 플레이리스트는 Kodi가 시작할 때 자동으로 새로 받아옵니다.

### 폴드3 대안 — mpv (가벼운 플레이어, 맥의 IINA와 같은 엔진)
1. Play 스토어에서 **mpv** (mpv-android) 설치
2. 설정 → 고급(Advanced) → **mpv.conf 편집** → `referrer=https://mov3.co/` 한 줄 입력
3. 메뉴의 **URL 열기** → "전체 20개" 주소(all.m3u)

### 폴드3 — VLC
일본 민방 4개를 뺀 16개는 VLC에서도 잘 나옵니다. 더보기 → 새 스트림 → all.m3u 주소.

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
