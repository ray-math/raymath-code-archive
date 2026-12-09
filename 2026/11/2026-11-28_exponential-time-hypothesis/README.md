# 지수시간 가설이 무너지면 P 대 NP도 풀릴까요?

- 영상: [OpenAI가 던진 논문 하나, 어디까지가 진짜이고 어디까지가 착각일까?](https://youtu.be/FrUXSlT9A8s)
- 공개일: 2026-11-28
- 종류: 롱폼, Manim 구간 25개 그룹

## 폴더

`manim-001` ~ `manim-025`는 영상에 나오는 Manim 구간 순서입니다. 각 그룹의 `scenes/`에 장면 코드가 있습니다.

- 대표 장면: `manim-NNN.py` 또는 이름이 붙은 파일(`list-pair-growth-audio.py`, `decision-search-audio.py` 등)
- `audio_parts.py`: 내레이션 길이에 맞춰 동작 시간을 맞추는 보조 코드
- `bulb_part.py`: 3-SAT 퍼즐의 전구(켜짐/꺼짐) 부품
- `tree_part.py`, `exponent_compare.py`, `theorem_content.py`: 해당 그룹에서 함께 쓰는 부품

## 실행 환경

Manim Community Edition 기반입니다. 장면들이 Ray수학의 비공개 작업 도구
(`scene_bootstrap`, `scene_library`, `templates`, `style`, `drawing`)를 불러오므로 이 폴더만으로는 그대로 렌더되지 않습니다.
화면 구성과 애니메이션 기법을 참고하는 용도로 봐 주세요.

## 포함하지 않은 자료

- 전구 아이콘(`bulb_part.py`가 읽는 `assets/bulb/`)은 외부 아이콘을 바탕으로 만든 그림이라 재배포할 수 없어 뺐습니다.
- 내레이션 음성과 타이밍 측정 파일은 포함하지 않았습니다.
