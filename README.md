# 크리에이터 레이트 계산기

## 프로젝트 소개

이 저장소는 한국 인플루언서와 광고주를 위한 광고 단가 계산기 MVP의 기획 문서와 정적 프로토타입을 담고 있습니다.

사용자는 플랫폼, 팔로워 수, 평균 조회수, 참여율, 콘텐츠 형식, 광고 사용권, 독점 조건 등을 입력하면 적정 광고 단가 범위와 기본 제안가를 산출할 수 있습니다. 결과는 단순한 숫자 제시가 아니라 계산 근거, 신뢰도, 조정 요소를 함께 보여 주어 협상 시작점을 설명 가능하게 합니다.

## 현재 저장소 상태

이 프로젝트는 제품 기획 문서와 정적 HTML 프로토타입으로 구성된 MVP입니다. 계산 로직은 [scripts/calculator.js](scripts/calculator.js)의 순수 함수로 제공하고 Node.js 기본 테스트 러너로 검증합니다.

- [PRD.md](PRD.md): 제품 요구사항
- [wireframe.html](wireframe.html): 반응형 프로토타입
- [scripts/calculator.js](scripts/calculator.js): 입력 검증, 지표·도달 추정, 견적 범위 및 신뢰도 계산
- [presentation.html](presentation.html): 발표 자료
- [`.github/skills/lean-prd/SKILL.md`](.github/skills/lean-prd/SKILL.md): BML 기반 PRD 생성/사이클 스킬
- [`docs/prd/`](docs/prd/): 12개 장으로 나눈 가설·검증 중심 PRD

PRD 구조와 H#/M#/E#/MS#/P# 추적성을 확인하려면 `python scripts/validate_prd.py`를 실행합니다. BML 사이클은 실제 실험 근거만 기록하며, 내부 점검을 외부 사용자 검증으로 간주하지 않습니다.

## 로컬 실행

브라우저에서 `wireframe.html`을 직접 열거나 다음 명령으로 서버를 실행합니다.

```bash
python -m http.server 8000
```

접속 주소: `http://localhost:8000/wireframe.html`

## 기능 플래그와 A/B 실험

정적 배포의 기능 플래그는 `python scripts/build.py`를 실행할 때 환경 변수로 설정합니다. 빌드 환경의 변수는 생성된 HTML에 포함되므로 비밀값을 넣지 마세요. 클라이언트 기능 플래그는 보안이나 권한 검사용으로 사용하지 마세요. 설정하지 않은 플래그는 현재 프로토타입 동작을 유지하도록 활성화됩니다.

| 환경 변수 | 기본값 | 설명 |
| --- | --- | --- |
| `CREATOR_RATE_ENVIRONMENT` | `development` | 이벤트에 기록할 배포 환경 |
| `CREATOR_RATE_FLAG_ESTIMATE_ASSUMPTIONS` | `true` | 계산 근거 표시 |
| `CREATOR_RATE_FLAG_RESULT_COPY` | `true` | 결과 복사 버튼 |
| `CREATOR_RATE_FLAG_RESULT_PRINT` | `true` | 인쇄/PDF 버튼 |
| `CREATOR_RATE_FLAG_<FLAG>_USERS` | 미설정 | 해당 기능을 허용할 익명 사용자 ID의 쉼표 구분 목록 |

예를 들어 `CREATOR_RATE_FLAG_RESULT_COPY=false`로 복사 기능을 끄거나, `CREATOR_RATE_FLAG_ESTIMATE_ASSUMPTIONS_USERS="anon-id-1,anon-id-2"`로 계산 근거 표시 대상을 제한할 수 있습니다. 사용자 목록을 지정하면 해당 ID에만 기능이 표시되며, 기능 플래그 자체가 `false`이면 누구에게도 표시되지 않습니다. 브라우저 콘솔의 `CreatorRate.userId`에서 현재 브라우저의 익명 ID를 확인할 수 있습니다. ID는 브라우저 로컬 저장소에만 저장됩니다.

CTA A/B 실험은 `control`과 `variant` 두 그룹을 결정적 해시로 50:50 배정하고, 브라우저 로컬 저장소에 배정을 유지합니다. `feature_flag_evaluated`, `experiment_exposure`, `estimate_started`, `estimate_completed`, `result_copied`, `result_printed` 이벤트를 로컬 저장하고 `creator-rate:analytics` 브라우저 이벤트로도 전달합니다. 이벤트에는 익명 ID와 실험/플래그 정보만 포함하고 입력값이나 견적 금액은 포함하지 않습니다. 네트워크 분석 도구로 전송하지 않습니다.

## CI/CD 최적화

GitHub Actions는 Build, 품질 검사, 선택적 배포를 수행합니다.

- **Reusable Workflow**: `.github/workflows/reusable-python-checks.yml`에서 공통 Lint/Test 단계를 정의합니다.
- **Composite Action**: `.github/actions/python-quality/action.yml`에서 Python 설치, pip 캐시, Ruff 설치를 재사용합니다.
- **Matrix**: Ubuntu, Windows, macOS와 Python 3.11~3.14의 12개 조합을 검사합니다.
- **JavaScript 단위 테스트**: Node.js 22 기본 테스트 러너가 계산 모듈의 라인·분기·함수 커버리지 각각 80% 이상을 강제합니다.
- **Cache**: `actions/setup-python`의 pip 캐시를 사용하며 캐시 키는 `pyproject.toml`을 기준으로 합니다.
- **변경 파일 감지**: `dorny/paths-filter`로 사이트·코드·문서 변경을 구분합니다. 사이트 변경이 없으면 Pages 빌드/배포를 생략합니다.
- **배포 조건**: `main` 브랜치 Push이며 사이트 변경, 빌드 성공, Matrix 품질 검사 성공을 모두 만족할 때만 배포합니다.
- **Secrets**: 필요 시 `DEPLOYMENT_WEBHOOK_URL`을 Repository Secret으로 등록합니다. 미등록이어도 기본 배포는 진행됩니다.

### 로컬 검사

```bash
python scripts/build.py
node --test --experimental-test-coverage --test-coverage-include=scripts/calculator.js --test-coverage-lines=80 --test-coverage-functions=80 --test-coverage-branches=80
python -m pip install ruff
ruff check scripts tests
python -m unittest discover -s tests -v
```

또는 Node.js 22가 설치된 환경에서는 `npm test`로 JavaScript 단위 테스트와 커버리지 기준을 실행합니다. 테스트 대상 기능은 입력값 검증, 참여율·조회율 계산, 조회 도달 추정, 등급·신뢰도 산출, 광고 조건별 견적과 KRW 표기입니다. 기본 CPM과 계수는 프로토타입용 초기 가정이며 시장 조사로 검증된 단가가 아닙니다. 결과는 협상 참고용 추정치로만 사용해야 합니다.

### 캐시 성능 비교

Actions → **Cache Performance Benchmark** → **Run workflow**를 실행하면 캐시 미사용 설치와 캐시 사용 설치 시간을 별도로 측정하고 개선률을 Markdown 리포트 아티팩트로 생성합니다. 전체 CI 시간과 패키지 설치 시간은 구분해서 해석해야 합니다.

## GitHub Pages

Settings → Pages → Build and deployment → Source를 **GitHub Actions**로 설정해야 합니다.

### PR 프리뷰

`.github/workflows/netlify-preview.yml`은 같은 저장소에서 열린 PR의 `dist/`를 Netlify에 배포하고 프리뷰 URL을 PR 댓글로 남깁니다. Netlify 사이트를 만든 뒤 저장소에 다음 값을 설정하세요.

- Actions Secret `NETLIFY_AUTH_TOKEN`
- Actions Variable `NETLIFY_SITE_ID`

fork에서 온 PR은 비밀값을 안전하게 보호하기 위해 프리뷰 배포를 건너뜁니다. GitHub Pages의 `main` 프로덕션 배포는 기존 CI 워크플로가 계속 담당합니다.

## 패키지·컨테이너 배포와 보안 자동화

- **npm 패키지**: `@hyyeyu/creator-rate-calculator`는 `wireframe.html`과 라이선스를 담는 정적 파일 패키지입니다. Actions → **Publish npm package**를 `main` 브랜치에서 수동 실행하고 patch/minor/major를 선택하면 버전을 올리고 `v<version>` 태그를 만든 뒤 GitHub Packages에 발행합니다. 예를 들어 patch를 선택하면 `1.0.0`에서 `1.0.1`로 증가합니다.
- **Docker/GHCR**: `main` Push와 `v*` 태그에서 이미지 빌드·푸시를 수행하며, npm 릴리스에서도 동일 버전 태그의 이미지 빌드를 요청합니다. PR에서는 컨테이너를 실행해 HTTP 응답을 확인합니다. 이미지는 `ghcr.io/hyyeyu/school`에서 확인할 수 있습니다.
- **Dependabot**: 매주 수요일 09:00 (Asia/Seoul)에 npm, pip, Docker, GitHub Actions 업데이트를 확인하고 minor/patch를 그룹화합니다. 자동 병합은 Dependabot patch 업데이트에만 활성화됩니다. 자동 병합을 실제로 적용하려면 저장소에서 Auto-merge를 허용하고 CI 상태 검사를 필수 브랜치 보호 규칙으로 지정해야 합니다.
- **보안 리포트**: `npm audit`은 PR/`main` 변경 및 매주 실행되고 결과 JSON을 Actions 아티팩트로 저장합니다. Snyk 검사를 사용하려면 Repository Secret `SNYK_TOKEN`을 설정하세요. 토큰이 없으면 해당 검사는 건너뛰었다고 리포트에 표시됩니다.

릴리스 워크플로가 버전 커밋을 `main`에 푸시하려면 GitHub Actions의 `GITHUB_TOKEN`에 `contents`, `packages`, `actions` 쓰기 권한이 허용되어야 합니다. `main` 브랜치 보호 규칙이 직접 푸시를 막는 경우에는 릴리스 봇의 푸시를 허용해야 합니다. GitHub Packages의 새 패키지는 비공개로 생성되므로 공개 배포가 필요하면 패키지 설정에서 공개 범위를 변경하세요.

### 로컬 npm/Docker 검증

```bash
npm pack --dry-run
python scripts/build.py
docker build -t creator-rate-calculator:local .
docker run --rm -p 8080:80 creator-rate-calculator:local
```

`http://localhost:8080/`에서 정적 프로토타입을 확인합니다. GitHub Packages를 사용하려면 npm 클라이언트에서 `@hyyeyu` scope의 registry를 `https://npm.pkg.github.com`으로 설정하고 GitHub 인증을 구성해야 합니다.

### Docker 배포 전략과 GCP Cloud Run

컨테이너 흐름은 **사이트 빌드 → Docker 이미지 빌드 및 HTTP 스모크 테스트 → GHCR 게시** 순서입니다. PR은 게시하지 않고 실행 결과만 검사하며, `main`과 버전 태그는 SHA/`latest`/릴리스 태그를 이미지에 부여합니다. Docker 이미지는 정적 파일을 Nginx로 제공하며 `/healthz`와 컨테이너 `HEALTHCHECK`를 포함합니다.

추가로 `.github/workflows/deploy-cloud-run.yml`이 `main`의 사이트·컨테이너 변경을 GCP Artifact Registry에 SHA 태그 이미지로 게시하고 Cloud Run에 배포합니다. 장기 서비스 계정 키 대신 GitHub Actions OIDC Workload Identity Federation(WIF)을 사용합니다. 첫 실행 전 GCP에서 다음을 준비하세요.

1. Artifact Registry Docker 저장소를 만들고 Cloud Run API와 Artifact Registry API를 활성화합니다.
2. GitHub OIDC를 신뢰하는 Workload Identity Pool/Provider와 전용 서비스 계정을 만들고 서비스 계정에 Artifact Registry Writer 및 Cloud Run Admin 권한을 부여합니다. Cloud Run 배포가 사용할 서비스 계정에 대한 `iam.serviceAccounts.actAs` 권한도 부여합니다. Provider 조건은 `hyyeyu/school` 저장소와 `main` 브랜치로 제한하세요.
3. 저장소 Settings → Secrets and variables → Actions의 Variables에 `GCP_PROJECT_ID`, `GCP_REGION`, `GCP_ARTIFACT_REPOSITORY`, `GCP_WORKLOAD_IDENTITY_PROVIDER`(전체 provider 리소스 이름), `GCP_SERVICE_ACCOUNT`(이메일 주소)를 등록합니다.
4. Actions에서 `cloud-run-production` Environment를 만들고 필요한 승인 보호 규칙을 설정합니다. 첫 배포 뒤 Cloud Run 서비스 URL을 Actions Variable `CLOUD_RUN_URL`로 등록합니다.

`health-check.yml`은 등록된 URL의 `/healthz`를 5분마다 확인하며 실패 시 Actions 실행을 실패로 표시합니다. GitHub 알림을 받으려면 저장소 알림 설정을 켜세요. Cloud Run 기본 요청/오류/지연시간 지표는 Cloud Monitoring에서 확인할 수 있습니다. Cloud Run이 Docker의 `HEALTHCHECK`를 실행하는 것은 아니므로 배포 직후 워크플로 검증과 주기적 URL 점검이 별도 가용성 확인을 담당합니다.

Cloud Run과 Netlify는 외부 플랫폼 계정, 저장소 변수/비밀 및 GCP IAM 설정이 있어야 실제 배포됩니다. 위 설정 전에는 CI의 정적 빌드·컨테이너 검증만 수행됩니다.

## 오픈소스 안내

- [기여 가이드](CONTRIBUTING.md)
- [행동 강령](CODE_OF_CONDUCT.md)
- [MIT 라이선스](LICENSE)
