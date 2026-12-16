*** Settings ***
Library           Process
Library           SeleniumLibrary
Suite Setup       Start Web Server
Suite Teardown    Stop Web Server
Test Setup        Open Game Page
Test Teardown     Close Browser

*** Variables ***
${BASE_URL}       http://127.0.0.1:8000
${PYTHON}         ${EXECDIR}/.venv/bin/python
${CHROMIUM}       /usr/bin/chromium
${SERVER_PROCESS}    ${None}

*** Test Cases ***
Home Page Offers All Game Modes
    [Tags]    web-ui    smoke
    ${title}=    Get Title
    Should Be Equal As Strings    ${title}    Kivi, paperi, sakset
    Element Should Be Visible    id=setup
    Element Should Be Visible    css:button[data-mode='easy']
    Element Should Be Visible    css:button[data-mode='smart']
    Element Should Be Visible    css:button[data-mode='pvp']

Basic AI Game Updates Score And History
    [Tags]    web-ui
    Click Element    id=start-game
    Wait Until Element Is Visible    id=game
    Click Element    css:#player-moves button[data-move='k']
    Wait Until Element Contains    id=round-result    Tietokone voitti kierroksen.
    Element Text Should Be    id=player-score    0
    Element Text Should Be    id=opponent-score    1
    Element Text Should Be    id=round-count    1 kierros

Smart AI Game Updates Score
    [Tags]    web-ui
    Click Element    css:button[data-mode='smart']
    Click Element    id=start-game
    Wait Until Element Is Visible    id=game
    Click Element    css:#player-moves button[data-move='p']
    Wait Until Element Contains    id=round-result    Voitit kierroksen!
    Element Text Should Be    id=player-score    1
    Element Text Should Be    id=opponent-score    0

Two Player Game Records Tie And Win
    [Tags]    web-ui
    Click Element    css:button[data-mode='pvp']
    Click Element    id=start-game
    Wait Until Element Is Visible    id=second-player-turn
    Click Element    css:#player-moves button[data-move='k']
    Click Element    css:#opponent-moves button[data-move='k']
    Wait Until Element Contains    id=round-result    Tasapeli!
    Element Text Should Be    id=ties-score    1

    Click Element    css:#player-moves button[data-move='k']
    Click Element    css:#opponent-moves button[data-move='s']
    Wait Until Element Contains    id=round-result    Voitit kierroksen!
    Element Text Should Be    id=player-score    1
    Element Text Should Be    id=opponent-score    0
    Element Text Should Be    id=ties-score    1

*** Keywords ***
Start Web Server
    ${server}=    Start Process    ${PYTHON}    src/web.py    cwd=${EXECDIR}
    Set Suite Variable    ${SERVER_PROCESS}    ${server}
    Wait Until Keyword Succeeds    10s    250ms    Server Should Be Ready

Stop Web Server
    Terminate Process    ${SERVER_PROCESS}

Server Should Be Ready
    Process Should Be Running    ${SERVER_PROCESS}
    ${result}=    Run Process    ${PYTHON}    -c    import urllib.request; urllib.request.urlopen("${BASE_URL}")
    Should Be Equal As Strings    ${result.rc}    0

Open Game Page
    Open Browser    ${BASE_URL}    Chrome    options=add_argument("--headless=new");add_argument("--no-sandbox");binary_location="${CHROMIUM}"
