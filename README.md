# 코스 플랜 (1인용)

코스어 한 명이 자기 촬영 플랜·준비물·비용을 관리하는 페이지. 지금 있는 2인용(cosplan)과 저장소, Firebase 프로젝트, 클라이언트 ID를 모두 따로 쓴다.
`config.js`가 비어 있으면 로그인 없이 '둘러보기'로 열린다. 설정한 뒤에도 주소 끝에 `?demo`를 붙이면 둘러보기가 된다.

## 설치 순서

1. **GitHub**: 새 공개 저장소를 만들고 이 폴더의 파일을 모두 올린다. Settings > Pages에서 `main` 브랜치를 게시한다.
2. **Firebase 프로젝트**: 새 프로젝트를 만들고 웹 앱을 추가한다. 나온 `firebaseConfig` 값을 `config.js`에 넣는다.
3. **로그인**: Authentication > 로그인 방법에서 Google을 켠다. 설정 > 승인된 도메인에 `pabaek.github.io`를 추가한다.
4. **Firestore**: 데이터베이스를 서울(asia-northeast3)에 프로덕션 모드로 만든다. 규칙 탭에 `firestore.rules` 내용을 붙여 넣고 게시한다.
5. **시험 명단**: Firestore에 `beta` 컬렉션을 만들고, 문서 ID를 쓸 사람의 구글 이메일(소문자)로 추가한다. 필드는 아무거나 하나(예: `ok: true`). 본인 이메일도 넣어야 한다.
6. **드라이브**: 같은 프로젝트의 Google Cloud 콘솔에서 Google Drive API를 켠다. OAuth 동의 화면의 범위에 `drive.file`을, 테스트 상태라면 테스트 사용자도 추가한다. 사용자 인증 정보의 Web client에서 승인된 JavaScript 원본에 `https://pabaek.github.io`를 넣고, 클라이언트 ID를 `config.js`의 `googleClientId`에 넣는다.

## 기능 켜기 (config.js의 features)

콘솔 설정이 필요한 기능은 꺼진 채로 들어 있다. 설정을 마친 뒤 `true`로 바꿔 올린다.

- `share` 레퍼런스 링크 공유: `firestore.rules`를 Firestore 규칙 탭에 게시
- `calendar` 내 구글 일정: 같은 프로젝트에서 Google Calendar API를 켜고, 데이터 액세스에 `calendar.calendarlist.readonly`, `calendar.events.readonly`, `calendar.app.created` 추가. 앞의 둘은 민감한 범위라 앱 확인 전에는 '확인되지 않은 앱' 경고가 나오고 100명까지만 허용할 수 있다
- `redirectLogin` 폰·설치한 앱에서 팝업 없이 로그인: Web client의 승인된 리디렉션 URI에 `https://pabaek.github.io/cosplan-app/` 추가

## 확인할 것

- 명단에 있는 계정: 로그인, 플랜 추가, 새로고침 뒤 유지, 이미지 올리기와 크게 보기
- 명단에 없는 계정: '초대된 계정만' 안내가 나오는지
- 규칙 시험(콘솔의 규칙 플레이그라운드): 남의 `users/{uid}/plans` 읽기 거부, 명단에 없는 계정의 `users/{uid}` 만들기 거부

## 파일

- `index.html` 페이지 전체
- `config.js` 설정값
- `calendar-data.json` 공휴일·행사 자료. 이 파일만 바꾸면 모두의 달력이 갱신된다
- `manifest.webmanifest` · `sw.js` · `icon-*.png` 앱으로 설치, 인터넷 없이 열기. manifest의 `id`는 바꾸지 않는다(바꾸면 다시 설치해야 함)
- `firestore.rules` 권한 규칙 (Firebase 콘솔에 붙여 넣는 용도)
- `privacy.html` 개인정보처리방침
