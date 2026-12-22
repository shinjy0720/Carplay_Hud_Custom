**한국어** · [English](README.en.md)

# Carplay_Hud_Custom — CarPlay HUD 고급설정 MINI용 커스텀

MINI Custom App Installer 의 **CarPlay HUD 탭 → 'MINI용 커스텀'** 릴리스를 만드는 레포입니다(2026-12-16 설치 앱 레포에서 분리).
st1ng/bugfinderx nbtevo-carplay-advanced 1.6.x 소스에 MINI 패치 체인을 입혀 직접 빌드합니다.
Wide View 그림을 원하면 [Carplay-Hud-Wide-View](https://github.com/shinjy0720/Carplay-Hud-Wide-View) 를 쓰세요.

| 경로 | 내용 |
|---|---|
| `patch/` | MINI 패치 체인(hud_*.py, mini_menu.py, ko_texts.py, menu_location.py, ko_aa_texts.py …) |
| `upstream/` | 업스트림 소스 zip(nbtevo-carplay-advanced-1.6.x) |
| `release-notes/` | 릴리스 설명(`v<버전>.md`) |
| `.github/workflows/build-hud-release.yml` | 빌드·릴리스(수동 실행, 버전 입력) → 태그 `v<버전>`, `mini-hud-payload-V<버전>.zip` |
| `.github/workflows/release-notes.yml` | 릴리스 설명 다시 적용 |

## 빌드 구조
워크플로는 **MINI-Custom-App-Installer 를 바탕으로 체크아웃**(공용 도구: tools/qa·usb·adas 카메라 DB·art_pf·hudfont, third_party)하고,
이 레포의 `patch/`·`upstream/`·`release-notes/` 와 **AA_HUD_CUSTOM 의 `tools/nbt-aahud`**(HUD 기본값 `aahud-defaults` 공용)를 그 위에 덮어
예전과 같은 경로에서 그대로 빌드합니다.

## 이 레포를 쓰는 곳
- **AA_HUD_CUSTOM**(AA HUD 고급설정 MINI용 커스텀): 같은 패치 체인으로 그림(`apply-hud-patches.sh` 가 이 레포의 build-hud-release.yml 을 읽음)
- MINI-Custom-App-Installer 의 EntryNav2 HUD(en2hud), 재포장 워크플로, CarPlay HUD Wide View 0.1.x, EntryNav2 Wide View
- 규칙: CP(이 레포)와 AA(AA_HUD_CUSTOM)는 같이 고치고 같이 릴리스합니다.

플러그인 라이선스: PolyForm Noncommercial 1.0.0(비매품).
