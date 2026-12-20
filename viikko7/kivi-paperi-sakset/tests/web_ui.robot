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

Two Player Game Ends At Three Wins
    [Tags]    web-ui
    Click Element    css:button[data-mode='pvp']
    Click Element    id=start-game
    Wait Until Element Is Visible    id=game
    Play Three Two-Player Rounds    p    k    Pelaaja 1

Two Player Game Ends When Player Two Gets Three Wins
    [Tags]    web-ui
    Click Element    css:button[data-mode='pvp']
    Click Element    id=start-game
    Wait Until Element Is Visible    id=game
    Play Three Two-Player Rounds    s    k    Pelaaja 2

Ten Ties End The Game With Both Players Losing
    [Tags]    web-ui
    Click Element    css:button[data-mode='pvp']
    Click Element    id=start-game
    Wait Until Element Is Visible    id=game
    Play Ten Ties
    Wait Until Element Contains    id=round-result    Peli päättyi! Molemmat pelaajat hävisivät pelin.
    Element Should Be Disabled    css:#player-moves button[data-move='k']

Ten Ties Award The Game To The Player With More Wins
    [Tags]    web-ui
    Click Element    css:button[data-mode='pvp']
    Click Element    id=start-game
    Wait Until Element Is Visible    id=game
    Click Element    css:#player-moves button[data-move='p']
    Click Element    css:#opponent-moves button[data-move='k']
    Wait Until Element Contains    id=round-count    1 kierros
    Play Ten Ties    1
    Wait Until Element Contains    id=round-result    Peli päättyi! Pelaaja 1 voitti pelin kymmenen tasapelin jälkeen.
    Element Should Be Disabled    css:#player-moves button[data-move='k']

*** Keywords ***
Play Three Two-Player Rounds
    [Arguments]    ${first_move}    ${second_move}    ${winner}
    FOR    ${index}    IN RANGE    3
        Click Element    css:#player-moves button[data-move='${first_move}']
        Click Element    css:#opponent-moves button[data-move='${second_move}']
        ${score}=    Evaluate    ${index} + 1
        Wait Until Element Contains    id=round-count    ${score}
        IF    ${score} < 3
            IF    $winner == 'Pelaaja 1'
                Wait Until Element Contains    id=round-result    Voitit kierroksen!
            ELSE
                Wait Until Element Contains    id=round-result    Pelaaja 2 voitti kierroksen.
            END
        ELSE
            Wait Until Element Contains    id=round-result    Peli päättyi! ${winner} voitti pelin kahden voiton erolla.
        END
        IF    $winner == 'Pelaaja 1'
            Element Text Should Be    id=player-score    ${score}
        ELSE
            Element Text Should Be    id=opponent-score    ${score}
        END
    END
    Element Text Should Be    id=round-count    3 kierrosta
    Element Should Be Disabled    css:#player-moves button[data-move='${first_move}']
    Element Should Be Disabled    css:#opponent-moves button[data-move='${second_move}']

Play Ten Ties
    [Arguments]    ${previous_rounds}=0
    FOR    ${index}    IN RANGE    10
        Click Element    css:#player-moves button[data-move='k']
        Click Element    css:#opponent-moves button[data-move='k']
        ${round}=    Evaluate    ${previous_rounds} + ${index} + 1
        Wait Until Element Contains    id=round-count    ${round} kierro
    END
    Element Text Should Be    id=ties-score    10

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
