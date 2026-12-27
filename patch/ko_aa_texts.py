#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Android Auto(NBT-AAD) iDrive 메뉴를 한국어로. 재컴파일 없음.

 1) NbtAad_ALL_Texts.zip 에 ko-KR.txt / ko.txt 추가
    - en-US.txt 를 바탕으로 아는 문구만 한국어로 바꾼다. 새 버전에서 생긴 문구는 영어로 남는다
      (NbtAad.xml 이 쓰는 모든 textId 가 모든 언어 파일에 있어야 iDrive 가 플러그인을 받아들이므로, 빠지는 id 가 없게).
    - 새 textId 는 만들지 않는다(iDrive 는 XML 에 선언된 최대 id 보다 큰 id 가 있으면 텍스트 전체를 버림).
    - 다른 언어 파일은 건드리지 않는다. 한국어로 설정된 iDrive 만 이 파일을 읽는다.
 2) (--xml) NbtAad.xml 의 고정 라벨 번역
    - textModel 없이 text 속성이 그대로 화면에 나오는 몇 개만(차량 제조사, 자동, 즐겨찾기 바 숨기기 등).
      이건 언어 설정과 상관없이 항상 한국어로 보인다. 다른 부분은 그대로 두고, 바꾼 뒤 XML 이 정상인지 검사한다.

사용법: python3 ko_aa_texts.py <plugin_dir> [--xml]
"""
import io, os, re, sys, zipfile
import xml.etree.ElementTree as ET

# textId -> 한국어 (공식 en-US.txt 기준, v1.9.125)
KO = {
    # v1.9.133 (2026-12-16): 설정 페이지 재구성으로 생긴 문구
    57: "Android Auto 에서 iDrive 라디오 보기",
    58: "엔터테인먼트 오디오 48 kHz",                                   # v1.9.134
    59: "Android Auto 연결 시 오디오 소스를 블루투스로 자동 전환",     # v1.9.134
    435: "볼륨 막대 모양",                                              # v1.9.134
    436: "라벨 있음 (BMW 스타일)",
    438: "클래식 (AA 스타일)",
    100050: "차량 제조사",                                              # v1.9.134: XML 고정 라벨이 text id 로 옮겨 옴
    100051: "자동",
    100052: "즐겨찾기 바 숨기기",
    100054: "BMW G 시리즈",
    342: "차가 폰을 거부함: 블루투스 오디오를 켜세요(오디오)",
    100001: "롤스로이스 IC High HUD",
    100002: "BMW F 시리즈 6WB HUD",
    100003: "BMW F 시리즈 6WB HUD (NBT 배치)",
    100004: "계기판 지도 프로필",
    100005: "끔",
    100006: "자동",
    100007: "토요타 수프라 (J29)",
    100008: "BMW G30",
    100009: "계기판 패널",
    100010: "곡이 없을 때 요일과 시각",
    100011: "미디어 카드 모양",
    100012: "지도 대신 미디어 카드(계기판 지도 프로필 필요)",
    100013: "간단히",
    100014: "정사각형 앨범아트",
    100015: "연결",
    100016: "오디오",
    100017: "화면 및 조작",
    100018: "계기판 및 HUD",
    100019: "진단",
    100020: "길안내 표시 시점",
    100021: "iDrive 내비처럼(기본)",
    100022: "회전 직전",
    100023: "마지막 1마일",
    100024: "거리와 상관없이",
    100025: "화면 밀도(DPI)",
    100026: "+10 DPI",
    100027: "-10 DPI",
    100028: "+1 DPI",
    100029: "-1 DPI",
    100030: "기본값으로",
    100031: "값 입력",
    100032: "+5 DPI",
    100033: "-5 DPI",
    100034: "컨트롤러 버튼",
    100035: "표준 배치",
    100036: "ID4 배치",
    100037: "전화",
    100038: "미디어",
    100039: "내비게이션",
    100040: "재생 / 일시정지",
    100041: "다음 곡",
    100042: "이전 곡",
    100043: "음성 비서",
    100044: "iDrive 만, Android Auto 는 아님",
    100045: "이 기능에 쓸 컨트롤러 버튼을 누르세요.\\n참고: iDrive 가 먼저 그 버튼의 화면을 연 뒤 이 메뉴로 돌아옵니다.\\nBACK 또는 MENU: 취소",
    100046: "저장했습니다.\\nBACK: 목록으로",
    100047: "지도 대신 온도",
    100048: "온도를 화씨로",
    100049: "내비보다 미디어 카드 먼저",
    100000: "한국어",
    1: "Android Auto",
    2: "Android Auto: 연결 중...",
    10: "Android Auto 시작",
    11: "강제 종료",
    12: "다시 시작",
    13: "연결 중...",
    14: "Android Auto 열기",
    15: "시동 시 자동 시작",
    16: "정보",
    # 17(정보 페이지)은 아래 about() 에서 영어 원문을 줄 단위로 바꾼다(기여자 목록은 원문 그대로 유지)
    18: "USB에 로그 저장",
    19: "MENU 버튼으로 iDrive 열기",
    20: "주행 모드 변경 표시",
    21: "HUD/계기판에 길안내 표시",
    22: "iDrive 경고 표시",
    23: "설정",
    24: "USB로 Android Auto 연결",
    25: "휴대폰 GPS 사용",
    26: "Wi-Fi Direct 네트워크 사용(별도 비밀번호)",
    27: "블루투스 대신 차량 오디오 사용",
    28: "차량 미디어 버튼 기능 복원(베타)",
    29: "방화벽(PF) 규칙 설치",
    30: "방화벽(PF) 규칙 확인",
    31: "방화벽(PF) 규칙 제거",
    32: "규칙 쓰는 중...",
    33: "규칙을 기록했습니다",
    34: "규칙 적용됨",
    35: "규칙 확인 중...",
    36: "규칙 있음",
    37: "규칙 있음, 적용 안 됨",
    38: "규칙 없음",
    39: "규칙 제거 중...",
    40: "규칙을 제거했습니다",
    41: "패킷 필터 꺼짐(이전과 같음)",
    42: "완료, 적용 안 됨 - 로그 확인",
    43: "실패 - 로그 확인",
    44: "CarPlay 호환 모드",
    45: "버전",
    46: "거리와 상관없이 길안내 표시",
    47: "로그 끄기(성능 테스트)",
    48: "안내 음성을 차량 라디오로(BT, 베타)",
    49: "계기판에 노래 제목 표시",
    51: "두 손가락 제스처를 음소거로",
    52: "길안내 음성을 음악에 섞기",
    53: "엔터테인먼트 오디오 소스 끄기",
    54: "iDrive 재시작",
    55: "한 번 더 누르면 iDrive 가 재시작됩니다",
    56: "iDrive 재시작 중...",
    320: "Android Auto",
    321: "휴대폰에 연결 중...",
    322: "연결됨",
    323: "휴대폰을 기다리는 중",
    324: "Android Auto: Wi-Fi Direct 없음, USB를 쓰세요",
    325: "Android Auto: CarPlay 네트워크 없음, Wi-Fi Direct 사용",
    326: "CarPlay Wi-Fi로 휴대폰을 기다리는 중",
    327: "CarPlay 없음: Wi-Fi Direct를 켜세요",
    328: "CarPlay·Wi-Fi Direct 없음: USB를 쓰세요",
    329: "Wi-Fi로 연결됨",
    330: "USB로 연결됨",
    331: "휴대폰에 연결 중...",
    332: "USB로 휴대폰을 기다리는 중",
    333: "대기 중: CarPlay Wi-Fi",
    334: "CarPlay 없음: Wi-Fi Direct를 켜세요",
    335: "Wi-Fi Direct로 휴대폰을 기다리는 중",
    336: "블루투스 연결 없음: 차에서 휴대폰 삭제 후 다시 페어링",
    337: "휴대폰이 Wi-Fi에 없음: 차에서 삭제 후 다시 페어링",
    338: "차량이 휴대폰을 거부함: coding-requirements.md 참고(GitHub)",
    339: "블루투스 기기를 기다리는 중",
    340: "차에서 쓸 수 있는 Wi-Fi 없음: USB를 쓰세요",
    341: "Wi-Fi Direct를 쓸 수 없음: SSID 이름을 직접 설정하세요",
    400: "HUD 프로필",
    404: "토요타 수프라 (J29)",  # v1.9.134: "G Series/Supra" → "Toyota Supra (J29)"
    405: "F 시리즈 (6WA)",
    406: "6WB (아직 지원 안 됨)",
    407: "HUD 확장 문자 사용",
    408: "F 시리즈 (6WA-F15)",
    409: "F 시리즈 (6WA-F30)",
}

# 정보 페이지(17): 영어 원문의 줄을 바꾼다. "\n"(백슬래시+n)이 줄바꿈.
ABOUT_LINES = [
    ("NBT-AAD: native wireless Android Auto", "NBT-AAD: 네이티브 무선 Android Auto"),
    ("Developed by ", "개발: "),
    ("Contributors: ", "기여자: "),
    ("Free of charge. If you paid for it, you were scammed.", "무료 배포 프로그램이며 판매하지 않습니다. 구매하셨다면 공식 배포처에서 무료로 받으실 수 있습니다."),
]

# NbtAad.xml 고정 라벨: (정규식, 바꿀 text) — 각 정규식은 정확히 한 번 맞아야 한다(아니면 원본이 바뀐 것이니 중단)
XML_LABELS = [
    (r'(<checkbox action="248" id="249" model="250" text=")Disable Favorites Bar(")', "즐겨찾기 바 숨기기"),
    # v1.9.134: '차량 제조사' 버튼·화면은 text id(100050, 모델 442)로 옮겨 가 KO 에서 번역
    (r'(<radiobutton action="421" id="462" model="450" text=")Auto(")', "자동"),
    (r'(<label id="172" model="164" text=")RHMI app:(")', "iDrive 앱:"),
]

ZIP_TIME = (2026, 12, 4, 0, 0, 0)


def about(en):
    s = en
    for a, b in ABOUT_LINES:
        s = s.replace(a, b)
    return s


def parse(txt):
    out = {}
    for line in txt.splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            if k.strip().isdigit():
                out[int(k)] = v
    return out


def build_ko(en_txt):
    en = parse(en_txt)
    ko = dict(en)
    left = []
    for k, v in en.items():
        if k == 17:
            ko[k] = about(v)
        elif k in KO:
            ko[k] = KO[k]
        else:
            left.append(k)
    ko[100000] = KO[100000]
    order = [100000] + sorted(k for k in ko if k != 100000)
    body = "".join("%d=%s\n" % (k, ko[k]) for k in order)
    return body, sorted(set(left) - {100000}), len(en)


def patch_texts(plugin):
    path = os.path.join(plugin, "NbtAad_ALL_Texts.zip")
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        data = {n: z.read(n) for n in names}
    if "en-US.txt" not in data:
        raise SystemExit("NbtAad_ALL_Texts.zip 에 en-US.txt 가 없습니다.")
    body, left, total = build_ko(data["en-US.txt"].decode("utf-8"))
    ko = body.encode("utf-8")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for n in names:
            if n in ("ko-KR.txt", "ko.txt"):
                continue
            z.writestr(zipfile.ZipInfo(n, ZIP_TIME), data[n], zipfile.ZIP_DEFLATED)
        for n in ("ko-KR.txt", "ko.txt"):
            z.writestr(zipfile.ZipInfo(n, ZIP_TIME), ko, zipfile.ZIP_DEFLATED)
    with open(path, "wb") as f:
        f.write(buf.getvalue())
    # 검사: 모든 언어 파일이 같은 id 집합인지(공식 test_text_ids 와 같은 조건)
    with zipfile.ZipFile(path) as z:
        sets = {n: set(parse(z.read(n).decode("utf-8"))) for n in z.namelist()}
    ref = sets["en-US.txt"]
    bad = [n for n, s in sets.items() if s != ref]
    if bad:
        raise SystemExit("언어 파일 id 불일치: %s" % ", ".join(bad))
    print("한국어 텍스트 추가: ko-KR.txt, ko.txt (%d개 중 %d개 번역)" % (total - 1, total - 1 - len(left)))
    if left:
        print("  번역 안 된 id(영어로 표시): %s — patch/ko_aa_texts.py 의 KO 에 추가하세요" % left)


def patch_xml(plugin):
    path = os.path.join(plugin, "NbtAad.xml")
    s = open(path, encoding="utf-8", newline="").read()
    done = 0
    for pat, ko in XML_LABELS:
        n = len(re.findall(pat, s))
        if n != 1:
            print("  XML 라벨 건너뜀(원본이 달라짐, %d곳 일치): %s" % (n, pat))
            continue
        s = re.sub(pat, lambda m: m.group(1) + ko + m.group(2), s)
        done += 1
    ET.fromstring(s.encode("utf-8"))   # 깨진 XML 이면 여기서 예외 → 워크플로 실패
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(s)
    print("XML 고정 라벨 번역: %d/%d개" % (done, len(XML_LABELS)))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        raise SystemExit("usage: python3 ko_aa_texts.py <plugin_dir> [--xml]")
    patch_texts(args[0])
    if "--xml" in sys.argv:
        patch_xml(args[0])


if __name__ == "__main__":
    main()
