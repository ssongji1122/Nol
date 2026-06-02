# Handoff: NOL Motion Patterns + Audio Visualizer
> Created: 2026-03-25T18:30:00+09:00
> Branch: main
> Worktree: main

## 작업 목표
NOL Festival의 3개 모션 패턴(N-Wave, Vertical, Horizontal)을 레퍼런스 이미지에 맞게 구현하고, 공이 각 패턴 path 내부를 따라 이동하는 애니메이션 추가. 이후 Audio Visualizer(Web Audio API) 통합 예정.

## 완료된 작업
- [x] 테마 프리셋 업데이트 — N-Wave=검은배경(`nwave`테마), Vertical=흰배경(`blue`), Horizontal=흰배경(`teal`)
- [x] Pattern 2 (Vertical) — 캡슐 바, 바닥 페이드아웃 그라디언트, 공이 바 내부에서 바운스
- [x] Pattern 3 (Horizontal) — 가로 캡슐 + 도트 그리드 3행, 공이 캡슐 내부에서 좌우 이동
- [x] Pattern 1 (N-Wave) — **원본 PNG 이미지를 배경으로 사용** (`BBB/NOP_pattern_1.png`)
- [x] 렌더 디스패치 분리: `if nwave / else if horizontal / else (vertical)`
- [x] 패턴 전환 시 테마 자동 전환 (`setMotion` → `setTheme(motionThemeMap[name])`)
- [x] Noise 슬라이더 및 `drawNoise()` 호출 완전 제거
- [x] N-Wave 공: 이미지 픽셀 스캔으로 아래쪽 연한 스트로크 중심선 추출 (R>140, G>155 필터)
- [x] 공 크기 고정 (ballR=18) — 패스 폭 매칭은 보류

## 진행 중인 작업
- [ ] N-Wave 공 경로 미세조정
  - 현재 상태: 보이는 구간(x=0.036~0.393, x=0.536~0.661)은 픽셀 스캔으로 정확. 숨겨진 구간(x=0.40~0.54, 진한 스트로크 뒤)은 추정치.
  - pathLower 좌표 (현재): `nol_motion_v2.html` ~line 953
  - 다음 단계: 브라우저에서 공 이동 확인 후 V-dip 구간 좌표 조정
  - Option B: 공 없는 원본 이미지를 받으면 스트로크 폭 기반 가변 공 크기 구현 가능

## 남은 작업 — Audio Visualizer
Plan: `docs/plans/2026-03-25-nol-audio-visualizer.md` (13 Tasks)

- [ ] Task 1: Mode 토글 UI (Motion / Audio)
- [ ] Task 2: Audio Source 컨트롤 UI (Demo/Mic/File)
- [ ] Task 3: Web Audio API Core — AnalyserNode
- [ ] Task 4: Audio Sources 구현 (Demo oscillator, Mic, File upload)
- [ ] Task 5: Audio Data → Heights 브릿지
- [ ] Task 6-11: 6개 비주얼라이저 함수 (FFT Spectrum, Waveform, Beat Pulse, Spiral, Lavalamp, Particles)
- [ ] Task 12: 통합 렌더 디스패치
- [ ] Task 13: 최종 폴리시

## 정리 필요 (미사용 코드)
- `drawThickZigzagPath()`, `getNWavePath()` — N-Wave가 이미지 배경으로 전환되면서 미사용
- `getBarHeights()` nwave case — 미사용
- 기존 bar glow 관련 코드 일부

## 변경된 파일 목록
| 파일 | 변경 유형 | 설명 |
|------|-----------|------|
| `nol_motion_v2.html` | 대폭 수정 (+408/-68) | 3패턴 드로잉, N-Wave 이미지 배경, 공 애니메이션, 테마 분리, noise 제거 |
| `docs/plans/2026-03-25-nol-motion-patterns.md` | 신규 | Motion Patterns 구현 플랜 |
| `docs/plans/2026-03-25-nol-audio-visualizer.md` | 신규 | Audio Visualizer 구현 플랜 |
| `.claude/launch.json` | 신규 | 로컬 프리뷰 서버 (port 8765) |

## 핵심 결정사항
- **N-Wave: 이미지 배경 사용** — Canvas로 테이퍼링 V자 스트로크 재현 시도했으나, 세그먼트 끊김/꼭짓점 아티팩트 등 품질 이슈로 원본 PNG 배경 + 공 오버레이 방식으로 전환
- **공 크기 고정(18px)** — 스트로크 두 개가 겹치는 영역에서 폭 추출 불가능. 공 없는 이미지 받으면 가변 크기 재시도 가능
- **Audio Visualizer 아키텍처: C방식** — Motion/Audio 모드 토글, heights[] 공유 브릿지 패턴 (드로잉 함수 동일, 데이터 소스만 교체)
- **오디오 소스 전부 지원** — Demo(oscillator) + Mic + File upload
- **비주얼라이저 6종 전부** — FFT Spectrum, Waveform, Beat Pulse, Spiral, Lavalamp, Particle Burst

## 주의사항
- N-Wave 이미지 경로: `BBB/NOP_pattern_1.png` — 이 파일 없으면 검은 화면만 표시
- 로컬 서버: `python3 -m http.server 8765` (launch.json)
- `nwaveBgImg` 이미지 프리로드는 `nol_motion_v2.html` ~line 440에 있음
- Vertical/Horizontal은 Canvas 드로잉 유지 (이미지 배경 아님)
- 컨트롤 패널에 미사용 슬라이더 남아있을 수 있음 (Roughness, Bar Alpha 등 — N-Wave에서는 무의미)

## 재개 명령
```bash
cat .claude/handoff/HANDOFF.md
```
