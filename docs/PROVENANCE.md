# Provenance Log

**You must be able to explain, test, and defend anything logged here.**

Remember: A logged entry is not a substitute for understanding the code.

## AI Disclosure Table
| Date | Student | File(s) | Tool / Source | How it was used | Purpose |
|---|---|---|---|---|---|
|Ongoing|All of Group 1|N/A|Gen AI|The team uses Gen AI to help create issues on github|The purpose of this aid is to help us make clearer, better-formatted, and easier-to-understand issues. The purpose of this aid is limited to organization, formatting, and description. We also use it as a tool to reinforce a certain format for the issues, which helps with our personal and group organization|
|2026-09-21|Samuell Bueno|requirements.txt|Claude|After describing the project asked for common packages I should set as requirements|Since I have little experience with projects of this sort in python, and I was responsible for the initial set up; a request I made in order to force myself to learn these skills; I asked AI to help me figure out the correct and necessary requirements that mey be needed in this project|
|2026-09-21|Samuell Bueno|README.md|Claude|Asked it to better format the README page I had done initially, only minor formatting changes were made such as the table inclusion |Create a more easy to read and updatable README file|
|2026-09-24|Jessie Beggs|test_restaurant_repository.py|ChatGPT|Asked it to help me with how to test for individuality with dictionaries|The Milestone 0 criteria states that we must have stable identifiers for our data, and I needed assistance with how to create a test for that as I don't yet understand all the functions that Python has to offer|
|2026-10-03|Samuell Bueno|menu_items.json|Claude|Used to create sample data to match current restaurants|The sole purpose was to save time as this task was just creating sample data that matched our restaurant data|
|2026-10-04|Samuell Bueno|test_menu_add.py|Claude|Asked for help in brainstorming tests|The purpose was to save time and better test details that could be tested which would have otherwise taken longer or left behind|
|2026-10-05|Samuell Bueno|test_menu_update.py|Claude|Asked for help in brainstorming tests|The purpose was to save time and better test details that could be tested which would have otherwise taken longer or left behind|
|2026-10-09|Denton Manders|manage.html, restaurant.js, api.js|Claude|Asked it to write a basic create-restaurant form page, its script and a small fetch helper|The frontend isn't graded so I used it to save time on a small page. I read and tested it against the running API|
|2026-10-15|Denton Manders|manage.html, manage-restaurant.js, api.js|Claude|Asked it to write a basic edit restaurant form, its script and a small PATCH fetch helper|The frontend isn't graded so I used it to save time on a small page. I read and tested it against the running API|
|2026-10-15|Jessie Beggs|index.html, restaurant.js, api.js|ChatGPT|Asked it to write a basic restaurant form, its script and a small GET fetch helper|Since we aren't being graded on the frontend, I assume this will be allowed.|
|2026-10-16|Jessie Beggs|restaurant.html, menu.html, restaurant.js, menu.js|ChatGPT|Asked it to write a basic restaurant form, its script and how to connect them to Kaids menu.html and menu.js files|Since we aren't being graded on the frontend, I assume this will be allowed.|
|2026-10-16|Samuell Bueno|manage.html, manage-menu.js|Claude|Asked it to help me adapt the manage.html file to also support menu functionality|Since we aren't being graded on the frontend, I assume this will be allowed.|
|2026-10-16|Samuell Bueno|all of thr frontend|Claude|asked it to make the frontend aesthetically better|Since we aren't being graded on the frontend, I assume this will be allowed.|
|2026-10-28|Samuell Bueno|test_users.py|Claude|asked it to help me brainstorm tests|The purpose was to be sure that I was writing enough tests to evaluate the entire feature|
|2026-10-29|Samuell Bueno|test_session.py|Claude|asked it to help me brainstorm tests|The purpose was to be sure that I was writing enough tests to evaluate the entire feature|
|2026-11-01|Samuell Bueno|role_checks.py|Claude|asked it to help me use and understand HTTPBearer|The purpose was to properly use and comment the section so that the feature works as intended and my teammates can understand what was done|
|2026-11-04|Samuell Bueno|errors.py and error updates on backend|Claude|asked it to help me make the error changes to match new standard|The purpose was to efficiently update the errors raised to match the new standard, no function changes were made|
|2026-11-19|Jessie Beggs|Restaurant route and service tests|ChatGPT|Asked it to help me fix failing tests and write tests for the new restaurant permissions|The purpose was to update existing tests to use signed-in users and verify that users without permission could not change saved restaurant data. I applied the changes and ran the restaurant tests, and they all passed.|
|2026-11-19|Jessie Beggs|Menu permissions and tests|ChatGPT|Asked it to walk me through adding menu ownership checks and updating the tests|I used its suggestions to add permission checks for adding, editing, and deactivating menu items. I updated the existing tests to sign in as an owner and added tests for admins and users without permission.|
|2026-11-20|Jessie Beggs|Sign-in, registration, account and navigation frontend|ChatGPT|Asked it to build the frontend using the existing pages, styles, and backend routes|ChatGPT generated the session handling, forms, and navigation and implemented profile editing, sign-out, and account deactivation.|
|2026-11-20|Denton Manders|Checkout and orders frontend|Claude|Asked it to build checkout.html and orders.html using the existing pages | It generated the checkout and orders pages and scripts. I tested them against the backend and used them to place an order and view the order detail and order list.|
|2026-11-20|Denton Manders|README.md|Claude|Asked it to scan the codebase for missing endpoints, data files, frontend pages, and repository structure; then update the README with complete documentation.|
|2026-11-26|Samuell Bueno|test_checkout_failures.py|Claude|Claude walked me through faking a failed orders.json save with monkeypatch|Prove a failed order save keeps the cart, creates no order and returns a safe 500|
|2026-11-26|Samuell Bueno|test_order_history.py|Claude|asked it to help me brainstorm tests|The purpose was to be sure that I was writing enough tests to evaluate the entire feature|
