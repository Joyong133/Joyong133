# 고속버스 VR — 설계 (Meta Quest 3, 네이티브 APK)

Godot 4.6.3 (GLES3 Compatibility, OpenXR) + C++ GDExtension + Blender(bpy) Cycles 베이크.

## 노선 (실제 도로 데이터로 계산, 괄호는 공표 거리)
| 노선 | 거리 | 시간표 | 경유 | 휴게소 (15분) |
|---|---|---|---|---|
| 부산 | 380.8 km (380.4) | 4:19 | 경부-신갈JC-영동-여주JC-중부내륙-낙동JC-상주영천-영천JC-경부-노포IC | 낙동강의성 207.9 km |
| 강릉 | 228.2 km (228.7) | 2:47 | 경부-신갈JC-영동-강릉JC-동해-강릉IC | 횡성(강릉방향) 138.2 km |
| 광주 | 290.8 km (293) | 3:41 | 경부-천안JC-논산천안-호남 | 정안알밤(논산방향) 114.1 km |
| 대구 | 282.6 km (282.9) | 3:47 | 경부-신갈JC-영동-여주JC-중부내륙-김천JC-경부 | 선산(창원방향) 211.7 km |

## 좌표
EPSG:5179 (E,N). Godot x=E, y=높이, z=-N. 버스는 원점 고정, 월드가 움직인다(부동소수 오차·VR 떨림 방지).

## 타일 (비율 4)
A 512 m (8 m 격자, 노선 ±300 m, 도로 절·성토 반영) / B 2048 m (32 m, ±2.5 km, 위성색 8 m/px, 토지피복) /
C 8192 m (128 m, ±12 km) / D 32768 m (512 m, ±50 km). 상위 타일은 하위 타일이 로드된 4x4 패치를 비운다.

## 도로 높이
모든 도로 정점을 한 번에 최소제곱으로 푼다: DEM 항 + 2차 차분 평활 + 교차점 공유 + 입체교차 이격(>=6.5 m).
교량/터널 구간은 DEM 항 0. 결과로 지형을 절·성토한다.

## 데이터 출처 / 라이선스
Overture Maps(ODbL, OpenStreetMap 기여자), Copernicus GLO-30 DEM, ESA WorldCover 2021 (CC BY 4.0), Sentinel-2 (Copernicus),
Poly Haven / ambientCG (CC0), 음성합성 Supertonic (OpenRAIL-M).
