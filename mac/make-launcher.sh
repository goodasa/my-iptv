#!/bin/zsh
# IINA로 내 IPTV 플레이리스트를 바로 여는 "My IPTV.app"을 ~/Applications 에 만듭니다.
# 사용: zsh mac/make-launcher.sh [all|us|jp]
set -e
LIST=${1:-all}
URL="https://raw.githubusercontent.com/goodasa/my-iptv/main/playlists/${LIST}.m3u"
APP="$HOME/Applications/My IPTV.app"
[[ "$LIST" != all ]] && APP="$HOME/Applications/My IPTV ${(U)LIST}.app"

# --mpv-referrer : 일본 민방(NTV·아사히·후지·도쿄)은 Referer 헤더가 있어야 재생됨 (IINA는 m3u의 EXTVLCOPT를 무시)
# --mpv-ontop    : 창을 항상 맨 위에
CMD="/Applications/IINA.app/Contents/MacOS/iina-cli --no-stdin --mpv-referrer=https://mov3.co/ --mpv-ontop=yes '$URL' >/dev/null 2>&1 &"

rm -rf "$APP"
osacompile -o "$APP" -e "do shell script \"$CMD\""
cp /Applications/IINA.app/Contents/Resources/iina.icns "$APP/Contents/Resources/applet.icns"
codesign --force --deep -s - "$APP" 2>/dev/null
touch "$APP"
echo "만들었습니다: $APP"
