# Sprint Planning 3

## Sprint Information

- **Sprint / Milestone: 3**
- **Sprint dates: 2026-11-21 to 2026-12-04**
- **Planning meeting dates: 2026-11-21; 2026-12-01; 2026-12-04**
- **Facilitator: Samuell Bueno**

### Team Members

- [ ] Samuell Bueno
- [ ] Kaid Silzer-Krueckl
- [ ] Denton Manders
- [ ] Jessie Beggs

---

## 1. Sprint Goal

> What should the team have working by the end of this sprint?

**Sprint Goal:**
Our goal for this sprint is to complete the application and prepare it for release. This means finishing the order lifecycle (status changes and cancelling), delivery management (creating deliveries, assigning drivers, starting and completing deliveries) and the admin reports, while making checkout more reliable, keeping old orders unchanged when current data changes, testing failure cases, and delivering the whole application as a Dockerized release.

---

## 2. Sprint Backlog

| Issue / PR | Description | Priority | Primary Owner | Dependencies |
|---|---|---|---|---|
| #165, #166 | Order history and reliability: orders keep a snapshot, checkout failures are handled | High | Samuell Bueno | checkout service from M2 |
| #158, #159 | Order lifecycle: status table, status changes and cancelling | High | Denton Manders | order snapshot fields (#168) |
| #162 | OpenAPI contract: document 401/403 on secured routes and contract tests | Medium | Denton Manders | all routes merged |
| #187, #188, #189 | Admin reports: sales summary, most ordered items, revenue per restaurant | High | Kaid Silzer-Krueckl | order snapshot fields (#168) |
| PR #185, #192 | Delivery management: drivers, deliveries, assign, start, complete | High | Jessie Beggs | order lifecycle (#159) |
| PR #198, #194 (#193) | Frontend for order actions and delivery management | Medium | Jessie Beggs, Denton Manders | order and delivery routes |
| PR #202 | End-to-end test from cart to delivered order and reports | High | Jessie Beggs | delivery and reports merged |
| PR #204 | Dockerized release: Dockerfiles, docker-compose, nginx, README instructions | High | Jessie Beggs | everything else merged |
| #170 | README: endpoints, reports rules, known limitations | Medium | Samuell Bueno | everything else merged |

> **Important:** Primary ownership means that the student is responsible for coordinating the work. It does not mean that the student works alone or that other team members cannot contribute.

---

## 3. Task Decomposition

### Order history and reliability (#165, #166)
- [x] #168 Order keeps a snapshot: delivery address, subtotal and delivery fee (PR #173)
- [x] #169 Checkout failure tests: a failed order save keeps the cart and creates no order (PR #174)
- [ ] #167 Safe writes: closed as not planned, documented under Known limitations in the README
- [x] #170 README updates

### Order lifecycle (#158, #159)
- [x] #158 Transition table for order status (PR #172)
- [x] #159 Order service and routes for status updates and cancelling (PR #175)
- [x] #193 Order action buttons on the orders page (PR #194)

### OpenAPI contract (#162)
- [x] #162 Contract tests and 401/403 documented on secured routes (PR #196)

### Reports (#187, #188, #189)
- [x] #187 Sales summary report (PR #195)
- [x] #188 Most ordered items report (PR #200)
- [x] #189 Revenue per restaurant report (PR #201)

### Delivery management
- [x] Delivery data layer and driver listing endpoint (PR #185)
- [x] Delivery service, routes and tests, including undo when a save fails (PR #192)
- [x] Delivery management frontend and delivery lookup endpoint (PR #198)
- [x] End-to-end order fulfillment test (PR #202)

### Release
- [x] Dockerize frontend and backend (PR #204)
- [x] Refactor: duplicate restaurant name check in restaurant_service (PR #171)

---

## 4. Dependencies and Integration

| Dependency | Related Work | Who is Responsible? | Planned Resolution |
|---|---|---|---|
| Order snapshot fields | Order lifecycle, reports, delivery tests | Samuell Bueno | Merge #168 first so everyone's tests build orders with the new fields |
| Order status table | Order lifecycle, delivery service | Denton Manders | Status table (#158) before the order routes (#159) and the delivery service |
| Order lifecycle | Delivery service | Denton Manders & Jessie Beggs | Delivery steps move the order through out_for_delivery and delivered using the order service |
| Delivered orders | Reports, end-to-end test | Kaid Silzer-Krueckl & Jessie Beggs | Reports only count delivered orders; the end-to-end test checks the reports after a delivery |
| All routes merged | OpenAPI contract tests, Docker release, README | Denton Manders, Jessie Beggs, Samuell Bueno | Done last, once the features are on main |

### Integration Plan

Each task is done on its own branch with a pull request linked to its issue. A teammate reviews the pull request before it is merged. `app/main.py` is the one file everyone touches (new routers), so conflicts there keep both sides. Before submitting, the team runs the full test suite and starts the application from the Docker images to check the release works.

---

## 5. Risks and Potential Blockers

| Risk / Blocker | Impact | Planned Action | Owner |
|---|---|---|---|
| The Order model changes for everyone | Other tests break until they use the new fields | Merge the snapshot change early in the sprint | Samuell Bueno |
| Delivery work depends on the order lifecycle | Delivery could start late | Delivery data layer first, service once the order routes are merged | Jessie Beggs |
| Many merges in the last days | Merge conflicts, broken main | Merge regularly, run the full suite before merging | All |
| The release had to be Dockerized | New work at the end of the sprint, and the Docker check is pass/fail | Dockerfiles, compose file and README instructions, tested before submission | Jessie Beggs |

---

## 6. Definition of Done

For work to be considered **DONE**, the team agrees that it must satisfy the following:

- [ ] Requirements/acceptance criteria are satisfied.
- [ ] Business logic is implemented in the appropriate service layer.
- [ ] Persistence is handled through the repository layer.
- [ ] Appropriate unit tests are included.
- [ ] Appropriate integration/API tests are included.
- [ ] Tests pass.
- [ ] Code has been reviewed by at least one teammate.
- [ ] Review feedback has been addressed.
- [ ] Documentation has been updated where necessary.
- [ ] The change is integrated into the team's working version.
- [ ] No known critical defects remain.

---

## 7. Sprint Commitment

| Team Member | Initial Responsibilities | Confirmed |
|---|---|---|
| Samuell Bueno | Order snapshot, checkout failure tests, README (#165 to #170) | Yes |
| Kaid Silzer-Krueckl | Reports (#187, #188, #189) | Yes |
| Denton Manders | Order status and lifecycle, OpenAPI contract, refactor (#158, #159, #162, #171) | Yes |
| Jessie Beggs | Delivery management, end-to-end test, Docker release | Yes |

---

## Meeting Notes
**[2026-11-21]**
- Plan out how we will finish m3
- Decide on responsabilities and plausible user stories and epics

**[2026-12-01]**
- check in

**[2026-12-04]**
- final checkin and submission
