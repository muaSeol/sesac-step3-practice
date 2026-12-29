# 4단계 main 브랜치 보호

이 단계를 마치면 CI 를 통과한 PR 만 main 에 병합됩니다.

## 01. 규칙 만들기

지금은 검사가 실패해도 병합할 수 있고, main 에 바로 push 할 수도 있습니다. GitHub 의 Rulesets 로 막습니다. 무료 요금제에서는 저장소가 Public 이어야 합니다.

- **Rulesets**: 저장소의 브랜치에 거는 규칙 묶음입니다
- **필수 검사**(status check): 통과해야 PR 을 병합할 수 있는 검사입니다. job 의 이름으로 고르고, 이 저장소에서는 `check` 입니다

- [ ] 내 저장소의 **Settings** 에서 왼쪽 메뉴의 **Rulesets** 를 열고, **New ruleset** 의 **New branch ruleset** 누르기
- [ ] 이름에 `main 보호` 를 적고, **Enforcement status** 를 **Active** 로 바꾸기
- [ ] **Add target** 에서 **Include default branch** 를 골라 `Default` 가 보이는지 보기

<img src="images/ruleset_target.webp" width="720" alt="New branch ruleset 화면. 이름 main 보호, Enforcement status 는 Active, Target branches 에 Default 가 있음">

- [ ] **Require a pull request before merging** 을 켜기. **Required approvals** 는 0 으로 둡니다. 내가 올린 PR 은 내가 승인할 수 없기 때문입니다
- [ ] **Require status checks to pass** 를 켜고, **Add checks** 에서 `check` 를 찾아 고르기. `check` 가 나오지 않으면 3단계의 PR 에서 워크플로가 실행됐는지 봅니다

<img src="images/ruleset_check.webp" width="720" alt="Require status checks to pass 를 켜고 Add checks 에서 check 를 찾아 고르는 화면">

- [ ] 맨 아래 **Create** 누르기. **Confirm access** 창이 나오면 안내대로 본인 확인을 합니다

## 02. 실패한 PR 이 막히는지 보기

3단계의 브랜치에서 한 번 더 깨뜨립니다.

- [ ] `app/api/health.py` 의 `import logging` 바로 아래에 `import os` 를 더해 commit 하고 push 하기
- [ ] PR 화면에서 `check` 옆에 **Required** 가 보이고, **Merge pull request** 버튼을 누를 수 없는지 보기

<img src="images/pr_blocked.webp" width="720" alt="PR 화면. CI / check 가 실패해 Merge pull request 버튼을 누를 수 없음">

화면은 재고를 확인하는 조건을 바꾼 PR 의 예입니다. commit 메시지만 다르고 병합이 막히는 모습은 같습니다.

- [ ] 로그에서 `F401` 을 찾고, 더한 줄을 지워 다시 push 하기
- [ ] 통과하면 **Merge pull request**, **Confirm merge** 를 차례로 눌러 병합하기
- [ ] **Actions** 탭에서 main 의 실행이 새로 생겼는지 보고, `check` 가 통과하는지 보기

## 03. main 에 바로 push 해 보기

`내작업` 폴더에서 병합한 main 을 받은 뒤, 빈 commit 을 바로 올려 봅니다.

```bash
git switch main
git pull
git commit --allow-empty -m "main 에 바로 push 해 보기"
git push
```

- [ ] `GH013: Repository rule violations found` 와 함께 거절되는지 보기
- [ ] `git reset --soft HEAD~1` 로 방금 만든 commit 지우기. 지우지 않으면 다음에 만드는 브랜치에 따라갑니다

## 04. 앞으로 코드를 올리는 순서

이제 main 은 PR 로만 바뀝니다. 과제와 다음 수업의 코드도 이 순서로 올립니다.

| 순서 | 하는 일 | 명령이나 화면 |
|---|---|---|
| 1 | 최신 main 받기 | `git switch main`, `git pull` |
| 2 | 새 브랜치 만들기 | `git switch -c 브랜치이름` |
| 3 | 고친 코드 올리기 | `git add .`, `git commit -m "..."`, `git push -u origin 브랜치이름` |
| 4 | PR 을 열어 검사 결과 보기 | GitHub 의 **Compare & pull request** |
| 5 | 통과하면 병합하기 | **Merge pull request** |
