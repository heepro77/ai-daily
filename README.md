# AI 매일 학습

듀오링고처럼 하루 1분씩 매일 배우는 **AI 활용법 15레슨**(3유닛 × 5레슨) + 실전 프롬프트집.

- 배포: https://heepro77.github.io/ai-daily/
- 홈 화면에 추가(PWA) 지원 — 오프라인에서도 열림
- 하단 탭: 학습 · 프롬프트집 · 기록 (아이콘 없는 글자 탭)
- 레슨 진행은 URL 해시 + `popstate` 기반이라 뒤로 가기로 이전 단계 복귀

## 아이콘 재생성

```bash
python3 tools/make_icons.py   # assets/icon-source.png → icons/*.png
```

## 캐시

`sw.js`의 `CACHE` 이름(`ai-daily-v1`)을 올리면 기기에 저장된 옛 버전이 교체됩니다.
