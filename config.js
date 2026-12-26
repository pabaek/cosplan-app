// 코스 플랜 설정 — 값을 채우기 전에는 로그인 없는 '둘러보기'로 열립니다.
// Firebase 콘솔 > 프로젝트 설정 > 내 앱(웹)의 firebaseConfig 값을 그대로 넣으세요.
// (공개돼도 되는 값입니다. 실제 접근은 firestore.rules가 막습니다.)
window.COSPLAN = {
  firebase: {
    apiKey: "AIzaSyBo3US8LCzczqCAqLnr907SDuagJA_vDJE",
    authDomain: "cosplan-app-3cd59.firebaseapp.com",
    projectId: "cosplan-app-3cd59",
    storageBucket: "cosplan-app-3cd59.firebasestorage.app",
    messagingSenderId: "60054631574",
    appId: "1:60054631574:web:6befb26198d55d970afeb7"
  },
  // Google Cloud 콘솔 > 사용자 인증 정보 > "Web client (auto created by Google Service)"의 클라이언트 ID
  googleClientId: "60054631574-ouuuqfgq93ee10es6h4qrhd6odoe2ll4.apps.googleusercontent.com",
  // 콘솔 설정이 끝난 기능만 true (README의 '기능 켜기' 참고). false면 버튼이 보이지 않습니다.
  features: {
    share: true,          // 레퍼런스·촬영 안내 카드 링크 공유: firestore.rules 게시 완료
    calendar: true,       // 내 구글 일정: Calendar API·권한 등록 완료 (초기 100명 상한 운영)
    redirectLogin: true   // 폰 로그인을 팝업 없이: 승인된 리디렉션 URI 등록 완료
  }
};
